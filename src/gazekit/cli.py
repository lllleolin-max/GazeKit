"""Local reference pipeline with JSON, CSV and optional Excel outputs."""

from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

from . import __version__, neon_reader, synthetic
from .analysis import configured
from .excel_export import workbook


def _json(path: Path):
    def unique(items):
        result = {}
        for key, value in items:
            if key in result:
                raise ValueError(f"Duplicate JSON key: {key}")
            result[key] = value
        return result

    value = json.loads(path.read_text(encoding="utf-8-sig"), object_pairs_hook=unique)
    if not isinstance(value, dict):
        raise ValueError("Expected a JSON object")
    return value


def _export(args):
    out = args.out.absolute()
    if out.exists() or out.is_symlink():
        raise FileExistsError(f"Select a new output directory: {out}")
    config = _json(args.config) if args.config else {}
    if args.command == "neon":
        recording = neon_reader.load(args.raw, args.mapper)
    elif args.command == "analyze":
        recording = _json(args.input)
    else:
        recording = synthetic.recording()
    out.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=out.parent) as temporary:
        stage = Path(temporary) / "result"
        stage.mkdir()

        def dump(value):
            return json.dumps(value, ensure_ascii=False, allow_nan=False)

        with (stage / "samples.jsonl").open(
            "w", encoding="utf-8", newline="\n"
        ) as stream:
            result = configured(
                recording, config, on_sample=lambda row: stream.write(dump(row) + "\n")
            )
        (stage / "result.json").write_text(
            json.dumps(result, indent=2, ensure_ascii=False, allow_nan=False) + "\n",
            encoding="utf-8",
            newline="\n",
        )
        # Keep runtime provenance in result.json. Only replayable options belong
        # in config.json so a later run can consume it verbatim.
        replay = {
            key: value
            for key, value in result["settings"].items()
            if key not in ("version", "detection_sync_ms")
        }
        (stage / "config.json").write_text(
            json.dumps(replay, indent=2, ensure_ascii=False, allow_nan=False) + "\n",
            encoding="utf-8",
            newline="\n",
        )
        tables = {
            "Fixations": result["fixations"],
            "Summary": result["summary"],
            "Eye Sizes": result["eye_sizes"],
        }
        tables = {k: v for k, v in tables.items() if v}
        for name, rows in tables.items():
            filename = name.lower().replace(" ", "_") + ".csv"
            with (stage / filename).open(
                "w", encoding="utf-8-sig", newline=""
            ) as stream:
                writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
                writer.writeheader()
                writer.writerows(rows)
        if args.excel:
            names = [r["name"] for r in result["settings"]["regions"]]
            workbook(
                stage / "analysis.xlsx",
                {**tables, "Regions": result["settings"]["regions"]},
                regions=names,
            )
        stage.rename(out)
    print(
        dump(
            {
                "version": __version__,
                "output": str(out),
                "fixations": len(result["fixations"]),
                "quality": result["quality"],
            }
        )
    )


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        prog="gazekit", description="Analyze a single eye-tracking recording locally."
    )
    parser.add_argument("--version", action="version", version=__version__)
    commands = parser.add_subparsers(dest="command", required=True)
    for name, help_text in [
        ("demo", "Run the synthetic fixture"),
        ("analyze", "Read normalized JSON"),
        ("neon", "Read Neon and Face Mapper folders"),
    ]:
        cmd = commands.add_parser(name, help=help_text)
        if name == "analyze":
            cmd.add_argument("--input", type=Path, required=True)
        if name == "neon":
            cmd.add_argument("--raw", type=Path, required=True)
            cmd.add_argument("--mapper", type=Path, required=True)
        cmd.add_argument("--config", type=Path, help="JSON settings and custom regions")
        cmd.add_argument(
            "--out", type=Path, required=True, help="New directory, never overwritten"
        )
        cmd.add_argument(
            "--excel",
            action="store_true",
            help="Also write analysis.xlsx (Excel extra)",
        )
    args = parser.parse_args(argv)
    try:
        _export(args)
    except ModuleNotFoundError as e:
        print(
            f"Install the Excel extra with pip install '.[excel]' ({e})",
            file=sys.stderr,
        )
        return 2
    except (ValueError, TypeError, KeyError, OSError, csv.Error, OverflowError) as e:
        print(f"gazekit: {e}", file=sys.stderr)
        return 2
    return 0
