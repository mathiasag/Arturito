import unittest
from types import SimpleNamespace

try:
    import cv2
    import numpy as np
except ImportError:
    cv2 = None

from gripper_marker import GripperMarker

P_LEFT = [[672., 0, 420, 0], [0, 672., 237, 0], [0, 0, 1, 0]]
P_RIGHT = [[672., 0, 420, -67.4], [0, 672., 237, 0], [0, 0, 1, 0]]
CALIBRATION = {'P_left': P_LEFT, 'P_right': P_RIGHT, 'lado_mm': 33.6, 'id': 11}


def picture(center, projection, ident=11, side=33.6, dy=0.):
    """La marca de frente en `center` (mm), como la vería la cámara de `projection`."""
    P = np.array(projection)
    code = cv2.aruco.drawMarker(cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_4X4_50), ident, 200)
    sheet = np.full((300, 300), 255, np.uint8)
    sheet[50:250, 50:250] = code
    corners = np.array([[-1, -1], [1, -1], [1, 1], [-1, 1]]) * side / 2
    world = np.column_stack([corners + center[:2], np.full(4, center[2]), np.full(4, 1000.)])
    pixels = world @ P.T
    pixels = pixels[:, :2] / pixels[:, 2:] + [0, dy]
    source = np.float32([[50, 50], [250, 50], [250, 250], [50, 250]]) - .5
    image = cv2.warpPerspective(sheet, cv2.getPerspectiveTransform(source, np.float32(pixels)), (640, 480),
                                flags=cv2.INTER_AREA, borderValue=128)
    return SimpleNamespace(encoding='mono8', width=640, height=480, step=640, data=image.tobytes())


@unittest.skipUnless(cv2, 'sin OpenCV')
class GripperMarkerTest(unittest.TestCase):
    def measure(self, center=(-20., 10., 600.), right=None, **kwargs):
        marker = GripperMarker(clock=lambda: 10.)
        marker.start()
        for _ in range(3):
            marker.frame('left')(picture(center, P_LEFT, **kwargs))
            marker.frame('right')(right or picture(center, P_RIGHT, **{k: v for k, v in kwargs.items() if k != 'dy'}))
        self.assertTrue(marker.ready(9.))
        self.assertFalse(marker.ready(11.))   # solo imágenes de después de parar
        return marker.locate(9., CALIBRATION)

    def test_finds_the_marker_in_camera_millimetres(self):
        seen, reason = self.measure()
        self.assertIsNone(reason)
        self.assertLess(np.linalg.norm(np.array(seen) - (-20., 10., 600.)), 6.)

    def test_says_why_it_cannot_measure(self):
        blank = SimpleNamespace(encoding='mono8', width=640, height=480, step=640, data=bytes(640 * 480))
        self.assertIn('derecha no la ve', self.measure(right=blank)[1])
        self.assertIn('izquierda no la ve', self.measure(ident=7)[1])
        self.assertIn('desnivel', self.measure(dy=8.)[1])
        self.assertIn('mide', self.measure(side=45.)[1])


if __name__ == '__main__':
    unittest.main()
