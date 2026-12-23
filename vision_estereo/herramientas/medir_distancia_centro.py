#!/usr/bin/env python3
"""Mide la distancia mediana de la zona central de la imagen usando /points2.
No modifica nada del pipeline existente, solo lee y filtra."""

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import PointCloud2
from sensor_msgs_py import point_cloud2 as pc2
import numpy as np

MEDIO_ANGULO = 0.35  # cono central mas amplio, mas facil de apuntar
Z_MIN = 0.3
Z_MAX = 6.0


class MedidorCentro(Node):
    def __init__(self):
        super().__init__('medidor_centro')
        self.create_subscription(PointCloud2, '/points2', self.cb, 1)

    def cb(self, msg):
        crudos = pc2.read_points(msg, field_names=("x", "y", "z"), skip_nans=True)

        if len(crudos) == 0:
            print("Sin puntos en la nube")
            return

        # Convertir array estructurado a array normal float64 de forma (N,3)
        X = crudos["x"].astype(np.float64)
        Y = crudos["y"].astype(np.float64)
        Z = crudos["z"].astype(np.float64)

        mask_rango = (Z > Z_MIN) & (Z < Z_MAX)
        mask_centro = (np.abs(X) < MEDIO_ANGULO * Z) & (np.abs(Y) < MEDIO_ANGULO * Z)
        mask = mask_rango & mask_centro

        z_centro = Z[mask]
        total_validos = np.count_nonzero(mask_rango)

        if len(z_centro) < 20:
            print(f"Pocos puntos centrales ({len(z_centro)}). Puntos validos totales en escena: {total_validos}. Centra mejor el objeto.")
            return

        mediana = np.median(z_centro)
        promedio = np.mean(z_centro)
        print(f"Puntos centro: {len(z_centro):5d} | Distancia mediana: {mediana:.3f} m | promedio: {promedio:.3f} m")


def main():
    rclpy.init()
    node = MedidorCentro()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == "__main__":
    main()
