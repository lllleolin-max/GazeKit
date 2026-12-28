"""Build one native, self-contained CLI, then unpack and verify the shipped ZIP."""

from __future__ import annotations

import importlib.metadata as metadata
import json
import os
import platform
import runpy
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[1]
VERSION = runpy.run_path(str(ROOT / "src/gazekit/__init__.py"))["__version__"]
SYSTEM = {"Windows": "Windows", "Darwin": "macOS"}[platform.system()]
MACHINE = platform.machine()
EXE = "gazekit.exe" if SYSTEM == "Windows" else "gazekit"


def verify(archive: Path):
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp) / "fresh extract"
        with zipfile.ZipFile(archive) as bundle:
            bundle.extractall(folder)
        exe = folder / EXE
        if SYSTEM == "macOS":
            exe.chmod(0o755)
        assert subprocess.check_output([exe, "--version"], text=True).strip() == VERSION
        output = folder / "results"
        subprocess.run(
            [exe, "demo", "--out", output, "--excel"], cwd=folder, check=True
        )
        results = json.loads((output / "result.json").read_text(encoding="utf-8"))
        assert (
            json.loads((output / "config.json").read_text(encoding="utf-8"))[
                "threshold"
            ]
            == 0.5
        )
        assert results["settings"]["version"] == VERSION
        assert len(results["fixations"]) == 6
        assert [r["duration_ms"] for r in results["summary"]] == [
            180,
            60,
            60,
            120,
            120,
            60,
        ]
        assert (
            len((output / "samples.jsonl").read_text(encoding="utf-8").splitlines())
            == 15
        )
        for table in ("summary", "fixations", "eye_sizes"):
            assert (output / (table + ".csv")).stat().st_size > 0
        with zipfile.ZipFile(output / "analysis.xlsx") as xlsx:
            sheet = ElementTree.fromstring(xlsx.read("xl/worksheets/sheet1.xml"))
            assert len(sheet.findall(".//{*}row")) == 7
            assert "1800000000000000001" in "".join(sheet.itertext())
        subprocess.run(
            [
                exe,
                "analyze",
                "--input",
                "synthetic.json",
                "--config",
                "custom.json",
                "--out",
                "custom-results",
            ],
            cwd=folder,
            check=True,
        )
        custom = json.loads(
            (folder / "custom-results/result.json").read_text(encoding="utf-8")
        )
        assert "inner" in custom["fixations"][0]
        print(
            f"Verified {VERSION} on {platform.platform()} / {MACHINE}, Python {platform.python_version()}",
            flush=True,
        )


def licenses(folder: Path):
    for key in ("PyInstaller", "XlsxWriter"):
        dist = metadata.distribution(key)
        license_file = next(
            p
            for p in dist.files
            if p.name.lower() in {"license.txt", "license", "copying.txt", "copying"}
        )
        shutil.copyfile(dist.locate_file(license_file), folder / (key + "-LICENSE.txt"))
    for path in (
        Path(sys.base_prefix) / "LICENSE.txt",
        Path(os.__file__).parent / "LICENSE.txt",
        Path(sys.base_prefix) / "LICENSE",
    ):
        if path.is_file():
            shutil.copyfile(path, folder / "Python-LICENSE.txt")
            break
    else:
        raise FileNotFoundError("Missing Python license")


def build():
    sha = subprocess.check_output(
        ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True
    ).strip()
    output = ROOT / "dist"
    output.mkdir(exist_ok=True)
    archive = output / f"GazeKit-{VERSION}-{SYSTEM}-{MACHINE}.zip"
    with tempfile.TemporaryDirectory() as tmp:
        temp = Path(tmp)
        dest = temp / "bundle"
        subprocess.run(
            [
                sys.executable,
                "-m",
                "PyInstaller",
                "--onefile",
                "--noconfirm",
                "--clean",
                "--noupx",
                "--name",
                "gazekit",
                "--paths",
                str(ROOT / "src"),
                "--specpath",
                str(temp),
                "--distpath",
                str(dest),
                "--workpath",
                str(temp / "build"),
                "--exclude-module",
                "PIL",
                "--exclude-module",
                "av",
                "--exclude-module",
                "numpy",
                str(ROOT / "src/gazekit/__main__.py"),
            ],
            check=True,
            cwd=temp,
        )
        for name in (
            "LICENSE",
            "NOTICE",
            "docs/CLI.md",
            "examples/synthetic.json",
            "examples/custom.json",
        ):
            shutil.copyfile(ROOT / name, dest / Path(name).name)
        licenses(dest)
        info = {
            "version": VERSION,
            "commit": sha,
            "platform": platform.platform(),
            "architecture": MACHINE,
            "python": platform.python_version(),
            "pyinstaller": metadata.version("PyInstaller"),
            "xlsxwriter": metadata.version("XlsxWriter"),
        }
        (dest / "build.json").write_text(
            json.dumps(info, indent=2) + "\n", encoding="utf-8"
        )
        with zipfile.ZipFile(archive, "w", compression=zipfile.ZIP_DEFLATED) as target:
            for file in sorted(dest.iterdir()):
                target.write(file, file.name)
    verify(archive)
    return archive


if __name__ == "__main__":
    print(build())
