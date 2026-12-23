"""El ArUco de la pinza visto por las dos cámaras durante el agarre (22/12): dónde está, en el marco de la cámara (mm)."""
from collections import deque
from time import monotonic

SIDE_TOLERANCE, MAX_VERTICAL_PX = .1, 3.   # lado medido ±10 %; más desnivel que esto: las cámaras se corrieron


class GripperMarker:
    """Las imágenes rectificadas solo se piden mientras `measuring` (ros_source.on_demand)."""

    def __init__(self, clock=monotonic):
        self.clock, self.measuring = clock, False
        self.frames = {'left': deque(maxlen=4), 'right': deque(maxlen=4)}

    def start(self):
        for frames in self.frames.values():
            frames.clear()
        self.measuring = True

    def stop(self):
        self.measuring = False

    def frame(self, side):
        return lambda message: self.frames[side].append((self.clock(), message))

    def ready(self, since, count=3):
        return all(sum(at >= since for at, _ in list(frames)) >= count for frames in self.frames.values())

    def locate(self, since, calibration):
        """((x, y, z) mm del centro de la marca o None, motivo). calibration: camara_brazo_aruco.json."""
        import cv2
        import numpy as np
        from vision import image_to_bgr
        dictionary = cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_4X4_50)
        parameters = cv2.aruco.DetectorParameters_create()
        parameters.cornerRefinementMethod = cv2.aruco.CORNER_REFINE_SUBPIX
        corners = {}
        for side, frames in self.frames.items():
            seen = []
            for at, message in list(frames):
                image = image_to_bgr(cv2, np, message) if at >= since else None
                if image is None:
                    continue
                found, ids, _ = cv2.aruco.detectMarkers(cv2.cvtColor(image, cv2.COLOR_BGR2GRAY), dictionary,
                                                        parameters=parameters)
                seen += [c.reshape(4, 2) for c, i in zip(found, [] if ids is None else ids.ravel())
                         if i == calibration['id']]
            if not seen:
                return None, f"la cámara {'izquierda' if side == 'left' else 'derecha'} no la ve"
            corners[side] = np.median(seen, axis=0)
        left, right = (np.array(calibration[key], float) for key in ('P_left', 'P_right'))
        vertical = float(np.mean(corners['left'][:, 1] - corners['right'][:, 1]))
        if abs(vertical) > MAX_VERTICAL_PX:
            return None, f'desnivel de {vertical:+.1f} px entre las cámaras: se corrieron'
        focal, baseline = left[0, 0], -right[0, 3] / right[0, 0] * 1000.
        disparity = corners['left'][:, 0] - corners['right'][:, 0] - (left[0, 2] - right[0, 2])
        if disparity.min() <= 1.:
            return None, 'distancia no válida'
        z = focal * baseline / disparity
        points = np.column_stack([(corners['left'][:, 0] - left[0, 2]) * z / focal,
                                  (corners['left'][:, 1] - left[1, 2]) * z / focal, z])
        side_mm = float(np.mean(np.linalg.norm(points - np.roll(points, 1, axis=0), axis=1)))
        if abs(side_mm / calibration['lado_mm'] - 1.) > SIDE_TOLERANCE:
            return None, f'mide {side_mm:.0f} mm y no {calibration["lado_mm"]:.0f}'
        return tuple(float(v) for v in points.mean(axis=0)), None
