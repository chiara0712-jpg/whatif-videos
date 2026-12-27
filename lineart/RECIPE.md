# Silent Capitalz — daily line-art video recipe

TikTok account: **@silent.capitalz** ("Silent Capitalz"), posted through **Buffer** as a **reminder**:
Markus gets a Buffer notification, opens it in TikTok, adds a trending sound himself and posts.
Never auto-publish, never bake copyrighted music into the file.

Style: white glowing line art on black, faceless rounded figures, a NET WORTH counter on screen,
word-pop captions with boxed keywords, camera shake on big numbers, zoom/slide/whip transitions,
young female voice (Kokoro `af_bella`), no music in the file. Native 4K render, 1080p upload.

## 0. Setup
```
bash lineart/kit/setup.sh
```

## 1. Analyse the account (every run, 2 minutes)
1. Buffer `get_account` → organization "My organization"; `list_channels` → channel `silent.capitalz` (tiktok).
2. `list_posts` for that channel, status sent, last 21 days, `includeMetrics: true`.
3. Append one row per new post to `lineart/analytics.md` (date, title, length, views, avg watch s, % watched, likes, shares, ER).
4. Decide today's format from the data: favour whatever has the highest **avg-watch % of length** and **shares**.
   Starting evidence (Dec 2026): two-person "same salary, 10 years later" comparison = 7.4 s avg watch, 3 shares (best);
   abstract motivation = 2.2 s (worst). Generic motivation is retired unless wrapped in a character story with a number.

## 1b. Trend check (every run, ~5 minutes, web search only, never log in)
1. Run 2–3 `WebSearch` queries in the same turn, e.g. "TikTok personal finance trend this week", "money TikTok trend <month year>",
   "<today's date / season> money news" (bonuses, tax season, prices, rent, holidays, payday, New Year resolutions…).
2. Open the 1–3 most useful results (web-fetch agent) and note: trending money topics/phrases, formats that break out
   (Virlo Dec 2026: explainer, news commentary, listicle, tutorial, motivational all break out; shock-statement and question hooks
   beat average; "Have you ever wondered…" underperforms), and any calendar moment in the next 48 h.
3. Pick ONE trend/moment that fits a line-art money story and the best format from analytics.md, and use it in the topic, the hook
   wording or the caption keywords. Skip anything about specific stocks/coins, get-rich-quick, or real people.
4. Never copy another creator's script, sound, or footage; only the topic/phrase/format is borrowed.
5. Log a one-line `Trend:` entry (what, source URL) in today's analytics.md note.

## 2. Pick the story (not already in `lineart/topics.md`)
Content mix per week (from the research playbook):
- ~50 % two-character comparison stories (same start, different choices: car vs index fund, renting vs buying, starting at 22 vs 32, lifestyle creep…)
- ~20 % single-character "one decision" net-worth reveals (e.g. "He skipped one $6 coffee a day. Watch the counter.")
- ~15 % number-driven lists told as a story ("3 expenses that cost the average 25-year-old $X by 40")
- ~15 % Part 2 of a video that beat the account median (post within 24–48 h, understandable alone, "PART 2" on screen)
Use new character names, settings and props every day so the feed never looks mass-produced.

## 3. Script rules (retention)
**Easy advice for fried brains, sold to the viewer's self-interest (from 25 Dec 2026, Markus's direction).**
- Default format: simple money advice told straight to the viewer ("3 rules", "1 thing to do on payday", "stop doing this").
  One character, labelled YOU, with a YOUR MONEY counter. Example: episodes/2026-12-25-three-rules.
- Fried-brain test for every line: at most 8 words, words a 10-year-old knows, one idea and at most one number per line,
  no jargon (say "money that grows", not "compound returns"). Each rule gets its own scene, a big picture and a number.
- Selfish hook: line 1 promises what the viewer GETS: more money than the people around them, keeping more of their paycheck,
  never being broke, retiring before everyone else. Frame every rule as a win for "you", never as a lecture about discipline
  or doing the right thing. Lines like "Nobody gets that money but you." / "Stop paying for everyone else." work.
- The two-character comparison is still the only format with proven watch time in analytics.md, so when advice fits,
  show the payoff as "two versions of you" for one scene, or alternate days between advice and comparison until new metrics
  say which wins.
- When new TikTok numbers appear in analytics.md (Markus pastes them), re-run the format analysis and regenerate
  `lineart/format-chart.png` (avg % watched and shares by format); otherwise keep the existing chart.

**Talk to the viewer (every video, from 24 Dec 2026).** The viewer must hear themselves in it:
- Line 1 names the viewer's situation in second person + a number + a conflict, e.g.
  "If you got a bonus this month, this is where it goes." / "You earn $3,000 a month. Here's where you'll be at 40."
  / "You've been told renting is throwing money away. Watch."
- At least 3 "you/your" lines spread through the script, including one mirror line around the middle
  ("Be honest: which one are you?" / "If this is you, keep watching."), and one piece of direct, simple, actionable advice
  near the end ("Invest the raise before you see it." / "Pay yourself first, the day you get paid.").
- The characters stay (two-character comparison is still the best format), but frame them as two versions of the viewer
  where it fits ("You at 25 who spends it… you at 25 who invests it.") or ask the viewer to pick a side.
- The last line speaks to the viewer and loops back to line 1 (e.g. "So… which December are you having?"), no follow/subscribe ask.
- Advice stays general and educational (habits: invest the difference, automate, avoid high-interest debt); never a specific product,
  stock or coin, never guaranteed returns.
- Put the key "you" words in `HL` so they get a box.

- 14–20 short lines, **25–35 s** total. No follow/subscribe outro: end on the reveal so the video loops.
- Line 1 = a **number + a conflict**, spoken by 0.5 s and visible on frame 1 ("Same $4,000 salary. One is broke at 35, one is free.").
- Open a loop early, close it in the last 2–3 s. Something changes on screen every 1–2 s.
- Numbers must be plausible (assume ~7 %/yr average return, before inflation). No guaranteed returns, no specific stocks/coins, no "get rich quick".
- Add the line to `lineart/topics.md` (date + title + format).

## 4. Build the episode
1. `mkdir lineart/episodes/<YYYY-MM-DD>-<slug>` and copy `lineart/kit/episode_template.py` into it as `episode.py`.
   The template is a complete, working episode ("The Hoodie"): read it, then replace `LINES`, `STARTS`, `HL`,
   the net-worth timeline, `PILLS`, the scene functions and `SHAKE`. Keep every timing tied to `S(i)/E(i)/frac(i, f)`.
2. Reusable helpers: `fig2` (figure), `networth` (counter), `chip`, `bubble`, `spot`, `floor_`, `dots`, `car`, `clock_face`,
   `hoodie/jacket/tag/stamp/box/stall/confetti` (in the template), plus everything in `build2.py`/`build3.py`.
   Two-character layout: left figure x≈260, right x≈820, counters above each (see `build6.py` `sc_intro`, `sc_y1` …).
3. Keep text out of the bottom 300 px and the right 140 px (TikTok UI). Frame 1 must already be fully drawn.

## 5. Voice
```
cd lineart/episodes/<dir>
python3 episode.py lines                 # writes lines.json
python3 ../../kit/gen4.py lines.json af_bella 1.0 .   # writes voice.wav + seg.json (smooth, whole-scene reads)
python3 episode.py times                 # every line should have a sensible start/end
```
**Voice quality rule (from 27 Dec 2026, Markus's feedback: The Wish voice sounded off at speed 1.22).**
Keep Kokoro speed at 1.0–1.1 (1.05 is a good default). The speeds had crept up day by day (1.0 → 1.06 → 1.1 → 1.12 → 1.22)
and higher speeds make the blended voice sound rushed and artificial. If the read runs past 35 s, cut words or lines
(merge two lines, drop a filler line) and run gen4.py again. Never raise the speed above 1.1 to fit the length.
Listen-check proxy: no line should be read faster than ~3.3 words/s (words ÷ (end − start) from `episode.py times`).

## 6. Check frames, then render
```
python3 episode.py preview 0 <scene mid-points…>   # look at preview.png: overlaps, safe zones, counters on the right word
nohup python3 episode.py full > render.log 2>&1 &   # 16 chunks k00..k15.mp4, ~10–12 min for 35 s
```
Wait until 16 `k??.mp4` exist (no `.tmp`), then:
```
ls k[0-9]*.mp4 | grep -v tmp | sed "s/.*/file '&'/" > list.txt
ffmpeg -y -i voice.wav -af "aresample=48000:resampler=soxr,highpass=f=60,equalizer=f=190:t=q:w=1:g=1.5,acompressor=threshold=0.25:ratio=1.8:attack=15:release=250,loudnorm=I=-14:TP=-1.5:LRA=11" -ac 2 -c:a aac -b:a 192k vo.m4a
ffmpeg -y -f concat -safe 0 -i list.txt -i vo.m4a -map 0:v -map 1:a -vf scale=1080:1920:flags=lanczos -c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p -c:a copy -movflags +faststart final.mp4
```
Check the last line of speech is audible to the end, and the file is < 100 MB.
Copy it to `lineart/videos/<YYYY-MM-DD>-<slug>.mp4`, delete the k*.mp4 chunks and wav files, commit and push.

## 7. Queue it in Buffer (reminder, never auto-publish)
- Upload: copy the MP4 to `/mnt/user-data/outputs/`, `sync`, `sha256sum`, then `upload_client_file`;
  if that is unavailable use `upload_asset` with the raw GitHub URL of the pushed file.
- `create_post`: channel silent.capitalz, `schedulingType: "notification"`, `mode: "customScheduled"`,
  `metadata.tiktok.isAiGenerated: true`, `dueAt` today in Europe/Rome at the slot below
  (if it has passed, use the next day's slot). Never two posts less than 4 h apart. Free plan: max 10 queued posts.

| Mon | Tue | Wed | Thu | Fri | Sat | Sun |
|---|---|---|---|---|---|---|
| 19:00 | 20:00 | 20:30 | 19:00 | 21:30 | 17:00 | 15:00 |
(Valid to 13 Mar 2027; 14–27 Mar 2027 shift 1 h earlier. After 3 weeks re-time from TikTok Studio's Followers tab if Markus shares it.)

- Caption: speak to the viewer ("you"); first line = search keywords + hook ("Same salary, different net worth 💸"), then a question to drive comments,
  then "Illustrative story, not financial advice (assumes ~7%/yr)." and 3–5 specific hashtags
  (e.g. #personalfinance #moneymindset #compoundinterest #financialfreedom #moneytok). Never #fyp.

## 8. Tell Markus
Send the MP4 with `SendUserFile`, plus title, caption and the reminder time, and a push notification if available:
"At <time> Buffer will notify you: open in TikTok, add your sound at low volume, paste the caption, post."
Then add a short note of what you changed today and why (from step 1).
