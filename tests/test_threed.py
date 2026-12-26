"""The 3D rhyme list and timing (no Blender needed)."""

from beebaaboo import daily
from beebaaboo.rhymes import RHYMES, by_id
from beebaaboo.threed import RHYMES_3D
from beebaaboo.threed.render import segments, timing


def test_every_rhyme_has_3d():
    assert sorted(RHYMES_3D) == sorted(r["id"] for r in RHYMES)


def test_3d_timing_matches_the_song():
    beat, intro, dur, spans, line_t, song_end = timing(by_id("twinkle"))
    assert abs(dur - 28.0) < 0.05 and abs(intro - 4 * beat) < 1e-9
    assert line_t == sorted(line_t) and len(line_t) == 6
    assert all(intro <= st < song_end for st, _ in spans)


def test_segments_cover_the_whole_video():
    r = by_id("twinkle")
    beat, intro, dur, spans, line_t, song_end = timing(r)
    shots = {k: [k] for k in {ln["scene"] for ln in r["lines"]} | {"intro", "end"}}
    segs = segments(r, line_t, song_end, dur, shots)
    assert segs[0][0] == 0.0 and abs(segs[-1][1] - dur) < 1e-9
    assert all(abs(a[1] - b[0]) < 1e-9 for a, b in zip(segs, segs[1:]))
    assert segs[0][2] == "intro" and segs[-1][2] == "end"


def test_3d_title_and_pick():
    title, _, tags = daily.youtube_text(by_id("baa-baa"), "3d")
    assert title.startswith("Baa Baa Black Sheep | 3D Nursery Rhymes for Kids |") and "3d nursery rhymes" in tags
    assert len(title) <= 100 and len(tags) <= 500
    import datetime as dt

    assert daily.pick(dt.date(2026, 12, 24), "3d")["id"] in RHYMES_3D


def test_pick_gives_different_videos_each_slot():
    import datetime as dt

    day = dt.date(2026, 12, 25)
    ids = [daily.pick(day, "3d", k, 10)["id"] for k in range(10)]
    assert len(set(ids)) == 10
    assert daily.pick(day, "3d") == daily.pick(day, "3d", 0, 1)
    import pytest
    with pytest.raises(ValueError):
        daily.pick(day, "3d", 0, len(RHYMES_3D) + 1)


def test_plan_file_wins_and_has_no_repeats(tmp_path):
    import datetime as dt
    import json

    from beebaaboo import plan

    f = tmp_path / "plan.json"
    f.write_text(json.dumps({"2026-12-25": ["baa-baa", "twinkle"]}))
    assert plan.rhymes_for(dt.date(2026, 12, 25), "3d", 10, str(f)) == ["baa-baa", "twinkle"]
    assert len(plan.rhymes_for(dt.date(2026, 12, 26), "3d", 3, str(f))) == 3
    assert plan.planned(dt.date(2026, 12, 24)) is not None  # the real plan.json reads cleanly


def test_compilation_joins_with_chapters(tmp_path):
    import datetime as dt
    import json
    import shutil
    import subprocess

    import pytest

    from beebaaboo import compilation

    if not shutil.which("ffmpeg"):
        pytest.skip("no ffmpeg")
    for r in ("twinkle", "baa-baa", "old-macdonald-cow"):
        d = tmp_path / "parts" / r
        d.mkdir(parents=True)
        subprocess.run(["ffmpeg", "-loglevel", "error", "-f", "lavfi", "-i", "color=c=blue:s=64x36:d=12:r=30", "-f", "lavfi",
                        "-i", "sine=d=12", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest",
                        str(d / "v.mp4")], check=True)
        (d / "meta.json").write_text(json.dumps({"video": "v.mp4", "rhyme": r, "title": by_id(r)["title"]}))
    path, meta = compilation.join(str(tmp_path / "parts"), str(tmp_path / "out"), dt.date(2026, 12, 24))
    assert abs(compilation.duration(path) - 36) < 1
    assert "0:00 Twinkle Twinkle Little Star\n0:12 Baa Baa Black Sheep\n0:24 Old MacDonald" in meta["desc"]
    assert "#shorts" not in meta["yt_title"] + meta["desc"] and len(meta["yt_title"]) <= 100 and "CHiAKi" in meta["desc"]


def test_plan_never_over_ten_a_day():
    import json

    from beebaaboo import plan

    with open(plan.PLAN) as f:
        days = json.load(f)
    assert all(len(ids) <= plan.MAX_PER_DAY for ids in days.values())
    seen = [r for ids in days.values() for r in ids]
    assert len(seen) - len(set(seen)) <= 2  # only the two Dec 25 retries repeat
