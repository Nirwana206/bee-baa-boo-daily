"""Characters and props, drawn once per video as sprites with blinking and singing variants."""

import math

from PIL import Image

from .art import EYE, Pen, darker, face, lighter, star_pts

SKIN = {
    "light": (255, 214, 185),
    "peach": (245, 195, 160),
    "tan": (222, 165, 120),
    "brown": (190, 128, 88),
    "deep": (140, 90, 62),
}
HAIR = {
    "brown": (120, 70, 40),
    "black": (45, 35, 45),
    "auburn": (170, 80, 40),
    "blonde": (240, 195, 90),
    "white": (240, 240, 245),
}


class Sprite:
    """Picture variants of one character. Keys: (eyes_open, mouth_open)."""

    def __init__(self, variants, anchor, arm=None):
        self.v = variants
        self.anchor = anchor
        self.arm = arm  # (image, shoulder_xy_in_sprite, front)

    @property
    def size(self):
        return next(iter(self.v.values())).size

    def get(self, eyes=True, mouth=False):
        return self.v.get((eyes, mouth)) or self.v[(True, False)]


def build(w, h, body, face_fn=None, anchor=None, outline=4, ss=2, margin=0):
    p = Pen(w + 2 * margin, h + 2 * margin, ss)
    p.off = (margin, margin)
    body(p)
    if outline:
        p.outline_all(outline)
    anchor = anchor or (w / 2, h - 8)
    anchor = (anchor[0] + margin, anchor[1] + margin)
    if face_fn is None:
        img = p.image()
        return Sprite({(True, False): img}, anchor)
    v = {}
    for eyes in (True, False):
        for mouth in (False, True):
            q = p.copy()
            face_fn(q, eyes, mouth)
            v[(eyes, mouth)] = q.image()
    return Sprite(v, anchor)


# ---------------- people ----------------
OUTFITS = {
    "pj": ((110, 160, 240), (110, 160, 240)),
    "dress": ((255, 210, 70), None),
    "overalls": ((220, 75, 65), (70, 115, 195)),
    "jumper": ((230, 75, 80), (60, 70, 140)),
    "apron": ((110, 185, 140), None),
    "chef": ((248, 248, 252), (95, 95, 120)),
    "vest": ((90, 150, 230), (60, 90, 160)),
    "tshirt": ((120, 200, 120), (70, 110, 190)),
    "pinkdress": ((250, 150, 195), None),
    "purpledress": ((180, 130, 230), None),
}


def _arm_pen(top, skin, length=118, width=34):
    """An arm hanging down from a pivot at the image centre."""
    L = length + 40
    p = Pen(L * 2, L * 2, 2)
    c = L
    p.shape("line", ([(c, c), (c, c + length)], width), top, line=3)
    p.shape("ellipse", (c, c + length + 10, 20, 20), skin, line=3)
    p.outline_all(3)
    return p.image()


def person(
    hair="bob",
    hair_col="brown",
    skin="light",
    outfit="dress",
    hat=None,
    beard=False,
    wave=False,
    chunky=False,
    lash=False,
    accent=(255, 220, 90),
):
    sk = SKIN.get(skin, skin)
    hc = HAIR.get(hair_col, hair_col)
    top, bottom = OUTFITS[outfit]
    W_, H_ = 400, 620
    cx, cy, r = 200, 178, 108
    dress = bottom is None

    def body(p):
        # back hair
        if hair == "pigtails":
            for sx in (-1, 1):
                p.shape("ellipse", (cx + sx * 122, cy + 62, 40, 64), hc)
                p.shape("ellipse", (cx + sx * 104, cy + 18, 16, 16), accent)
        if hair in ("bob", "pigtails", "bun", "short", "long"):
            ry = 128 if hair == "bob" else 116
            p.shape("ellipse", (cx, cy + (12 if hair == "bob" else 0), 124 if hair == "bob" else 116, ry), hc)
        if hair == "long":
            p.shape("rrect", (cx - 122, cy - 20, cx + 122, cy + 190, 80), hc)
        if hair == "bun":
            p.shape("ellipse", (cx, cy - 122, 48, 44), hc)
        # legs and shoes
        legc = bottom if (bottom is not None and outfit not in ("jumper",)) else sk
        if outfit == "pj":
            legc = bottom
        for lx in (169, 231):
            p.shape("rrect", (lx - 20, 400, lx + 20, 556, 18), legc)
        if outfit == "jumper":
            for lx in (169, 231):
                p.shape("rrect", (lx - 20, 512, lx + 20, 548, 10), (250, 250, 250))
        shoe = (80, 60, 70) if outfit not in ("pj",) else (250, 130, 160)
        for lx in (163, 237):
            p.shape("ellipse", (lx, 560, 34, 19), shoe)
        # left arm (viewer's left) hangs down
        p.shape("line", ([(138, 292), (112, 400)], 34), top, line=3)
        p.shape("ellipse", (109, 412, 20, 20), sk)
        if not wave:
            p.shape("line", ([(262, 292), (288, 400)], 34), top, line=3)
            p.shape("ellipse", (291, 412, 20, 20), sk)
        # torso
        if dress:
            tm = p.shape("smooth", [(150, 262), (250, 262), (272, 330), (302, 455), (200, 468), (98, 455), (128, 330)], top)
        elif chunky:
            tm = p.shape("rrect", (112, 258, 288, 445, 78), top)
        else:
            tm = p.shape("rrect", (128, 258, 272, 430, 52), top)
        if outfit == "jumper":
            p.shape("rrect", (134, 396, 266, 448, 22), bottom)
            for yy in (300, 340):
                p.shape("line", ([(140, yy), (260, yy)], 6), lighter(top, 0.35), flat=True, clip=tm)
        if outfit == "pj":
            for sx, sy in ((165, 310), (232, 300), (200, 360), (150, 395), (245, 385)):
                p.shape("poly", star_pts(sx, sy, 14, 0.5), (255, 230, 100), line=1.5, clip=tm)
            p.shape("rrect", (130, 400, 270, 430, 14), bottom)
        if outfit == "overalls":
            for yy in range(272, 440, 26):
                p.shape("line", ([(110, yy), (290, yy)], 5), lighter(top, 0.3), flat=True, clip=tm)
            for xx in range(130, 290, 26):
                p.shape("line", ([(xx, 255), (xx, 450)], 5), darker(top, 0.85), flat=True, clip=tm)
            p.shape("rrect", (140, 318, 260, 450, 22), bottom)
            for sx in (-1, 1):
                p.shape("line", ([(cx + sx * 48, 325), (cx + sx * 62, 268)], 14), bottom)
                p.shape("ellipse", (cx + sx * 46, 332, 8, 8), (255, 210, 80), line=2)
            p.shape("rrect", (172, 352, 228, 392, 10), darker(bottom, 0.85), line=2)
        if outfit == "apron":
            p.shape("smooth", [(158, 300), (242, 300), (262, 440), (200, 452), (138, 440)], (252, 252, 250))
            p.shape("rrect", (120, 320, 280, 338, 8), (252, 252, 250))
        if outfit == "chef":
            for yy in (300, 340, 380):
                for sx in (-1, 1):
                    p.shape("ellipse", (cx + sx * 26, yy, 7, 7), (190, 190, 200), line=1.5)
            p.shape("smooth", [(165, 262), (200, 300), (235, 262)], (230, 60, 60), line=2)
        if outfit == "vest":
            for sx in (-1, 1):
                p.shape(
                    "rrect",
                    (cx + sx * 12 - (60 if sx < 0 else 0), 265, cx + sx * 12 + (60 if sx > 0 else 0), 432, 30),
                    (255, 150, 40),
                )
                p.shape("rrect", (cx + sx * 40 - 18, 360, cx + sx * 40 + 18, 374, 4), (230, 235, 245), line=2)
        if dress:
            p.shape("ellipse", (cx - 26, 270, 30, 16), (255, 255, 255), line=2)
            p.shape("ellipse", (cx + 26, 270, 30, 16), (255, 255, 255), line=2)
        # head
        for sx in (-1, 1):
            p.shape("ellipse", (cx + sx * 106, cy + 10, 18, 24), sk)
        p.shape("ellipse", (cx, cy, r, r * 0.96), sk, shade=0.35)
        if chunky or beard:
            p.shape("ellipse", (cx, cy + 32, 17, 14), darker(sk, 0.92), line=2)
        # beard
        if beard:
            p.shape(
                "smooth",
                [
                    (96, 190),
                    (112, 268),
                    (150, 312),
                    (200, 326),
                    (250, 312),
                    (288, 268),
                    (304, 190),
                    (272, 232),
                    (232, 246),
                    (200, 236),
                    (168, 246),
                    (128, 232),
                ],
                (246, 246, 250),
            )
            p.shape("ellipse", (cx - 26, cy + 46, 30, 13), (246, 246, 250), line=2.5)
            p.shape("ellipse", (cx + 26, cy + 46, 30, 13), (246, 246, 250), line=2.5)
        # front hair
        if hair in ("bob", "pigtails", "long", "bun"):
            outer = [
                (cx + 118 * math.cos(math.radians(a)), cy - 6 + 116 * math.sin(math.radians(a))) for a in range(190, 351, 16)
            ]
            inner = [
                (312, cy + 10),
                (292, cy - 34),
                (258, cy - 56),
                (226, cy - 32),
                (196, cy - 62),
                (160, cy - 40),
                (124, cy - 46),
                (98, cy - 20),
                (88, cy + 12),
            ]
            p.shape("smooth", outer + inner, hc)
        elif hair == "short":
            outer = [
                (cx + 116 * math.cos(math.radians(a)), cy - 4 + 114 * math.sin(math.radians(a))) for a in range(185, 356, 17)
            ]
            inner = [(312, cy - 8), (286, cy - 58), (244, cy - 66), (204, cy - 52), (164, cy - 70), (124, cy - 54), (92, cy - 8)]
            p.shape("smooth", outer + inner, hc)
            p.shape("line", ([(cx - 4, cy - 110), (cx + 10, cy - 136), (cx + 30, cy - 140)], 12), hc)
        # hats
        if hat == "straw":
            straw = (238, 200, 115)
            p.shape("ellipse", (cx, cy - 78, 172, 40), straw)
            p.shape("rrect", (cx - 72, cy - 158, cx + 72, cy - 76, 40), straw)
            p.shape("rrect", (cx - 72, cy - 102, cx + 72, cy - 80, 6), (220, 70, 60))
            for k in range(-3, 4):
                p.shape("arc", (cx, cy - 78, 150 - abs(k) * 6, 30, 20, 160, 2), darker(straw, 0.8), flat=True)
        elif hat == "chef":
            for dx, dy, rr in ((-55, -128, 52), (0, -150, 60), (55, -128, 52)):
                p.shape("ellipse", (cx + dx, cy + dy, rr, rr * 0.95), (250, 250, 252))
            p.shape("rrect", (cx - 82, cy - 108, cx + 82, cy - 64, 16), (250, 250, 252))
        elif hat == "hardhat":
            p.shape("chord", (cx, cy - 40, 120, 104, 180, 360), (255, 205, 40))
            p.shape("rrect", (cx - 134, cy - 50, cx + 134, cy - 28, 10), (255, 205, 40))
            p.shape("rrect", (cx - 12, cy - 140, cx + 12, cy - 50, 8), darker((255, 205, 40), 0.9), line=2)
        elif hat == "lady":
            pink = (250, 140, 180)
            p.shape("ellipse", (cx, cy - 92, 176, 36), pink)
            p.shape("ellipse", (cx, cy - 118, 84, 56), pink)
            p.shape("rrect", (cx - 82, cy - 108, cx + 82, cy - 92, 6), (255, 255, 255), line=2)
            for k in range(5):
                a = math.radians(k * 72)
                p.shape("ellipse", (cx + 62 + 16 * math.cos(a), cy - 126 + 16 * math.sin(a), 13, 13), (255, 240, 120), line=2)
            p.shape("ellipse", (cx + 62, cy - 126, 9, 9), (255, 160, 60), line=2)

    def face_fn(p, eyes, mouth):
        face(
            p,
            cx,
            cy + (6 if beard else 0),
            r,
            eyes,
            mouth,
            eye_y=0.02 if not beard else -0.04,
            mouth_y=0.5 if beard else 0.4,
            lash=lash,
        )

    s = build(W_, H_, body, face_fn, anchor=(200, 585))
    if wave:
        s.arm = (_arm_pen(top, sk), (262, 292), False)
    return s


# ---------------- animals ----------------
def animal(kind, size=1.0):
    W_, H_ = 460, 520
    cx = 230
    hy = 215  # head centre
    col = {
        "cow": (252, 250, 246),
        "pig": (255, 182, 195),
        "sheep": (250, 250, 252),
        "blacksheep": (78, 72, 92),
        "lamb": (255, 255, 255),
        "horse": (176, 112, 64),
        "duck": (255, 214, 70),
        "teddy": (196, 134, 82),
    }[kind]
    dark_face = kind == "blacksheep"
    woolly = kind in ("sheep", "blacksheep", "lamb")

    def body(p):
        # tail
        if kind == "pig":
            p.shape("line", ([(330, 390), (365, 370), (372, 340), (350, 335), (352, 360), (385, 368)], 9), darker(col, 0.92))
        if kind == "horse":
            p.shape("smooth", [(320, 330), (378, 350), (395, 430), (365, 460), (350, 400)], (95, 55, 35))
        if kind == "cow":
            p.shape("line", ([(330, 360), (372, 400), (378, 440)], 7), col)
            p.shape("ellipse", (380, 452, 13, 18), (140, 90, 60))
        # legs
        legc = {"duck": (255, 150, 50), "blacksheep": (55, 50, 65), "sheep": (70, 65, 80), "lamb": (250, 225, 215)}.get(kind, col)
        if kind == "duck":
            for sx in (-1, 1):
                p.shape("smooth", [(cx + sx * 40 - 30, 492), (cx + sx * 40 + 30, 492), (cx + sx * 40, 462)], legc, soft=3)
        else:
            for sx in (-1, 1):
                p.shape("rrect", (cx + sx * 50 - 22, 395, cx + sx * 50 + 22, 492, 20), legc)
                if kind in ("cow", "horse"):
                    p.shape("rrect", (cx + sx * 50 - 23, 466, cx + sx * 50 + 23, 496, 10), (90, 70, 75))
                if kind == "pig":
                    p.shape("rrect", (cx + sx * 50 - 22, 474, cx + sx * 50 + 22, 496, 8), darker(col, 0.85))
                if kind == "teddy":
                    p.shape("ellipse", (cx + sx * 50, 478, 26, 20), (240, 210, 170))
        # body
        if woolly:
            bm = p.shape("ellipse", (cx, 372, 132, 106), col)
            for k in range(14):
                a = math.radians(k * 360 / 14)
                p.shape("ellipse", (cx + 128 * math.cos(a), 372 + 98 * math.sin(a), 42, 40), col, shade=0.35)
            p.shape("ellipse", (cx, 372, 118, 92), col, line=0, shade=0.4)
        elif kind == "duck":
            bm = p.shape("ellipse", (cx, 388, 128, 100), col)
            for sx in (-1, 1):
                p.shape(
                    "smooth",
                    [(cx + sx * 108, 340), (cx + sx * 150, 380), (cx + sx * 126, 432), (cx + sx * 96, 400)],
                    darker(col, 0.93),
                )
        else:
            bm = p.shape("ellipse", (cx, 372, 126, 108), col)
            belly = {"pig": lighter(col, 0.35), "teddy": (240, 205, 160), "horse": lighter(col, 0.3)}.get(kind)
            if belly:
                p.shape("ellipse", (cx, 395, 72, 64), belly, line=2)
            if kind == "cow":
                for bx, by, rx, ry in ((175, 340, 46, 38), (285, 400, 52, 42), (240, 320, 26, 20)):
                    p.shape(
                        "smooth",
                        [
                            (bx - rx, by),
                            (bx - rx * 0.4, by - ry),
                            (bx + rx * 0.6, by - ry * 0.8),
                            (bx + rx, by + ry * 0.2),
                            (bx + rx * 0.2, by + ry),
                            (bx - rx * 0.7, by + ry * 0.7),
                        ],
                        (140, 90, 60),
                        line=0,
                        clip=bm,
                    )
            if kind == "teddy":
                for sx in (-1, 1):
                    p.shape("ellipse", (cx + sx * 118, 352, 34, 52), col)
        if kind == "cow":
            p.shape("rrect", (cx - 95, 286, cx + 95, 306, 10), (220, 60, 60))
            p.shape("ellipse", (cx, 322, 22, 24), (255, 205, 60))
            p.shape("rrect", (cx - 4, 330, cx + 4, 342, 2), (150, 110, 40), line=0)
        # ears / horns behind head
        if kind == "cow":
            for sx in (-1, 1):
                p.shape(
                    "smooth",
                    [(cx + sx * 160, hy - 34), (cx + sx * 132, hy - 62), (cx + sx * 64, hy - 52), (cx + sx * 132, hy - 22)],
                    (232, 225, 200),
                )
                p.shape(
                    "smooth",
                    [(cx + sx * 85, hy - 20), (cx + sx * 150, hy - 4), (cx + sx * 162, hy + 26), (cx + sx * 104, hy + 18)],
                    col,
                )
                p.shape("ellipse", (cx + sx * 128, hy + 10, 20, 9), (250, 185, 190), line=0)
        if kind == "pig":
            for sx in (-1, 1):
                p.shape("poly", [(cx + sx * 50, hy - 80), (cx + sx * 118, hy - 118), (cx + sx * 105, hy - 30)], col, soft=6)
                p.shape(
                    "poly",
                    [(cx + sx * 66, hy - 76), (cx + sx * 110, hy - 102), (cx + sx * 100, hy - 50)],
                    darker(col, 0.9),
                    line=0,
                    soft=5,
                )
        if woolly:
            for sx in (-1, 1):
                ec = (60, 55, 70) if kind != "lamb" else (255, 230, 225)
                if kind == "blacksheep":
                    ec = (55, 50, 64)
                p.shape("ellipse", (cx + sx * 102, hy + 6, 44, 18), ec)
                p.shape("ellipse", (cx + sx * 106, hy + 7, 26, 9), (250, 175, 185), line=0)
        if kind == "horse":
            for sx in (-1, 1):
                p.shape("poly", [(cx + sx * 40, hy - 85), (cx + sx * 78, hy - 158), (cx + sx * 88, hy - 70)], col, soft=5)
                p.shape(
                    "poly",
                    [(cx + sx * 54, hy - 88), (cx + sx * 76, hy - 136), (cx + sx * 80, hy - 82)],
                    (230, 170, 150),
                    line=0,
                    soft=4,
                )
        if kind == "teddy":
            for sx in (-1, 1):
                p.shape("ellipse", (cx + sx * 88, hy - 82, 40, 40), col)
                p.shape("ellipse", (cx + sx * 88, hy - 80, 22, 22), (240, 205, 160), line=0)
        # head
        if woolly:
            fc = {"sheep": (70, 65, 82), "blacksheep": (52, 47, 62), "lamb": (255, 236, 228)}[kind]
            p.shape("ellipse", (cx, hy + 12, 86, 98), fc, shade=0.3)
            for k in range(7):
                a = math.radians(200 + k * 23)
                p.shape("ellipse", (cx + 70 * math.cos(a), hy - 56 + 34 * math.sin(a), 36, 32), col, shade=0.35)
        elif kind == "horse":
            hm = p.shape("ellipse", (cx, hy - 4, 96, 120), col)
            p.shape("rrect", (cx - 14, hy - 100, cx + 14, hy + 10, 14), (255, 250, 245), line=0, clip=hm)
            p.shape("ellipse", (cx, hy + 72, 78, 56), (232, 192, 152))
            for sx in (-1, 1):
                p.shape("ellipse", (cx + sx * 26, hy + 76, 8, 11), (110, 70, 60), line=0)
            for dx, dy, rr in ((-30, -112, 30), (0, -122, 34), (30, -112, 30), (-8, -96, 24)):
                p.shape("ellipse", (cx + dx, hy + dy, rr, rr * 1.15), (95, 55, 35))
        elif kind == "duck":
            p.shape("ellipse", (cx, hy, 108, 102), col)
            p.shape("line", ([(cx - 6, hy - 98), (cx + 6, hy - 128), (cx + 24, hy - 132)], 10), col)
        else:
            hm = p.shape("ellipse", (cx, hy, 122, 108), col)
            if kind == "cow":
                p.shape(
                    "smooth",
                    [(cx - 110, hy - 40), (cx - 60, hy - 90), (cx - 20, hy - 50), (cx - 40, hy + 10), (cx - 100, hy + 10)],
                    (140, 90, 60),
                    line=0,
                    clip=hm,
                )
                p.shape("ellipse", (cx, hy + 58, 84, 50), (252, 190, 192))
                for sx in (-1, 1):
                    p.shape("ellipse", (cx + sx * 30, hy + 52, 9, 12), (200, 110, 120), line=0)
            if kind == "pig":
                p.shape("ellipse", (cx, hy + 28, 50, 36), darker(col, 0.9))
                for sx in (-1, 1):
                    p.shape("ellipse", (cx + sx * 17, hy + 28, 9, 13), (200, 110, 125), line=0)
            if kind == "teddy":
                p.shape("ellipse", (cx, hy + 42, 56, 42), (240, 210, 170))
                p.shape("ellipse", (cx, hy + 22, 20, 14), (70, 45, 45), line=2)

    def face_fn(p, eyes, mouth):
        if kind == "duck":
            face(p, cx, hy - 20, 108, eyes, False, eye_gap=0.38, cheeks=True, mouth_y=10)
            billc = (255, 150, 50)
            if mouth:
                p.shape("ellipse", (cx, hy + 54, 70, 22), billc)
                p.shape("ellipse", (cx, hy + 80, 54, 24), billc)
                p.shape("ellipse", (cx, hy + 68, 46, 12), (150, 45, 70), line=0)
            else:
                p.shape("ellipse", (cx, hy + 58, 72, 28), billc)
                p.shape("arc", (cx, hy + 46, 60, 18, 20, 160, 3), darker(billc, 0.7), flat=True)
            return
        if kind == "pig":
            face(p, cx, hy - 28, 112, eyes, mouth, eye_gap=0.42, mouth_y=0.88, mouth_w=1.2)
        elif kind == "cow":
            face(p, cx, hy - 26, 112, eyes, mouth, eye_gap=0.44, mouth_y=0.98, mouth_w=1.2)
        elif kind == "horse":
            face(p, cx, hy - 30, 100, eyes, mouth, eye_gap=0.48, mouth_y=1.32, mouth_w=1.3)
        elif kind == "teddy":
            face(p, cx, hy - 20, 112, eyes, mouth, eye_gap=0.4, mouth_y=0.78)
        elif woolly:
            if dark_face:
                for sx in (-1, 1):
                    if eyes:
                        p.shape("ellipse", (cx + sx * 32, hy + 4, 22, 26), (255, 255, 255), line=0, shade=0.15, hi=0)
            face(p, cx, hy + 4, 88, eyes, mouth, eye_gap=0.36, mouth_y=0.62, cheeks=True)
            if dark_face and not mouth:
                p.shape("arc", (cx, hy + 50, 13, 10, 25, 155, 3.5), (255, 220, 225), flat=True)

    sp = build(W_, H_, body, face_fn, anchor=(230, 496))
    if size != 1.0:
        sp.v = {k: v.resize((int(v.width * size), int(v.height * size)), Image.LANCZOS) for k, v in sp.v.items()}
        sp.anchor = (sp.anchor[0] * size, sp.anchor[1] * size)
    return sp


def scaled(sp, k):
    sp2 = Sprite(
        {kk: v.resize((max(1, int(v.width * k)), max(1, int(v.height * k))), Image.LANCZOS) for kk, v in sp.v.items()},
        (sp.anchor[0] * k, sp.anchor[1] * k),
    )
    if sp.arm:
        img, sh, front = sp.arm
        sp2.arm = (img.resize((int(img.width * k), int(img.height * k)), Image.LANCZOS), (sh[0] * k, sh[1] * k), front)
    return sp2


# ---------------- other characters ----------------
def star_char():
    def body(p):
        p.glow("ellipse", (210, 215, 150, 150), (255, 240, 160), alpha=0.6, blur=30)
        p.shape("poly", star_pts(210, 225, 185, 0.52), (255, 206, 60), soft=10, line=4, shade=0.45, hi=0.7)

    def face_fn(p, eyes, mouth):
        face(p, 210, 228, 112, eyes, mouth, eye_gap=0.4, mouth_y=0.42, eye_size=1.05)

    return build(420, 440, body, face_fn, anchor=(210, 225), outline=0, margin=60)


def bun_char():
    def body(p):
        p.shape("ellipse", (110, 102, 96, 74), (214, 140, 62), shade=0.5, hi=0.8)
        p.shape("ellipse", (110, 80, 70, 36), (226, 160, 80), line=0, shade=0, hi=0.6)
        p.shape("line", ([(55, 62), (110, 52), (165, 62)], 15), (255, 250, 240), line=2)
        p.shape("line", ([(110, 32), (106, 80), (110, 118)], 15), (255, 250, 240), line=2)

    def face_fn(p, eyes, mouth):
        face(p, 110, 118, 80, eyes, mouth, eye_gap=0.42, eye_y=0.0, mouth_y=0.42)

    return build(220, 200, body, face_fn, anchor=(110, 176))


def earth_char():
    def body(p):
        p.glow("ellipse", (260, 260, 236, 236), (150, 200, 255), alpha=0.7, blur=24)
        em = p.shape("ellipse", (260, 260, 220, 220), (80, 155, 240), shade=0.55, hi=0.6)
        green = (110, 200, 110)
        for pts in (
            [(120, 150), (200, 110), (250, 160), (220, 230), (150, 250), (100, 210)],
            [(300, 260), (380, 230), (420, 300), (360, 380), (310, 350)],
            [(160, 330), (230, 320), (250, 400), (190, 430), (150, 390)],
            [(320, 110), (380, 130), (360, 170), (310, 160)],
        ):
            p.shape("smooth", pts, green, line=2.5, clip=em)
        for cx_, cy_ in ((150, 120), (395, 360), (300, 455)):
            for dx in (-28, 0, 28):
                p.shape("ellipse", (cx_ + dx, cy_ - (10 if dx == 0 else 0), 30, 22), (255, 255, 255), line=0, clip=em, shade=0.2)

    def face_fn(p, eyes, mouth):
        face(p, 260, 270, 120, eyes, mouth, eye_gap=0.38, mouth_y=0.45)

    return build(520, 520, body, face_fn, anchor=(260, 260), outline=0, margin=50)


def diamond_char():
    def body(p):
        cx, ty, my, by = 230, 90, 190, 420
        p.glow("ellipse", (cx, 230, 210, 180), (190, 230, 255), alpha=0.7, blur=30)
        outer = [(cx - 110, ty), (cx + 110, ty), (cx + 190, my), (cx, by), (cx - 190, my)]
        dm = p.shape("poly", outer, (140, 210, 255), line=4, shade=0.3, hi=0.8)
        facets = [
            ([(cx - 110, ty), (cx - 40, ty), (cx - 80, my)], (200, 240, 255)),
            ([(cx - 40, ty), (cx + 40, ty), (cx, my)], (170, 225, 255)),
            ([(cx + 40, ty), (cx + 110, ty), (cx + 80, my)], (120, 190, 250)),
            ([(cx - 190, my), (cx - 80, my), (cx, by)], (160, 220, 255)),
            ([(cx + 80, my), (cx + 190, my), (cx, by)], (90, 165, 240)),
        ]
        for pts, c in facets:
            p.shape("poly", pts, c, line=1.5, lc=(235, 250, 255), clip=dm, shade=0.15, hi=0.4)
        p.shape("line", ([(cx - 190, my), (cx + 190, my)], 3), (235, 250, 255), flat=True, clip=dm)

    def face_fn(p, eyes, mouth):
        face(p, 230, 250, 90, eyes, mouth, eye_gap=0.5, mouth_y=0.5)

    return build(460, 440, body, face_fn, anchor=(230, 240), outline=0, margin=80)


# ---------------- props ----------------
def sack():
    def body(p):
        burlap = (214, 176, 118)
        p.shape("smooth", [(55, 70), (125, 70), (160, 170), (150, 230), (90, 245), (30, 230), (20, 170)], burlap)
        for k in range(4):
            p.shape("arc", (90, 160 + k * 22, 60, 14, 20, 160, 2), darker(burlap, 0.82), flat=True)
        for dx, dy, rr in ((-28, 52, 30), (0, 40, 34), (28, 52, 30), (0, 62, 26)):
            p.shape("ellipse", (90 + dx, dy, rr, rr * 0.9), (252, 252, 252), shade=0.3)
        p.shape("rrect", (48, 70, 132, 86, 8), (170, 110, 60))

    return build(180, 260, body, anchor=(90, 248))


def blacksack():
    def body(p):
        burlap = (214, 176, 118)
        p.shape("smooth", [(55, 70), (125, 70), (160, 170), (150, 230), (90, 245), (30, 230), (20, 170)], burlap)
        for k in range(4):
            p.shape("arc", (90, 160 + k * 22, 60, 14, 20, 160, 2), darker(burlap, 0.82), flat=True)
        for dx, dy, rr in ((-28, 52, 30), (0, 40, 34), (28, 52, 30), (0, 62, 26)):
            p.shape("ellipse", (90 + dx, dy, rr, rr * 0.9), (95, 88, 108), shade=0.3)
        p.shape("rrect", (48, 70, 132, 86, 8), (170, 110, 60))

    return build(180, 260, body, anchor=(90, 248))


def boat(width=600):
    """A rowing boat; the rim sits at y~75, so people stand behind it with their feet hidden."""
    X = 60

    def body(p):
        wood = (196, 120, 62)
        for sx in (-1, 1):
            p.shape("line", ([(X + 300 + sx * 150, 20), (X + 300 + sx * 300, 200)], 12), (150, 95, 55))
            p.shape("line", ([(X + 300 + sx * 285, 182), (X + 300 + sx * 318, 224)], 30), (150, 95, 55))
        hm = p.shape("smooth", [(X + 20, 70), (X + 300, 92), (X + 580, 70), (X + 520, 200), (X + 300, 226), (X + 80, 200)], wood)
        for k, yy in enumerate((110, 145, 180)):
            p.shape("arc", (X + 300, yy - 90, 290 - k * 12, 110, 20, 160, 3), darker(wood, 0.8), flat=True, clip=hm)
        p.shape("rrect", (X + 20, 62, X + 580, 86, 12), lighter(wood, 0.2))

    sp = build(720, 300, body, anchor=(360, 160))
    return scaled(sp, width / 600) if width != 600 else sp


def brick():
    def body(p):
        p.shape("rrect", (6, 6, 94, 50, 8), (215, 110, 80), shade=0.3, hi=0.6)

    return build(100, 56, body, outline=2, anchor=(50, 28))


def tray(n=3):
    def body(p):
        p.shape("rrect", (10, 40, 30 + n * 130, 70, 14), (200, 205, 215), shade=0.2, hi=0.7)

    return build(40 + n * 130, 80, body, anchor=((40 + n * 130) / 2, 56))


def butterfly(col):
    def body(p):
        for sx in (-1, 1):
            p.shape("ellipse", (40 + sx * 20, 28, 20, 18), col, line=2)
            p.shape("ellipse", (40 + sx * 16, 52, 14, 13), lighter(col, 0.3), line=2)
        p.shape("rrect", (37, 20, 43, 64, 3), (70, 50, 70), line=0)

    return build(80, 76, body, outline=0, anchor=(40, 40)).get()


def music_note(col):
    from .art import note_glyph

    def body(p):
        note_glyph(p, 26, 70, 24, col)

    return build(80, 90, body, outline=2, anchor=(40, 45)).get()


def twinkle_star(col=(255, 240, 150), r=16):
    def body(p):
        p.glow("ellipse", (r * 2, r * 2, r * 1.2, r * 1.2), col, alpha=0.7, blur=r * 0.5)
        p.shape("poly", star_pts(r * 2, r * 2, r, 0.45), col, soft=r * 0.08, line=0, shade=0, hi=0.5)

    return build(r * 4, r * 4, body, outline=0, anchor=(r * 2, r * 2)).get()


def heart(col=(255, 120, 150)):
    def body(p):
        p.shape("smooth", [(40, 70), (10, 40), (16, 14), (40, 22), (64, 14), (70, 40)], col, line=2.5)

    return build(80, 80, body, outline=0, anchor=(40, 40)).get()


__all__ = ["EYE", "Sprite", "person", "animal", "star_char", "bun_char", "earth_char", "diamond_char", "sack", "boat"]
