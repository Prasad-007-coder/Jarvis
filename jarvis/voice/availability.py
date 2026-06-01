from __future__ import annotations

VOICE_INSTALL_HINT = """
Voice via PyAudio is not available on Python 3.14+ on Windows.

Jarvis will use Windows built-in speech instead (no extra install).

If Windows speech fails, enable it in Settings:
  Settings > Time & language > Speech

Commands must be typed at the green You: prompt while Jarvis is running,
not in PowerShell after Jarvis exits.
""".strip()


def pyaudio_available() -> bool:
    try:
        import pyaudio  # noqa: F401

        return True
    except ImportError:
        return False


def voice_input_available() -> bool:
    if pyaudio_available():
        return True
    from jarvis.voice.listener_windows import windows_speech_available

    return windows_speech_available()


class VoiceUnavailableError(RuntimeError):
    pass
