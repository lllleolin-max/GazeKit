import unittest

from gazekit.aoi_sensitivity import compare, eye_sizes


class TestSizes(unittest.TestCase):
    def test_nested_increment(self):
        rows = [
            dict(
                aoi_label=r.name,
                count=i,
                duration_ms=i * 25,
                mean_ms=25,
                threshold=0.5,
                face_duration_ratio=i / 4,
            )
            for i, r in enumerate(eye_sizes(), 1)
        ]
        result = compare(rows, eye_sizes())
        self.assertEqual([r["added_duration_ms"] for r in result], [None, 25, 25])
        self.assertEqual([r["width_ipd"] for r in result], [1.3, 1.5, 1.8])
        with self.assertRaises(ValueError):
            compare(rows[:-1], eye_sizes())
        rows[1]["count"] = 0
        with self.assertRaises(ValueError):
            compare(rows, eye_sizes())
