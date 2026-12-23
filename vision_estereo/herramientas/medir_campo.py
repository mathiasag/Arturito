#!/usr/bin/env python3
"""Mide /limon/posicion y /yolo/detecciones durante N s con el robot quieto en la marca de la cinta.

Para la prueba de campo a mano (la guía automática de campo registra mientras se mueve el robot). Con
scripts/start_limon.sh corriendo:  python3 medir_campo.py <cinta_mm> [segundos=15]
Imprime % de detección, confianza media, % con posición y la Z mediana contra la cinta.
"""
import sys, time
import numpy as np, rclpy
from rclpy.node import Node
from geometry_msgs.msg import PointStamped
from vision_msgs.msg import Detection2DArray

cinta = float(sys.argv[1]); dur = float(sys.argv[2]) if len(sys.argv) > 2 else 15.0
rclpy.init(); n = Node("medir_campo"); pos, dets = [], []
n.create_subscription(PointStamped, "/limon/posicion",
                      lambda m: pos.append((m.point.x, m.point.y, m.point.z)), 10)
n.create_subscription(Detection2DArray, "/yolo/detecciones",
                      lambda m: dets.append([d.results[0].hypothesis.score for d in m.detections if d.results]), 10)
fin = time.time() + dur
while time.time() < fin:
    rclpy.spin_once(n, timeout_sec=0.2)
nd = len(dets); con = [max(s) for s in dets if s]
print(f"cinta {cinta:.0f} mm, {dur:.0f} s: {nd} imágenes, detección {100*len(con)/max(nd,1):.0f} %"
      f" (conf. media {np.mean(con) if con else 0:.2f}, varias cajas en {sum(len(s)>1 for s in dets)}),"
      f" posición en {100*len(pos)/max(nd,1):.0f} %")
if pos:
    p = np.array(pos) * 1000
    z = p[:, 2]
    print(f"  Z mediana {np.median(z):.1f} mm (p10 {np.percentile(z,10):.1f}, p90 {np.percentile(z,90):.1f})"
          f" -> error {np.median(z)-cinta:+.1f} mm ({100*(np.median(z)-cinta)/cinta:+.1f} %);"
          f" X {np.median(p[:,0]):+.1f} Y {np.median(p[:,1]):+.1f} mm")
