"""Estéreo para localizar limones: cámaras, rectificación y disparidad, sin la nube /points2.

Copia de estereo.launch.py con dos cambios, medidos en la Pi el 28/09 junto con detector_node y
localizador_node:

- Sin disparity_to_cloud.py: arma /points2 píxel por píxel en Python y ocupa casi un núcleo;
  localizador_node usa /disparity directamente.
- Disparidad con SGBM (algoritmo:=0 para BM, ~3 veces más rápido) y ventana de disparidad
  calculada desde la calibración para el rango de trabajo en metros (z_min, z_max; por defecto
  0,40-0,95 m): d = f * baseline / z, con f * baseline = -Tx de la P derecha. Con la v1
  (f = 1076,5 px) daba 112-271 px; con la v2 (f = 679,6 px), 71-169 px. Calcularla a mano con la
  focal equivocada dejó la ventana en 0,64-1,48 m: por eso sale de la calibración (revisión de
  revisor del 28/09).

Cámaras y calibración salen de config/camaras.yaml (launch/camaras_comun.py): al recalibrar, se
cambia la carpeta ahí y la ventana se recalcula sola. Cámaras a 10 FPS para dejar CPU al detector.
"""

import math
import sys
from pathlib import Path

import yaml
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, LogInfo, OpaqueFunction, TimerAction
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node

sys.path.insert(0, str(Path(__file__).resolve().parent))
import camaras_comun  # noqa: E402

FPS = 10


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
    cfg = camaras_comun.cargar()

    argumentos = [
        DeclareLaunchArgument("algoritmo", default_value="1",
                              description="1 = SGBM (más preciso, ~2,5 Hz), 0 = BM (~3 veces más rápido)"),
        DeclareLaunchArgument("z_min", default_value="0.40",
                              description="distancia mínima a medir [m]"),
        DeclareLaunchArgument("z_max", default_value="0.95",
                              description="distancia máxima a medir [m]"),
    ]

    def nodo_disparidad(context):
        z_min = float(LaunchConfiguration("z_min").perform(context))
        z_max = float(LaunchConfiguration("z_max").perform(context))
        minimo, rango, f_por_b = ventana_disparidad(
            camaras_comun.archivo_calibracion(cfg, "right"), z_min, z_max)
        z_cerca, z_lejos = f_por_b / (minimo + rango - 1), f_por_b / minimo
        return [
            LogInfo(msg=f"Calibración {cfg['calibracion']}. Disparidad {minimo}-{minimo + rango - 1} px "
                        f"(f*b = {f_por_b:.2f}): mide de {z_cerca:.3f} a {z_lejos:.3f} m"),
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

    def crear_nodos(lado):
        return [camaras_comun.nodo_camara(cfg, lado, fps=FPS), camaras_comun.nodo_rectificar(lado)]

    nodos = list(argumentos)
    nodos.extend(crear_nodos("left"))
    # Cámara derecha 3 s después, para evitar el conflicto de libcamera
    nodos.append(TimerAction(period=3.0, actions=crear_nodos("right")))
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
