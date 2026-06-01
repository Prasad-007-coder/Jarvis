from __future__ import annotations

import json
import os
import sys
from typing import Any

import ollama
from ollama import ResponseError

from jarvis.config import full_access_enabled, load_config
from jarvis.tools.registry import TOOL_DEFINITIONS, run_tool


class JarvisBrain:
    def __init__(self) -> None:
        cfg = load_config()
        base = cfg.get("personality", "You are Jarvis, a helpful assistant.")
        self.personality = (
            base.strip()
            + "\n\nCRITICAL: For files, folders, git, shell, email, or web facts you MUST call the "
            "matching tool. Never invent file names, git output, or command results."
        )
        if full_access_enabled():
            self.personality += (
                "\n\nFULL ACCESS MODE: You may use any path on this PC and run PowerShell commands "
                "across the user's setup. Still avoid wiping disks or breaking the OS unless explicitly asked."
            )
        self.model = cfg.get("ollama", {}).get("model") or os.getenv("JARVIS_MODEL", "llama3.2")
        host = cfg.get("ollama", {}).get("host") or os.getenv("OLLAMA_HOST", "http://127.0.0.1:11434")
        os.environ.setdefault("OLLAMA_HOST", host)
        self.max_rounds = int(cfg.get("limits", {}).get("max_tool_rounds", 12))
        self.messages: list[dict[str, Any]] = [
            {"role": "system", "content": self.personality.strip()},
        ]

    def reset(self) -> None:
        self.messages = [{"role": "system", "content": self.personality.strip()}]

    def chat(self, user_text: str) -> str:
        self.messages.append({"role": "user", "content": user_text})
        for round_i in range(self.max_rounds):
            sys.stdout.write(f"\r  Ollama round {round_i + 1}...    ")
            sys.stdout.flush()
            try:
                response = ollama.chat(
                    model=self.model,
                    messages=self.messages,
                    tools=TOOL_DEFINITIONS,
                    options={"num_ctx": 4096},
                )
            except (ConnectionError, OSError):
                return (
                    "I cannot reach Ollama right now.\n"
                    "Start Ollama with: ollama serve\n"
                    "Then retry your command."
                )
            except ResponseError as e:
                return f"Ollama error: {e}. Try: ollama pull {self.model}"
            msg = response.message
            self.messages.append(msg.model_dump())

            tool_calls = getattr(msg, "tool_calls", None) or []
            if not tool_calls:
                return (msg.content or "").strip() or "(no response)"

            for call in tool_calls:
                fn = call.function
                name = fn.name
                try:
                    args = fn.arguments if isinstance(fn.arguments, dict) else json.loads(fn.arguments)
                except json.JSONDecodeError:
                    args = {}
                sys.stdout.write(f"\r  Tool: {name}...              ")
                sys.stdout.flush()
                result = run_tool(name, args)
                self.messages.append(
                    {
                        "role": "tool",
                        "content": result,
                        "name": name,
                    }
                )
        return "I hit the tool limit for this request. Try a simpler task or split it up."
