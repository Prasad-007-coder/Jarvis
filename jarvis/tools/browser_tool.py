from __future__ import annotations

import webbrowser

import requests


def open_url(url: str) -> str:
    if not url.startswith(("http://", "https://")):
        url = "https://" + url
    webbrowser.open(url)
    return f"Opened {url} in default browser."


def web_search(query: str) -> str:
    url = f"https://www.google.com/search?q={requests.utils.quote(query)}"
    webbrowser.open(url)
    return f"Opened search for: {query}"


def fetch_page_text(url: str, max_chars: int = 4000) -> str:
    if not url.startswith(("http://", "https://")):
        url = "https://" + url
    resp = requests.get(url, timeout=15, headers={"User-Agent": "Jarvis/0.1"})
    resp.raise_for_status()
    text = resp.text
    if len(text) > max_chars:
        text = text[:max_chars] + "..."
    return text
