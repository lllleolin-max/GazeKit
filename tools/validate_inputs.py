"""Validate an adapter's JSON output with the interchange schemas and reference code."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from jsonschema import Draft202012Validator

from gazekit.analysis import configured
from gazekit.cli import _json

ROOT = Path(__file__).resolve().parents[1]


def validate(value: dict, kind: str):
    schema = json.loads(
        (ROOT / f"schemas/{kind}.schema.json").read_text(encoding="utf-8")
    )
    Draft202012Validator.check_schema(schema)
    validator = Draft202012Validator(schema)
    for issue in validator.iter_errors(value):
        location = "/".join(str(k) for k in issue.absolute_path) or "<root>"
        raise ValueError(
            f"{kind} at {location} failed {issue.validator}. See schemas/{kind}.schema.json"
        )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("recording", type=Path)
    parser.add_argument("--config", type=Path)
    args = parser.parse_args()
    try:
        data = _json(args.recording)
        config = _json(args.config) if args.config else {}
        validate(data, "recording")
        validate(config, "config")
        result = configured(data, config)
    except (ValueError, KeyError, TypeError, OSError, OverflowError) as error:
        parser.error(str(error))
    print(
        json.dumps(
            {"fixations": len(result["fixations"]), "quality": result["quality"]}
        )
    )


if __name__ == "__main__":
    main()
