import tempfile
import unittest
from pathlib import Path

from gazekit.neon_reader import load, rows


class TestReader(unittest.TestCase):
    def test_ids_missing_and_coverage(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            ts = 2**61 + 5
            base = "recording id,section id,timestamp [ns]"

            def put(name, data):
                (p / (name + ".csv")).write_text(data, encoding="utf-8-sig")

            put("world_timestamps", f"{base}\nr,raw,{ts}\n")
            put(
                "gaze",
                f"{base},fixation id,gaze x [px],gaze y [px],worn,blink id\nr,raw,{ts},007.0,1,nan,1.0,\n",
            )
            put("gaze_on_face", f"{base}\nr,a,{ts}\nr,b,{ts}\n")
            put(
                "fixations",
                f"recording id,section id,fixation id,start timestamp [ns],end timestamp [ns]\nr,raw,007,{ts},{ts + 2}\n",
            )
            put(
                "face_positions",
                f"{base},p1 x [px],p1 y [px],p2 x [px],p2 y [px],eye left x [px],eye left y [px],eye right x [px],eye right y [px]\nr,a,{ts},0,0,100,100,30,40,70,40\n",
            )
            result = load(p, p)
            sample = list(result["samples"])[0]
            self.assertEqual(sample["time_ns"], ts)
            self.assertEqual(sample["fixation_id"], "007")
            self.assertTrue(sample["worn"])
            self.assertIsNone(sample["enrichment"])
            self.assertIsNone(sample["point"])
            self.assertEqual(result["detections"][0]["box"], (0, 0, 100, 100))
            put("world_timestamps", f"{base}\ns,raw,{ts}\n")
            with self.assertRaises(ValueError):
                load(p, p)

    def test_duplicate_header(self):
        with tempfile.TemporaryDirectory() as tmp:
            file = Path(tmp) / "bad.csv"
            file.write_text("id,id\n1,2\n", encoding="utf8")
            with self.assertRaises(ValueError):
                list(rows(file, ("id",)))
