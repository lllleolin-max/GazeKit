import unittest

from gazekit.dynamic_aoi import Region, validate_regions
from gazekit.face_geometry import Face


class TestDynamic(unittest.TestCase):
    def test_preset_and_inclusive_edges(self):
        r = Region.eyes(width=1.5)
        self.assertTrue(r.contains((0.75, 0.28)))
        self.assertFalse(r.contains((0.75, 0.29)))
        self.assertTrue(r.contains((-0.75, -0.32)))
        f = Face((0, 0, 100, 100), (30, 40), (70, 40))
        self.assertEqual(r.corners(f)[0], (20, 27.2))

    def test_invalid_region_sets(self):
        for names in [
            [],
            ["face"],
            ["eye", "EYE"],
            ["eye", "eye_count"],
            ["other_face"],
            ["eye_small", "eye_medium", "eye_large"],
        ]:
            with self.assertRaises(ValueError):
                validate_regions([Region.eyes(name) for name in names])
        with self.assertRaises(ValueError):
            Region("oops", 0, 0, 0, 1)
        with self.assertRaises(ValueError):
            Region.eyes(width=1.7)
