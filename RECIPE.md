# Daily What-if Short: recipe

This repository holds the video kit and the finished videos for the What-if channel:
- YouTube Shorts, plus TikTok @whatifcube5
- Metricool brand id 9055604, timezone Europe/Rome

## Every run

1. **Set up.** Run `bash kit/setup.sh`. It downloads the Kokoro voice model and three.js.
2. **Pick a topic.** Read `topics.md` and choose a NEW topic that is not listed there.
   - Mix the topic types: about 2 in 3 viewer-centred science or history what-ifs ("What if you…"), about 1 in 3 an MBTI type in the 24-hour format.
   - Never repeat a topic, and never post two MBTI videos in a row.
   - The point is to stay clear of YouTube's "inauthentic / repetitive content" monetization rule.
3. **Fact-check.** Web search every fact before writing it. Cite real figures only, and add one honest caveat where needed.
4. **Write the script** (6–9 lines, 30–40 s when spoken), following the blueprint:
   - Hook in the first line ("What if you…?"), with the title on screen at second 0.
   - Escalating beats, each one changing the situation; a visible counter or clock in the HUD.
   - An A/B comment choice about two-thirds of the way in.
   - A last line that loops back into the first frame.
   - Second person, plain spoken English, natural rather than AI-sounding.
   - For MBTI videos, write the type as letters, e.g. "I-N-T-J", so the voice spells it.
5. **Voice the script.** Make a work folder `episodes/<date>-<slug>/`. Write `script.json`, a JSON list of lines. Then run:
   `VOICE=af_heart SPEED=1.12 python3 /home/claude/whatif-videos/kit/voice.py`
   - This writes `voice.wav`, `timing.json` and `chunks.json`.
   - For variety, the voices am_puck, am_michael and af_bella also exist.
6. **Build the scene: the 2D anime style is the default** (chosen by the user on 2026-12-29; the 3D loft in `kit/templates` is retired unless the user asks for it).
   - In the work folder: `mkdir fonts && cp /home/claude/whatif-videos/kit/styles/anime/Bangers-Regular.ttf fonts/` and `cp /home/claude/whatif-videos/kit/styles/anime/render.py .`
   - Write `scene.html` from the engine in `kit/styles/anime/anime.html`: keep its helpers (backgrounds `speed`/`tiles`/`room`, the `char()` character with eyes/mouth/hair options, `arm`, `sfx` comic lettering, `bubble`, the props, the 1–4-word `caption()` and `label()`), and write a new `renderAt` with one scene per script line (`SEGS` = line start times, passed in by `render.py`).
   - Good worked examples: `episodes/2026-12-29-pheromone-maxxing/scene.html` (science what-if: timeline labels, counter ending, loop) and `episodes/2026-12-29-woke-up-infj-2d/scene.html` (MBTI: rainy window room, phone chat, journal, A/B cards, 16-type chip grid, clock labels).
   - Define `window.disp=s=>...` in the page to map spoken spellings to display spellings (e.g. "I-N-F-J" to "INFJ").
   - Keep the style's signature: thick ink outlines, speed-line/focus-line or patterned backgrounds, Bangers lettering for labels and SFX words, a big top label with the day/time (the visible clock/counter), punch-in camera on every cut, and a last frame that matches frame 0 for the loop.
   - Change something visible every video: hero design (hair, hoodie colour, accessories), backgrounds, props, SFX words and the colour palette.
7. **Make the audio.** Write `audio.py` (music from `musicgen`: `make`, `make_lofi` or `make_medieval`, with sound effects on cuts, pops and key beats), then run it to get `mix.wav`.
8. **Check frames.** Render 15–20 preview frames with `SHEET=/tmp/sheet.jpg python3 render.py 0.0 1.5 …` and look at the sheet.
   - The character's face must be visible and not covered by cards or captions, props must sit inside the frame, and captions must not overflow the edges.
9. **Render.** Run `python3 render.py` (about 3–4 minutes for 30–50 s). Then:
   `ffmpeg -i out.mp4 -c:v copy -af loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000 -c:a aac -b:a 192k -movflags +faststart "What if - <Title>.mp4"`
10. **Length.** Aim for 30–40 s: our own data and the trend research (analysis/2026-12-28-trends.md) show shorter Shorts get about twice the views.
11. **Upload.** Copy the video to `videos/<slug>.mp4`, commit, then push with `git -c push.negotiate=true push origin main`.
    - The public link is `https://raw.githubusercontent.com/chiara0712-jpg/whatif-videos/main/videos/<slug>.mp4`.
    - Add the topic to `topics.md` in the same commit.
12. **Get approval. Do not post before it.**
    - Send the MP4 to the user with SendUserFile, plus a short message: the title, the caption, the planned time (16:00 Europe/Rome today) and "Reply approve to post it, or tell me what to change."
    - Also send a push notification if the tool exists.
    - Then stop and wait for the user's reply.
13. **Post when approved.** Schedule it with Metricool `createScheduledPost`:
    - blogId 9055604, at 16:00 Europe/Rome, or 10 minutes from now if 16:00 has passed.
    - providers youtube + tiktok; media = the raw.githubusercontent link.
    - youtubeData: type "short", privacy "public", madeForKids false, category ENTERTAINMENT or EDUCATION, isAiGeneratedContent false (the videos are clearly animated), title ending in " #shorts".
    - tiktokData: PUBLIC_TO_EVERYONE, isAigc true.
    - text: one short line plus "A or B? 👇" plus 3 hashtags.
    - Then tell the user it is scheduled, with the plannerUrl.

## Rules

- Original assets and procedural music only: no copyrighted characters, logos, music or real people's likeness.
- Nothing distressing or manipulative.
- Never post without the user's approval in that run's chat.
- Never log in or create accounts anywhere.
