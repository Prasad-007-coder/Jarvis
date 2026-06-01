from __future__ import annotations

import os
import string
from pathlib import Path

import yaml
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]

# Always blocked in shell, even with JARVIS_FULL_ACCESS=true
CRITICAL_SHELL_BLOCKLIST = (
    "format c:",
    "format d:",
    "diskpart",
    "bcdedit /delete",
    "clear-disk",
    "remove-partition",
    "initialize-disk",
)


def _expand_env(value: str) -> str:
    if not isinstance(value, str):
        return value
    out = value
    for key, val in os.environ.items():
        out = out.replace(f"${{{key}}}", val)
    return out


def _walk_expand(obj):
    if isinstance(obj, dict):
        return {k: _walk_expand(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [_walk_expand(v) for v in obj]
    if isinstance(obj, str):
        return _expand_env(obj)
    return obj


def load_config() -> dict:
    load_dotenv(ROOT / ".env")
    with open(ROOT / "config.yaml", encoding="utf-8") as f:
        raw = yaml.safe_load(f)
    return _walk_expand(raw)


def full_access_enabled() -> bool:
    return os.getenv("JARVIS_FULL_ACCESS", "").strip().lower() in {"1", "true", "yes", "on"}


def always_listen_enabled() -> bool:
    return os.getenv("JARVIS_ALWAYS_LISTEN", "").strip().lower() in {"1", "true", "yes", "on"}


def _windows_drive_roots() -> list[Path]:
    drives: list[Path] = []
    for letter in string.ascii_uppercase:
        root = Path(f"{letter}:\\")
        if root.exists():
            drives.append(root.resolve())
    return drives or [Path.home().resolve()]


def allowed_paths() -> list[Path]:
    if full_access_enabled():
        return _windows_drive_roots()
    raw = os.getenv("JARVIS_ALLOWED_PATHS", str(Path.home()))
    return [Path(p.strip()).resolve() for p in raw.split(",") if p.strip()]


def shell_blocklist() -> list[str]:
    if full_access_enabled():
        return list(CRITICAL_SHELL_BLOCKLIST)
    default = (
        "format,Remove-Item -Recurse,del /f,rmdir /s,shutdown,taskkill /f"
    )
    raw = os.getenv("JARVIS_SHELL_BLOCKLIST", default)
    return [s.strip().lower() for s in raw.split(",") if s.strip()]


def shell_timeout_seconds() -> int:
    if full_access_enabled():
        return int(os.getenv("JARVIS_SHELL_TIMEOUT", "300"))
    return int(os.getenv("JARVIS_SHELL_TIMEOUT", "120"))
