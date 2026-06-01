from __future__ import annotations

import atexit
import os
import subprocess
import sys
import time
from pathlib import Path

from jarvis.config import ROOT
from jarvis.voice.listener_windows import listen_once_windows, windows_speech_available

WAKE_LOCK = ROOT / ".jarvis-wake.lock"
RUN_LOCK = ROOT / ".jarvis.running"
COOLDOWN_SEC = 25


def _launch_wake_word() -> str:
    raw = os.getenv("JARVIS_LAUNCH_WAKE_WORD", os.getenv("JARVIS_WAKE_WORD", "jarvis"))
    w = raw.strip().lower()
    return w if w and w not in {"none", "off"} else "jarvis"


def _pid_alive(pid: int) -> bool:
    if pid <= 0:
        return False
    try:
        os.kill(pid, 0)
    except OSError:
        return False
    return True


def jarvis_session_running() -> bool:
    if not RUN_LOCK.exists():
        return False
    try:
        pid = int(RUN_LOCK.read_text().strip())
    except ValueError:
        return False
    return _pid_alive(pid)


def mark_wake_daemon(pid: int | None = None) -> None:
    WAKE_LOCK.write_text(str(pid or os.getpid()), encoding="utf-8")


def clear_wake_daemon() -> None:
    WAKE_LOCK.unlink(missing_ok=True)


def wake_daemon_running() -> bool:
    if not WAKE_LOCK.exists():
        return False
    try:
        pid = int(WAKE_LOCK.read_text().strip())
    except ValueError:
        return False
    return _pid_alive(pid)


def launch_jarvis_voice_window() -> None:
    run_ps1 = ROOT / "run.ps1"
    subprocess.Popen(
        [
            "powershell",
            "-NoExit",
            "-ExecutionPolicy",
            "Bypass",
            "-File",
            str(run_ps1),
            "--mode",
            "voice",
        ],
        cwd=str(ROOT),
        creationflags=subprocess.CREATE_NEW_CONSOLE,
    )


def launch_jarvis_tray() -> None:
    pyw = ROOT / ".venv" / "Scripts" / "pythonw.exe"
    if not pyw.exists():
        pyw = Path(sys.executable)
    subprocess.Popen(
        [str(pyw), "-m", "jarvis.main", "--tray"],
        cwd=str(ROOT),
        creationflags=subprocess.CREATE_NO_WINDOW if hasattr(subprocess, "CREATE_NO_WINDOW") else 0,
    )


def _heard_wake_word(text: str, wake: str) -> bool:
    lower = text.lower()
    return wake in lower or lower.strip() == wake


def run_wake_daemon() -> None:
    if not windows_speech_available():
        print("Windows Speech not available. Enable in Settings > Speech.")
        sys.exit(1)

    if wake_daemon_running() and WAKE_LOCK.exists():
        try:
            existing = int(WAKE_LOCK.read_text().strip())
            if existing != os.getpid() and _pid_alive(existing):
                print("Wake listener already running.")
                return
        except ValueError:
            pass

    mark_wake_daemon()
    atexit.register(clear_wake_daemon)

    wake = _launch_wake_word()
    listen_timeout = int(os.getenv("JARVIS_WAKE_LISTEN_SEC", "6"))
    last_launch = 0.0

    print(f"Jarvis wake listener on. Say '{wake}' to open Jarvis. (Ctrl+C to stop)")

    # Start tray in background so icon is always available
    if os.getenv("JARVIS_WAKE_START_TRAY", "true").lower() in {"1", "true", "yes"}:
        if not jarvis_session_running():
            launch_jarvis_tray()
            time.sleep(2)

    while True:
        try:
            text = listen_once_windows(timeout=listen_timeout)
        except KeyboardInterrupt:
            break
        if not text:
            continue
        if not _heard_wake_word(text, wake):
            continue
        now = time.time()
        if now - last_launch < COOLDOWN_SEC:
            continue
        last_launch = now
        launch_jarvis_voice_window()
        if not jarvis_session_running():
            launch_jarvis_tray()
