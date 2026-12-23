"""Backing music and the final mix, all synthesized in numpy."""

import math

import numpy as np
from scipy.signal import fftconvolve, resample_poly

SR = 44100
NOTE = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}
KEYS = {  # chord name -> notes (low octave) for I, IV, V, vi
    "C": {"I": ["C3", "E3", "G3"], "IV": ["F2", "A2", "C3"], "V": ["G2", "B2", "D3"], "vi": ["A2", "C3", "E3"]},
    "G": {"I": ["G2", "B2", "D3"], "IV": ["C3", "E3", "G3"], "V": ["D3", "F#3", "A3"], "vi": ["E3", "G3", "B3"]},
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
        tr.add(s, piano(freq(chord[0]) / 2, ln * beat + 0.3, 0.11))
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


def mix(tr, secs, lead24, dbl24):
    lead = resample_poly(lead24, 147, 80)
    dbl = resample_poly(dbl24, 147, 80)
    n = tr.n
    vox = np.zeros(n)
    vox[: min(len(lead), n)] += lead[:n] * 0.72
    vl, vr = vox.copy(), vox.copy()
    vl[: min(len(dbl), n)] += dbl[:n] * 0.26
    vr[: min(len(dbl), n)] += np.roll(dbl[:n], int(0.009 * SR))[: min(len(dbl), n)] * 0.2
    rng = np.random.default_rng(7)
    t = np.arange(int(1.6 * SR)) / SR
    ir = np.convolve(rng.standard_normal(len(t)) * np.exp(-t / 0.38), np.ones(8) / 8, mode="same")
    ir /= np.sqrt(np.sum(ir**2))
    rev = fftconvolve((vl + vr) / 2 * 0.17 + (tr.L + tr.R) / 2 * 0.06, ir)[:n]
    L = tr.L * 0.9 + vl + rev
    R = tr.R * 0.9 + vr + np.roll(rev, int(0.011 * SR))
    out = np.stack([L, R], 1)[: int(SR * secs)]
    fade = int(SR * 0.8)
    out[-fade:] *= np.linspace(1, 0, fade)[:, None]
    return np.tanh(out / np.max(np.abs(out)) * 1.25) / np.tanh(1.25) * 0.93
