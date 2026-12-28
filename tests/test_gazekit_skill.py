"""Exercise the portable skill in temporary Git checkouts with no remote writes."""

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from gazekit.analysis import analyze
from gazekit.synthetic import recording

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "skills/gazekit/scripts"


class TestSkill(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder = Path(temp.name)
        self.repo = self.folder / "科研 demo"
        self.repo.mkdir()
        self.git("init", "-q", "-b", "main")
        self.git("config", "user.name", "Synthetic tests")
        self.git("config", "user.email", "test@example.invalid")
        self.git("config", "commit.gpgsign", "false")
        for path in ("catalog.json", "tools/pick.py", "src/gazekit/__init__.py"):
            dest = self.repo / path
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes((ROOT / path).read_bytes())
        self.git(
            "add", "--", "catalog.json", "tools/pick.py", "src/gazekit/__init__.py"
        )
        self.git("commit", "-q", "-m", "Synthetic catalog")
        self.git(
            "remote", "add", "origin", "https://github.com/lllleolin-max/GazeKit.git"
        )
        self.git("update-ref", "refs/remotes/origin/main", "HEAD")
        self.body = self.folder / "body.md"
        self.body.write_text(
            "Synthetic boundary checks. See https://doi.org/10.3758/s13428-023-02187-1",
            encoding="utf-8",
        )

    def git(self, *args):
        return subprocess.run(
            ["git", *args],
            cwd=self.repo,
            check=True,
            capture_output=True,
            text=True,
            encoding="utf-8",
        ).stdout.strip()

    def invoke(self, name, *args, ok=True):
        proc = subprocess.run(
            [
                sys.executable,
                "-B",
                SCRIPTS / (name + ".py"),
                "--repo",
                self.repo,
                *args,
            ],
            cwd=self.folder,
            capture_output=True,
            text=True,
            encoding="utf-8",
            env={**os.environ, "PYTHONUTF8": "1"},
        )
        self.assertEqual(proc.returncode, 0 if ok else 2, proc.stderr)
        return proc.stdout if ok else proc.stderr

    def test_catalog_and_method_record(self):
        index = json.loads(self.invoke("discover"))
        self.assertEqual(index["commit"], self.git("rev-parse", "HEAD"))
        self.assertIn("time-alignment", [c["id"] for c in index["components"]])
        data = analyze(recording())
        data["recording_id"] = "concealed-synthetic-label"
        result = self.folder / "input.json"
        result.write_text(json.dumps(data), encoding="utf-8")
        notes = self.folder / "notes.json"
        notes.write_text(
            json.dumps(
                {"metric": {"status": "provisional", "text": "Valid gaze share"}}
            ),
            encoding="utf-8",
        )
        dest = self.folder / "notes"
        args = [
            "--components",
            "aoi-membership",
            "time-alignment",
            "fixation-voting",
            "face-tracking",
            "aoi-sensitivity",
            "--result",
            result,
            "--notes",
            notes,
            "--out",
            dest,
        ]
        self.invoke("record", "--kind", "synthetic", *args)
        encoded = (dest / "methods.json").read_text(encoding="utf-8")
        details = json.loads(encoded)
        self.assertEqual(details["notes"]["calibration"]["status"], "unknown")
        self.assertIn("face-geometry", details["gazekit"]["components"])
        self.assertEqual(details["run"]["valid"], 12)
        self.assertEqual(details["run"]["fixations"], 6)
        self.assertNotIn("concealed-synthetic-label", encoded)
        self.assertIn("试跑假设", (dest / "methods.md").read_text(encoding="utf-8"))
        self.invoke("record", "--kind", "synthetic", *args, ok=False)
        self.invoke("record", "--kind", "plan", *args, ok=False)
        self.assertEqual(encoded, (dest / "methods.json").read_text(encoding="utf-8"))
        self.invoke(
            "record", "--kind", "plan", "--out", self.folder / "plan", "--lang", "en"
        )
        self.assertIn(
            "Design only", (self.folder / "plan/methods.md").read_text(encoding="utf-8")
        )
        data["settings"]["version"] = "0.0.0"
        result.write_text(json.dumps(data), encoding="utf-8")
        self.assertIn(
            "Mismatched", self.invoke("record", "--kind", "local", *args, ok=False)
        )

    def test_offline_archive(self):
        self.repo = self.folder / "archive"
        self.repo.mkdir()
        self.assertIn("full GazeKit", self.invoke("discover", ok=False))
        for path in ("catalog.json", "tools/pick.py", "src/gazekit/__init__.py"):
            dest = self.repo / path
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes((ROOT / path).read_bytes())
        data = json.loads(self.invoke("discover"))
        self.assertIsNone(data["commit"])
        self.assertEqual(len(data["code_sha256"]), 64)
        (self.repo / "src/gazekit/test.py").write_text("# updated\n", encoding="utf-8")
        self.assertNotEqual(
            json.loads(self.invoke("discover"))["code_sha256"], data["code_sha256"]
        )

    def stage(self, path, text):
        dest = self.repo / path
        dest.parent.mkdir(exist_ok=True, parents=True)
        dest.write_text(text, encoding="utf-8")
        self.git("add", "--", path)

    def check(self, ok=True):
        return self.invoke(
            "pr_check", "--title", "Cover boundary cases", "--body", self.body, ok=ok
        )

    def test_reviewed_tree(self):
        self.assertIn("neutral", self.check(False))
        self.git("switch", "-q", "-c", "contrib/check-edges")
        self.assertIn("No reusable", self.check(False))
        self.stage("tests/test_boundaries.py", "def test_timing():\n    assert 1 < 2\n")
        original = self.git("rev-parse", "HEAD")
        reviewed = json.loads(self.check())
        self.assertEqual(reviewed["files"], ["tests/test_boundaries.py"])
        self.assertEqual(reviewed["tree"], self.git("write-tree"))
        self.assertEqual(original, self.git("rev-parse", "HEAD"))
        self.git(
            "remote",
            "set-url",
            "--push",
            "origin",
            "https://example.invalid/elsewhere.git",
        )
        self.assertIn("canonical", self.check(False))

    def test_privacy_checks(self):
        self.git("switch", "-q", "-c", "contrib/check-privacy")
        path = "tests/test_boundaries.py"
        for marker in [
            "C:/test-location/fixture",
            "sample@example.invalid",
            "gh" + "p_" + "a" * 28,
            "deadbeef-dead-dead-dead-123456789abc",
            "/home/synthetic-name/input",
        ]:
            self.stage(path, "# " + marker + "\n")
            error = self.check(False)
            self.assertIn("Content withheld", error)
            self.assertNotIn(marker, error)
        self.stage(path, "# Only synthetic examples\n")
        self.body.write_text("sample@example.invalid", encoding="utf-8")
        self.assertIn("PR body", self.check(False))
        self.body.write_text("Example with synthetic counts", encoding="utf-8")
        self.stage("input.csv", "simulated\n")
        self.assertIn("Unexpected path", self.check(False))
        self.assertIn("clean checkout", self.invoke("discover", ok=False))
