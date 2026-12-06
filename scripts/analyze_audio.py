#!/usr/bin/env python3
"""Analyze a song: energy envelope (10 ms hop) + vocal/beat onsets.

Usage: analyze_audio.py AUDIO_OR_VIDEO OUT_DIR [--view START END]

Writes OUT_DIR/env.json (0..1 loudness every 10 ms) and OUT_DIR/onsets.json
(onset times in seconds). With --view it also prints a text envelope for the
given window so you can see syllables/hits by eye (50 ms rows).
"""
import json, os, subprocess, sys, wave
import numpy as np


def load(path, out_dir):
    wav = os.path.join(out_dir, "analysis.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", path, "-vn", "-ac", "1", "-ar", "16000", wav], check=True)
    w = wave.open(wav)
    x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(float)
    return x, w.getframerate()


def main():
    a = sys.argv[1:]
    if len(a) < 2:
        sys.exit(__doc__)
    src, out = a[0], a[1]
    os.makedirs(out, exist_ok=True)
    x, sr = load(src, out)
    hop = sr // 100  # 10 ms
    win = int(sr * 0.025)
    e = np.sqrt(np.convolve(x ** 2, np.ones(win) / win, "same"))[::hop]
    e = e / (e.max() or 1)
    t = np.arange(len(e)) * 0.01
    onsets, last = [], -1.0
    for i in range(5, len(e) - 5):
        rise = e[i + 3] - e[i - 3]
        if rise > 0.12 and e[i] < e[i + 3] and t[i] - last > 0.14:
            onsets.append(round(float(t[i]), 2))
            last = t[i]
    json.dump([round(float(v), 3) for v in e], open(os.path.join(out, "env.json"), "w"))
    json.dump(onsets, open(os.path.join(out, "onsets.json"), "w"))
    print(f"duration {len(x)/sr:.2f}s, {len(onsets)} onsets -> {out}/onsets.json, env.json")
    if "--view" in a:
        i = a.index("--view")
        s, en = float(a[i + 1]), float(a[i + 2])
        for k in range(int(s * 100), min(len(e), int(en * 100)), 5):
            print(f"{t[k]:5.2f} {'#' * int(e[k] * 60)}")


if __name__ == "__main__":
    main()
