"""Local checks for one proposed upstream contribution. Never commits or pushes."""

from __future__ import annotations

import argparse
import json
import re
import subprocess
from pathlib import Path

from discover import URL, git

UPSTREAM = "lllleolin-max/GazeKit"
ALLOWED_ORIGINS = {URL, URL.removesuffix(".git"), "git@github.com:" + UPSTREAM + ".git"}
ALLOWED_PATH = re.compile(
    r"(?:src/gazekit/[a-z][a-z0-9_]*\.py|tests/test_[a-z][a-z0-9_]*\.py"
    r"|components/[a-z][a-z0-9-]*/(?:README\.md|METHOD\.md|component\.yaml|example\.py)"
    r"|recipes/(?:index\.json|[a-z][a-z0-9_]*\.py)|catalog\.json)"
)
RISK = [
    (
        "local path",
        re.compile(
            r"(?i)(?:(?<![a-z0-9])[a-z]:[\\/]|/(?:Users|home|mnt|Volumes|private|tmp)/|\\\\[a-z0-9_-]+\\)"
        ),
    ),
    ("email", re.compile(r"[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}")),
    (
        "credential",
        re.compile(
            r"(?i)(?:github_pat_|gh[pousr]_[A-Za-z0-9]{20,}|sk-[A-Za-z0-9_-]{20,}|-----BEGIN [^-]*PRIVATE KEY|(?:password|secret|api[_-]?key|access[_-]?token)\s*[:=]\s*['\"][^'\"]{5})"
        ),
    ),
    (
        "record identifier",
        re.compile(r"(?i)\b[0-9a-f]{8}-(?:[0-9a-f]{4}-){3}[0-9a-f]{12}\b"),
    ),
    ("embedded payload", re.compile(r"[a-zA-Z0-9+/]{180,}={0,2}")),
]


def inspect_text(label, text):
    if "\x00" in text or len(text.encode("utf-8")) > 300_000:
        raise ValueError(f"Binary or oversized content in {label}")
    for name, pattern in RISK:
        if pattern.search(text):
            raise ValueError(f"Review potential {name} in {label}. Content withheld")


def check(repo: Path, title: str, body: Path):
    root = repo.resolve(strict=True)

    def run(*args):
        return git(*args, cwd=root)

    if Path(run("rev-parse", "--show-toplevel")).resolve() != root:
        raise ValueError("Use the root of the isolated contribution checkout")
    if (
        run("remote", "get-url", "--all", "origin") not in ALLOWED_ORIGINS
        or run("remote", "get-url", "--push", "--all", "origin") not in ALLOWED_ORIGINS
    ):
        raise ValueError("The isolated checkout must use the canonical GazeKit origin")
    branch = run("branch", "--show-current")
    if not re.fullmatch(r"contrib/[a-z][a-z0-9-]{2,62}", branch):
        raise ValueError("Use a neutral contrib/feature-name branch")
    base = run("rev-parse", "refs/remotes/origin/main")
    if run("rev-parse", "HEAD") != base:
        raise ValueError("Start from a fresh origin/main without local commits")
    if body.resolve(strict=True).is_relative_to(root):
        raise ValueError("Keep the PR body outside the checkout")
    if not title.strip() or not body.read_text(encoding="utf-8").strip():
        raise ValueError("A title and description are required")
    inspect_text("PR title", title)
    inspect_text("PR body", body.read_text(encoding="utf-8"))
    if run("diff", "--name-only") or run("ls-files", "--others", "--exclude-standard"):
        raise ValueError("Resolve unstaged or untracked work before review")
    raw = run("diff", "--cached", "--no-renames", "--name-status", "-z")
    if not raw:
        raise ValueError("No reusable change staged")
    tokens = raw.rstrip("\x00").split("\x00")
    files = []
    for status, path in zip(tokens[::2], tokens[1::2], strict=True):
        if status not in {"A", "M"} or not ALLOWED_PATH.fullmatch(path):
            raise ValueError(
                "Unexpected path or change type. Keep this candidate local for review"
            )
        if not run("ls-files", "--stage", "--", path).startswith("100644 "):
            raise ValueError("Expected a regular, non-executable text file")
        content = subprocess.check_output(["git", "show", ":" + path], cwd=root).decode(
            "utf-8"
        )
        inspect_text(path, content)
        files.append(path)
    run("diff", "--cached", "--check")
    return {
        "target": UPSTREAM,
        "base": base,
        "branch": branch,
        "files": files,
        "tree": run("write-tree"),
        "review_required": "Check the full diff, rights, tests, author and authorization. No data sent.",
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", required=True, type=Path)
    parser.add_argument("--title", required=True)
    parser.add_argument("--body", required=True, type=Path)
    args = parser.parse_args()
    try:
        print(json.dumps(check(args.repo, args.title, args.body), indent=2))
    except (ValueError, OSError, KeyError, subprocess.SubprocessError) as exc:
        parser.error(str(exc))
