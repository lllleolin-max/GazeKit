"""Prepare predictions, verify observations and write local research reports."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
import subprocess
import sys
from pathlib import Path

import record

UNRESOLVED = {"open", "conflict", "provisional"}
LANGUAGES = ("en", "zh", "both")
EXPLANATIONS = {
    "prototype_only": (
        "The synthetic prototype matched. Study conditions remain unverified.",
        "模拟试算符合预期，尚未验证正式研究条件。",
    ),
    "matched_cases_only": (
        "The listed cases matched. Other conditions remain untested.",
        "列出的案例符合预期，其他情形仍需验证。",
    ),
    "needs_clarification": (
        "The examples matched. Confirm the open decisions with the researcher.",
        "数值符合试算预期，关键规则仍需向研究者确认。",
    ),
    "mismatch": (
        "The check failed. Investigate the discrepancy.",
        "结果未通过核对，请先排查原因。",
    ),
    "matched": ("Matched the prediction", "符合预期"),
    "matched_rival": ("Matched the competing prediction", "实测与竞争解释一致"),
    "inconclusive": (
        "The tolerance cannot distinguish the predictions",
        "当前误差范围无法区分两种解释",
    ),
    "missing_observation": ("Missing observation", "没有实测值"),
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def text(value):
    return isinstance(value, str) and bool(value.strip())


def unique(pairs):
    obj = {}
    for key, value in pairs:
        require(key not in obj, "Repeated JSON key")
        obj[key] = value
    return obj


def encode(value):
    return json.dumps(value, ensure_ascii=False, allow_nan=False, sort_keys=True)


def read(path):
    data = json.loads(
        Path(path).read_text(encoding="utf-8-sig"), object_pairs_hook=unique
    )
    encode(data)  # reject non-finite values, including numeric overflows
    require(isinstance(data, dict), "Expected a JSON object")
    return data


def save(path, data):
    Path(path).write_text(
        json.dumps(data, indent=2, ensure_ascii=False, allow_nan=False) + "\n",
        encoding="utf-8",
    )


def matches(a, b, tolerance):
    """Keep false, zero, null, missing keys and empty strings distinguishable."""
    if type(a) in (int, float) and type(b) in (int, float):
        if not tolerance or (type(a) is int and type(b) is int):
            return a == b or abs(a - b) <= tolerance
        return math.isclose(a, b, rel_tol=0, abs_tol=tolerance)
    if type(a) is not type(b):
        return False
    if isinstance(a, dict):
        return a.keys() == b.keys() and all(matches(a[k], b[k], tolerance) for k in a)
    if isinstance(a, list):
        return len(a) == len(b) and all(
            matches(x, y, tolerance) for x, y in zip(a, b, strict=True)
        )
    return a == b


def entries(plan, section):
    rows = plan.get(section)
    require(isinstance(rows, list) and rows, f"Missing {section}")
    seen = set()
    for row in rows:
        require(isinstance(row, dict), "Expected each item to be an object")
        key = row.get("id")
        require(
            text(key)
            and re.fullmatch("[a-zA-Z][a-zA-Z0-9_-]*", key)
            and key not in seen,
            f"Invalid or duplicate ID in {section}",
        )
        seen.add(key)
        yield row


def prepare(plan):
    require(
        set(plan) == {"goal", "scope", "decisions", "cases"},
        "Expected goal, scope, decisions and cases",
    )
    require(
        text(plan["goal"]) and plan["scope"] in ("study", "prototype"),
        "Specify the goal and scope",
    )
    questions = []
    for item in entries(plan, "decisions"):
        require(
            set(item) <= {"id", "state", "rule", "basis", "question"},
            "Unexpected decision field",
        )
        state = item.get("state")
        require(
            state in ("explicit", "confirmed", "open", "provisional", "conflict"),
            "Invalid decision state",
        )
        require(
            text(item.get("rule")) and text(item.get("basis")),
            "Each rule needs a basis",
        )
        if state in UNRESOLVED:
            require(
                text(item.get("question")),
                "Ask a specific question for every unresolved decision",
            )
            questions.append({"id": item["id"], "question": item["question"]})
    for case in entries(plan, "cases"):
        require(
            set(case)
            <= {
                "id",
                "risk",
                "fixture",
                "expected",
                "rival",
                "tolerance",
                "tolerance_basis",
            },
            "Unexpected case field",
        )
        require(
            text(case.get("risk")) and text(case.get("fixture")),
            "Describe the risk and fixture",
        )
        require("expected" in case and "rival" in case, "Both predictions are required")
        tol = case.get("tolerance", 0)
        require(
            type(tol) in (int, float) and math.isfinite(tol) and tol >= 0,
            "Invalid tolerance",
        )
        if tol:
            require(
                text(case.get("tolerance_basis")),
                "Explain the tolerance before testing",
            )
        require(
            not matches(case["expected"], case["rival"], tol),
            "The chosen example cannot distinguish the rival prediction",
        )
    require(len(plan["cases"]) >= 2, "Include a separate boundary or failure case")
    return {
        "plan": plan,
        "plan_sha256": hashlib.sha256(encode(plan).encode("utf-8")).hexdigest(),
        "open_questions": questions,
    }


def verify(locked, observations):
    plan = locked["plan"]
    original = prepare(plan)
    require(
        encode(locked) == encode(original),
        "Plan changed after preparation. Record a new revision",
    )
    require(
        set(observations) == {"plan_sha256", "run", "actual"},
        "Unexpected observation fields",
    )
    require(
        observations.get("plan_sha256") == original["plan_sha256"],
        "Observations belong to another plan",
    )
    require(text(observations.get("run")), "Record how the program was actually run")
    actual = observations.get("actual")
    require(isinstance(actual, dict), "Supply actual outputs keyed by case ID")
    require(
        set(actual) <= {c["id"] for c in plan["cases"]}, "Unexpected observation ID"
    )
    results = []
    for case in plan["cases"]:
        key = case["id"]
        tol = case.get("tolerance", 0)
        result = {
            "id": key,
            "risk": case["risk"],
            "fixture": case["fixture"],
            "tolerance": tol,
            "tolerance_basis": case.get("tolerance_basis"),
            "expected": case["expected"],
            "rival": case["rival"],
        }
        if key not in actual:
            status = "missing_observation"
        else:
            result["actual"] = actual[key]
            correct = matches(actual[key], case["expected"], tol)
            rival = matches(actual[key], case["rival"], tol)
            status = (
                "inconclusive"
                if correct and rival
                else "matched"
                if correct
                else "matched_rival"
                if rival
                else "mismatch"
            )
        result["status"] = status
        results.append(result)
    ok = all(row["status"] == "matched" for row in results)
    questions = original["open_questions"]
    verdict = (
        "mismatch"
        if not ok
        else "needs_clarification"
        if questions
        else "prototype_only"
        if plan["scope"] == "prototype"
        else "matched_cases_only"
    )
    return {
        "verdict": verdict,
        "scope": plan["scope"],
        "goal": plan["goal"],
        "plan_sha256": original["plan_sha256"],
        "open_questions": questions,
        "run": observations["run"],
        "cases": results,
    }


def add_language(parser):
    parser.add_argument(
        "--lang",
        choices=LANGUAGES,
        default="en",
        help="Report language. English by default, Simplified Chinese or both.",
    )


def write_reports(out, name, data, lang, renderer, *, translations=None, narrative=()):
    """Render human copies from one canonical result. Never overwrite a previous run."""
    require(lang in LANGUAGES, "Unsupported report language")
    copies = (
        (("en", name + ".md"), ("zh", name + ".zh-CN.md"))
        if lang == "both"
        else ((lang, name + ".md"),)
    )
    # Keep incomplete translations identifiable without printing private text.
    translations = translations or {}
    inventory = sorted({value for value in narrative if text(value)})
    missing = (
        set(inventory) - translations.keys()
        if lang == "both" or translations
        else set()
    )
    documents = {}
    for locale, filename in copies:
        content = renderer(data, locale)
        if locale == "zh" and missing:
            content = (
                f"> 译文待核对。还有 {len(missing)} 段说明沿用原文。\n\n" + content
            )
        if lang == "both":
            switch = (
                f"**English** · [简体中文]({name}.zh-CN.md)"
                if locale == "en"
                else f"[English]({name}.md) · **简体中文**"
            )
            content = switch + "\n\n" + content
        documents[filename] = content
    out.mkdir(parents=True, exist_ok=False)
    save(out / (name + ".json"), data)
    if missing:
        save(
            out / "zh-text.pending.json",
            {key: translations.get(key, "") for key in inventory},
        )
        print(
            f"{len(missing)} untranslated passages. Complete the local zh-text.pending.json and render again.",
            file=sys.stderr,
        )
    for filename, content in documents.items():
        (out / filename).write_text(content, encoding="utf-8")


def render(report, lang="en", translations=None):
    zh = lang == "zh"

    def t(en, cn):
        return cn if zh else en

    def prose(value):
        return (translations or {}).get(value, value) if zh else value

    verdict = report["verdict"]
    lines = [
        "# " + t("Adversarial review", "对抗性审查"),
        "",
        prose(report["goal"]),
        "",
        "**" + EXPLANATIONS[verdict][zh] + "** · `" + verdict + "`",
        "",
        t(
            "Only the recorded cases were checked. Scientific validity, device accuracy and permission to share require separate evidence.",
            "仅核对列出的反例。不能据此确认科学结论、硬件精度或分享权限。",
        ),
        "",
    ]
    for choice in report["open_questions"]:
        lines.extend(
            ["- " + t("To confirm", "待确认") + " — " + prose(choice["question"]), ""]
        )
    for row in report["cases"]:
        status = row["status"]
        lines.extend(
            [
                "## " + row["id"] + " · " + EXPLANATIONS[status][zh],
                "",
                prose(row["risk"]),
                "",
                prose(row["fixture"]),
                "",
                "- " + t("Expected", "预期") + " — " + encode(row["expected"]),
                "- "
                + t("Competing prediction", "竞争预测")
                + " — "
                + encode(row["rival"]),
                "- "
                + t("Observed", "实测")
                + " — "
                + (
                    encode(row["actual"]) if "actual" in row else t("Missing", "未提供")
                ),
                "",
            ]
        )
        if row["tolerance"]:
            lines.extend(
                [
                    t("Tolerance", "误差范围")
                    + " ±"
                    + encode(row["tolerance"])
                    + " — "
                    + prose(row["tolerance_basis"]),
                    "",
                ]
            )
    lines.extend(
        [
            "## " + t("Replay", "复测"),
            "",
            report["run"],
            "",
            "SHA-256 · `" + report["plan_sha256"] + "`",
            "",
        ]
    )
    return "\n".join(lines)


def render_methods(data, lang="en", translations=None):
    if lang == "zh" and translations:
        localized = {
            key: {**note, "text": translations.get(note["text"], note["text"])}
            for key, note in data["notes"].items()
        }
        data = {**data, "notes": localized}
    return record.render(data, lang)


def labels_for(args, allowed):
    """Permit alternate wording only for the narrative fields presented to the reader."""
    if not args.zh_text:
        return {}
    require(args.lang in ("zh", "both"), "Use --zh-text with --lang zh or both")
    labels = read(args.zh_text)
    require(
        all(
            text(key) and key in allowed and text(value)
            for key, value in labels.items()
        ),
        "Only known narrative text can be translated",
    )
    return labels


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="mode", required=True)
    plan = sub.add_parser("prepare", help="Record predictions before testing")
    plan.add_argument("plan", type=Path)
    plan.add_argument("--out", type=Path, required=True)
    verify_cmd = sub.add_parser(
        "verify", help="Compare outputs against the prepared plan"
    )
    verify_cmd.add_argument("locked", type=Path)
    verify_cmd.add_argument("observed", type=Path)
    methods = sub.add_parser(
        "methods", help="Write a methods and reproducibility record"
    )
    methods.add_argument("--repo", required=True, type=Path)
    methods.add_argument("--components", nargs="*", default=[])
    methods.add_argument("--kind", choices=record.KIND, required=True)
    methods.add_argument("--notes", type=Path)
    methods.add_argument("--result", type=Path)
    for command in (verify_cmd, methods):
        command.add_argument("--out", type=Path, required=True)
        add_language(command)
        command.add_argument(
            "--zh-text",
            type=Path,
            help="Optional local JSON mapping narrative text to Chinese",
        )
    args = parser.parse_args()
    try:
        if args.mode == "prepare":
            result = prepare(read(args.plan))
            args.out.mkdir(parents=True, exist_ok=False)
            save(args.out / "locked.json", result)
            print(
                encode(
                    {
                        "plan_sha256": result["plan_sha256"],
                        "unresolved": len(result["open_questions"]),
                    }
                )
            )
            return 0
        if args.mode == "methods":
            data = record.record(
                args.repo,
                args.components,
                args.kind,
                read(args.notes) if args.notes else None,
                read(args.result) if args.result else None,
            )
            prose = {note["text"] for note in data["notes"].values()}
            labels = labels_for(args, prose)
            write_reports(
                args.out,
                "methods",
                data,
                args.lang,
                lambda value, locale: render_methods(value, locale, labels),
                translations=labels,
                narrative=prose,
            )
            return 0
        report = verify(read(args.locked), read(args.observed))
        prose = {report["goal"], *(q["question"] for q in report["open_questions"])}
        for row in report["cases"]:
            prose.update([row["risk"], row["fixture"]])
            if row["tolerance"]:
                prose.add(row["tolerance_basis"])
        labels = labels_for(args, prose)
        write_reports(
            args.out,
            "review",
            report,
            args.lang,
            lambda value, locale: render(value, locale, labels),
            translations=labels,
            narrative=prose,
        )
        print(report["verdict"])
        return int(report["verdict"] in ("mismatch", "needs_clarification"))
    except (
        KeyError,
        OSError,
        TypeError,
        ValueError,
        OverflowError,
        subprocess.SubprocessError,
    ) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    raise SystemExit(main())
