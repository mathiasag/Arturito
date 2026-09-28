#!/bin/bash
# Estéreo completo (launch/estereo.launch.py) + detector sobre la imagen rectificada + localizador.
# Publica /yolo/detecciones, /yolo/left/image_annotated y /limon/posicion. Ctrl+C corta todo.
# Arranca sus propias cámaras: cortar `camaras` antes.
#   ./start_limon.sh                                              # modelo COCO, cualquier clase
#   MODELO=~/vision_estereo/modelos/limon_yolo26n.pt CLASE=limon ./start_limon.sh
MODELO=${MODELO:-/home/r2d2/yolo26n.pt}
CLASE=${CLASE:-}
REPO="$(dirname "$(readlink -f "$0")")/.."

source /opt/ros/jazzy/setup.bash
source ~/camera_ws/install/setup.bash
source ~/yolo_ws/install/setup.bash
# Los nodos usan /usr/bin/python3: se agrega el venv para que encuentren ultralytics
export PYTHONPATH=~/yolo_env/lib/python3.12/site-packages:$PYTHONPATH

trap 'kill 0' INT TERM EXIT
ros2 launch "$REPO/launch/estereo.launch.py" &
sleep 8  # el launch arranca la disparidad a los 6 s

FILTRO=(); SOLO=()
[ -n "$CLASE" ] && FILTRO=(-p "clases:=[$CLASE]") && SOLO=(-p "clase:=$CLASE")
ros2 run yolo_ros detector_node --ros-args -p modelo:="$MODELO" -p imagen:=/left/image_rect "${FILTRO[@]}" &
ros2 run yolo_ros localizador_node --ros-args "${SOLO[@]}" &
wait
