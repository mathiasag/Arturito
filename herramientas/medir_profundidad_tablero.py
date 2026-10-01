#!/usr/bin/env python3
"""Ensayo de profundidad con el tablero: triangula sus esquinas con la calibración estéreo.

Con las cámaras corriendo (scripts/start_cameras_full.sh), cada vez que el tablero queda quieto
~1.5 s registra una MEDICIÓN con:
  - Z: profundidad del centro del tablero (perpendicular al plano de las cámaras), para
    comparar con la cinta métrica.
  - cuadrado: tamaño medido en 3D de los cuadrados (real: 25.0 mm). Controla la escala sin
    depender de la cinta.
  - planitud: cuánto se apartan las esquinas de un plano (tablero curvado o mala calibración).
  - dy: desalineación vertical entre cámaras (si crece, las cámaras se movieron).
Publica /profundidad/vista para verlo en el navegador (web_video_server).

Uso: python3 medir_profundidad_tablero.py [--calibracion config/<carpeta>]  (por defecto, la de config/camaras.yaml)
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


def cargar_camara(ruta):
    d = yaml.safe_load(Path(ruta).read_text())
    k = np.array(d["camera_matrix"]["data"]).reshape(3, 3)
    dist = np.array(d["distortion_coefficients"]["data"])
    r = np.array(d["rectification_matrix"]["data"]).reshape(3, 3)
    p = np.array(d["projection_matrix"]["data"]).reshape(3, 4)
    return k, dist, r, p


class MedidorTablero(Node):
    def __init__(self, carpeta):
        super().__init__("medir_profundidad_tablero")
        self.izq = cargar_camara(carpeta / "left.yaml")
        self.der = cargar_camara(carpeta / "right.yaml")
        p1, p2 = self.izq[3], self.der[3]
        self.fx, self.fy, self.cx, self.cy = p1[0, 0], p1[1, 1], p1[0, 2], p1[1, 2]
        self.base = -p2[0, 3] / p2[0, 0]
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
        return np.array([centro[2], centro[0], centro[1], lados.mean(), lados.std(), planitud, dy])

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

            movido = (self.ultima_medicion is None
                      or np.abs(ei - self.ultima_medicion).mean() > MOVIMIENTO_NUEVA_PX)
            if len(self.ventana) >= FRAMES_QUIETO and movido:
                self.registrar(np.mean(self.ventana, axis=0), np.std([v[0] for v in self.ventana]))
                self.ultima_medicion = ei
            elif not movido:
                self.texto.append(f"medicion {self.mediciones} registrada: mover el tablero")
            else:
                self.texto.append(f"quieto... {len(self.ventana)}/{FRAMES_QUIETO}")
            cv2.drawChessboardCorners(izq, TABLERO, ei.reshape(-1, 1, 2), True)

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
            f"({error_cuadrado:+.2f}%, ±{m[4] * 1000:.2f}) | planitud {m[5] * 1000:.2f} mm | dy {m[6]:+.2f} px")


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--calibracion", default=str(CARPETA_SALIDA),
                        help="por defecto, la de config/camaras.yaml")
    args = parser.parse_args()
    rclpy.init()
    nodo = MedidorTablero(Path(args.calibracion))
    try:
        rclpy.spin(nodo)
    except KeyboardInterrupt:
        pass
    finally:
        nodo.destroy_node()
        rclpy.try_shutdown()


if __name__ == "__main__":
    main()
