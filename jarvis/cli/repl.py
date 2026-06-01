from __future__ import annotations

from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel

from jarvis.cli.progress import thinking
from jarvis.config import always_listen_enabled, full_access_enabled
from jarvis.core.brain import JarvisBrain
from jarvis.core.fast_commands import try_fast_command
from jarvis.core.scheduler import JobRunner
from jarvis.voice.availability import VOICE_INSTALL_HINT, VoiceUnavailableError, voice_input_available
from jarvis.voice.listener import Listener
from jarvis.voice.speaker import Speaker

console = Console()


def run_text_mode(brain: JarvisBrain, jobs: JobRunner | None = None, hybrid: bool = False) -> None:
    hint = "Type commands HERE at You: (not in PowerShell after Jarvis exits)."
    hint += " Commands: exit, reset"
    if hybrid and voice_input_available():
        if always_listen_enabled():
            hint += " | [bold]voice always on[/] (speak after each reply; type text: to keyboard)"
        else:
            hint += ", voice (type this for microphone)"
    elif hybrid:
        hint += ". Voice unavailable on this PC"
    mode = "[bold red]FULL ACCESS[/] - all drives, relaxed shell" if full_access_enabled() else "restricted paths"
    console.print(Panel.fit(f"[bold cyan]Jarvis[/] - text mode ({mode}). {hint}"))
    listener = None
    speaker = Speaker() if hybrid else None
    while True:
        user = ""
        if hybrid and always_listen_enabled() and voice_input_available():
            try:
                if listener is None:
                    listener = Listener()
                console.print("[cyan]Listening... speak now (or type text: then Enter for keyboard)[/]")
                heard = listener.wait_for_wake()
                if heard and not heard.startswith("[speech error"):
                    user = heard
            except (VoiceUnavailableError, Exception) as e:
                console.print(f"[yellow]Voice listen failed:[/] {e}")
        if not user:
            try:
                user = console.input("[bold green]You:[/] ").strip()
            except (EOFError, KeyboardInterrupt):
                break
        if not user:
            continue
        if user.lower() == "text:":
            try:
                user = console.input("[bold green]You (typed):[/] ").strip()
            except (EOFError, KeyboardInterrupt):
                break
            if not user:
                continue
        if user.lower() in {"exit", "quit"}:
            break
        if user.lower() == "reset":
            brain.reset()
            console.print("[dim]Memory cleared.[/]")
            continue
        if user.lower() == "voice" and hybrid:
            if not voice_input_available():
                console.print("[yellow]Voice not available on this PC.[/]")
                console.print(VOICE_INSTALL_HINT)
                continue
            try:
                if listener is None:
                    listener = Listener()
                command = listener.wait_for_wake()
            except VoiceUnavailableError:
                console.print("[yellow]Voice not available.[/]")
                console.print(VOICE_INSTALL_HINT)
                continue
            except Exception as e:
                console.print(f"[red]Voice error:[/] {e}")
                continue
            if command and not command.startswith("[speech error"):
                user = command
            else:
                continue
        elif user.lower() == "reload jobs" and jobs:
            jobs.reload()
            console.print("[dim]Scheduled jobs reloaded.[/]")
            continue
        elif user.lower() == "reload jobs":
            continue
        fast = try_fast_command(user)
        if fast is not None:
            reply = fast
        else:
            with thinking("Jarvis thinking"):
                reply = brain.chat(user)
        console.print(Markdown(f"**Jarvis:** {reply}"))
        if hybrid and speaker:
            try:
                speaker.say(reply)
            except Exception as e:
                console.print(f"[dim](voice reply skipped: {e})[/]")


def run_voice_mode(brain: JarvisBrain) -> None:
    if not voice_input_available():
        console.print("[yellow]Voice input is not available on this PC.[/]")
        console.print(VOICE_INSTALL_HINT)
        console.print("\n[dim]Starting text mode instead...[/]\n")
        run_text_mode(brain, hybrid=False)
        return
    try:
        listener = Listener()
    except VoiceUnavailableError:
        console.print(VOICE_INSTALL_HINT)
        run_text_mode(brain, hybrid=False)
        return
    speaker = Speaker()
    console.print(Panel.fit("[bold cyan]Jarvis[/] - voice mode. Wake word + spoken replies."))
    while True:
        try:
            command = listener.wait_for_wake()
        except KeyboardInterrupt:
            break
        if not command or command.startswith("[speech error"):
            continue
        console.print(f"[dim]Heard:[/] {command}")
        fast = try_fast_command(command)
        if fast is not None:
            reply = fast
        else:
            with thinking("Jarvis thinking"):
                reply = brain.chat(command)
        console.print(Markdown(f"**Jarvis:** {reply}"))
        speaker.say(reply)
