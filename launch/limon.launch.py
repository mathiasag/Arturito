"""Estéreo para localizar limones: cámaras, rectificación y disparidad, sin la nube /points2.

Copia de estereo.launch.py (que queda como estaba) con dos cambios, medidos en la Pi el 28/09
junto con detector_node y localizador_node:

- Sin disparity_to_cloud.py: arma /points2 píxel por píxel en Python y ocupa casi un núcleo;
  localizador_node usa /disparity directamente.
- Disparidad con BM (algoritmo:=1 para SGBM, ~3 veces más lento) y ventana de disparidad
  calculada desde la calibración para el rango de trabajo en metros (z_min, z_max; por defecto
  0,40-0,95 m): d = f * baseline / z, con f * baseline = -Tx de la P derecha. Con la calibración
  v1 (f = 1076,5 px) da 112-271 px. La ventana de estereo.launch.py (0-127) no mide nada más cerca
  de ~0,84 m. Calcularla a mano con la focal equivocada (680, la de la v2) dejó la ventana en
  0,64-1,48 m: por eso ahora sale de la calibración (revisión técnica del 28/09).

Usa la misma calibración que estereo.launch.py (config/calibracion/, v1). Al recalibrar con el
soporte rígido, apuntar CARPETA_CALIBRACION a la calibración nueva: la ventana se recalcula sola.
"""

import math
from pathlib import Path

import yaml
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, LogInfo, OpaqueFunction, TimerAction
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node

CARPETA_CALIBRACION = Path("config") / "calibracion"  # relativa al repo


def ventana_disparidad(calib_derecha, z_min, z_max):
    """(min_disparity, disparity_range) de stereo_image_proc para ver de z_min a z_max metros."""
    datos = yaml.safe_load(Path(calib_derecha).read_text())
    f_por_b = -float(datos["projection_matrix"]["data"][3])  # Tx = -f * baseline
    if f_por_b <= 0 or not 0 < z_min < z_max:
        raise ValueError(f"Calibración o rango inválidos: f*b={f_por_b}, z={z_min}-{z_max}")
    minimo = math.floor(f_por_b / z_max)
    maximo = math.ceil(f_por_b / z_min)
    rango = math.ceil((maximo - minimo + 1) / 16) * 16  # stereo_image_proc pide múltiplo de 16
    return minimo, rango, f_por_b


def generate_launch_description():
    repo = Path(__file__).resolve().parent.parent
    carpeta = repo / CARPETA_CALIBRACION

    for lado in ("left", "right"):
        calibracion = carpeta / f"{lado}_corregida.yaml"
        if not calibracion.is_file():
            raise FileNotFoundError(f"Falta la calibracion: {calibracion}")

    argumentos = [
        DeclareLaunchArgument("algoritmo", default_value="0",
                              description="0 = BM (rápido), 1 = SGBM (mejor, ~3 veces más lento)"),
        DeclareLaunchArgument("z_min", default_value="0.40",
                              description="distancia mínima a medir [m]"),
        DeclareLaunchArgument("z_max", default_value="0.95",
                              description="distancia máxima a medir [m]"),
    ]

    def nodo_disparidad(context):
        z_min = float(LaunchConfiguration("z_min").perform(context))
        z_max = float(LaunchConfiguration("z_max").perform(context))
        minimo, rango, f_por_b = ventana_disparidad(carpeta / "right_corregida.yaml", z_min, z_max)
        z_cerca, z_lejos = f_por_b / (minimo + rango - 1), f_por_b / minimo
        return [
            LogInfo(msg=f"Disparidad {minimo}-{minimo + rango - 1} px (f*b = {f_por_b:.2f}): "
                        f"mide de {z_cerca:.3f} a {z_lejos:.3f} m"),
            Node(
                package="stereo_image_proc",
                executable="disparity_node",
                name="disparity",
                output="screen",
                parameters=[{
                    "approximate_sync": True,
                    "queue_size": 10,
                    "stereo_algorithm": int(LaunchConfiguration("algoritmo").perform(context)),
                    "min_disparity": minimo,
                    "disparity_range": rango,
                }],
            ),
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
            OpaqueFunction(function=nodo_disparidad),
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
