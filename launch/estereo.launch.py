"""Inicia el sistema estereo completo sin abrir ventanas graficas.

Version del repo de estereo_ssh.launch.py: busca calibraciones y herramientas
relativas al repo (config/calibracion/ y herramientas/) en lugar de ~.
"""

from pathlib import Path

from launch import LaunchDescription
from launch.actions import ExecuteProcess, TimerAction
from launch_ros.actions import Node


def generate_launch_description():
    repo = Path(__file__).resolve().parent.parent
    carpeta = repo / "config" / "calibracion"
    conversor = repo / "herramientas" / "disparity_to_cloud.py"

    if not conversor.is_file():
        raise FileNotFoundError(f"Falta el conversor 3D: {conversor}")

    for lado in ("left", "right"):
        calibracion = carpeta / f"{lado}_corregida.yaml"
        if not calibracion.is_file():
            raise FileNotFoundError(f"Falta la calibracion: {calibracion}")

    def crear_nodos(lado, indice):
        calibracion = carpeta / f"{lado}_corregida.yaml"
        return [
            Node(
                package="camera_ros",
                executable="camera_node",
                name=lado,
                output="screen",
                parameters=[{
                    "camera": indice,
                    "width": 640,
                    "height": 480,
                    "camera_info_url": calibracion.as_uri(),
                    "FrameDurationLimits": [100000, 100000],
                }],
            ),
            Node(
                package="image_proc",
                executable="rectify_node",
                name=f"rectify_{lado}",
                output="screen",
                remappings=[
                    ("image", f"/{lado}/image_raw"),
                    ("camera_info", f"/{lado}/camera_info"),
                    ("image_rect", f"/{lado}/image_rect"),
                ],
            ),
        ]

    nodos = []

    # Camara izquierda arranca de inmediato
    nodos.extend(crear_nodos("left", 1))

    # Camara derecha arranca 3 segundos despues para evitar conflicto de libcamera
    nodos.append(TimerAction(
        period=3.0,
        actions=crear_nodos("right", 0),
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
