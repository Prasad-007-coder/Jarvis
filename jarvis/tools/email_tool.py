from __future__ import annotations

import os
import smtplib
from email.mime.text import MIMEText
from imaplib import IMAP4_SSL

from jarvis.core.email_summary import fetch_inbox_messages, summarize_inbox


def _configured() -> bool:
    return bool(os.getenv("JARVIS_EMAIL_ADDRESS") and os.getenv("JARVIS_EMAIL_PASSWORD"))


def list_recent_emails(limit: int = 5) -> str:
    if not _configured():
        return "Email not configured. Set JARVIS_EMAIL_ADDRESS and JARVIS_EMAIL_PASSWORD in .env"
    msgs = fetch_inbox_messages(limit=limit)
    if not msgs:
        return "Inbox empty."
    lines = []
    for m in msgs:
        lines.append(f"From: {m['from']}\nSubject: {m['subject']}\nDate: {m['date']}")
    return "\n---\n".join(lines)


def summarize_inbox_emails(limit: int = 8) -> str:
    return summarize_inbox(limit=limit)


def send_email(to: str, subject: str, body: str) -> str:
    if not _configured():
        return "Email not configured. Set JARVIS_EMAIL_ADDRESS and JARVIS_EMAIL_PASSWORD in .env"
    addr = os.environ["JARVIS_EMAIL_ADDRESS"]
    pwd = os.environ["JARVIS_EMAIL_PASSWORD"]
    host = os.getenv("JARVIS_SMTP_HOST", "smtp.gmail.com")
    port = int(os.getenv("JARVIS_SMTP_PORT", "587"))
    msg = MIMEText(body)
    msg["Subject"] = subject
    msg["From"] = addr
    msg["To"] = to
    with smtplib.SMTP(host, port) as smtp:
        smtp.starttls()
        smtp.login(addr, pwd)
        smtp.send_message(msg)
    return f"Sent email to {to}: {subject}"
