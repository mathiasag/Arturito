"""Inicia el sistema estereo completo sin abrir ventanas graficas.

Version del repo de estereo_ssh.launch.py. Camaras y calibracion salen de config/camaras.yaml
(launch/camaras_comun.py), igual que en limon.launch.py; camaras a 10 FPS.
Ventana de disparidad fija 0-127 px: con la v2 (f*b = 67,5) mide desde ~0,53 m. Para medir mas
cerca usar limon.launch.py, que la calcula desde la calibracion.
"""

import sys
from pathlib import Path

from launch import LaunchDescription
from launch.actions import ExecuteProcess, TimerAction
from launch_ros.actions import Node

sys.path.insert(0, str(Path(__file__).resolve().parent))
import camaras_comun  # noqa: E402

FPS = 10


def generate_launch_description():
    cfg = camaras_comun.cargar()
    conversor = camaras_comun.REPO / "herramientas" / "disparity_to_cloud.py"

    if not conversor.is_file():
        raise FileNotFoundError(f"Falta el conversor 3D: {conversor}")

    def crear_nodos(lado):
        return [camaras_comun.nodo_camara(cfg, lado, fps=FPS), camaras_comun.nodo_rectificar(lado)]

    nodos = []

    # Camara izquierda arranca de inmediato
    nodos.extend(crear_nodos("left"))

    # Camara derecha arranca 3 segundos despues para evitar conflicto de libcamera
    nodos.append(TimerAction(
        period=3.0,
        actions=crear_nodos("right"),
    ))

    # Disparidad y nube arrancan 6 segundos despues (cuando ambas camaras ya estan listas)
    nodos.append(TimerAction(
        period=6.0,
        actions=[
            Node(
                package="stereo_image_proc",
                executable="disparity_node",
                name="disparity",
                output="screen",
                parameters=[{
                    "approximate_sync": True,
                    "queue_size": 10,
                    "disparity_range": 128,
                    "stereo_algorithm": 1,
                }],
            ),
            ExecuteProcess(
                cmd=["/usr/bin/python3", str(conversor)],
                name="disparity_to_cloud_process",
                output="screen",
            ),
        ],
    ))

    nodos.append(Node(
        package="tf2_ros",
        executable="static_transform_publisher",
        name="stereo_camera_tf",
        output="screen",
        arguments=[
            "--x", "0", "--y", "0", "--z", "0",
            "--roll", "-1.57079632679",
            "--pitch", "0",
            "--yaw", "-1.57079632679",
            "--frame-id", "stereo_camera_link",
            "--child-frame-id", "camera",
        ],
    ))

    return LaunchDescription(nodos)
