"""Every scene of every rhyme, drawn from scratch: no picture service or account needed."""

import math
import random

from . import cast
from . import places as pl
from .art import Pen
from .stage import Actor, Scene

W, H = 1080, 1920
NIGHT_HILLS = ((70, 80, 150), (55, 68, 130), (42, 55, 110))
DAY_HILLS = ((165, 222, 150), (125, 205, 125), (95, 185, 110))


def pen():
    return Pen(W, H, 2)


def rgb(p):
    return p.image().convert("RGBA")


class Cast:
    """Makes each character once per video."""

    def __init__(self):
        self._c = {}

    def __call__(self, name, scale=1.0):
        key = (name, scale)
        if key not in self._c:
            if name not in self._c:
                self._c[(name, 1.0)] = MAKERS[name]()
            self._c[key] = self._c[(name, 1.0)] if scale == 1.0 else cast.scaled(self._c[(name, 1.0)], scale)
        return self._c[key]


MAKERS = {
    "star": cast.star_char,
    "earth": cast.earth_char,
    "diamond": cast.diamond_char,
    "bun": cast.bun_char,
    "sack": cast.sack,
    "blacksack": cast.blacksack,
    "brick": cast.brick,
    "pj_girl": lambda: cast.person("bob", "black", "brown", "pj", wave=True, lash=True, accent=(255, 160, 200)),
    "mary": lambda: cast.person("pigtails", "brown", "light", "dress", lash=True),
    "mary_wave": lambda: cast.person("pigtails", "brown", "light", "dress", lash=True, wave=True),
    "boy_red": lambda: cast.person("short", "black", "tan", "jumper"),
    "farmer": lambda: cast.person("short", "white", "peach", "overalls", hat="straw", beard=True, chunky=True, wave=True),
    "dame": lambda: cast.person("bun", "black", "brown", "apron", lash=True),
    "lady": lambda: cast.person("bob", "black", "deep", "pinkdress", hat="lady", lash=True, wave=True),
    "baker": lambda: cast.person("short", "black", "tan", "chef", hat="chef", chunky=True),
    "builder1": lambda: cast.person("short", "brown", "peach", "vest", hat="hardhat"),
    "builder2": lambda: cast.person("pigtails", "black", "brown", "vest", hat="hardhat", lash=True, wave=True),
    "rower": lambda: cast.person("short", "brown", "light", "tshirt"),
    "kid_girl": lambda: cast.person("pigtails", "black", "tan", "purpledress", lash=True, accent=(255, 130, 170)),
    "kid_boy": lambda: cast.person("short", "black", "brown", "jumper"),
    "cow": lambda: cast.animal("cow"),
    "pig": lambda: cast.animal("pig"),
    "duck": lambda: cast.animal("duck"),
    "sheep": lambda: cast.animal("sheep"),
    "horse": lambda: cast.animal("horse"),
    "blacksheep": lambda: cast.animal("blacksheep"),
    "lamb": lambda: cast.animal("lamb"),
    "teddy": lambda: cast.animal("teddy"),
}


# ---------- shared backgrounds ----------
def day_bg(rng, sky="day", hills_y=1150, flowers=18, sun=True, hills_cols=DAY_HILLS):
    p = pen()
    pl.sky(p, sky)
    if sun:
        pl.sun(p, rng.uniform(760, 900), rng.uniform(260, 360), 80)
    for _ in range(3):
        pl.cloud(p, rng.uniform(120, 960), rng.uniform(380, 820), rng.uniform(0.6, 1.0))
    pl.hills(p, hills_y, hills_cols, phase=rng.uniform(0, 6))
    return p


def night_bg(rng, hills_y=1220, moon=False):
    p = pen()
    pl.sky(p, "night")
    pl.night_stars(p, rng, 70, 1100)
    if moon:
        pl.moon(p, 840, 330, 75)
    pl.hills(p, hills_y, NIGHT_HILLS, phase=rng.uniform(0, 6))
    return p


def rays(p, cx, cy, n=12, alpha=0.18):
    cols = [(255, 150, 180), (255, 220, 120), (150, 230, 160), (140, 200, 255), (200, 150, 255)]
    for k in range(n):
        a0 = math.radians(k * 360 / n)
        a1 = a0 + math.radians(360 / n / 2)
        pts = [
            (cx, cy),
            (cx + 1600 * math.cos(a0), cy + 1600 * math.sin(a0)),
            (cx + 1600 * math.cos(a1), cy + 1600 * math.sin(a1)),
        ]
        p.flat("poly", pts, cols[k % len(cols)], alpha=alpha)


# ---------- rhymes ----------
def twinkle(sid, rng, c):
    if sid == "sky":
        p = night_bg(rng)
        return Scene(
            rgb(p), [Actor(c("star", 1.5), 540, 760, "float", sing=True, shadow=False)], fx=[("twinkle", {"back": True, "n": 30})]
        )
    if sid == "child":
        p = night_bg(rng, 1180, moon=False)
        pl.flowers(p, rng, 10, 1300, 1420, cols=((200, 170, 255), (255, 200, 230)))
        return Scene(
            rgb(p),
            [Actor(c("star", 0.7), 790, 520, "float", shadow=False), Actor(c("pj_girl", 1.2), 420, 1430, "bounce", sing=True)],
            fx=[("twinkle", {"back": True}), ("fireflies", {})],
        )
    if sid == "world":
        p = pen()
        pl.sky(p, "night")
        pl.night_stars(p, rng, 110, 1700)
        return Scene(
            rgb(p),
            [
                Actor(c("earth", 1.2), 540, 1120, "float", amp=0.5, shadow=False),
                Actor(c("star", 0.85), 540, 470, "float", sing=True, shadow=False, phase=1.3),
            ],
            fx=[("twinkle", {"back": True, "n": 30, "ymax": 1700})],
        )
    if sid == "diamond":
        p = pen()
        pl.sky(p, "night")
        rays(p, 540, 800)
        pl.night_stars(p, rng, 60, 1600)
        return Scene(
            rgb(p),
            [Actor(c("diamond", 1.45), 540, 800, "pulse", sing=True, shadow=False)],
            fx=[("twinkle", {"back": True, "n": 30, "ymax": 1500})],
        )
    if sid == "window":
        p = night_bg(rng, 1200, moon=True)
        pl.cottage(p, 700, 1340, 1.6, lit=True)
        pl.bush(p, 950, 1360, 0.9, (60, 110, 110))
        return Scene(
            rgb(p),
            [Actor(c("star", 0.55), 300, 470, "float", shadow=False), Actor(c("pj_girl", 1.1), 290, 1440, "bounce", sing=True)],
            fx=[("twinkle", {"back": True}), ("fireflies", {})],
        )


def baa_baa(sid, rng, c):
    if sid == "sheep":
        p = day_bg(rng)
        pl.tree(p, 140, 1190, 1.0)
        pl.flowers(p, rng, 26, 1260, 1440, cols=((255, 255, 255), (255, 230, 120)))
        return Scene(rgb(p), [Actor(c("blacksheep", 1.3), 560, 1420, "bounce", sing=True)], fx=[("butterflies", {"y": 620})])
    if sid == "bags":
        p = day_bg(rng, sun=False)
        pl.barn(p, 800, 1210, 0.85)
        pl.hay(p, 240, 1240, 1.0)
        return Scene(
            rgb(p),
            [
                Actor(c("blacksheep", 1.0), 330, 1420, "sway", sing=True),
                Actor(c("blacksack", 1.0), 640, 1420, "hop", phase=0.0),
                Actor(c("blacksack", 1.0), 800, 1440, "hop", phase=0.67),
                Actor(c("blacksack", 1.0), 955, 1420, "hop", phase=1.33),
            ],
        )
    if sid == "master":
        p = day_bg(rng)
        pl.tree(p, 120, 1180, 0.9, apples=True)
        pl.tree(p, 960, 1170, 0.85)
        pl.gate(p, 540, 1260, 1.25)
        return Scene(
            rgb(p),
            [
                Actor(c("blacksack", 0.75), 470, 1440, "hop", phase=0.5),
                Actor(c("blacksack", 0.75), 620, 1440, "hop", phase=1.5),
                Actor(c("farmer", 0.95), 270, 1430, "sway", sing=True),
                Actor(c("dame", 0.95), 820, 1430, "bounce", phase=0.5, blink=1),
            ],
        )
    if sid == "lane":
        p = day_bg(rng, "morning", 1080)
        pl.cottage(p, 860, 1090, 0.5, wall=(255, 230, 230))
        pl.cottage(p, 210, 1040, 0.42, roof=(140, 120, 200))
        pl.path(p, [(640, 1040), (520, 1150), (700, 1280), (520, 1460), (460, 1700)], width=360)
        pl.flowers(p, rng, 14, 1180, 1420, x0=0, x1=330)
        pl.flowers(p, rng, 10, 1150, 1420, x0=800, x1=W)
        return Scene(
            rgb(p),
            [
                Actor(c("boy_red", 0.95), 240, 1430, "walk", sing=True, to=(560, 1420)),
                Actor(c("blacksack", 0.7), 360, 1440, "walk", phase=0.15, to=(680, 1430), shadow=True),
            ],
            fx=[("butterflies", {"y": 700, "n": 2})],
        )


def mary(sid, rng, c):
    if sid == "meadow":
        p = day_bg(rng)
        pl.tree(p, 930, 1180, 1.1, apples=True)
        pl.flowers(p, rng, 34, 1230, 1450)
        return Scene(
            rgb(p),
            [Actor(c("mary", 1.1), 370, 1435, "bounce", sing=True), Actor(c("lamb", 0.8), 750, 1440, "hop", phase=0.5)],
            fx=[("hearts", {"at": (560, 980)}), ("petals", {})],
        )
    if sid == "snow":
        p = day_bg(rng, "snowday", hills_cols=((240, 245, 255), (225, 235, 252), (210, 225, 248)), sun=True)
        pl.tree(p, 150, 1170, 0.8, col=(150, 200, 190))
        pl.tree(p, 950, 1160, 0.7, col=(150, 200, 190))
        return Scene(rgb(p), [Actor(c("lamb", 1.3), 560, 1420, "bounce", sing=True)], fx=[("snow", {})])
    if sid == "path":
        p = day_bg(rng, "morning", 1100)
        pl.cottage(p, 860, 1120, 0.55)
        pl.cottage(p, 230, 1090, 0.45, roof=(120, 150, 210), wall=(250, 235, 255))
        pl.path(p, [(-40, 1250), (300, 1300), (700, 1330), (1120, 1380)], width=260)
        pl.flowers(p, rng, 18, 1420, 1500)
        return Scene(
            rgb(p),
            [
                Actor(c("lamb", 0.65), 90, 1420, "walk", to=(400, 1420), phase=0.5),
                Actor(c("mary_wave", 0.95), 330, 1425, "walk", sing=True, to=(700, 1425)),
            ],
            fx=[("butterflies", {"y": 650, "n": 2})],
        )
    if sid == "school":
        p = day_bg(rng, hills_y=1130)
        pl.schoolhouse(p, 640, 1290, 0.95)
        pl.tree(p, 120, 1240, 0.9)
        pl.path(p, [(640, 1300), (600, 1400), (560, 1700)], width=300)
        return Scene(
            rgb(p),
            [Actor(c("lamb", 0.75), 330, 1440, "hop"), Actor(c("mary_wave", 0.9), 860, 1430, "bounce", sing=True, phase=0.5)],
            fx=[("hearts", {"at": (330, 1080)})],
        )


def row_boat(sid, rng, c):
    def river_bg(sky="day", far=980, trees=True, rcol=(110, 185, 240)):
        p = pen()
        pl.sky(p, sky)
        if sky == "day":
            pl.sun(p, 860, 300, 75)
            for _ in range(3):
                pl.cloud(p, rng.uniform(120, 960), rng.uniform(380, 700), rng.uniform(0.6, 0.9))
        pl.hills(p, far - 120, ((160, 220, 150), (130, 205, 130)), phase=rng.uniform(0, 6))
        if trees:
            for x in (90, 280, 830, 1000):
                pl.tree(p, x, far + 10, rng.uniform(0.55, 0.75))
        pl.river(p, far, H + 20, rcol, rng)
        return p

    def crew(x, y, k, motion="rock", to=None):
        b = c("rower", round(0.8 * k, 3))
        t = c("teddy", round(0.62 * k, 3))
        bt = cast.boat(int(680 * k))

        def mk(dx, dy):
            return (to[0] + dx, to[1] + dy) if to else None

        return [
            Actor(b, x - 120 * k, y - 20 * k, motion, sing=True, shadow=False, amp=0.6, to=mk(-120 * k, -20 * k)),
            Actor(t, x + 140 * k, y - 15 * k, motion, shadow=False, amp=0.6, to=mk(140 * k, -15 * k), blink=1),
            Actor(bt, x, y, motion, shadow=False, amp=0.6, to=mk(0, 0)),
        ]

    if sid == "boat":
        p = river_bg()
        return Scene(
            rgb(p),
            crew(540, 1300, 1.0),
            fx=[("ripples", {"at": [(200, 1390), (880, 1390)], "back": True}), ("butterflies", {"y": 650, "n": 2})],
        )
    if sid == "stream":
        p = river_bg(far=1000, trees=False)
        pl.willow(p, 150, 1060, 1.1)
        pl.willow(p, 940, 1040, 1.0)
        pl.reeds(p, 60, 1200, 1.0)
        acts = crew(360, 1260, 0.65, to=(620, 1250))
        acts += [
            Actor(c("duck", 0.35), 780, 1420, "swim", shadow=False),
            Actor(c("duck", 0.3), 920, 1460, "swim", shadow=False, phase=1),
        ]
        return Scene(rgb(p), acts, fx=[("ripples", {"at": [(780, 1415), (920, 1455)], "back": True})])
    if sid == "merry":
        p = river_bg(far=1050)
        pl.flowers(p, rng, 12, 1000, 1060)
        return Scene(rgb(p), crew(540, 1440, 1.35), fx=[("butterflies", {"y": 560, "n": 3}), ("hearts", {"at": (540, 820)})])
    if sid == "dream":
        p = river_bg("sunset", far=1060, trees=False, rcol=(230, 160, 200))
        pl.sun(p, 540, 980, 110)
        pl.cloud(p, 250, 520, 0.8, col=(255, 220, 235))
        pl.cloud(p, 820, 640, 0.7, col=(255, 220, 235))
        pl.river(p, 1060, H + 20, (220, 150, 200), rng)
        return Scene(
            rgb(p),
            crew(420, 1330, 0.72, to=(640, 1310)),
            fx=[("fireflies", {}), ("twinkle", {"back": True, "n": 10, "ymax": 700})],
        )


def hot_cross_buns(sid, rng, c):
    if sid == "buns":
        p = pen()
        pl.bakery(p, rng)
        pl.counter(p, 1250)
        acts = [
            Actor(c("bun", 1.45), x, 1290, "hop", phase=ph, sing=(i == 1), blink=i)
            for i, (x, ph) in enumerate(((240, 0.0), (540, 0.67), (840, 1.33)))
        ]
        return Scene(rgb(p), acts, fx=[("steam", {"at": [(240, 985), (540, 985), (840, 985)]})])
    if sid == "baker":
        p = pen()
        pl.bakery(p, rng)
        f = Pen(W, H, 2)
        pl.counter(f, 1270)
        acts = [
            Actor(c("baker", 1.15), 540, 1470, "sway", sing=True, shadow=False),
            Actor(c("bun", 0.95), 230, 1300, "hop", front=True),
            Actor(c("bun", 0.95), 850, 1300, "hop", phase=1, front=True, blink=2),
        ]
        return Scene(rgb(p), acts, fg=f.image(), fx=[("steam", {"at": [(230, 1120), (850, 1120)]})])
    if sid == "children":
        p = pen()
        pl.kitchen(p, rng)
        f = Pen(W, H, 2)
        pl.table(f, 1260)
        pl.plate(f, 540, 1318, 1.6)
        acts = [
            Actor(c("kid_girl", 1.0), 300, 1540, "bounce", sing=True, shadow=False),
            Actor(c("kid_boy", 1.0), 780, 1540, "bounce", phase=0.5, shadow=False, blink=1),
        ]
        acts += [
            Actor(c("bun", 0.8), x, 1318 + dy, "hop", phase=ph, front=True, shadow=False, blink=i)
            for i, (x, dy, ph) in enumerate(((540, -40, 0.6), (450, 0, 0.0), (630, 0, 1.2)))
        ]
        return Scene(rgb(p), acts, fg=f.image(), fx=[("hearts", {"at": (540, 1000)}), ("steam", {"at": [(540, 1110)]})])


def london_bridge(sid, rng, c):
    def city_bg(water=1050, sky="day"):
        p = pen()
        pl.sky(p, sky)
        pl.sun(p, 880, 300, 70)
        for _ in range(3):
            pl.cloud(p, rng.uniform(120, 960), rng.uniform(380, 650), rng.uniform(0.6, 0.9))
        pl.city(p, water - 20, rng)
        pl.river(p, water, H + 20, (110, 185, 240), rng)
        return p

    if sid == "bridge":
        p = city_bg()
        pl.bridge(p, 540, 1300, 1.0)
        deck = 1300 - 200 - 30
        acts = [
            Actor(c("brick", 1.0), x, deck - 22, "spin", amp=a, phase=ph, shadow=False)
            for x, a, ph in ((380, 1.2, 0), (520, 1.6, 0.5), (690, 1.3, 1.1))
        ]
        acts += [
            Actor(c("duck", 0.42), 830, 1500, "swim", sing=True, shadow=False),
            Actor(c("duck", 0.32), 260, 1470, "swim", shadow=False, phase=1),
        ]
        return Scene(rgb(p), acts, fx=[("ripples", {"at": [(830, 1495), (260, 1465)], "back": True})])
    if sid == "falling":
        p = city_bg(1000)
        pl.bridge(p, 540, 1300, 1.2, broken=True)
        deck = 1300 - 240 - 36
        drops = [(470, deck - 30, 1340), (590, deck - 20, 1340), (530, deck - 40, 1340)]
        acts = [
            Actor(c("duck", 0.5), 210, 1520, "swim", sing=True, shadow=False),
            Actor(c("duck", 0.42), 880, 1500, "swim", shadow=False, phase=1),
        ]
        return Scene(
            rgb(p),
            acts,
            fx=[
                ("bricks", {"sprite": c("brick").get(), "drops": drops, "back": True}),
                ("ripples", {"at": [(530, 1345), (210, 1515), (880, 1495)], "back": True}),
            ],
        )
    if sid == "lady":
        p = city_bg(1000)
        pl.bridge(p, 740, 1080, 0.42)
        pl.bank(p, 1180, (130, 205, 130), up=False, amp=20)
        pl.flowers(p, rng, 20, 1250, 1450)
        pl.tree(p, 140, 1230, 0.8)
        return Scene(rgb(p), [Actor(c("lady", 1.15), 520, 1440, "sway", sing=True)], fx=[("butterflies", {"y": 700, "n": 3})])
    if sid == "build":
        p = city_bg(1000)
        pl.bridge(p, 540, 1150, 0.85, broken=True, towers=False)
        pl.scaffold(p, 540, 1000, 0.8)
        pl.bank(p, 1250, (150, 210, 130), up=False, amp=15)
        acts = [
            Actor(c("builder1", 0.95), 290, 1440, "bounce", sing=True),
            Actor(c("builder2", 0.95), 790, 1440, "bounce", phase=0.5, blink=1),
            Actor(c("brick", 1.0), 520, 1440, "hop"),
            Actor(c("brick", 1.0), 560, 1400, "hop", phase=0.5),
        ]
        return Scene(rgb(p), acts, fx=[("twinkle", {"n": 8, "ymax": 900})])


def old_macdonald(animal):
    def scenes(sid, rng, c):
        if sid in ("farm", "animal"):
            p = day_bg(rng, hills_y=1130)
            pl.barn(p, 740, 1250, 0.9)
            pl.hay(p, 200, 1270, 1.0)
            pl.fence(p, 1310, -20, 470)
            bg = rgb(p)
            if sid == "farm":
                return Scene(
                    bg, [Actor(c("farmer", 1.15), 340, 1440, "sway", sing=True)], fx=[("butterflies", {"y": 650, "n": 2})]
                )
            return Scene(
                bg, [Actor(c("farmer", 0.75), 180, 1440, "sway", blink=1), Actor(c(animal, 1.12), 620, 1440, "bounce", sing=True)]
            )
        if sid == "sound":
            p = day_bg(rng, hills_y=1100)
            pl.tree(p, 130, 1190, 0.9, apples=True)
            pl.tree(p, 960, 1180, 0.85)
            pl.fence(p, 1260)
            pl.flowers(p, rng, 20, 1300, 1460)
            return Scene(rgb(p), [Actor(c(animal, 1.4), 540, 1440, "bounce", sing=True)], fx=[("notes", {"at": (540, 760)})])

    return scenes


BUILDERS = {
    "twinkle": twinkle,
    "baa-baa": baa_baa,
    "mary-lamb": mary,
    "row-boat": row_boat,
    "hot-cross-buns": hot_cross_buns,
    "london-bridge": london_bridge,
}
for _a in ("cow", "pig", "duck", "sheep", "horse"):
    BUILDERS[f"old-macdonald-{_a}"] = old_macdonald(_a)


def build(rhyme, seed, log=print):
    """Returns {scene_id: Scene} for every scene the rhyme uses."""
    fn = BUILDERS[rhyme["id"]]
    c = Cast()
    out = {}
    for i, sid in enumerate(rhyme["scenes"]):
        rng = random.Random(seed * 100 + i)
        sc = fn(sid, rng, c)
        if sc is None:
            raise KeyError(f"no drawing for scene {sid} of {rhyme['id']}")
        sc.bg = sc.bg.convert("RGBA")
        out[sid] = sc
        log(f"drew scene {sid}")
    return out


def still(scene, stage, t=0.0):
    """One frame of a scene, for previews and the scene-*.jpg files."""
    return stage.draw(scene, "still", t, t, 4.0).convert("RGB")


__all__ = ["build", "still", "BUILDERS"]
