#!/usr/bin/env python3
"""Inject config + audio envelope into assets/template.html -> OUT.html

Usage: build_page.py TIMING_JSON ENV_JSON OUT_HTML [--theme T] [--count N] [--tilt DEG]
                     [--zoom Z] [--pulse P] [--handle @name] [--title TEXT] [--duration SEC]
TIMING_JSON holds {"sections":[...], ...}; CLI flags override / complete it.
"""
import argparse, json, os

HERE = os.path.dirname(os.path.abspath(__file__))
TEMPLATE = os.path.join(HERE, "..", "assets", "template.html")
THEMES = ["comets", "bubbles", "stars", "matrix", "petals"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("timing")
    ap.add_argument("env")
    ap.add_argument("out")
    ap.add_argument("--theme", choices=THEMES)
    ap.add_argument("--count", type=int)
    ap.add_argument("--tilt", type=float)
    ap.add_argument("--zoom", type=float)
    ap.add_argument("--pulse", type=float)
    ap.add_argument("--handle")
    ap.add_argument("--title")
    ap.add_argument("--duration", type=float)
    a = ap.parse_args()
    cfg = json.load(open(a.timing, encoding="utf-8"))
    for k in ("theme", "count", "tilt", "zoom", "pulse", "handle", "title", "duration"):
        v = getattr(a, k)
        if v is not None:
            cfg["tiltMax" if k == "tilt" else k] = v
    cfg.setdefault("theme", "comets")
    cfg.setdefault("tiltMax", 25)
    cfg.setdefault("zoom", 2.45)
    if "duration" not in cfg:
        raise SystemExit("duration missing: pass --duration or put it in the timing json")
    cfg["env"] = json.load(open(a.env))
    html = open(TEMPLATE, encoding="utf-8").read()
    html = html.replace("/*__CONFIG__*/", "window.CONFIG=" + json.dumps(cfg, ensure_ascii=False) + ";")
    open(a.out, "w", encoding="utf-8").write(html)
    print("built", a.out, "theme", cfg["theme"])


if __name__ == "__main__":
    main()
