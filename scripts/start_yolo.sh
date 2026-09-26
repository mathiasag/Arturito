#!/bin/bash
source /opt/ros/jazzy/setup.bash
source ~/yolo_ws/install/setup.bash

# yolo_node usa /usr/bin/python3: se agrega el venv para que encuentre ultralytics
export PYTHONPATH=~/yolo_env/lib/python3.12/site-packages:$PYTHONPATH

# yolo_node escucha /left/camera/image_raw, pero la cámara publica /left/image_raw
ros2 run yolo_ros yolo_node --ros-args -r /left/camera/image_raw:=/left/image_raw
