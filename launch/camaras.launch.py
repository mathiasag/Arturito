"""Solo las dos cámaras, con la configuración de config/camaras.yaml (lo usa scripts/start_cameras.sh).

Argumentos para probar sin editar el YAML: foco_left, foco_right (dioptrías) y fps.
"""

import sys
from pathlib import Path

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, OpaqueFunction, TimerAction
from launch.substitutions import LaunchConfiguration

sys.path.insert(0, str(Path(__file__).resolve().parent))
import camaras_comun  # noqa: E402


def generate_launch_description():
    cfg = camaras_comun.cargar()

    def camara(lado):
        def crear(context):
            foco = LaunchConfiguration(f"foco_{lado}").perform(context)
            fps = LaunchConfiguration("fps").perform(context)
            return [camaras_comun.nodo_camara(cfg, lado, fps=fps or None, foco=foco or None)]
        return OpaqueFunction(function=crear)

    return LaunchDescription([
        DeclareLaunchArgument("foco_left", default_value="",
                              description=f"vacío = {cfg['left']['foco']} (config/camaras.yaml)"),
        DeclareLaunchArgument("foco_right", default_value="",
                              description=f"vacío = {cfg['right']['foco']} (config/camaras.yaml)"),
        DeclareLaunchArgument("fps", default_value="",
                              description=f"vacío = {cfg['fps']} (config/camaras.yaml)"),
        camara("left"),
        # Derecha 3 s después: abrir las dos cámaras a la vez da conflicto en libcamera
        TimerAction(period=3.0, actions=[camara("right")]),
    ])
