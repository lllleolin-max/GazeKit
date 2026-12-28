import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

from gazekit import __version__
from gazekit.synthetic import recording
from tools.pick import export, resolve


class TestAgentWorkflow(unittest.TestCase):
    def test_output_alias_and_bad_catalog_path(self):
        catalog = json.loads(Path("catalog.json").read_text(encoding="utf-8"))
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "nested").mkdir()
            alias = root / "nested" / ".."
            export(catalog, ["time-alignment"], alias / "ok")
            self.assertTrue((root / "ok/src/gazekit/time_alignment.py").is_file())
            entry = next(
                c for c in catalog["components"] if c["id"] == "time-alignment"
            )
            entry["example"] = "../outside.py"
            with self.assertRaisesRegex(ValueError, "outside the project"):
                export(catalog, ["time-alignment"], alias / "unsafe")
            self.assertFalse((root / "unsafe").exists())

    def test_catalog_closure_and_minimal_export(self):
        catalog = json.loads(Path("catalog.json").read_text(encoding="utf-8"))
        self.assertEqual(catalog["version"], __version__)
        ids = ["aoi-membership", "fixation-voting", "time-alignment"]
        ordered = resolve(catalog, ids)
        self.assertEqual(
            [c["id"] for c in ordered], ["face-geometry", "dynamic-aoi", *ids]
        )
        with tempfile.TemporaryDirectory() as directory:
            dest = Path(directory) / "selected"
            selected = export(catalog, ids, dest)
            self.assertFalse(selected["packages"])
            self.assertTrue((dest / "recipes/face_attention.py").exists())
            self.assertFalse((dest / "src/gazekit/analysis.py").exists())
            self.assertTrue((dest / "NOTICE").is_file())
            with self.assertRaises(FileExistsError):
                export(catalog, ids, dest)
        with self.assertRaises(ValueError):
            resolve(catalog, ["unknown"])
        with self.assertRaises(ValueError):
            resolve({"components": [{"id": "loop", "requires": ["loop"]}]}, ["loop"])

    @unittest.skipUnless(importlib.util.find_spec("jsonschema"), "Developer extra")
    def test_json_contracts(self):
        from tools.validate_inputs import validate

        data = recording()
        validate(data, "recording")
        validate(
            json.loads(Path("examples/custom.json").read_text(encoding="utf-8")),
            "config",
        )
        data["samples"][0]["timestamp_seconds"] = 1
        with self.assertRaisesRegex(ValueError, "samples/0"):
            validate(data, "recording")
        with self.assertRaisesRegex(ValueError, "threshold"):
            validate({"threshold": 0}, "config")
