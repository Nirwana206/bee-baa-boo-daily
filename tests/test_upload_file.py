"""The manual upload command for finished videos."""

import beebaaboo.upload_file as up


def test_texts_add_the_label():
    title, desc, tags = up.texts(up.by_id("twinkle"), "3D")
    assert title.startswith("Twinkle Twinkle Little Star 3D | ")
    assert "3d animation" in tags and "#shorts" in desc


def test_upload_and_telegram_link(monkeypatch, tmp_path):
    vid = tmp_path / "v.mp4"
    vid.write_bytes(b"x")
    monkeypatch.setattr(up.youtube, "configured", lambda: True)
    monkeypatch.setattr(up.youtube, "upload", lambda p, t, d, g: "vid9")
    sent = []
    monkeypatch.setattr(up.telegram, "send_text", sent.append)
    monkeypatch.setenv("TELEGRAM_BOT_TOKEN", "1:a")
    monkeypatch.setenv("TELEGRAM_CHAT_ID", "42")
    assert up.main(["--file", str(vid), "--label", "3D"]) == 0
    assert "studio.youtube.com/video/vid9/edit" in sent[0]


def test_refuses_without_secrets(monkeypatch, tmp_path):
    vid = tmp_path / "v.mp4"
    vid.write_bytes(b"x")
    monkeypatch.setattr(up.youtube, "configured", lambda: False)
    assert up.main(["--file", str(vid)]) == 1
