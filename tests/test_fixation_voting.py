import unittest

from gazekit.fixation_voting import Votes, summarize


class TestVoting(unittest.TestCase):
    def test_tie_missing_and_threshold(self):
        v = Votes(["a", "b"])
        self.assertEqual(v.decide().label, "no_samples")
        v.add(None)
        self.assertEqual(v.decide().label, "no_valid_gaze")
        self.assertIsNone(v.decide().flags["a"])
        v.add({"face": True, "nonface": False, "a": True, "b": True})
        v.add({"face": False, "nonface": True, "a": False, "b": False})
        d = v.decide()
        self.assertEqual(
            (d.total, d.valid, d.label, d.ratios["a"]), (3, 2, "face", 0.5)
        )
        self.assertEqual(
            d.flags, dict(face=True, nonface=False, a=True, b=True, other_face=False)
        )
        self.assertEqual(v.decide(0.51).label, "below_threshold")
        self.assertEqual(
            v.decide(0.51).flags,
            dict(face=None, nonface=None, a=False, b=False, other_face=None),
        )

    def test_duration_dedup_and_undefined(self):
        v = Votes(["a", "b"])
        empty = v.decide()
        v.add(dict(face=True, nonface=False, a=True, b=True))
        both = v.decide()
        v.add(dict(face=False, nonface=True, a=False, b=False))
        v.add(dict(face=False, nonface=True, a=False, b=False))
        outside = v.decide()
        rows = summarize(
            [(30_000_000, both), (40_000_000, empty), (60_000_000, outside)]
        )
        self.assertEqual([r["duration_ms"] for r in rows], [30, 60, 30, 30, 0])
        self.assertEqual(rows[0]["duration_ratio"], 1 / 3)
        self.assertIsNone(rows[-1]["mean_ms"])
        self.assertIsNone(rows[1]["face_duration_ratio"])

    def test_reject_malformed_votes(self):
        v = Votes(["eye"])
        for hits in [
            {},
            dict(face=True, nonface=True, eye=False),
            dict(face=False, nonface=True, eye=True),
            dict(face=1, nonface=0, eye=1),
        ]:
            with self.assertRaises(ValueError):
                v.add(hits)
        self.assertEqual(v.total, 0)
        for cut in [0, -1, 1.1, True, float("nan")]:
            with self.assertRaises(ValueError):
                v.decide(cut)
        with self.assertRaises(ValueError):
            summarize([(5, v.decide()), (10, v.decide(0.9))])
