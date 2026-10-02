#!/usr/bin/env python3
"""Guía para ubicar el limón y ensayo de /limon/posicion contra la cinta métrica.

Con scripts/start_limon.sh corriendo (modelo limon). Publica /limon/guia, la imagen del detector
(izquierda rectificada, con las cajas de YOLO) con:
  - la zona ciega sombreada: a la izquierda de min_disparity + rango + media ventana de BM no hay
    disparidad, así que un limón ahí se detecta pero no se localiza;
  - una mira en el eje óptico de la cámara izquierda rectificada (cx, cy de camera_info);
  - la última /limon/posicion y cuánto mover el limón para centrarlo en la mira.
Con --distancias, pide el limón en cada distancia de la cinta y registra la mediana de Z cuando
queda centrado (< 1,5 cm del eje) y estable. La cinta va desde el frente de la lente IZQUIERDA
hasta la cara del limón que mira a las cámaras: /limon/posicion es esa superficie, no el centro.

Uso: python3 guia_limon.py [--distancias 400 550 700 900]   (distancias en mm)
"""

import argparse
import sys
import time
from pathlib import Path

import cv2
import numpy as np
import rclpy
from cv_bridge import CvBridge
from geometry_msgs.msg import PointStamped
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from sensor_msgs.msg import CameraInfo, Image
from stereo_msgs.msg import DisparityImage
from vision_msgs.msg import Detection2DArray

sys.path.insert(0, str(Path(__file__).resolve().parent))
from calibrar_estereo import sin_tildes  # noqa: E402

VENTANA_BM = 15            # correlation_window_size de stereo_image_proc (valor por defecto)
VIGENCIA_S = 0.6           # una posición o detección más vieja que esto ya no cuenta
MAX_DESCENTRADO_M = 0.015  # modo guiado: limón a menos de 1,5 cm del eje
MUESTRAS_ESTABLE = 10      # posiciones seguidas (~3-4 s a 2-4 Hz)
MAX_RUIDO_Z_M = 0.004      # desvío de Z entre esas muestras para considerarlo quieto
SEPARACION_PASO_M = 0.05   # cuánto tiene que cambiar Z para registrar el paso siguiente
MAX_HUECO_S = 1.0          # si entre dos posiciones pasa más que esto, la ventana arranca de nuevo


class GuiaLimon(Node):
    def __init__(self, distancias_mm):
        super().__init__("guia_limon")
        self.bridge = CvBridge()
        self.cx = self.cy = None
        self.limite_u = None         # primera columna con disparidad
        self.texto_rango = ""
        self.pos = None              # (instante, x, y, z)
        self.dets = (0.0, [])        # (instante, centros u de las cajas)
        self.ventana = []
        self.stamp_anterior = None
        self.distancias = [d / 1000 for d in distancias_mm]
        self.resultados = []
        self.create_subscription(CameraInfo, "/left/camera_info", self.al_info, 10)
        self.create_subscription(DisparityImage, "/disparity", self.al_disparidad, 10)
        self.create_subscription(Detection2DArray, "/yolo/detecciones", self.al_detecciones, 10)
        self.create_subscription(PointStamped, "/limon/posicion", self.al_posicion, 10)
        self.create_subscription(Image, "/yolo/left/image_annotated", self.al_imagen,
                                 qos_profile_sensor_data)
        self.pub = self.create_publisher(Image, "/limon/guia", 1)
        self.get_logger().info("Esperando /yolo/left/image_annotated, /disparity y /limon/posicion")

    def al_info(self, msg):
        self.cx, self.cy = msg.p[2], msg.p[6]

    def al_disparidad(self, msg):
        rango = msg.max_disparity - msg.min_disparity + 1
        self.limite_u = int(msg.min_disparity + rango - 1 + VENTANA_BM // 2)
        z_cerca, z_lejos = msg.f * msg.t / msg.max_disparity, msg.f * msg.t / msg.min_disparity
        self.texto_rango = f"{z_cerca * 100:.0f}-{z_lejos * 100:.0f} cm"

    def al_detecciones(self, msg):
        self.dets = (time.monotonic(), [d.bbox.center.position.x for d in msg.detections])

    def al_posicion(self, msg):
        x, y, z = msg.point.x, msg.point.y, msg.point.z
        self.pos = (time.monotonic(), x, y, z)
        if not self.distancias or self.paso() is None:
            return
        # Por el stamp de la imagen: si el limón se perdió un rato, no mezclar muestras de antes y de después
        stamp = msg.header.stamp.sec + msg.header.stamp.nanosec * 1e-9
        continua = self.stamp_anterior is not None and 0 < stamp - self.stamp_anterior <= MAX_HUECO_S
        self.stamp_anterior = stamp
        centrado = np.hypot(x, y) < MAX_DESCENTRADO_M
        lejos_del_anterior = not self.resultados or abs(z - self.resultados[-1][1]) > SEPARACION_PASO_M
        if not (centrado and lejos_del_anterior):
            self.ventana = []
        else:
            self.ventana = (self.ventana if continua else []) + [z]
        if len(self.ventana) >= MUESTRAS_ESTABLE:
            ultimas = np.array(self.ventana[-MUESTRAS_ESTABLE:])
            if ultimas.std() < MAX_RUIDO_Z_M:
                self.registrar(float(np.median(ultimas)), float(ultimas.std()))
                self.ventana = []

    def registrar(self, z, ruido):
        cinta = self.paso()
        self.resultados.append((cinta, z))
        self.get_logger().info(f"MEDICION {len(self.resultados)}: cinta {cinta * 1000:.0f} mm, "
                               f"estéreo {z * 1000:.1f} mm (±{ruido * 1000:.1f}) -> error "
                               f"{(z - cinta) * 1000:+.1f} mm ({(z - cinta) / cinta * 100:+.2f}%)")
        if self.paso() is None:
            filas = [f"  {c * 1000:6.0f} | {e * 1000:7.1f} | {(e - c) * 1000:+7.1f} | {(e - c) / c * 100:+6.2f}%"
                     for c, e in self.resultados]
            errores = np.array([e - c for c, e in self.resultados])
            self.get_logger().info("\nRESUMEN LIMON (mm)\n   cinta | estéreo |  error  |  error\n"
                                   + "\n".join(filas)
                                   + f"\nerror medio {errores.mean() * 1000:+.1f} mm, "
                                   f"dispersión {errores.std() * 1000:.1f} mm")

    def paso(self):
        """Distancia de cinta pedida ahora [m], o None si ya se midieron todas."""
        return self.distancias[len(self.resultados)] if len(self.resultados) < len(self.distancias) else None

    def al_imagen(self, msg):
        img = self.bridge.imgmsg_to_cv2(msg, "bgr8")
        alto, ancho = img.shape[:2]
        ahora = time.monotonic()
        texto = []

        if self.limite_u is not None:
            capa = img.copy()
            cv2.rectangle(capa, (0, 0), (self.limite_u, alto), (0, 0, 0), -1)
            img = cv2.addWeighted(capa, 0.55, img, 0.45, 0)
            cv2.line(img, (self.limite_u, 0), (self.limite_u, alto), (0, 0, 255), 2)
            cv2.putText(img, "ZONA CIEGA", (8, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)
        if self.cx is not None:
            x, y = int(round(self.cx)), int(round(self.cy))
            cv2.circle(img, (x, y), 14, (0, 255, 255), 2)
            cv2.line(img, (x - 24, y), (x + 24, y), (0, 255, 255), 1)
            cv2.line(img, (x, y - 24), (x, y + 24), (0, 255, 255), 1)

        if self.distancias and self.paso() is not None:
            texto.append(f"Paso {len(self.resultados) + 1}/{len(self.distancias)}: limon a "
                         f"{self.paso() * 1000:.0f} mm de la lente izquierda (cinta)")
        elif self.distancias:
            texto.append("ensayo terminado: Ctrl+C")

        if self.pos is not None and ahora - self.pos[0] < VIGENCIA_S:
            _, px, py, pz = self.pos
            texto.append(f"Z {pz * 1000:6.1f} mm   x {px * 100:+.1f} cm   y {py * 100:+.1f} cm")
            if np.hypot(px, py) < MAX_DESCENTRADO_M:
                estado = "centrado OK" if not self.distancias else \
                    f"centrado OK - quieto... {len(self.ventana)}/{MUESTRAS_ESTABLE}"
                texto.append(estado)
            else:
                partes = []
                if abs(px) >= MAX_DESCENTRADO_M / 2:
                    partes.append(f"{abs(px) * 100:.1f} cm a la {'izquierda' if px > 0 else 'derecha'}")
                if abs(py) >= MAX_DESCENTRADO_M / 2:
                    partes.append(f"{abs(py) * 100:.1f} cm {'arriba' if py > 0 else 'abajo'}")
                texto.append("mover (en la imagen): " + ", ".join(partes))
        else:
            hay_det = ahora - self.dets[0] < VIGENCIA_S and self.dets[1]
            if not hay_det:
                texto.append("YOLO no ve el limon")
            elif self.limite_u is not None and all(u < self.limite_u for u in self.dets[1]):
                texto.append("limon en la ZONA CIEGA: movelo a la derecha de la imagen")
            else:
                texto.append(f"detectado sin distancia: fuera de {self.texto_rango} o tapado")

        cv2.rectangle(img, (0, alto - 30 * len(texto) - 10), (ancho, alto), (0, 0, 0), -1)
        for i, t in enumerate(texto):
            cv2.putText(img, sin_tildes(t), (8, alto - 30 * (len(texto) - i) + 12),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1)
        self.pub.publish(self.bridge.cv2_to_imgmsg(img, "bgr8"))


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--distancias", type=float, nargs="+", default=[],
                        help="distancias de cinta en mm, en el orden en que se van a poner")
    args = parser.parse_args()
    rclpy.init()
    nodo = GuiaLimon(args.distancias)
    try:
        rclpy.spin(nodo)
    except KeyboardInterrupt:
        pass
    finally:
        nodo.destroy_node()
        rclpy.try_shutdown()


if __name__ == "__main__":
    main()
