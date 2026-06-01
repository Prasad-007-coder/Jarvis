from __future__ import annotations

import json
from typing import Any, Callable

from jarvis.tools import (
    browser_tool,
    dev_tool,
    email_tool,
    files_tool,
    notify_tool,
    schedule_tool,
    shell_tool,
)
from jarvis.platform import startup as startup_platform

ToolFn = Callable[..., str]

TOOL_HANDLERS: dict[str, ToolFn] = {
    "list_directory": files_tool.list_directory,
    "search_files": files_tool.search_files,
    "read_file": files_tool.read_file,
    "write_file": files_tool.write_file,
    "move_path": files_tool.move_path,
    "organize_downloads": files_tool.organize_downloads,
    "run_shell": shell_tool.run_shell,
    "open_url": browser_tool.open_url,
    "web_search": browser_tool.web_search,
    "fetch_page_text": browser_tool.fetch_page_text,
    "list_scheduled_jobs": schedule_tool.list_scheduled_jobs,
    "add_scheduled_job": schedule_tool.add_scheduled_job,
    "remove_scheduled_job": schedule_tool.remove_scheduled_job,
    "list_recent_emails": email_tool.list_recent_emails,
    "summarize_inbox_emails": email_tool.summarize_inbox_emails,
    "send_email": email_tool.send_email,
    "send_slack": notify_tool.send_slack,
    "send_whatsapp": notify_tool.send_whatsapp,
    "notify_channels": notify_tool.notify_channels,
    "enable_windows_startup": startup_platform.enable_startup,
    "disable_windows_startup": startup_platform.disable_startup,
    "git_status": dev_tool.git_status,
    "git_init": dev_tool.git_init,
    "open_in_cursor": dev_tool.open_in_cursor,
    "run_cursor_agent": dev_tool.run_cursor_agent,
}


def _fn(name: str, description: str, parameters: dict) -> dict:
    return {
        "type": "function",
        "function": {"name": name, "description": description, "parameters": parameters},
    }


TOOL_DEFINITIONS: list[dict] = [
    _fn("list_directory", "List files in a directory", {
        "type": "object",
        "properties": {"path": {"type": "string"}, "pattern": {"type": "string"}},
        "required": ["path"],
    }),
    _fn("search_files", "Search filenames under a root path", {
        "type": "object",
        "properties": {
            "root": {"type": "string"},
            "query": {"type": "string"},
            "limit": {"type": "integer"},
        },
        "required": ["root", "query"],
    }),
    _fn("read_file", "Read a text file", {
        "type": "object",
        "properties": {"path": {"type": "string"}},
        "required": ["path"],
    }),
    _fn("write_file", "Write text to a file", {
        "type": "object",
        "properties": {"path": {"type": "string"}, "content": {"type": "string"}},
        "required": ["path", "content"],
    }),
    _fn("move_path", "Move or rename a file/folder", {
        "type": "object",
        "properties": {"source": {"type": "string"}, "destination": {"type": "string"}},
        "required": ["source", "destination"],
    }),
    _fn("organize_downloads", "Sort Downloads into subfolders by type", {
        "type": "object",
        "properties": {"downloads_dir": {"type": "string"}},
    }),
    _fn("run_shell", "Run a PowerShell command on this PC", {
        "type": "object",
        "properties": {"command": {"type": "string"}, "cwd": {"type": "string"}},
        "required": ["command"],
    }),
    _fn("open_url", "Open a URL in the browser", {
        "type": "object",
        "properties": {"url": {"type": "string"}},
        "required": ["url"],
    }),
    _fn("web_search", "Google search in browser", {
        "type": "object",
        "properties": {"query": {"type": "string"}},
        "required": ["query"],
    }),
    _fn("fetch_page_text", "Fetch raw HTML/text from a URL", {
        "type": "object",
        "properties": {"url": {"type": "string"}},
        "required": ["url"],
    }),
    _fn("list_scheduled_jobs", "List recurring Jarvis automations", {
        "type": "object", "properties": {},
    }),
    _fn("add_scheduled_job", "Schedule a recurring prompt for Jarvis", {
        "type": "object",
        "properties": {
            "prompt": {"type": "string"},
            "interval_minutes": {"type": "integer"},
        },
        "required": ["prompt"],
    }),
    _fn("remove_scheduled_job", "Remove a scheduled job by id", {
        "type": "object",
        "properties": {"job_id": {"type": "string"}},
        "required": ["job_id"],
    }),
    _fn("list_recent_emails", "List recent inbox subjects (needs .env email config)", {
        "type": "object",
        "properties": {"limit": {"type": "integer"}},
    }),
    _fn(
        "summarize_inbox_emails",
        "AI summary of inbox: priorities, action items (needs email + Ollama)",
        {"type": "object", "properties": {"limit": {"type": "integer"}}},
    ),
    _fn("send_email", "Send an email (needs .env email config)", {
        "type": "object",
        "properties": {
            "to": {"type": "string"},
            "subject": {"type": "string"},
            "body": {"type": "string"},
        },
        "required": ["to", "subject", "body"],
    }),
    _fn("git_status", "Git status for a repository", {
        "type": "object",
        "properties": {"repo_path": {"type": "string"}},
        "required": ["repo_path"],
    }),
    _fn("git_init", "Initialize a new git repository at a path", {
        "type": "object",
        "properties": {"repo_path": {"type": "string"}},
        "required": ["repo_path"],
    }),
    _fn("open_in_cursor", "Open a folder in Cursor IDE", {
        "type": "object",
        "properties": {"path": {"type": "string"}},
        "required": ["path"],
    }),
    _fn("run_cursor_agent", "Run a Cursor cloud/local agent on a project", {
        "type": "object",
        "properties": {"prompt": {"type": "string"}, "project_path": {"type": "string"}},
        "required": ["prompt", "project_path"],
    }),
    _fn("send_slack", "Send a message to Slack via incoming webhook", {
        "type": "object",
        "properties": {"message": {"type": "string"}},
        "required": ["message"],
    }),
    _fn("send_whatsapp", "Send a WhatsApp message (webhook or Twilio)", {
        "type": "object",
        "properties": {"message": {"type": "string"}},
        "required": ["message"],
    }),
    _fn("notify_channels", "Send message to all configured Slack/WhatsApp channels", {
        "type": "object",
        "properties": {"message": {"type": "string"}},
        "required": ["message"],
    }),
    _fn("enable_windows_startup", "Start Jarvis tray automatically at Windows login", {
        "type": "object",
        "properties": {},
    }),
    _fn("disable_windows_startup", "Remove Jarvis from Windows login startup", {
        "type": "object",
        "properties": {},
    }),
]


def run_tool(name: str, arguments: dict[str, Any]) -> str:
    handler = TOOL_HANDLERS.get(name)
    if not handler:
        return f"Unknown tool: {name}"
    try:
        return handler(**arguments)
    except TypeError as e:
        return f"Bad arguments for {name}: {e}"
    except Exception as e:
        return f"Tool error ({name}): {e}"
