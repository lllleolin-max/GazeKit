import unittest

from gazekit.time_alignment import MS, Match, Timeline


class TestTimeline(unittest.TestCase):
    def test_nearest_integer_and_inclusive_gap(self):
        t = 2**61 + 1
        query = Timeline([t, t + 2, t + 10])
        self.assertEqual(query.nearest(t + 1, max_gap_ns=1), Match(0, t, 1))
        self.assertEqual(query.nearest(t + 2, max_gap_ns=0).index, 1)
        self.assertEqual(query.nearest(t - 50 * MS).index, 0)
        self.assertEqual(query.nearest(t + 11).index, 2)
        self.assertIsNone(query.nearest(t + 11, max_gap_ns=0))
        self.assertIsNone(query.nearest(t - 50 * MS - 1))

    def test_bad_timestamps(self):
        for times in ([], [1, 1], [2, 1], [1.0], [True]):
            with self.assertRaises((TypeError, ValueError)):
                Timeline(times)
        with self.assertRaises(ValueError):
            Timeline([1]).nearest(1, max_gap_ns=-1)
        with self.assertRaises(TypeError):
            Timeline([1]).nearest(1.0)
