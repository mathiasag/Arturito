#!/usr/bin/env python3
"""Ensayo de profundidad con el tablero: triangula sus esquinas con la calibración estéreo.

Con las cámaras corriendo (scripts/start_cameras.sh), cada vez que el tablero queda quieto
~1.5 s registra una MEDICIÓN con:
  - Z: profundidad del centro del tablero (perpendicular al plano de las cámaras), para
    comparar con la cinta métrica.
  - cuadrado: tamaño medido en 3D de los cuadrados (real: 25.0 mm). Controla la escala sin
    depender de la cinta.
  - planitud: cuánto se apartan las esquinas de un plano (tablero curvado o mala calibración).
  - dy: desalineación vertical entre cámaras (si crece, las cámaras se movieron).
Publica /profundidad/vista para verlo en el navegador (web_video_server).

Guía para ubicar el tablero: una mira marca el eje óptico de la cámara izquierda (la línea sobre la que
se mide Z) y una flecha va del centro del tablero a la mira, con cuánto moverlo y cuánto está girado.
Con --distancias, pide el tablero en cada distancia de la cinta (medida desde el frente de la lente
IZQUIERDA, a lo largo del eje) y solo registra con el tablero centrado y de frente; al final, la tabla
de errores contra la cinta.

Uso: python3 medir_profundidad_tablero.py [--calibracion config/<carpeta>] [--distancias 400 550 700 900]
     (calibración por defecto: la de config/camaras.yaml; distancias en mm)
"""

import argparse
import sys
from pathlib import Path

import cv2
import numpy as np
import rclpy
import yaml
from cv_bridge import CvBridge
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from sensor_msgs.msg import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from calibrar_estereo import (CARPETA_SALIDA, CUADRADO_M, MAX_DESFASE_S, TABLERO,  # noqa: E402
                              detectar_rapido, mismo_orden, refinar, sin_tildes)

FRAMES_QUIETO = 10        # ~1.5 s con el timer de 0.15 s
MAX_MOVIMIENTO_PX = 0.8
MOVIMIENTO_NUEVA_PX = 15  # cuánto hay que mover el tablero para registrar otra medición
SEPARACION_PASO_M = 0.05  # modo guiado: cambio de Z para registrar el paso siguiente (de 550 a 700 mm
                          # centrado, las esquinas se corren solo ~11 px: no alcanza el criterio en px)
MAX_DESCENTRADO_M = 0.010  # modo guiado: centro del tablero a menos de 1 cm del eje
MAX_GIRO_GRADOS = 5.0      # modo guiado: tablero de frente a las cámaras
Z_MIRA_M = 0.6             # el eje se dibuja proyectando un punto a esta distancia (casi no cambia con Z)


def cargar_camara(ruta):
    d = yaml.safe_load(Path(ruta).read_text())
    k = np.array(d["camera_matrix"]["data"]).reshape(3, 3)
    dist = np.array(d["distortion_coefficients"]["data"])
    r = np.array(d["rectification_matrix"]["data"]).reshape(3, 3)
    p = np.array(d["projection_matrix"]["data"]).reshape(3, 4)
    return k, dist, r, p


class MedidorTablero(Node):
    def __init__(self, carpeta, distancias_mm=()):
        super().__init__("medir_profundidad_tablero")
        self.izq = cargar_camara(carpeta / "left.yaml")
        self.der = cargar_camara(carpeta / "right.yaml")
        p1, p2 = self.izq[3], self.der[3]
        self.fx, self.fy, self.cx, self.cy = p1[0, 0], p1[1, 1], p1[0, 2], p1[1, 2]
        self.base = -p2[0, 3] / p2[0, 0]
        # Eje óptico de la cámara izquierda rectificada, llevado a la imagen cruda que se muestra
        k, dist, r, _ = self.izq
        punto = r.T @ np.array([0.0, 0.0, Z_MIRA_M])
        self.mira = cv2.projectPoints(punto.reshape(1, 3), np.zeros(3), np.zeros(3), k, dist)[0].reshape(2)
        self.distancias = [d / 1000 for d in distancias_mm]
        self.resultados = []
        self.bridge = CvBridge()
        self.ultimo = {"left": None, "right": None}
        for c in self.ultimo:
            self.create_subscription(Image, f"/{c}/image_raw",
                                     lambda m, c=c: self.ultimo.__setitem__(c, m),
                                     qos_profile_sensor_data)
        self.pub = self.create_publisher(Image, "/profundidad/vista", 1)
        self.anterior = None
        self.ventana = []           # métricas de los frames con el tablero quieto
        self.ultima_medicion = None  # esquinas de la última medición registrada
        self.mediciones = 0
        self.texto = ["esperando el tablero"]
        self.create_timer(0.15, self.procesar)
        self.get_logger().info(
            f"Calibración {carpeta.name}: fx={self.fx:.1f} px, baseline={self.base * 1000:.1f} mm")

    def rectificar(self, puntos, cam):
        k, dist, r, p = cam
        return cv2.undistortPoints(puntos.reshape(-1, 1, 2), k, dist, R=r, P=p).reshape(-1, 2)

    def triangular(self, ei, ed):
        ui, ud = self.rectificar(ei, self.izq), self.rectificar(ed, self.der)
        disparidad = ui[:, 0] - ud[:, 0]
        z = self.fx * self.base / disparidad
        x = (ui[:, 0] - self.cx) * z / self.fx
        y = (ui[:, 1] - self.cy) * z / self.fy
        return np.column_stack([x, y, z]), float((ui[:, 1] - ud[:, 1]).mean())

    def metricas(self, puntos, dy):
        grilla = puntos.reshape(TABLERO[1], TABLERO[0], 3)
        lados = np.concatenate([
            np.linalg.norm(np.diff(grilla, axis=1), axis=2).ravel(),
            np.linalg.norm(np.diff(grilla, axis=0), axis=2).ravel()])
        centro = puntos.mean(axis=0)
        _, _, vt = np.linalg.svd(puntos - centro)
        planitud = np.abs((puntos - centro) @ vt[2]).std()
        normal = vt[2] if vt[2][2] > 0 else -vt[2]
        giro_h = np.degrees(np.arctan2(normal[0], normal[2]))  # alrededor del eje vertical
        giro_v = np.degrees(np.arctan2(normal[1], normal[2]))  # alrededor del eje horizontal
        return np.array([centro[2], centro[0], centro[1], lados.mean(), lados.std(), planitud, dy,
                         giro_h, giro_v])

    def procesar(self):
        if None in self.ultimo.values():
            return
        ml, mr = self.ultimo["left"], self.ultimo["right"]
        desfase = abs((ml.header.stamp.sec - mr.header.stamp.sec)
                      + (ml.header.stamp.nanosec - mr.header.stamp.nanosec) * 1e-9)
        izq = self.bridge.imgmsg_to_cv2(ml, "bgr8")
        gi = cv2.cvtColor(izq, cv2.COLOR_BGR2GRAY)
        gd = cv2.cvtColor(self.bridge.imgmsg_to_cv2(mr, "bgr8"), cv2.COLOR_BGR2GRAY)
        ei, ed = detectar_rapido(gi), detectar_rapido(gd)

        if ei is None or ed is None:
            self.texto = ["tablero no visible en " + (
                "ambas" if ei is None and ed is None else "izquierda" if ei is None else "derecha")]
            self.anterior, self.ventana = None, []
        elif desfase > MAX_DESFASE_S:
            self.texto = [f"camaras desfasadas {desfase * 1000:.0f} ms"]
        else:
            ei = refinar(gi, ei)
            ed = mismo_orden(ei, refinar(gd, ed))
            m = self.metricas(*self.triangular(ei, ed))
            mov = np.inf if self.anterior is None else np.abs(ei - self.anterior).mean()
            self.anterior = ei
            self.ventana = self.ventana + [m] if mov < MAX_MOVIMIENTO_PX else [m]
            self.texto = [f"Z {m[0] * 1000:6.1f} mm   cuadrado {m[3] * 1000:5.2f} mm   dy {m[6]:+.2f} px"]
            ubicado = self.guiar(izq, ei, m)

            if self.distancias:
                movido = not self.resultados or abs(m[0] - self.resultados[-1][1]) > SEPARACION_PASO_M
            else:
                movido = (self.ultima_medicion is None
                          or np.abs(ei - self.ultima_medicion).mean() > MOVIMIENTO_NUEVA_PX)
            if self.distancias and self.paso() is None:
                self.texto.append("ensayo terminado: Ctrl+C")
            elif self.distancias and not ubicado:
                self.ventana = []
            elif len(self.ventana) >= FRAMES_QUIETO and movido:
                self.registrar(np.mean(self.ventana, axis=0), np.std([v[0] for v in self.ventana]))
                self.ultima_medicion = ei
            elif not movido:
                self.texto.append(f"medicion {self.mediciones} registrada: mover el tablero")
            else:
                self.texto.append(f"quieto... {len(self.ventana)}/{FRAMES_QUIETO}")
            cv2.drawChessboardCorners(izq, TABLERO, ei.reshape(-1, 1, 2), True)

        self.dibujar_mira(izq)
        if self.distancias and self.paso() is not None:
            self.texto.insert(0, f"Paso {len(self.resultados) + 1}/{len(self.distancias)}: tablero a "
                                 f"{self.paso() * 1000:.0f} mm de la lente izquierda (cinta)")
        alto = izq.shape[0]
        cv2.rectangle(izq, (0, alto - 30 * len(self.texto) - 10), (izq.shape[1], alto), (0, 0, 0), -1)
        for i, t in enumerate(self.texto):
            cv2.putText(izq, sin_tildes(t), (8, alto - 30 * (len(self.texto) - i) + 12),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1)
        self.pub.publish(self.bridge.cv2_to_imgmsg(izq, "bgr8"))

    def registrar(self, m, ruido_z):
        self.mediciones += 1
        error_cuadrado = (m[3] - CUADRADO_M) / CUADRADO_M * 100
        self.get_logger().info(
            f"MEDICION {self.mediciones}: Z={m[0] * 1000:.1f} mm (ruido ±{ruido_z * 1000:.1f}) "
            f"X={m[1] * 1000:+.0f} Y={m[2] * 1000:+.0f} mm | cuadrado {m[3] * 1000:.2f} mm "
            f"({error_cuadrado:+.2f}%, ±{m[4] * 1000:.2f}) | planitud {m[5] * 1000:.2f} mm | dy {m[6]:+.2f} px "
            f"| giro {m[7]:+.1f}°/{m[8]:+.1f}°")
        if self.distancias and self.paso() is not None:
            cinta = self.paso()
            self.resultados.append((cinta, m[0], m[3]))
            self.get_logger().info(f"  cinta {cinta * 1000:.0f} mm -> error {(m[0] - cinta) * 1000:+.1f} mm "
                                   f"({(m[0] - cinta) / cinta * 100:+.2f}%)")
            if self.paso() is None:
                self.resumen()

    def paso(self):
        """Distancia de cinta pedida ahora [m], o None si ya se midieron todas."""
        return self.distancias[len(self.resultados)] if len(self.resultados) < len(self.distancias) else None

    def resumen(self):
        filas = [f"  {c * 1000:6.0f} | {z * 1000:7.1f} | {(z - c) * 1000:+7.1f} | {(z - c) / c * 100:+6.2f}% | "
                 f"{q * 1000:5.2f}" for c, z, q in self.resultados]
        errores = np.array([z - c for c, z, _ in self.resultados])
        self.get_logger().info("\nRESUMEN (mm)\n   cinta | estéreo |  error  |  error  | cuadrado\n"
                               + "\n".join(filas)
                               + f"\nerror medio {errores.mean() * 1000:+.1f} mm (desfase constante: origen "
                               f"de la cinta), dispersión {errores.std() * 1000:.1f} mm")

    def dibujar_mira(self, img):
        x, y = (int(round(v)) for v in self.mira)
        cv2.circle(img, (x, y), 14, (0, 255, 255), 2)
        cv2.line(img, (x - 24, y), (x + 24, y), (0, 255, 255), 1)
        cv2.line(img, (x, y - 24), (x, y + 24), (0, 255, 255), 1)

    def guiar(self, img, esquinas, m):
        """Flecha del centro del tablero a la mira e indicaciones; True si está centrado y de frente."""
        centro = esquinas.mean(axis=0)
        z = m[0]
        # Descentrado en metros, en el plano del tablero (x: derecha de la imagen, y: abajo)
        dx = -m[1]
        dy = -m[2]
        centrado = np.hypot(dx, dy) < MAX_DESCENTRADO_M
        de_frente = max(abs(m[7]), abs(m[8])) < MAX_GIRO_GRADOS
        color = (0, 200, 0) if centrado else (0, 0, 255)
        cv2.arrowedLine(img, tuple(int(v) for v in centro), tuple(int(v) for v in self.mira), color, 2,
                        tipLength=0.15)
        cv2.circle(img, tuple(int(v) for v in centro), 5, color, -1)
        if centrado:
            mover = "centrado OK"
        else:
            partes = []
            if abs(dx) >= MAX_DESCENTRADO_M / 2:
                partes.append(f"{abs(dx) * 100:.1f} cm a la {'derecha' if dx > 0 else 'izquierda'}")
            if abs(dy) >= MAX_DESCENTRADO_M / 2:
                partes.append(f"{abs(dy) * 100:.1f} cm {'abajo' if dy > 0 else 'arriba'}")
            mover = "mover (en la imagen): " + ", ".join(partes)
        giro = "de frente OK" if de_frente else f"girar: {m[7]:+.0f} grados horiz, {m[8]:+.0f} vert"
        self.texto += [mover, giro]
        return centrado and de_frente


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--calibracion", default=str(CARPETA_SALIDA),
                        help="por defecto, la de config/camaras.yaml")
    parser.add_argument("--distancias", type=float, nargs="+", default=[],
                        help="distancias de cinta en mm, en el orden en que se van a poner")
    args = parser.parse_args()
    rclpy.init()
    nodo = MedidorTablero(Path(args.calibracion), args.distancias)
    try:
        rclpy.spin(nodo)
    except KeyboardInterrupt:
        pass
    finally:
        nodo.destroy_node()
        rclpy.try_shutdown()


if __name__ == "__main__":
    main()
