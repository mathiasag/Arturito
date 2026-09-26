#!/bin/bash
# Cámaras con el sensor completo (2304x1296 -> más campo de visión) y foco manual fijo.
# LensPosition está en dioptrías nominales (1 / distancia en metros); el valor real varía entre
# módulos, por eso cada cámara tiene el suyo medido con herramientas/ajustar_foco.py.
# Se puede cambiar sin editar: FOCO_LEFT=1.9 FOCO_RIGHT=1.7 ./start_cameras_full.sh
FOCO_LEFT=${FOCO_LEFT:-2.90}   # medido con ajustar_foco.py, tablero a 55 cm (2026-09-26)
FOCO_RIGHT=${FOCO_RIGHT:-2.15}
MODO=2304:1296
# Índices de libcamera: la cámara 0 está físicamente a la izquierda (mirando hacia donde apuntan).
# Con 1=left / 0=right, como en start_cameras.sh, la disparidad salía negativa.
# 30 FPS fijos en ambas cámaras: sin esto, con poca luz la exposición automática baja los FPS
# de una sola cámara y las dos quedan desparejas.

source /opt/ros/jazzy/setup.bash
source ~/camera_ws/install/setup.bash

pkill -SIGKILL camera_node 2>/dev/null
sleep 1

echo "Foco: left=$FOCO_LEFT right=$FOCO_RIGHT | modo de sensor $MODO"
ros2 run camera_ros camera_node --ros-args -r __node:=left -p camera:=0 -p width:=640 -p height:=480 \
    -p sensor_mode:=$MODO -p AfMode:=0 -p LensPosition:=$FOCO_LEFT -p FrameDurationLimits:="[33333,33333]" &
sleep 3
ros2 run camera_ros camera_node --ros-args -r __node:=right -p camera:=1 -p width:=640 -p height:=480 \
    -p sensor_mode:=$MODO -p AfMode:=0 -p LensPosition:=$FOCO_RIGHT -p FrameDurationLimits:="[33333,33333]" &

wait
