"""Exercise PR decisions in disposable, offline Git repositories."""

import copy
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1] / "skills/gazekit"
GATES = (
    "rights",
    "privacy",
    "authorization",
    "compatibility",
    "tests",
    "adversarial_review",
)


FORM = """## Purpose and scope
The synthetic catalog lacks a way to map a sample to the currently visible item.

## Reuse or reproduction
- Follow the displayed word in a reading task.
- Label a visual search trial by its current phase.

## Method and compatibility
Use half-open intervals in milliseconds. Invalid samples stay missing.

## Counterexample
A changes to B at 100 ms. Nearest-frame matching would switch too early.
- **Expected** A at 99 ms and B at 100 ms
- **Rival** B at both times
- **Observed** A at 99 ms and B at 100 ms

## Verification and limits
Run the synthetic boundary test on Python 3.10. Device latency is untested.

## Rights and privacy
Original MIT example. Only fictional events are included in this offline fixture.
"""
FORM_ZH = """## 目的与范围
在模拟目录和草稿中未找到将视线点对应到当前刺激的功能。

## 复用或复现
- 跟踪阅读任务中所显示的词。
- 标记视觉搜索任务中的提示阶段。

## 方法与兼容性
毫秒计时，左闭右开，无效点保持缺失。

## 反例审查
100 ms 从 A 切换至 B。按最近帧可能提前切换。
- **预期** 99 ms 为 A，100 ms 为 B
- **错误预测** 两个时刻都是 B
- **实测** 99 ms 为 A，100 ms 为 B

## 验证与局限
在 Python 3.10 运行模拟边界用例。尚未测量设备延迟。

## 权属与隐私
原创 MIT 模拟示例。仅用于离线测试。
"""


class TestContributionDecision(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.repo = self.root / "示例"
        self.repo.mkdir()
        self.body = self.root / "description.md"
        self.body.write_text(FORM, encoding="utf-8")
        self.git("init", "-q", "-b", "main")
        self.git("config", "user.name", "Synthetic")
        self.git("config", "user.email", "synthetic")
        self.git("config", "commit.gpgsign", "false")
        self.git("commit", "-qm", "Synthetic base", "--allow-empty")
        self.git(
            "remote", "add", "origin", "https://github.com/lllleolin-max/GazeKit.git"
        )
        self.git("update-ref", "refs/remotes/origin/main", "HEAD")
        self.branch = "contrib/synthetic-demo"
        self.git("switch", "-q", "-c", self.branch)
        self.path = self.repo / "tests/test_intervals.py"
        self.path.parent.mkdir()
        self.stage(1)
        self.data = {
            "kind": "component",
            "scope": "general",
            "need": "Map samples to states, even just before transitions",
            "uses": ["Switching words in a reading trial", "Search task phases"],
            "upstream": {
                "status": "gap",
                "base": self.git("rev-parse", "HEAD"),
                "evidence": "Synthetic catalog and PR comparison for offline tests",
            },
            "checks": {
                key: {"state": "pass", "evidence": "Fixture for " + key}
                for key in GATES
            },
            "tree": self.git("write-tree"),
        }

        self.bind(self.data)

    def bind(self, data):
        self.title = "[" + data["kind"] + "] Map gaze to the active stimulus"
        payload = self.title + "\0" + self.body.read_text(encoding="utf-8")
        data["public_sha256"] = hashlib.sha256(payload.encode("utf-8")).hexdigest()

    def form_cli(self, *args, ok=True):
        proc = subprocess.run(
            [sys.executable, "-B", "-S", SKILL / "scripts/pr_decision.py", *args],
            cwd=self.root,
            capture_output=True,
            encoding="utf-8",
            env={**os.environ, "PYTHONUTF8": "1"},
        )
        self.assertEqual(proc.returncode, 0 if ok else 2, proc.stderr + proc.stdout)
        self.assertNotIn("confidential-marker", proc.stdout + proc.stderr)
        return proc

    def check_form(self, ok=True):
        result = self.form_cli(
            "--check-text",
            self.data["kind"],
            "--title",
            self.title,
            "--body",
            self.body,
            ok=ok,
        )
        if ok:
            return json.loads(result.stdout)["public_sha256"]

    def git(self, *args):
        return subprocess.run(
            ["git", *args],
            cwd=self.repo,
            check=True,
            capture_output=True,
            encoding="utf-8",
        ).stdout.strip()

    def stage(self, number):
        self.path.write_text(f"# Synthetic scenario {number}\n", encoding="utf-8")
        self.git("add", "--", "tests/test_intervals.py")

    def evaluate(
        self, data, expected="local_candidate", *, repo=True, code=None, extra=()
    ):
        path = self.root / "assessment.json"
        path.write_text(json.dumps(data), encoding="utf-8")
        command = [sys.executable, "-B", "-S", SKILL / "scripts/pr_decision.py", path]
        if repo:
            command.extend(
                [
                    "--repo",
                    self.repo,
                    "--title",
                    self.title,
                    "--body",
                    self.body,
                ]
            )
        command.extend(extra)
        result = subprocess.run(
            command,
            cwd=self.root,
            capture_output=True,
            text=True,
            encoding="utf-8",
            env={**os.environ, "PYTHONUTF8": "1"},
        )
        self.assertNotIn("confidential-marker", result.stdout + result.stderr)
        if code is None:
            code = 0 if expected == "draft_pr" else 1
        self.assertEqual(result.returncode, code, result.stderr + result.stdout)
        if code != 2:
            output = json.loads(result.stdout)
            self.assertEqual(output["decision"], expected, output)
            return output

    def test_bilingual_decision_preserves_limits_without_private_evidence(self):
        self.data["checks"]["authorization"] = {
            "state": "unknown",
            "evidence": "confidential-marker",
        }
        root = self.root / "local"
        expected = self.evaluate(self.data, extra=["--out", root])
        both = self.root / "paired"
        actual = self.evaluate(self.data, extra=["--out", both, "--lang", "both"])
        self.assertEqual(actual, expected)
        self.assertIn("authorization", actual["reasons"])
        self.assertEqual(
            (root / "decision.json").read_bytes(), (both / "decision.json").read_bytes()
        )
        self.assertIn(
            "Local candidate", (root / "decision.md").read_text(encoding="utf-8")
        )
        self.assertIn(
            "核实本次公开授权", (both / "decision.zh-CN.md").read_text(encoding="utf-8")
        )
        for path in both.iterdir():
            self.assertNotIn("confidential-marker", path.read_text(encoding="utf-8"))
        self.evaluate(self.data, extra=["--out", self.repo / "private"], code=2)
        self.assertFalse((self.repo / "private").exists())
        local = self.root / "restricted"
        self.evaluate(
            {**self.data, "scope": "restricted"},
            "no_pr",
            extra=["--out", local, "--lang", "zh"],
        )
        self.assertIn("不提 PR", (local / "decision.md").read_text(encoding="utf-8"))

    def test_new_component_and_bug_evidence(self):
        before = self.git("status", "--porcelain")
        self.assertEqual(self.evaluate(self.data, "draft_pr")["action"], "create")
        self.assertEqual(self.git("rev-parse", "HEAD"), self.data["upstream"]["base"])
        self.assertEqual(self.git("status", "--porcelain"), before)
        self.evaluate(self.data, repo=False)
        for kind in ("adapter", "recipe", "component", "skill"):
            self.data.update(kind=kind, uses=["Reading", "  reading "])
            self.assertIn("two_distinct_uses", self.evaluate(self.data)["reasons"])
        for kind in ("fix", "clarification"):
            self.data.update(kind=kind, uses=[])
            self.data.pop("reproducer", None)
            self.assertIn("reproducible_gap", self.evaluate(self.data)["reasons"])
            self.data["reproducer"] = "At 99 ms, a 100 ms onset was shown one ms early."
            self.bind(self.data)
            self.evaluate(self.data, "draft_pr")

    def test_skip_private_or_duplicate_contributions(self):
        self.evaluate({"kind": "none"}, "no_pr", repo=False)
        for scope in ("restricted", "project_only"):
            self.evaluate({**self.data, "scope": scope}, "no_pr", repo=False)
        for status in ("covered", "other_pr"):
            self.data["upstream"]["status"] = status
            self.evaluate(self.data, "no_pr", repo=False)
        self.data["upstream"]["status"] = "unknown"
        self.assertIn("upstream_search", self.evaluate(self.data)["reasons"])

    def test_every_gate_is_required_and_private(self):
        template = json.loads(
            (SKILL / "references/pr-template.json").read_text(encoding="utf-8")
        )
        self.assertEqual(set(template["checks"]), set(GATES))
        self.evaluate(template, repo=False)
        self.data["need"] = "confidential-marker"
        for key in GATES:
            for state, evidence in [
                ("unknown", "unverified"),
                ("fail", "observed problem"),
                ("pass", "  "),
                ("pass", "TODO"),
            ]:
                with self.subTest(key=key, state=state, evidence=evidence):
                    data = copy.deepcopy(self.data)
                    data["checks"][key] = {"state": state, "evidence": evidence}
                    self.assertIn(key, self.evaluate(data)["reasons"])
            data = copy.deepcopy(self.data)
            del data["checks"][key]
            self.assertIn(key, self.evaluate(data)["reasons"])

    def test_malformed_checks_do_not_grant_permission(self):
        for invalid in [
            True,
            "false",
            {"state": True},
            {"state": "yes", "evidence": "confidential-marker"},
        ]:
            data = copy.deepcopy(self.data)
            data["checks"]["authorization"] = invalid
            self.evaluate(data, code=2)
        self.evaluate({**self.data, "override": True}, code=2)

    def test_tree_base_and_destination_cannot_drift(self):
        self.evaluate({**self.data, "tree": self.git("rev-parse", "HEAD^{tree}")})
        self.path.write_text("# Unreviewed changes\n", encoding="utf-8")
        self.assertIn("unreviewed_files", self.evaluate(self.data)["reasons"])
        self.stage(2)
        self.assertIn("unreviewed_or_empty_change", self.evaluate(self.data)["reasons"])
        self.data["tree"] = self.git("write-tree")
        self.data["upstream"]["base"] = self.data["tree"]
        self.assertIn("base_changed", self.evaluate(self.data)["reasons"])
        self.data["upstream"]["base"] = self.git("rev-parse", "HEAD")
        self.git(
            "remote",
            "set-url",
            "--push",
            "origin",
            "https://example.invalid/different.git",
        )
        self.assertIn("unexpected_destination", self.evaluate(self.data)["reasons"])

    def test_matching_draft_update_and_noop(self):
        self.data["upstream"].update(status="own_draft")
        self.assertIn("existing_draft_identity", self.evaluate(self.data)["reasons"])
        head = self.git(
            "commit-tree", self.data["tree"], "-p", "HEAD", "-m", "Synthetic draft"
        )
        self.git("update-ref", "refs/remotes/origin/" + self.branch, head)
        self.data["upstream"].update(head=head, number=8, branch=self.branch)
        self.assertIn("already_in_draft", self.evaluate(self.data, "no_pr")["reasons"])
        self.stage(2)
        self.data["tree"] = self.git("write-tree")
        self.assertEqual(self.evaluate(self.data, "draft_pr")["action"], "update")
        duplicate = copy.deepcopy(self.data)
        duplicate["upstream"] = {
            key: duplicate["upstream"][key] for key in ("base", "evidence")
        }
        duplicate["upstream"]["status"] = "gap"
        self.assertIn("remote_branch_exists", self.evaluate(duplicate)["reasons"])
        self.git("update-ref", "refs/remotes/origin/" + self.branch, "HEAD")
        self.assertIn("draft_changed", self.evaluate(self.data)["reasons"])

    def test_unsupported_files_block_even_with_all_gates_marked_pass(self):
        self.body.write_text("confidential-marker" + "\0", encoding="utf-8")
        self.assertIn("file_review_failed", self.evaluate(self.data)["reasons"])
        self.body.write_text("Synthetic examples", encoding="utf-8")
        (self.repo / "recording.csv").write_text("synthetic", encoding="utf-8")
        self.git("add", "--", "recording.csv")
        self.data["tree"] = self.git("write-tree")
        for kind in ("component", "skill"):
            self.data["kind"] = kind
            self.assertIn("file_review_failed", self.evaluate(self.data)["reasons"])

    def test_skill_scope_and_component_scope_cannot_be_mixed(self):
        self.git("commit", "-qm", "Synthetic fixture")
        self.git("update-ref", "refs/remotes/origin/main", "HEAD")
        self.data["upstream"]["base"] = self.git("rev-parse", "HEAD")
        (self.repo / "README.md").write_text(
            "# Updated instructions\n", encoding="utf-8"
        )
        self.git("add", "--", "README.md")
        self.data["tree"] = self.git("write-tree")
        self.assertIn("file_review_failed", self.evaluate(self.data)["reasons"])
        self.data["kind"] = "skill"
        self.bind(self.data)
        self.evaluate(self.data, "draft_pr")
        self.stage(2)
        self.data["tree"] = self.git("write-tree")
        self.assertIn("file_review_failed", self.evaluate(self.data)["reasons"])

    def test_public_form_and_bilingual_fingerprints(self):
        for lang, form in [
            ("en", FORM),
            ("zh", FORM_ZH),
            ("both", FORM + "\n## 简体中文\n通过模拟边界检查。\n"),
        ]:
            with self.subTest(lang=lang):
                blank = self.form_cli("--template", "--lang", lang).stdout
                if lang == "both":
                    self.assertEqual(
                        blank,
                        (
                            SKILL.parents[1] / ".github/pull_request_template.md"
                        ).read_text(encoding="utf-8"),
                    )
                self.body.write_text(blank, encoding="utf-8")
                self.check_form(ok=False)
                self.body.write_text(form, encoding="utf-8")
                self.bind(self.data)
                self.assertEqual(self.check_form(), self.data["public_sha256"])
                self.evaluate(self.data, "draft_pr")
        self.body.write_text(FORM, encoding="utf-8")
        self.assertIn("public_changed", self.evaluate(self.data)["reasons"])
        self.bind(self.data)
        self.title = "[component] Different public scope"
        self.assertIn("public_changed", self.evaluate(self.data)["reasons"])
        self.data.pop("public_sha256")
        self.assertIn("public_review", self.evaluate(self.data)["reasons"])

    def test_reject_empty_evidence_wrong_category_and_inconclusive_results(self):
        for invalid in [
            "Simulated review with synthetic inputs.",
            FORM + "\n## Purpose and scope\nDuplicate heading\n",
            FORM + "\n<!-- confidential-marker -->",
            FORM.replace(
                "Original MIT example. Only fictional events are included in this offline fixture.",
                "TODO",
            ),
            FORM.replace(
                "Label a visual search trial by its current phase.",
                " FOLLOW the displayed word in a reading task.",
            ),
            FORM.replace("- **Expected**", "- **Observed**"),
            FORM.replace(
                "- **Observed** A at 99 ms and B at 100 ms",
                "- **Observed** Neither label appeared",
            ),
            FORM.replace("- **Observed** A", "- **Observed** a"),
            FORM.replace(
                "## Method and compatibility", "-\n\n## Method and compatibility"
            ),
            FORM.replace(
                "- **Observed** A at 99 ms and B at 100 ms",
                "- **Observed** B at both times",
            ),
            FORM.replace("B at both times", "A at 99 ms and B at 100 ms"),
            FORM.replace("## Verification and limits", "## Checks"),
            FORM.replace("## Reuse or reproduction", "## 复用或复现"),
            FORM.replace(
                "## Rights and privacy",
                "## Rights and privacy\nconfidential-marker" + chr(0),
            ),
        ]:
            with self.subTest(invalid=invalid[:14]):
                self.body.write_text(invalid, encoding="utf-8")
                self.check_form(ok=False)
        self.body.write_text("A single sentence.", encoding="utf-8")
        self.assertIn("public_format", self.evaluate(self.data)["reasons"])
        single = FORM.replace(
            "- Label a visual search trial by its current phase.\n", ""
        )
        self.body.write_text(single, encoding="utf-8")
        self.check_form(ok=False)
        self.data["kind"] = "fix"
        self.data["reproducer"] = "A 99 ms sample was assigned to a 100 ms stimulus."
        self.check_form(ok=False)
        self.bind(self.data)
        self.evaluate(self.data, "draft_pr")
        self.check_form()
        for title in [
            "   ",
            "[fix] TODO",
            "[fix] First\nSecond",
            "[component] Misclassified",
            "No category",
        ]:
            self.title = title
            self.check_form(ok=False)
        self.form_cli("--template", "ineligible.json", ok=False)

    def test_only_exact_native_template_in_maintenance_review(self):
        self.git("commit", "-qm", "Synthetic base")
        self.git("update-ref", "refs/remotes/origin/main", "HEAD")
        self.data["upstream"]["base"] = self.git("rev-parse", "HEAD")
        template = self.repo / ".github/pull_request_template.md"
        template.parent.mkdir()
        content = self.form_cli("--template", "--lang", "both").stdout
        template.write_bytes(content.encode("utf-8"))
        self.git("add", "--", ".github/pull_request_template.md")
        self.data["tree"] = self.git("write-tree")
        self.assertIn("file_review_failed", self.evaluate(self.data)["reasons"])
        self.data["kind"] = "skill"
        self.bind(self.data)
        self.evaluate(self.data, "draft_pr")
        template.write_text(content + "Unreviewed text\n", encoding="utf-8")
        self.git("add", "--", ".github/pull_request_template.md")
        self.data["tree"] = self.git("write-tree")
        self.assertIn("file_review_failed", self.evaluate(self.data)["reasons"])
        template.write_bytes(content.encode("utf-8"))
        extra = self.repo / ".github/workflows/extra.yml"
        extra.parent.mkdir()
        extra.write_text("# Synthetic\n", encoding="utf-8")
        self.git(
            "add",
            "--",
            ".github/pull_request_template.md",
            ".github/workflows/extra.yml",
        )
        self.data["tree"] = self.git("write-tree")
        self.assertIn("file_review_failed", self.evaluate(self.data)["reasons"])
