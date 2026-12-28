"""Test each exported selection outside the repository with no full-package fallback."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

from pick import ROOT, export

catalog = json.loads((ROOT / "catalog.json").read_text(encoding="utf-8"))


def check(ids):
    with tempfile.TemporaryDirectory() as tmp:
        dest = Path(tmp) / "minimal project"
        subset = export(catalog, ids, dest)
        # Isolated mode ignores PYTHONPATH. An explicit package with __init__.py
        # prevents imports from falling through to a global gazekit installation.
        code = """import sys,runpy,unittest
from pathlib import Path
sys.path.insert(0,str(Path("src").resolve()))
import gazekit
assert Path(gazekit.__file__).resolve().is_relative_to(Path("src").resolve())
for path in sys.argv[1:]:
    runpy.run_path(path,run_name="__main__")
result=unittest.TextTestRunner(verbosity=0).run(unittest.defaultTestLoader.discover("tests"))
sys.exit(not result.wasSuccessful() or result.testsRun==0)
"""
        print("Checking", ids, flush=True)
        subprocess.run(
            [
                sys.executable,
                "-I",
                "-c",
                code,
                *[c["example"] for c in subset["components"]],
                *[r["source"] for r in subset["recipes"]],
            ],
            cwd=dest,
            check=True,
        )


if __name__ == "__main__":
    for c in catalog["components"]:
        check([c["id"]])
    check(["aoi-membership", "time-alignment", "fixation-voting"])
