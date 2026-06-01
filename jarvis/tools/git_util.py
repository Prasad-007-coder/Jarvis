from __future__ import annotations

import os
import shutil
import subprocess
from pathlib import Path


def find_git() -> str | None:
    found = shutil.which("git")
    if found:
        return found
    candidates = [
        Path(os.environ.get("ProgramFiles", "")) / "Git" / "cmd" / "git.exe",
        Path(os.environ.get("ProgramFiles(x86)", "")) / "Git" / "cmd" / "git.exe",
        Path(os.environ.get("LocalAppData", "")) / "Programs" / "Git" / "cmd" / "git.exe",
    ]
    for path in candidates:
        if path.exists():
            return str(path)
    return None


def run_git(args: list[str], cwd: Path) -> str:
    git = find_git()
    if not git:
        return (
            "Git is not installed or not on PATH. "
            "Install from https://git-scm.com/download/win then restart PowerShell."
        )
    if not (cwd / ".git").exists():
        return (
            f"No git repository at {cwd}. "
            f'Run: git -C "{cwd}" init'
        )
    result = subprocess.run(
        [git, "-C", str(cwd), *args],
        capture_output=True,
        text=True,
        timeout=60,
    )
    out = (result.stdout or "") + (result.stderr or "")
    return out.strip() or f"(exit code {result.returncode})"
