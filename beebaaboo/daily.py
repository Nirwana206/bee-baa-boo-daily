"""Make today's nursery rhyme video and send it to Telegram.

python -m beebaaboo.daily [--rhyme twinkle] [--date 2026-12-14] [--out out] [--no-send]
"""

import argparse
import datetime as dt
import os
import random
import subprocess
import sys
import time

import soundfile as sf

from . import music, scenes, singer, telegram, video, youtube
from .rhymes import RHYMES, by_id, parse, splits_word
from .threed import RHYMES_3D

INTRO_BEATS, TAIL_BEATS = 4, 4
IST = dt.timezone(dt.timedelta(hours=5, minutes=30))


def log(msg):
    print(f"[{time.strftime('%H:%M:%S')}] {msg}", flush=True)


def pick(day, style="2d"):
    order = list(RHYMES) if style == "2d" else [by_id(r) for r in RHYMES_3D]
    random.Random(2026).shuffle(order)
    return order[day.toordinal() % len(order)]


def youtube_text(rhyme, style="2d"):
    title = rhyme["title"].split(" (")[0]
    yt_title = f"{title}{' 3D' if style == '3d' else ''} | Nursery Rhymes for Kids | Bee Baa Boo #shorts"
    desc = (
        f"Sing along to {title} with Bee Baa Boo! The words light up as they are sung, so little ones can "
        f"follow along.\n\n#nurseryrhymes #kidssongs #singalong #shorts"
    )
    tags = "nursery rhymes, kids songs, sing along, toddler songs, " + title.lower()
    if style == "3d":
        tags += ", 3d animation, 3d cartoon"
    return yt_title, desc, tags


def word_groups(notes):
    """Map note index -> (phonemes of each syllable in its word, syllable number) for words split with "-"."""
    out, cur = {}, []
    for i, n in enumerate(notes):
        if n["pitch"] == "R":
            cur = []
            continue
        cur.append(i)
        if not splits_word(n["text"]):
            if len(cur) > 1:
                phs = tuple(notes[j]["ph"] for j in cur)
                for k, j in enumerate(cur):
                    out[j] = (phs, k)
            cur = []
    return out


def render_3d(rhyme, frames_dir, fps):
    """Renders the 3D frames in a separate Blender (bpy) process."""
    cmd = [sys.executable, "-m", "beebaaboo.threed.render", "--rhyme", rhyme["id"], "--out", frames_dir, "--fps", str(fps)]
    subprocess.run(cmd, check=True)  # noqa: S603 - fixed arguments


def make(rhyme, day, outdir, style="2d"):
    os.makedirs(outdir, exist_ok=True)
    seed = int(day.strftime("%Y%m%d"))
    notes, total = parse(rhyme)
    beat = 60 / rhyme["bpm"]
    t0 = INTRO_BEATS * beat
    words = word_groups(notes)
    syl, gaps = [], []
    for i, n in enumerate(notes):
        nxt = notes[i + 1] if i + 1 < len(notes) else None
        gap = 0.86 if (nxt is None or nxt["line"] != n["line"] or n["beats"] >= 2) else 0.985
        gaps.append(gap)
        if n["pitch"] == "R":
            continue
        syl.append((words.get(i, n["ph"]), t0 + n["start"] * beat, n["beats"] * beat * gap, music.freq(n["pitch"])))
    log(f"singing {rhyme['title']} ({len(syl)} notes)")
    lead = singer.sing(syl, voice="af_heart", formant=1.07)
    tr, secs = music.backing(rhyme, notes, total, INTRO_BEATS, TAIL_BEATS)
    raw = os.path.join(outdir, "audio-mix.wav")
    sf.write(raw, music.mix(tr, secs, lead), music.SR, subtype="FLOAT")
    wav = os.path.join(outdir, "audio.wav")
    music.master(raw, wav)
    if style == "3d":
        from .video3d import Renderer3D

        fps3d = int(os.environ.get("FPS3D", 24))
        frames = os.path.join(outdir, "frames3d")
        log("rendering 3D frames")
        render_3d(rhyme, frames, fps3d)
        rend = Renderer3D(frames, fps3d, rhyme, notes, total, INTRO_BEATS, TAIL_BEATS, {}, seed, gaps)
        for k, tt in enumerate((t0 + 2 * beat, rend.song_end - 6 * beat)):
            rend.frame(int(tt * video.FPS)).save(os.path.join(outdir, f"scene-3d-{k}.jpg"), quality=90)
        log("putting lyrics on and encoding")
        out = os.path.join(outdir, f"{day.isoformat()}-{rhyme['id']}-3d.mp4")
        rend.encode(wav, out, log)
        return out
    log("drawing scenes")
    drawn = scenes.build(rhyme, seed, log)
    rend = video.Renderer(rhyme, notes, total, INTRO_BEATS, TAIL_BEATS, drawn, seed, gaps)
    for sid, sc in drawn.items():
        scenes.still(sc, rend.stage, t0).save(os.path.join(outdir, f"scene-{sid}.jpg"), quality=90)
    log("rendering video")
    out = os.path.join(outdir, f"{day.isoformat()}-{rhyme['id']}.mp4")
    rend.encode(wav, out, log)
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--rhyme", default=os.environ.get("RHYME", "").strip() or None)
    ap.add_argument("--date", default=None)
    ap.add_argument("--out", default="out")
    ap.add_argument("--no-send", action="store_true")
    ap.add_argument("--style", choices=("2d", "3d"), default=os.environ.get("STYLE", "").strip().lower() or "2d")
    a = ap.parse_args(argv)
    day = dt.date.fromisoformat(a.date) if a.date else dt.datetime.now(IST).date()
    rhyme = by_id(a.rhyme) if a.rhyme else pick(day, a.style)
    if a.style == "3d" and rhyme["id"] not in RHYMES_3D:
        raise SystemExit(f"{rhyme['id']} has no 3D version yet")
    path = make(rhyme, day, a.out, a.style)
    log(f"made {path} ({os.path.getsize(path) / 1e6:.1f} MB)")
    yt_title, desc, tags = youtube_text(rhyme, a.style)
    caption = f"Today's Bee Baa Boo video: {rhyme['title']}. Please check it before uploading."
    details = f"YouTube title:\n{yt_title}\n\nDescription:\n{desc}\n\nTags:\n{tags}\n\nAudience: Yes, it's made for kids."
    if a.no_send:
        log("not uploading or sending (--no-send)")
        print(caption + "\n\n" + details)
        return 0
    if youtube.configured():
        try:
            vid = youtube.upload(path, yt_title, desc, tags)
            p = youtube.privacy()
            log(f"uploaded to YouTube as {p} video {vid}")
            if p == "public":
                caption = f"Today's Bee Baa Boo video: {rhyme['title']}. It's live on YouTube now."
                details = f"Watch it: {youtube.watch_link(vid)}\nEdit it in YouTube Studio: {youtube.studio_link(vid)}\n\n" + details
            else:
                caption = f"Today's Bee Baa Boo video: {rhyme['title']}. It's on YouTube as a {p} video, ready to check."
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
    telegram.send_video(path, caption, details)
    log("sent to Telegram")
    return 0


if __name__ == "__main__":
    sys.exit(main())
