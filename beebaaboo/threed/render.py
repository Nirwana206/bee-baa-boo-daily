"""Render a rhyme's 3D frames with Blender (bpy, Cycles on CPU).

python -m beebaaboo.threed.render --rhyme twinkle --out frames/ [--res 810 --samples 6 --fps 24 --threads 0 --frames 10,200]
Writes f0001.png ... one per frame, 9:16, timed to the same song the 2D pipeline sings.
"""

import argparse
import os
import sys
import time

from ..rhymes import by_id, parse

INTRO_BEATS, TAIL_BEATS = 4, 4


def note_gaps(notes):
    gaps = []
    for i, n in enumerate(notes):
        nxt = notes[i + 1] if i + 1 < len(notes) else None
        gaps.append(0.86 if (nxt is None or nxt["line"] != n["line"] or n["beats"] >= 2) else 0.985)
    return gaps


def timing(rhyme):
    notes, total = parse(rhyme)
    beat = 60 / rhyme["bpm"]
    intro = INTRO_BEATS * beat
    gaps = note_gaps(notes)
    spans = [(intro + n["start"] * beat, n["beats"] * beat * g) for n, g in zip(notes, gaps) if n["pitch"] != "R"]
    line_t = []
    for li in range(len(rhyme["lines"])):
        first = next(n for n in notes if n["line"] == li)
        line_t.append(intro + first["start"] * beat)
    song_end = intro + total * beat
    dur = (INTRO_BEATS + total + TAIL_BEATS) * beat
    return beat, intro, dur, spans, line_t, song_end


def segments(rhyme, line_t, song_end, dur, shots):
    """(start, end, shot) for the intro, each run of lines sharing a scene, and the ending."""
    segs, used = [], {}
    segs.append([0.0, line_t[0], shots["intro"][0]])
    prev = None
    for li, line in enumerate(rhyme["lines"]):
        sc = line["scene"]
        if sc == prev:
            continue
        k = used.get(sc, 0)
        used[sc] = k + 1
        opts = shots[sc]
        segs[-1][1] = line_t[li]
        segs.append([line_t[li], dur, opts[k % len(opts)]])
        prev = sc
    if "end" in shots:
        segs[-1][1] = song_end
        segs.append([song_end, dur, shots["end"][0]])
    return [s for s in segs if s[1] - s[0] > 0.05]


def build(rhyme_id, res, samples, fps, threads, out, wide=False):
    from . import kit, sets  # imports bpy, which makes mathutils importable
    from mathutils import Vector

    rhyme = by_id(rhyme_id)
    beat, intro, dur, spans, line_t, song_end = timing(rhyme)
    sc = kit.setup(res, samples, fps, threads, out, wide)
    ctx = kit.Ctx(fps, beat, intro, dur, spans, line_t)
    M = kit.common()
    fn, variant = sets.SETS[rhyme_id]
    shots = fn(ctx, M, variant)
    cams = []
    for i, (st, en, (lens, e0, t0, e1, t1)) in enumerate(segments(rhyme, line_t, song_end, dur, shots)):
        cd = kit.bpy.data.cameras.new(f"cam{i}")
        cd.lens, cd.sensor_fit, cd.sensor_height, cd.shift_y = lens * (1.12 if wide else 1), "VERTICAL", 36, -0.08
        cd.clip_start, cd.clip_end = 0.05, 200
        cam = kit.link(kit.bpy.data.objects.new(f"cam{i}", cd))
        f0, f1 = max(1, int(st * fps) + 1), int(en * fps) + 1
        for f in list(range(f0, f1 + 1, 2)) + [f1]:
            p = kit.smooth((f - f0) / max(1, f1 - f0))
            eye = Vector(e0).lerp(Vector(e1), p)
            d = Vector(t0).lerp(Vector(t1), p) - eye
            cam.location = eye
            cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
            cam.keyframe_insert("location", frame=f)
            cam.keyframe_insert("rotation_euler", frame=f)
        m = sc.timeline_markers.new(f"shot{i}", frame=f0)
        m.camera = cam
        cams.append(cam)
    sc.camera = cams[0]
    for f in range(1, ctx.nfr + 1):
        t = ctx.t(f)
        for fn_ in ctx.anims:
            fn_(f, t)
    sc.frame_start, sc.frame_end = 1, ctx.nfr
    return sc, ctx


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--rhyme", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--res", type=int, default=int(os.environ.get("RES3D", 720)))
    ap.add_argument("--samples", type=int, default=int(os.environ.get("SAMPLES3D", 4)))
    ap.add_argument("--fps", type=int, default=int(os.environ.get("FPS3D", 24)))
    ap.add_argument("--threads", type=int, default=0)
    ap.add_argument("--frames", default="", help="comma list of frames to render instead of all")
    ap.add_argument("--blend", default="")
    ap.add_argument("--wide", action="store_true", default=os.environ.get("WIDE3D", "") == "1", help="16:9 instead of 9:16")
    a = ap.parse_args(argv)
    out = os.path.join(os.path.abspath(a.out), "")
    os.makedirs(out, exist_ok=True)
    t0 = time.time()
    sc, ctx = build(a.rhyme, a.res, a.samples, a.fps, a.threads, out, a.wide)
    print(f"[3d] built {a.rhyme}: {ctx.nfr} frames in {time.time() - t0:.0f}s", flush=True)
    import bpy

    if a.blend:
        bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(a.blend))
    t1 = time.time()
    if a.frames:
        for f in [int(x) for x in a.frames.split(",")]:
            sc.frame_set(f)
            sc.render.filepath = out + f"f{f:04d}.png"
            bpy.ops.render.render(write_still=True)
        n = len(a.frames.split(","))
    else:
        bpy.ops.render.render(animation=True)
        n = ctx.nfr
    print(f"[3d] rendered {n} frames in {time.time() - t1:.0f}s ({(time.time() - t1) / n:.2f}s per frame)", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
