"""Upload the finished video to the owner's YouTube channel as a made-for-kids video (YouTube Data API v3).

Privacy comes from YT_PRIVACY (private, unlisted or public; private when unset).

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
VIDEOS_URL = os.environ.get("YT_VIDEOS_URL", "https://www.googleapis.com/youtube/v3/videos")
KEYS = ("YT_CLIENT_ID", "YT_CLIENT_SECRET", "YT_REFRESH_TOKEN")
PRIVACY_CHOICES = ("private", "unlisted", "public")


def privacy():
    p = os.environ.get("YT_PRIVACY", "").strip().lower() or "private"
    if p not in PRIVACY_CHOICES:
        raise ValueError(f"YT_PRIVACY must be one of {', '.join(PRIVACY_CHOICES)}")
    return p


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


def _status(p):
    return {"privacyStatus": p, "selfDeclaredMadeForKids": True, "embeddable": True}


def upload(path, title, description, tags, tries=3, privacy_status=None):
    """Returns the new video's id. The video is marked as made for kids."""
    p = privacy_status or privacy()
    if p not in PRIVACY_CHOICES:
        raise ValueError("bad privacy")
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
        "status": _status(p),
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


def _vid(video_id):
    if not video_id or not all(c.isalnum() or c in "-_" for c in video_id):
        raise ValueError("bad video id")
    return video_id


def get_status(video_id):
    """Returns {"privacyStatus", "uploadStatus", "madeForKids", "title"} as YouTube reports it."""
    token = access_token()
    url = _check(VIDEOS_URL) + "?" + urllib.parse.urlencode({"part": "status,snippet", "id": _vid(video_id)})
    req = urllib.request.Request(url, headers={"Authorization": f"Bearer {token}"})  # noqa: S310
    with _open(req) as r:
        items = json.loads(r.read()).get("items", [])
    if not items:
        raise RuntimeError(f"YouTube has no video {video_id} on this channel")
    st, sn = items[0].get("status", {}), items[0].get("snippet", {})
    return {
        "privacyStatus": st.get("privacyStatus"),
        "uploadStatus": st.get("uploadStatus"),
        "madeForKids": st.get("madeForKids"),
        "title": sn.get("title"),
    }


def set_privacy(video_id, privacy_status):
    """Changes a video's privacy and keeps it marked as made for kids."""
    if privacy_status not in PRIVACY_CHOICES:
        raise ValueError("bad privacy")
    token = access_token()
    body = json.dumps({"id": _vid(video_id), "status": _status(privacy_status)}).encode()
    req = urllib.request.Request(  # noqa: S310
        _check(VIDEOS_URL) + "?part=status",
        data=body,
        method="PUT",
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json; charset=UTF-8"},
    )
    with _open(req) as r:
        return json.loads(r.read()).get("status", {}).get("privacyStatus")


def studio_link(video_id):
    return f"https://studio.youtube.com/video/{video_id}/edit"


def watch_link(video_id):
    return f"https://www.youtube.com/shorts/{video_id}"


def main(argv=None):
    """python -m beebaaboo.youtube set-privacy VIDEO_ID public"""
    import sys

    a = list(sys.argv[1:] if argv is None else argv)
    if len(a) != 3 or a[0] != "set-privacy":
        print("usage: python -m beebaaboo.youtube set-privacy VIDEO_ID private|unlisted|public", file=sys.stderr)
        return 2
    if not configured():
        print("YouTube secrets are missing", file=sys.stderr)
        return 1
    before = get_status(a[1])
    print(f"Before: {before}")
    set_privacy(a[1], a[2])
    after = get_status(a[1])
    print(f"After: {after}")
    if after["privacyStatus"] != a[2]:
        print(f"YouTube still shows {after['privacyStatus']}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
