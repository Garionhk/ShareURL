"""ntfy.sh push notifications (stdlib urllib only, no extra dependency).

ntfy headers must be latin-1 safe, so non-ASCII titles are sent as
RFC 2047 encoded words, which ntfy decodes server-side.
"""

import base64
import logging
import threading
import urllib.request

from .strings import tr

log = logging.getLogger("shareurl.ntfy")

TIMEOUT = 10


def _rfc2047(text: str) -> str:
    try:
        text.encode("latin-1")
        return text
    except UnicodeEncodeError:
        encoded = base64.b64encode(text.encode("utf-8")).decode("ascii")
        return f"=?UTF-8?B?{encoded}?="


def _post(topic_url: str, body: str, title: str, click: str | None = None) -> None:
    """POST a notification. Raises on failure."""
    headers = {
        "Title": _rfc2047(title),
        "Tags": "link",
        "User-Agent": "ShareURL",
    }
    if click:
        headers["Click"] = click
    request = urllib.request.Request(
        topic_url,
        data=body.encode("utf-8"),
        headers=headers,
        method="POST",
    )
    with urllib.request.urlopen(request, timeout=TIMEOUT) as response:
        response.read()


def send_url_notification(topic_url: str, url: str) -> None:
    """Push the new tunnel URL in a background thread; logs the outcome."""

    def worker():
        try:
            _post(topic_url, body=url, title=tr("ntfy_url_title"), click=url)
            log.info(tr("log_ntfy_sent"))
        except Exception as exc:
            log.warning(tr("log_ntfy_failed", error=exc))

    threading.Thread(target=worker, daemon=True).start()


def send_test_notification(topic_url: str) -> None:
    """Synchronous test push (callers run it off the UI thread). Raises on failure."""
    _post(topic_url, body=tr("ntfy_test_body"), title=tr("ntfy_test_title"))
