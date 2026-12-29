"""Assess one local GazeKit candidate. No network access, commits or publication."""

from __future__ import annotations

import argparse
import hashlib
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


PUBLIC_KINDS = NEW | {"fix", "clarification"}
TEMPLATE_FILE = ".github/pull_request_template.md"
# English and Simplified Chinese use the same field order. The worksheet with
# private evidence is never a source for public text.
SECTIONS = (
    (
        ("Purpose and scope", "目的与范围"),
        (
            "Describe one gap, the relevant component and the duplicate search.",
            "说明一个缺口、相关组件，以及如何核对已有功能和在审改动。",
        ),
    ),
    (
        ("Reuse or reproduction", "复用或复现"),
        (
            "Give two distinct uses as separate bullets. For a fix or clarification, give one minimal reproduction.",
            "用两条列表项说明不同的用途。修复或澄清只需一条最小复现。",
        ),
    ),
    (
        ("Method and compatibility", "方法与兼容性"),
        (
            "Explain old and new behavior, units, missing values, defaults and migration. Credit method sources.",
            "说明改动前后行为、单位、缺失值、默认设置、迁移影响和方法来源。",
        ),
    ),
    (
        ("Counterexample", "反例审查"),
        (
            "Describe the synthetic case and risk. Use the same units and format on all three lines. Read the observation from the actual output.",
            "说明模拟输入和风险。三行使用相同单位和格式。实测值须从实际输出读取。",
        ),
    ),
    (
        ("Verification and limits", "验证与局限"),
        (
            "Give commands, settings, platform, actual results and untested cases. Distinguish software tests from scientific validation.",
            "列出命令、设置、平台、实际结果和未测范围。区分程序测试与科学有效性。",
        ),
    ),
    (
        ("Rights and privacy", "权属与隐私"),
        (
            "Explain provenance, license, authority to share and what was excluded. Omit names, recordings and private approvals.",
            "说明来源、许可、公开授权范围和已排除的材料。不要填写姓名、记录或私有授权文件。",
        ),
    ),
)
OUTCOMES = (("Expected", "预期"), ("Rival", "错误预测"), ("Observed", "实测"))
INTRO = (
    "Draft only. Title format [kind] Short action. Replace all comments with public evidence. Use synthetic examples only.",
    "只提交草稿。标题用 [类型] 加简短动作。用可公开的证据替换全部注释，只用模拟示例。",
)


def public_template(lang="en"):
    zh = lang == "zh"

    def hint(pair):
        return "<!-- " + (" / ".join(pair) if lang == "both" else pair[zh]) + " -->"

    lines = [hint(INTRO), "<!-- " + " | ".join(sorted(PUBLIC_KINDS)) + " -->"]
    for index, (heading, instructions) in enumerate(SECTIONS):
        lines.extend(["", "## " + heading[zh], "", hint(instructions)])
        if index == 1:
            lines.extend(["- ", "- "])
        if index == 3:
            lines.extend("- **" + pair[zh] + "** " for pair in OUTCOMES)
    return "\n".join(line.rstrip() for line in lines) + "\n"


def public_content(value):
    plain = value.strip(" \r\n\t-*#_~`")
    return (
        evidence(plain)
        and any(ch.isalnum() for ch in plain)
        and not re.fullmatch(
            r"(?i)(?:tbd|todo|fixme|pending|placeholder|lgtm|ok|pass(?:ed)?|not applicable|待填|待补充|通过|无)[.。!！…]*",
            plain,
        )
    )


def public_digest(kind, title, description):
    """Check the public form and bind exact wording, including its language."""
    require(kind in PUBLIC_KINDS, "Invalid category")
    inspect_text("Title", title)
    inspect_text("Body", description)
    prefix = f"[{kind}] "
    require(
        title.startswith(prefix)
        and len(title.splitlines()) == 1
        and title == title.strip()
        and public_content(title[len(prefix) :]),
        "Invalid public title",
    )
    require(
        "<!--" not in title + description and "-->" not in title + description,
        "Remove template comments",
    )
    chunks = re.split(r"(?m)^## (.+?)[ \t]*$", description)
    require(not chunks[0].strip(), "Unexpected opening text")
    headings, fields = chunks[1::2], chunks[2::2]
    require(headings, "Missing public sections")
    zh = headings[0] == SECTIONS[0][0][1]
    expected = [heading[zh] for heading, _ in SECTIONS]
    require(
        headings == expected or headings == expected + [("简体中文", "English")[zh]],
        "Use each heading once in template order",
    )
    require(all(public_content(field) for field in fields), "Missing public evidence")
    require(
        not any(line.strip() == "-" for line in fields[1].splitlines()), "Empty example"
    )
    cases = [
        line[2:].strip() for line in fields[1].splitlines() if line.startswith("- ")
    ]
    distinct = {" ".join(case.casefold().split()) for case in cases}
    require(
        len(distinct) >= (2 if kind in NEW else 1)
        and all(public_content(case) for case in cases),
        "Missing distinct uses or reproduction",
    )
    fixture, *outcomes = re.split(r"(?m)^- \*\*(.+?)\*\*[ \t]*", fields[3])
    require(
        public_content(fixture)
        and outcomes[::2] == [label[zh] for label in OUTCOMES]
        and all(public_content(value) for value in outcomes[1::2]),
        "Incomplete counterexample",
    )
    predicted, rival, actual = (value.strip() for value in outcomes[1::2])
    require(
        all(len(value.splitlines()) == 1 for value in (predicted, rival, actual))
        and predicted == actual
        and " ".join(predicted.split()) != " ".join(rival.split()),
        "Mismatched or inconclusive counterexample",
    )
    return hashlib.sha256((title + "\0" + description).encode("utf-8")).hexdigest()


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
            "public_sha256",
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
    fingerprint = data.get("public_sha256")
    if not text(fingerprint) or not re.fullmatch(r"[0-9a-f]{64}", fingerprint):
        pending.append("public_review")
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
        # The one repository form is generated and verified byte for byte.
        # Ordinary contributions still cannot touch anything under .github.
        require(
            status in ("A", "M")
            and (SKILL_PATH.fullmatch(path) or path == TEMPLATE_FILE),
            "Unexpected file",
        )
        require(
            git("ls-files", "--stage", "--", path, cwd=repo).startswith("100644 "),
            "Unexpected mode",
        )
        content = subprocess.check_output(["git", "show", ":" + path], cwd=repo).decode(
            "utf-8"
        )
        if path == TEMPLATE_FILE:
            require(
                content == public_template("both"),
                "Template differs from reviewed form",
            )
        inspect_text(path, content)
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
                if not reasons:
                    try:
                        digest = public_digest(
                            data["kind"], title, body.read_text(encoding="utf-8")
                        )
                        if digest != data["public_sha256"]:
                            reasons.append("public_changed")
                    except (OSError, ValueError):
                        reasons.append("public_format")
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
    "public_review": (
        "Record the reviewed title and body fingerprint.",
        "请记录已审查的标题和正文指纹。",
    ),
    "public_format": (
        "Check the category, public evidence and counterexample against the template.",
        "请按模板核对标题类别、公开证据和反例。",
    ),
    "public_changed": (
        "The reviewed title or body changed. Review it again.",
        "已审查的标题或正文有变化，请重新核对。",
    ),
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
    parser.add_argument("assessment", type=Path, nargs="?")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument(
        "--template", action="store_true", help="Print a blank public PR template"
    )
    mode.add_argument(
        "--check-text",
        choices=sorted(PUBLIC_KINDS),
        help="Check only public text and print its fingerprint",
    )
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
    if args.template or args.check_text:
        if args.assessment or args.repo or args.out:
            parser.error("Template and text modes cannot decide on a contribution")
        if args.template:
            if args.title or args.body:
                parser.error("A blank template takes no public text")
            print(public_template(args.lang), end="")
            return 0
        if not args.title or not args.body:
            parser.error("Provide --title and --body")
        try:
            digest = public_digest(
                args.check_text, args.title, args.body.read_text(encoding="utf-8")
            )
        except (ValueError, OSError):
            parser.error(
                "Public text failed. Check the template, category and privacy. Keep local."
            )
        print(json.dumps({"public_sha256": digest}))
        return 0
    if not args.assessment:
        parser.error("Provide an assessment, --template or --check-text")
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
