"""Real singing with the free CHiAKi DiffSinger voice, through the OpenUtau command line (CPU).

CHiAKi's terms allow commercial use, including ad revenue, if each work credits "CHiAKi (千亞紀)".
Set OPENUTAU_CLI to the OpenUtau.Cli program and CHIAKI_SINGER to the voicebank folder (Singers/Chiaki).
"""

import json
import os
import subprocess
import tempfile

import numpy as np
import soundfile as sf
from scipy.signal import resample_poly

from .credits import CHIAKI as CREDIT
from .rhymes import splits_word

PHONEMIZER = "OpenUtau.Core.DiffSinger.DiffSingerEnglishPhonemizer"
TICKS = 480  # per quarter note
# spelled-out letters (E-I-E-I-O, the ABC song), sung as the words that sound like them
LETTERS = {"A": "ay", "B": "bee", "C": "see", "D": "dee", "E": "ee", "F": "eff", "G": "gee", "H": "aitch", "I": "eye",
           "J": "jay", "K": "kay", "L": "el", "M": "em", "N": "en", "O": "oh", "P": "pee", "Q": "queue", "R": "are",
           "S": "ess", "T": "tea", "U": "you", "V": "vee", "X": "ex", "Y": "why", "Z": "zee", "Cs": "sees"}


def available():
    cli, singer = os.environ.get("OPENUTAU_CLI", ""), os.environ.get("CHIAKI_SINGER", "")
    return bool(cli and singer and os.path.isfile(cli) and os.path.isdir(singer))


def _word(text):
    t = text.strip(",.!?;:\"' ").rstrip("-")
    return LETTERS.get(t, t.lower())


def score(rhyme, notes, intro_beats, singer="Chiaki"):
    """OpenUtau JSON score: each word on its first note, '+' on the rest of its syllables."""
    items, i = [], 0
    while i < len(notes):
        n = notes[i]
        dur = int(round(n["beats"] * TICKS))
        if n["pitch"] == "R":
            items.append({"rest": dur})
            i += 1
            continue
        parts, j = [_word(n["text"])], i
        while splits_word(notes[j]["text"]) and j + 1 < len(notes) and notes[j + 1]["pitch"] != "R":
            j += 1
            parts.append(_word(notes[j]["text"]))
        items.append(["".join(parts), n["pitch"], dur])
        for k in range(i + 1, j + 1):
            items.append(["+", notes[k]["pitch"], int(round(notes[k]["beats"] * TICKS))])
        i = j + 1
    return {
        "name": rhyme["id"],
        "bpm": rhyme["bpm"],
        "time_signature": [4, 4],
        "start": intro_beats * TICKS,
        "singer": singer,
        "phonemizer": PHONEMIZER,
        "notes": items,
    }


def _run(args, log):
    r = subprocess.run(args, capture_output=True, text=True)  # noqa: S603 - fixed program from env
    if r.returncode != 0:
        tail = (r.stderr or r.stdout)[-800:]
        raise RuntimeError(f"OpenUtau {args[1]} failed: {tail}")
    return r.stdout


def sing(rhyme, notes, intro_beats, log=print, sr_out=24000):
    """Returns the sung voice as mono float audio at sr_out, starting at time 0 (the intro is silent)."""
    cli, singer = os.environ["OPENUTAU_CLI"], os.environ["CHIAKI_SINGER"]
    with tempfile.TemporaryDirectory() as tmp:
        sj, ustx, wav = (os.path.join(tmp, n) for n in ("score.json", "song.ustx", "voice.wav"))
        with open(sj, "w") as f:
            json.dump(score(rhyme, notes, intro_beats, singer), f)
        _run([cli, "ustx", sj, "--out", ustx], log)
        out = _run([cli, "render", ustx, "--out", wav, "--runner", "cpu", "--seed", "7", "--singer", singer, "--phonemizer",
                    PHONEMIZER, "--allow-errors"], log)
        try:
            errs = json.loads(out.strip().splitlines()[-1]).get("errors") or []
            if errs:
                log(f"CHiAKi phoneme warnings: {str(errs)[:300]}")
        except (ValueError, IndexError):
            pass
        y, sr = sf.read(wav)
    if y.ndim > 1:
        y = y.mean(1)
    if sr != sr_out:
        g = np.gcd(int(sr), int(sr_out))
        y = resample_poly(y, sr_out // g, int(sr) // g)
    return y / (np.max(np.abs(y)) + 1e-9)
