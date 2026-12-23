"""Upload an already finished video (for example the 3D sample) to YouTube, made for kids (privacy from YT_PRIVACY).

python -m beebaaboo.upload_file --file in/video.mp4 --rhyme twinkle [--label 3D]

Needs YT_CLIENT_ID, YT_CLIENT_SECRET and YT_REFRESH_TOKEN. Sends the YouTube Studio link to Telegram when
TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID are set. Uses only the standard library.
"""

import argparse
import os
import sys

from . import telegram, youtube
from .rhymes import by_id


def texts(rhyme, label=""):
    name = rhyme["title"].split(" (")[0]
    shown = f"{name} {label}".strip()
    title = f"{shown} | Nursery Rhymes for Kids | Bee Baa Boo #shorts"
    desc = (
        f"Sing along to {name} with Bee Baa Boo! The words light up as they are sung, so little ones can "
        f"follow along.\n\n#nurseryrhymes #kidssongs #singalong #shorts"
    )
    tags = "nursery rhymes, kids songs, sing along, toddler songs, " + name.lower() + (", 3d animation" if label == "3D" else "")
    return title, desc, tags


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--file", required=True)
    ap.add_argument("--rhyme", default="twinkle")
    ap.add_argument("--label", default="")
    a = ap.parse_args(argv)
    if not os.path.isfile(a.file):
        print(f"No video at {a.file}", file=sys.stderr)
        return 1
    if not youtube.configured():
        print("YouTube secrets are missing (YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN), nothing uploaded.", file=sys.stderr)
        return 1
    rhyme = by_id(a.rhyme)
    title, desc, tags = texts(rhyme, a.label)
    vid = youtube.upload(a.file, title, desc, tags)
    p = youtube.privacy()
    print(f"Uploaded as {p} video {vid}")
    if os.environ.get("TELEGRAM_BOT_TOKEN") and os.environ.get("TELEGRAM_CHAT_ID"):
        if p == "public":
            msg = f"{title}\nis live on YouTube, made for kids:\n{youtube.watch_link(vid)}\nEdit: {youtube.studio_link(vid)}"
        else:
            msg = f"{title}\nis on YouTube as a {p} video, made for kids. Check it and publish here:\n{youtube.studio_link(vid)}"
        telegram.send_text(msg)
    return 0


if __name__ == "__main__":
    sys.exit(main())
