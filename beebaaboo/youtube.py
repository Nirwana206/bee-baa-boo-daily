"""Upload the finished video to the owner's YouTube channel as a private, made-for-kids video (YouTube Data API v3).

Needs three secrets: YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN (a refresh token with the youtube.upload scope).
Without all three the upload is skipped and Telegram still gets the video.
Uses only the standard library. Nothing secret is ever logged.
"""

import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request

TOKEN_URL = os.environ.get("YT_TOKEN_URL", "https://oauth2.googleapis.com/token")
UPLOAD_URL = os.environ.get("YT_UPLOAD_URL", "https://www.googleapis.com/upload/youtube/v3/videos")
KEYS = ("YT_CLIENT_ID", "YT_CLIENT_SECRET", "YT_REFRESH_TOKEN")


def configured():
    return all(os.environ.get(k, "").strip() for k in KEYS)


def _check(url):
    if not url.startswith(("https://", "http://127.0.0.1", "http://localhost")):
        raise ValueError("YouTube API address must be https")
    return url


def _open(req, timeout=120):
    try:
        return urllib.request.urlopen(req, timeout=timeout)  # noqa: S310 - scheme checked in _check
    except urllib.error.HTTPError as e:
        detail = e.read()[:500].decode("utf-8", "replace")
        raise RuntimeError(f"YouTube API error {e.code}: {detail}") from None


def access_token():
    body = urllib.parse.urlencode(
        {
            "client_id": os.environ["YT_CLIENT_ID"].strip(),
            "client_secret": os.environ["YT_CLIENT_SECRET"].strip(),
            "refresh_token": os.environ["YT_REFRESH_TOKEN"].strip(),
            "grant_type": "refresh_token",
        }
    ).encode()
    req = urllib.request.Request(_check(TOKEN_URL), data=body, method="POST")  # noqa: S310
    with _open(req) as r:
        return json.loads(r.read())["access_token"]


def upload(path, title, description, tags, tries=3):
    """Returns the new video's id. The video is private and marked as made for kids."""
    token = access_token()
    meta = {
        "snippet": {
            "title": title[:100],
            "description": description[:5000],
            "tags": [t.strip() for t in tags.split(",") if t.strip()][:30],
            "categoryId": "1",
            "defaultLanguage": "en",
            "defaultAudioLanguage": "en",
        },
        "status": {"privacyStatus": "private", "selfDeclaredMadeForKids": True, "embeddable": True},
    }
    size = os.path.getsize(path)
    url = _check(UPLOAD_URL) + "?uploadType=resumable&part=snippet,status"
    req = urllib.request.Request(  # noqa: S310
        url,
        data=json.dumps(meta).encode(),
        method="POST",
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json; charset=UTF-8",
            "X-Upload-Content-Type": "video/mp4",
            "X-Upload-Content-Length": str(size),
        },
    )
    with _open(req) as r:
        session = _check(r.headers["Location"])
    with open(path, "rb") as f:
        data = f.read()
    for attempt in range(tries):
        put = urllib.request.Request(  # noqa: S310
            session,
            data=data,
            method="PUT",
            headers={"Authorization": f"Bearer {token}", "Content-Type": "video/mp4", "Content-Length": str(size)},
        )
        try:
            with _open(put, timeout=600) as r:
                return json.loads(r.read())["id"]
        except (RuntimeError, OSError):
            if attempt == tries - 1:
                raise
            time.sleep(5 * (attempt + 1))
    raise RuntimeError("upload failed")


def studio_link(video_id):
    return f"https://studio.youtube.com/video/{video_id}/edit"
