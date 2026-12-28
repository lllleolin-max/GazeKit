import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path

from examples.make_neon import generate
from gazekit import neon_reader
from gazekit.analysis import analyze, configured
from gazekit.cli import main
from gazekit.synthetic import recording


class TestRecipe(unittest.TestCase):
    def test_reference(self):
        sample = recording()
        self.assertEqual(
            sample,
            json.loads(Path("examples/synthetic.json").read_text(encoding="utf8")),
        )
        output = analyze(sample)
        self.assertEqual(
            output["quality"], dict(valid=12, blink=1, invalid_gaze=1, no_detection=1)
        )
        self.assertEqual(
            [row["aoi_label"] for row in output["fixations"]],
            ["face", "face", "nonface", "no_valid_gaze", "no_samples", "face"],
        )
        self.assertEqual(
            [row["duration_ms"] for row in output["summary"]],
            [180, 60, 60, 120, 120, 60],
        )
        self.assertEqual(output["fixations"][0]["eye_small_ratio"], 0.5)
        self.assertEqual(output["fixations"][1]["eye_small"], 0)
        self.assertEqual(output["fixations"][1]["eye_medium"], 1)
        self.assertEqual(output["fixations"][5]["other_face"], 1)
        self.assertEqual(
            [r["added_duration_ms"] for r in output["eye_sizes"]], [None, 60, 0]
        )

    def test_neon_roundtrip(self):
        with tempfile.TemporaryDirectory() as tmp:
            a, b = generate(Path(tmp) / "demo")
            before, after = [], []
            self.assertEqual(
                analyze(recording(), on_sample=before.append),
                analyze(neon_reader.load(a, b), on_sample=after.append),
            )
            self.assertEqual(before, after)

    def test_boundary_assignment(self):
        rec = recording()
        rec["samples"][4].update(
            fixation_id="01", time_ns=rec["fixations"][0]["end_ns"]
        )
        rec["samples"][5].update(fixation_id="absent")
        rec["samples"][6].update(section="other", fixation_id="")
        rows = []
        result = analyze(rec, on_sample=rows.append)
        self.assertFalse(rows[4]["assigned"])
        self.assertEqual(rows[6]["quality"], "no_frame")
        self.assertEqual(result["diagnostics"]["unknown_fixation_gaze"], 1)
        self.assertEqual(result["diagnostics"]["out_of_interval_gaze"], 1)
        self.assertEqual(result["fixations"][0]["gaze_count"], 4)

    def test_detection_and_section_quality(self):
        rec = recording()
        rec["samples"][0].update(enrichment="")
        rec["samples"][1].update(enrichment=None)
        rec["samples"][2].update(enrichment="other")
        rec["samples"][3].update(worn=False, blink=True)
        rec["detections"][2]["eye_a"] = None
        rec["detections"].append(dict(rec["detections"][3], enrichment="extra"))
        rows = []
        analyze(rec, on_sample=rows.append)
        self.assertEqual(
            [r["quality"] for r in rows[:8]],
            [
                "outside_enrichment",
                "ambiguous_section",
                "section_mismatch",
                "not_worn",
                "invalid_landmarks",
                "invalid_landmarks",
                "ambiguous_detection",
                "ambiguous_detection",
            ],
        )
        rec = recording()
        rec["detections"][0]["time_ns"] += 1
        analyze(rec, max_gap_ms=0, on_sample=rows.append)
        self.assertEqual(rows[-15]["quality"], "detection_gap")

    def test_rejections(self):
        for config in (
            {"thresold": 0.5},
            {"threshold": 0},
            {"max_gap_ms": 51},
            {"regions": []},
            {"margins": [0, 0, -1, 0]},
        ):
            with self.assertRaises(ValueError):
                configured(recording(), config)
        for key in ("frames", "fixations", "samples"):
            rec = recording()
            rec[key].append(rec[key][0])
            with self.assertRaises(ValueError):
                analyze(rec)

    def test_cli_custom_and_overwrite(self):
        with (
            tempfile.TemporaryDirectory() as tmp,
            contextlib.redirect_stdout(io.StringIO()),
            contextlib.redirect_stderr(io.StringIO()),
        ):
            dest = Path(tmp) / "results"
            args = [
                "analyze",
                "--input",
                "examples/synthetic.json",
                "--config",
                "examples/custom.json",
                "--out",
                str(dest),
            ]
            self.assertEqual(main(args), 0)
            self.assertEqual(main(args), 2)
            content = json.loads((dest / "result.json").read_text(encoding="utf8"))
            self.assertIn("inner", content["fixations"][0])
            replay = Path(tmp) / "replay"
            self.assertEqual(
                main(
                    [
                        "demo",
                        "--config",
                        str(dest / "config.json"),
                        "--out",
                        str(replay),
                    ]
                ),
                0,
            )
            self.assertEqual(
                (dest / "result.json").read_bytes(),
                (replay / "result.json").read_bytes(),
            )
            self.assertEqual(content["settings"]["threshold"], 0.7)
            self.assertFalse((dest / "eye_sizes.csv").exists())
            self.assertEqual(
                len((dest / "samples.jsonl").read_text(encoding="utf8").splitlines()),
                15,
            )
