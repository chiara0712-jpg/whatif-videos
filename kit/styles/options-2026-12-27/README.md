# Style options offered on 27 Dec 2026 (user to choose)
User rejected the gta2d version (voice, music and look). Samples of about 10 s each:
- A: retro game cutscene, made with Canva create-video (engine h3max, 768p, max 15 s a clip). The free plan allowed one clip, then "monthly AI limit reached, resets 1 Jan". ElevenLabs: free plan, no credits, no video.
- B: paper.html, stop-motion paper cut-out. C: chat.html, phone-chat POV. D: pov.html, first-person low-poly game (three.js, 270x480 upscaled).
- pick.html: voice (1-5) and music (W-Z) picker.
Run from /tmp/opt (web pages in /tmp/opt/web, with node_modules linked for D): voices.py (Chatterbox TTS, MIT, voice timbres from Kokoro refs; venv with torch CPU + chatterbox-tts --no-deps; about 40 s a line, transcribed with Whisper to check), music.py (own MIDI, FluidR3 GM soundfont through FluidSynth), `shot.py <page> <b|c|d|p> [times]`, mix.py.
