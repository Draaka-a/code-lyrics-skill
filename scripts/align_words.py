#!/usr/bin/env python3
"""Rough lyric -> onset alignment (use when no speech-to-text is available).

Two modes:
  A) Normal lyrics: assigns every SYLLABLE of the lyrics, in order, to the detected
     onsets of the vocal part, then each word starts at the onset of its first syllable.
       align_words.py --lyrics lyrics.txt --onsets onsets.json --start 0.05 --end 3.2 -o timing.json
  B) A repeated single word ("huss huss huss ..."):
       align_words.py --repeat-word huss --onsets onsets.json --start 3.2 -o timing.json

Always REVIEW the output: print the envelope with analyze_audio.py --view and check that the
syllable count equals the onset count in the window (the script prints both). When they differ
the words are resampled proportionally, which is only an approximation - fix by hand
(edit timing.json) or narrow --start/--end. Pauses in the envelope (> 0.3 s) usually mean a
line break: you can split the window in two runs and merge the "sections" lists.
"""
import argparse, json, re


def syllables(word):
    w = re.sub(r"[^a-zA-Z]", "", word).lower()
    if not w:
        return 1
    n = len(re.findall(r"[aeiouy]+", w))
    if w.endswith("e") and not w.endswith(("le", "ee")) and n > 1:
        n -= 1
    return max(1, n)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--lyrics")
    ap.add_argument("--repeat-word")
    ap.add_argument("--onsets", required=True)
    ap.add_argument("--start", type=float, default=0.0)
    ap.add_argument("--end", type=float, default=9999.0)
    ap.add_argument("-o", "--out", required=True)
    a = ap.parse_args()
    ons = [t for t in json.load(open(a.onsets)) if a.start <= t <= a.end]
    if a.repeat_word:
        sec = {"style": "tokens", "word": a.repeat_word, "chunk": 3, "times": ons}
        json.dump({"sections": [sec]}, open(a.out, "w"), indent=1)
        print(f"{len(ons)} repeated '{a.repeat_word}' hits")
        return
    lines = [l.strip() for l in open(a.lyrics, encoding="utf-8") if l.strip()]
    words = [(li, w) for li, l in enumerate(lines) for w in l.split()]
    syl = [syllables(w) for _, w in words]
    total = sum(syl)
    print(f"{total} syllables vs {len(ons)} onsets" + ("  <-- MISMATCH, resampled" if total != len(ons) else ""))
    if not ons:
        raise SystemExit("no onsets in window")
    idx = 0
    out_lines = [[] for _ in lines]
    for (li, w), s in zip(words, syl):
        first = int(round(idx * (len(ons) - 1) / max(1, total - 1))) if total > 1 else 0
        last_i = min(total - 1, idx + s - 1)
        last = int(round(last_i * (len(ons) - 1) / max(1, total - 1))) if total > 1 else 0
        t = ons[first]
        e = ons[last] + (0.12 if s == 1 or last == first else 0.08)
        out_lines[li].append({"w": w, "t": round(t, 2), "e": round(max(e, t + 0.1), 2)})
        idx += s
    sec = {"style": "strings", "lines": [{"words": ws} for ws in out_lines]}
    json.dump({"sections": [sec]}, open(a.out, "w"), indent=1, ensure_ascii=False)
    print("wrote", a.out)


if __name__ == "__main__":
    main()
