"""Animated scenes: a drawn background, moving characters, a foreground layer and little effects."""

import math
import random
from dataclasses import dataclass, field

import numpy as np
from PIL import Image, ImageDraw

from . import cast

W, H = 1080, 1920


@dataclass
class Actor:
    sprite: cast.Sprite
    x: float
    y: float
    motion: str = "bounce"  # bounce, sway, float, walk, rock, pulse, swim, fall, still, hop, spin
    amp: float = 1.0
    phase: float = 0.0  # in beats
    sing: bool = False
    shadow: bool = True
    to: tuple = None  # walk/swim target (x, y)
    flip: bool = False
    blink: float = 0.0
    front: bool = False  # drawn above the foreground layer


@dataclass
class Scene:
    bg: Image.Image
    actors: list = field(default_factory=list)
    fg: Image.Image = None
    fx: list = field(default_factory=list)  # (kind, params)


def _pad(img, n=24):
    out = Image.new("RGBA", (img.width + n * 2, img.height + n * 2), (0, 0, 0, 0))
    out.paste(img, (n, n))
    return out


class Stage:
    """Draws scenes over time. timing: beat length, song start (s), and sung-note spans for mouth sync."""

    def __init__(self, beat, intro, spans, seed):
        self.beat = beat
        self.intro = intro
        self.spans = spans
        self.starts = np.array([s for s, _ in spans]) if spans else np.zeros(0)
        rnd = random.Random(seed)
        self.rnd = rnd
        self.shadow = self._shadow_img()
        self.cache = {}
        self.fx_sprites = {
            "twinkle": [cast.twinkle_star(r=r) for r in (6, 9, 12, 16)],
            "notes": [
                cast.music_note(c) for c in ((255, 120, 160), (120, 170, 255), (255, 190, 60), (150, 210, 120), (190, 140, 255))
            ],
            "butterflies": [cast.butterfly(c) for c in ((255, 150, 200), (150, 200, 255), (255, 210, 90))],
            "hearts": [cast.heart(c) for c in ((255, 120, 150), (255, 160, 190))],
        }
        self.particles = {}

    @staticmethod
    def _shadow_img():
        s = 200
        yy, xx = np.mgrid[0:s, 0:s] / (s / 2) - 1
        a = np.clip(1 - (xx**2 + (yy * 3.2) ** 2), 0, 1) ** 1.5 * 90
        im = Image.new("RGBA", (s, s), (40, 25, 70, 0))
        im.putalpha(Image.fromarray(a.astype(np.uint8)))
        return im

    def singing(self, t):
        if not len(self.starts):
            return False
        i = int(np.searchsorted(self.starts, t, side="right")) - 1
        if i < 0:
            return False
        s, d = self.spans[i]
        return t < s + max(0.12, d * 0.82)

    # ---------- motion ----------
    def _motion(self, a, t, seg_t, seg_len):
        """Returns dx, dy, angle, sx, sy for an actor at time t (seg_t = time since its scene started)."""
        bt = (t - self.intro) / self.beat + a.phase
        k = a.amp
        dx = dy = ang = 0.0
        sx = sy = 1.0
        if a.motion == "bounce" or a.motion == "walk" or a.motion == "hop":
            per = 2.0 if a.motion == "hop" else 1.0
            s = abs(math.sin(math.pi * bt / per))
            dy = -22 * k * s
            land = max(0.0, 1 - s * 5)
            sy = 1 - 0.05 * k * land
            sx = 1 + 0.04 * k * land
            ang = 2.0 * k * math.sin(math.pi * bt / per)
        elif a.motion == "sway":
            ang = 4.5 * k * math.sin(math.pi * bt / 2)
            dy = -6 * k * abs(math.sin(math.pi * bt))
        elif a.motion == "float":
            dy = 18 * k * math.sin(2 * math.pi * t / 3.2 + a.phase)
            ang = 3 * k * math.sin(2 * math.pi * t / 4.1 + a.phase)
        elif a.motion == "rock":
            ang = 3.0 * k * math.sin(2 * math.pi * t / 3.0 + a.phase)
            dy = 7 * k * math.sin(2 * math.pi * t / 3.0 + a.phase + 1.2)
        elif a.motion == "pulse":
            q = 1 + 0.05 * k * math.sin(math.pi * bt)
            sx = sy = q
            ang = 3 * k * math.sin(2 * math.pi * t / 5)
        elif a.motion == "swim":
            dy = 5 * math.sin(2 * math.pi * t / 1.6 + a.phase)
            ang = 4 * math.sin(2 * math.pi * t / 1.6 + a.phase)
        elif a.motion == "spin":
            ang = 6 * k * math.sin(math.pi * bt / 2)
            q = 1 + 0.03 * math.sin(math.pi * bt)
            sx = sy = q
        return dx, dy, ang, sx, sy

    def _img(self, a, eyes, mouth, ang, sx, sy):
        key = (id(a.sprite), eyes, mouth, a.flip, round(ang * 2) / 2, round(sx, 2), round(sy, 2))
        im = self.cache.get(key)
        if im is not None:
            return im
        base = a.sprite.get(eyes, mouth)
        if a.flip:
            base = base.transpose(Image.FLIP_LEFT_RIGHT)
        ax, ay = a.sprite.anchor
        if a.flip:
            ax = base.width - ax
        im = _pad(base)
        ax, ay = ax + 24, ay + 24
        if sx != 1 or sy != 1:
            nw, nh = max(1, int(im.width * sx)), max(1, int(im.height * sy))
            im = im.resize((nw, nh), Image.BILINEAR)
            ax, ay = ax * sx, ay * sy
        if abs(ang) > 0.1:
            im = im.rotate(ang, resample=Image.BICUBIC, center=(ax, ay))
        if len(self.cache) > 4000:
            self.cache.clear()
        self.cache[key] = (im, ax, ay)
        return self.cache[key]

    def _actor(self, frame, a, t, seg_t, seg_len):
        dx, dy, ang, sx, sy = self._motion(a, t, seg_t, seg_len)
        gx, gy = a.x, a.y
        if a.to is not None:
            p = min(1.0, seg_t / max(seg_len, 0.1))
            gx, gy = a.x + (a.to[0] - a.x) * p, a.y + (a.to[1] - a.y) * p
        x, y = gx + dx, gy + dy
        eyes = ((t + a.blink * 1.7 + 0.3) % 3.6) > 0.14
        mouth = a.sing and self.singing(t)
        if a.shadow:
            sw = a.sprite.size[0] * 0.72 * (1 - min(0.35, max(0.0, -dy) / 120))
            sh = self.shadow.resize((max(2, int(sw)), max(2, int(sw * 0.62))), Image.BILINEAR)
            frame.alpha_composite(sh, (int(gx - sh.width / 2), int(gy - sh.height / 2 + 2)))
        im, ax, ay = self._img(a, eyes, mouth, ang, sx, sy)
        frame.alpha_composite(im, (int(x - ax), int(y - ay)))
        if a.sprite.arm:
            arm, (shx, shy), _front = a.sprite.arm
            bt = (t - self.intro) / self.beat + a.phase
            aang = 128 + 26 * math.sin(2 * math.pi * bt)
            ox = (shx - a.sprite.anchor[0]) * sx
            if a.flip:
                ox, aang = -ox, -aang
            oy = (shy - a.sprite.anchor[1]) * sy
            r = arm.rotate(aang + ang, resample=Image.BICUBIC)
            th = math.radians(ang)
            rx = ox * math.cos(th) + oy * math.sin(th)
            ry = -ox * math.sin(th) + oy * math.cos(th)
            frame.alpha_composite(r, (int(x + rx - r.width / 2), int(y + ry - r.height / 2)))

    # ---------- effects ----------
    def _parts(self, key, n, fn):
        if key not in self.particles:
            r = random.Random(hash(key) & 0xFFFF)
            self.particles[key] = [fn(r) for _ in range(n)]
        return self.particles[key]

    def _fx(self, frame, kind, prm, t, seg_t, scene_key):
        if kind == "twinkle":
            ps = self._parts(
                (scene_key, kind),
                prm.get("n", 24),
                lambda r: (
                    r.uniform(30, W - 30),
                    r.uniform(170, prm.get("ymax", 950)),
                    r.randrange(4),
                    r.uniform(0, 6.3),
                    r.uniform(1.5, 3.5),
                ),
            )
            for x, y, si, ph, sp in ps:
                a = 0.35 + 0.65 * (0.5 + 0.5 * math.sin(t * sp + ph))
                self._paste(frame, self.fx_sprites["twinkle"][si], x, y, a)
        elif kind == "notes":
            ox, oy = prm["at"]
            sprites = self.fx_sprites["notes"]
            for i, st in enumerate(self.starts):
                age = t - st
                if 0 <= age < 2.2 and i % prm.get("every", 1) == 0:
                    side = -1 if i % 2 else 1
                    x = ox + side * (40 + 90 * age) + 20 * math.sin(age * 5 + i)
                    y = oy - 160 * age
                    al = min(1, age * 5) * min(1, (2.2 - age) / 0.6)
                    self._paste(frame, sprites[i % len(sprites)], x, y, al)
        elif kind == "hearts":
            ox, oy = prm["at"]
            for i in range(6):
                age = (t + i * 0.55) % 3.3
                x = ox + 70 * math.sin(age * 2 + i) + (i - 2.5) * 30
                y = oy - 130 * age
                al = min(1, age * 3) * min(1, (3.3 - age) / 0.8) * 0.9
                self._paste(frame, self.fx_sprites["hearts"][i % 2], x, y, al)
        elif kind == "butterflies":
            for i in range(prm.get("n", 3)):
                bx = (prm.get("x0", 150) + 140 * i + 60 * t * (1 if i % 2 else -0.6)) % (W + 200) - 100
                by = prm.get("y", 700) + 60 * i + 50 * math.sin(t * 1.3 + i * 2)
                sp = self.fx_sprites["butterflies"][i % 3]
                flap = abs(math.cos(t * 9 + i))
                im = sp.resize((max(4, int(sp.width * (0.3 + 0.7 * flap))), sp.height), Image.BILINEAR)
                self._paste(frame, im, bx, by, 1.0)
        elif kind == "snow":
            ps = self._parts(
                (scene_key, kind),
                40,
                lambda r: (r.uniform(0, W), r.uniform(0, H), r.uniform(25, 60), r.uniform(0, 6.3), r.randrange(3)),
            )
            for x, y, sp, ph, si in ps:
                yy = (y + t * sp) % 1500 + 100
                self._paste(
                    frame, self.fx_sprites["twinkle"][si], x + 25 * math.sin(t + ph), yy, 0.55 + 0.45 * math.sin(t * 3 + ph)
                )
        elif kind == "petals":
            ps = self._parts(
                (scene_key, kind), 18, lambda r: (r.uniform(0, W), r.uniform(0, H), r.uniform(40, 90), r.uniform(0, 6.3))
            )
            d = ImageDraw.Draw(frame)
            for x, y, sp, ph in ps:
                yy = (y + t * sp) % 1500 + 100
                xx = x + 40 * math.sin(t * 0.9 + ph)
                w = 9 + 5 * math.sin(t * 3 + ph)
                d.ellipse([xx - w, yy - 6, xx + w, yy + 6], fill=(255, 180, 205, 230))
        elif kind == "steam":
            d = ImageDraw.Draw(frame)
            for ox, oy in prm["at"]:
                for i in range(4):
                    age = (t + i * 0.6) % 2.4
                    x = ox + 14 * math.sin(age * 3 + i)
                    y = oy - 60 * age
                    rr = 12 + 10 * age
                    al = int(110 * min(1, age * 3) * (1 - age / 2.4))
                    d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=(255, 255, 255, al))
        elif kind == "ripples":
            d = ImageDraw.Draw(frame)
            for ox, oy in prm["at"]:
                for i in range(2):
                    age = (t + i * 1.1) % 2.2
                    rx, ry = 30 + 50 * age, 8 + 12 * age
                    al = int(200 * (1 - age / 2.2))
                    d.ellipse([ox - rx, oy - ry, ox + rx, oy + ry], outline=(255, 255, 255, al), width=4)
        elif kind == "fireflies":
            ps = self._parts((scene_key, kind), 16, lambda r: (r.uniform(0, W), r.uniform(500, 1300), r.uniform(0, 6.3)))
            for x, y, ph in ps:
                xx, yy = x + 40 * math.sin(t * 0.7 + ph), y + 30 * math.sin(t * 0.9 + ph * 2)
                self._paste(frame, self.fx_sprites["twinkle"][0], xx, yy, 0.5 + 0.5 * math.sin(t * 2.3 + ph))
        elif kind == "bricks":
            # bricks tumble from the bridge into the water, one after another
            spr = prm["sprite"]
            for i, (bx, by, wy) in enumerate(prm["drops"]):
                per = 1.8
                age = (seg_t + i * per / len(prm["drops"])) % per
                fall = 0.5 * 1800 * max(0, age - 0.35) ** 2
                y = by + fall
                if y > wy:
                    continue
                wob = 8 * math.sin(age * 40) if age < 0.35 else 0
                im = spr.rotate(wob + 280 * max(0, age - 0.35) * (1 if i % 2 else -1), expand=True, resample=Image.BICUBIC)
                self._paste(frame, im, bx, y, 1.0)

    @staticmethod
    def _paste(frame, sprite, x, y, alpha):
        if alpha <= 0.02:
            return
        if alpha < 0.98:
            sprite = sprite.copy()
            sprite.putalpha(sprite.getchannel("A").point(lambda v, a=alpha: int(v * a)))
        frame.alpha_composite(sprite, (int(x - sprite.width / 2), int(y - sprite.height / 2)))

    def draw(self, scene, key, t, seg_t, seg_len):
        frame = scene.bg.copy()
        for kind, prm in scene.fx:
            if prm.get("back"):
                self._fx(frame, kind, prm, t, seg_t, key)
        for a in scene.actors:
            if not a.front:
                self._actor(frame, a, t, seg_t, seg_len)
        if scene.fg is not None:
            frame.alpha_composite(scene.fg)
        for a in scene.actors:
            if a.front:
                self._actor(frame, a, t, seg_t, seg_len)
        for kind, prm in scene.fx:
            if not prm.get("back"):
                self._fx(frame, kind, prm, t, seg_t, key)
        return frame
