#!/usr/bin/env python3
"""End to end: audio + timing.json -> finished 9:16 lyrics-code video.

Usage:
  make_video.py --audio song.mp4 --timing timing.json --out video.mp4 \
      [--theme comets|bubbles|stars|matrix|petals] [--count N] [--tilt 25] [--zoom 2.45] \
      [--handle @name] [--title "line shown as a code comment"] [--workdir DIR] \
      [--fps 30] [--workers 4] [--only-time SEC]   # --only-time: just one PNG preview frame

The audio stream is stream-copied (never re-encoded) when it is AAC/MP3/Opus, so the sound is
bit-identical to the input; the script prints an md5 check. Any other codec is encoded to AAC.
"""
import argparse, json, os, subprocess, sys, shutil, hashlib

HERE = os.path.dirname(os.path.abspath(__file__))


def run(cmd, **kw):
    return subprocess.run(cmd, check=True, **kw)


def probe(path):
    o = subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration:stream=codec_type,codec_name",
                                 "-of", "json", path])
    j = json.loads(o)
    codec = next((s["codec_name"] for s in j["streams"] if s["codec_type"] == "audio"), None)
    return float(j["format"]["duration"]), codec


def md5_audio(path):
    o = subprocess.check_output(["ffmpeg", "-v", "error", "-i", path, "-vn", "-f", "md5", "-"]).decode().strip()
    return o


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--audio", required=True)
    ap.add_argument("--timing", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--theme")
    ap.add_argument("--count", type=int)
    ap.add_argument("--tilt", type=float)
    ap.add_argument("--zoom", type=float)
    ap.add_argument("--pulse", type=float)
    ap.add_argument("--handle")
    ap.add_argument("--title")
    ap.add_argument("--workdir", default="work")
    ap.add_argument("--fps", type=int, default=30)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--only-time", type=float)
    a = ap.parse_args()

    os.makedirs(a.workdir, exist_ok=True)
    dur, codec = probe(a.audio)
    env = os.path.join(a.workdir, "env.json")
    if not os.path.exists(env):
        run([sys.executable, os.path.join(HERE, "analyze_audio.py"), a.audio, a.workdir])

    page = os.path.join(a.workdir, "index.html")
    cmd = [sys.executable, os.path.join(HERE, "build_page.py"), a.timing, env, page, "--duration", f"{dur:.3f}"]
    for k in ("theme", "count", "tilt", "zoom", "pulse", "handle", "title"):
        v = getattr(a, k)
        if v is not None:
            cmd += [f"--{k}", str(v)]
    run(cmd)

    frames = os.path.join(a.workdir, "frames")
    shutil.rmtree(frames, ignore_errors=True)
    os.makedirs(frames)
    js = os.path.join(HERE, "render_frames.js")
    if a.only_time is not None:
        f = int(round(a.only_time * a.fps))
        run(["node", js, page, frames, str(f), str(f + 1), str(a.fps)])
        src = os.path.join(frames, f"f{f:04d}.jpg")
        shutil.copy(src, a.out)
        print("preview frame ->", a.out)
        return
    total = int(round(dur * a.fps))
    step = -(-total // a.workers)
    procs = [subprocess.Popen(["node", js, page, frames, str(s), str(min(total, s + step)), str(a.fps)])
             for s in range(0, total, step)]
    if any(p.wait() != 0 for p in procs):
        sys.exit("render failed")
    copy = codec in ("aac", "mp3", "opus")
    acodec = ["-c:a", "copy"] if copy else ["-c:a", "aac", "-b:a", "256k"]
    run(["ffmpeg", "-v", "error", "-y", "-framerate", str(a.fps), "-i", os.path.join(frames, "f%04d.jpg"), "-i", a.audio,
         "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p",
         *acodec, "-movflags", "+faststart", a.out])
    vdur, _ = probe(a.out)
    print(f"done: {a.out}  ({vdur:.2f}s, audio {'copied' if copy else 're-encoded to aac'})")
    if copy:
        same = md5_audio(a.audio) == md5_audio(a.out)
        print("audio identical to source:", same)


if __name__ == "__main__":
    main()
