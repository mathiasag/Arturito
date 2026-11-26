"""Nodos de cámara y rectificación armados desde config/camaras.yaml, para todos los launch.

No es un launch: lo importan camaras.launch.py, estereo.launch.py y limon.launch.py, así las
cámaras arrancan siempre con los mismos índices, modo de sensor y foco que la calibración.
"""

from pathlib import Path

import yaml
from launch_ros.actions import Node

REPO = Path(__file__).resolve().parent.parent
CONFIG = REPO / "config" / "camaras.yaml"
LADOS = ("left", "right")


def cargar():
    """Lee config/camaras.yaml y verifica que existan los YAML de calibración."""
    cfg = yaml.safe_load(CONFIG.read_text())
    if cfg["left"]["indice"] == cfg["right"]["indice"]:
        raise ValueError(f"{CONFIG}: left y right tienen el mismo índice de cámara")
    for lado in LADOS:
        if not archivo_calibracion(cfg, lado).is_file():
            raise FileNotFoundError(f"Falta la calibración: {archivo_calibracion(cfg, lado)}")
    return cfg


def archivo_calibracion(cfg, lado):
    return REPO / cfg["calibracion"] / f"{lado}.yaml"


def nodo_camara(cfg, lado, fps=None, foco=None):
    """camera_node con el índice, modo, foco fijo y FPS fijos de la configuración."""
    periodo_us = round(1e6 / float(fps or cfg["fps"]))
    return Node(
        package="camera_ros",
        executable="camera_node",
        name=lado,
        output="screen",
        parameters=[{
            "camera": int(cfg[lado]["indice"]),
            "width": int(cfg["ancho"]),
            "height": int(cfg["alto"]),
            "sensor_mode": str(cfg["modo_sensor"]),
            "orientation": int(cfg.get("orientacion", 0)),
            "AfMode": 0,  # foco manual
            "LensPosition": float(cfg[lado]["foco"] if foco is None else foco),
            "FrameDurationLimits": [periodo_us, periodo_us],
            # 26/11: sincronización por software de libcamera (rpi.sync): la izquierda avisa sus tiempos y la
            # derecha alinea sus cuadros. Sin esto cada par salía con 41 ms de diferencia (a 10 FPS)
            "SyncMode": 1 if lado == "left" else 2,
            "camera_info_url": archivo_calibracion(cfg, lado).as_uri(),
        }],
    )


def nodo_rectificar(lado):
    return Node(
        package="image_proc",
        executable="rectify_node",
        name=f"rectify_{lado}",
        output="screen",
        remappings=[
            ("image", f"/{lado}/image_raw"),
            ("camera_info", f"/{lado}/camera_info"),
            ("image_rect", f"/{lado}/image_rect"),
        ],
    )
