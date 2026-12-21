#!/usr/bin/env python3
"""Prueba simple de los motores de tracción, sin flashear: potencia fija (comando "d", máx. 25 %) por /base/comando.

CON LAS RUEDAS EN EL AIRE y la app sin mando habilitado. Se corre en la Pi:
  python3 probar_motores.py --ver              solo mira el estado, no arma ni mueve
  python3 probar_motores.py                    izquierda 5 s y después derecha 5 s
  python3 probar_motores.py izq --segundos 30  una sola, para medir con el tester (también der, ambas; --atras)
Ctrl+C detiene. Si el script muere, el firmware corta solo a los 300 ms. Con 25 % no salta el atasco (es desde 50 %).
"""
import argparse
import os
import time

os.environ.setdefault('ROS_AUTOMATIC_DISCOVERY_RANGE', 'LOCALHOST')
os.environ.setdefault('FASTDDS_BUILTIN_TRANSPORTS', 'UDPv4')
import rclpy
from nav_msgs.msg import Odometry
from rclpy.qos import qos_profile_sensor_data
from rclpy.signals import SignalHandlerOptions
from std_msgs.msg import String

p = argparse.ArgumentParser()
p.add_argument('rueda', nargs='?', default='una_por_una', choices=['izq', 'der', 'ambas', 'una_por_una'])
p.add_argument('--segundos', type=float, default=5)
p.add_argument('--duty', type=float, default=25, help='%%, el firmware recorta a 25')
p.add_argument('--atras', action='store_true')
p.add_argument('--ver', action='store_true')
a = p.parse_args()
if not (0 < a.duty <= 25 and 0 < a.segundos <= 300):
    p.error('duty hasta 25 y segundos hasta 300')

rclpy.init(signal_handler_options=SignalHandlerOptions.NO)   # con Ctrl+C todavía se manda "s" y "desarmar"
n = rclpy.create_node('probar_motores')
estado, vel = [None], [0., 0.]
pub = n.create_publisher(String, '/base/comando', 10)
n.create_subscription(String, '/base/estado', lambda m: estado.__setitem__(0, m.data), 10)
n.create_subscription(String, '/base/respuesta', lambda m: print('   S3:', m.data.strip()), 10)
n.create_subscription(Odometry, '/odom',
                      lambda m: vel.__setitem__(slice(None), [m.twist.twist.linear.x, m.twist.twist.angular.z]),
                      qos_profile_sensor_data)


def girar(s):
    fin = time.monotonic() + s
    while time.monotonic() < fin:
        rclpy.spin_once(n, timeout_sec=.02)


def mandar(texto):
    pub.publish(String(data=texto))


def prueba(nombre, izq, der):
    print(f'\n== {nombre}: {a.duty:.0f} % durante {a.segundos:.0f} s')
    pico, fin, aviso = 0., time.monotonic() + a.segundos, 0.
    while time.monotonic() < fin:
        mandar(f'd {izq:.0f} {der:.0f}')
        girar(.1)
        pico = max(pico, abs(vel[0]), abs(vel[1]) * .1)
        if time.monotonic() > aviso:
            aviso = time.monotonic() + 1
            print(f'   avance {vel[0] * 100:+.1f} cm/s, giro {vel[1]:+.2f} rad/s')
    mandar('s')
    girar(1)
    print(f'   -> {"el encoder VE movimiento" if pico > .005 else "el encoder NO ve movimiento: ¿la rueda giró?"}')


try:
    tope = time.monotonic() + 12   # el descubrimiento de ROS en la Pi a veces tarda
    while estado[0] is None and time.monotonic() < tope:
        girar(.2)
    girar(1)
    print('estado:', estado[0] or 'SIN DATOS de la base (¿agente de la S3?)')
    if estado[0] and not a.ver:
        mandar('armar')
        girar(.3)
        d = -a.duty if a.atras else a.duty
        if a.rueda in ('izq', 'una_por_una'):
            prueba('IZQUIERDA', d, 0)
        if a.rueda in ('der', 'una_por_una'):
            prueba('DERECHA', 0, d)
        if a.rueda == 'ambas':
            prueba('LAS DOS', d, d)
        print('\nestado final:', estado[0])
except KeyboardInterrupt:
    print('\ndetenido')
finally:
    if not a.ver and rclpy.ok():
        mandar('s')
        mandar('desarmar')
        girar(.3)
