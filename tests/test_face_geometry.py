import math
import unittest

from gazekit.face_geometry import Face


class TestGeometry(unittest.TestCase):
    def test_rotation_scale_eye_order_roundtrip(self):
        for angle in (-1, 0, 0.7, 1.4):
            for size in (1, 10, 100):
                x, y = math.cos(angle) * size, math.sin(angle) * size
                a, b = (50 - x, 50 - y), (50 + x, 50 + y)
                f = Face((0, 0, 100, 100), b, a)
                self.assertEqual(f, Face(f.box, a, b))
                self.assertAlmostEqual(f.distance, 2 * size)
                for p in ((0, 0), (0.5, 0), (-0.4, 0.2)):
                    u, v = f.local(f.pixel(p))
                    self.assertAlmostEqual(u, p[0])
                    self.assertAlmostEqual(v, p[1])
        self.assertEqual(Face((0, 0, 10, 10), (2, 2), (4, 2)).local((3, 4)), (0, 1))

    def test_signed_margins_and_invalid_geometry(self):
        f = Face((0, 0, 100, 200), (1, 2), (3, 4))
        self.assertEqual(f.bounds((0.1, -0.2, 0.2, -0.1)), (-10, -40, 80, 180))
        with self.assertRaises(ValueError):
            f.bounds((-0.5, -0.5, 0, 0))
        for a in [(3, 4), (3, 4 + 1e-9), (float("nan"), 2)]:
            with self.assertRaises(ValueError):
                Face(f.box, a, (3, 4))
