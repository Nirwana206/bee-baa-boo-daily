"""Puts the karaoke lyrics, title and sparkles over rendered 3D frames, with a soft glow, and encodes the video."""

import os

import numpy as np
from PIL import Image, ImageFilter

from . import video


def bloom(img, strength=0.35, threshold=0.72):
    """A cheap glow around bright things (the star, windows, sparkles), done at quarter size."""
    small = img.convert("RGB").resize((img.width // 4, img.height // 4), Image.BILINEAR)
    a = np.asarray(small, np.float32) / 255
    lum = a @ np.array([0.3, 0.55, 0.15], np.float32)
    mask = np.clip((lum - threshold) / (1 - threshold), 0, 1)[..., None]
    glow = Image.fromarray((a * mask * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(10))
    g = np.asarray(glow.resize(img.size, Image.BILINEAR), np.float32) / 255 * strength
    base = np.asarray(img.convert("RGB"), np.float32) / 255
    out = 1 - (1 - base) * (1 - g)  # screen blend
    return Image.fromarray((out * 255).astype(np.uint8)).convert("RGBA")


class Renderer3D(video.Renderer):
    def __init__(self, frames_dir, src_fps, *a, wide=False, **kw):
        if wide:  # 16:9 for long videos, lyrics panel along the bottom
            self.W, self.H, self.PANEL_Y, self.PANEL_X = 1920, 1080, 700, 300
        super().__init__(*a, **kw)
        self.files = sorted(f for f in os.listdir(frames_dir) if f.endswith(".png"))
        if not self.files:
            raise RuntimeError(f"no 3D frames in {frames_dir}")
        self.dir, self.src_fps = frames_dir, src_fps
        self._cache = (None, None)
        self.segs = [[0.0, self.dur, "3d"]]  # the camera cuts are inside the render
        self.moves = [(1, 0, 0)]

    def _view(self, si, t):
        idx = min(int(round(t * self.src_fps)), len(self.files) - 1)
        if self._cache[0] != idx:
            im = Image.open(os.path.join(self.dir, self.files[idx])).convert("RGBA")
            self._cache = (idx, bloom(im.resize((self.W, self.H), Image.LANCZOS)))
        return self._cache[1].copy()
