"""Show the actual GazeKit catalog at one commit, without sending study content."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
import tempfile
from pathlib import Path

URL = "https://github.com/lllleolin-max/GazeKit.git"


def git(*args, cwd=None):
    return subprocess.run(
        ["git", *args],
        cwd=cwd,
        text=True,
        capture_output=True,
        check=True,
        timeout=120,
        env={**os.environ, "GIT_TERMINAL_PROMPT": "0", "GIT_OPTIONAL_LOCKS": "0"},
        encoding="utf-8",
        errors="replace",
    ).stdout.strip()


def fingerprint(root: Path):
    """Identify the catalog, selector and Python modules even for an unpacked ZIP."""
    digest = hashlib.sha256()
    for file in [
        root / "catalog.json",
        root / "tools/pick.py",
        *sorted((root / "src/gazekit").glob("*.py")),
    ]:
        if not file.resolve(strict=True).is_relative_to(root):
            raise ValueError("Unexpected file outside the GazeKit snapshot")
        digest.update(file.relative_to(root).as_posix().encode("utf-8") + b"\0")
        digest.update(hashlib.sha256(file.read_bytes()).digest())
    return digest.hexdigest()


def load_checkout(repo: Path):
    root = repo.resolve(strict=True)
    if not all(
        (root / name).is_file()
        for name in ("catalog.json", "tools/pick.py", "src/gazekit/__init__.py")
    ):
        raise ValueError(
            "Supply a full GazeKit checkout or unpacked source ZIP, not a component selection or the skill folder"
        )
    index = json.loads((root / "catalog.json").read_text(encoding="utf-8"))
    if (
        index.get("schema_version") != 1
        or "requested" in index
        or not (root / "tools/pick.py").is_file()
    ):
        raise ValueError("Expected a complete GazeKit catalog and selector")
    revision = None
    if (root / ".git").exists():
        if Path(git("rev-parse", "--show-toplevel", cwd=root)).resolve() != root:
            raise ValueError("Use the top-level GazeKit directory")
        revision = git("rev-parse", "HEAD", cwd=root)
        if git("status", "--porcelain", "--untracked-files=normal", cwd=root):
            raise ValueError(
                "Use a clean checkout so the recorded commit identifies the code"
            )
    return root, revision, index


def discover(repo: Path | None = None, out: Path | None = None):
    if repo is None:
        repo = out or (Path(tempfile.mkdtemp(prefix="gazekit-")) / "GazeKit")
        if repo.exists() or repo.is_symlink():
            raise FileExistsError(
                "Choose a fresh directory. Use --repo for an existing clean checkout"
            )
        git(
            "clone",
            "--quiet",
            "--depth",
            "1",
            "--single-branch",
            "--no-tags",
            "--branch",
            "main",
            URL,
            str(repo.absolute()),
        )
    root, revision, index = load_checkout(repo)
    return {
        "checkout": str(root),
        "commit": revision,
        "code_sha256": fingerprint(root),
        "version": index["version"],
        "catalog": str(root / "catalog.json"),
        "components": [
            {k: c[k] for k in ("id", "description", "requires", "packages", "method")}
            for c in index["components"]
        ],
        "recipes": index["recipes"],
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    paths = parser.add_mutually_exclusive_group()
    paths.add_argument(
        "--repo",
        type=Path,
        help="Read a clean full checkout or extracted source ZIP offline",
    )
    paths.add_argument(
        "--out",
        type=Path,
        help="Clone public main to a new folder, default a temporary checkout",
    )
    args = parser.parse_args()
    try:
        info = discover(args.repo, args.out)
    except (OSError, ValueError, KeyError, subprocess.SubprocessError) as exc:
        parser.error(
            f"Discovery failed ({exc}). Use a clean local copy with --repo if offline."
        )
    print(json.dumps(info, ensure_ascii=True, indent=2))
