import json
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs, urlparse

from beebaaboo import channel_stats


class Fake(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def do_GET(self):
        u = urlparse(self.path)
        q = parse_qs(u.query)
        assert q["key"] == ["k"]
        if u.path.endswith("/channels"):
            body = {
                "items": [
                    {
                        "snippet": {"title": "Bee Baa Boo"},
                        "statistics": {"subscriberCount": "12", "viewCount": "300", "videoCount": "2"},
                        "contentDetails": {"relatedPlaylists": {"uploads": "UUabc"}},
                    }
                ]
            }
        elif u.path.endswith("/playlistItems"):
            body = {"items": [{"contentDetails": {"videoId": "a"}}, {"contentDetails": {"videoId": "b"}}]}
        else:
            body = {
                "items": [
                    {"id": "a", "snippet": {"title": "Twinkle", "publishedAt": "2026-12-23"}, "statistics": {"viewCount": "100"}},
                    {"id": "b", "snippet": {"title": "Baa Baa", "publishedAt": "2026-12-24"}, "statistics": {"viewCount": "200"}},
                ]
            }
        data = json.dumps(body).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(data)


def test_stats_file_and_summary(tmp_path, monkeypatch):
    srv = HTTPServer(("127.0.0.1", 0), Fake)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    monkeypatch.setattr(channel_stats, "API", f"http://127.0.0.1:{srv.server_port}/youtube/v3")
    monkeypatch.setenv("YT_API_KEY", "k")
    monkeypatch.setenv("YT_CHANNEL_ID", "UCabc")
    out = tmp_path / "stats" / "channel.json"
    out.parent.mkdir()
    out.write_text(json.dumps({"subscribers": 10, "views": 250, "videos": [{"id": "a", "views": 90}]}))
    channel_stats.main(["--out", str(out), "--no-telegram"])
    s = json.loads(out.read_text())
    srv.shutdown()
    assert s["subscribers"] == 12 and s["prevSubscribers"] == 10 and s["prevViews"] == 250
    assert [v["id"] for v in s["videos"]] == ["b", "a"]
    assert s["videos"][0]["prevViews"] is None and s["videos"][1]["prevViews"] == 90
    text = channel_stats.summary(s)
    assert "Subscribers: 12 (+2)" in text and "Twinkle: 100 (+10)" in text and "Baa Baa: 200 (new)" in text


def test_channel_id_from_known_video(monkeypatch):
    calls = []

    def fake_get(path, params, token=None):
        calls.append((path, params))
        return {"items": [{"snippet": {"channelId": "UCxyz_123"}}]} if params["id"] == "v2" else {"items": []}

    monkeypatch.setattr(channel_stats, "_get", fake_get)
    monkeypatch.delenv("YT_CHANNEL_ID", raising=False)
    monkeypatch.setenv("YT_KNOWN_VIDEO_IDS", "v1, v2")
    assert channel_stats.channel_id(None) == "UCxyz_123"
    assert [c[1]["id"] for c in calls] == ["v1", "v2"]
