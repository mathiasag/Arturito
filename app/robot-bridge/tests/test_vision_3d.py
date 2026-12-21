import math
import unittest

from vision_3d import StereoReadings, make_origin, with_displacement


class VisionTest(unittest.TestCase):
    def test_expired_positions_and_disparity(self):
        now = 0.
        readings = StereoReadings(clock=lambda: now)
        self.assertEqual(readings.snapshot()['status'], 'waiting')
        readings.disparity()
        self.assertEqual(readings.snapshot()['status'], 'searching')
        readings.positions('camera', [(0.1, 0.05, 0.65), (0, 0, float('nan')), (0, 0, -1)])
        self.assertEqual(readings.snapshot()['lemons'], [{'x_m': .1, 'y_m': .05, 'z_m': .65}])
        now += 2.3
        self.assertEqual(readings.snapshot()['status'], 'searching')
        now += .3
        self.assertEqual(readings.snapshot()['status'], 'waiting')

    def sized(self, side_px, z=.7, u=320., images=3):
        """Un limón quieto visto `images` veces con una caja de side_px de alto."""
        now = [0.]
        readings = StereoReadings(clock=lambda: now[0])
        readings.set_camera([670., 0, 320., 0, 0, 670., 240., 0, 0, 0, 1., 0], 640, 480)
        for i in range(images):
            now[0] += .4
            readings.disparity()
            readings.detections((i, 0), [(u, 240., side_px * .75, side_px, 'limon', .9)])
            readings.positions('camera', [((u - 320.) * z / 670., 0., z)], (i, 0))
        return readings.snapshot()['lemons'][0]

    def test_size_does_not_depend_on_distance(self):
        for z in (.5, .7, 1.):
            px = 670. / (z + .025) / 1000
            self.assertEqual(self.sized(84 * px, z)['size'], 'grande')      # lo que miden los grandes el 3/12
            self.assertEqual(self.sized(84 * px, z)['size_mm'], 84)
            self.assertEqual(self.sized(62 * px, z)['size'], 'chico')       # 84 · 52,2 / 70,9

    def test_size_needs_reliable_samples(self):
        self.assertNotIn('size', self.sized(80., images=2))
        self.assertNotIn('size', self.sized(80., z=.40))           # profundidad falsa
        self.assertNotIn('size', self.sized(80., u=20.))           # cortado por el borde

    def test_two_lemons_keep_their_own_size_and_a_bad_image_does_not_flip_it(self):
        readings = StereoReadings(clock=lambda: 0.)
        readings.set_camera([670., 0, 320., 0, 0, 670., 240., 0, 0, 0, 1., 0], 640, 480)
        big, small = (-.1, 0., .7), (.1, 0., .7)
        for i in range(5):
            height = 40. if i == 4 else 80.                        # la última, medio tapado por una hoja
            readings.detections((i, 0), [(320 - 67 / .7, 240., 60., height), (320 + 67 / .7, 240., 45., 57.)])
            readings.positions('camera', [big, small] if i % 2 else [small, big], (i, 0))
        _, _, lemons = readings.target_frame()
        self.assertEqual({p['x_m']: p['size'] for p in lemons}, {-.1: 'grande', .1: 'chico'})

    def test_boxes_of_another_image_are_ignored(self):
        readings = StereoReadings(clock=lambda: 0.)
        readings.set_camera([670., 0, 320., 0, 0, 670., 240., 0, 0, 0, 1., 0], 640, 480)
        for i in range(5):
            readings.detections((i, 0), [(320., 240., 60., 80.)])
            readings.positions('camera', [(0., 0., .7)], (i, 1))
        self.assertNotIn('size', readings.target_frame()[2][0])

    def test_origin_uses_robot_center_and_tracks_signed_displacement(self):
        origin = make_origin((0, (-920, -5, 220), 0, 7), {'x_m': 3., 'y_m': 4., 'yaw_rad': math.pi / 2})
        self.assertAlmostEqual(origin['distance_m'], 1.)
        self.assertEqual(origin['at_marker'], {'x_m': 1., 'y_m': 0., 'yaw_deg': 90.})
        result = with_displacement(origin, {'x_m': 3., 'y_m': 5., 'yaw_rad': math.pi / 2})
        self.assertAlmostEqual(result['displacement']['x_m'], 1.)
        self.assertAlmostEqual(result['displacement']['y_m'], 0.)
