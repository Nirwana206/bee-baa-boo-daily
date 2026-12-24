"""Upload a finished video to YouTube and send it to Telegram. Standard library only, so it can run in a job
that has the keys but none of the video-making programs.

python -m beebaaboo.publish --meta out/meta.json
"""

import argparse
import json
import os
import sys
import time

from . import telegram, youtube


def log(msg):
    print(f"[{time.strftime('%H:%M:%S')}] {msg}", flush=True)


def publish(path, meta):
    title, yt_title, desc, tags = meta["title"], meta["yt_title"], meta["desc"], meta["tags"]
    what = "long video" if meta.get("long") else "video"
    caption = f"Today's Bee Baa Boo {what}: {title}. Please check it before uploading."
    details = f"YouTube title:\n{yt_title}\n\nDescription:\n{desc}\n\nTags:\n{tags}\n\nAudience: Yes, it's made for kids."
    if youtube.configured():
        try:
            vid = youtube.upload(path, yt_title, desc, tags)
            p = youtube.privacy()
            log(f"uploaded to YouTube as {p} video {vid}")
            if p == "public":
                caption = f"Today's Bee Baa Boo {what}: {title}. It's live on YouTube now."
                details = f"Watch it: {youtube.watch_link(vid)}\nEdit it in YouTube Studio: {youtube.studio_link(vid)}\n\n" + details
            else:
                caption = f"Today's Bee Baa Boo {what}: {title}. It's on YouTube as a {p} video, ready to check."
                details = f"Open it in YouTube Studio to check and publish:\n{youtube.studio_link(vid)}\n\n" + details
        except Exception as e:  # noqa: BLE001 - Telegram must still go out
            log(f"YouTube upload failed: {e}")
            why = str(e)[:300]
            details = f"The YouTube upload didn't work this time ({why}), so please upload this one by hand.\n\n" + details
    else:
        log("YouTube upload skipped (YT_CLIENT_ID, YT_CLIENT_SECRET or YT_REFRESH_TOKEN not set)")
    if not os.environ.get("TELEGRAM_BOT_TOKEN"):
        log("not sending to Telegram (no token)")
        print(caption + "\n\n" + details)
        return 0
    telegram.send_video(path, caption, details, (1920, 1080) if meta.get("long") else (1080, 1920))
    log("sent to Telegram")
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--meta", required=True)
    a = ap.parse_args(argv)
    with open(a.meta) as f:
        meta = json.load(f)
    path = os.path.join(os.path.dirname(os.path.abspath(a.meta)), meta["video"])
    if not os.path.isfile(path):
        raise SystemExit(f"no video at {path}")
    return publish(path, meta)


if __name__ == "__main__":
    sys.exit(main())
