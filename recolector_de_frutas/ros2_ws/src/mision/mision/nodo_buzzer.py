"""Aviso acústico (H8 de la guía R2): buzzer pasivo MH-FMD en el GPIO 13 (pin 33, IO13 del HAT) de la Pi 5.

PWM por hardware (21/12; antes, por software en el GPIO 27, sonaba áspero). El `dtoverlay` y `buzzer-pwm.service`, que
habilita el canal sin root, están en el README del paquete. El módulo trae un PNP y se activa por nivel BAJO: callado =
pin en ALTO. VCC a 3,3 V, nunca a 5 V (el PNP no se apagaría).

Escucha `/base/estado` (texto de la S3), `/bumpers` (bits frente, izq., der.), `/range/{frente,izq,der}` (HC-SR04)
y `/brazo/estado` (texto de la WROOM).
`/buzzer/aviso` (String con el nombre de un sonido) deja que otro nodo o el puente pida uno (p. ej. 'mision').
Suena solo en los cambios: con la seta apretada desde el encendido no queda pitando.
"""

import glob
import os
import re
import time

import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from sensor_msgs.msg import Range
from std_msgs.msg import String, UInt8

# (frecuencia Hz, duración ms); 0 Hz = silencio. Arriba de ~650 Hz porque más abajo el buzzer suena débil (Keepon).
SONIDOS = {
    'listo': [(1319, 120)],
    'armada': [(1760, 80), (0, 60), (1760, 80)],
    'homing': [(1319, 90), (1760, 140)],
    'mision': [(1319, 90), (1568, 90), (1760, 160)],
    'fin': [(1760, 90), (1319, 160)],
    'bateria': [(880, 500), (0, 150), (880, 500)],
    'emergencia': [(1760, 180), (1175, 180)] * 5,
    'enlace': [(880, 150), (0, 100)] * 4,
    'obstaculo': [(1047, 70), (0, 50)] * 3,
}

ENLACE_S = 3.0   # sin /base/estado ni /brazo/estado durante este tiempo = enlace perdido (llegan a 2 y 10 Hz)
# 1/12 (pedido del usuario): HC-SR04 con algo a menos de OBSTACULO_M = la distancia a la que frena la base
# (base_config.h, 0,20 m); despejado recién arriba de OBSTACULO_LIBRE_M para no pitar en el borde.
OBSTACULO_M, OBSTACULO_LIBRE_M = 0.20, 0.25


class Avisos:
    """Lógica sin ROS ni GPIO: recibe los mensajes y devuelve qué sonidos tocar (pruebas en test_buzzer.py)."""

    def __init__(self):
        self.prev = {}        # última condición vista de cada cosa; ausente = todavía no se vio (no suena)
        self.ultimo = {}      # hora del último mensaje de 'base' y 'brazo'

    def _cambio(self, clave, valor, sonido_si, sonido_no=None):
        anterior = self.prev.get(clave)
        self.prev[clave] = valor
        if anterior is None or anterior == valor:
            return []
        return [sonido_si] if valor else ([sonido_no] if sonido_no else [])

    def base(self, texto, ahora):
        self.ultimo['base'] = ahora
        s = self._cambio('enlace_base', True, 'listo')
        campos = texto.split()
        s += self._cambio('armada', bool(campos) and campos[0] == 'ARMADA', 'armada')
        s += self._cambio('emergencia_base', bool(re.search(r'\b(SETA|VUELCO)\b', texto)), 'emergencia')
        s += self._cambio('bateria', 'BATERIA_BAJA' in campos, 'bateria')
        return s

    def rango(self, sensor, metros):
        """HC-SR04: +Inf = nada al alcance; NaN = sin eco (se ignora). Suena al entrar alguno de los 3."""
        if metros != metros:
            return []
        antes = self.prev.get('cerca_' + sensor, False)
        self.prev['cerca_' + sensor] = metros < (OBSTACULO_LIBRE_M if antes else OBSTACULO_M)
        cerca = any(v for k, v in self.prev.items() if k.startswith('cerca_'))
        return self._cambio('obstaculo', cerca, 'obstaculo')

    def bumpers(self, bits):
        return self._cambio('bumper', bits != 0, 'emergencia')

    def brazo(self, texto, ahora):
        self.ultimo['brazo'] = ahora
        s = self._cambio('enlace_brazo', True, 'listo')
        return s + self._cambio('cero', bool(re.search(r'(?:^|;)c=111(?:;|$)', texto)), 'homing')

    def vigilar(self, ahora):
        s = []
        for parte, t in self.ultimo.items():
            s += self._cambio('enlace_' + parte, ahora - t < ENLACE_S, 'listo', 'enlace')
        return s


class Buzzer:
    """PWM por hardware por sysfs. Sin el canal (notebook, simulación) no suena: solo deja el aviso en el log."""

    # PWM0 del RP1, canal 1 = GPIO 13. Por dirección: el número de pwmchip cambia.
    CANAL = '/sys/devices/platform/axi/*/1f00098000.pwm/pwm/pwmchip*/pwm1'

    def __init__(self, log, canal=CANAL):
        rutas = glob.glob(canal)
        self.ruta = rutas[0] if rutas and os.access(rutas[0] + '/duty_cycle', os.W_OK) else None
        if self.ruta:
            log.info(f'buzzer en {self.ruta}')
        else:
            log.warn('sin acceso al PWM del GPIO 13: el buzzer no suena (¿buzzer-pwm.service?)')

    def _poner(self, archivo, valor):
        with open(f'{self.ruta}/{archivo}', 'w') as f:
            f.write(str(valor))

    def tono(self, hz):
        if self.ruta is None:
            return
        periodo = int(1e9 / (hz or 1000))   # ns
        self._poner('duty_cycle', 0)        # antes que el período: nunca puede quedar más largo que él
        self._poner('period', periodo)
        self._poner('duty_cycle', periodo // 2 if hz > 0 else periodo)   # callado = siempre en alto

    def cerrar(self):
        self.tono(0)


class NodoBuzzer(Node):
    def __init__(self):
        super().__init__('nodo_buzzer')
        self.buzzer = Buzzer(self.get_logger())
        self.avisos = Avisos()
        self.cola, self.fin_nota = [], 0.0
        self.create_subscription(String, '/base/estado', lambda m: self.tocar(self.avisos.base(m.data, time.monotonic())), 10)
        self.create_subscription(UInt8, '/bumpers', lambda m: self.tocar(self.avisos.bumpers(m.data)), 10)
        for s in ('frente', 'izq', 'der'):
            self.create_subscription(Range, '/range/' + s,
                                     lambda m, s=s: self.tocar(self.avisos.rango(s, m.range)), qos_profile_sensor_data)
        self.create_subscription(String, '/brazo/estado', lambda m: self.tocar(self.avisos.brazo(m.data, time.monotonic())), 10)
        self.create_subscription(String, '/buzzer/aviso', lambda m: self.tocar([m.data.strip()]), 10)
        self.create_timer(0.01, self.paso)
        self.create_timer(0.5, lambda: self.tocar(self.avisos.vigilar(time.monotonic())))
        self.tocar(['listo'])

    def tocar(self, nombres):
        for n in nombres:
            if n not in SONIDOS:
                self.get_logger().warn(f'sonido desconocido: {n!r}')
                continue
            self.get_logger().info(f'aviso: {n}')
            if n in ('emergencia', 'enlace'):   # las alarmas pasan adelante de lo que estaba sonando
                self.cola, self.fin_nota = [], 0.0
            self.cola += SONIDOS[n] + [(0, 80)]

    def paso(self):
        ahora = time.monotonic()
        if ahora < self.fin_nota:
            return
        if not self.cola:
            if self.fin_nota:
                self.buzzer.tono(0)
                self.fin_nota = 0.0
            return
        hz, ms = self.cola.pop(0)
        self.buzzer.tono(hz)
        self.fin_nota = ahora + ms / 1000


def main():
    rclpy.init()
    nodo = NodoBuzzer()
    try:
        rclpy.spin(nodo)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        nodo.buzzer.cerrar()
        nodo.destroy_node()
        rclpy.try_shutdown()
