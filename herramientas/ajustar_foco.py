#!/usr/bin/env python3
"""Barrido de LensPosition para encontrar el foco más nítido de cada cámara.

Requiere las cámaras corriendo con foco manual (scripts/start_cameras_full.sh).
Poner el tablero de calibración a la distancia de trabajo, visible en ambas cámaras.
Hace un barrido grueso y otro fino alrededor del mejor valor, mide la nitidez
(varianza del Laplaciano) sobre la zona del tablero y deja cada cámara en su mejor foco.

Uso: python3 ajustar_foco.py [--desde 0.5] [--hasta 4.0] [--paso 0.25]
"""

import argparse
import time
from pathlib import Path

import cv2
import numpy as np
import rclpy
from cv_bridge import CvBridge
from rcl_interfaces.srv import SetParameters
from rclpy.node import Node
from rclpy.parameter import Parameter
from rclpy.qos import qos_profile_sensor_data
from sensor_msgs.msg import Image

TABLERO = (9, 6)  # esquinas interiores
CAMARAS = ("left", "right")
ESPERA_LENTE = 0.6  # segundos para que la lente termine de moverse
FRAMES_POR_MEDIDA = 3
CARPETA_SALIDA = Path(__file__).resolve().parent.parent / "datos" / "foco"


class AjusteFoco(Node):
    def __init__(self):
        super().__init__("ajustar_foco")
        self.bridge = CvBridge()
        self.ultimo = {c: None for c in CAMARAS}
        self.cuenta = {c: 0 for c in CAMARAS}
        self.clientes = {}
        for c in CAMARAS:
            self.create_subscription(
                Image, f"/{c}/image_raw",
                lambda msg, c=c: self.recibir(c, msg), qos_profile_sensor_data)
            self.clientes[c] = self.create_client(SetParameters, f"/{c}/set_parameters")

    def recibir(self, camara, msg):
        self.ultimo[camara] = msg
        self.cuenta[camara] += 1

    def esperar_frames(self, n, timeout=5.0):
        inicio = dict(self.cuenta)
        limite = time.time() + timeout
        while any(self.cuenta[c] - inicio[c] < n for c in CAMARAS):
            if time.time() > limite:
                raise RuntimeError("No llegan imágenes de ambas cámaras. ¿Están corriendo?")
            rclpy.spin_once(self, timeout_sec=0.05)

    def imagen_gris(self, camara):
        bgr = self.bridge.imgmsg_to_cv2(self.ultimo[camara], "bgr8")
        return bgr, cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)

    def fijar_foco(self, valor):
        futuros = []
        for c in CAMARAS:
            req = SetParameters.Request()
            req.parameters = [Parameter("LensPosition", value=float(valor)).to_parameter_msg()]
            futuros.append(self.clientes[c].call_async(req))
        for f in futuros:
            rclpy.spin_until_future_complete(self, f, timeout_sec=3.0)
        time.sleep(ESPERA_LENTE)
        self.esperar_frames(2)  # descartar frames tomados con la lente en movimiento


def zona_del_tablero(gris):
    """Rectángulo (x0, y0, x1, y1) que contiene al tablero, o el centro de la imagen si no se ve."""
    ok, esquinas = cv2.findChessboardCorners(gris, TABLERO, cv2.CALIB_CB_ADAPTIVE_THRESH)
    alto, ancho = gris.shape
    if not ok:
        return (ancho // 4, alto // 4, 3 * ancho // 4, 3 * alto // 4), False
    x0, y0 = esquinas.reshape(-1, 2).min(axis=0).astype(int)
    x1, y1 = esquinas.reshape(-1, 2).max(axis=0).astype(int)
    margen = 10
    return (max(x0 - margen, 0), max(y0 - margen, 0),
            min(x1 + margen, ancho), min(y1 + margen, alto)), True


def nitidez(gris, zona):
    x0, y0, x1, y1 = zona
    return cv2.Laplacian(gris[y0:y1, x0:x1], cv2.CV_64F).var()


def barrido(nodo, valores, zonas):
    resultados = {c: [] for c in CAMARAS}
    for v in valores:
        nodo.fijar_foco(v)
        medidas = {c: [] for c in CAMARAS}
        for _ in range(FRAMES_POR_MEDIDA):
            nodo.esperar_frames(1)
            for c in CAMARAS:
                medidas[c].append(nitidez(nodo.imagen_gris(c)[1], zonas[c]))
        fila = [f"{v:5.2f} ({100 / v:5.1f} cm)" if v > 0 else f"{v:5.2f} (infinito) "]
        for c in CAMARAS:
            m = float(np.mean(medidas[c]))
            resultados[c].append((v, m))
            fila.append(f"{m:8.1f}")
        print("  ".join(fila))
    return resultados


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--desde", type=float, default=0.5)
    parser.add_argument("--hasta", type=float, default=4.0)
    parser.add_argument("--paso", type=float, default=0.25)
    args = parser.parse_args()

    rclpy.init()
    nodo = AjusteFoco()
    try:
        for c in CAMARAS:
            if not nodo.clientes[c].wait_for_service(timeout_sec=5.0):
                raise RuntimeError(f"No encuentro la cámara /{c}. Arrancá start_cameras_full.sh")
        nodo.esperar_frames(5)

        zonas = {}
        for c in CAMARAS:
            zonas[c], vio_tablero = zona_del_tablero(nodo.imagen_gris(c)[1])
            aviso = "tablero detectado" if vio_tablero else "NO se ve el tablero: uso el centro"
            print(f"{c}: {aviso}, zona {zonas[c]}")

        encabezado = "LensPosition (distancia)      left     right"
        print(f"\nBarrido grueso\n{encabezado}")
        grueso = barrido(nodo, np.arange(args.desde, args.hasta + 1e-9, args.paso), zonas)

        mejor = {}
        for c in CAMARAS:
            centro = max(grueso[c], key=lambda r: r[1])[0]
            print(f"\nBarrido fino {c} alrededor de {centro:.2f}\n{encabezado}")
            fino_vals = np.arange(max(centro - args.paso, 0.0), centro + args.paso + 1e-9, args.paso / 5)
            fino = barrido(nodo, fino_vals, zonas)
            mejor[c] = max(fino[c], key=lambda r: r[1])

        print("\n=== Resultado ===")
        CARPETA_SALIDA.mkdir(parents=True, exist_ok=True)
        for c in CAMARAS:
            v, m = mejor[c]
            distancia = f"~{100 / v:.0f} cm" if v > 0 else "infinito"
            print(f"{c}: LensPosition = {v:.2f}  (enfoca a {distancia}, nitidez {m:.1f})")

        # Dejar cada cámara en su mejor foco y guardar una imagen de control
        for c in CAMARAS:
            req = SetParameters.Request()
            req.parameters = [Parameter("LensPosition", value=float(mejor[c][0])).to_parameter_msg()]
            rclpy.spin_until_future_complete(nodo, nodo.clientes[c].call_async(req), timeout_sec=3.0)
        time.sleep(ESPERA_LENTE)
        nodo.esperar_frames(2)
        for c in CAMARAS:
            ruta = CARPETA_SALIDA / f"foco_{c}_{mejor[c][0]:.2f}.jpg"
            cv2.imwrite(str(ruta), nodo.imagen_gris(c)[0])
            print(f"Imagen de control: {ruta}")
        print(f"\nPara usarlo: FOCO_LEFT={mejor['left'][0]:.2f} FOCO_RIGHT={mejor['right'][0]:.2f}")
    finally:
        nodo.destroy_node()
        rclpy.shutdown()


if __name__ == "__main__":
    main()
