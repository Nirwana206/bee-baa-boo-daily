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
