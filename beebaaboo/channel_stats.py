"""Read the channel's public views and subscribers, write stats/channel.json and send a short Telegram summary.

Needs YT_API_KEY (an API key restricted to YouTube Data API v3). The channel comes from YT_CHANNEL_ID, or the
channel id saved in stats/channel.json by an earlier run, or (first run) the channel of a video in YT_KNOWN_VIDEO_IDS,
or the account behind the upload token.
The previous stats/channel.json gives the "since last time" numbers. Nothing secret is ever logged.
"""

import argparse
import datetime as dt
import json
import os
import urllib.error
import urllib.parse
import urllib.request

from beebaaboo import telegram, youtube

API = os.environ.get("YT_DATA_API", "https://www.googleapis.com/youtube/v3")
MAX_VIDEOS = 50
SCAN_LIMIT = 500


def _get(path, params, token=None):
    url = youtube._check(f"{API}/{path}")
    headers = {}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    else:
        params = {**params, "key": os.environ["YT_API_KEY"].strip()}
    req = urllib.request.Request(url + "?" + urllib.parse.urlencode(params), headers=headers)  # noqa: S310
    try:
        with urllib.request.urlopen(req, timeout=60) as r:  # noqa: S310 - scheme checked in _check
            return json.loads(r.read())
    except urllib.error.HTTPError as e:
        detail = e.read()[:300].decode("utf-8", "replace")
        raise RuntimeError(f"YouTube API error {e.code} on {path}: {detail}") from None


def _valid_id(cid):
    return bool(cid) and cid.startswith("UC") and all(c.isalnum() or c in "-_" for c in cid)


def channel_id(prev):
    for cid in (os.environ.get("YT_CHANNEL_ID", "").strip(), (prev or {}).get("channelId", "")):
        if _valid_id(cid):
            return cid
    for vid in os.environ.get("YT_KNOWN_VIDEO_IDS", "").replace(",", " ").split():
        try:
            items = _get("videos", {"part": "snippet", "id": vid}).get("items", [])
        except RuntimeError as e:
            print(f"Couldn't read video {vid}: {e}")
            continue
        cid = items[0]["snippet"].get("channelId", "") if items else ""
        if _valid_id(cid):
            return cid
    if youtube.configured():
        try:
            items = _get("channels", {"part": "id", "mine": "true"}, token=youtube.access_token()).get("items", [])
            if items and _valid_id(items[0]["id"]):
                return items[0]["id"]
        except RuntimeError as e:
            print(f"Couldn't read the channel from the upload token: {e}")
    raise RuntimeError("No channel id. Set the YT_CHANNEL_ID repository variable to the id that starts with UC.")


def fetch(cid):
    items = _get("channels", {"part": "snippet,statistics,contentDetails", "id": cid}).get("items", [])
    if not items:
        raise RuntimeError(f"YouTube has no public channel {cid}")
    ch = items[0]
    stats = ch.get("statistics", {})
    uploads = ch["contentDetails"]["relatedPlaylists"]["uploads"]
    ids, page = [], None
    while len(ids) < SCAN_LIMIT:
        params = {"part": "contentDetails", "playlistId": uploads, "maxResults": 50}
        if page:
            params["pageToken"] = page
        res = _get("playlistItems", params)
        ids += [i["contentDetails"]["videoId"] for i in res.get("items", [])]
        page = res.get("nextPageToken")
        if not page:
            break
    videos = []
    for n in range(0, len(ids), 50):
        res = _get("videos", {"part": "snippet,statistics", "id": ",".join(ids[n : n + 50])})
        for v in res.get("items", []):
            videos.append(
                {
                    "id": v["id"],
                    "title": v["snippet"]["title"],
                    "views": int(v.get("statistics", {}).get("viewCount", 0)),
                    "published": v["snippet"].get("publishedAt"),
                }
            )
    return {
        "channelId": cid,
        "channelTitle": ch["snippet"].get("title", ""),
        "subscribers": int(stats.get("subscriberCount", 0)),
        "views": int(stats.get("viewCount", 0)),
        "videoCount": int(stats.get("videoCount", len(videos))),
        "videos": videos,
    }


def build(now, prev):
    prev = prev or {}
    before = {v["id"]: v.get("views") for v in prev.get("videos", [])}
    videos = sorted(now["videos"], key=lambda v: v["views"], reverse=True)[:MAX_VIDEOS]
    return {
        "updated": dt.datetime.now(dt.UTC).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
        "channelId": now["channelId"],
        "channelTitle": now["channelTitle"],
        "subscribers": now["subscribers"],
        "views": now["views"],
        "videoCount": now["videoCount"],
        "prevSubscribers": prev.get("subscribers"),
        "prevViews": prev.get("views"),
        "videos": [{**v, "prevViews": before.get(v["id"])} for v in videos],
    }


def _delta(cur, old):
    if old is None:
        return ""
    d = cur - old
    return f" (+{d:,})" if d > 0 else (f" ({d:,})" if d < 0 else " (no change)")


def summary(s, top=10):
    first = s["prevViews"] is None
    lines = [
        f"{s['channelTitle'] or 'Bee Baa Boo'} stats",
        "",
        f"Subscribers: {s['subscribers']:,}{_delta(s['subscribers'], s['prevSubscribers'])}",
        f"Total views: {s['views']:,}{_delta(s['views'], s['prevViews'])}",
        f"Videos: {s['videoCount']:,}",
        "",
        "Top videos:" if first else "Top videos (change since last summary):",
    ]
    for n, v in enumerate(s["videos"][:top], 1):
        tail = " (new)" if not first and v["prevViews"] is None else _delta(v["views"], v["prevViews"])
        lines.append(f"{n}. {v['title'][:60]}: {v['views']:,}{tail}")
    if first:
        lines += ["", "First summary, so changes start from the next one."]
    return "\n".join(lines)


def load(path):
    try:
        with open(path) as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return None


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="stats/channel.json")
    ap.add_argument("--no-telegram", action="store_true")
    a = ap.parse_args(argv)
    if not os.environ.get("YT_API_KEY", "").strip():
        raise SystemExit("YT_API_KEY is missing. Add it under Settings > Secrets and variables > Actions.")
    prev = load(a.out)
    s = build(fetch(channel_id(prev)), prev)
    os.makedirs(os.path.dirname(a.out) or ".", exist_ok=True)
    with open(a.out, "w") as f:
        json.dump(s, f, indent=1, ensure_ascii=False)
        f.write("\n")
    text = summary(s)
    print(text)
    if not a.no_telegram:
        telegram.send_text(text)


if __name__ == "__main__":
    main()
