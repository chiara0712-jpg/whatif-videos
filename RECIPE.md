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
6. **Build the scene: the realistic 3D style is the default** (chosen by the user on 2026-12-31, modelled on the reference Short "What's Above First Class?" by Aviontra). The 2D anime style (`kit/styles/anime`, see the 2026-12-29 episodes) and the 3D toon loft are kept only for when the user asks for them.
   - In the work folder: `cp -r /home/claude/whatif-videos/kit/styles/realistic3d/{scene.html,render.py,assets} .`, `cp /home/claude/whatif-videos/kit/styles/realistic3d/overlay.example.json overlay.json` and `ln -s /home/claude/whatif-videos/kit/node_modules node_modules`.
   - The look: physically based three.js render with HDRI environment light (`assets/venice_sunset_1k.hdr`), PBR wood textures, sheen fabrics, soft shadows, GTAO ambient occlusion, light bloom and depth of field focused on the person's head; a rigged semi-realistic person (`assets/readyplayer.me.glb`, a Ready Player Me sample avatar from the three.js examples, posed with `pose(person,{BoneName:[x,y,z]})`; the outfit is recoloured with `grayTint`).
   - `scene.html` is the worked example ("What's above a 5-star hotel?", episodes/2026-12-29-above-5-star-hotel): keep the renderer, loaders, composer, `person()`/`pose()`, material helpers and `renderSet()`, and replace the sets (one `THREE.Group` per location, far apart on x) and the `shotX()` camera/pose functions with this topic's places. One set per script line works best; a quick flash of every set in the first 2–3 s is a strong hook.
   - Pose notes for the avatar (rest pose is an A-pose): arms by the sides `LeftArm/RightArm:[0.3,0,0]`; sitting `LeftUpLeg/RightUpLeg:[-1.5,0,0]` + `LeftLeg/RightLeg:[1.5,0,0]` with the root about 0.9 m below the seat top (root y = seat − 0.85); lying = root rotation x −π/2 with the feet at the root; head turns via `Neck`/`Head`.
   - `overlay.json` drives the overlay: `title` (two lines shown on the hook and the loop tail), `disp` (spoken-to-display replacements such as "fifty thousand dollars" → "$50,000"), `tags` (one per script line: a big stat at the top, either `{"count":[from,to],"prefix":"$","sub":"PER NIGHT"}` or `{"text":"DAY 30","sub":""}`, or null) and an optional `grid` ending (four numbered quadrants). Captions are white Montserrat Black with a yellow active word, 1–3 words at a time.
   - The visible stat at the top (price, days, distance, speed) is the counter/clock the blueprint asks for; what-if topics use it as a timeline or escalating number.
   - Change something visible every video: the places and props, the outfit colour (`grayTint` colours), the camera moves, the lighting mood and the stat being counted.
   - Licence note: the avatar is Ready Player Me's sample; if the user wants a fully safe asset for monetisation, swap it for another rigged model they own.
7. **Make the audio.** Write `audio.py` (music from `musicgen`: `make`, `make_lofi` or `make_medieval`, with sound effects on cuts, pops and key beats), then run it to get `mix.wav`.
8. **Check frames.** Render 10–15 preview frames with `SHEET=/tmp/sheet.jpg python3 render.py 0.5 4.0 …` (about 3 s each) and look at the sheet.
   - The character's face must be visible and not covered by cards or captions, props must sit inside the frame, and captions must not overflow the edges.
9. **Render.** Run `python3 render.py` in the background and poll (realistic 3D: about 35–40 minutes for 30 s, the grid ending is the slowest part). Then:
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
