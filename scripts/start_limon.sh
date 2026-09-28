#!/bin/bash
# Estéreo para limones (launch/limon.launch.py) + detector sobre la imagen rectificada + localizador.
# Publica /yolo/detecciones, /yolo/left/image_annotated y /limon/posicion. Ctrl+C corta todo.
# Arranca sus propias cámaras: cortar `camaras` antes.
#   ./start_limon.sh                                                  # COCO en NCNN, cualquier clase
#   MODELO=~/vision_estereo/modelos/limon_yolo26n_ncnn_model CLASE=limon ./start_limon.sh
#   ALGORITMO=1 ./start_limon.sh                                      # disparidad con SGBM
MODELO=${MODELO:-$HOME/vision_estereo/modelos/yolo26n_ncnn_model}
CLASE=${CLASE:-}
ALGORITMO=${ALGORITMO:-0}
MIN_DISP=${MIN_DISP:-72}
RANGO_DISP=${RANGO_DISP:-96}
REPO="$(dirname "$(readlink -f "$0")")/.."

source /opt/ros/jazzy/setup.bash
source ~/camera_ws/install/setup.bash
source ~/yolo_ws/install/setup.bash
# Los nodos usan /usr/bin/python3: se agrega el venv para que encuentren ultralytics
export PYTHONPATH=~/yolo_env/lib/python3.12/site-packages:$PYTHONPATH
# NCNN usa OpenMP: con la espera activa por defecto sus hilos giran entre imágenes y le quitan CPU a
# las cámaras y a la disparidad (medido: detector 209 % -> 88 % de CPU)
export OMP_WAIT_POLICY=PASSIVE

trap 'kill 0' INT TERM EXIT
ros2 launch "$REPO/launch/limon.launch.py" algoritmo:="$ALGORITMO" \
    min_disparity:="$MIN_DISP" disparity_range:="$RANGO_DISP" &
sleep 8  # el launch arranca la disparidad a los 6 s

FILTRO=(); SOLO=()
[ -n "$CLASE" ] && FILTRO=(-p "clases:=[$CLASE]") && SOLO=(-p "clase:=$CLASE")
ros2 run yolo_ros detector_node --ros-args -p modelo:="$MODELO" -p imagen:=/left/image_rect "${FILTRO[@]}" &
ros2 run yolo_ros localizador_node --ros-args "${SOLO[@]}" &
wait
