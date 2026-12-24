"""Every scene of every rhyme draws, animates and keeps its characters on screen."""

import pytest

from beebaaboo import scenes
from beebaaboo.rhymes import RHYMES
from beebaaboo.stage import Stage

# Old MacDonald videos share their drawings, so one animal covers the shared scenes quickly.
# Newer rhymes are 3D only and have no 2D drawings.
IDS = sorted({r["id"] for r in RHYMES if not r["id"].startswith("old-macdonald-") and r["id"] in scenes.BUILDERS}) + [
    "old-macdonald-pig", "old-macdonald-duck"]


@pytest.mark.parametrize("rid", IDS)
def test_scenes_draw_and_move(rid):
    rhyme = next(r for r in RHYMES if r["id"] == rid)
    built = scenes.build(rhyme, 20261214, log=lambda m: None)
    assert set(built) == set(rhyme["scenes"])
    stage = Stage(0.6, 1.0, [(1.0, 0.5), (2.0, 0.5)], 1)
    for sid, sc in built.items():
        assert sc.bg.size == (1080, 1920)
        assert sc.actors, f"{sid} has nobody in it"
        assert sum(a.sing for a in sc.actors) == 1, f"{sid} should have exactly one singer"
        for a in sc.actors:
            w, h = a.sprite.size
            assert -w / 3 < a.x < 1080 + w / 3 and 0 < a.y < 1700, f"{sid}: a character is off screen"
        f1 = stage.draw(sc, sid, 1.2, 1.2, 8.0)
        f2 = stage.draw(sc, sid, 1.5, 1.5, 8.0)
        assert f1.size == (1080, 1920)
        assert f1.tobytes() != f2.tobytes(), f"{sid} doesn't move"


def test_singer_mouth_follows_notes():
    st = Stage(0.5, 2.0, [(2.0, 0.4), (3.0, 1.0)], 1)
    assert st.singing(2.1) and not st.singing(2.45) and not st.singing(1.9) and st.singing(3.5)
