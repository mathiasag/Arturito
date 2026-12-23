"""Lecturas del localizador estéreo y cero local vinculado al ArUco original."""

from collections import deque
from math import atan2, cos, degrees, dist, hypot, isfinite, radians, sin
from statistics import median
from threading import Lock
from time import monotonic


# Tamaño del limón (21/12): lado mayor de la caja de YOLO llevado a mm con la distancia. Calibre: grande 50,9 x 70,9 mm,
# chico 42,6 x 52,2 mm. La visión mide de más: los grandes dan ~84 mm de mediana (misiones del 3/12, con el soporte de
# las cámaras fijado), así que el corte no es el punto medio del calibre (~61). MEDIR con chicos reales: con 72, 91 % de
# los grandes grabados bien y 92 % de los chicos SIMULADOS (los grandes escalados por 52,2/70,9).
SIZE_THRESHOLD_MM = 72.
SIZE_SAMPLES = 9            # mediana de las últimas mediciones de cada limón
SIZE_MIN_SAMPLES = 3        # con menos, todavía sin clasificar
SIZE_MIN_Z_M = .45          # más cerca, casi siempre es una hoja delante del limón (profundidad falsa)
SAME_LEMON_M = .06          # entre imágenes, el mismo limón se corre menos que esto
TRACK_LOST_S = 2.5
LEMON_RADIUS_M = .025       # la distancia es a la cara del limón; el contorno se ve a la altura del centro


def box_size_mm(point, boxes, camera):
    """Lado mayor [mm] de la caja de YOLO del limón `point` (x, y, z en m), o None si no hay una medida confiable.
    boxes: [(u centro, v centro, ancho, alto, ...)] de la misma imagen; camera: (P de 12 valores, ancho, alto)."""
    x, y, z = point
    if camera is None or z < SIZE_MIN_Z_M:
        return None
    p, width, height = camera
    u, v = p[0] * x / z + p[2], p[5] * y / z + p[6]
    box = min((b for b in boxes if abs(b[0] - u) <= b[2] / 2 and abs(b[1] - v) <= b[3] / 2),
              key=lambda b: hypot(b[0] - u, b[1] - v), default=None)
    if box is None:
        return None
    bu, bv, bw, bh = box[:4]
    if bu - bw / 2 < 4 or bu + bw / 2 > width - 4 or bv - bh / 2 < 4 or bv + bh / 2 > height - 4:
        return None         # cortado por el borde de la imagen: se vería más chico
    return max(bw, bh) * (z + LEMON_RADIUS_M) / p[0] * 1000


class StereoReadings:
    def __init__(self, clock=monotonic):
        self.clock = clock
        self.lock = Lock()
        self.disparity_at = self.points_at = None
        self.frame_id = None
        self.points = []
        self.camera = None
        self.boxes = deque(maxlen=20)   # (stamp, cajas) de las últimas imágenes de YOLO
        self.tracks = []                # limones seguidos entre imágenes: posición, instante y tamaños medidos

    def set_camera(self, p, width, height):
        with self.lock:
            self.camera = (p, width, height) if p is not None and width and height else None

    def detections(self, stamp, boxes):
        with self.lock:
            self.boxes.append((stamp, boxes))

    def _classify(self, points, stamp):
        """Agrega size ('grande' o 'chico') y size_mm a los limones con mediciones suficientes. Con el lock tomado."""
        now = self.clock()
        boxes = next((b for s, b in self.boxes if s == stamp), []) if stamp is not None else []
        old = [t for t in self.tracks if now - t['at'] <= TRACK_LOST_S]
        seen = []
        for point in points:
            here = (point['x_m'], point['y_m'], point['z_m'])
            track = min((t for t in old if dist(t['point'], here) < SAME_LEMON_M),
                        key=lambda t: dist(t['point'], here), default=None)
            if track is None:
                track = {'sizes': deque(maxlen=SIZE_SAMPLES)}
            else:
                old = [t for t in old if t is not track]     # un limón no puede ser dos en la misma imagen
            track.update(point=here, at=now)
            size = box_size_mm(here, boxes, self.camera)
            if size is not None:
                track['sizes'].append(size)
            if len(track['sizes']) >= SIZE_MIN_SAMPLES:
                size = median(track['sizes'])
                point.update(size='grande' if size > SIZE_THRESHOLD_MM else 'chico', size_mm=round(size))
            seen.append(track)
        self.tracks = seen + old

    def disparity(self):
        with self.lock:
            self.disparity_at = self.clock()

    def positions(self, frame_id, positions, stamp=None):
        points = [{'x_m': x, 'y_m': y, 'z_m': z} for x, y, z in positions
                  if all(map(isfinite, (x, y, z))) and z > 0][:20]
        with self.lock:
            self._classify(points, stamp)
            self.frame_id, self.points_at, self.points = frame_id, self.clock(), points

    def snapshot(self):
        with self.lock:
            now = self.clock()
            depth = self.disparity_at is not None and now - self.disparity_at <= 2.5
            fresh = depth and self.points_at is not None and now - self.points_at <= 2.
            points = self.points if fresh else []
            return {'status': 'located' if points else 'searching' if depth else 'waiting',
                    'frame_id': self.frame_id if fresh else None, 'lemons': list(points)}

    def target_frame(self):
        """La última imagen de /limon/todos: (instante de recepción, marco, todos sus limones)."""
        with self.lock:
            return self.points_at, self.frame_id, list(self.points)


# Centro de giro medido respecto de J1 en ir_a_parada.py [m].
BASE_CENTER = (.080, -.005)


def make_origin(mark, odom):
    marker_id, position_mm, normal_deg, views = mark
    x, y, z = (float(i) / 1000 for i in position_mm)
    normal = radians(float(normal_deg))
    dx, dy = BASE_CENTER[0] - x, BASE_CENTER[1] - y
    # En el plano, +X de la marca sale de su cara impresa y +Y gira 90°.
    x_at_mark = cos(normal) * dx + sin(normal) * dy
    y_at_mark = -sin(normal) * dx + cos(normal) * dy
    yaw_at_mark = atan2(sin(radians(90) - normal), cos(radians(90) - normal))
    return {'marker_id': int(marker_id), 'samples': int(views), 'distance_m': hypot(dx, dy),
            'at_marker': {'x_m': x_at_mark, 'y_m': y_at_mark, 'yaw_deg': degrees(yaw_at_mark)},
            'marker_in_arm': {'x_m': x, 'y_m': y, 'z_m': z, 'normal_deg': float(normal_deg)},
            'odom_origin': {key: odom[key] for key in ('x_m', 'y_m', 'yaw_rad')}}


def with_displacement(origin, odom):
    if origin is None:
        return None
    result = dict(origin, displacement=None)
    if odom is not None:
        start = origin['odom_origin']
        dx, dy = odom['x_m'] - start['x_m'], odom['y_m'] - start['y_m']
        heading = start['yaw_rad']
        turn = odom['yaw_rad'] - heading
        result['displacement'] = {'x_m': cos(heading) * dx + sin(heading) * dy,
                                  'y_m': -sin(heading) * dx + cos(heading) * dy,
                                  'yaw_deg': degrees(atan2(sin(turn), cos(turn)))}
    return result
