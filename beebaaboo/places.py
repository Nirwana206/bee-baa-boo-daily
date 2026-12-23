"""Background pieces: skies, hills, farms, rivers, houses, bakeries and bridges."""

import math

from .art import catmull, darker, lighter, star_pts

W, H = 1080, 1920

SKIES = {
    "day": [(0, (120, 190, 255)), (0.55, (190, 228, 255)), (1, (225, 245, 255))],
    "morning": [(0, (140, 200, 255)), (0.5, (205, 232, 255)), (1, (255, 236, 220))],
    "night": [(0, (30, 22, 80)), (0.45, (70, 50, 140)), (0.75, (120, 80, 170)), (1, (150, 100, 180))],
    "sunset": [(0, (120, 100, 200)), (0.35, (240, 140, 190)), (0.6, (255, 190, 150)), (1, (255, 225, 170))],
    "snowday": [(0, (150, 200, 250)), (0.6, (215, 235, 255)), (1, (240, 248, 255))],
}


def sky(p, kind="day"):
    p.gradient(SKIES[kind])


def sun(p, x, y, r=90):
    p.glow("ellipse", (x, y, r * 1.6, r * 1.6), (255, 240, 170), alpha=0.7, blur=r * 0.5)
    for k in range(12):
        a = math.radians(k * 30)
        p.shape(
            "line",
            (
                [
                    (x + 1.25 * r * math.cos(a), y + 1.25 * r * math.sin(a)),
                    (x + 1.55 * r * math.cos(a), y + 1.55 * r * math.sin(a)),
                ],
                r * 0.16,
            ),
            (255, 215, 90),
            line=0,
            hi=0.3,
        )
    p.shape("ellipse", (x, y, r, r), (255, 214, 80), line=0, hi=0.7, shade=0.25)


def moon(p, x, y, r=80):
    p.glow("ellipse", (x, y, r * 1.5, r * 1.5), (255, 250, 210), alpha=0.5, blur=r * 0.5)
    p.shape("ellipse", (x, y, r, r), (255, 245, 200), line=0, hi=0.6, shade=0.2)
    for dx, dy, rr in ((-25, -15, 16), (20, 25, 12), (28, -30, 8)):
        p.shape("ellipse", (x + dx, y + dy, rr, rr), (240, 228, 180), line=0, flat=True)


def cloud(p, x, y, s=1.0, col=(255, 255, 255), alpha=1.0):
    puffs = ((-90, 18, 55), (-40, -20, 70), (30, -32, 80), (95, 5, 58), (20, 25, 60), (-50, 28, 52))
    for dx, dy, rr in puffs:
        p.shape("ellipse", (x + dx * s, y + dy * s, rr * s, rr * s * 0.9), col, line=0, shade=0.25, hi=0.2, alpha=alpha)


def night_stars(p, rng, n=60, ymax=1000):
    for _ in range(n):
        x, y, r = rng.uniform(0, W), rng.uniform(150, ymax), rng.choice((2, 2, 3, 3, 4, 5))
        p.glow("ellipse", (x, y, r, r), (255, 250, 220), alpha=0.9, blur=r * 0.8)
        p.flat("ellipse", (x, y, r * 0.6, r * 0.6), (255, 255, 240))


def hill(p, y, amp, col, phase=0.0, freq=1.0, line=0):
    pts = [(-20, H + 20)]
    for x in range(-20, W + 41, 40):
        pts.append((x, y + amp * math.sin(x / 260 * freq + phase) + amp * 0.4 * math.sin(x / 120 * freq + phase * 2)))
    pts.append((W + 40, H + 20))
    p.shape("poly", pts, col, line=line, shade=0.18, hi=0.15, light=(0, -1.2))


def hills(p, base=1180, cols=((150, 215, 140), (110, 195, 120), (90, 175, 105)), phase=0.0):
    for k, c in enumerate(cols):
        hill(p, base + k * 90, 55 - k * 12, c, phase=phase + k * 1.7, freq=1.0 + k * 0.3)


def tree(p, x, y, s=1.0, apples=False, col=(95, 180, 100)):
    p.shape("rrect", (x - 22 * s, y - 150 * s, x + 22 * s, y, 14 * s), (150, 100, 60))
    for dx, dy, rr in ((-60, -200, 70), (55, -205, 72), (0, -265, 85), (-20, -175, 60), (35, -160, 55)):
        p.shape("ellipse", (x + dx * s, y + dy * s, rr * s, rr * s), col, shade=0.35)
    if apples:
        for dx, dy in ((-50, -190), (40, -240), (60, -170), (-15, -280), (10, -190)):
            p.shape("ellipse", (x + dx * s, y + dy * s, 13 * s, 13 * s), (235, 70, 70), line=2)


def bush(p, x, y, s=1.0, col=(100, 185, 110)):
    for dx, dy, rr in ((-45, 0, 42), (0, -22, 52), (48, 0, 42)):
        p.shape("ellipse", (x + dx * s, y + dy * s, rr * s, rr * s * 0.9), col, shade=0.35)


def flower(p, x, y, s=1.0, col=(255, 140, 170), centre=(255, 215, 80), stem=True):
    if stem:
        p.shape("line", ([(x, y), (x + 3 * s, y + 40 * s)], 5 * s), (90, 165, 90), line=0)
    for k in range(5):
        a = math.radians(k * 72 - 90)
        p.shape("ellipse", (x + 13 * s * math.cos(a), y + 13 * s * math.sin(a), 10 * s, 10 * s), col, line=1.5)
    p.shape("ellipse", (x, y, 7 * s, 7 * s), centre, line=1.5)


def flowers(p, rng, n, y0, y1, cols=((255, 140, 170), (255, 255, 255), (255, 210, 80), (180, 140, 255)), x0=0, x1=W):
    pts = sorted(((rng.uniform(x0 + 20, x1 - 20), rng.uniform(y0, y1)) for _ in range(n)), key=lambda q: q[1])
    for x, y in pts:
        s = 0.7 + 0.6 * (y - y0) / max(1, y1 - y0)
        flower(p, x, y, s, rng.choice(cols))


def grass_tufts(p, rng, n, y0, y1, col=(80, 165, 95)):
    for _ in range(n):
        x, y = rng.uniform(0, W), rng.uniform(y0, y1)
        for dx, ang in ((-8, -20), (0, 0), (8, 20)):
            a = math.radians(ang - 90)
            p.shape("line", ([(x + dx, y), (x + dx + 24 * math.cos(a), y + 24 * math.sin(a))], 5), col, line=0, flat=True)


def fence(p, y, x0=-20, x1=W + 20, col=(250, 245, 235), step=90):
    p.shape("rrect", (x0, y - 70, x1, y - 52, 8), col, line=2.5)
    p.shape("rrect", (x0, y - 32, x1, y - 14, 8), col, line=2.5)
    x = x0 + 30
    while x < x1:
        p.shape("smooth", [(x - 14, y), (x - 14, y - 100), (x, y - 118), (x + 14, y - 100), (x + 14, y)], col, line=2.5)
        x += step


def barn(p, x, y, s=1.0):
    """Red barn, bottom centre at (x, y)."""
    red, roof, trim = (215, 70, 65), (140, 60, 60), (255, 250, 245)
    w, h, rh = 280 * s, 300 * s, 170 * s
    p.shape("poly", [(x - w, y - h), (x, y - h - rh), (x + w, y - h), (x + w, y), (x - w, y)], red, shade=0.3)
    p.shape(
        "poly",
        [
            (x - w - 30 * s, y - h + 10 * s),
            (x, y - h - rh - 22 * s),
            (x + w + 30 * s, y - h + 10 * s),
            (x + w + 30 * s, y - h + 40 * s),
            (x, y - h - rh + 12 * s),
            (x - w - 30 * s, y - h + 40 * s),
        ],
        roof,
        soft=2,
    )
    dw, dh = 150 * s, 200 * s
    p.shape("rrect", (x - dw, y - dh, x + dw, y, 6 * s), darker(red, 0.85), lc=trim, line=7 * s)
    for sx in (-1, 1):
        p.shape("line", ([(x + sx * dw, y - dh), (x, y)], 8 * s), trim, line=0, flat=True)
        p.shape("line", ([(x + sx * dw, y), (x, y - dh)], 8 * s), trim, line=0, flat=True)
    p.shape("line", ([(x, y - dh), (x, y)], 8 * s), trim, line=0, flat=True)
    p.shape("ellipse", (x, y - h - 40 * s, 52 * s, 52 * s), (255, 225, 150), lc=trim, line=8 * s)
    p.shape("line", ([(x - 52 * s, y - h - 40 * s), (x + 52 * s, y - h - 40 * s)], 6 * s), trim, line=0, flat=True)
    p.shape("line", ([(x, y - h - 92 * s), (x, y - h + 12 * s)], 6 * s), trim, line=0, flat=True)


def hay(p, x, y, s=1.0):
    col = (240, 205, 110)
    p.shape("rrect", (x - 70 * s, y - 80 * s, x + 70 * s, y, 22 * s), col)
    for k in range(-2, 3):
        p.shape("line", ([(x + k * 26 * s, y - 72 * s), (x + k * 24 * s, y - 8 * s)], 3 * s), darker(col, 0.8), line=0, flat=True)
    p.shape("rrect", (x - 70 * s, y - 50 * s, x + 70 * s, y - 40 * s, 3 * s), (170, 110, 60), line=0)


def cottage(p, x, y, s=1.0, wall=(255, 240, 215), roof=(200, 100, 80), lit=False, door=(130, 170, 230)):
    w, h = 170 * s, 190 * s
    p.shape("rrect", (x - w, y - h, x + w, y, 10 * s), wall, shade=0.3)
    p.shape("poly", [(x - w - 35 * s, y - h + 8 * s), (x, y - h - 150 * s), (x + w + 35 * s, y - h + 8 * s)], roof, soft=4 * s)
    p.shape("rrect", (x + 70 * s, y - h - 120 * s, x + 110 * s, y - h - 40 * s, 6 * s), (200, 120, 100))
    p.shape("rrect", (x - 42 * s, y - 120 * s, x + 42 * s, y, 40 * s), door)
    p.shape("ellipse", (x + 24 * s, y - 60 * s, 6 * s, 6 * s), (255, 210, 80), line=1.5)
    glass = (255, 220, 120) if lit else (180, 220, 255)
    for sx in (-1, 1):
        wx = x + sx * 110 * s
        if lit:
            p.glow("rrect", (wx - 45 * s, y - 150 * s, wx + 45 * s, y - 70 * s, 12 * s), (255, 220, 120), alpha=0.6, blur=18 * s)
        p.shape("rrect", (wx - 38 * s, y - 145 * s, wx + 38 * s, y - 75 * s, 10 * s), glass, lc=(255, 255, 255), line=5 * s)
        p.shape("line", ([(wx, y - 145 * s), (wx, y - 75 * s)], 4 * s), (255, 255, 255), line=0, flat=True)
        p.shape("line", ([(wx - 38 * s, y - 110 * s), (wx + 38 * s, y - 110 * s)], 4 * s), (255, 255, 255), line=0, flat=True)
        flower(p, wx - 20 * s, y - 70 * s, 0.6 * s, (255, 120, 150), stem=False)
        flower(p, wx + 20 * s, y - 70 * s, 0.6 * s, (255, 210, 80), stem=False)


def schoolhouse(p, x, y, s=1.0):
    red, roof, trim = (220, 85, 75), (120, 80, 90), (255, 250, 245)
    w, h = 260 * s, 280 * s
    p.shape("rrect", (x - w, y - h, x + w, y, 10 * s), red, shade=0.3)
    p.shape("poly", [(x - w - 35 * s, y - h + 10 * s), (x, y - h - 150 * s), (x + w + 35 * s, y - h + 10 * s)], roof, soft=3 * s)
    p.shape("rrect", (x - 55 * s, y - h - 290 * s, x + 55 * s, y - h - 110 * s, 6 * s), trim)
    p.shape("poly", [(x - 75 * s, y - h - 285 * s), (x, y - h - 380 * s), (x + 75 * s, y - h - 285 * s)], roof, soft=3 * s)
    p.shape("chord", (x, y - h - 200 * s, 34 * s, 40 * s, 180, 360), (255, 205, 60))
    p.shape("rrect", (x - 34 * s, y - h - 200 * s, x + 34 * s, y - h - 175 * s, 4 * s), (255, 205, 60))
    p.shape("rrect", (x - 60 * s, y - 170 * s, x + 60 * s, y, 50 * s), (130, 90, 70), lc=trim, line=6 * s)
    for sx in (-1, 1):
        for k in (0,):
            wx = x + sx * (150 + k) * s
            p.shape("rrect", (wx - 50 * s, y - 210 * s, wx + 50 * s, y - 110 * s, 8 * s), (180, 220, 255), lc=trim, line=6 * s)
            p.shape("line", ([(wx, y - 210 * s), (wx, y - 110 * s)], 5 * s), trim, line=0, flat=True)
    p.shape("ellipse", (x, y - h - 60 * s, 34 * s, 34 * s), trim, line=4)
    p.shape("line", ([(x, y - h - 60 * s), (x, y - h - 84 * s)], 4 * s), (60, 50, 70), line=0, flat=True)
    p.shape("line", ([(x, y - h - 60 * s), (x + 16 * s, y - h - 60 * s)], 4 * s), (60, 50, 70), line=0, flat=True)


def path(p, pts, width=120, col=(240, 215, 165)):
    """A winding path from far (thin) to near (wide). pts are listed far to near."""
    curve = catmull(pts, closed=False, steps=24)
    n = len(curve)
    for pass_, c in ((0, darker(col, 0.8)), (1, col)):
        for i, (x, y) in enumerate(curve):
            rx = width * (0.12 + 0.88 * (i / (n - 1)) ** 1.3) / 2 + (0 if pass_ else 5)
            p.shape("ellipse", (x, y, rx, rx * 0.45), c, line=0, shade=0, hi=0)


def river(p, y0, y1, col=(110, 185, 240), rng=None):
    pts = [(-20, y0)] + [(x, y0 + 12 * math.sin(x / 140)) for x in range(0, W + 41, 40)] + [(W + 20, y1), (-20, y1)]
    rm = p.shape("poly", pts, col, line=4, lc=(255, 255, 255), shade=0.25, hi=0.25, light=(0, -1))
    if rng is not None:
        for _ in range(16):
            x, y = rng.uniform(40, W - 40), rng.uniform(y0 + 40, y1 - 20)
            w = rng.uniform(30, 80) * (0.6 + 0.6 * (y - y0) / (y1 - y0))
            p.shape("arc", (x, y, w, 8, 200, 340, 4), lighter(col, 0.6), flat=True, clip=rm, alpha=0.8)
    return rm


def bank(p, y, col=(120, 200, 120), up=True, amp=30, phase=0.0):
    if up:
        pts = [(-20, -20), (W + 20, -20)] + [(x, y + amp * math.sin(x / 200 + phase)) for x in range(W + 40, -41, -40)]
    else:
        pts = [(-20, H + 20), (W + 20, H + 20)] + [(x, y + amp * math.sin(x / 200 + phase)) for x in range(W + 40, -41, -40)]
    p.shape("poly", pts, col, line=3, shade=0.2, hi=0.2)


def willow(p, x, y, s=1.0):
    p.shape("rrect", (x - 26 * s, y - 260 * s, x + 26 * s, y, 18 * s), (140, 95, 60))
    p.shape("ellipse", (x, y - 300 * s, 170 * s, 110 * s), (120, 190, 110), shade=0.35)
    for k in range(-6, 7):
        xx = x + k * 26 * s
        p.shape(
            "line",
            ([(xx, y - 300 * s), (xx + 6 * s, y - 180 * s), (xx - 4 * s, y - 80 * s + abs(k) * 12 * s)], 16 * s),
            (105, 175, 100),
            line=2,
        )


def reeds(p, x, y, s=1.0):
    for k, dx in enumerate((-18, 0, 18)):
        h = (110 + 20 * (k % 2)) * s
        p.shape("line", ([(x + dx * s, y), (x + dx * s * 1.3, y - h)], 6 * s), (90, 160, 90), line=0)
        p.shape(
            "rrect",
            (x + dx * s * 1.3 - 8 * s, y - h - 10 * s, x + dx * s * 1.3 + 8 * s, y - h + 40 * s, 8 * s),
            (150, 100, 60),
            line=2,
        )


def bridge(p, x, y, s=1.0, broken=False, towers=True):
    """Storybook stone bridge. y is the water line, x its centre."""
    stone, dark = (220, 205, 180), (170, 150, 130)
    w = 470 * s
    deck = y - 200 * s
    bm = p.shape("rrect", (x - w, deck, x + w, y + 20 * s, 8 * s), stone, shade=0.25)
    for row in range(6):
        yy = deck + 12 * s + row * 34 * s
        off = (row % 2) * 40 * s
        for bx in range(int(-w - off), int(w), int(80 * s)):
            p.shape(
                "rrect",
                (x + bx + off + 4 * s, yy, x + bx + off + 74 * s, yy + 28 * s, 6 * s),
                lighter(stone, 0.12),
                line=1.5,
                lc=dark,
                clip=bm,
                shade=0.1,
                hi=0.2,
            )
    for ax in (-1, 0, 1):
        cx = x + ax * 300 * s
        p.shape("chord", (cx, y + 20 * s, 110 * s, 140 * s, 180, 360), (90, 150, 210), line=6, lc=dark, clip=bm, shade=0.4)
    if broken:
        for bx, by in ((-40, 12), (40, 12), (0, 46), (-80, 46), (-120, 12)):
            p.shape(
                "rrect",
                (x + bx * s, deck + by * s, x + (bx + 70) * s, deck + (by + 28) * s, 6 * s),
                (120, 100, 90),
                line=0,
                shade=0.5,
                hi=0,
            )
    p.shape("rrect", (x - w - 10 * s, deck - 30 * s, x + w + 10 * s, deck + 8 * s, 8 * s), darker(stone, 0.92))
    if towers:
        for sx in (-1, 1):
            tx = x + sx * 150 * s
            p.shape("rrect", (tx - 70 * s, deck - 300 * s, tx + 70 * s, deck, 8 * s), stone, shade=0.3)
            p.shape(
                "poly",
                [(tx - 90 * s, deck - 290 * s), (tx, deck - 430 * s), (tx + 90 * s, deck - 290 * s)],
                (110, 140, 200),
                soft=3 * s,
            )
            p.shape("rrect", (tx - 28 * s, deck - 230 * s, tx + 28 * s, deck - 140 * s, 28 * s), (90, 110, 160))
            p.shape("rrect", (tx - 4 * s, deck - 470 * s, tx + 4 * s, deck - 425 * s, 2 * s), (120, 90, 80), line=0)
            p.shape(
                "poly",
                [(tx + 4 * s, deck - 470 * s), (tx + 50 * s, deck - 457 * s), (tx + 4 * s, deck - 444 * s)],
                (240, 80, 90),
                line=2,
            )


def city(p, y, rng, s=1.0, col=(200, 180, 230)):
    x = -40
    while x < W + 40:
        w = rng.uniform(90, 160) * s
        h = rng.uniform(160, 340) * s
        c = col if rng.random() < 0.5 else lighter(col, 0.2)
        p.shape("rrect", (x, y - h, x + w, y + 10, 10), c, line=0, shade=0.2, hi=0.1)
        if rng.random() < 0.5:
            p.shape(
                "poly", [(x - 6, y - h + 4), (x + w / 2, y - h - 60 * s), (x + w + 6, y - h + 4)], darker(c, 0.9), line=0, soft=2
            )
        for wy in range(int(y - h + 30), int(y - 20), 52):
            for wx in range(int(x + 18), int(x + w - 25), 40):
                p.flat("rrect", (wx, wy, wx + 20, wy + 28, 6), lighter(c, 0.45))
        x += w + rng.uniform(5, 30)


def gate(p, x, y, s=1.0, col=(205, 150, 95)):
    w, h = 220 * s, 160 * s
    for sx in (-1, 1):
        p.shape("rrect", (x + sx * w - 22 * s, y - h - 40 * s, x + sx * w + 22 * s, y, 8 * s), darker(col, 0.9))
    for k in range(4):
        yy = y - h + k * 45 * s
        p.shape("rrect", (x - w, yy, x + w, yy + 22 * s, 6 * s), col)
    p.shape("line", ([(x - w, y - 10 * s), (x + w, y - h + 10 * s)], 22 * s), col)


# ---------- indoor ----------
def bakery(p, rng):
    p.gradient([(0, (255, 225, 190)), (1, (255, 205, 170))])
    for x in range(0, W + 1, 120):
        p.flat("rrect", (x, 0, x + 60, 1100, 0), (255, 215, 180))
    p.shape("rrect", (330, 200, 750, 600, 40), (180, 220, 255), lc=(255, 255, 255), line=12)
    sun(p, 640, 330, 40)
    cloud(p, 430, 420, 0.5)
    for k in range(7):
        col = (240, 90, 100) if k % 2 == 0 else (255, 255, 255)
        p.shape(
            "smooth",
            [(300 + k * 70, 170), (370 + k * 70, 170), (370 + k * 70, 240), (335 + k * 70, 260), (300 + k * 70, 240)],
            col,
            line=2.5,
            soft=2,
        )
    for sy in (720, 960):
        p.shape("rrect", (60, sy, W - 60, sy + 26, 8), (180, 120, 80))
        x = 90
        while x < W - 160:
            kind = rng.choice(("loaf", "round", "baguette"))
            if kind == "loaf":
                p.shape("ellipse", (x + 55, sy - 40, 60, 40), (215, 150, 75), shade=0.4)
                for k in range(3):
                    p.shape(
                        "line", ([(x + 30 + k * 25, sy - 60), (x + 40 + k * 25, sy - 30)], 5), (240, 200, 130), line=0, flat=True
                    )
                x += 135
            elif kind == "round":
                p.shape("ellipse", (x + 42, sy - 38, 42, 38), (200, 130, 60), shade=0.4)
                x += 100
            else:
                p.shape("rrect", (x, sy - 34, x + 170, sy - 2, 16), (225, 165, 85), shade=0.4)
                x += 190


def counter(p, y=1240, col=(190, 125, 80)):
    p.shape("rrect", (-20, y, W + 20, H + 20, 0), col, shade=0.3)
    p.shape("rrect", (-20, y - 30, W + 20, y + 10, 10), lighter(col, 0.25))
    for x in range(60, W, 200):
        p.shape("rrect", (x, y + 60, x + 150, y + 280, 14), darker(col, 0.93), line=2.5)


def kitchen(p, rng):
    p.gradient([(0, (220, 240, 255)), (1, (240, 225, 255))])
    for y in range(0, 1200, 90):
        for x in range((y // 90 % 2) * 45, W, 90):
            p.flat("rrect", (x + 3, y + 3, x + 42, y + 42, 8), (232, 245, 255))
    p.shape("rrect", (300, 230, 780, 700, 30), (170, 220, 255), lc=(255, 255, 255), line=14)
    sun(p, 680, 360, 45)
    cloud(p, 450, 470, 0.55)
    p.shape("line", ([(540, 230), (540, 700)], 10), (255, 255, 255), line=0, flat=True)
    p.shape("line", ([(300, 465), (780, 465)], 10), (255, 255, 255), line=0, flat=True)
    for sx in (-1, 1):
        x0 = 540 + sx * 280
        p.shape(
            "smooth",
            [(x0 - 40 * sx, 210), (x0 + 50 * sx, 210), (x0 + 60 * sx, 720), (x0 - 10 * sx, 720)],
            (255, 170, 190),
            soft=2,
        )
    flower(p, 400, 680, 0.8, (255, 120, 150), stem=False)
    p.shape("rrect", (370, 690, 430, 740, 10), (120, 170, 230))


def table(p, y=1180):
    cloth = (255, 250, 250)
    tm = p.shape("rrect", (40, y, W - 40, y + 250, 30), cloth, shade=0.25)
    for x in range(40, W, 70):
        p.flat("rrect", (x, y, x + 35, y + 260, 0), (255, 150, 170), clip=tm, alpha=0.55)
    for yy in range(y, y + 260, 70):
        p.flat("rrect", (0, yy, W, yy + 35, 0), (255, 150, 170), clip=tm, alpha=0.4)
    p.shape("rrect", (40, y - 6, W - 40, y + 22, 12), (255, 245, 245))


def plate(p, x, y, s=1.0):
    p.shape("ellipse", (x, y, 120 * s, 34 * s), (250, 250, 255), shade=0.2)
    p.shape("ellipse", (x, y - 4 * s, 84 * s, 22 * s), (235, 238, 248), line=0, shade=0)


def scaffold(p, x, y, s=1.0):
    col = (120, 140, 170)
    for k in range(4):
        xx = x + (k - 1.5) * 120 * s
        p.shape("rrect", (xx - 8 * s, y - 420 * s, xx + 8 * s, y, 4 * s), col)
    for k in range(4):
        yy = y - 100 * s - k * 100 * s
        p.shape("rrect", (x - 200 * s, yy - 7 * s, x + 200 * s, yy + 7 * s, 4 * s), col)
    p.shape("line", ([(x - 180 * s, y - 20 * s), (x + 180 * s, y - 400 * s)], 10 * s), col)


def stars_static(p, rng, n=6):
    for _ in range(n):
        x, y = rng.uniform(60, W - 60), rng.uniform(200, 900)
        p.shape("poly", star_pts(x, y, rng.uniform(10, 18), 0.45), (255, 240, 160), soft=1, line=0)
