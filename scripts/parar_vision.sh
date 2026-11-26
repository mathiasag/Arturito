#!/usr/bin/env bash
# Apaga la visión entera (26/11). vision.sh lanza start_limon.sh con setsid: cámaras, estéreo, detector y localizador
# quedan en un grupo de procesos, que sigue existiendo aunque start_limon.sh muera. Antes la pausa de la app mandaba
# TERM solo a start_limon.sh y quedaban nodos huérfanos (detector y localizador vivos, uno colgado; hubo que reiniciar
# la Pi). Acá: TERM a cada grupo con algún nodo de la visión y, si a los 5 s queda algo, KILL.
NODOS='start_limon\.sh|camera_ros/camera_node|image_proc/rectify_node|stereo_image_proc/disparity_node|yolo_ros/(detector|localizador)_node|limon\.launch\.py'
propio=$(ps -o pgid= $$ | tr -d ' ')
grupos() { ps -eo pgid=,args= | grep -E "$NODOS" | grep -v grep | awk -v p="$propio" '$1 > 1 && $1 != p {print $1}' | sort -u; }
g=$(grupos)
[ -z "$g" ] && { echo "la visión no corre"; exit 0; }
for x in $g; do kill -TERM -- "-$x" 2>/dev/null; done
for _ in $(seq 50); do [ -z "$(grupos)" ] && { echo "visión apagada"; exit 0; }; sleep 0.1; done
for x in $(grupos); do kill -KILL -- "-$x" 2>/dev/null; done
sleep 0.5
[ -z "$(grupos)" ] && echo "visión apagada (con KILL)" || { echo "quedan procesos de la visión"; exit 1; }
