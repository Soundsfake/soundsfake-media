# Sounds Fake production toolkit (permanent: do not delete)

Backed up 29 Nov 2026 so a new Claude chat can rebuild episodes exactly as before. The rest of this repo is temporary media hosting for Metricool. Media files get `git rm`'d after scheduling. **`toolkit/` stays.**

## Contents

| Path | What |
|---|---|
| `engine/sf_engine.py` | The render engine. Shots cut on word boundaries, word-timed captions with yellow emphasis, pills, source card, ducked music bed, loudness, frame dumps for QC. |
| `fonts/` | Montserrat (captions), Anton (covers). OFL-licensed. |
| `covers/make.py` | The cover title helper (`title()`). Episode `make_cover.py` scripts exec the top of it. |
| `assets/music_bed.mp3` | The shared music bed (the owner's ElevenLabs generation) used on every episode. |
| `builds/<episode>/` | Every episode build script, Ep 7–21. **Newest template: `builds/eptl/build.py`** (Ep 21, tongue parasite): clips + crossfaded cutaway stages + the YouTube-safe `CleanOpen` + `YT=1` / `EP=N` switches. `builds/ep21/build_ep21.py` (Tonsil Stones, aired as Ep 22) adds the measured pause insertion. |
| `setup.sh` | Recreates `/home/claude/remake/...` (the paths the scripts use) and installs ffmpeg, numpy and pillow. |

## Using it in a new chat

1. Attach the repo with push access (owner `Soundsfake`, repo `soundsfake-media`), clone it to `/home/claude/soundsfake-media`, then run `bash toolkit/setup.sh`.
2. For each episode, follow claude/MASTER-HANDOVER.md in the claude.ai project ("Faceless Videos Channel").

## Engine quick reference

- `E.decode(path)` returns stereo float audio at 48 kHz.
- `E.tighten(vo, words, keep=0.14, keep_before={idx: secs})` returns `(vo_t, tmap, W2, cuts)`:
  - It shortens pauses to 0.14 s.
  - `keep_before` only keeps an existing gap; it can't create one.
  - To add a pause, measure the quiet run in `vo_t` and insert silence (see `builds/ep21/build_ep21.py`).
- `E.StillShot(path, t0, t1, s0, s1, c0, c1, punch)` and `E.ClipShot(path, t0, t1, src_in, src_out, zoom, zoom_end, punch)`.
- `E.caption_overlays(W2, emph_set, y=1290)`: add word pairs to `E.GLUE` so they never split.
  - `emph_set` and `GLUE` entries ignore case and punctuation, so `'stone.'` and `'stone'` both work. Before the 29 Nov fix, entries with punctuation or capitals never matched: Eps 18–22 lost 5–7 yellow words each.
- `E.Overlay(img, t0, t1, x, y, pop, fade)`, `E.pill_img(text, size, fg, bg, pad, weight, arrow)`, `E.source_card(lines, pill_text)`.
- Custom overlay classes only need `draw(canvas, t)`. Put background-replacing ones (cutaways, `CleanOpen`) at the front of the overlay list.
- `E.mix(DUR, vo_t, music=..., sfx=[(path_or_array, t, dB)], music_db_gap=-17)`: use -21 for pauses longer than 0.5 s.
- `E.render(out, DUR, shots, overlays, audio, frames_dir, frame_times)` renders the video and writes key frames for the contact sheet.

**Cover as the last 0.4 s, at -14 LUFS:**

```
ffmpeg -i epN_v7.mp4 -loop 1 -t 0.4 -i cover.jpg -f lavfi -t 0.4 -i anullsrc=r=44100:cl=stereo -filter_complex "[0:a]aresample=44100[a0];[1:v]scale=1080:1920,fps=30,format=yuv420p,setsar=1[v1];[0:v]fps=30,format=yuv420p,setsar=1[v0];[v0][a0][v1][2:a]concat=n=2:v=1:a=1[v][a]" -map "[v]" -map "[a]" -c:v libx264 -preset veryfast -crf 18 -c:a aac -b:a 192k -movflags +faststart epN_final.mp4
```
