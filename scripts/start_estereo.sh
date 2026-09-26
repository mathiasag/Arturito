#!/bin/bash
# Sistema estéreo completo. Arranca sus propias cámaras: cortar `camaras` antes.
source /opt/ros/jazzy/setup.bash
source ~/camera_ws/install/setup.bash

ros2 launch "$(dirname "$(readlink -f "$0")")/../launch/estereo.launch.py"
