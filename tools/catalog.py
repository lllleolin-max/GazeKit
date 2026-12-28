"""Compile agent metadata and verify that dependencies match Python imports."""

from __future__ import annotations

import argparse
import ast
import json
import runpy

import yaml
from pick import ROOT, resolve


def build() -> dict:
    version = runpy.run_path(str(ROOT / "src/gazekit/__init__.py"))["__version__"]
    components = []
    for path in sorted((ROOT / "components").glob("*/component.yaml")):
        item = yaml.safe_load(path.read_text(encoding="utf-8"))
        key = path.parent.name
        if item["id"] != key or item["version"] != version:
            raise ValueError(f"Folder or version mismatch in {key}")
        for field in (
            "entrypoints",
            "inputs",
            "outputs",
            "use_when",
            "limitations",
            "packages",
            "requires",
        ):
            if not isinstance(item[field], list) or (
                not item[field] and field not in ("requires", "packages")
            ):
                raise ValueError(f"{key}: invalid {field}")
        module = key.replace("-", "_")
        item.update(
            module=f"gazekit.{module}",
            source=f"src/gazekit/{module}.py",
            test=f"tests/test_{module}.py",
            manifest=f"components/{key}/component.yaml",
            example=f"components/{key}/example.py",
            readme=f"components/{key}/README.md",
            method=f"components/{key}/METHOD.md",
        )
        for field in ("source", "test", "example", "readme", "method"):
            if not (ROOT / item[field]).is_file():
                raise ValueError(f"Missing {item[field]}")
        nodes = ast.parse((ROOT / item["source"]).read_text(encoding="utf-8"))
        dependencies = {
            n.module.replace("_", "-")
            for n in ast.walk(nodes)
            if isinstance(n, ast.ImportFrom) and n.level == 1 and n.module
        }
        if dependencies != set(item["requires"]):
            raise ValueError(f"{key}: expected imports {dependencies}")
        symbols = {
            n.name for n in nodes.body if isinstance(n, (ast.FunctionDef, ast.ClassDef))
        }
        if set(item["entrypoints"]) - symbols:
            raise ValueError(f"{key}: unknown entry point")
        components.append(item)
    result = {
        "schema_version": 1,
        "version": version,
        "python": ">=3.10",
        "schemas": {
            "recording": "schemas/recording.schema.json",
            "config": "schemas/config.schema.json",
        },
        "components": components,
        "recipes": json.loads(
            (ROOT / "recipes/index.json").read_text(encoding="utf-8")
        ),
    }
    resolve(result, [c["id"] for c in components])
    for recipe in result["recipes"]:
        resolve(result, recipe["requires"])
        if not (ROOT / recipe["source"]).is_file():
            raise ValueError(f"Missing recipe {recipe['id']}")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    encoded = json.dumps(build(), ensure_ascii=False, indent=2) + "\n"
    path = ROOT / "catalog.json"
    if args.check:
        if encoded != path.read_text(encoding="utf-8"):
            raise SystemExit("Stale catalog. Run python tools/catalog.py")
    else:
        path.write_text(encoded, encoding="utf-8", newline="\n")
