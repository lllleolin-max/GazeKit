"""Make a local, editable method record without copying sample rows or identifiers."""

from __future__ import annotations

import argparse
import json
import platform
import subprocess
from pathlib import Path

from discover import fingerprint, load_checkout

FIELDS = {
    "question": ("研究问题与任务", "Question and task"),
    "design": ("研究设计、分析单位与重复测量", "Design, units and repeated measures"),
    "acquisition": (
        "设备、软件、记录眼别、采样与环境",
        "Device, software, eyes, sampling and setting",
    ),
    "calibration": (
        "校准、验证、漂移和质量依据",
        "Calibration, validation, drift and quality evidence",
    ),
    "sync": ("时间同步、坐标和单位", "Synchronization, coordinates and units"),
    "preprocessing": (
        "预处理、事件来源和判定规则",
        "Preprocessing and event definition",
    ),
    "areas": ("区域定义、边界和重叠", "AOI geometry, boundaries and overlap"),
    "metric": ("主要指标、分子和分母", "Primary measure, numerator and denominator"),
    "missing": ("缺失、排除和保留数量", "Missingness, exclusions and retained counts"),
    "analysis": (
        "分析计划、敏感性与方案变更",
        "Analysis plan, sensitivity and deviations",
    ),
    "governance": (
        "数据使用范围、伦理与共享限制",
        "Data use, ethics and sharing constraints",
    ),
    "verification": (
        "合成验证、预期值与实测值",
        "Synthetic checks, expected and observed values",
    ),
    "replay": (
        "复现步骤、依赖、配置和随机种子",
        "Replay, dependencies, settings and seeds",
    ),
    "sources": (
        "方法依据、软件出处与 AI 辅助说明",
        "Method sources, software credits and AI assistance",
    ),
    "limits": (
        "局限与需研究者确认的事项",
        "Limitations and decisions for the researcher",
    ),
}
STATUS = {
    "specified": ("研究者指定", "Researcher specified"),
    "observed": ("有记录可核实", "Documented"),
    "provisional": ("试跑假设", "Provisional"),
    "unknown": ("待核实", "Unknown"),
    "not_applicable": ("不适用", "Not applicable"),
}
KIND = {
    "synthetic": ("合成试跑", "Synthetic example"),
    "local": ("本地研究数据", "Local study data"),
    "plan": ("设计阶段", "Design only"),
}


def read(path):
    value = json.loads(path.read_text(encoding="utf-8-sig"))
    if not isinstance(value, dict):
        raise ValueError("Expected a JSON object")
    return value


def record(repo, components, kind, notes=None, result=None):
    root, revision, index = load_checkout(repo)
    by_id = {c["id"]: c for c in index["components"]}
    selected = {}

    def add(key):
        if key not in by_id:
            raise ValueError(f"Unknown component {key}")
        if key not in selected:
            selected[key] = by_id[key]["method"]
            for required in by_id[key]["requires"]:
                add(required)

    for key in components:
        add(key)
    notes = notes or {}
    if set(notes) - set(FIELDS):
        raise ValueError("Unexpected note field. Use the documented method keys")
    fields = {}
    for key in FIELDS:
        item = notes.get(key, {"status": "unknown", "text": ""})
        if (
            not isinstance(item, dict)
            or set(item) != {"status", "text"}
            or item["status"] not in STATUS
            or not isinstance(item["text"], str)
            or (item["status"] != "unknown" and not item["text"].strip())
        ):
            raise ValueError(f"Supply a status and evidence or reason for {key}")
        fields[key] = item
    output = {
        "kind": kind,
        "gazekit": {
            "version": index["version"],
            "commit": revision,
            "code_sha256": fingerprint(root),
            "components": selected,
        },
        "record_writer_python": platform.python_version(),
        "notes": fields,
    }
    if result is not None:
        if kind == "plan":
            raise ValueError("A design-only record cannot include a run")
        settings = result["settings"]
        if settings["version"] != index["version"]:
            raise ValueError(
                "Mismatched GazeKit version. Locate the actual source checkout"
            )
        quality = result["quality"]
        if not isinstance(quality, dict) or any(
            type(n) is not int or n < 0 for n in quality.values()
        ):
            raise ValueError("Expected nonnegative integer quality counts")
        # Only retain the parameters and aggregate QC. Never copy per-event rows.
        output["run"] = {
            "settings": {
                k: settings[k]
                for k in (
                    "threshold",
                    "max_gap_ms",
                    "detection_sync_ms",
                    "size",
                    "margins",
                    "tracking",
                    "regions",
                )
            },
            "sample_counts": quality,
            "samples": sum(quality.values()),
            "valid": quality.get("valid", 0),
            "fixations": len(result["fixations"]),
        }
    return output


def render(data, lang):
    idx = int(lang == "en")

    def t(zh, en):
        return (zh, en)[idx]

    provenance = data["gazekit"]
    lines = [
        "# " + t("分析方法与复现记录", "Methods and reproducibility record"),
        "",
        "**" + KIND[data["kind"]][idx] + "**",
        "",
        t(
            "仅供本地研究复核。未知项不能写成已完成的步骤。",
            "Local review copy. Unknowns are not completed procedures.",
        ),
        "",
        "GazeKit "
        + provenance["version"]
        + " · `"
        + (provenance["commit"] or t("提交号未知", "Commit unknown"))
        + "`",
        "",
        "SHA-256 · `" + provenance["code_sha256"] + "`",
        "",
        ", ".join(provenance["components"])
        or t("已查阅目录，未复用模块", "Catalog checked, no modules used"),
        "",
    ]
    if "run" in data:
        run = data["run"]
        lines.extend(
            [
                t("采样数 / 有效点数 / 注视次数", "Samples / valid samples / fixations")
                + f" = {run['samples']} / {run['valid']} / {run['fixations']}",
                "",
                t(
                    "仅反映输入表的质量标签，不能替代采集阶段的丢失率。",
                    "Counts describe the input rows. Acquisition loss needs separate evidence.",
                ),
                "",
                "```json",
                json.dumps(run, indent=2, ensure_ascii=False, allow_nan=False),
                "```",
                "",
            ]
        )
    for key, value in data["notes"].items():
        lines.extend(
            [
                "## " + FIELDS[key][idx],
                "",
                "**" + STATUS[value["status"]][idx] + "** " + value["text"],
                "",
            ]
        )
    lines.extend(
        [
            t("报告核对参考", "Reporting reference")
            + " · [Dunn et al. (2024)](https://doi.org/10.3758/s13428-023-02187-1)",
            "",
        ]
    )
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--components", nargs="*", default=[])
    parser.add_argument("--kind", choices=KIND, required=True)
    parser.add_argument("--lang", choices=("zh", "en"), default="zh")
    parser.add_argument("--notes", type=Path, help="Optional private notes JSON")
    parser.add_argument(
        "--result",
        type=Path,
        help="Optional GazeKit result.json from the same checkout",
    )
    args = parser.parse_args()
    try:
        data = record(
            args.repo,
            args.components,
            args.kind,
            read(args.notes) if args.notes else None,
            read(args.result) if args.result else None,
        )
        md = render(data, args.lang)
        encoded = json.dumps(data, ensure_ascii=False, allow_nan=False, indent=2) + "\n"
        args.out.mkdir(parents=True, exist_ok=False)
        (args.out / "methods.md").write_text(md, encoding="utf-8")
        (args.out / "methods.json").write_text(encoded, encoding="utf-8")
    except (
        ValueError,
        KeyError,
        TypeError,
        OSError,
        subprocess.SubprocessError,
    ) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
