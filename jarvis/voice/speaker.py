from __future__ import annotations

import os

import pyttsx3


class Speaker:
    def __init__(self) -> None:
        self.engine = pyttsx3.init()
        rate = int(os.getenv("JARVIS_VOICE_RATE", "180"))
        self.engine.setProperty("rate", rate)

    def say(self, text: str) -> None:
        clean = text.replace("*", "").strip()
        if not clean:
            return
        self.engine.say(clean[:500])
        self.engine.runAndWait()
