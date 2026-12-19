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
4. **Write the script** (8–10 lines, 40–55 s when spoken), following the blueprint:
   - Hook in the first line ("What if you…?"), with the title on screen at second 0.
   - Escalating beats, each one changing the situation; a visible counter or clock in the HUD.
   - An A/B comment choice about two-thirds of the way in.
   - A last line that loops back into the first frame.
   - Second person, plain spoken English, natural rather than AI-sounding.
   - For MBTI videos, write the type as letters, e.g. "I-N-T-J", so the voice spells it.
5. **Voice the script.** Copy `kit/templates/*` into a work folder. Write `script.json`, a JSON list of lines. Then run:
   `VOICE=af_heart SPEED=1.12 python3 /home/claude/whatif-videos/kit/voice.py`
   - This writes `voice.wav`, `timing.json` and `chunks.json`.
   - For variety, the voices am_puck, am_michael and af_bella also exist.
6. **Build the scene.** Start from `loft_scene.html`: a modern toon-shaded city loft with a hoodie character, ink outlines, and day, evening and night lighting.
   - Add or adjust "kinds" (beats) inside `renderAt`, and props for the topic.
   - Change something visible every video: hoodie colour, props, camera moves, and the lighting order.
   - Run `ln -s /home/claude/whatif-videos/kit/node_modules node_modules` in the work folder.
7. **Set the overlay.** In `render3d.py`, edit `SEGS` and `KINDS` (taken from the line start times in `timing.json`), and edit `HRS`/`subs`, `EV`, `AB`, `CUTS`, the title text and `END`.
   - Captions show one spoken phrase at a time; `disp()` maps the spoken spelling to the display spelling.
8. **Make the audio.** Adapt `audio.py` (music from `musicgen`: `make`, `make_lofi` or `make_medieval`, with sound effects on cuts and pops), then run it to get `mix.wav`.
9. **Check frames.** Render 10–15 preview frames with `python3 render3d.py 1.0 5.0 …` and build a contact sheet with `python3 kit/sheet.py "<times>" /tmp/sheet.jpg s`.
   - Look at the sheet. Fix framing: the character's head must be visible, nothing may cover the face, and props must sit inside the frame.
10. **Render.** Run `python3 render3d.py` (about 8–10 minutes; launch it in the background and poll). Then:
    `ffmpeg -i out.mp4 -c:v copy -af loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000 -c:a aac -b:a 192k -movflags +faststart "What if - <Title>.mp4"`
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
