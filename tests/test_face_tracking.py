import unittest

from gazekit.face_geometry import Face
from gazekit.face_tracking import Tracker, Tracking


class TestTrack(unittest.TestCase):
    def test_no_carry_jump_reset_and_ambiguity(self):
        near = Face((0, 0, 100, 100), (30, 40), (70, 40))
        far = Face((500, 0, 600, 100), (530, 40), (570, 40))
        tracker = Tracker((100, 100))
        self.assertEqual(tracker.select(1, [far, near]).index, 1)
        self.assertIsNone(tracker.select(2, []).face)
        self.assertEqual(tracker.select(3, [far]).status, "jump_rejected")
        self.assertEqual(tracker.select(4, [far], section="new").face, far)
        self.assertEqual(
            tracker.select(5, [near], ambiguous=True).status, "ambiguous_detection"
        )
        self.assertEqual(tracker.select(6, [None]).status, "invalid_landmarks")
        self.assertEqual(tracker.select(7, [far], section="new").status, "tracked")
        self.assertEqual(tracker.select(250_000_008, [near], section="new").face, near)
        with self.assertRaises(ValueError):
            tracker.select(0, [])
        with self.assertRaises(ValueError):
            Tracking(center_x=2)
