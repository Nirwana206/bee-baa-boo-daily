"""The Telegram client against a local fake server."""

import threading
from http.server import BaseHTTPRequestHandler, HTTPServer


class Fake:
    def __init__(self, handler):
        self.calls = []
        outer = self

        class H(BaseHTTPRequestHandler):
            def do_POST(self):
                body = self.rfile.read(int(self.headers["Content-Length"]))
                outer.calls.append((self.path, self.headers, body))
                code, ctype, out, *extra = handler(self.path, body)
                self.send_response(code)
                self.send_header("Content-Type", ctype)
                for k, v in (extra[0] if extra else {}).items():
                    self.send_header(k, v)
                self.end_headers()
                self.wfile.write(out)

            do_PUT = do_POST

            def log_message(self, *a):
                pass

        self.srv = HTTPServer(("127.0.0.1", 0), H)
        threading.Thread(target=self.srv.serve_forever, daemon=True).start()
        self.url = f"http://127.0.0.1:{self.srv.server_port}"

    def close(self):
        self.srv.shutdown()


def test_telegram_sends_video_then_details(monkeypatch, tmp_path):
    fake = Fake(lambda path, body: (200, "application/json", b'{"ok": true, "result": {}}'))
    monkeypatch.setenv("TELEGRAM_API", fake.url)
    monkeypatch.setenv("TELEGRAM_BOT_TOKEN", "123:abc")
    monkeypatch.setenv("TELEGRAM_CHAT_ID", "42")
    import importlib

    import beebaaboo.telegram as tg

    importlib.reload(tg)
    vid = tmp_path / "v.mp4"
    vid.write_bytes(b"\x00" * 1000)
    tg.send_video(str(vid), "cap", "details")
    assert [c[0] for c in fake.calls] == ["/bot123:abc/sendVideo", "/bot123:abc/sendMessage"]
    assert b'name="chat_id"\r\n\r\n42' in fake.calls[0][2] and b'filename="v.mp4"' in fake.calls[0][2]
    fake.close()


def test_youtube_uploads_private_made_for_kids(monkeypatch, tmp_path):
    import json

    seen = {}
    holder = {}

    def handler(path, body):
        if path == "/token":
            seen["token"] = body
            return 200, "application/json", b'{"access_token": "at-1", "expires_in": 3600}'
        if path.startswith("/upload?"):
            seen["meta"] = json.loads(body)
            return 200, "application/json", b"{}", {"Location": holder["url"] + "/session/1"}
        return 200, "application/json", b'{"id": "vid123"}'

    fake = Fake(handler)
    holder["url"] = fake.url
    monkeypatch.setenv("YT_TOKEN_URL", fake.url + "/token")
    monkeypatch.setenv("YT_UPLOAD_URL", fake.url + "/upload")
    for k, v in (("YT_CLIENT_ID", "cid"), ("YT_CLIENT_SECRET", "csecret"), ("YT_REFRESH_TOKEN", "rt")):
        monkeypatch.setenv(k, v)
    import importlib

    import beebaaboo.youtube as yt

    importlib.reload(yt)
    assert yt.configured()
    vid = tmp_path / "v.mp4"
    vid.write_bytes(b"\x01" * 2048)
    assert yt.upload(str(vid), "Title", "Desc", "a, b") == "vid123"
    assert b"grant_type=refresh_token" in seen["token"] and b"refresh_token=rt" in seen["token"]
    assert seen["meta"]["status"] == {"privacyStatus": "private", "selfDeclaredMadeForKids": True, "embeddable": True}
    assert seen["meta"]["snippet"]["tags"] == ["a", "b"]
    put = [c for c in fake.calls if c[0] == "/session/1"]
    assert len(put) == 1 and len(put[0][2]) == 2048 and put[0][1]["Authorization"] == "Bearer at-1"
    assert yt.studio_link("vid123") == "https://studio.youtube.com/video/vid123/edit"
    fake.close()


def test_youtube_skipped_without_secrets(monkeypatch):
    for k in ("YT_CLIENT_ID", "YT_CLIENT_SECRET", "YT_REFRESH_TOKEN"):
        monkeypatch.delenv(k, raising=False)
    import beebaaboo.youtube as yt

    assert not yt.configured()


def test_daily_still_sends_telegram_when_youtube_fails(monkeypatch, tmp_path):
    from beebaaboo import daily

    vid = tmp_path / "v.mp4"
    vid.write_bytes(b"\x00" * 10)
    sent = {}
    monkeypatch.setattr(daily, "make", lambda rhyme, day, out: str(vid))
    monkeypatch.setattr(daily.youtube, "configured", lambda: True)

    def boom(*a, **k):
        raise RuntimeError("quota")

    monkeypatch.setattr(daily.youtube, "upload", boom)
    monkeypatch.setattr(daily.telegram, "send_video", lambda p, c, d: sent.update(path=p, details=d))
    monkeypatch.setenv("TELEGRAM_BOT_TOKEN", "123:abc")
    assert daily.main(["--rhyme", "twinkle", "--out", str(tmp_path)]) == 0
    assert sent["path"] == str(vid) and "upload this one by hand" in sent["details"]
