"""Estéreo para localizar limones: cámaras, rectificación y disparidad, sin la nube /points2.

Copia de estereo.launch.py (que queda como estaba) con dos cambios, medidos en la Pi el 28/09
junto con detector_node y localizador_node:

- Sin disparity_to_cloud.py: arma /points2 píxel por píxel en Python y ocupa casi un núcleo;
  localizador_node usa /disparity directamente.
- Disparidad con BM y ventana 72-168 px (argumentos algoritmo, min_disparity, disparity_range).
  Con f = 680 px y baseline 99 mm eso cubre de ~0,40 a ~0,94 m, donde va a estar el limón. La
  ventana de estereo.launch.py (0-128) no mide nada más cerca de ~0,53 m. Con BM la disparidad
  sale a ~3,4 Hz y la detección a ~9 FPS; con SGBM (algoritmo:=1), ~1,3 Hz.

Usa la misma calibración que estereo.launch.py (config/calibracion/, v1). Al recalibrar con el
soporte rígido hay que apuntar acá a la calibración nueva y revisar la ventana de disparidad.
"""

from pathlib import Path

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, TimerAction
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    repo = Path(__file__).resolve().parent.parent
    carpeta = repo / "config" / "calibracion"

    for lado in ("left", "right"):
        calibracion = carpeta / f"{lado}_corregida.yaml"
        if not calibracion.is_file():
            raise FileNotFoundError(f"Falta la calibracion: {calibracion}")

    argumentos = [
        DeclareLaunchArgument("algoritmo", default_value="0",
                              description="0 = BM (rápido), 1 = SGBM (mejor, ~3 veces más lento)"),
        DeclareLaunchArgument("min_disparity", default_value="72",
                              description="disparidad mínima [px]: z_max = f * baseline / min"),
        DeclareLaunchArgument("disparity_range", default_value="96",
                              description="cantidad de disparidades, múltiplo de 16"),
    ]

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

    nodos = list(argumentos)
    nodos.extend(crear_nodos("left", 1))
    # Cámara derecha 3 s después, para evitar el conflicto de libcamera (como en estereo.launch.py)
    nodos.append(TimerAction(period=3.0, actions=crear_nodos("right", 0)))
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
                    "stereo_algorithm": LaunchConfiguration("algoritmo"),
                    "min_disparity": LaunchConfiguration("min_disparity"),
                    "disparity_range": LaunchConfiguration("disparity_range"),
                }],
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
