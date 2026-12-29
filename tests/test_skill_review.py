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

    def test_review_language_does_not_change_a_verdict_or_an_observation(self):
        self.plan["decisions"][0].update(state="open", question="Which denominator?")
        self.plan["cases"][0].update(
            expected=["007", "提示", 0.5], rival=["7", "提示", 0.4]
        )
        self.prepare()
        observed = self.root / "observed.json"
        observed.write_text(
            json.dumps(
                {
                    "plan_sha256": self.digest,
                    "run": "offline check",
                    "actual": {"left_share": ["007", "提示", 0.5], "all_missing": None},
                }
            ),
            encoding="utf-8",
        )
        labels = self.root / "labels.json"
        labels.write_text(
            json.dumps(
                {
                    "Which denominator?": "分母选哪一个？",
                    self.plan["goal"]: "合成试算。",
                }
            ),
            encoding="utf-8",
        )
        args = ["verify", self.locked, observed]
        baseline = self.invoke(*args, code=1)
        english = self.invoke(*args, "--lang", "en", code=1)
        chinese = self.invoke(*args, "--lang", "zh", "--zh-text", labels, code=1)
        paired = self.invoke(*args, "--lang", "both", "--zh-text", labels, code=1)
        self.assertEqual(
            (baseline / "review.md").read_bytes(), (english / "review.md").read_bytes()
        )
        for dest in [english, chinese, paired]:
            self.assertEqual(
                (dest / "review.json").read_bytes(),
                (baseline / "review.json").read_bytes(),
            )
        en = (paired / "review.md").read_text(encoding="utf-8")
        zh = (paired / "review.zh-CN.md").read_text(encoding="utf-8")
        self.assertIn("Which denominator?", en)
        self.assertIn("分母选哪一个？", zh)
        self.assertIn("合成试算。", zh)
        self.assertNotIn("Which denominator?", zh)
        self.assertIn("(review.zh-CN.md)", en)
        self.assertIn("(review.md)", zh)
        self.assertFalse((chinese / "review.zh-CN.md").exists())
        for value in [en, zh]:
            self.assertIn("needs_clarification", value)
            self.assertIn(self.digest, value)
            self.assertIn('["007", "提示", 0.5]', value)

    def test_invalid_language_and_translation_keys_cannot_edit_evidence(self):
        self.prepare()
        observed = self.root / "observed.json"
        observed.write_text(
            json.dumps(
                {"plan_sha256": self.digest, "run": "Check", "actual": self.compute()}
            ),
            encoding="utf-8",
        )
        labels = self.root / "labels.json"
        labels.write_text(
            json.dumps({"0.5": "0.8", "matched": "failed"}), encoding="utf-8"
        )
        for extra in [
            ("--lang", "both", "--zh-text", labels),
            ("--lang", "fr"),
            ("--zh-text", labels),
        ]:
            dest = self.invoke("verify", self.locked, observed, *extra, code=2)
            self.assertFalse(dest.exists())

    def test_translation_checklist_preserves_a_failed_scientific_check(self):
        self.prepare()
        observed = self.root / "observed.json"
        observed.write_text(
            json.dumps(
                {
                    "plan_sha256": self.digest,
                    "run": "demo",
                    "actual": self.compute(include_missing=True),
                }
            ),
            encoding="utf-8",
        )
        args = ["verify", self.locked, observed, "--lang", "both"]
        first = self.invoke(*args, code=1)
        template = first / "zh-text.pending.json"
        missing = json.loads(template.read_text(encoding="utf-8"))
        self.assertEqual(len(missing), 5)
        self.assertTrue(all(value == "" for value in missing.values()))
        self.assertNotIn("demo", missing)
        self.assertNotIn("matched_rival", missing)
        self.assertIn(
            "译文待核对", (first / "review.zh-CN.md").read_text(encoding="utf-8")
        )
        self.invoke(*args, "--zh-text", template, code=2)
        localized = {self.plan["goal"]: "模拟有效点占比。"}
        for case, risk, fixture in zip(
            self.plan["cases"],
            ("计入丢失点会低估比例。", "丢失不代表零注视。"),
            (
                "2 个左侧命中点、1 个右侧点、1 个词外点、1 个丢失点。",
                "2 个点都没有有效视线。",
            ),
            strict=True,
        ):
            localized[case["risk"]] = risk
            localized[case["fixture"]] = fixture
        labels = self.root / "finished.json"
        labels.write_text(json.dumps(localized), encoding="utf-8")
        final = self.invoke(*args, "--zh-text", labels, code=1)
        self.assertFalse((final / "zh-text.pending.json").exists())
        self.assertEqual(
            (first / "review.json").read_bytes(), (final / "review.json").read_bytes()
        )
        cn = (final / "review.zh-CN.md").read_text(encoding="utf-8")
        self.assertIn("实测与竞争解释一致", cn)
        self.assertIn("mismatch", cn)
        self.assertNotIn("译文待核对", cn)

    def test_default_and_bilingual_methods_have_one_source(self):
        repo = self.root / "source"
        for name in ("catalog.json", "tools/pick.py", "src/gazekit/__init__.py"):
            path = repo / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes((SKILL.parents[1] / name).read_bytes())
        notes = self.root / "notes.json"
        notes.write_text(
            json.dumps({"metric": {"status": "provisional", "text": "Valid share"}}),
            encoding="utf-8",
        )
        labels = self.root / "labels.json"
        labels.write_text(json.dumps({"Valid share": "有效点占比"}), encoding="utf-8")
        args = [
            "methods",
            "--kind",
            "plan",
            "--repo",
            repo,
            "--notes",
            notes,
            "--components",
            "time-alignment",
        ]
        default = self.invoke(*args)
        zh = self.invoke(*args, "--lang", "zh", "--zh-text", labels)
        both = self.invoke(*args, "--lang", "both", "--zh-text", labels)
        for folder in [zh, both]:
            self.assertEqual(
                (folder / "methods.json").read_bytes(),
                (default / "methods.json").read_bytes(),
            )
        primary = (default / "methods.md").read_text(encoding="utf-8")
        self.assertIn("Design only", primary)
        self.assertNotIn("试跑假设", primary)
        self.assertIn("Valid share", primary)
        self.assertNotRegex(primary, r"[\u4e00-\u9fff]")
        self.assertIn(primary, (both / "methods.md").read_text(encoding="utf-8"))
        translated = (zh / "methods.md").read_text(encoding="utf-8")
        self.assertIn("试跑假设", translated)
        self.assertIn("有效点占比", translated)
        self.assertIn(
            translated, (both / "methods.zh-CN.md").read_text(encoding="utf-8")
        )
        self.assertIn("time-alignment", translated)
        self.invoke(*args, code=2, dest=both)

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
