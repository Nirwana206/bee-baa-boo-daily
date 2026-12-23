import pytest

from beebaaboo import music
from beebaaboo.rhymes import RHYMES, by_id, parse


@pytest.mark.parametrize("rhyme", RHYMES, ids=lambda r: r["id"])
def test_rhyme_is_well_formed(rhyme):
    notes, total = parse(rhyme)
    secs = total * 60 / rhyme["bpm"]
    assert 15 <= secs <= 60
    assert rhyme["key"] in music.KEYS
    for line in rhyme["lines"]:
        assert line["scene"] in rhyme["scenes"]
        n = len(line["notes"].split())
        assert 1 <= line["brk"] <= n
    for n in notes:
        assert n["ph"] and n["text"]
        assert n["beats"] > 0
        if n["pitch"] != "R":
            assert 200 < music.freq(n["pitch"]) < 600  # comfortable for the voice


def test_ids_unique_and_lookup():
    ids = [r["id"] for r in RHYMES]
    assert len(ids) == len(set(ids))
    assert by_id("twinkle")["title"].startswith("Twinkle")
    with pytest.raises(KeyError):
        by_id("nope")


def test_harmony_twinkle_starts_and_ends_home():
    r = by_id("twinkle")
    notes, total = parse(r)
    ch = music.harmonize(notes, r["key"], r["window"], total)
    assert ch[0][2] == "I" and ch[-1][2] == "I"
    assert {c for _, _, c in ch} <= {"I", "IV", "V", "vi"}
    assert sum(ln for _, ln, _ in ch) == pytest.approx(total)
