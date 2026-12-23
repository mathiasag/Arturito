#!/usr/bin/env python3
"""Detecta el objeto mas cercano dentro del cono central, ignorando el fondo,
buscando un salto (gap) de profundidad entre el objeto y lo que hay detras."""

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import PointCloud2
from sensor_msgs_py import point_cloud2 as pc2
import numpy as np

MEDIO_ANGULO = 0.35
Z_MIN = 0.3
Z_MAX = 6.0
GAP_METROS = 0.25       # salto minimo para considerar que empieza el fondo
MIN_PUNTOS_CLUSTER = 15  # minimo de puntos para considerar un cluster valido


class MedidorObjeto(Node):
    def __init__(self):
        super().__init__('medidor_objeto')
        self.create_subscription(PointCloud2, '/points2', self.cb, 1)

    def cb(self, msg):
        crudos = pc2.read_points(msg, field_names=("x", "y", "z"), skip_nans=True)
        if len(crudos) == 0:
            print("Sin puntos en la nube")
            return

        X = crudos["x"].astype(np.float64)
        Y = crudos["y"].astype(np.float64)
        Z = crudos["z"].astype(np.float64)

        mask_rango = (Z > Z_MIN) & (Z < Z_MAX)
        mask_centro = (np.abs(X) < MEDIO_ANGULO * Z) & (np.abs(Y) < MEDIO_ANGULO * Z)
        z_cono = np.sort(Z[mask_rango & mask_centro])

        if len(z_cono) < MIN_PUNTOS_CLUSTER:
            print(f"Muy pocos puntos en el cono ({len(z_cono)}). Centra mejor el objeto.")
            return

        # Buscar el primer salto grande = borde entre objeto y fondo
        diffs = np.diff(z_cono)
        saltos = np.where(diffs > GAP_METROS)[0]

        if len(saltos) == 0:
            cluster = z_cono  # todo es un solo bloque (ej: pared plana llenando el cono)
        else:
            corte = saltos[0] + 1
            cluster = z_cono[:corte]
            if len(cluster) < MIN_PUNTOS_CLUSTER:
                cluster = z_cono  # cluster cercano muy chico/ruido, usar todo

        mediana = np.median(cluster)
        print(f"Objeto cercano: {len(cluster):5d} pts | Distancia: {mediana:.3f} m "
              f"| (total en cono: {len(z_cono)})")


def main():
    rclpy.init()
    node = MedidorObjeto()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == "__main__":
    main()
