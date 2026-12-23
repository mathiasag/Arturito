#!/bin/bash
# Las dos cámaras con la configuración de config/camaras.yaml (índices, modo de sensor, foco fijo,
# FPS y calibración), vía launch/camaras.launch.py. Ctrl+C corta las dos.
# Probar otro foco o FPS sin editar el YAML:  FOCO_LEFT=1.9 FOCO_RIGHT=1.7 FPS=10 ./start_cameras.sh
REPO="$(dirname "$(readlink -f "$0")")/.."
source /opt/ros/jazzy/setup.bash
source ~/camera_ws/install/setup.bash

pkill -SIGKILL -x camera_node 2>/dev/null
sleep 1

# ros2 launch no acepta argumentos vacíos: se pasan solo los definidos
ARGS=()
[ -n "$FOCO_LEFT" ] && ARGS+=("foco_left:=$FOCO_LEFT")
[ -n "$FOCO_RIGHT" ] && ARGS+=("foco_right:=$FOCO_RIGHT")
[ -n "$FPS" ] && ARGS+=("fps:=$FPS")
exec ros2 launch "$REPO/launch/camaras.launch.py" "${ARGS[@]}"
