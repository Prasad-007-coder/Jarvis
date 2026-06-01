from __future__ import annotations

import os

import requests


def _slack_webhook() -> str | None:
    return os.getenv("JARVIS_SLACK_WEBHOOK_URL") or None


def _whatsapp_configured() -> bool:
    if os.getenv("JARVIS_WHATSAPP_WEBHOOK_URL"):
        return True
    return bool(
        os.getenv("TWILIO_ACCOUNT_SID")
        and os.getenv("TWILIO_AUTH_TOKEN")
        and os.getenv("TWILIO_WHATSAPP_FROM")
        and os.getenv("JARVIS_WHATSAPP_TO")
    )


def send_slack(message: str) -> str:
    url = _slack_webhook()
    if not url:
        return "Slack not configured. Set JARVIS_SLACK_WEBHOOK_URL in .env"
    resp = requests.post(url, json={"text": message[:4000]}, timeout=15)
    if resp.status_code >= 400:
        return f"Slack error {resp.status_code}: {resp.text[:200]}"
    return "Message sent to Slack."


def send_whatsapp(message: str) -> str:
    generic = os.getenv("JARVIS_WHATSAPP_WEBHOOK_URL")
    if generic:
        resp = requests.get(
            generic,
            params={"text": message[:1500]},
            timeout=15,
        )
        if resp.status_code >= 400:
            return f"WhatsApp webhook error {resp.status_code}"
        return "Message sent via WhatsApp webhook."

    sid = os.getenv("TWILIO_ACCOUNT_SID")
    token = os.getenv("TWILIO_AUTH_TOKEN")
    from_num = os.getenv("TWILIO_WHATSAPP_FROM")
    to_num = os.getenv("JARVIS_WHATSAPP_TO")
    if not all([sid, token, from_num, to_num]):
        return (
            "WhatsApp not configured. Set JARVIS_WHATSAPP_WEBHOOK_URL (CallMeBot etc.) "
            "or Twilio: TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN, TWILIO_WHATSAPP_FROM, JARVIS_WHATSAPP_TO"
        )
    url = f"https://api.twilio.com/2010-04-01/Accounts/{sid}/Messages.json"
    resp = requests.post(
        url,
        data={"From": from_num, "To": to_num, "Body": message[:1500]},
        auth=(sid, token),
        timeout=15,
    )
    if resp.status_code >= 400:
        return f"Twilio error {resp.status_code}: {resp.text[:200]}"
    return f"WhatsApp message sent to {to_num}."


def notify_channels(message: str) -> str:
    results: list[str] = []
    if _slack_webhook():
        results.append(send_slack(message))
    if _whatsapp_configured():
        results.append(send_whatsapp(message))
    if not results:
        return "No channels configured (Slack or WhatsApp)."
    return " | ".join(results)
