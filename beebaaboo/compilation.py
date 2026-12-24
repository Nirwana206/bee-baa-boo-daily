"""Join the 16:9 rhyme videos into one long video with chapters, for watch time on long videos.

python -m beebaaboo.compilation --parts parts --out out
parts/ holds one folder per rhyme, each with the meta.json and mp4 that `beebaaboo.daily --wide --no-send` wrote.
Writes out/<date>-compilation.mp4 and out/meta.json for beebaaboo.publish. Needs ffmpeg and ffprobe.
"""

import argparse
import datetime as dt
import glob
import json
import os
import shutil
import subprocess

from .credits import CHIAKI
from .plan import IST

# spread the Old MacDonald verses out between the other songs
ORDER = ("twinkle", "baa-baa", "old-macdonald-cow", "mary-lamb", "row-boat", "old-macdonald-pig", "hot-cross-buns",
         "london-bridge", "old-macdonald-duck", "old-macdonald-sheep", "old-macdonald-horse")


def stamp(sec):
    sec = int(sec)
    return f"{sec // 60}:{sec % 60:02d}" if sec < 3600 else f"{sec // 3600}:{sec % 3600 // 60:02d}:{sec % 60:02d}"


def duration(path):
    out = subprocess.run(  # noqa: S603 - fixed arguments
        [shutil.which("ffprobe"), "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
        check=True, capture_output=True, text=True,
    ).stdout
    return float(out.strip())


def texts(chapters, total):
    """chapters: [(start seconds, rhyme title)]. Title, description and tags for the long video."""
    songs = []
    for _, t in chapters:
        s = t.split(" (")[0]
        if s not in songs:
            songs.append(s)
    title = ""
    for k in range(min(4, len(songs)), 0, -1):
        title = f"3D Nursery Rhymes for Kids | {', '.join(songs[:k])} & More | Bee Baa Boo"
        if len(title) <= 100:
            break
    mins = max(1, round(total / 60))
    lines = "\n".join(f"{stamp(st)} {t}" for st, t in chapters)
    desc = (
        f"Sing along with Bee Baa Boo! {len(chapters)} nursery rhymes in a row, about {mins} minutes, acted out by our own "
        f"3D characters. The words light up as they are sung, so toddlers and preschoolers can follow along.\n\n"
        f"Songs:\n{lines}\n\n"
        f"New nursery rhymes and kids songs on Bee Baa Boo. Subscribe to sing along with us!\n\n"
        f"#nurseryrhymes #kidssongs #toddlersongs #3danimation\n\n{CHIAKI}"
    )
    tags = ["nursery rhymes", "nursery rhymes for kids", "3d nursery rhymes", "kids songs", "songs for toddlers",
            "toddler songs", "baby songs", "preschool songs", "sing along", "songs with lyrics", "nursery rhymes compilation",
            "bee baa boo"] + [s.lower() for s in songs]
    tag_str = ""
    for t in tags:
        if len(tag_str) + len(t) + 2 > 480:
            break
        tag_str = f"{tag_str}, {t}" if tag_str else t
    return title, desc, tag_str


def join(parts, out_dir, day):
    metas = {}
    for m in glob.glob(os.path.join(parts, "*", "meta.json")):
        with open(m) as f:
            meta = json.load(f)
        metas[meta["rhyme"]] = (os.path.join(os.path.dirname(m), meta["video"]), meta["title"])
    order = [r for r in ORDER if r in metas] + sorted(r for r in metas if r not in ORDER)
    if len(order) < 3:
        raise SystemExit(f"only {len(order)} videos to join; YouTube chapters need at least 3")
    os.makedirs(out_dir, exist_ok=True)
    lst = os.path.join(out_dir, "parts.txt")
    chapters, t = [], 0.0
    with open(lst, "w") as f:
        for r in order:
            path, title = metas[r]
            f.write(f"file '{os.path.abspath(path)}'\n")
            chapters.append((t, title))
            t += duration(path)
    video = f"{day.isoformat()}-compilation.mp4"
    subprocess.run(  # noqa: S603 - fixed arguments
        [shutil.which("ffmpeg"), "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy",
         "-movflags", "+faststart", os.path.join(out_dir, video)],
        check=True,
    )
    title, desc, tags = texts(chapters, t)
    meta = {"video": video, "rhyme": "compilation", "title": f"{len(order)} nursery rhymes in a row ({stamp(t)})",
            "yt_title": title, "desc": desc, "tags": tags, "long": True}
    with open(os.path.join(out_dir, "meta.json"), "w") as f:
        json.dump(meta, f, ensure_ascii=False, indent=1)
    return os.path.join(out_dir, video), meta


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--parts", required=True)
    ap.add_argument("--out", default="out")
    a = ap.parse_args(argv)
    path, meta = join(a.parts, a.out, dt.datetime.now(IST).date())
    print(f"made {path}: {meta['title']}\n{meta['yt_title']}\n\n{meta['desc']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
