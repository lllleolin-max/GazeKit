"""Record adversarial predictions and compare them with separate local observations."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
from pathlib import Path

UNRESOLVED = {"open", "conflict", "provisional"}
EXPLANATIONS = {
    "prototype_only": "模拟试算符合预期，尚未验证正式研究条件",
    "matched_cases_only": "列出的案例符合预期，其他情形仍需验证",
    "needs_clarification": "数值符合试算预期，关键规则仍需向研究者确认",
    "mismatch": "结果未通过核对，请先排查原因",
    "matched": "符合预期",
    "matched_rival": "实测与竞争解释一致",
    "inconclusive": "当前误差范围无法区分两种解释",
    "missing_observation": "没有实测值",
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


def render(report):
    lines = [
        "# 对抗性审查 · Adversarial review",
        "",
        report["goal"],
        "",
        "**" + EXPLANATIONS[report["verdict"]] + " · " + report["verdict"] + "**",
        "",
        "仅核对列出的反例。不能据此确认科学结论、硬件精度或分享权限。",
        "These checks cover only the recorded cases. They cannot establish scientific validity or permission to share.",
        "",
    ]
    for choice in report["open_questions"]:
        lines.extend(["- 待确认 · Open — " + choice["question"], ""])
    for row in report["cases"]:
        lines.extend(
            [
                "## "
                + row["id"]
                + " · "
                + EXPLANATIONS[row["status"]]
                + " · "
                + row["status"],
                "",
                row["risk"],
                "",
                row["fixture"],
                "",
                "- 预期 · Expected — " + encode(row["expected"]),
                "- 竞争解释 · Rival — " + encode(row["rival"]),
                "- 实测 · Observed — "
                + (encode(row["actual"]) if "actual" in row else "未运行 / Missing"),
                "",
            ]
        )
        if row["tolerance"]:
            lines.extend(
                [
                    "误差范围 · Tolerance ±"
                    + encode(row["tolerance"])
                    + " — "
                    + row["tolerance_basis"],
                    "",
                ]
            )
    lines.extend(["## 复测 · Replay", "", report["run"], "", report["plan_sha256"], ""])
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="mode", required=True)
    plan = sub.add_parser("prepare")
    plan.add_argument("plan", type=Path)
    plan.add_argument("--out", type=Path, required=True)
    verify_cmd = sub.add_parser("verify")
    verify_cmd.add_argument("locked", type=Path)
    verify_cmd.add_argument("observed", type=Path)
    verify_cmd.add_argument("--out", type=Path, required=True)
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
        report = verify(read(args.locked), read(args.observed))
        args.out.mkdir(parents=True, exist_ok=False)
        save(args.out / "review.json", report)
        (args.out / "review.md").write_text(render(report), encoding="utf-8")
        print(report["verdict"])
        return int(report["verdict"] in ("mismatch", "needs_clarification"))
    except (KeyError, OSError, TypeError, ValueError, OverflowError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    raise SystemExit(main())
