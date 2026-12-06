# lyrics-code-video

Turn **any song + its lyrics** into a vertical (1080x1920, 30 fps) *lyrics code* video: the lyrics are typed
as code in an editor, word by word on the vocal, while a 3D camera follows the cursor and the whole picture
pulses on the beat. The original audio is stream-copied, so the sound stays bit-identical.

Free and open source. Works as a plain toolkit (Python + Node) and as an instruction pack ("skill") for AI agents
such as Claude: the agent asks for the lyrics and the song, aligns the words, and renders the video for you.

> Indonesia: bikin video *lyrics code* jedag-jedug 9:16 dari lagu + lirik. Lirik diketik sebagai kode, sinkron
> per kata, kamera 3D mengikuti kursor, audio asli tidak diubah. Gratis dan open source.

## What you get

- Lyrics typed as code, synced per word (or per hit for repeated words like "la la la")
- Camera that zooms in, spring-follows the cursor, then pulls back to show the whole file at the end
- 3D depth tilt (default max 25 degrees) and a subtle zoom punch on every beat
- 5 themes: `comets` (default), `bubbles`, `stars`, `matrix`, `petals` - each recolors the code too
- Optional watermark text, adjustable object count, tilt, zoom

## Requirements

`python3` (with `numpy`), `ffmpeg` + `ffprobe`, `node` 18+, and Playwright with Chromium
(`npm i playwright && npx playwright install chromium`). Linux, macOS or Windows (WSL).

## Quick start

```bash
# 1. you need two things: the song file and the lyrics
# 2. write timing.json (see SKILL.md for the schema, examples/huss/timing.json for a real one)
#    - repeated word:  python3 scripts/align_words.py --repeat-word la --onsets work/onsets.json --start 3.2 -o timing.json
#    - normal lyrics:  python3 scripts/analyze_audio.py song.mp4 work --view 0 5   # look at the syllables, then
#                      python3 scripts/align_words.py --lyrics lyrics.txt --onsets work/onsets.json --start 0 --end 4 -o timing.json
# 3. preview a single frame, then render everything
python3 scripts/make_video.py --audio song.mp4 --timing timing.json --out preview.jpg --only-time 6 --workdir work
python3 scripts/make_video.py --audio song.mp4 --timing timing.json --out video.mp4 --theme bubbles --workdir work
```

Useful flags: `--theme`, `--count` (floating objects, default 5), `--tilt` (default 25), `--zoom` (default 2.45),
`--handle @yourname`, `--title "comment line"`. A 17 s video renders in about 30 s.

## Use it with an AI agent

Add this folder as a skill (Claude) or point any agent at `SKILL.md`. The agent will first ask you for:

1. the **lyrics** (text or file), and
2. the **song video/audio file**,

then pick a theme with you and run the pipeline. Copy-paste prompt for agents without skill support:

```
Read SKILL.md in this repo and follow it. Before doing anything, ask me for the lyrics and the song file.
```

## How it works

1. `scripts/analyze_audio.py` - loudness envelope + onset detection from the audio
2. `scripts/align_words.py` / hand-written `timing.json` - word start/end times
3. `scripts/build_page.py` - injects config into `assets/template.html` (one self-contained page; every frame
   is a pure function of time)
4. `scripts/render_frames.js` - Playwright screenshots, several workers in parallel
5. `scripts/make_video.py` - orchestrates, muxes with ffmpeg, verifies the audio md5

## Limits

- Word timing for sung/spoken phrases is estimated from audio analysis unless you provide times: the automatic
  onset detector merges very fast syllables. Check the result and edit `timing.json` when a word is off.
- Only use songs you have the rights to. This repo does not include any music.

## Add a theme

Add a palette to `PAL` and a `drawX(t, p)` function to `DRAW` in `assets/template.html`, then add the name to
`THEMES` in `scripts/build_page.py`. Pull requests welcome.

## License

MIT, see `LICENSE`.
