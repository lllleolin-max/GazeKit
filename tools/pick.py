"""Resolve the catalog and export a minimal, independently installable source tree."""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]


def resolve(catalog: dict, ids: list[str]) -> list[dict]:
    index = {c["id"]: c for c in catalog["components"]}
    result = {}
    visiting = set()

    def visit(key):
        if key in result:
            return
        if key not in index:
            raise ValueError(f"Unknown component {key}. Run with --list")
        if key in visiting:
            raise ValueError(f"Dependency cycle through {key}")
        visiting.add(key)
        for name in index[key]["requires"]:
            visit(name)
        visiting.remove(key)
        result[key] = index[key]

    for key in ids:
        visit(key)
    return list(result.values())


def export(catalog: dict, ids: list[str], out: Path) -> dict:
    selected = resolve(catalog, ids)
    if not selected:
        raise ValueError("Choose one or more component IDs")
    if out.exists() or out.is_symlink():
        raise FileExistsError(f"Destination already exists: {out}")
    packages = sorted({p for c in selected for p in c["packages"]})
    files = ["LICENSE", "NOTICE", "src/gazekit/__init__.py"]
    for item in selected:
        files.extend(
            item[k]
            for k in ("source", "manifest", "readme", "method", "example", "test")
        )
    version = catalog["version"]
    available = {c["id"] for c in selected}
    recipes = [r for r in catalog["recipes"] if set(r["requires"]) <= available]
    files.extend(r["source"] for r in recipes)
    bundle = {
        "schema_version": catalog["schema_version"],
        "version": version,
        "requested": ids,
        "components": selected,
        "recipes": recipes,
        "packages": packages,
        "sha256": {},
    }
    out.parent.mkdir(exist_ok=True, parents=True)
    with TemporaryDirectory(dir=out.parent) as tmp:
        dest = Path(tmp) / "selection"
        dest.mkdir()
        # The Windows runner can expose TEMP as a DOS short name and macOS
        # may expose it via a symlink. Compare both sides in canonical form.
        dest = dest.resolve(strict=True)
        for name in files:
            source = (ROOT / name).resolve()
            target = (dest / name).resolve()
            if not source.is_relative_to(ROOT) or not target.is_relative_to(dest):
                raise ValueError("Catalog path outside the project")
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, target)
            bundle["sha256"][name] = hashlib.sha256(target.read_bytes()).hexdigest()
        (dest / "catalog.json").write_text(
            json.dumps(bundle, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
        )
        (dest / "pyproject.toml").write_text(
            f'''[build-system]
requires = ["setuptools>=77"]
build-backend = "setuptools.build_meta"

[project]
name = "gazekit-selection"
version = "{version}"
requires-python = ">=3.10"
license = "MIT"
license-files = ["LICENSE", "NOTICE"]
dependencies = {json.dumps(packages)}

[tool.setuptools.packages.find]
where = ["src"]
''',
            encoding="utf-8",
        )
        links = "\n".join(f"- [{c['id']}]({c['readme']})" for c in selected)
        examples = "\n".join(
            [f"python {c['example']}" for c in selected]
            + [f"python {r['source']}" for r in recipes]
        )
        guide = f"""# GazeKit {version} selection

Source from [GazeKit](https://github.com/lllleolin-max/GazeKit). This tree includes the complete dependency set for the requested modules.

{links}

Use Python 3.10+ in a fresh environment. The full toolkit and selections share the gazekit import name. Install only one in the same environment.

    python -m pip install .
    python -m unittest discover -s tests -v

Run the component examples from this directory.

{chr(10).join("    " + line for line in examples.splitlines())}

See catalog.json for dependency edges, package requirements and source hashes. Read each METHOD.md before adapting the calculations. Preserve LICENSE and NOTICE when redistributing. Only commit synthetic examples.
"""
        (dest / "README.md").write_text(guide, encoding="utf-8")
        (dest / "AGENTS.md").write_text(guide, encoding="utf-8")
        dest.rename(out)
    return bundle


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ids", nargs="*")
    parser.add_argument(
        "--list", action="store_true", help="List component IDs and capabilities"
    )
    parser.add_argument(
        "--out", type=Path, help="Export to a new folder. Omit for a dry run"
    )
    args = parser.parse_args()
    catalog = json.loads((ROOT / "catalog.json").read_text(encoding="utf-8"))
    if args.list:
        for c in catalog["components"]:
            print(f"{c['id']:23} {c['description']}")
        return
    if not args.ids:
        parser.error("Provide component IDs or --list")
    try:
        components = resolve(catalog, args.ids)
        if args.out:
            export(catalog, args.ids, args.out.absolute())
        print(
            json.dumps(
                {
                    "components": [c["id"] for c in components],
                    "packages": sorted({p for c in components for p in c["packages"]}),
                    "out": str(args.out) if args.out else None,
                },
                ensure_ascii=False,
            )
        )
    except (ValueError, OSError) as e:
        parser.error(str(e))


if __name__ == "__main__":
    main()
