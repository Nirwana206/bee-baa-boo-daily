"""Free singing voice: Kokoro TTS per syllable, re-pitched and stretched onto a melody with WORLD."""

import os
from pathlib import Path

import numpy as np
import pyworld as pw
from kokoro_onnx import Kokoro

SR = 24000
FP = 5.0  # ms per WORLD frame
MODEL_DIR = Path(os.environ.get("BBB_MODELS", Path(__file__).resolve().parent.parent / "models"))
_k = None


def tts(ph, voice):
    global _k
    if _k is None:
        _k = Kokoro(str(MODEL_DIR / "kokoro-v1.0.onnx"), str(MODEL_DIR / "voices-v1.0.bin"))
    a, sr = _k.create(ph, voice=voice, speed=0.95, is_phonemes=True, trim=True)
    if sr != SR:
        raise RuntimeError(f"unexpected sample rate {sr}")
    a = a.astype(np.float64)
    env = np.sqrt(np.convolve(a * a, np.ones(240) / 240, mode="same"))
    on = np.where(env > env.max() * 0.03)[0]
    a = a[max(on[0] - 120, 0) : on[-1] + 240]
    return a


def analyse(x):
    f0, t = pw.harvest(x, SR, frame_period=FP, f0_floor=70, f0_ceil=600)
    sp = pw.cheaptrick(x, f0, t, SR)
    ap = pw.d4c(x, f0, t, SR)
    return f0, sp, ap


def _resample_idx(n_in, n_out):
    return np.clip(np.round(np.linspace(0, n_in - 1, max(n_out, 1))).astype(int), 0, n_in - 1)


def _interp(f0, sp, ap, pos):
    """Linear interpolation of WORLD frames at fractional positions."""
    lo = np.floor(pos).astype(int)
    hi = np.minimum(lo + 1, len(f0) - 1)
    w = (pos - lo)[:, None]
    lsp = np.log(sp + 1e-16)
    sp2 = np.exp(lsp[lo] * (1 - w) + lsp[hi] * w)
    ap2 = ap[lo] * (1 - w) + ap[hi] * w
    f2 = np.where((f0[lo] > 0) & (f0[hi] > 0), f0[lo] * (1 - w[:, 0]) + f0[hi] * w[:, 0], f0[np.round(pos).astype(int)])
    return f2, sp2, ap2


def fit(f0, sp, ap, n_target):
    """Stretch so the vowel holds; consonants stay near natural speed."""
    n = len(f0)
    v = np.where(f0 > 0)[0]
    a, b = (v[0], v[-1] + 1) if len(v) else (n // 3, 2 * n // 3)
    head, tail = a, n - b
    vl = b - a
    keep_in, keep_out = int(vl * 0.3), int(vl * 0.25)
    mid0, mid1 = a + keep_in, b - keep_out
    fixed = head + keep_in + keep_out + tail
    if n_target <= fixed + 4:
        pos = np.linspace(0, n - 1, max(n_target, 1))
    else:
        mid = np.linspace(mid0, max(mid1 - 1, mid0), n_target - fixed)
        pos = np.concatenate([np.arange(0, mid0), mid, np.arange(mid1, n)]).astype(float)
    f2, sp2, ap2 = _interp(f0, sp, ap, pos)
    # gentle swell and release on each note
    m = len(f2)
    tt = np.arange(m) / m
    gain = (0.8 + 0.2 * np.sin(np.pi * np.clip(tt * 1.4, 0, 1))) * np.clip((1 - tt) / 0.08, 0.5, 1)
    return f2, sp2 * (gain**2)[:, None], ap2


def sing(syllables, voice="af_heart", formant=1.06, total_frames=None):
    """syllables: list of (phonemes or None for rest, start_s, dur_s, freq_hz)."""
    if total_frames is None:
        end = max(s + d for _, s, d, _ in syllables)
        total_frames = int(end * 1000 / FP) + 200
    F0 = np.zeros(total_frames)
    SP = None
    AP = None
    cache = {}
    prev_f = None
    for ph, start, dur, hz in syllables:
        i0 = int(start * 1000 / FP)
        n = int(dur * 1000 / FP)
        if ph not in cache:
            cache[ph] = analyse(tts(ph, voice))
        f0, sp, ap = fit(*cache[ph], n)
        if SP is None:
            SP = np.tile(sp[:1] * 1e-8, (total_frames, 1))
            AP = np.ones((total_frames, sp.shape[1]))
        n = len(f0)
        tt = np.arange(n) * FP / 1000
        target = np.full(n, hz)
        if prev_f:  # glide in from the previous note
            g = np.clip(tt / 0.06, 0, 1)
            target = np.exp(np.log(prev_f) * (1 - g) + np.log(hz) * g)
        depth = np.clip((tt - 0.22) / 0.3, 0, 1) * 0.022  # ~ +-38 cents
        vib = 1 + depth * np.sin(2 * np.pi * 5.4 * tt)
        jitter = 1 + 0.003 * np.sin(2 * np.pi * 1.3 * tt + start)
        newf = np.where(f0 > 0, target * vib * jitter, 0)
        F0[i0 : i0 + n] = newf
        SP[i0 : i0 + n] = sp
        AP[i0 : i0 + n] = ap
        prev_f = hz
    # smooth spectral joins
    logsp = np.log(SP + 1e-16)
    k = np.array([0.25, 0.5, 0.25])
    for j in range(logsp.shape[1]):
        logsp[:, j] = np.convolve(logsp[:, j], k, mode="same")
    SP = np.exp(logsp)
    if formant != 1.0:  # brighter, younger timbre
        bins = SP.shape[1]
        src = np.clip(np.arange(bins) / formant, 0, bins - 1)
        lo = np.floor(src).astype(int)
        hi = np.minimum(lo + 1, bins - 1)
        w = src - lo
        SP = SP[:, lo] * (1 - w) + SP[:, hi] * w
    y = pw.synthesize(F0, np.ascontiguousarray(SP), np.ascontiguousarray(AP), SR, frame_period=FP)
    return y / (np.max(np.abs(y)) + 1e-9)
