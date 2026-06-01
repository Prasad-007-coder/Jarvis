# Jarvis — Personal Automation Assistant

A local **Iron Man–style** assistant that runs on your PC: talks (optional), runs tools, and automates files, shell, browser, email, schedules, and dev workflows. Powered by **Ollama** (no cloud API key required).

## What it can do

| Area | Examples |
|------|----------|
| **Files** | List, search, read/write, move, organize Downloads |
| **Shell** | Run PowerShell (with a safety blocklist) |
| **Browser** | Open URLs, Google search, fetch page text |
| **Schedule** | Recurring prompts (background worker) |
| **Email** | List inbox, **AI summaries**, send mail |
| **Notifications** | Slack & WhatsApp messages |
| **System tray** | Background Jarvis with quick actions |
| **Windows startup** | Auto-start tray at login |
| **Dev** | `git status`, open Cursor, optional Cursor SDK agent |

## Quick start (Windows)

### 1. Install Ollama

Download from [https://ollama.com](https://ollama.com), then pull a model:

```powershell
ollama pull llama3.2
```

### 2. Run Jarvis

```powershell
cd C:\Users\PRASAD\jarvis
.\run.ps1
```

First run creates a virtualenv and copies `.env.example` → `.env`.
`run.ps1` also auto-starts Ollama if it's installed but not running.

### 3. Modes

```powershell
.\run.ps1                    # text + type "voice" for mic commands
.\run.ps1 --mode text        # terminal only
.\run.ps1 --mode voice       # wake word: "jarvis, ..."
.\run.ps1 --no-scheduler     # skip background jobs
.\run-tray.ps1               # system tray (runs in background)
.\install-startup.ps1        # start tray automatically at Windows login
```

### 4. System tray

```powershell
.\run-tray.ps1
```

Right-click the **J** icon in the taskbar:

- **Ask Jarvis...** — quick prompt (replies also go to Slack/WhatsApp if configured)
- **Summarize inbox** — AI email digest
- **Open chat window** — full terminal session
- **Start at Windows login** — toggle auto-start

Or from chat: *"Enable windows startup"* / *"Summarize my inbox and send to Slack"*

## Voice setup (optional)

On **Python 3.14**, Jarvis uses **Windows built-in speech** (no PyAudio install needed).

```powershell
.\install-voice.ps1   # quick check
.\run.ps1
# at the You: prompt, type: voice
```

Wake word default: **jarvis** — say *"Jarvis, organize my downloads"*.

**Important:** Type commands at the green `You:` prompt **while Jarvis is running**. Do not type them in PowerShell after Jarvis exits.

## Configuration

Edit `.env`:

- `JARVIS_MODEL` — Ollama model name (default `llama3.2`)
- `JARVIS_ALLOWED_PATHS` — comma-separated folders Jarvis may touch
- `JARVIS_EMAIL_*` — for Gmail use an [app password](https://myaccount.google.com/apppasswords)
- `JARVIS_SLACK_WEBHOOK_URL` — [Slack incoming webhook](https://api.slack.com/messaging/webhooks)
- `JARVIS_WHATSAPP_WEBHOOK_URL` — e.g. [CallMeBot](https://www.callmebot.com/blog/free-api-whatsapp-messages/) URL, or Twilio vars below
- `TWILIO_*` / `JARVIS_WHATSAPP_TO` — Twilio WhatsApp API
- `CURSOR_API_KEY` — only if using `run_cursor_agent` tool

Do not type env variable names directly into PowerShell (e.g. `JARVIS_WHATSAPP_WEBHOOK_URL ...`).
Set them in `.env` or run:

```powershell
.\set-webhooks.ps1
```

## Full access mode (your whole PC)

```powershell
.\enable-full-access.ps1
.\run.ps1
```

This sets `JARVIS_FULL_ACCESS=true`:

- File tools work on **all drive letters** (C:\, D:\, ...)
- Shell can run most PowerShell commands (5 min timeout)
- Only catastrophic disk-wipe patterns stay blocked

To disable: set `JARVIS_FULL_ACCESS=false` in `.env` and restart.

## Security

- Default: file tools only under `JARVIS_ALLOWED_PATHS`
- Default: shell blocked patterns in `JARVIS_SHELL_BLOCKLIST`
- Review scheduled jobs in `automations/jobs.json`

## Project layout

```
jarvis/
  jarvis/
    core/       # Ollama brain + scheduler + email AI
    tools/      # automation plugins
    tray/       # system tray app
    platform/   # Windows startup
    voice/      # mic + TTS
    cli/        # REPL
  automations/  # scheduled jobs
  config.yaml
  run.ps1
```

## Example prompts

See [automations/examples.md](automations/examples.md).

---

Built for **PRASAD** — extend tools in `jarvis/tools/` and register them in `registry.py`.
