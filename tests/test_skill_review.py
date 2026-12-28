"""Black-box checks for the two-stage adversarial review. Only invented inputs."""

import copy
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1] / "skills/gazekit"


class TestAdversarialReview(unittest.TestCase):
    def setUp(self):
        storage = tempfile.TemporaryDirectory()
        self.addCleanup(storage.cleanup)
        self.root = Path(storage.name) / "小试验"
        self.root.mkdir()
        self.plan = json.loads(
            (SKILL / "references/example-plan.json").read_text(encoding="utf-8")
        )
        self.counter = 0

    def invoke(self, mode, *files, code=0, dest=None):
        self.counter += 1
        dest = dest or self.root / str(self.counter)
        proc = subprocess.run(
            [
                sys.executable,
                "-B",
                "-S",
                SKILL / "scripts/review.py",
                mode,
                *files,
                "--out",
                dest,
            ],
            cwd=self.root,
            capture_output=True,
            text=True,
            encoding="utf-8",
            env={**os.environ, "PYTHONUTF8": "1"},
        )
        self.assertEqual(proc.returncode, code, proc.stderr)
        return dest

    def prepare(self, code=0):
        path = self.root / "plan.json"
        path.write_text(json.dumps(self.plan), encoding="utf-8")
        folder = self.invoke("prepare", path, code=code)
        if code == 0:
            self.locked = folder / "locked.json"
            self.digest = json.loads(self.locked.read_text(encoding="utf-8"))[
                "plan_sha256"
            ]

    def check(self, actual, code=0):
        observed = self.root / "observations.json"
        observed.write_text(
            json.dumps(
                {
                    "plan_sha256": self.digest,
                    "run": "Synthetic test fixture",
                    "actual": actual,
                }
            ),
            encoding="utf-8",
        )
        folder = self.invoke("verify", self.locked, observed, code=code)
        if code != 2:
            report = json.loads((folder / "review.json").read_text(encoding="utf-8"))
            self.assertIn(
                report["verdict"], (folder / "review.md").read_text(encoding="utf-8")
            )
            return report

    @staticmethod
    def compute(include_missing=False):
        def share(rows):
            observed = [v for v in rows if v is not None or include_missing]
            return observed.count("left") / len(observed) if observed else None

        return {
            "left_share": share(["left", "right", "other", None, "left"]),
            "all_missing": share([None, None]),
        }

    def test_right_and_wrong_denominator(self):
        self.prepare()
        self.assertEqual(self.check(self.compute())["verdict"], "prototype_only")
        bad = self.check(self.compute(include_missing=True), code=1)
        self.assertEqual([r["status"] for r in bad["cases"]], ["matched_rival"] * 2)

    def test_unanswered_is_not_confirmation(self):
        self.plan["scope"] = "study"
        item = self.plan["decisions"][0]
        question = "按全部有效点，还是只算落在词上的点？"
        for state in ("open", "conflict", "provisional"):
            item.update(state=state, question=question)
            self.prepare()
            result = self.check(self.compute(), code=1)
            self.assertEqual(result["verdict"], "needs_clarification")
            self.assertEqual(result["open_questions"][0]["question"], question)
        del item["question"]
        self.prepare(code=2)
        item.update(
            state="confirmed", basis="Synthetic example chose all valid points."
        )
        self.prepare()
        self.assertEqual(self.check(self.compute())["verdict"], "matched_cases_only")

    def test_missing_zero_false_and_unknown_observations(self):
        self.prepare()
        wrong = self.check({"left_share": 0.5, "all_missing": False}, code=1)
        self.assertEqual(wrong["cases"][1]["status"], "mismatch")
        lost = self.check({"left_share": 0.5}, code=1)
        self.assertEqual(lost["cases"][1]["status"], "missing_observation")
        self.check({"extra": 0, **self.compute()}, code=2)
        self.check({"left_share": float("nan"), "all_missing": None}, code=2)

    def test_tolerance_cannot_prove_two_rivals(self):
        case = self.plan["cases"][0]
        case.update(tolerance=0.06)
        self.prepare(code=2)
        case["tolerance_basis"] = "Synthetic interval for rounding ambiguity"
        self.prepare()
        result = self.check({"left_share": 0.45, "all_missing": None}, code=1)
        self.assertEqual(result["cases"][0]["status"], "inconclusive")
        case["tolerance"] = 0.2
        self.prepare(code=2)

    def test_switch_order_and_empty_cell(self):
        self.plan["cases"][0].update(
            expected={"samples": ["A", "B"], "end": ""},
            rival={"samples": ["B", "B"], "end": ""},
            risk="Nearest frame looks into the future",
            fixture="Changes at 0 and 100 ms. End at 200 ms.",
        )
        self.prepare()
        outputs = {"samples": ["A" if t < 100 else "B" for t in [99, 100]], "end": ""}
        self.check({"left_share": outputs, "all_missing": None})
        outputs["end"] = None
        self.check({"left_share": outputs, "all_missing": None}, code=1)

    def test_locked_prediction_and_stale_run(self):
        self.prepare()
        original = self.locked.read_bytes()
        self.invoke("prepare", self.root / "plan.json", code=2, dest=self.locked.parent)
        self.assertEqual(self.locked.read_bytes(), original)
        revised = json.loads(original)
        revised["plan"]["cases"][0]["expected"] = 0.49
        self.locked.write_text(json.dumps(revised), encoding="utf-8")
        self.check(self.compute(), code=2)
        self.locked.write_bytes(original)
        self.digest = "unrelated"
        self.check(self.compute(), code=2)

    def test_uninformative_and_invalid_plans(self):
        original = copy.deepcopy(self.plan)
        self.plan["cases"][0]["rival"] = 0.5
        self.prepare(code=2)
        self.plan = original
        self.plan["cases"][1]["id"] = self.plan["cases"][0]["id"]
        self.prepare(code=2)
        self.plan["cases"].pop()
        self.prepare(code=2)
        path = self.root / "duplicate.json"
        path.write_text('{"scope":"study","scope":"prototype"}', encoding="utf-8")
        self.invoke("prepare", path, code=2)
