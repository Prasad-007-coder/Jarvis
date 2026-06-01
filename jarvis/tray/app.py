from __future__ import annotations

import subprocess
import sys
import threading
import tkinter as tk
from tkinter import simpledialog

import pystray
from pystray import MenuItem as Item

from jarvis.config import ROOT
from jarvis.core.brain import JarvisBrain
from jarvis.core.email_summary import summarize_inbox
from jarvis.core.scheduler import JobRunner
from jarvis.platform.startup import (
    disable_startup,
    disable_wake_startup,
    enable_startup,
    enable_wake_startup,
    is_startup_enabled,
    is_wake_startup_enabled,
)
from jarvis.tools.notify_tool import notify_channels
from jarvis.tray.icon import make_icon


class TrayApp:
    def __init__(self) -> None:
        self.brain = JarvisBrain()
        self.jobs = JobRunner()
        self.jobs.start()
        self._busy = False
        self.icon: pystray.Icon | None = None

    def _set_title(self, title: str) -> None:
        if self.icon:
            self.icon.title = title

    def _run_async(self, fn, title: str = "Jarvis — working...") -> None:
        if self._busy:
            return

        def worker() -> None:
            self._busy = True
            self._set_title(title)
            try:
                fn()
            finally:
                self._busy = False
                self._set_title("Jarvis — ready")

        threading.Thread(target=worker, daemon=True).start()

    def _ask_prompt(self, icon: pystray.Icon, item: Item) -> None:
        root = tk.Tk()
        root.withdraw()
        root.attributes("-topmost", True)
        prompt = simpledialog.askstring("Jarvis", "What should I do?", parent=root)
        root.destroy()
        if not prompt:
            return

        def work() -> None:
            reply = self.brain.chat(prompt)
            notify_channels(f"Jarvis: {reply[:1500]}")

        self._run_async(work, "Jarvis — thinking...")

    def _summarize_email(self, icon: pystray.Icon, item: Item) -> None:
        def work() -> None:
            summary = summarize_inbox(limit=8)
            notify_channels(f"📬 Inbox summary\n\n{summary}")

        self._run_async(work, "Jarvis — reading email...")

    def _open_console(self, icon: pystray.Icon, item: Item) -> None:
        ps1 = ROOT / "run.ps1"
        subprocess.Popen(
            ["powershell", "-NoExit", "-File", str(ps1), "--mode", "both"],
            cwd=str(ROOT),
            creationflags=subprocess.CREATE_NEW_CONSOLE,
        )

    def _toggle_startup(self, icon: pystray.Icon, item: Item) -> None:
        if is_startup_enabled():
            disable_startup()
        else:
            enable_startup()

    def _startup_checked(self, item: Item) -> bool:
        return is_startup_enabled()

    def _toggle_wake_startup(self, icon: pystray.Icon, item: Item) -> None:
        if is_wake_startup_enabled():
            disable_wake_startup()
        else:
            enable_wake_startup()

    def _wake_startup_checked(self, item: Item) -> bool:
        return is_wake_startup_enabled()

    def _quit(self, icon: pystray.Icon, item: Item) -> None:
        self.jobs.scheduler.shutdown(wait=False)
        icon.stop()

    def run(self) -> None:
        menu = pystray.Menu(
            Item("Ask Jarvis...", self._ask_prompt, default=True),
            Item("Summarize inbox", self._summarize_email),
            Item("Open chat window", self._open_console),
            pystray.Menu.SEPARATOR,
            Item("Start tray at login", self._toggle_startup, checked=self._startup_checked),
            Item("Open when I say Jarvis", self._toggle_wake_startup, checked=self._wake_startup_checked),
            pystray.Menu.SEPARATOR,
            Item("Quit", self._quit),
        )
        self.icon = pystray.Icon("jarvis", make_icon(), "Jarvis — ready", menu)
        self.icon.run()


def run_tray() -> None:
    TrayApp().run()
