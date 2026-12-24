"""Send the finished video to a Telegram chat with the Bot API (free)."""

import json
import os
import urllib.request
import uuid

API = os.environ.get("TELEGRAM_API", "https://api.telegram.org")


def _call(token, method, fields, files=None, timeout=300):
    boundary = uuid.uuid4().hex
    body = bytearray()
    for k, v in fields.items():
        body += f'--{boundary}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode()
    for k, (name, data, ctype) in (files or {}).items():
        body += (
            (
                f'--{boundary}\r\nContent-Disposition: form-data; name="{k}"; filename="{name}"\r\nContent-Type: {ctype}\r\n\r\n'
            ).encode()
            + data
            + b"\r\n"
        )
    body += f"--{boundary}--\r\n".encode()
    url = f"{API}/bot{token}/{method}"
    if not url.startswith(("https://", "http://127.0.0.1", "http://localhost")):
        raise ValueError("Telegram API address must be https")
    req = urllib.request.Request(  # noqa: S310 - scheme checked above
        url, data=bytes(body), method="POST", headers={"Content-Type": f"multipart/form-data; boundary={boundary}"}
    )
    with urllib.request.urlopen(req, timeout=timeout) as r:  # noqa: S310 - checked above
        out = json.loads(r.read())
    if not out.get("ok"):
        raise RuntimeError(f"Telegram {method} failed: {out.get('description')}")
    return out


def send_video(path, caption, details, wh=(1080, 1920)):
    token = os.environ["TELEGRAM_BOT_TOKEN"].strip()
    chat = os.environ["TELEGRAM_CHAT_ID"].strip()
    size = os.path.getsize(path)
    if size < 49 * 1024 * 1024:
        with open(path, "rb") as f:
            _call(
                token,
                "sendVideo",
                {"chat_id": chat, "caption": caption[:1024], "supports_streaming": "true", "width": str(wh[0]), "height": str(wh[1])},
                {"video": (os.path.basename(path), f.read(), "video/mp4")},
            )
    else:
        _call(
            token,
            "sendMessage",
            {"chat_id": chat, "text": caption + "\n\nThe video is over 50 MB, so download it from the GitHub run."},
        )
    _call(token, "sendMessage", {"chat_id": chat, "text": details[:4000]})


def send_text(text):
    _call(os.environ["TELEGRAM_BOT_TOKEN"].strip(), "sendMessage", {"chat_id": os.environ["TELEGRAM_CHAT_ID"].strip(), "text": text[:4000]})
