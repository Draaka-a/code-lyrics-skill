---
name: lyrics-code-video
description: Bikin video "lyrics code" jedag-jedug 9:16 dari lagu + lirik, lirik diketik sebagai kode, sinkron per kata, kamera 3D ikut kursor. Pakai saat diminta video lirik kode, lyrics code, JJ, atau visual lagu gaya editor kode. Selalu minta lirik dan file lagu dulu. Tema bisa dipilih.
---

# Lyrics Code Video

Turns a song plus its lyrics into a vertical (1080x1920, 30 fps) video in which the lyrics are
**typed as code in an editor**, word by word on the vocal, while a 3D camera follows the cursor
and the picture "jedag-jedugs" (pulses) on the beat. The original audio is stream-copied, so the
sound is bit-identical to the input.

Everything is bundled: `assets/template.html` (the scene), `scripts/` (analysis, alignment, build,
render, mux) and `examples/huss/` (a finished config to copy from).

## Step 0 - ALWAYS ask for the two required inputs first

Whoever runs this skill (Claude or any other AI agent) must **ask the user for these two things before
doing anything else**, in one short message, and wait for both:

1. **The lyrics** - pasted text or a text file. If the lyrics are just one repeated word ("huss huss huss"),
   the user says so; believe them (repeat-word mode).
2. **The song video/audio file** (mp4, mp3, m4a, wav). It is used as-is; the sound is never altered.

Do not start, do not guess or transcribe the lyrics from the audio alone, do not substitute another song, and do
not ask for a reference/example video: the visual style is built into this skill. If one of the two is missing,
ask again for just that one.

Then settle the optional choices (ask briefly, or use the defaults and say which you used):

- **Theme**: `comets` (default, white teardrops), `bubbles`, `stars`, `matrix`, `petals`. Each theme also recolors the code.
- `--handle @name` watermark (never copy someone else's handle or logo; leave empty if unknown),
  `--count` (floating objects, default 5 for comets/stars), `--tilt` (default 25), `--zoom` (2.45).

## Workflow

1. **Analyze audio** - `python3 scripts/analyze_audio.py SONG WORKDIR` writes `env.json` and `onsets.json`
   (onsets = every vocal/beat hit). Add `--view START END` to print a text loudness envelope.
2. **Get word timings** - write `timing.json` (schema below). Priority order:
   - If a speech-to-text tool that works offline/with a key is available, use it for word times.
   - Otherwise (usual in the sandbox: model downloads are blocked) read the envelope. Each
     syllable is a burst; a pause (> 0.3 s, near-silence) is a line break. Count syllables of the lyric
     line and match them to the bursts in that window: e.g. 12 bursts for "In this town every-bo-dy
     goes out par-ty-ing", then a pause, then 3 bursts for "ex-cept me". `scripts/align_words.py` does
     this mapping automatically (`--lyrics ... --onsets ... --start --end`, or `--repeat-word huss`);
     it prints syllable-vs-onset counts, resamples when they differ, and the result must be reviewed.
     Known limit: the automatic onset detector merges fast syllables (Huss intro: 11 onsets for 15
     syllables). For sung/spoken phrases read `--view` and write the word times by hand; the automatic
     onsets are reliable for the repeated-word mode (every hit is a clear burst).
   - Mixed songs (spoken intro + repeated word) = two sections, see `examples/huss/timing.json`.
   - Say plainly in the reply that timing came from audio analysis and offer to nudge any word.
3. **Preview one frame first**: `python3 scripts/make_video.py ... --only-time 6.0` writes a single
   jpg (cheap). Look at it.
4. **Render**: 
   ```
   python3 scripts/make_video.py --audio SONG --timing timing.json --out "Name.mp4" \
       --theme comets --count 5 --workdir WORK [--handle @x] [--title "text for the // comment"]
   ```
   ~30 s for 17 s of video (4 parallel Chromium workers; needs `node` + `playwright`, `ffmpeg`).
   The script checks the output audio md5 against the source and prints `audio identical: True`.
5. **QA before sending**: contact-sheet a few frames (`ffmpeg ... tile`) at hit moments; confirm the typed
   text matches the lyrics at the right moment, nothing important is clipped, duration equals the song.
   Deliver with SendUserFile, one line of summary, and the honest caveats (timing is estimated).

## timing.json

```json
{
  "title": "line shown as a // comment",
  "fnName": "party", "fileName": "party.ts",
  "sections": [
    {"style": "strings", "lines": [
      {"words": [{"w": "In", "t": 0.10, "e": 0.20}, {"w": "this", "t": 0.22}, {"w": "town", "t": 0.40}]},
      {"words": [{"w": "everybody", "t": 0.58, "e": 1.14}]}
    ]},
    {"style": "tokens", "word": "huss", "chunk": 3, "times": [3.27, 3.48, 3.67]}
  ]
}
```
- `strings`: each lyric line becomes `sing("...");`, every word is typed at `t` (optional `e` = when the word
  ends; long words need it). A blank line is inserted when two lines are > 0.5 s apart.
- `tokens`: for a repeated word. Each hit types one word, in rotating statement templates, `chunk` words per line.
- Extra top-level keys: `theme`, `count`, `tiltMax`, `zoom`, `pulse`, `handle`, `palette` (CSS color overrides), all
  also available as CLI flags.

## Look and motion (decisions the user made, keep them)

- Camera is a real camera: it starts zoomed out on a dark screen, zooms in, then **spring-follows the cursor**
  so text slides along as it is typed and sweeps back on a new line. At the very end it pulls back to reveal the file + terminal.
- Zoom is **large, per word** (default 2.45x) with the cursor near screen center so the empty area to its right is visible.
- 3D tilt = rotation in depth around the vertical axis (perspective), the left side recedes. It swings between
  ~0.32 and ~0.96 of `tiltMax`; the user's limit is **25 degrees** (45 was "too tilted"). A flat in-plane roll was wrong
  ("tilt in Z, not Y"), do not use rotate() as the tilt.
- "Jedag-jedug" = a subtle zoom punch (6%) around the cursor plus a tiny angle kick on each hit, strength scaled by
  loudness. Shake, RGB-split, white flash and shock rings were tried and rejected as "forced" - do not add them.
- Floating background objects stay few (default 5) and are behind the text, never covering the typing line.
- No logos or other creators' handles; the watermark is user-supplied text only.
- Reply in the user's language and keep it short.

## Adding a theme

In `assets/template.html` add a palette entry in `PAL` and a `drawX(t, p)` function (p = current hit pulse 0..1)
registered in `DRAW`; add the name to `THEMES` in `scripts/build_page.py`. Everything must be a pure function of `t`
(frames are rendered independently and in parallel).

## Troubleshooting

- Blank/black frames: open `WORK/index.html` in Playwright and read `pageerror` (render_frames.js prints them).
- Audio not "copied": the source codec is not aac/mp3/opus (e.g. wav); the script then encodes AAC 256k and says so.
- Off-by-a-word timing: edit `timing.json`, re-run with `--only-time` at that second, then the full render.
- Only DejaVu Sans Mono is guaranteed in the sandbox; the template falls back to any monospace.
