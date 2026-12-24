"""Backing music and the final mix, all synthesized in numpy."""

import json
import math
import shutil
import subprocess

import numpy as np
from scipy.signal import butter, fftconvolve, resample_poly, sosfilt

SR = 44100
NOTE = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}
KEYS = {  # chord name -> notes (low octave) for I, IV, V, vi
    "C": {"I": ["C3", "E3", "G3"], "IV": ["F2", "A2", "C3"], "V": ["G2", "B2", "D3"], "vi": ["A2", "C3", "E3"]},
    "G": {"I": ["G2", "B2", "D3"], "IV": ["C3", "E3", "G3"], "V": ["D3", "F#3", "A3"], "vi": ["E3", "G3", "B3"]},
    "F": {"I": ["F2", "A2", "C3"], "IV": ["A#2", "D3", "F3"], "V": ["C3", "E3", "G3"], "vi": ["D3", "F3", "A3"]},
}


def midi(n):
    sharp = 1 if "#" in n else 0
    return NOTE[n[0]] + sharp + 12 * (int(n[-1]) + 1)


def freq(n):
    return 440 * 2 ** ((midi(n) - 69) / 12)


def harmonize(notes, key, window, total):
    """Pick I/IV/V/vi for each window so the chord holds most of the melody notes."""
    out = []
    t = 0.0
    while t < total - 1e-6:
        weight = {}
        for n in notes:
            if n["pitch"] == "R":
                continue
            ov = min(n["start"] + n["beats"], t + window) - max(n["start"], t)
            if ov > 0:
                pc = midi(n["pitch"]) % 12
                weight[pc] = weight.get(pc, 0) + ov
        best, score = "I", -1.0
        for name in ("I", "V", "IV", "vi"):
            pcs = {midi(c) % 12 for c in KEYS[key][name]}
            s = sum(w for pc, w in weight.items() if pc in pcs) + (0.01 if name == "I" else 0)
            if s > score + 1e-9:
                best, score = name, s
        out.append((t, min(window, total - t), best))
        t += window
    if out:  # always end at home
        out[-1] = (out[-1][0], out[-1][1], "I")
    return out


class Track:
    def __init__(self, seconds):
        self.n = int(SR * seconds) + SR
        self.L = np.zeros(self.n)
        self.R = np.zeros(self.n)

    def add(self, start, sig, pan=0.0):
        i = int(start * SR)
        if i >= self.n:
            return
        sig = sig[: self.n - i]
        self.L[i : i + len(sig)] += sig * math.cos((pan + 1) * math.pi / 4) * 1.414
        self.R[i : i + len(sig)] += sig * math.sin((pan + 1) * math.pi / 4) * 1.414


def _tone(f, length, partials, decay, attack=0.004):
    t = np.arange(int(length * SR)) / SR
    env = np.exp(-t * decay) * np.minimum(1, t / attack)
    rel = min(int(0.05 * SR), len(env))
    if rel:
        env[-rel:] *= np.linspace(1, 0, rel)
    return env * sum(a * np.sin(2 * np.pi * f * m * t + m) for m, a in partials)


def piano(f, length, vol):
    return vol * _tone(f, length, ((1, 1), (2, 0.45), (3, 0.22), (4, 0.1), (5, 0.05)), 2.2)


def celesta(f, length, vol):
    return vol * _tone(f, length, ((1, 1), (2.0, 0.3), (4.1, 0.08)), 3.5)


def pad(f, length, vol):
    t = np.arange(int(length * SR)) / SR
    env = np.minimum(1, t / 0.25) * np.clip((length - t) / 0.3, 0, 1)
    s = sum(np.sin(2 * np.pi * f * d * t) for d in (0.997, 1.0, 1.003)) / 3
    return vol * env * (s + 0.25 * np.sin(2 * np.pi * 2 * f * t))


def shaker(length, vol, seed):
    n = int(length * SR)
    noise = np.diff(np.random.default_rng(seed).standard_normal(n), prepend=0)
    return vol * noise * np.exp(-np.arange(n) / SR * 45)


def backing(rhyme, notes, total_beats, intro_beats, tail_beats):
    beat = 60 / rhyme["bpm"]
    secs = (intro_beats + total_beats + tail_beats) * beat
    tr = Track(secs)
    home = KEYS[rhyme["key"]]["I"]
    arp = [n[:-1] + str(int(n[-1]) + 2) for n in home] + [home[0][:-1] + str(int(home[0][-1]) + 3)]
    for i, f in enumerate(arp + arp[1:3]):
        tr.add(i * beat * intro_beats / 7, celesta(freq(f), 1.4, 0.15), pan=-0.6 + i * 0.2)
    for c in home:
        tr.add(0, pad(freq(c), intro_beats * beat + 0.3, 0.04))
    t0 = intro_beats * beat
    for n in notes:  # soft celesta doubling the tune an octave up
        if n["pitch"] != "R":
            tr.add(t0 + n["start"] * beat, celesta(freq(n["pitch"]) * 2, max(n["beats"] * beat, 0.3) * 1.4, 0.045), pan=0.35)
    for st, ln, ch in harmonize(notes, rhyme["key"], rhyme["window"], total_beats):
        chord = KEYS[rhyme["key"]][ch]
        s = t0 + st * beat
        tr.add(s, piano(freq(chord[0]) / 2, ln * beat + 0.3, 0.07))
        for j, c in enumerate(chord):
            tr.add(s, pad(freq(c), ln * beat + 0.2, 0.024), pan=-0.5 + j * 0.5)
            if ln >= 1.5:
                tr.add(s + beat * (1 if ln >= 2 else 0.5), piano(freq(c) * 2, beat + 0.4, 0.045), pan=-0.3 + j * 0.3)
    b = 0.5
    while b < total_beats:
        tr.add(t0 + b * beat, shaker(0.07, 0.02, int(b * 2)), pan=0.5)
        b += 1
    end = t0 + total_beats * beat
    for i, c in enumerate(home + [n[:-1] + str(int(n[-1]) + 2) for n in home]):
        tr.add(end + i * 0.06, piano(freq(c), tail_beats * beat + 0.6, 0.09), pan=-0.4 + i * 0.15)
    return tr, secs


def _active_rms(x):
    frames = x[: len(x) // 1024 * 1024].reshape(-1, 1024)
    r = np.sqrt((frames**2).mean(1))
    loud = r[r > r.max() * 0.1]
    return float(np.sqrt((loud**2).mean())) if len(loud) else 1e-9


def _peak_eq(x, f0, db, q=1.0):
    """One bell-shaped EQ band (the usual biquad from the Audio EQ Cookbook)."""
    a = 10 ** (db / 40)
    w = 2 * math.pi * f0 / SR
    al = math.sin(w) / (2 * q)
    b = np.array([1 + al * a, -2 * math.cos(w), 1 - al * a])
    d = np.array([1 + al / a, -2 * math.cos(w), 1 - al / a])
    return sosfilt(np.concatenate([b / d[0], d / d[0]])[None, :], x)


def _level(x, ratio=2.5, win=0.03):
    """Gentle compression so quiet syllables come up next to loud ones."""
    k = max(1, int(win * SR))
    env = np.sqrt(np.convolve(x**2, np.ones(k) / k, mode="same")) + 1e-9
    thr = _active_rms(x) * 0.7
    g = np.where(env > thr, (env / thr) ** (1 / ratio - 1), 1.0)
    g = np.convolve(g, np.ones(k) / k, mode="same")
    return x * g


def _ratio(src):
    g = math.gcd(SR, int(src))
    return SR // g, int(src) // g


def mix(tr, secs, lead24, dbl24=None, lead_sr=24000, clear=False):
    """Mix in float with headroom; no saturation. Loudness and peak limiting happen in master().
    clear=True puts the voice further over the music, with less echo, steadier syllables and a little more presence."""
    up = lead24 if lead_sr == SR else resample_poly(lead24, *_ratio(lead_sr))
    lead = sosfilt(butter(2, 140, "highpass", fs=SR, output="sos"), up)
    if clear:
        lead = _level(lead)
        lead = _peak_eq(lead, 3000, 3.0, 0.9)  # where consonants and words sit
        lead = _peak_eq(lead, 300, -2.0, 1.0)  # less boom

    n = tr.n
    vl = np.zeros(n)
    vl[: min(len(lead), n)] = lead[:n]
    vr = vl.copy()
    if dbl24 is not None:
        dbl = resample_poly(dbl24, 147, 80)[:n]
        vl[: len(dbl)] += dbl * 0.25
        vr[: len(dbl)] += np.roll(dbl, int(0.025 * SR)) * 0.2
    music = (tr.L + tr.R) / 2
    under = 10 if clear else 7
    g = _active_rms(vl) / max(_active_rms(music), 1e-9) * 10 ** (-under / 20)  # music sits under the voice
    L, R = tr.L * g, tr.R * g
    rng = np.random.default_rng(7)
    t = np.arange(int(1.4 * SR)) / SR
    ir = np.convolve(rng.standard_normal(len(t)) * np.exp(-t / 0.3), np.ones(16) / 16, mode="same")
    ir = sosfilt(butter(2, [200, 6000], "bandpass", fs=SR, output="sos"), ir)
    ir /= np.sqrt(np.sum(ir**2))
    rev = fftconvolve((vl + vr) / 2 * (0.06 if clear else 0.12) + (L + R) / 2 * 0.05, ir)[:n]
    L = L + vl + rev
    R = R + vr + np.roll(rev, int(0.011 * SR))
    out = np.stack([L, R], 1)[: int(SR * secs)]
    out = sosfilt(butter(2, 35, "highpass", fs=SR, output="sos"), out, axis=0)
    fade = int(SR * 0.8)
    out[-fade:] *= np.linspace(1, 0, fade)[:, None]
    return out / (np.max(np.abs(out)) + 1e-9) * 0.5


def master(src, dst, lufs=-16.0, tp=-1.5):
    """Two-pass loudness normalisation with a true-peak ceiling, at 48 kHz."""
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        raise RuntimeError("ffmpeg is not installed")
    spec = f"loudnorm=I={lufs}:TP={tp}:LRA=11"
    first = subprocess.run(  # noqa: S603 - fixed arguments
        [ffmpeg, "-hide_banner", "-nostats", "-i", src, "-af", spec + ":print_format=json", "-f", "null", "-"],
        capture_output=True,
        text=True,
        check=True,
    ).stderr
    m = json.loads(first[first.rindex("{") : first.rindex("}") + 1])
    second = (
        f"{spec}:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}"
        f":measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true"
    )
    subprocess.run(  # noqa: S603 - fixed arguments
        [ffmpeg, "-y", "-loglevel", "error", "-i", src, "-af", second, "-ar", "48000", "-c:a", "pcm_s24le", dst],
        check=True,
    )
