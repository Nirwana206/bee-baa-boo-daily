"""Test: sing a rhyme with the CHiAKi DiffSinger voice (OpenUtau CLI) and mix it with the backing music.

python scripts/chiaki_twinkle.py score RHYME BPM OUT.json SINGER_DIR PHONEMIZER
python scripts/chiaki_twinkle.py mix RHYME BPM VOICE.wav OUT.wav
"""

import json
import sys

sys.path.insert(0, ".")


def score(rid, bpm, out, singer, phonemizer):
    from beebaaboo.rhymes import by_id, parse, splits_word

    r = by_id(rid)
    notes, _ = parse(r)
    q = 480
    items, word_open = [], False
    for n in notes:
        dur = int(round(n["beats"] * q))
        if n["pitch"] == "R":
            items.append({"rest": dur})
            word_open = False
            continue
        text = n["text"].strip(",.!?;:").rstrip("-")
        if word_open:
            lyric = "+"
        else:
            # whole word on its first note, "+" on the rest of its syllables
            parts, j = [text], notes.index(n)
            while splits_word(notes[j]["text"]) and j + 1 < len(notes):
                j += 1
                parts.append(notes[j]["text"].strip(",.!?;:").rstrip("-"))
            lyric = "".join(parts).lower()
        items.append([lyric, n["pitch"], dur])
        word_open = splits_word(n["text"])
    sc = {"name": rid, "bpm": bpm, "time_signature": [4, 4], "start": 4 * q * 1, "singer": singer, "notes": items}
    if phonemizer:
        sc["phonemizer"] = phonemizer
    json.dump(sc, open(out, "w"), indent=1)
    print(json.dumps(items))


def mix(rid, bpm, voice, out):
    import numpy as np
    import soundfile as sf
    from scipy.signal import resample_poly

    from beebaaboo import music
    from beebaaboo.daily import INTRO_BEATS, TAIL_BEATS
    from beebaaboo.rhymes import by_id, parse

    r = dict(by_id(rid))
    r["bpm"] = bpm
    notes, total = parse(r)
    y, sr = sf.read(voice)
    if y.ndim > 1:
        y = y.mean(1)
    # OpenUtau starts the song after one bar of 4 beats, the same as our intro
    lead24 = resample_poly(y, 80, 147) if sr == 44100 else y
    tr, secs = music.backing(r, notes, total, INTRO_BEATS, TAIL_BEATS)
    sf.write("/tmp/mixraw.wav", music.mix(tr, secs, lead24 / (np.abs(lead24).max() + 1e-9)), music.SR, subtype="FLOAT")
    music.master("/tmp/mixraw.wav", out)


if __name__ == "__main__":
    if sys.argv[1] == "score":
        score(sys.argv[2], float(sys.argv[3]), sys.argv[4], sys.argv[5], sys.argv[6] if len(sys.argv) > 6 else "")
    else:
        mix(sys.argv[2], float(sys.argv[3]), sys.argv[4], sys.argv[5])
