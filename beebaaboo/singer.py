"""Free singing voice: Kokoro TTS per syllable, re-pitched and stretched onto a melody with WORLD."""

import os
from pathlib import Path

import numpy as np
import pyworld as pw
from kokoro_onnx import Kokoro
from scipy.signal import butter, sosfilt

SR = 24000
FP = 5.0  # ms per WORLD frame
MODEL_DIR = Path(os.environ.get("BBB_MODELS", Path(__file__).resolve().parent.parent / "models"))
_k = None
_SOFT = butter(2, 7000, "lowpass", fs=SR, output="sos")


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


def _plain(ph):
    return ph.replace("ˈ", "").replace("ˌ", "")


def split_word(phs, voice):
    """Sing a split word as one word: synthesize it whole, then cut it into its syllables at the energy dips."""
    f0, sp, ap = analyse(tts("".join(phs), voice))
    n = len(f0)
    e = np.convolve(np.log(sp.sum(1) + 1e-16), np.ones(5) / 5, mode="same")
    w = np.array([max(len(_plain(p)), 1) for p in phs], float)
    cuts = [0]
    for j, c in enumerate(np.cumsum(w)[:-1] / w.sum()):
        guess = int(c * n)
        span = int(0.4 * n * min(w[j], w[j + 1]) / w.sum())
        lo, hi = max(cuts[-1] + 2, guess - span), min(n - 2, guess + span)
        cuts.append(lo + int(np.argmin(e[lo : hi + 1])) if hi > lo else max(guess, cuts[-1] + 1))
    cuts.append(n)
    return [(f0[a:b], sp[a:b], ap[a:b]) for a, b in zip(cuts[:-1], cuts[1:], strict=True)]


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
    """syllables: list of (phonemes, start_s, dur_s, freq_hz); phonemes may be (word_syllables, index)."""
    if total_frames is None:
        end = max(s + d for _, s, d, _ in syllables)
        total_frames = int(end * 1000 / FP) + 200
    F0 = np.zeros(total_frames)
    SP = None
    AP = None
    prev_f = None
    cache = {}
    placed = []
    for ph, start, dur, hz in syllables:
        if isinstance(ph, tuple):  # (phonemes of every syllable in the word, which syllable)
            phs, k = ph
            if phs not in cache:
                cache[phs] = split_word(phs, voice)
            src = cache[phs][k]
        else:
            if ph not in cache:
                cache[ph] = analyse(tts(ph, voice))
            src = cache[ph]
        f0, sp, ap = fit(*src, int(dur * 1000 / FP))
        v = f0 > 0
        level = sp[v].sum(1).mean() if v.any() else None
        placed.append((start, hz, f0, sp, ap, level))
    levels = [p[5] for p in placed if p[5]]
    ref = float(np.median(levels)) if levels else 1.0
    for start, hz, f0, sp, ap, level in placed:
        if level:  # even out loud and quiet syllables (most of the way, not fully)
            sp = sp * np.clip((ref / level) ** 0.7, 0.35, 2.5)
        i0 = int(start * 1000 / FP)
        if SP is None:
            SP = np.tile(sp[:1] * 1e-8, (total_frames, 1))
            AP = np.ones((total_frames, sp.shape[1]))
        n = min(len(f0), total_frames - i0)
        f0, sp, ap = f0[:n], sp[:n], ap[:n]
        ramp = min(3, n // 4)
        if ramp:  # 15 ms fade on each note's spectrum so notes don't click in and out
            fade = np.ones(n)
            fade[:ramp] = np.linspace(0.15, 1, ramp)
            fade[n - ramp :] = np.linspace(1, 0.15, ramp)
            sp = sp * (fade**2)[:, None]
        tt = np.arange(n) * FP / 1000
        target = np.full(n, hz)
        if prev_f:  # glide in from the previous note
            g = np.clip(tt / 0.06, 0, 1)
            target = np.exp(np.log(prev_f) * (1 - g) + np.log(hz) * g)
        depth = np.clip((tt - 0.22) / 0.3, 0, 1) * 0.022  # ~ +-38 cents
        vib = 1 + depth * np.sin(2 * np.pi * 5.4 * tt)
        jitter = 1 + 0.003 * np.sin(2 * np.pi * 1.3 * tt + start)
        F0[i0 : i0 + n] = np.where(f0 > 0, target * vib * jitter, 0)
        SP[i0 : i0 + n] = sp
        AP[i0 : i0 + n] = ap
        prev_f = hz
    # smooth spectral joins
    logsp = np.log(SP + 1e-16)
    k = np.array([0.25, 0.5, 0.25])
    for j in range(logsp.shape[1]):
        logsp[:, j] = np.convolve(logsp[:, j], k, mode="same")
        AP[:, j] = np.convolve(AP[:, j], k, mode="same")
    SP = np.exp(logsp)
    AP = np.clip(AP, 0.0, 1.0)
    # Voiced frames: keep the noise between harmonics low (less rasp) but never make the top band a pure
    # pulse train (that buzzes and sounds distorted). Unvoiced frames (consonants) keep their own noise.
    bins = AP.shape[1]
    fhz = np.arange(bins) * SR / 2 / (bins - 1)
    cap = 10 ** (np.interp(fhz, [0, 1000, 3000, 6000, 9000], [-35, -30, -20, -10, 0]) / 10)
    floor = 10 ** (np.interp(fhz, [0, 4000, 7000, 12000], [-60, -25, -9, -6]) / 10)
    voiced = (F0 > 0)[:, None]
    AP = np.where(voiced, np.clip(AP, floor, np.maximum(cap, floor)), AP)
    if formant != 1.0:  # brighter, younger timbre
        bins = SP.shape[1]
        src = np.clip(np.arange(bins) / formant, 0, bins - 1)
        lo = np.floor(src).astype(int)
        hi = np.minimum(lo + 1, bins - 1)
        w = src - lo
        SP = SP[:, lo] * (1 - w) + SP[:, hi] * w
    y = pw.synthesize(F0, np.ascontiguousarray(SP), np.ascontiguousarray(AP), SR, frame_period=FP)
    y = sosfilt(_SOFT, y)  # round off the sharp edges of the vocoder's pulses
    return y / (np.max(np.abs(y)) + 1e-9)
