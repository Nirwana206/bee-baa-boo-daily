"""A small cartoon drawing kit: soft-shaded shapes with rounded outlines, drawn supersampled with numpy + Pillow."""

import math

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

WHITE = np.array([255, 255, 255], np.float32)
TINT = np.array([70, 50, 120], np.float32)


def rgb(c):
    return np.asarray(c[:3], np.float32)


def darker(c, k=0.55):
    return tuple(np.clip(rgb(c) * k + TINT * (1 - k) * 0.25, 0, 255).astype(int))


def lighter(c, k=0.3):
    return tuple(np.clip(rgb(c) + (WHITE - rgb(c)) * k, 0, 255).astype(int))


def mix(a, b, t):
    return tuple(np.clip(rgb(a) * (1 - t) + rgb(b) * t, 0, 255).astype(int))


def catmull(pts, closed=True, steps=10):
    """Smooth curve through points."""
    p = list(pts)
    n = len(p)
    out = []
    rng = range(n) if closed else range(n - 1)
    for i in rng:
        p0 = p[(i - 1) % n] if closed or i > 0 else p[0]
        p1, p2 = p[i], p[(i + 1) % n]
        p3 = p[(i + 2) % n] if closed or i + 2 < n else p[-1]
        for s in range(steps):
            t = s / steps
            t2, t3 = t * t, t * t * t
            out.append(
                tuple(
                    0.5
                    * (
                        2 * p1[k]
                        + (-p0[k] + p2[k]) * t
                        + (2 * p0[k] - 5 * p1[k] + 4 * p2[k] - p3[k]) * t2
                        + (-p0[k] + 3 * p1[k] - 3 * p2[k] + p3[k]) * t3
                    )
                    for k in range(2)
                )
            )
    if not closed:
        out.append(p[-1])
    return out


def star_pts(cx, cy, r, inner=0.5, n=5, rot=-90):
    pts = []
    for i in range(n * 2):
        a = math.radians(rot + i * 180 / n)
        rr = r if i % 2 == 0 else r * inner
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    return pts


class Pen:
    """An RGBA canvas (premultiplied float) drawn at `ss` times the output size."""

    def __init__(self, w, h, ss=2):
        self.w, self.h, self.ss = int(w), int(h), ss
        self.a = np.zeros((self.h * ss, self.w * ss, 4), np.float32)
        self.off = (0, 0)

    def copy(self):
        p = Pen.__new__(Pen)
        p.w, p.h, p.ss, p.a, p.off = self.w, self.h, self.ss, self.a.copy(), self.off
        return p

    # ---------- geometry ----------
    def _bounds(self, kind, a):
        x0, y0, x1, y1 = self._bounds0(kind, a)
        return x0 + self.off[0], y0 + self.off[1], x1 + self.off[0], y1 + self.off[1]

    def _bounds0(self, kind, a):
        if kind == "ellipse":
            cx, cy, rx, ry = a
            return cx - rx, cy - ry, cx + rx, cy + ry
        if kind in ("poly", "smooth"):
            xs, ys = [p[0] for p in a], [p[1] for p in a]
            return min(xs), min(ys), max(xs), max(ys)
        if kind == "rrect":
            return a[0], a[1], a[2], a[3]
        if kind == "line":
            pts, w = a
            xs, ys = [p[0] for p in pts], [p[1] for p in pts]
            return min(xs) - w, min(ys) - w, max(xs) + w, max(ys) + w
        if kind == "arc":
            cx, cy, rx, ry, _, _, w = a
            return cx - rx - w, cy - ry - w, cx + rx + w, cy + ry + w
        if kind == "chord":
            cx, cy, rx, ry, _, _ = a
            return cx - rx, cy - ry, cx + rx, cy + ry
        raise ValueError(kind)

    def _draw(self, d, kind, a, ox, oy):
        s = self.ss

        fx, fy = self.off

        def P(x, y):
            return (x + fx) * s - ox, (y + fy) * s - oy

        if kind == "ellipse":
            cx, cy, rx, ry = a
            d.ellipse([*P(cx - rx, cy - ry), *P(cx + rx, cy + ry)], fill=255)
        elif kind == "poly":
            d.polygon([P(*p) for p in a], fill=255)
        elif kind == "smooth":
            d.polygon([P(*p) for p in catmull(a)], fill=255)
        elif kind == "rrect":
            x0, y0, x1, y1, r = a
            d.rounded_rectangle([*P(x0, y0), *P(x1, y1)], max(0, r * s), fill=255)
        elif kind == "line":
            pts, w = a
            pp = [P(*p) for p in pts]
            if len(pp) > 2:
                pp = [P(*p) for p in catmull(pts, closed=False, steps=8)]
            d.line(pp, fill=255, width=max(1, int(w * s)), joint="curve")
            for x, y in (pp[0], pp[-1]):
                rr = w * s / 2
                d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=255)
        elif kind == "arc":
            cx, cy, rx, ry, a0, a1, w = a
            d.arc([*P(cx - rx, cy - ry), *P(cx + rx, cy + ry)], a0, a1, fill=255, width=max(1, int(w * s)))
            for ang in (a0, a1):  # round caps, centred on the stroke
                nx, ny = math.cos(math.radians(ang)), math.sin(math.radians(ang))
                X, Y = P(cx + (rx - w / 2) * nx, cy + (ry - w / 2) * ny)
                rr = w * s / 2
                d.ellipse([X - rr, Y - rr, X + rr, Y + rr], fill=255)
        elif kind == "chord":
            cx, cy, rx, ry, a0, a1 = a
            d.chord([*P(cx - rx, cy - ry), *P(cx + rx, cy + ry)], a0, a1, fill=255)

    def mask(self, kind, a, pad=0, soft=0):
        """Returns (x0, y0, mask) where mask is a float array in [0,1] at canvas resolution."""
        s = self.ss
        bx0, by0, bx1, by1 = self._bounds(kind, a)
        p = pad + soft * 3 + 2
        x0 = max(0, int((bx0 - p) * s))
        y0 = max(0, int((by0 - p) * s))
        x1 = min(self.w * s, int(math.ceil((bx1 + p) * s)))
        y1 = min(self.h * s, int(math.ceil((by1 + p) * s)))
        if x1 <= x0 or y1 <= y0:
            return x0, y0, np.zeros((0, 0), np.float32)
        im = Image.new("L", (x1 - x0, y1 - y0), 0)
        self._draw(ImageDraw.Draw(im), kind, a, x0, y0)
        m = np.asarray(im, np.float32) / 255
        if soft:
            m = ndimage.gaussian_filter(m, soft * s)
            m = np.clip((m - 0.5) * 6 + 0.5, 0, 1)
        return x0, y0, m

    # ---------- compositing ----------
    def _over(self, x0, y0, rgbarr, alpha):
        h, w = alpha.shape
        if h == 0 or w == 0:
            return
        dst = self.a[y0 : y0 + h, x0 : x0 + w]
        al = alpha[..., None]
        dst[..., :3] = rgbarr / 255 * al + dst[..., :3] * (1 - al)
        dst[..., 3:] = al + dst[..., 3:] * (1 - al)

    def _under(self, x0, y0, color, alpha):
        h, w = alpha.shape
        dst = self.a[y0 : y0 + h, x0 : x0 + w]
        da = dst[..., 3:]
        al = alpha[..., None] * (1 - da)
        dst[..., :3] += rgb(color) / 255 * al
        dst[..., 3:] += al

    def alpha_at(self, x0, y0, h, w):
        return self.a[y0 : y0 + h, x0 : x0 + w, 3]

    def shape(
        self,
        kind,
        a,
        color,
        line=3.0,
        lc=None,
        shade=0.5,
        hi=0.55,
        light=(-0.38, -0.5),
        soft=0,
        clip=None,
        alpha=1.0,
        flat=False,
        inside=False,
    ):
        """Draw a shaded shape with a rounded outline. Returns the mask tuple for clipping later details.

        clip: a mask tuple; the shape is limited to it.  inside=True clips to what is already on the canvas.
        """
        lw = 0 if flat else line
        x0, y0, m = self.mask(kind, a, pad=lw + 2, soft=soft)
        if m.size == 0:
            return x0, y0, m
        if clip is not None:
            m = m * _crop_mask(clip, x0, y0, m.shape)
        if inside:
            m = m * self.alpha_at(x0, y0, *m.shape)
        m = m * alpha
        col = rgb(color)
        if flat or (shade == 0 and hi == 0):
            arr = np.broadcast_to(col, m.shape + (3,))
        else:
            bx0, by0, bx1, by1 = self._bounds(kind, a)
            cx, cy = (bx0 + bx1) / 2, (by0 + by1) / 2
            rx, ry = max((bx1 - bx0) / 2, 1), max((by1 - by0) / 2, 1)
            ys = (np.arange(m.shape[0]) + y0) / self.ss
            xs = (np.arange(m.shape[1]) + x0) / self.ss
            u = ((xs - cx) / rx)[None, :]
            v = ((ys - cy) / ry)[:, None]
            li = np.exp(-((u - light[0]) ** 2 + (v - light[1]) ** 2) / 0.28) * hi
            dk = np.clip(0.5 * u + 0.85 * v - 0.1, 0, 1.3) ** 1.5 * shade
            shadow_col = col * 0.7 + TINT * 0.12
            arr = col[None, None] + (WHITE - col)[None, None] * (li[..., None] * 0.45)
            arr = arr + (shadow_col - col)[None, None] * np.clip(dk, 0, 1)[..., None]
        if lw > 0:
            inside_px = m > 0.5
            if inside_px.any():
                dist = ndimage.distance_transform_edt(~inside_px)
                ring = np.clip(lw * self.ss + 0.7 - dist, 0, 1) * (alpha if clip is None else 1)
                if clip is not None:
                    ring = ring * _crop_mask(clip, x0, y0, m.shape)
                if inside:
                    ring = ring * self.alpha_at(x0, y0, *m.shape)
                self._over(x0, y0, np.broadcast_to(rgb(lc or darker(color)), m.shape + (3,)), ring)
        self._over(x0, y0, arr, m)
        return x0, y0, m

    def flat(self, kind, a, color, alpha=1.0, clip=None, inside=False, soft=0):
        return self.shape(kind, a, color, flat=True, alpha=alpha, clip=clip, inside=inside, soft=soft)

    def glow(self, kind, a, color, alpha=0.6, blur=10, inside=False):
        x0, y0, m = self.mask(kind, a, pad=blur * 3)
        if m.size == 0:
            return
        m = ndimage.gaussian_filter(m, blur * self.ss) * alpha
        if inside:
            m = m * self.alpha_at(x0, y0, *m.shape)
        self._over(x0, y0, np.broadcast_to(rgb(color), m.shape + (3,)), m)

    def gradient(self, stops, box=None):
        """Vertical gradient fill. stops: [(t, color), ...]."""
        h, w = self.a.shape[:2]
        t = np.linspace(0, 1, h)
        cols = np.stack([np.interp(t, [s[0] for s in stops], [s[1][k] for s in stops]) for k in range(3)], -1)
        self.a[..., :3] = cols[:, None, :] / 255
        self.a[..., 3] = 1

    def outline_all(self, lw=4, color=(60, 35, 70)):
        al = self.a[..., 3]
        dist = ndimage.distance_transform_edt(al < 0.5)
        ring = np.clip(lw * self.ss + 0.7 - dist, 0, 1)
        self._under(0, 0, color, ring)

    def soft_shadow(self, cx, cy, rx, ry, alpha=0.25, blur=8):
        self.glow("ellipse", (cx, cy, rx, ry), (40, 30, 70), alpha=alpha, blur=blur)

    def paste(self, img, x, y):
        """Composite a PIL RGBA image (output resolution) at x,y (top-left), scaled up to the canvas."""
        s = self.ss
        im = img.resize((img.width * s, img.height * s), Image.BICUBIC).convert("RGBa")
        arr = np.asarray(im, np.float32) / 255
        X, Y = int(x * s), int(y * s)
        h, w = arr.shape[:2]
        ys, xs = max(0, -Y), max(0, -X)
        ye, xe = min(h, self.a.shape[0] - Y), min(w, self.a.shape[1] - X)
        if ye <= ys or xe <= xs:
            return
        src = arr[ys:ye, xs:xe]
        dst = self.a[Y + ys : Y + ye, X + xs : X + xe]
        dst[:] = src + dst * (1 - src[..., 3:])

    def image(self):
        """Downsample to a PIL RGBA image at output size."""
        arr = (np.clip(self.a, 0, 1) * 255 + 0.5).astype(np.uint8)
        im = Image.fromarray(arr, "RGBa")
        if self.ss != 1:
            im = im.resize((self.w, self.h), Image.LANCZOS)
        return im.convert("RGBA")


def _crop_mask(mt, x0, y0, shape):
    """Place mask tuple mt=(mx0,my0,m) into a window at (x0,y0) of `shape`."""
    mx0, my0, m = mt
    out = np.zeros(shape, np.float32)
    h, w = shape
    ys0, xs0 = max(y0, my0), max(x0, mx0)
    ye, xe = min(y0 + h, my0 + m.shape[0]), min(x0 + w, mx0 + m.shape[1])
    if ye > ys0 and xe > xs0:
        out[ys0 - y0 : ye - y0, xs0 - x0 : xe - x0] = m[ys0 - my0 : ye - my0, xs0 - mx0 : xe - mx0]
    return out


def union(*masks):
    """Union of mask tuples (same canvas)."""
    x0 = min(m[0] for m in masks)
    y0 = min(m[1] for m in masks)
    x1 = max(m[0] + m[2].shape[1] for m in masks)
    y1 = max(m[1] + m[2].shape[0] for m in masks)
    out = np.zeros((y1 - y0, x1 - x0), np.float32)
    for m in masks:
        out = np.maximum(out, _crop_mask(m, x0, y0, out.shape))
    return x0, y0, out


# ---------------- faces ----------------
EYE = (45, 30, 55)
MOUTH = (150, 45, 70)
TONGUE = (250, 130, 150)
CHEEK = (255, 120, 140)


def face(
    p,
    cx,
    cy,
    r,
    eyes=True,
    mouth=False,
    eye_gap=0.36,
    eye_y=0.0,
    mouth_y=0.36,
    cheeks=True,
    eye_size=1.0,
    mouth_w=1.0,
    lash=False,
):
    """A cute face. r is roughly the head radius."""
    es = eye_size
    for sx in (-1, 1):
        ex, ey = cx + sx * eye_gap * r, cy + eye_y * r
        if eyes:
            p.shape("ellipse", (ex, ey, 0.12 * r * es, 0.155 * r * es), EYE, line=0, shade=0.2, hi=0)
            p.flat("ellipse", (ex - 0.035 * r * es, ey - 0.06 * r * es, 0.05 * r * es, 0.055 * r * es), (255, 255, 255))
            p.flat("ellipse", (ex + 0.045 * r * es, ey + 0.055 * r * es, 0.022 * r * es, 0.022 * r * es), (255, 255, 255))
            if lash:
                for k in (0, 1):
                    bx, by = ex + sx * (0.1 + 0.03 * k) * r * es, ey - (0.11 - 0.05 * k) * r * es
                    p.shape("line", ([(bx, by), (bx + sx * 0.07 * r, by - 0.035 * r)], 0.03 * r), EYE, flat=True)
        else:
            p.shape("arc", (ex, ey + 0.05 * r, 0.11 * r * es, 0.09 * r * es, 195, 345, 0.045 * r), EYE, flat=True)
        if cheeks:
            p.glow(
                "ellipse",
                (cx + sx * (eye_gap + 0.16) * r, cy + (eye_y + 0.26) * r, 0.12 * r, 0.07 * r),
                CHEEK,
                alpha=0.75,
                blur=max(2, r * 0.05),
            )
    my = cy + mouth_y * r
    mw = mouth_w
    if mouth:
        mt = p.shape(
            "ellipse", (cx, my + 0.04 * r, 0.15 * r * mw, 0.15 * r), MOUTH, line=0.012 * r + 1.5, lc=EYE, shade=0.2, hi=0
        )
        p.shape("ellipse", (cx, my + 0.15 * r, 0.1 * r * mw, 0.07 * r), TONGUE, flat=True, clip=mt)
    else:
        p.shape("arc", (cx, my - 0.08 * r, 0.15 * r * mw, 0.13 * r, 25, 155, 0.048 * r), EYE, flat=True)


def note_glyph(p, x, y, s, color):
    """A musical note (quaver) with its head at x,y."""
    p.shape("ellipse", (x, y, 0.55 * s, 0.42 * s), color, line=2.5)
    p.shape("rrect", (x + 0.38 * s, y - 1.9 * s, x + 0.56 * s, y - 0.1 * s, 0.08 * s), color, line=2.5)
    p.shape(
        "smooth",
        [
            (x + 0.47 * s, y - 1.9 * s),
            (x + 1.2 * s, y - 1.45 * s),
            (x + 1.1 * s, y - 0.9 * s),
            (x + 0.9 * s, y - 1.3 * s),
            (x + 0.5 * s, y - 1.45 * s),
        ],
        color,
        line=2.5,
    )
