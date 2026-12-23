#!/usr/bin/env bash
# Pruebas sin ROS ni hardware, desde cualquier directorio.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PYTHON="$(command -v "${PYTHON:-python3}")"
( cd "$ROOT/recolector_de_frutas/app/robot-bridge" && "$PYTHON" -m pytest -q tests )
( cd "$ROOT/vision_estereo/ros_pkgs/yolo_ros" && "$PYTHON" -m pytest -q test/test_localizar.py )
( cd "$ROOT/recolector_de_frutas/ros2_ws/src" &&
    PYTHONPATH=brazo_ik:mision:simulacion "$PYTHON" -m pytest -q \
        brazo_ik/test/test_limites_firmware.py mision/test/test_fsm.py \
        mision/test/test_hilera_gps.py mision/test/test_navegacion.py mision/test/test_recorrido.py )
