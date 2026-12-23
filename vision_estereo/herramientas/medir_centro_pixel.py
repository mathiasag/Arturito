#!/usr/bin/env python3
"""Mide distancia usando un recuadro de pixeles en el CENTRO EXACTO de la imagen.
Mas facil de apuntar: el centro es literalmente el medio del cuadro de la camara."""

import numpy as np
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import CameraInfo
from stereo_msgs.msg import DisparityImage

TAMANO_CAJA = 60  # pixeles de lado del recuadro central a analizar


class MedidorPixel(Node):
    def __init__(self):
        super().__init__("medidor_pixel")
        self.camera_info = None
        self.create_subscription(CameraInfo, "/right/camera_info", self.info_cb, 10)
        self.create_subscription(DisparityImage, "/disparity", self.disp_cb, 10)

    def info_cb(self, msg):
        self.camera_info = msg

    def disp_cb(self, msg):
        if self.camera_info is None:
            return

        img = msg.image
        width, height = img.width, img.height
        disp = np.frombuffer(img.data, dtype=np.float32).reshape(height, width)

        cx_px, cy_px = width // 2, height // 2
        mitad = TAMANO_CAJA // 2
        recuadro = disp[cy_px - mitad:cy_px + mitad, cx_px - mitad:cx_px + mitad]

        f = msg.f
        T = msg.t
        min_disp = msg.min_disparity

        validos = recuadro[(recuadro > min_disp) & np.isfinite(recuadro)]

        if len(validos) < 10:
            print(f"Sin suficiente data en el centro ({len(validos)} px validos). "
                  f"Objeto muy cerca (<{f*T/127:.2f}m) o sin textura.")
            return

        d_mediana = np.median(validos)
        Z = (f * T) / d_mediana
        print(f"Centro imagen ({cx_px},{cy_px}) caja {TAMANO_CAJA}px | "
              f"{len(validos)} px validos | disparidad: {d_mediana:.1f} | Distancia: {Z:.3f} m")


def main():
    rclpy.init()
    node = MedidorPixel()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == "__main__":
    main()
