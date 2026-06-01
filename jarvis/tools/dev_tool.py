from __future__ import annotations

import os
import subprocess
from pathlib import Path

from jarvis.tools.git_util import find_git, run_git


def git_status(repo_path: str) -> str:
    path = Path(repo_path).expanduser().resolve()
    return run_git(["status", "-sb"], path)


def git_init(repo_path: str) -> str:
    path = Path(repo_path).expanduser().resolve()
    git = find_git()
    if not git:
        return "Git not installed. Get it from https://git-scm.com/download/win"
    if (path / ".git").exists():
        return f"Already a git repo: {path}"
    result = subprocess.run(
        [git, "-C", str(path), "init"],
        capture_output=True,
        text=True,
        timeout=30,
    )
    out = (result.stdout or "") + (result.stderr or "")
    return out.strip() or f"Initialized repo at {path}"


def open_in_cursor(path: str) -> str:
    target = Path(path).expanduser().resolve()
    cursor = os.getenv("CURSOR_CLI", "cursor")
    subprocess.Popen([cursor, str(target)], shell=True)
    return f"Opening {target} in Cursor."


def run_cursor_agent(prompt: str, project_path: str) -> str:
    """Optional: requires cursor-sdk and CURSOR_API_KEY."""
    try:
        from cursor_sdk import Agent, AgentOptions, LocalAgentOptions
    except ImportError:
        return (
            "Cursor SDK not installed. Run: pip install cursor-sdk "
            "and set CURSOR_API_KEY. Or use shell/git tools instead."
        )
    api_key = os.getenv("CURSOR_API_KEY")
    if not api_key:
        return "Set CURSOR_API_KEY to use cloud/local Cursor agents from Jarvis."
    result = Agent.prompt(
        prompt,
        AgentOptions(
            api_key=api_key,
            model="composer-2.5",
            local=LocalAgentOptions(cwd=str(Path(project_path).resolve())),
        ),
    )
    return str(getattr(result, "result", result))
