# gta2d: 2D poster-comic style with a recurring host

Ink outlines, cel shading, halftone and grain, parallax sets, a cut-out puppet with lip-sync, and an original beat. Everything is drawn or synthesised in code (the Anton font is OFL, see fonts/OFL.txt). No game logos, fonts, characters or real people.

**Host (keep identical every episode):** `HOST` in engine.js: dark curls, sunset sunglasses on his head, teal bomber jacket with orange lining, cream tee. Only the outfit layer changes per country (Italy: azure neck scarf).

## Make the next country
1. Copy `episodes/2026-12-27-woke-up-italian-2d/` (script.json, episode.js, cues.json) to a new folder.
2. Fact-check first, then write `script.json` (9 lines, about 30 s). Speak to "you", include one direct question, end on "Comment it". Affectionate, sourced customs only.
3. `VOICE=am_adam SPEED=1.12 python3 ../../kit/styles/gta2d/voice_tight.py` writes voice.wav, chunks.json, timing.json.
4. In `episode.js` change `COUNTRY`, `DISP` (spoken to caption spelling), the scarf in `ME`, the props, and the `SH` shot list. Each shot starts at a spoken phrase: `st('Lunch')`. Add new sets to backgrounds.js.
5. In `cues.json` set whooshes, beat stops and sound effects. Change `root` (key) and `seed`; change `MEL`/`CHORD` in audio.py now and then so the episodes do not all share one tune.
6. `python3 ../../kit/styles/gta2d/audio.py` (re-run after any script change; the tempo is fitted so the music loops).
7. Stills: `python3 ../../kit/styles/gta2d/render.py 0 3.2 9.8` (saved as /tmp/g2_<t>.jpg). Preview with sound: `--clip 3 8`. Full: no arguments, about 2 minutes on 2 CPUs.
8. Two-pass `loudnorm` to -14 LUFS / -1.5 dBTP, then follow RECIPE.md from step 11 (upload, approval, posting).

Poses: cam, shrug, crossed, thumbs, gasp, no, think, facepalm (covers the face, use briefly), hold, sideL, sideR.
Shot fields: `a` start, `w` wipe colour, `bg` set or `rays` colours, `z` zoom from/to, `me` host layer, `fg` foreground, `hud` [clock, fact], `pill` [text, colour, options], `ab` A/B cards.
