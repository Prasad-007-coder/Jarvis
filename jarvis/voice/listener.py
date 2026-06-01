from __future__ import annotations

import os

import speech_recognition as sr

from jarvis.voice.availability import VoiceUnavailableError, pyaudio_available, voice_input_available
from jarvis.voice.listener_windows import listen_once_windows


class Listener:
    def __init__(self) -> None:
        if not voice_input_available():
            raise VoiceUnavailableError()
        self._use_windows = not pyaudio_available()
        self.recognizer = sr.Recognizer() if not self._use_windows else None
        raw_wake = os.getenv("JARVIS_WAKE_WORD", "jarvis").strip().lower()
        self.wake_word = "" if raw_wake in {"", "none", "off"} else raw_wake

    def listen_once(self, timeout: int = 8, phrase_limit: int = 12) -> str | None:
        if self._use_windows:
            return listen_once_windows(timeout=max(timeout, phrase_limit))
        assert self.recognizer is not None
        with sr.Microphone() as source:
            self.recognizer.adjust_for_ambient_noise(source, duration=0.4)
            try:
                audio = self.recognizer.listen(
                    source, timeout=timeout, phrase_time_limit=phrase_limit
                )
            except sr.WaitTimeoutError:
                return None
        try:
            return self.recognizer.recognize_google(audio)
        except sr.UnknownValueError:
            return None
        except sr.RequestError as e:
            return f"[speech error: {e}]"

    def wait_for_wake(self) -> str | None:
        backend = "Windows Speech" if self._use_windows else "microphone"
        if self.wake_word:
            print(f"Say '{self.wake_word}' then your command ({backend})...")
        else:
            print(f"Speak your command now ({backend})...")
        while True:
            text = self.listen_once(timeout=10)
            if not text:
                continue
            if not self.wake_word:
                return text.strip()
            lower = text.lower()
            if self.wake_word in lower:
                command = lower.split(self.wake_word, 1)[-1].strip(" ,.")
                if command:
                    return command
                print("I'm listening...")
                follow = self.listen_once(timeout=10)
                return follow
