from __future__ import annotations

import argparse
import sys

from jarvis.cli.repl import run_text_mode, run_voice_mode
from jarvis.core.brain import JarvisBrain
from jarvis.core.scheduler import JobRunner
from jarvis.platform.startup import disable_startup, enable_startup


def main() -> None:
    parser = argparse.ArgumentParser(description="Jarvis — personal automation assistant")
    parser.add_argument(
        "--mode",
        choices=["text", "voice", "both"],
        default="both",
        help="text=terminal only, voice=wake word, both=text with scheduler",
    )
    parser.add_argument("--no-scheduler", action="store_true", help="Disable background jobs")
    parser.add_argument(
        "--tray",
        action="store_true",
        help="Run in system tray (background, no console)",
    )
    parser.add_argument("--install-startup", action="store_true", help="Start Jarvis at Windows login")
    parser.add_argument("--remove-startup", action="store_true", help="Remove Windows login entry")
    parser.add_argument(
        "--wake",
        action="store_true",
        help="Background listener: say 'jarvis' to open Jarvis",
    )
    parser.add_argument(
        "--install-wake-startup",
        action="store_true",
        help="Start wake listener at Windows login",
    )
    args = parser.parse_args()

    if args.install_startup:
        print(enable_startup())
        return
    if args.install_wake_startup:
        from jarvis.platform.startup import enable_wake_startup

        print(enable_wake_startup())
        return
    if args.remove_startup:
        from jarvis.platform.startup import disable_startup, disable_wake_startup

        print(disable_startup())
        print(disable_wake_startup())
        return

    if args.tray:
        from jarvis.tray.app import run_tray

        run_tray()
        return

    if getattr(args, "wake", False):
        from jarvis.wake.daemon import run_wake_daemon

        run_wake_daemon()
        return

    from jarvis.session import mark_session_running

    mark_session_running()

    brain = JarvisBrain()
    jobs: JobRunner | None = None
    if not args.no_scheduler and args.mode in {"text", "both"}:
        jobs = JobRunner()
        jobs.start()

    try:
        if args.mode == "voice":
            run_voice_mode(brain)
        elif args.mode == "text":
            run_text_mode(brain, jobs)
        else:
            run_text_mode(brain, jobs, hybrid=True)
    except KeyboardInterrupt:
        pass
    finally:
        if jobs:
            jobs.scheduler.shutdown(wait=False)
    sys.exit(0)


if __name__ == "__main__":
    main()
