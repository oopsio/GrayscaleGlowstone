"""Interactive helper script to stage files, commit, and push to origin/main."""

from __future__ import annotations

import shlex
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent


def run_git(*args: str) -> None:
    """Run a git command in the repository root and raise on failure."""
    subprocess.run(["git", *args], cwd=REPO_ROOT, check=True)


def parse_paths(raw: str) -> list[str]:
    """Split user input into file paths while preserving Windows backslashes and quoted spaces."""
    if not raw.strip():
        return ["."]
    return [token.strip("\"'") for token in shlex.split(raw, posix=False)]


def main() -> int:
    run_git("status", "-s")

    files_raw = input("Files to add (Enter for all '.'): ").strip()
    paths = parse_paths(files_raw)

    message = input("Commit message: ").strip()
    if not message:
        print("Commit message cannot be empty. Aborted.")
        return 1

    try:
        run_git("add", "--", *paths)
        run_git("commit", "-m", message)
        run_git("push", "-u", "origin", "main")
    except subprocess.CalledProcessError as exc:
        print(f"Git command failed with exit code {exc.returncode}.")
        return exc.returncode

    return 0


if __name__ == "__main__":
    sys.exit(main())
