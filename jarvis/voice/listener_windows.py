from __future__ import annotations

import os
import subprocess
from pathlib import Path

from jarvis.config import ROOT


def windows_speech_available() -> bool:
    try:
        ps = """
Add-Type -AssemblyName System.Speech
"""
        r = subprocess.run(
            ["powershell", "-NoProfile", "-Command", ps],
            capture_output=True,
            timeout=10,
        )
        return r.returncode == 0
    except Exception:
        return False


def listen_once_windows(timeout: int = 10) -> str | None:
    script = ROOT / "scripts" / "listen-once.ps1"
    if not script.exists():
        return None
    try:
        result = subprocess.run(
            [
                "powershell",
                "-NoProfile",
                "-ExecutionPolicy",
                "Bypass",
                "-File",
                str(script),
                "-TimeoutSeconds",
                str(timeout),
            ],
            capture_output=True,
            text=True,
            timeout=timeout + 15,
            cwd=str(ROOT),
        )
    except subprocess.TimeoutExpired:
        return None
    if result.returncode != 0 and not result.stdout.strip():
        return None
    lines = [
        ln.strip()
        for ln in (result.stdout or "").splitlines()
        if ln.strip() and ln.strip().lower() != "listening..."
    ]
    return " ".join(lines) if lines else None
