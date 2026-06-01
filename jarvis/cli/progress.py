from __future__ import annotations

import sys
import threading
import time
from contextlib import contextmanager


@contextmanager
def thinking(message: str = "Jarvis thinking"):
    """Visible progress for Windows PowerShell (Rich Live often does not show)."""
    done = threading.Event()

    def spin() -> None:
        frames = "|/-\\"
        i = 0
        while not done.is_set():
            sys.stdout.write(f"\r{message} {frames[i % len(frames)]}  ")
            sys.stdout.flush()
            i += 1
            done.wait(0.15)

    print(f"\n{message}... (please wait, can take 30-90 sec on first reply)", flush=True)
    thread = threading.Thread(target=spin, daemon=True)
    thread.start()
    try:
        yield
    finally:
        done.set()
        thread.join(timeout=1)
        sys.stdout.write("\r" + " " * (len(message) + 40) + "\r")
        sys.stdout.flush()
