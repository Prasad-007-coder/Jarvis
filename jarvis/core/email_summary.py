from __future__ import annotations

import email
import os
from email.header import decode_header
from imaplib import IMAP4_SSL

import ollama

from jarvis.config import load_config


def _decode_header(value: str | None) -> str:
    if not value:
        return ""
    parts = decode_header(value)
    out = []
    for chunk, enc in parts:
        if isinstance(chunk, bytes):
            out.append(chunk.decode(enc or "utf-8", errors="replace"))
        else:
            out.append(str(chunk))
    return " ".join(out)


def _configured() -> bool:
    return bool(os.getenv("JARVIS_EMAIL_ADDRESS") and os.getenv("JARVIS_EMAIL_PASSWORD"))


def fetch_inbox_messages(limit: int = 8) -> list[dict[str, str]]:
    if not _configured():
        return []
    addr = os.environ["JARVIS_EMAIL_ADDRESS"]
    pwd = os.environ["JARVIS_EMAIL_PASSWORD"]
    host = os.getenv("JARVIS_IMAP_HOST", "imap.gmail.com")
    port = int(os.getenv("JARVIS_IMAP_PORT", "993"))
    messages: list[dict[str, str]] = []
    with IMAP4_SSL(host, port) as imap:
        imap.login(addr, pwd)
        imap.select("INBOX")
        _, data = imap.search(None, "UNSEEN")
        ids = data[0].split()
        if not ids:
            _, data = imap.search(None, "ALL")
            ids = data[0].split()[-limit:]
        else:
            ids = ids[-limit:]
        for num in reversed(ids[-limit:]):
            _, msg_data = imap.fetch(num, "(RFC822)")
            raw = msg_data[0][1]
            msg = email.message_from_bytes(raw)
            subject = _decode_header(msg.get("Subject"))
            sender = _decode_header(msg.get("From"))
            date = msg.get("Date", "")
            body = ""
            if msg.is_multipart():
                for part in msg.walk():
                    if part.get_content_type() == "text/plain" and not part.get_filename():
                        payload = part.get_payload(decode=True)
                        if payload:
                            body = payload.decode(errors="replace")
                            break
            else:
                payload = msg.get_payload(decode=True)
                if payload:
                    body = payload.decode(errors="replace")
            messages.append(
                {
                    "from": sender[:120],
                    "subject": subject[:200],
                    "date": date[:40],
                    "body": body[:600].strip(),
                }
            )
    return messages


def summarize_inbox(limit: int = 8) -> str:
    if not _configured():
        return "Email not configured. Set JARVIS_EMAIL_ADDRESS and JARVIS_EMAIL_PASSWORD in .env"
    msgs = fetch_inbox_messages(limit=limit)
    if not msgs:
        return "Inbox is empty or could not be read."

    cfg = load_config()
    model = cfg.get("ollama", {}).get("model") or os.getenv("JARVIS_MODEL", "llama3.2")
    lines = []
    for i, m in enumerate(msgs, 1):
        lines.append(
            f"--- Email {i} ---\nFrom: {m['from']}\nSubject: {m['subject']}\nDate: {m['date']}\n{m['body']}"
        )
    blob = "\n\n".join(lines)

    prompt = f"""You are Jarvis. Summarize these emails for the user in plain English.
Group by priority. List action items. Keep under 400 words.

{blob}
"""
    response = ollama.generate(model=model, prompt=prompt)
    text = getattr(response, "response", None) or (
        response.get("response") if isinstance(response, dict) else None
    )
    return (text or "").strip() or "Could not generate summary."
