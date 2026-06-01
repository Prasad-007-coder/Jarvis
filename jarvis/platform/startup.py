from __future__ import annotations

import os
import sys
from pathlib import Path

from jarvis.config import ROOT

STARTUP_NAME = "Jarvis.lnk"
VBS_TRAY = "jarvis-tray.vbs"
VBS_WAKE = "jarvis-wake.vbs"


def _startup_folder() -> Path:
    appdata = os.environ.get("APPDATA", "")
    return Path(appdata) / "Microsoft" / "Windows" / "Start Menu" / "Programs" / "Startup"


def _pythonw() -> Path:
    if hasattr(sys, "base_prefix"):
        candidate = Path(sys.executable).parent / "pythonw.exe"
        if candidate.exists():
            return candidate
    venv = ROOT / ".venv" / "Scripts" / "pythonw.exe"
    if venv.exists():
        return venv
    return Path(sys.executable)


def _write_vbs(name: str, args: str) -> Path:
    folder = _startup_folder()
    folder.mkdir(parents=True, exist_ok=True)
    pyw = _pythonw()
    vbs_content = f'''Set sh = CreateObject("WScript.Shell")
sh.Run """{pyw}"" -m jarvis.main {args}", 0, False
'''
    dest = folder / name
    dest.write_text(vbs_content, encoding="utf-8")
    scripts_dest = ROOT / "scripts" / name
    scripts_dest.parent.mkdir(exist_ok=True)
    scripts_dest.write_text(vbs_content, encoding="utf-8")
    return dest


def is_startup_enabled() -> bool:
    folder = _startup_folder()
    return any((folder / n).exists() for n in (VBS_TRAY, VBS_WAKE, STARTUP_NAME))


def is_wake_startup_enabled() -> bool:
    return (_startup_folder() / VBS_WAKE).exists()


def enable_startup() -> str:
    dest = _write_vbs(VBS_TRAY, "--tray")
    return f"Jarvis tray will start at login via {dest}"


def enable_wake_startup() -> str:
    dest = _write_vbs(VBS_WAKE, "--wake")
    return f"Jarvis wake listener will start at login via {dest}"


def disable_startup() -> str:
    folder = _startup_folder()
    removed = []
    for name in (VBS_TRAY, STARTUP_NAME, "jarvis-tray.bat"):
        path = folder / name
        if path.exists():
            path.unlink()
            removed.append(name)
    if removed:
        return f"Removed startup entries: {', '.join(removed)}"
    return "Tray startup was not enabled."


def disable_wake_startup() -> str:
    path = _startup_folder() / VBS_WAKE
    if path.exists():
        path.unlink()
        return f"Removed {path}"
    return "Wake startup was not enabled."
