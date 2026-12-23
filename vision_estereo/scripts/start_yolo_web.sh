#!/bin/bash
# YOLO con visor web: cámaras (si no están corriendo) + nodo YOLO + web_video_server.
# Se ve desde el navegador de otra máquina de la red; Ctrl+C corta todo lo que arrancó este script.
DIR="$(dirname "$(readlink -f "$0")")"
PUERTO=8080
TOPICO=/yolo/left/image_annotated

source /opt/ros/jazzy/setup.bash
source ~/camera_ws/install/setup.bash
REPO="$(dirname "$(readlink -f "$0")")/.."
ROS_SETUP="$REPO/../recolector_de_frutas/ros2_ws/install/setup.bash"
[ -f "$ROS_SETUP" ] || ROS_SETUP="$HOME/yolo_ws/install/setup.bash"
source "${ARTURITO_ROS_SETUP:-$ROS_SETUP}"

# yolo_node usa /usr/bin/python3: se agrega el venv para que encuentre ultralytics
export PYTHONPATH=~/yolo_env/lib/python3.12/site-packages:$PYTHONPATH

# Procesos en segundo plano (cada uno en su propio grupo, para cortarlos enteros)
GRUPOS=()
limpiar() {
    for pid in "${GRUPOS[@]}"; do kill -INT -- "-$pid" 2>/dev/null; done
    sleep 2
    for pid in "${GRUPOS[@]}"; do kill -KILL -- "-$pid" 2>/dev/null; done
}
trap limpiar EXIT
trap 'exit 130' INT TERM

if pgrep -x camera_node > /dev/null; then
    echo "Cámaras ya corriendo: se usan las existentes."
else
    echo "Arrancando cámaras (log: /tmp/vision_camaras.log)..."
    setsid "$DIR/start_cameras.sh" > /tmp/vision_camaras.log 2>&1 &
    GRUPOS+=($!)
    for _ in $(seq 30); do
        ros2 topic list 2>/dev/null | grep -qx /left/image_raw && break
        sleep 1
    done
fi

echo "Arrancando web_video_server (log: /tmp/vision_web.log)..."
setsid ros2 run web_video_server web_video_server --ros-args -p port:=$PUERTO \
    > /tmp/vision_web.log 2>&1 &
GRUPOS+=($!)

IP=$(tailscale ip -4 2>/dev/null | head -1)
[ -z "$IP" ] && IP=$(hostname -I | awk '{print $1}')
echo
echo "  Abrí en el navegador:  http://$IP:$PUERTO/stream?topic=$TOPICO"
echo "  Todos los tópicos:     http://$IP:$PUERTO/"
echo

# yolo_node escucha /left/camera/image_raw, pero la cámara publica /left/image_raw
if [ -z "$MODELO" ]; then
    MODELO="$REPO/modelos/yolo26n.pt"
    [ -f "$MODELO" ] || MODELO="$HOME/yolo26n.pt"
fi
ros2 run yolo_ros yolo_node --ros-args -p modelo:="$MODELO" -r /left/camera/image_raw:=/left/image_raw
