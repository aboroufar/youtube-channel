"""One-line notifications for gates and failures. Never fails the pipeline."""
import os

import httpx


def notify(text: str) -> str | None:
    """Post {"text": ...} to YTP_NOTIFY_WEBHOOK if set; returns an error message instead of raising."""
    url = os.environ.get("YTP_NOTIFY_WEBHOOK")
    if not url:
        return None
    try:
        r = httpx.post(url, json={"text": text}, timeout=10)
        r.raise_for_status()
    except Exception as e:
        msg = f"notification failed: {type(e).__name__}: {e}"
        print(msg, flush=True)
        return msg
    return None
