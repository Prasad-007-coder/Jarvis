from __future__ import annotations

import shutil
from pathlib import Path

from jarvis.tools.paths import resolve_safe


def list_directory(path: str, pattern: str = "*") -> str:
    root = resolve_safe(path)
    if not root.is_dir():
        return f"Not a directory: {root}"
    entries = sorted(root.glob(pattern))[:200]
    lines = [f"{'[DIR]' if p.is_dir() else '[FILE]'} {p.name}" for p in entries]
    return "\n".join(lines) or "(empty)"


def search_files(root: str, query: str, limit: int = 50) -> str:
    base = resolve_safe(root)
    hits: list[str] = []
    q = query.lower()
    for p in base.rglob("*"):
        if q in p.name.lower():
            hits.append(str(p))
            if len(hits) >= limit:
                break
    return "\n".join(hits) or "No matches."


def read_file(path: str, max_chars: int = 8000) -> str:
    target = resolve_safe(path)
    text = target.read_text(encoding="utf-8", errors="replace")
    if len(text) > max_chars:
        return text[:max_chars] + f"\n... (truncated, {len(text)} chars total)"
    return text


def write_file(path: str, content: str) -> str:
    target = resolve_safe(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content, encoding="utf-8")
    return f"Wrote {len(content)} chars to {target}"


def move_path(source: str, destination: str) -> str:
    src = resolve_safe(source)
    dst = resolve_safe(destination)
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.move(str(src), str(dst))
    return f"Moved {src} -> {dst}"


def organize_downloads(downloads_dir: str | None = None) -> str:
    root = resolve_safe(downloads_dir or str(Path.home() / "Downloads"))
    if not root.is_dir():
        return f"Downloads folder missing: {root}"
    moved = 0
    for item in root.iterdir():
        if not item.is_file():
            continue
        ext = item.suffix.lower().lstrip(".") or "other"
        bucket = {
            "pdf": "Documents",
            "doc": "Documents",
            "docx": "Documents",
            "txt": "Documents",
            "jpg": "Images",
            "jpeg": "Images",
            "png": "Images",
            "gif": "Images",
            "mp4": "Video",
            "mkv": "Video",
            "zip": "Archives",
            "rar": "Archives",
            "7z": "Archives",
            "exe": "Installers",
            "msi": "Installers",
        }.get(ext, "Other")
        dest_dir = root / bucket
        dest_dir.mkdir(exist_ok=True)
        shutil.move(str(item), str(dest_dir / item.name))
        moved += 1
    return f"Organized {moved} files in {root}"
