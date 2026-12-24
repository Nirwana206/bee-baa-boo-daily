"""CHiAKi score building, the credit line and the separate publish step (no OpenUtau needed)."""

import json

from beebaaboo import chiaki, daily, publish
from beebaaboo.rhymes import RHYMES, by_id, parse


def test_score_puts_words_on_first_syllable_and_plus_on_the_rest():
    r = by_id("twinkle")
    notes, _ = parse(r)
    sc = chiaki.score(r, notes, 4, "/vb/Chiaki")
    assert sc["bpm"] == r["bpm"] and sc["start"] == 4 * 480 and sc["singer"] == "/vb/Chiaki"
    lyr = [n[0] for n in sc["notes"] if isinstance(n, list)]
    assert lyr[:7] == ["twinkle", "+", "twinkle", "+", "little", "+", "star"]
    assert sum(n[2] if isinstance(n, list) else n["rest"] for n in sc["notes"]) == sum(int(n["beats"] * 480) for n in notes)


def test_every_rhyme_scores_and_spells_letters_as_words():
    for r in RHYMES:
        notes, _ = parse(r)
        sc = chiaki.score(r, notes, 4)
        assert len(sc["notes"]) == len(notes)
        assert all(n[0] and n[0] == n[0].lower() for n in sc["notes"] if isinstance(n, list))
    notes, _ = parse(by_id("old-macdonald-cow"))
    lyr = [n[0] for n in chiaki.score(by_id("old-macdonald-cow"), notes, 4)["notes"] if isinstance(n, list)]
    assert ["ee", "eye", "ee", "eye", "oh"] == lyr[7:12]


def test_upbeat_tempos():
    assert all(116 <= r["bpm"] <= 130 for r in RHYMES)


def test_chiaki_credit_in_description():
    _, desc, _ = daily.youtube_text(by_id("twinkle"), "3d", "chiaki")
    assert "CHiAKi (千亞紀)" in desc
    _, desc, _ = daily.youtube_text(by_id("twinkle"), "3d", "kokoro")
    assert "CHiAKi" not in desc


def test_no_send_writes_meta_and_publish_reads_it(monkeypatch, tmp_path):
    vid = tmp_path / "2026-12-24-twinkle-3d.mp4"
    vid.write_bytes(b"\x00" * 10)
    monkeypatch.setattr(daily, "make", lambda rhyme, day, out, style="2d", voice="kokoro", wide=False: str(vid))
    monkeypatch.setattr(daily.chiaki, "available", lambda: True)
    assert daily.main(["--rhyme", "twinkle", "--out", str(tmp_path), "--style", "3d", "--voice", "chiaki", "--no-send"]) == 0
    meta = json.loads((tmp_path / "meta.json").read_text())
    assert meta["video"] == vid.name and "CHiAKi" in meta["desc"] and meta["yt_title"].startswith("Twinkle Twinkle Little Star | 3D Nursery Rhymes")
    sent = {}
    monkeypatch.setattr(publish.youtube, "configured", lambda: False)
    monkeypatch.setattr(publish.telegram, "send_video", lambda p, c, d, *wh: sent.update(path=p, details=d))
    monkeypatch.setenv("TELEGRAM_BOT_TOKEN", "1:a")
    assert publish.main(["--meta", str(tmp_path / "meta.json")]) == 0
    assert sent["path"] == str(vid) and "CHiAKi" in sent["details"]
