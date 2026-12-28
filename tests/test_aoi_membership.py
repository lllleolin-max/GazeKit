import unittest

from gazekit.aoi_membership import Membership
from gazekit.dynamic_aoi import Region
from gazekit.face_geometry import Face


class TestMembership(unittest.TestCase):
    def test_clip_overlap_and_missing(self):
        f = Face((0, 0, 100, 100), (30, 40), (70, 40))
        classify = Membership([Region.eyes(), Region("wide", -5, -5, 5, 5)])
        self.assertEqual(
            classify(f, (20, 40)),
            {"face": True, "nonface": False, "eye": True, "wide": True},
        )
        self.assertTrue(classify(f, (0, 0))["wide"])
        self.assertFalse(classify(f, (-1, 40))["wide"])
        self.assertTrue(classify(f, (-1, 40))["nonface"])
        self.assertIsNone(classify(None, (50, 40)))
        self.assertIsNone(classify(f, None))

    def test_face_adjustment(self):
        f = Face((0, 0, 100, 100), (30, 40), (70, 40))
        c = Membership([Region.eyes()], margins=(-0.3, 0, 0, 0))
        self.assertFalse(c(f, (20, 40))["eye"])
        self.assertTrue(c(f, (30, 40))["eye"])
