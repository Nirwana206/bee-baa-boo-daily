"""Make today's nursery rhyme video and send it to Telegram.

python -m beebaaboo.daily [--rhyme twinkle] [--date 2026-12-14] [--out out] [--style 3d] [--voice chiaki] [--no-send]
With --no-send it writes out/meta.json for beebaaboo.publish, which uploads and sends from a separate job.
"""

import argparse
import datetime as dt
import json
import os
import random
import subprocess
import sys
import time

import soundfile as sf

from . import chiaki, music, publish, scenes, singer, video
from .plan import pick
from .rhymes import RHYMES, by_id, parse, shown, splits_word
from .threed import RHYMES_3D

INTRO_BEATS, TAIL_BEATS = 4, 4
IST = dt.timezone(dt.timedelta(hours=5, minutes=30))


def log(msg):
    print(f"[{time.strftime('%H:%M:%S')}] {msg}", flush=True)


def lyrics(rhyme):
    """The words of the song, one sung line per row."""
    notes, _ = parse(rhyme)
    rows = []
    for li in range(len(rhyme["lines"])):
        row = ""
        for n in (n for n in notes if n["line"] == li and n["pitch"] != "R"):
            row += shown(n["text"]) + ("" if n["text"].endswith("-") else " ")
        rows.append(row.strip())
    return "\n".join(rows)


def youtube_text(rhyme, style="2d", voice="kokoro"):
    """Title, description and tags written for parents searching for the rhyme. Nothing in them names another channel."""
    name = rhyme["title"]
    song = name.split(" (")[0]
    animal = name.split(" (")[1].rstrip(")").lower() if " (" in name else ""
    kind = "3D Nursery Rhymes" if style == "3d" else "Nursery Rhymes"
    yt_title = f"{name} | {kind} for Kids | Bee Baa Boo #shorts"
    intro = f"Sing along to {song} with Bee Baa Boo!"
    if animal:
        intro += f" This is the {animal} verse, with its farm sounds."
    if style == "3d":
        intro += " Our own 3D characters act out the song."
    desc = (
        f"{intro} The words light up as they are sung, so toddlers and preschoolers can follow along and learn "
        f"the song.\n\n"
        f"Lyrics:\n{lyrics(rhyme)}\n\n"
        f"New nursery rhymes and kids songs on Bee Baa Boo. Subscribe to sing along with us!\n\n"
        f"#nurseryrhymes #kidssongs #toddlersongs #{''.join(song.lower().split())} #shorts"
    )
    if voice == "chiaki":
        desc += f"\n\n{chiaki.CREDIT}"
    tags = [song.lower(), f"{song.lower()} song", f"{song.lower()} nursery rhyme", "nursery rhymes", "nursery rhymes for kids",
            "kids songs", "songs for toddlers", "toddler songs", "baby songs", "preschool songs", "sing along",
            "songs with lyrics", "bee baa boo"]
    if animal:
        tags += [f"{animal} song", "farm animals song", "animal sounds"]
    if style == "3d":
        tags += ["3d nursery rhymes", "3d animation for kids", "3d cartoon"]
    return yt_title, desc, ", ".join(tags)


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


def render_3d(rhyme, frames_dir, fps, wide=False):
    """Renders the 3D frames in a separate Blender (bpy) process."""
    cmd = [sys.executable, "-m", "beebaaboo.threed.render", "--rhyme", rhyme["id"], "--out", frames_dir, "--fps", str(fps)]
    if wide:
        cmd.append("--wide")
    subprocess.run(cmd, check=True)  # noqa: S603 - fixed arguments


def make(rhyme, day, outdir, style="2d", voice="kokoro", wide=False):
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
    log(f"singing {rhyme['title']} ({len(syl)} notes) with {voice}")
    if voice == "chiaki":
        lead = chiaki.sing(rhyme, notes, INTRO_BEATS, log, sr_out=music.SR)
    else:
        lead = singer.sing(syl, voice="af_heart", formant=1.07)
    tr, secs = music.backing(rhyme, notes, total, INTRO_BEATS, TAIL_BEATS)
    raw = os.path.join(outdir, "audio-mix.wav")
    if voice == "chiaki":
        mixed = music.mix(tr, secs, lead, lead_sr=music.SR, clear=True)
    else:
        mixed = music.mix(tr, secs, lead)
    sf.write(raw, mixed, music.SR, subtype="FLOAT")
    wav = os.path.join(outdir, "audio.wav")
    music.master(raw, wav)
    if style == "3d":
        from .video3d import Renderer3D

        fps3d = int(os.environ.get("FPS3D", 24))
        frames = os.path.join(outdir, "frames3d")
        log("rendering 3D frames")
        render_3d(rhyme, frames, fps3d, wide)
        rend = Renderer3D(frames, fps3d, rhyme, notes, total, INTRO_BEATS, TAIL_BEATS, {}, seed, gaps, wide=wide)
        for k, tt in enumerate((t0 + 2 * beat, rend.song_end - 6 * beat)):
            rend.frame(int(tt * video.FPS)).save(os.path.join(outdir, f"scene-3d-{k}.jpg"), quality=90)
        log("putting lyrics on and encoding")
        out = os.path.join(outdir, f"{day.isoformat()}-{rhyme['id']}-3d{'-wide' if wide else ''}.mp4")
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
    ap.add_argument("--wide", action="store_true", default=os.environ.get("WIDE3D", "") == "1",
                    help="16:9 3D, for joining into a long video")
    ap.add_argument("--style", choices=("2d", "3d"), default=os.environ.get("STYLE", "").strip().lower() or "2d")
    ap.add_argument("--voice", choices=("kokoro", "chiaki"), default=os.environ.get("VOICE", "").strip().lower() or "kokoro")
    a = ap.parse_args(argv)
    day = dt.date.fromisoformat(a.date) if a.date else dt.datetime.now(IST).date()
    rhyme = by_id(a.rhyme) if a.rhyme else pick(day, a.style)
    if a.style == "3d" and rhyme["id"] not in RHYMES_3D:
        raise SystemExit(f"{rhyme['id']} has no 3D version yet")
    if a.voice == "chiaki" and not chiaki.available():
        raise SystemExit("CHiAKi is not set up (OPENUTAU_CLI and CHIAKI_SINGER)")
    path = make(rhyme, day, a.out, a.style, a.voice, a.wide and a.style == "3d")
    log(f"made {path} ({os.path.getsize(path) / 1e6:.1f} MB)")
    yt_title, desc, tags = youtube_text(rhyme, a.style, a.voice)
    meta = {"video": os.path.basename(path), "rhyme": rhyme["id"], "title": rhyme["title"], "yt_title": yt_title, "desc": desc,
            "tags": tags}
    with open(os.path.join(a.out, "meta.json"), "w") as f:
        json.dump(meta, f, ensure_ascii=False, indent=1)
    if a.no_send:
        log("not uploading or sending (--no-send); meta.json is ready for beebaaboo.publish")
        return 0
    return publish.publish(path, meta)


if __name__ == "__main__":
    sys.exit(main())
