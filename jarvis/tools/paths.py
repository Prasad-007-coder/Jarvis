from __future__ import annotations

from pathlib import Path

from jarvis.config import allowed_paths, full_access_enabled


def resolve_safe(path: str) -> Path:
    target = Path(path).expanduser().resolve()
    if full_access_enabled():
        return target
    for base in allowed_paths():
        try:
            target.relative_to(base)
            return target
        except ValueError:
            continue
    bases = ", ".join(str(b) for b in allowed_paths())
    raise PermissionError(f"Path not allowed: {path}. Allowed under: {bases}")
