"""Turns animated scenes, timing and audio into a 1080x1920 sing-along video."""

import math
import random
import shutil
import subprocess

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFont

from .rhymes import shown
from .stage import Stage

W, H, FPS = 1080, 1920, 30
FONT = "/usr/share/fonts/truetype/comfortaa/Comfortaa-Bold.ttf"
PANEL_Y = 1450
XFADE = 0.45


def _font(size):
    return ImageFont.truetype(FONT, size)


def _star(cx, cy, r, inner=0.5):
    pts = []
    for i in range(10):
        a = math.radians(-90 + i * 36)
        rr = r if i % 2 == 0 else r * inner
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    return pts


def _glow(r, col=(255, 250, 220)):
    s = r * 8
    yy, xx = np.mgrid[0:s, 0:s] - s / 2
    d = np.sqrt(xx**2 + yy**2)
    a = np.exp(-((d / (r * 1.6)) ** 2)) * 0.5 + np.clip(1 - d / r, 0, 1)
    a += 0.8 * (
        np.exp(-np.abs(xx) / 1.2) * np.exp(-np.abs(yy) / (r * 2.2)) + np.exp(-np.abs(yy) / 1.2) * np.exp(-np.abs(xx) / (r * 2.2))
    )
    im = Image.new("RGBA", (s, s), col + (0,))
    im.putalpha(Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)))
    return im


def _paste(frame, sprite, cx, cy, alpha=1.0):
    if alpha <= 0.01:
        return
    if alpha < 1:
        sprite = sprite.copy()
        sprite.putalpha(sprite.getchannel("A").point(lambda v: int(v * alpha)))
    frame.alpha_composite(sprite, (int(cx - sprite.width / 2), int(cy - sprite.height / 2)))


class Renderer:
    W, H, PANEL_Y, PANEL_X = W, H, PANEL_Y, 50

    def __init__(self, rhyme, notes, total_beats, intro_beats, tail_beats, scenes, seed, gaps=None):
        self.r = rhyme
        self.notes = notes
        self.beat = 60 / rhyme["bpm"]
        self.intro = intro_beats * self.beat
        self.dur = (intro_beats + total_beats + tail_beats) * self.beat
        self.song_end = self.intro + total_beats * self.beat
        self.nfr = int(self.dur * FPS)
        self.scenes = scenes
        spans = []
        for i, n in enumerate(notes):
            if n["pitch"] != "R":
                g = gaps[i] if gaps else 0.95
                spans.append((self.intro + n["start"] * self.beat, n["beats"] * self.beat * g))
        self.stage = Stage(self.beat, self.intro, spans, seed)
        lines = rhyme["lines"]
        self.line_t = []
        for li in range(len(lines)):
            first = next(n for n in notes if n["line"] == li)
            last = [n for n in notes if n["line"] == li][-1]
            self.line_t.append(
                (self.intro + first["start"] * self.beat, self.intro + (last["start"] + last["beats"]) * self.beat)
            )
        # scene segments: consecutive lines that share a picture
        self.segs = []
        for li, line in enumerate(lines):
            st = 0.0 if li == 0 else self.line_t[li][0]
            if self.segs and self.segs[-1][2] == line["scene"]:
                continue
            if self.segs:
                self.segs[-1][1] = st
            self.segs.append([st, self.dur, line["scene"]])
        rnd = random.Random(seed)
        self.moves = [(rnd.choice((1, -1)), rnd.uniform(-1, 1), rnd.uniform(-1, 1)) for _ in self.segs]
        self.dots = {r: _glow(r) for r in (2, 3, 4)}
        self.ball = _glow(6).resize((70, 70))
        self.float = [
            (rnd.uniform(0, self.W), rnd.uniform(0, self.H * 0.75), rnd.choice((2, 3, 3, 4)), rnd.uniform(0, 6.3), rnd.uniform(8, 25))
            for _ in range(14)
        ]
        shade = np.zeros((self.H, self.W, 4), np.uint8)
        a = np.clip((np.arange(self.H) - self.PANEL_Y + 200) / (self.H - self.PANEL_Y + 200), 0, 1) ** 1.5 * 150
        shade[..., 3] = a[:, None].astype(np.uint8)
        self.shade = Image.fromarray(shade, "RGBA")
        self.layouts = [self._layout(li) for li in range(len(lines))]
        self.panel = Image.new("RGBA", (self.W, self.H), (0, 0, 0, 0))
        ImageDraw.Draw(self.panel).rounded_rectangle(
            [self.PANEL_X, self.PANEL_Y, self.W - self.PANEL_X, self.PANEL_Y + 340], 60, fill=(25, 15, 60, 160), outline=(255, 255, 255, 90), width=4
        )
        self.f_brand = _font(44)

    # ---------- lyrics ----------
    def _layout(self, li):
        ln = [n for n in self.notes if n["line"] == li]
        brk = self.r["lines"][li]["brk"]
        rows = [ln[:brk], ln[brk:]] if brk < len(ln) else [ln]
        size = 78
        while True:
            f = _font(size)
            widths = []
            for row in rows:
                widths.append(
                    sum(f.getlength(shown(n["text"])) for n in row)
                    + sum(0 if n["text"].endswith("-") else 22 for n in row[:-1])
                )
            if max(widths) <= self.W - 2 * self.PANEL_X - 70 or size <= 44:
                break
            size -= 4
        pos = []
        top = self.PANEL_Y + (88 if len(rows) == 2 else 150)
        for ri, row in enumerate(rows):
            x = (self.W - widths[ri]) / 2
            for n in row:
                w = f.getlength(shown(n["text"]))
                pos.append((n, x, top + ri * 135, w))
                x += w + (0 if n["text"].endswith("-") else 22)
        return f, pos

    def _lyrics(self, frame, t, li, alpha):
        f, pos = self.layouts[li]
        lay = self.panel.copy()
        d = ImageDraw.Draw(lay)
        hi = Image.new("RGBA", (self.W, self.H), (0, 0, 0, 0))
        dh = ImageDraw.Draw(hi)
        clip = Image.new("L", (self.W, self.H), 0)
        dc = ImageDraw.Draw(clip)
        ball = None
        for k, (n, x, y, w) in enumerate(pos):
            st = self.intro + n["start"] * self.beat
            du = n["beats"] * self.beat
            p = float(np.clip((t - st) / min(du, self.beat * 0.9), 0, 1))
            lift = -10 * math.sin(math.pi * p) if 0 < p < 1 else 0
            d.text((x, y + lift), shown(n["text"]), font=f, fill=(255, 255, 255), stroke_width=5, stroke_fill=(40, 20, 80))
            dh.text((x, y + lift), shown(n["text"]), font=f, fill=(255, 215, 70), stroke_width=5, stroke_fill=(120, 40, 60))
            if p > 0:
                dc.rectangle([x - 6, y - 20, x + w * p + (6 if p >= 1 else 0), y + 110], fill=255)
            if st <= t < st + du:
                q = (t - st) / du
                nxt = pos[k + 1] if k + 1 < len(pos) else None
                if nxt and nxt[2] == y:
                    bx = x + w / 2 + (nxt[1] + nxt[3] / 2 - x - w / 2) * q
                    by = y - 34 - 55 * math.sin(math.pi * q)
                else:
                    bx, by = x + w / 2, y - 34 - 20 * abs(math.sin(math.pi * q * 2))
                ball = (bx, by)
        lay.paste(hi, (0, 0), ImageChops.multiply(clip, hi.getchannel("A")))
        if ball:
            lay.alpha_composite(self.ball, (int(ball[0] - 35), int(ball[1] - 35)))
            ImageDraw.Draw(lay).polygon(_star(ball[0], ball[1], 16), fill=(255, 230, 110))
        if alpha < 1:
            lay.putalpha(lay.getchannel("A").point(lambda v: int(v * alpha)))
        frame.alpha_composite(lay)

    # ---------- pictures ----------
    def _view(self, si, t):
        """The scene for segment si at time t, with a slow camera push."""
        st, en, sid = self.segs[si]
        img = self.stage.draw(self.scenes[sid], sid, t, max(0.0, t - st), max(en - st, 0.1))
        dirn, px, py = self.moves[si]
        p = float(np.clip((t - st) / max(en - st, 0.1), 0, 1))
        p = p * p * (3 - 2 * p) * 0.6 + p * 0.4
        z = 1.0 + 0.055 * (p if dirn > 0 else 1 - p)
        bt = (t - self.intro) / self.beat
        if 0 <= bt and t < self.song_end:
            z += 0.004 * math.exp(-4 * (bt % 1))  # tiny pulse on the beat
        cw, ch = self.W / z, self.H / z
        cx = self.W / 2 + (self.W - cw) / 2 * px * (p - 0.5) * 1.6
        cy = self.H / 2 + (self.H - ch) / 2 * py * (p - 0.5) * 1.6
        box = (cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2)
        return img.resize((self.W, self.H), Image.BILINEAR, box=box)

    def _title(self, frame, t):
        a = float(np.clip((self.intro + self.beat - t) / self.beat, 0, 1))
        if a <= 0:
            return
        d = ImageDraw.Draw(frame)
        words = self.r["title"].split(" (")[0].split()
        rows, cur = [], ""
        f = _font(96)
        for w in words:
            if f.getlength((cur + " " + w).strip()) > self.W - 2 * self.PANEL_X - 60 and cur:
                rows.append(cur)
                cur = w
            else:
                cur = (cur + " " + w).strip()
        rows.append(cur)
        y0 = self.PANEL_Y + 40 + (2 - len(rows)) * 60
        for j, txt in enumerate(rows):
            p = float(np.clip((t - j * 0.18) / 0.45, 0, 1))
            s = 1 + 0.25 * math.sin(math.pi * p) * (1 - p)
            fs = _font(int(96 * s))
            al = int(255 * a * p)
            d.text(
                ((self.W - fs.getlength(txt)) / 2, y0 + j * 120),
                txt,
                font=fs,
                fill=(255, 225, 90, al),
                stroke_width=7,
                stroke_fill=(90, 30, 90, al),
            )

    def _end(self, frame, t):
        p = float(np.clip(t / 0.5, 0, 1))
        d = ImageDraw.Draw(frame)
        for j, txt in enumerate(("Bye bye!", "Sing again soon!")):
            fs = _font(96 if j == 0 else 70)
            bounce = 18 * math.sin(p * math.pi)
            d.text(
                ((self.W - fs.getlength(txt)) / 2, self.PANEL_Y + 60 + j * 130 - bounce),
                txt,
                font=fs,
                fill=(255, 225, 90, int(255 * p)),
                stroke_width=7,
                stroke_fill=(90, 30, 90, int(255 * p)),
            )

    def frame(self, fi):
        t = fi / FPS
        si = max(i for i, s in enumerate(self.segs) if s[0] <= t)
        frame = self._view(si, t)
        if si > 0 and t < self.segs[si][0] + XFADE:
            a = (t - self.segs[si][0]) / XFADE
            frame = Image.blend(self._view(si - 1, t), frame, float(np.clip(a, 0, 1)))
        for x, y, r, ph, sp in self.float:  # sparkles drifting up
            yy = (y - t * sp) % (self.H * 0.8)
            _paste(frame, self.dots[r], x + 12 * math.sin(t * 0.7 + ph), yy, 0.25 + 0.55 * (0.5 + 0.5 * math.sin(t * 3 + ph)))
        frame.alpha_composite(self.shade)
        first = self.line_t[0][0]
        if t < first + self.beat:
            self._title(frame, t)
        if first - 0.25 <= t < self.song_end + 0.05:
            li = 0
            for k, (st, _) in enumerate(self.line_t):
                if t >= st - 0.05:
                    li = k
            a = min(np.clip((t - first + 0.25) / 0.3, 0, 1), np.clip((self.song_end + 0.05 - t) / 0.3, 0, 1))
            self._lyrics(frame, t, li, float(a))
        if t >= self.song_end:
            self._end(frame, t - self.song_end)
        d = ImageDraw.Draw(frame)
        d.rounded_rectangle([40, 60, 390, 140], 40, fill=(255, 210, 80, 235))
        d.text((70, 76), "Bee Baa Boo", font=self.f_brand, fill=(90, 40, 90))
        return frame.convert("RGB")

    def encode(self, audio_wav, out, log=print):
        ffmpeg = shutil.which("ffmpeg")
        if not ffmpeg:
            raise RuntimeError("ffmpeg is not installed")
        p = subprocess.Popen(  # noqa: S603 - fixed arguments
            [
                ffmpeg,
                "-y",
                "-loglevel",
                "error",
                "-f",
                "rawvideo",
                "-pix_fmt",
                "rgb24",
                "-s",
                f"{self.W}x{self.H}",
                "-r",
                str(FPS),
                "-i",
                "-",
                "-i",
                audio_wav,
                "-c:v",
                "libx264",
                "-preset",
                "medium",
                "-crf",
                "19",
                "-pix_fmt",
                "yuv420p",
                "-c:a",
                "aac",
                "-b:a",
                "192k",
                "-ar",
                "48000",
                "-movflags",
                "+faststart",
                "-shortest",
                out,
            ],
            stdin=subprocess.PIPE,
        )
        for fi in range(self.nfr):
            p.stdin.write(self.frame(fi).tobytes())
            if fi % 300 == 0:
                log(f"frame {fi}/{self.nfr}")
        p.stdin.close()
        if p.wait() != 0:
            raise RuntimeError("ffmpeg failed")
