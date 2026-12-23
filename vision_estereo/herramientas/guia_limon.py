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
Con --puntos Z,X (mm) pide además un desplazamiento lateral X respecto del eje (positivo = a la
derecha en la imagen), medido con una regla perpendicular a la cinta en la marca Z; la mira se
corre a ese objetivo solo como referencia: el limón se ubica con la regla, no con la mira (si se lo
lleva a la mira, X queda medido contra el propio estéreo), así que en X se tolera hasta MAX_LATERAL_M.

Con --campo (limón en un arbusto, junto con --distancias): acepta el limón en cualquier lugar de la
imagen, tolera MAX_DISTANCIA_CAMPO_M en Z y anota en cada distancia en qué % de las imágenes lo detectó
YOLO, con qué confianza y en qué % salió la posición.

Uso: python3 guia_limon.py [--distancias 400 550 700 900] [--puntos 550,-150 550,100 ...] [--campo]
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
MAX_DESCENTRADO_M = 0.015  # modo guiado: limón a menos de 1,5 cm del eje (y en altura siempre)
MAX_LATERAL_M = 0.04       # objetivos fuera del eje: tolerancia en X, para que mande la regla
MAX_DISTANCIA_M = 0.05     # tolerancia en Z: evita registrar mientras se acomoda el limón (errores reales ~1-2 cm)
MAX_DISTANCIA_CAMPO_M = 0.10  # en el arbusto el error puede ser mayor (hojas): se tolera más para verlo
MUESTRAS_ESTABLE = 10      # posiciones seguidas (~3-4 s a 2-4 Hz)
MAX_RUIDO_Z_M = 0.004      # desvío de Z entre esas muestras para considerarlo quieto
SEPARACION_PASO_M = 0.05   # cuánto tiene que moverse el limón (en x-z) para registrar el paso siguiente
MAX_HUECO_S = 1.0          # si entre dos posiciones pasa más que esto, la ventana arranca de nuevo


class GuiaLimon(Node):
    def __init__(self, objetivos_mm, campo=False):
        super().__init__("guia_limon")
        self.bridge = CvBridge()
        self.f = self.cx = self.cy = None
        self.limite_u = None         # primera columna con disparidad
        self.texto_rango = ""
        self.pos = None              # (instante, x, y, z)
        self.dets = (0.0, [])        # (instante, centros u de las cajas)
        self.ventana = []
        self.stamp_anterior = None
        self.objetivos = [(z / 1000, x / 1000) for z, x in objetivos_mm]  # (z, x) en m
        self.campo = campo
        self.max_z = MAX_DISTANCIA_CAMPO_M if campo else MAX_DISTANCIA_M
        self.conf_actual = None
        self.reiniciar_estadisticas()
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
        self.f, self.cx, self.cy = msg.p[0], msg.p[2], msg.p[6]

    def al_disparidad(self, msg):
        rango = msg.max_disparity - msg.min_disparity + 1
        self.limite_u = int(msg.min_disparity + rango - 1 + VENTANA_BM // 2)
        z_cerca, z_lejos = msg.f * msg.t / msg.max_disparity, msg.f * msg.t / msg.min_disparity
        self.texto_rango = f"{z_cerca * 100:.0f}-{z_lejos * 100:.0f} cm"

    def reiniciar_estadisticas(self):
        self.est = {"imagenes": 0, "con_limon": 0, "confianzas": [], "posiciones": 0}

    def al_detecciones(self, msg):
        self.dets = (time.monotonic(), [d.bbox.center.position.x for d in msg.detections])
        puntajes = [d.results[0].hypothesis.score for d in msg.detections if d.results]
        self.conf_actual = max(puntajes) if puntajes else None
        self.est["imagenes"] += 1
        if puntajes:
            self.est["con_limon"] += 1
            self.est["confianzas"].append(max(puntajes))

    def al_posicion(self, msg):
        x, y, z = msg.point.x, msg.point.y, msg.point.z
        self.pos = (time.monotonic(), x, y, z)
        self.est["posiciones"] += 1
        if not self.objetivos or self.paso() is None:
            return
        # Por el stamp de la imagen: si el limón se perdió un rato, no mezclar muestras de antes y de después
        stamp = msg.header.stamp.sec + msg.header.stamp.nanosec * 1e-9
        continua = self.stamp_anterior is not None and 0 < stamp - self.stamp_anterior <= MAX_HUECO_S
        self.stamp_anterior = stamp
        z_obj, x_obj = self.paso()
        en_objetivo = abs(z - z_obj) < self.max_z and (
            self.campo or (abs(y) < MAX_DESCENTRADO_M and abs(x - x_obj) < self.tolerancia_x(x_obj)))
        lejos_del_anterior = (not self.resultados
                              or np.hypot(z - self.resultados[-1][2], x - self.resultados[-1][3])
                              > SEPARACION_PASO_M)
        if not (en_objetivo and lejos_del_anterior):
            self.ventana = []
        else:
            self.ventana = (self.ventana if continua else []) + [(z, x)]
        if len(self.ventana) >= MUESTRAS_ESTABLE:
            ultimas = np.array(self.ventana[-MUESTRAS_ESTABLE:])
            if ultimas[:, 0].std() < MAX_RUIDO_Z_M:
                self.registrar(*np.median(ultimas, axis=0), ultimas[:, 0].std())
                self.ventana = []

    def registrar(self, z, x, ruido):
        z_cinta, x_cinta = self.paso()
        self.resultados.append((z_cinta, x_cinta, float(z), float(x)))
        self.get_logger().info(
            f"MEDICION {len(self.resultados)}: cinta Z {z_cinta * 1000:.0f} X {x_cinta * 1000:+.0f} mm, "
            f"estéreo Z {z * 1000:.1f} (±{ruido * 1000:.1f}) X {x * 1000:+.1f} mm -> error "
            f"Z {(z - z_cinta) * 1000:+.1f} mm ({(z - z_cinta) / z_cinta * 100:+.2f}%), "
            f"X {(x - x_cinta) * 1000:+.1f} mm")
        if self.campo:
            e = self.est
            det = e["con_limon"] / max(e["imagenes"], 1) * 100
            conf = float(np.mean(e["confianzas"])) if e["confianzas"] else 0.0
            pos = e["posiciones"] / max(e["imagenes"], 1) * 100
            self.campo_stats = getattr(self, "campo_stats", []) + [(det, conf, pos)]
            self.get_logger().info(f"  YOLO lo detectó en {e['con_limon']}/{e['imagenes']} imágenes ({det:.0f} %), "
                                   f"confianza media {conf:.2f}; posición en {pos:.0f} % de las imágenes")
            self.reiniciar_estadisticas()
        if self.paso() is None and self.campo:
            filas = [f"  {zc * 1000:6.0f} | {ze * 1000:7.1f} | {(ze - zc) * 1000:+6.1f} ({(ze - zc) / zc * 100:+5.2f}%) | "
                     f"{xe * 100:+5.1f} cm | {d:3.0f} % | {c:4.2f} | {q:3.0f} %"
                     for (zc, _, ze, xe), (d, c, q) in zip(self.resultados, self.campo_stats)]
            self.get_logger().info(
                "\nRESUMEN CAMPO\n  cinta Z | estéreo Z | error Z (mm) | costado | detección | confianza | posición\n"
                + "\n".join(filas))
        elif self.paso() is None:
            filas = [f"  {zc * 1000:6.0f} | {xc * 1000:+6.0f} | {ze * 1000:7.1f} | {xe * 1000:+7.1f} | "
                     f"{(ze - zc) * 1000:+6.1f} ({(ze - zc) / zc * 100:+5.2f}%) | {(xe - xc) * 1000:+6.1f}"
                     for zc, xc, ze, xe in self.resultados]
            r = np.array(self.resultados)
            ez, ex = r[:, 2] - r[:, 0], r[:, 3] - r[:, 1]
            self.get_logger().info(
                "\nRESUMEN LIMON (mm)\n  cinta Z | cinta X | estéreo Z | estéreo X | error Z | error X\n"
                + "\n".join(filas)
                + f"\nerror Z medio {ez.mean() * 1000:+.1f} (dispersión {ez.std() * 1000:.1f}), "
                f"error X medio {ex.mean() * 1000:+.1f} (dispersión {ex.std() * 1000:.1f}), "
                f"error 3D máximo {np.hypot(ez, ex).max() * 1000:.1f}")

    @staticmethod
    def tolerancia_x(x_obj):
        """Sobre el eje se centra en la mira; fuera del eje manda la regla."""
        return MAX_DESCENTRADO_M if x_obj == 0 else MAX_LATERAL_M

    def paso(self):
        """Objetivo pedido ahora, (z, x) en m, o None si ya se midieron todos."""
        return self.objetivos[len(self.resultados)] if len(self.resultados) < len(self.objetivos) else None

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
            x_obj = self.paso()[1] / self.paso()[0] if self.paso() is not None else 0.0
            x, y = int(round(self.cx + self.f * x_obj)), int(round(self.cy))
            cv2.circle(img, (x, y), 14, (0, 255, 255), 2)
            cv2.line(img, (x - 24, y), (x + 24, y), (0, 255, 255), 1)
            cv2.line(img, (x, y - 24), (x, y + 24), (0, 255, 255), 1)

        x_obj, z_obj = 0.0, None
        if self.objetivos and self.paso() is not None:
            z_obj, x_obj = self.paso()
            texto.append(f"Paso {len(self.resultados) + 1}/{len(self.objetivos)}: limon a "
                         f"{z_obj * 1000:.0f} mm de la lente izquierda (cinta)")
            if abs(x_obj) > 0:
                texto.append(f"  y {abs(x_obj) * 100:.0f} cm a la {'derecha' if x_obj > 0 else 'izquierda'} "
                             "del eje CON LA REGLA (mira aprox.)")
        elif self.objetivos:
            texto.append("ensayo terminado: Ctrl+C")

        if self.pos is not None and ahora - self.pos[0] < VIGENCIA_S:
            _, px, py, pz = self.pos
            texto.append(f"Z {pz * 1000:6.1f} mm   x {px * 100:+.1f} cm   y {py * 100:+.1f} cm")
            if self.conf_actual is not None:
                texto[-1] += f"   conf {self.conf_actual:.2f}"
            if z_obj is not None and abs(pz - z_obj) >= self.max_z:
                texto.append(f"distancia {pz * 100:.0f} cm, se pide {z_obj * 100:.0f}: revisar la regla")
            dx = px - x_obj
            if abs(dx) < self.tolerancia_x(x_obj) or self.campo:
                dx = 0.0  # fuera del eje no se pide corregir X: manda la regla
            if self.campo:
                py = 0.0  # en el arbusto el limón queda donde está
            lejos_z = z_obj is not None and abs(pz - z_obj) >= self.max_z
            if lejos_z:
                pass
            elif dx == 0.0 and abs(py) < MAX_DESCENTRADO_M:
                estado = "ubicado OK" if not self.objetivos else \
                    f"ubicado OK - quieto... {len(self.ventana)}/{MUESTRAS_ESTABLE}"
                texto.append(estado)
            else:
                partes = []
                if dx != 0.0:
                    partes.append(f"{abs(dx) * 100:.1f} cm a la {'izquierda' if dx > 0 else 'derecha'}")
                if abs(py) >= MAX_DESCENTRADO_M or (dx != 0.0 and abs(py) >= MAX_DESCENTRADO_M / 2):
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
                        help="distancias de cinta en mm, sobre el eje, en el orden en que se van a poner")
    parser.add_argument("--puntos", nargs="+", default=[],
                        help="objetivos Z,X en mm (X positivo = a la derecha en la imagen), en orden")
    parser.add_argument("--campo", action="store_true",
                        help="limón en un arbusto: cualquier lugar de la imagen, estadística de detección")
    args = parser.parse_args()
    objetivos = [(d, 0.0) for d in args.distancias]
    objetivos += [tuple(float(v) for v in p.split(",")) for p in args.puntos]
    rclpy.init()
    nodo = GuiaLimon(objetivos, args.campo)
    try:
        rclpy.spin(nodo)
    except KeyboardInterrupt:
        pass
    finally:
        nodo.destroy_node()
        rclpy.try_shutdown()


if __name__ == "__main__":
    main()
