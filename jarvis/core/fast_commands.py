from __future__ import annotations

import re
from pathlib import Path

from jarvis.tools import files_tool
from jarvis.tools.dev_tool import git_status

_LIST = re.compile(
    r"^(?:list|show|ls)\s+files?\s+(?:in|from|under)\s+(.+)$",
    re.IGNORECASE,
)
_GIT = re.compile(
    r"^(?:run\s+)?git\s+status\s+(?:in|for|at)\s+(.+)$",
    re.IGNORECASE,
)


def try_fast_command(user_text: str) -> str | None:
    text = user_text.strip()
    m = _LIST.match(text)
    if m:
        path = m.group(1).strip().strip('"')
        return files_tool.list_directory(path)
    m = _GIT.match(text)
    if m:
        path = m.group(1).strip().strip('"')
        return git_status(path)
    return None
