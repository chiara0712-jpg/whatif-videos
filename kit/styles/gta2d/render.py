"""Render a gta2d episode. Run from the episode folder (script.json, chunks.json, voice.wav, mix.wav, episode.js).
  python3 ../../kit/styles/gta2d/render.py                 full render -> out.mp4 (one worker per CPU)
  python3 ../../kit/styles/gta2d/render.py 0 1.5 4         stills -> /tmp/g2_<t>.jpg
  python3 ../../kit/styles/gta2d/render.py --clip 3 8      preview -> preview.mp4 (with sound)"""
import sys, os, json, base64, subprocess, threading, functools, http.server, time, numpy as np, soundfile as sf
from multiprocessing import Process
from playwright.sync_api import sync_playwright
FPS = 30; EP = os.getcwd(); ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../..'))
def data():
    v, sr = sf.read('voice.wav', dtype='float32'); v = v if v.ndim == 1 else v.mean(1)
    a = sf.info('mix.wav') if os.path.exists('mix.wav') else sf.info('voice.wav'); dur = a.frames / a.samplerate; env = []
    for i in range(int(dur * FPS) + 2):
        c = int(i / FPS * sr); w = v[max(0, c - 500):c + 500]
        if len(w) < 200: env.append([0, 0]); continue
        rms = float(np.sqrt((w ** 2).mean())); z = float((np.diff(np.sign(w)) != 0).mean())  # loudness opens the mouth, brightness rounds or spreads it
        env.append([rms, z])
    e = np.array(env); m = np.percentile(e[:, 0][e[:, 0] > .005], 92); o = np.clip(e[:, 0] / m, 0, 1) ** .8; o[o < .12] = 0
    r = np.clip(1 - e[:, 1] / .12, 0, 1) * (o > 0)
    o = np.convolve(o, [.2, .6, .2], 'same'); r = np.convolve(r, [.25, .5, .25], 'same')
    beat = json.load(open('music.json'))['beat'] if os.path.exists('music.json') else .55
    return dict(beat=beat, chunks=json.load(open('chunks.json')), dur=round(dur, 3), env=[[round(float(a), 3), round(float(b) * .8, 3)] for a, b in zip(o, r)])
def serve():
    class Q(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
    s = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Q, directory=ROOT)); threading.Thread(target=s.serve_forever, daemon=True).start(); return s.server_port
def page(p, d):
    b = p.chromium.launch(); g = b.new_page(); err = []; g.on('pageerror', lambda e: (err.append(str(e)), print('PAGE ERROR', e, flush=True)))
    g.add_init_script('window.DATA=' + json.dumps(d)); g.goto(f'http://127.0.0.1:{serve()}/kit/styles/gta2d/scene.html?ep=/{os.path.relpath(EP, ROOT)}')
    g.wait_for_function('window.READY===true', timeout=30000); return b, g
def jpg(g, f): return base64.b64decode(g.evaluate(f'grab({f / FPS},{f})').split(',', 1)[1])
def work(a, b, out, d):
    with sync_playwright() as p:
        br, g = page(p, d)
        ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'image2pipe', '-c:v', 'mjpeg', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '22', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', out], stdin=subprocess.PIPE)
        for f in range(a, b): ff.stdin.write(jpg(g, f))
        ff.stdin.close(); ff.wait(); br.close()
        if ff.returncode: sys.exit(1)
def video(a, b, out, d):
    n = os.cpu_count() or 1; cuts = [a + (b - a) * i // n for i in range(n + 1)]; ps = [Process(target=work, args=(cuts[i], cuts[i + 1], f'part{i}.mp4', d)) for i in range(n)]
    [x.start() for x in ps]; [x.join() for x in ps]
    if any(x.exitcode for x in ps): sys.exit('a render worker failed')
    open('parts.txt', 'w').write(''.join(f"file 'part{i}.mp4'\n" for i in range(n)))
    subprocess.check_call(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', 'parts.txt', '-ss', str(a / FPS), '-i', 'mix.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', out])
    [os.remove(f'part{i}.mp4') for i in range(n)]; os.remove('parts.txt')
if __name__ == '__main__':
    d = data(); A = sys.argv[1:]; t0 = time.time()
    if A and A[0] == '--clip': video(int(float(A[1]) * FPS), int(float(A[2]) * FPS), 'preview.mp4', d)
    elif A:
        with sync_playwright() as p:
            br, g = page(p, d)
            for t in A: open(f'/tmp/g2_{t}.jpg', 'wb').write(jpg(g, round(float(t) * FPS)))
            br.close()
    else: video(0, int(d['dur'] * FPS), 'out.mp4', d)
    print('done', round(time.time() - t0))
