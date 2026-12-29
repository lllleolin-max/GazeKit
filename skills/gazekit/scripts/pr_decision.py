"""Assess one local GazeKit candidate. No network access, commits or publication."""

from __future__ import annotations

import argparse
import json
import re
import subprocess
from pathlib import Path

from discover import git
from pr_check import ALLOWED_ORIGINS, check, inspect_text
from review import add_language, read, require, text, write_reports

NEW = {"component", "adapter", "recipe", "skill"}
GATES = (
    "rights",
    "privacy",
    "authorization",
    "compatibility",
    "tests",
    "adversarial_review",
)
# Only a specifically requested skill maintenance task may use these paths.
# No study source, component, arbitrary attachments or workflow files here.
SKILL_PATH = re.compile(
    r"(?:AGENTS\.md|CONTRIBUTING\.md|README(?:\.zh-CN)?\.md"
    r"|tests/test_(?:skill_review|pr_decision)\.py"
    r"|skills/gazekit/(?:SKILL\.md|agents/openai\.yaml"
    r"|references/(?:(?:research-methods|contribute|review)\.md|(?:example-plan|pr-template)\.json)"
    r"|scripts/(?:review|pr_decision)\.py))"
)


def evidence(value):
    return text(value) and value.strip().casefold() not in {
        "-",
        "?",
        "yes",
        "true",
        "pass",
        "ok",
        "n/a",
        "none",
        "todo",
        "unknown",
        "待确认",
    }


def revision(value):
    return (
        text(value)
        and bool(re.fullmatch("[0-9a-f]{40}", value))
        and len(set(value)) > 1
    )


def assess(data):
    """Never echo local free text in the decision. Evidence still needs real review."""
    require(isinstance(data, dict), "Expected a single assessment")
    require(
        set(data)
        <= {
            "kind",
            "scope",
            "need",
            "uses",
            "reproducer",
            "upstream",
            "checks",
            "tree",
        },
        "Unexpected assessment field",
    )
    kind = data.get("kind")
    scope = data.get("scope", "unknown")
    require(kind in NEW | {"fix", "clarification", "none"}, "Unknown contribution kind")
    require(
        scope in ("general", "project_only", "restricted", "unknown"), "Invalid scope"
    )
    upstream = data.get("upstream", {})
    require(
        isinstance(upstream, dict)
        and set(upstream)
        <= {
            "status",
            "evidence",
            "base",
            "number",
            "branch",
            "head",
        },
        "Invalid upstream fields",
    )
    status = upstream.get("status", "unknown")
    require(
        status in ("gap", "covered", "other_pr", "own_draft", "unknown"),
        "Unknown upstream status",
    )
    checks = data.get("checks", {})
    require(isinstance(checks, dict) and set(checks) <= set(GATES), "Unexpected check")
    stop = []
    if kind == "none":
        stop.append("no_change")
    if scope in ("project_only", "restricted"):
        stop.append(scope)
    if status in ("covered", "other_pr"):
        stop.append(status)
    if stop:
        return {"decision": "no_pr", "action": "none", "reasons": stop}

    pending = []
    if scope != "general":
        pending.append("scope")
    if not evidence(data.get("need")):
        pending.append("concrete_need")
    if kind in NEW:
        uses = data.get("uses", [])
        require(
            isinstance(uses, list) and all(isinstance(u, str) for u in uses),
            "Invalid use cases",
        )
        distinct = {" ".join(u.casefold().split()) for u in uses if evidence(u)}
        if len(distinct) < 2:
            pending.append("two_distinct_uses")
    elif not evidence(data.get("reproducer")):
        pending.append("reproducible_gap")
    if (
        status == "unknown"
        or not evidence(upstream.get("evidence"))
        or not revision(upstream.get("base"))
    ):
        pending.append("upstream_search")
    if status == "own_draft":
        number = upstream.get("number")
        branch = upstream.get("branch")
        if not (
            type(number) is int
            and number > 0
            and revision(upstream.get("head"))
            and text(branch)
            and re.fullmatch("contrib/[a-z][a-z0-9-]{2,62}", branch)
        ):
            pending.append("existing_draft_identity")
    elif {"number", "branch", "head"} & upstream.keys():
        pending.append("unexpected_existing_pr")
    for key in GATES:
        check = checks.get(key, {})
        require(
            isinstance(check, dict) and set(check) <= {"state", "evidence"},
            "Invalid check " + key,
        )
        state = check.get("state", "unknown")
        require(state in ("pass", "fail", "unknown"), "Invalid state for " + key)
        if state != "pass" or not evidence(check.get("evidence")):
            pending.append(key)
    if not revision(data.get("tree")):
        pending.append("reviewed_tree")
    if pending:
        return {
            "decision": "local_candidate",
            "action": "keep_local",
            "reasons": pending,
        }
    return {
        "decision": "draft_pr",
        "action": "update" if status == "own_draft" else "create",
        "reasons": [
            "demonstrated_reuse" if kind in NEW else "reproduced_problem",
            status,
            "checks_recorded",
        ],
    }


def inspect_skill(repo, title, body):
    """Strictly separate maintenance from ordinary contributions."""
    require(
        not body.resolve(strict=True).is_relative_to(repo.resolve()),
        "External body required",
    )
    description = body.read_text(encoding="utf-8")
    require(text(title) and text(description), "Missing title or body")
    inspect_text("Title", title)
    inspect_text("Body", description)
    changes = git("diff", "--cached", "--no-renames", "--name-status", "-z", cwd=repo)
    tokens = changes.rstrip("\x00").split("\x00")
    for status, path in zip(tokens[::2], tokens[1::2], strict=True):
        require(status in ("A", "M") and SKILL_PATH.fullmatch(path), "Unexpected file")
        require(
            git("ls-files", "--stage", "--", path, cwd=repo).startswith("100644 "),
            "Unexpected mode",
        )
        inspect_text(
            path,
            subprocess.check_output(["git", "show", ":" + path], cwd=repo).decode(
                "utf-8"
            ),
        )
    git("diff", "--cached", "--check", cwd=repo)


def decide(data, repo=None, title=None, body=None):
    result = assess(data)
    if result["decision"] != "draft_pr":
        return result
    if repo is None:
        reasons = ["missing_checkout"]
    else:
        base = data["upstream"]["base"]
        reasons = []
        if (
            Path(git("rev-parse", "--show-toplevel", cwd=repo)).resolve()
            != repo.resolve()
        ):
            reasons.append("unexpected_checkout")
        branch = git("branch", "--show-current", cwd=repo)
        if (
            not re.fullmatch("contrib/[a-z][a-z0-9-]{2,62}", branch)
            or git("remote", "get-url", "--all", "origin", cwd=repo)
            not in ALLOWED_ORIGINS
            or git("remote", "get-url", "--push", "--all", "origin", cwd=repo)
            not in ALLOWED_ORIGINS
        ):
            reasons.append("unexpected_destination")
        if (
            git("rev-parse", "refs/remotes/origin/main", cwd=repo) != base
            or git("rev-parse", "HEAD", cwd=repo) != base
        ):
            reasons.append("base_changed")
        if git("write-tree", cwd=repo) != data["tree"] or data["tree"] == git(
            "rev-parse", "HEAD^{tree}", cwd=repo
        ):
            reasons.append("unreviewed_or_empty_change")
        if git("diff", "--name-only", cwd=repo) or git(
            "ls-files", "--others", "--exclude-standard", cwd=repo
        ):
            reasons.append("unreviewed_files")
        if result["action"] == "create" and git(
            "branch", "--remotes", "--list", "origin/" + branch, cwd=repo
        ):
            reasons.append("remote_branch_exists")
        if result["action"] == "update":
            upstream = data["upstream"]
            head = git(
                "rev-parse", "refs/remotes/origin/" + upstream["branch"], cwd=repo
            )
            if (
                branch != upstream["branch"]
                or head != upstream["head"]
                or git("merge-base", head, base, cwd=repo) != base
            ):
                reasons.append("draft_changed")
            elif (
                not reasons
                and git("rev-parse", head + "^{tree}", cwd=repo) == data["tree"]
            ):
                return {
                    "decision": "no_pr",
                    "action": "none",
                    "reasons": ["already_in_draft"],
                }
        if not reasons:
            if not title or not body:
                reasons.append("file_review_required")
            else:
                try:
                    if data["kind"] == "skill":
                        inspect_skill(repo, title, body)
                    else:
                        check(repo, title, body)
                    if git("write-tree", cwd=repo) != data["tree"]:
                        reasons.append("unreviewed_or_empty_change")
                except (OSError, ValueError, subprocess.SubprocessError):
                    reasons.append("file_review_failed")
    if reasons:
        return {
            "decision": "local_candidate",
            "action": "keep_local",
            "reasons": reasons,
        }
    return result


DECISIONS = {
    "no_pr": ("No PR", "不提 PR"),
    "local_candidate": ("Local candidate", "只留本地候选"),
    "draft_pr": ("Draft pull request", "提交草稿 PR"),
}
REASONS = {
    "no_change": ("There is no new shared behavior.", "没有新的通用改动。"),
    "project_only": (
        "The change is specific to this project.",
        "这项改动只适合当前项目。",
    ),
    "restricted": ("Sharing is restricted.", "本次工作限制共享。"),
    "covered": ("The toolkit already covers this need.", "现有工具已满足这个需求。"),
    "other_pr": (
        "Another pull request already covers this change.",
        "已有其他人提交相同改动。",
    ),
    "already_in_draft": (
        "The existing draft already contains this change.",
        "已有草稿包含相同改动。",
    ),
    "scope": (
        "Confirm whether this work can be generalized.",
        "需要确认改动能否通用。",
    ),
    "concrete_need": ("Describe the unmet need.", "需要说明现有工具缺少什么。"),
    "two_distinct_uses": (
        "Show the change in two different tasks.",
        "需要在两种不同任务中演示。",
    ),
    "reproducible_gap": (
        "Reproduce the problem before proposing a fix.",
        "先复现原有问题。",
    ),
    "upstream_search": (
        "Check the current toolkit and open requests.",
        "需要核对当前组件和在审改动。",
    ),
    "existing_draft_identity": (
        "Verify the existing draft and its author.",
        "需要核实原草稿和作者。",
    ),
    "unexpected_existing_pr": (
        "Resolve inconsistent pull request details.",
        "已有改动的信息不一致。",
    ),
    "rights": ("Verify ownership and licenses.", "需核对权属和许可。"),
    "privacy": ("Complete the privacy review.", "需完成隐私审查。"),
    "authorization": (
        "Confirm authorization to share this change.",
        "需核实本次公开授权。",
    ),
    "compatibility": (
        "Check compatibility with existing behavior.",
        "需验证与现有用法的兼容性。",
    ),
    "tests": ("Complete the required tests.", "需完成规定的测试。"),
    "adversarial_review": ("Complete both review passes.", "需完成两轮对抗性审查。"),
    "reviewed_tree": ("Identify the exact files reviewed.", "需确认已审查的文件版本。"),
    "demonstrated_reuse": ("The change has two distinct uses.", "已演示两种不同用途。"),
    "reproduced_problem": ("The original problem was reproduced.", "原有问题已复现。"),
    "gap": ("The comparison found an unmet need.", "经核对，现有工具仍有缺口。"),
    "own_draft": ("An existing draft matches this change.", "已找到自己的对应草稿。"),
    "checks_recorded": (
        "The required checks have recorded evidence.",
        "已记录各项检查的依据。",
    ),
    "missing_checkout": (
        "Review the change in an isolated repository.",
        "需在独立仓库审查改动。",
    ),
    "unexpected_checkout": ("Check the repository location.", "仓库目录不符合要求。"),
    "unexpected_destination": (
        "Verify the proposed destination and branch.",
        "目标仓库或分支需要核实。",
    ),
    "base_changed": ("The base version has changed.", "所依据的版本已经变化。"),
    "unreviewed_or_empty_change": (
        "The change is empty or differs from the reviewed files.",
        "没有新内容，或内容与审查时不一致。",
    ),
    "unreviewed_files": ("Some files have not been reviewed.", "存在未经审查的文件。"),
    "remote_branch_exists": (
        "The proposed branch already exists.",
        "远程已有同名分支。",
    ),
    "draft_changed": (
        "The draft has changed. Check it again.",
        "草稿已变化，需重新核对。",
    ),
    "file_review_required": (
        "Check the files, title and description.",
        "需检查文件、标题和说明。",
    ),
    "file_review_failed": (
        "The file or publication text check failed.",
        "文件或公开文案未通过审查。",
    ),
}


def render_decision(data, lang="en"):
    zh = lang == "zh"
    heading = DECISIONS[data["decision"]][zh]
    if data["action"] == "update":
        heading = ("Update the existing draft", "更新已有草稿")[zh]
    lines = ["# " + heading, ""]
    lines.extend("- " + REASONS[reason][zh] for reason in data["reasons"])
    lines.extend(
        [
            "",
            (
                "This is a local recommendation. No data was sent.",
                "这是本地判断。本次检查没有发送任何数据。",
            )[zh],
            "",
        ]
    )
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("assessment", type=Path)
    parser.add_argument("--title", help="Proposed public title")
    parser.add_argument(
        "--body", type=Path, help="Proposed public text outside the checkout"
    )
    parser.add_argument(
        "--repo",
        type=Path,
        help="Verify the isolated checkout before proposing a draft",
    )
    parser.add_argument(
        "--out",
        type=Path,
        help="New private folder for the readable decision and stable JSON",
    )
    add_language(parser)
    args = parser.parse_args()
    try:
        if args.repo and args.assessment.resolve().is_relative_to(args.repo.resolve()):
            raise ValueError("Keep assessments outside the checkout")
        if (
            args.out
            and args.repo
            and args.out.resolve().is_relative_to(args.repo.resolve())
        ):
            raise ValueError("Keep reports outside the checkout")
        result = decide(read(args.assessment), args.repo, args.title, args.body)
        if args.out:
            write_reports(args.out, "decision", result, args.lang, render_decision)
    except (ValueError, TypeError, OSError, OverflowError, subprocess.SubprocessError):
        parser.error(
            "Invalid assessment. Check the contribution guide. Keep this work local."
        )
    print(json.dumps(result, indent=2))
    return int(result["decision"] != "draft_pr")


if __name__ == "__main__":
    raise SystemExit(main())
