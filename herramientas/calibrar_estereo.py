#!/usr/bin/env python3
"""Calibración estéreo sin ventanas: captura guiada de pares + cálculo con descarte de fotos malas.

Modo 1 - capturar: con las cámaras corriendo (scripts/start_cameras_full.sh), guarda
automáticamente pares izquierda/derecha cuando el tablero se ve en ambas, está quieto y la
pose es nueva. Publica /calibracion/vista para seguir el progreso en el navegador
(web_video_server).
    python3 calibrar_estereo.py capturar [--objetivo 40] [--continuar]

Modo 2 - calcular: calibra cada cámara y el par estéreo, descarta las fotos con error alto,
rectifica y escribe left.yaml / right.yaml (formato camera_info de ROS) + reporte.txt.
    python3 calibrar_estereo.py calcular [--carpeta datos/calibracion/<sesion>] [--salida config/<carpeta>]
La salida por defecto es la carpeta `calibracion` de config/camaras.yaml; con --salida se escribe en otra
y después hay que apuntar ahí config/camaras.yaml.
"""

import argparse
import sys
import time
import unicodedata
from datetime import datetime
from pathlib import Path

import cv2
import numpy as np
import yaml

TABLERO = (9, 6)          # esquinas interiores
CUADRADO_M = 0.025        # medido: 10 cuadrados = 250 mm
REPO = Path(__file__).resolve().parent.parent
CARPETA_CAPTURAS = REPO / "datos" / "calibracion"
CONFIG_CAMARAS = yaml.safe_load((REPO / "config" / "camaras.yaml").read_text())
CARPETA_SALIDA = REPO / CONFIG_CAMARAS["calibracion"]

# Captura
MAX_DESFASE_S = 0.02      # diferencia máxima entre los timestamps de ambas cámaras
MAX_MOVIMIENTO_PX = 0.8   # movimiento medio de las esquinas entre frames para considerarlo quieto
FRAMES_QUIETO = 3
DISTANCIA_POSE_NUEVA = 0.12
PARES_REFERENCIA = 10     # con estos pares se arma la referencia para vigilar la alineación
MAX_DESALINEACION_PX = 3.0  # desalineación vertical que indica que una cámara se movió (movida real: 8-20 px)

# Cálculo
MIN_PARES = 15


# ---------------------------------------------------------------- utilidades comunes

def detectar_rapido(gris):
    flags = cv2.CALIB_CB_ADAPTIVE_THRESH | cv2.CALIB_CB_NORMALIZE_IMAGE | cv2.CALIB_CB_FAST_CHECK
    ok, esquinas = cv2.findChessboardCorners(gris, TABLERO, flags)
    return esquinas.reshape(-1, 2) if ok else None


def detectar_preciso(gris):
    ok, esquinas = cv2.findChessboardCornersSB(
        gris, TABLERO, cv2.CALIB_CB_EXHAUSTIVE | cv2.CALIB_CB_ACCURACY)
    return esquinas.reshape(-1, 2).astype(np.float32) if ok else None


def refinar(gris, esquinas):
    criterio = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 30, 0.01)
    return cv2.cornerSubPix(gris, esquinas.reshape(-1, 1, 2).astype(np.float32),
                            (5, 5), (-1, -1), criterio).reshape(-1, 2)


def sin_tildes(texto):
    """putText de OpenCV no dibuja tildes ni eñes."""
    return unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode()


def mismo_orden(esq_izq, esq_der):
    """Asegura que ambas cámaras numeren las esquinas en el mismo sentido."""
    dir_izq = esq_izq[-1] - esq_izq[0]
    dir_der = esq_der[-1] - esq_der[0]
    return esq_der if np.dot(dir_izq, dir_der) > 0 else esq_der[::-1].copy()


def parametros_pose(esquinas, ancho, alto):
    """(x, y, tamaño, inclinación) normalizados, al estilo del calibrador de ROS."""
    c = esquinas.reshape(TABLERO[1], TABLERO[0], 2)
    x = c[..., 0].mean() / ancho
    y = c[..., 1].mean() / alto
    area = cv2.contourArea(cv2.convexHull(esquinas.astype(np.float32)))
    tamano = np.sqrt(area / (ancho * alto))
    arriba = np.linalg.norm(c[0, -1] - c[0, 0])
    abajo = np.linalg.norm(c[-1, -1] - c[-1, 0])
    izq = np.linalg.norm(c[-1, 0] - c[0, 0])
    der = np.linalg.norm(c[-1, -1] - c[0, -1])
    inclinacion = max(abs(1 - arriba / abajo), abs(1 - izq / der))
    return np.array([x, y, tamano, min(inclinacion * 3, 1.0)])


# ---------------------------------------------------------------- modo capturar

def capturar(args):
    import rclpy
    from cv_bridge import CvBridge
    from rclpy.node import Node
    from rclpy.qos import qos_profile_sensor_data
    from sensor_msgs.msg import Image

    if args.continuar:
        sesion = max(CARPETA_CAPTURAS.glob("2*"), default=None)
        if sesion is None:
            sys.exit("No hay una sesión anterior para continuar.")
    else:
        sesion = CARPETA_CAPTURAS / datetime.now().strftime("%Y%m%d_%H%M%S")
    sesion.mkdir(parents=True, exist_ok=True)

    # Poses ya guardadas en la sesión (para la grilla de cobertura y para no repetirlas)
    poses_previas, esquinas_previas = [], []
    for ruta in sorted(sesion.glob("left_*.png")):
        gris = cv2.imread(str(ruta), cv2.IMREAD_GRAYSCALE)
        gris_der = cv2.imread(str(ruta).replace("left_", "right_"), cv2.IMREAD_GRAYSCALE)
        ei, ed = detectar_rapido(gris), detectar_rapido(gris_der)
        if ei is not None:
            poses_previas.append(parametros_pose(ei, gris.shape[1], gris.shape[0]))
        if ei is not None and ed is not None:
            esquinas_previas.append((ruta.stem, refinar(gris, ei),
                                     mismo_orden(ei, refinar(gris_der, ed))))
    siguiente = 1 + max((int(r.stem.split("_")[1]) for r in sesion.glob("left_*.png")), default=-1)

    class Capturador(Node):
        def __init__(self):
            super().__init__("capturar_calibracion")
            self.bridge = CvBridge()
            self.ultimo = {"left": None, "right": None}
            for c in self.ultimo:
                self.create_subscription(Image, f"/{c}/image_raw",
                                         lambda m, c=c: self.ultimo.__setitem__(c, m),
                                         qos_profile_sensor_data)
            self.pub = self.create_publisher(Image, "/calibracion/vista", 1)
            self.poses = list(poses_previas)
            self.esquinas = list(esquinas_previas)
            self.referencia = None
            self.dy = None
            self.siguiente = siguiente
            self.anterior = None
            self.quieto = 0
            self.estado = "esperando imágenes"
            self.create_timer(0.15, self.procesar)
            self.get_logger().info(f"Guardando en {sesion}")

        def procesar(self):
            if None in self.ultimo.values():
                return
            ml, mr = self.ultimo["left"], self.ultimo["right"]
            tl = ml.header.stamp.sec + ml.header.stamp.nanosec * 1e-9
            tr = mr.header.stamp.sec + mr.header.stamp.nanosec * 1e-9
            izq = self.bridge.imgmsg_to_cv2(ml, "bgr8")
            der = self.bridge.imgmsg_to_cv2(mr, "bgr8")
            gi = cv2.cvtColor(izq, cv2.COLOR_BGR2GRAY)
            gd = cv2.cvtColor(der, cv2.COLOR_BGR2GRAY)
            alto, ancho = gi.shape

            ei, ed = detectar_rapido(gi), detectar_rapido(gd)
            if ei is None or ed is None:
                self.estado = "tablero no visible en " + (
                    "ambas" if ei is None and ed is None else "izquierda" if ei is None else "derecha")
                self.anterior, self.quieto = None, 0
            elif abs(tl - tr) > MAX_DESFASE_S:
                self.estado = f"cámaras desfasadas {abs(tl - tr) * 1000:.0f} ms"
            else:
                ed = mismo_orden(ei, ed)
                ei_ref, ed_ref = refinar(gi, ei), mismo_orden(ei, refinar(gd, ed))
                if self.referencia is None and len(self.esquinas) >= PARES_REFERENCIA:
                    self.armar_referencia(alto, ancho)
                self.dy = self.desalineacion(ei_ref, ed_ref)
                mov = np.inf if self.anterior is None else np.abs(ei - self.anterior).mean()
                self.anterior = ei
                self.quieto = self.quieto + 1 if mov < MAX_MOVIMIENTO_PX else 0
                pose = parametros_pose(ei, ancho, alto)
                nueva = all(np.linalg.norm(pose - p) > DISTANCIA_POSE_NUEVA for p in self.poses)
                if self.dy is not None and abs(self.dy) > MAX_DESALINEACION_PX:
                    self.estado = f"CAMARAS MOVIDAS! desalineacion {self.dy:+.1f} px - no se guarda"
                    self.get_logger().warn(self.estado, throttle_duration_sec=5.0)
                elif self.quieto < FRAMES_QUIETO:
                    self.estado = "quieto..."
                elif not nueva:
                    self.estado = "pose repetida: move el tablero"
                else:
                    n = self.siguiente
                    cv2.imwrite(str(sesion / f"left_{n:03d}.png"), izq)
                    cv2.imwrite(str(sesion / f"right_{n:03d}.png"), der)
                    self.poses.append(pose)
                    self.esquinas.append((f"left_{n:03d}", ei_ref, ed_ref))
                    self.siguiente += 1
                    self.quieto = 0
                    self.estado = f"GUARDADO par {len(self.poses)}"
                    self.get_logger().info(
                        f"par {len(self.poses)} (archivo {n:03d}): x={pose[0]:.2f} y={pose[1]:.2f} "
                        f"tamaño={pose[2]:.2f} inclinación={pose[3]:.2f}")
                cv2.drawChessboardCorners(izq, TABLERO, ei.reshape(-1, 1, 2), True)
                cv2.drawChessboardCorners(der, TABLERO, ed.reshape(-1, 1, 2), True)

            self.publicar_vista(izq, der)
            if len(self.poses) >= args.objetivo:
                self.get_logger().info(f"Objetivo alcanzado: {len(self.poses)} pares en {sesion}")
                raise SystemExit

        def armar_referencia(self, alto, ancho):
            c = calibrar(self.esquinas, (ancho, alto))
            r1, r2, p1, p2, *_ = cv2.stereoRectify(
                c["ki"], c["di"], c["kd"], c["dd"], (ancho, alto), c["r"], c["t"],
                flags=cv2.CALIB_ZERO_DISPARITY, alpha=0)
            self.referencia = (c, r1, r2, p1, p2)
            self.get_logger().info(
                f"Referencia de alineación con {len(self.esquinas)} pares (RMS estéreo {c['rms']:.2f} px). "
                "Desde ahora se vigila que las cámaras no se muevan.")

        def desalineacion(self, ei, ed):
            if self.referencia is None:
                return None
            c, r1, r2, p1, p2 = self.referencia
            ui = cv2.undistortPoints(ei.reshape(-1, 1, 2), c["ki"], c["di"], R=r1, P=p1).reshape(-1, 2)
            ud = cv2.undistortPoints(ed.reshape(-1, 1, 2), c["kd"], c["dd"], R=r2, P=p2).reshape(-1, 2)
            return float((ui[:, 1] - ud[:, 1]).mean())

        def publicar_vista(self, izq, der):
            alto, ancho = izq.shape[:2]
            # Cobertura: cuántos pares hay en cada celda de una grilla 3x3 (según la cámara izquierda)
            conteo = np.zeros((3, 3), int)
            for p in self.poses:
                conteo[min(int(p[1] * 3), 2), min(int(p[0] * 3), 2)] += 1
            capa = izq.copy()
            for fila in range(3):
                for col in range(3):
                    x0, y0 = col * ancho // 3, fila * alto // 3
                    color = (0, 180, 0) if conteo[fila, col] >= 3 else (0, 0, 200)
                    cv2.rectangle(capa, (x0, y0), (x0 + ancho // 3, y0 + alto // 3), color, -1)
                    cv2.putText(izq, str(conteo[fila, col]), (x0 + 8, y0 + 28),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.9, (255, 255, 255), 2)
            izq = cv2.addWeighted(capa, 0.25, izq, 0.75, 0)
            vista = np.hstack([izq, der])
            poses = np.array(self.poses) if self.poses else np.zeros((0, 4))
            cerca = int((poses[:, 2] > 0.45).sum()) if len(poses) else 0
            lejos = int((poses[:, 2] < 0.30).sum()) if len(poses) else 0
            incl = int((poses[:, 3] > 0.25).sum()) if len(poses) else 0
            alineacion = ("alineacion: se vigila desde el par " + str(PARES_REFERENCIA)
                          if self.referencia is None else
                          f"alineacion: {self.dy:+.2f} px" if self.dy is not None else "alineacion: OK")
            lineas = [f"Pares: {len(self.poses)}/{args.objetivo}   Estado: {self.estado}",
                      f"Cerca: {cerca}  Lejos: {lejos}  Inclinados: {incl}   {alineacion}"]
            cv2.rectangle(vista, (0, alto - 62), (vista.shape[1], alto), (0, 0, 0), -1)
            for i, texto in enumerate(lineas):
                cv2.putText(vista, sin_tildes(texto), (8, alto - 38 + i * 26), cv2.FONT_HERSHEY_SIMPLEX,
                            0.6, (255, 255, 255), 1)
            self.pub.publish(self.bridge.cv2_to_imgmsg(vista, "bgr8"))

    rclpy.init()
    nodo = Capturador()
    try:
        rclpy.spin(nodo)
    except (SystemExit, KeyboardInterrupt):
        pass
    finally:
        print(f"{len(nodo.poses)} pares guardados en {sesion}")
        nodo.destroy_node()
        rclpy.try_shutdown()


# ---------------------------------------------------------------- modo calcular

def cargar_pares(carpeta):
    pares = []
    for ruta_izq in sorted(carpeta.glob("left_*.png")):
        ruta_der = carpeta / ruta_izq.name.replace("left_", "right_")
        gi = cv2.imread(str(ruta_izq), cv2.IMREAD_GRAYSCALE)
        gd = cv2.imread(str(ruta_der), cv2.IMREAD_GRAYSCALE)
        if gi is None or gd is None:
            continue
        ei, ed = detectar_preciso(gi), detectar_preciso(gd)
        if ei is None or ed is None:
            print(f"  {ruta_izq.name}: tablero no detectado con precisión, se descarta")
            continue
        pares.append((ruta_izq.stem.split("_")[1], ei, mismo_orden(ei, ed)))
    return pares, gi.shape[::-1]


def calibrar(pares, tamano):
    obj = np.zeros((TABLERO[0] * TABLERO[1], 3), np.float32)
    obj[:, :2] = np.mgrid[0:TABLERO[0], 0:TABLERO[1]].T.reshape(-1, 2) * CUADRADO_M
    objs = [obj] * len(pares)
    pi = [p[1] for p in pares]
    pd = [p[2] for p in pares]
    rms_i, ki, di, _, _ = cv2.calibrateCamera(objs, pi, tamano, None, None)
    rms_d, kd, dd, _, _ = cv2.calibrateCamera(objs, pd, tamano, None, None)
    criterio = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 200, 1e-7)
    rms, ki, di, kd, dd, r, t, _, _, errores = cv2.stereoCalibrateExtended(
        objs, pi, pd, ki, di, kd, dd, tamano, None, None,
        flags=cv2.CALIB_USE_INTRINSIC_GUESS, criteria=criterio)
    return dict(rms=rms, rms_i=rms_i, rms_d=rms_d, ki=ki, di=di, kd=kd, dd=dd, r=r, t=t,
                errores=errores.max(axis=1))


def error_epipolar(pares, c, r1, r2, p1, p2):
    difs = []
    for _, ei, ed in pares:
        ui = cv2.undistortPoints(ei.reshape(-1, 1, 2), c["ki"], c["di"], R=r1, P=p1).reshape(-1, 2)
        ud = cv2.undistortPoints(ed.reshape(-1, 1, 2), c["kd"], c["dd"], R=r2, P=p2).reshape(-1, 2)
        difs.append(np.abs(ui[:, 1] - ud[:, 1]))
    difs = np.concatenate(difs)
    return difs.mean(), np.percentile(difs, 95)


def yaml_camera_info(nombre, tamano, k, d, r, p):
    def fila(m):
        return ", ".join(f"{v:.6f}" for v in np.asarray(m).ravel())
    return (f"image_width: {tamano[0]}\nimage_height: {tamano[1]}\ncamera_name: {nombre}\n"
            f"camera_matrix:\n  rows: 3\n  cols: 3\n  data: [{fila(k)}]\n"
            f"distortion_model: plumb_bob\n"
            f"distortion_coefficients:\n  rows: 1\n  cols: 5\n  data: [{fila(np.ravel(d)[:5])}]\n"
            f"rectification_matrix:\n  rows: 3\n  cols: 3\n  data: [{fila(r)}]\n"
            f"projection_matrix:\n  rows: 3\n  cols: 4\n  data: [{fila(p)}]\n")


def calcular(args):
    carpeta = Path(args.carpeta) if args.carpeta else max(CARPETA_CAPTURAS.glob("2*"), default=None)
    if carpeta is None or not carpeta.is_dir():
        sys.exit("No encuentro capturas. Corré primero el modo capturar.")
    print(f"Capturas: {carpeta}")
    pares, tamano = cargar_pares(carpeta)
    print(f"Pares con tablero detectado: {len(pares)}")
    if len(pares) < MIN_PARES:
        sys.exit(f"Hacen falta al menos {MIN_PARES} pares.")

    # Descartar iterativamente el par con más error mientras sea claramente peor que el resto
    descartados = []
    while True:
        c = calibrar(pares, tamano)
        peor = int(np.argmax(c["errores"]))
        limite = max(2.0 * np.median(c["errores"]), 0.3)
        if c["errores"][peor] <= limite or len(pares) <= MIN_PARES:
            break
        descartados.append((pares[peor][0], float(c["errores"][peor])))
        print(f"  descarto par {pares[peor][0]} (error {c['errores'][peor]:.2f} px > {limite:.2f})")
        pares.pop(peor)

    r1, r2, p1, p2, _, _, _ = cv2.stereoRectify(
        c["ki"], c["di"], c["kd"], c["dd"], tamano, c["r"], c["t"],
        flags=cv2.CALIB_ZERO_DISPARITY, alpha=0)
    epi_medio, epi_95 = error_epipolar(pares, c, r1, r2, p1, p2)
    base_mm = float(np.linalg.norm(c["t"])) * 1000
    fx = p1[0, 0]
    fov_h = 2 * np.degrees(np.arctan(tamano[0] / 2 / fx))
    fov_v = 2 * np.degrees(np.arctan(tamano[1] / 2 / p1[1, 1]))

    reporte = "\n".join([
        f"Calibración estéreo {datetime.now():%Y-%m-%d %H:%M}  (capturas: {carpeta.name})",
        f"Tablero {TABLERO[0]}x{TABLERO[1]} esquinas, cuadrado {CUADRADO_M * 1000:.1f} mm",
        "Cámaras (config/camaras.yaml al calcular): "
        f"left = cam {CONFIG_CAMARAS['left']['indice']} foco {CONFIG_CAMARAS['left']['foco']}, "
        f"right = cam {CONFIG_CAMARAS['right']['indice']} foco {CONFIG_CAMARAS['right']['foco']}, "
        f"modo {CONFIG_CAMARAS['modo_sensor']}",
        f"Pares usados: {len(pares)}   descartados: {len(descartados)} {descartados}",
        f"RMS mono  izquierda: {c['rms_i']:.3f} px   derecha: {c['rms_d']:.3f} px",
        f"RMS estéreo: {c['rms']:.3f} px",
        f"Error epipolar (diferencia vertical tras rectificar): medio {epi_medio:.3f} px, p95 {epi_95:.3f} px",
        f"Baseline: {base_mm:.1f} mm",
        f"fx rectificado: {fx:.1f} px   FOV rectificado: {fov_h:.1f}° x {fov_v:.1f}°",
        f"Z por 1 px de disparidad: a 0.45 m {0.45 ** 2 / (fx * base_mm / 1000) * 1000:.1f} mm, "
        f"a 0.55 m {0.55 ** 2 / (fx * base_mm / 1000) * 1000:.1f} mm, "
        f"a 0.70 m {0.70 ** 2 / (fx * base_mm / 1000) * 1000:.1f} mm",
    ])
    print("\n" + reporte)

    salida = Path(args.salida) if args.salida else CARPETA_SALIDA
    salida.mkdir(parents=True, exist_ok=True)
    (salida / "left.yaml").write_text(yaml_camera_info("left", tamano, c["ki"], c["di"], r1, p1))
    (salida / "right.yaml").write_text(yaml_camera_info("right", tamano, c["kd"], c["dd"], r2, p2))
    (salida / "reporte.txt").write_text(reporte + "\n")
    print(f"\nEscrito en {salida}/ (left.yaml, right.yaml, reporte.txt)")


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="modo", required=True)
    p_cap = sub.add_parser("capturar")
    p_cap.add_argument("--objetivo", type=int, default=40)
    p_cap.add_argument("--continuar", action="store_true",
                       help="agregar pares a la última sesión en lugar de crear una nueva")
    p_calc = sub.add_parser("calcular")
    p_calc.add_argument("--carpeta")
    p_calc.add_argument("--salida", help="carpeta de salida (por defecto, la de config/camaras.yaml)")
    args = parser.parse_args()
    capturar(args) if args.modo == "capturar" else calcular(args)


if __name__ == "__main__":
    main()
