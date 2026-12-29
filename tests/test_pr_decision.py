"""Exercise PR decisions in disposable, offline Git repositories."""

import copy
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


class TestContributionDecision(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.repo = self.root / "示例"
        self.repo.mkdir()
        self.body = self.root / "description.md"
        self.body.write_text(
            "Simulated review with synthetic inputs.", encoding="utf-8"
        )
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
                    "Synthetic change",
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
        self.evaluate(self.data, "draft_pr")
        self.stage(2)
        self.data["tree"] = self.git("write-tree")
        self.assertIn("file_review_failed", self.evaluate(self.data)["reasons"])
