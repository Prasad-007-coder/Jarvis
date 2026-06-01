from __future__ import annotations

import atexit
import os
from pathlib import Path

from jarvis.config import ROOT

RUN_LOCK = ROOT / ".jarvis.running"


def mark_session_running() -> None:
    RUN_LOCK.write_text(str(os.getpid()), encoding="utf-8")
    atexit.register(clear_session_running)


def clear_session_running() -> None:
    RUN_LOCK.unlink(missing_ok=True)
