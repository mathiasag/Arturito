#!/bin/bash
# Estéreo para limones (launch/limon.launch.py) + detector sobre la imagen rectificada + localizador.
# Publica /yolo/detecciones, /yolo/left/image_annotated y /limon/posicion. Ctrl+C corta todo.
# Arranca sus propias cámaras: cortar `camaras` antes.
#   ./start_limon.sh                                                  # COCO en NCNN, cualquier clase
#   MODELO=~/vision_estereo/modelos/limon_yolo26n_ncnn_model CLASE=limon ./start_limon.sh
#   ALGORITMO=0 ./start_limon.sh                                      # disparidad con BM (más rápido)
REPO="$(dirname "$(readlink -f "$0")")/.."
MODELO=${MODELO:-$REPO/modelos/yolo26n_ncnn_model}
IMGSZ=${IMGSZ:-480}  # lado de entrada de YOLO: el del export del modelo (v3: 480; v4 NCNN: 640 fijo)
CLASE=${CLASE:-}
# SGBM por defecto (01/10): con un limón real, error y ruido menores que BM (ver AGENTS.md), a ~2,5 Hz
ALGORITMO=${ALGORITMO:-1}
Z_MIN=${Z_MIN:-0.40}  # rango de trabajo [m]: la ventana de disparidad sale de acá y de la calibración
Z_MAX=${Z_MAX:-1.15}  # 26/11: 0,95 -> 1,15 (limones a 85-95 cm sin profundidad estable); la ventana del SGBM sigue en 112
source /opt/ros/jazzy/setup.bash
source ~/camera_ws/install/setup.bash
ROS_SETUP="$REPO/../recolector_de_frutas/ros2_ws/install/setup.bash"
[ -f "$ROS_SETUP" ] || ROS_SETUP="$HOME/yolo_ws/install/setup.bash"
source "${ARTURITO_ROS_SETUP:-$ROS_SETUP}"
# Los nodos usan /usr/bin/python3: se agrega el venv para que encuentren ultralytics
export PYTHONPATH=~/yolo_env/lib/python3.12/site-packages:$PYTHONPATH
# NCNN usa OpenMP: con la espera activa por defecto sus hilos giran entre imágenes y le quitan CPU a
# las cámaras y a la disparidad (medido: detector 209 % -> 88 % de CPU)
export OMP_WAIT_POLICY=PASSIVE

trap 'kill 0' INT TERM EXIT
ros2 launch "$REPO/launch/limon.launch.py" algoritmo:="$ALGORITMO" \
    z_min:="$Z_MIN" z_max:="$Z_MAX" &
sleep 8  # el launch arranca la disparidad a los 6 s

FILTRO=(); SOLO=()
[ -n "$CLASE" ] && FILTRO=(-p "clases:=[$CLASE]") && SOLO=(-p "clase:=$CLASE")
# 26/11: el localizador primero. Arrancando a la vez que el detector a veces quedaba colgado sin publicar
ros2 run yolo_ros localizador_node --ros-args -p z_min:="$Z_MIN" -p z_max:="$Z_MAX" "${SOLO[@]}" &
sleep 3
ros2 run yolo_ros detector_node --ros-args -p modelo:="$MODELO" -p imgsz:="$IMGSZ" -p imagen:=/left/image_rect "${FILTRO[@]}" &
wait
