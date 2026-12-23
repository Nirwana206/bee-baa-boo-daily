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
                code, ctype, out = handler(self.path, body)
                self.send_response(code)
                self.send_header("Content-Type", ctype)
                self.end_headers()
                self.wfile.write(out)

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
