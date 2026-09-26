#!/bin/bash
source /opt/ros/jazzy/setup.bash
source ~/camera_ws/install/setup.bash

pkill -SIGKILL camera_node 2>/dev/null
sleep 1

ros2 run camera_ros camera_node --ros-args -r __node:=left -p camera:=1 -p width:=640 -p height:=480 &
sleep 3
ros2 run camera_ros camera_node --ros-args -r __node:=right -p camera:=0 -p width:=640 -p height:=480 &

wait
