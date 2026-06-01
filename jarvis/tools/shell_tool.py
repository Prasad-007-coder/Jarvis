from __future__ import annotations

import subprocess

from jarvis.config import shell_blocklist, shell_timeout_seconds


def run_shell(command: str, cwd: str | None = None) -> str:
    lowered = command.lower()
    for blocked in shell_blocklist():
        if blocked and blocked in lowered:
            return f"Blocked: command matches safety pattern '{blocked}'."
    timeout = shell_timeout_seconds()
    try:
        result = subprocess.run(
            ["powershell", "-NoProfile", "-Command", command],
            capture_output=True,
            text=True,
            timeout=timeout,
            cwd=cwd,
        )
    except subprocess.TimeoutExpired:
        return f"Command timed out after {timeout} seconds."
    out = (result.stdout or "") + (result.stderr or "")
    if not out.strip():
        out = f"(exit code {result.returncode}, no output)"
    if len(out) > 12000:
        out = out[:12000] + "\n... (output truncated)"
    return out
