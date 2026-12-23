#!/bin/bash
source /opt/ros/jazzy/setup.bash
REPO="$(dirname "$(readlink -f "$0")")/.."
ROS_SETUP="$REPO/../recolector_de_frutas/ros2_ws/install/setup.bash"
[ -f "$ROS_SETUP" ] || ROS_SETUP="$HOME/yolo_ws/install/setup.bash"
source "${ARTURITO_ROS_SETUP:-$ROS_SETUP}"

# yolo_node usa /usr/bin/python3: se agrega el venv para que encuentre ultralytics
export PYTHONPATH=~/yolo_env/lib/python3.12/site-packages:$PYTHONPATH

# yolo_node escucha /left/camera/image_raw, pero la cámara publica /left/image_raw
if [ -z "$MODELO" ]; then
    MODELO="$REPO/modelos/yolo26n.pt"
    [ -f "$MODELO" ] || MODELO="$HOME/yolo26n.pt"
fi
ros2 run yolo_ros yolo_node --ros-args -p modelo:="$MODELO" -r /left/camera/image_raw:=/left/image_raw
