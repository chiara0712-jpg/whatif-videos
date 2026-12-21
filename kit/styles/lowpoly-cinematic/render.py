import json, sys, base64, io, threading, subprocess, functools, http.server, time, math, os, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from playwright.sync_api import sync_playwright

W, H, FPS = 1080, 1920, 30
CH = json.load(open('chunks.json')); TIM = json.load(open('timing.json'))
DUR = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', 'mix.wav']).decode()) if os.path.exists('mix.wav') else 31.6
NF = int(DUR * FPS)
FB = '/usr/share/fonts/opentype/inter/Inter-Black.otf'
if not os.path.exists(FB): FB = '/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf'
FS = '/usr/share/fonts/opentype/inter/Inter-Bold.otf'
_F = {}
def F(p, s):
    if (p, s) not in _F: _F[(p, s)] = ImageFont.truetype(p, s)
    return _F[(p, s)]
def cs(txt):
    for c in CH:
        if c[1].startswith(txt): return c[2]
    raise KeyError(txt)
SEGS = [round(x[0], 2) if i else 0 for i, x in enumerate(TIM)]
KINDS = ['surface', 'sun', 'dark', 'wreck', 'choice', 'fish', 'bottom', 'everest', 'up']
S = SEGS
DK = [[0, 0], [S[1], 0], [S[1] + 0.9, 200], [S[2], 330], [S[2] + 0.9, 1000], [S[3], 1350], [S[3] + 1.0, 3800], [S[4], 4200], [S[5], 7000],
      [S[5] + 1.0, 8336], [S[6], 8800], [S[6] + 1.1, 10935], [S[8], 10935], [DUR - 0.25, 0]]
def depth(t):
    if t <= DK[0][0]: return 0
    for (a, da), (b, db) in zip(DK, DK[1:]):
        if t < b:
            x = (t - a) / (b - a); e = 4 * x ** 3 if x < 0.5 else 1 - (-2 * x + 2) ** 3 / 2
            return da + (db - da) * e
    return DK[-1][1]
YEL = (255, 214, 60)
def stroke_text(d, xy, txt, f, fill, sw=10, anchor='la'):
    d.text(xy, txt, font=f, fill=fill, anchor=anchor, stroke_width=sw, stroke_fill=(0, 0, 0))
_C = {}
def layer(key, w, h, fn, blur=0, alpha=0):
    if key in _C: return _C[key]
    lay = Image.new('RGBA', (w, h), (0, 0, 0, 0)); fn(ImageDraw.Draw(lay))
    if blur:
        sh = Image.new('RGBA', (w, h), (0, 0, 0, 0)); sh.putalpha(lay.split()[3].point(lambda v: v * alpha // 255).filter(ImageFilter.GaussianBlur(blur)))
        lay = Image.alpha_composite(sh, lay)
    _C[key] = lay; return lay
# ---- display text
def disp(s):
    for a, b in [('Two hundred meters', '200 m'), ('One thousand meters', '1,000 m'), ('Three thousand eight hundred meters', '3,800 m'),
                 ('Eight thousand three hundred meters', '8,336 m'), ('Ten thousand nine hundred meters', '10,935 m'), ('a thousand', '1,000')]:
        s = s.replace(a, b)
    return s
KEY = {'200', '1,000', '3,800', '8,336', '10,935', 'M', 'DARKNESS.', 'GLOW.', 'TITANIC.', 'A:', 'B:', 'DEEPEST', 'BOTTOM.', 'PRESSURE', 'EVEREST', 'MILE', 'UNDERWATER.', 'AGAIN.'}
# split chunks into groups of <=3 words with timings
GROUPS = []
for i, (li, txt, a, b) in enumerate(CH):
    ws = [('m.' if w=='M.' else w) for w in disp(txt).upper().split()]
    gs = [];
    j = 0
    while j < len(ws):
        n = 2 if len(ws) - j in (4,) else 3
        if ws[j] in ('A:', 'B:'): n = len(ws) - j
        gs.append(ws[j:j + n]); j += n
    tot = sum(sum(len(w) + 2 for w in g) for g in gs); x = a
    for g in gs:
        dd = (b - a) * sum(len(w) + 2 for w in g) / tot; GROUPS.append((x, x + dd, g)); x += dd
def cap_layer(k):
    st, en, g = GROUPS[k]
    def dr(d):
        f = F(FB, 104); line = ' '.join(g)
        if d.textlength(line, font=f) > W - 120:
            f = F(FB, int(104 * (W - 120) / d.textlength(line, font=f)))
        x = (W - d.textlength(line, font=f)) / 2
        for w in g:
            stroke_text(d, (x, 40), w, f, YEL if w.strip('.,?') in {k.strip('.,?') for k in KEY} or w in KEY else (255, 255, 255), sw=12)
            x += d.textlength(w + ' ', font=f)
    return layer(('cap', k), W, 200, dr)
def pop(lay, t0, t, dur=0.18):
    x = min(1, max(0, (t - t0) / dur)); s = (1 - (1 - x) ** 3) * (1 + 0.22 * math.sin(x * math.pi))
    if x >= 1: return lay, 0, 0
    s = max(0.05, s); w, h = lay.size; nw, nh = max(1, int(w * s)), max(1, int(h * s))
    return lay.resize((nw, nh), Image.BILINEAR), (w - nw) // 2, (h - nh) // 2
def put(img, lay, x, y, t0, t, tilt=0):
    if tilt: lay = lay.rotate(tilt, resample=Image.BICUBIC, expand=True)
    l2, dx, dy = pop(lay, t0, t); img.alpha_composite(l2, (int(x + dx), int(y + dy)))
def pill(txt, bg, fg=(255, 255, 255), size=58):
    def dr(d):
        f = F(FB, size); tw = d.textlength(txt, font=f)
        d.rounded_rectangle([14, 14, 14 + tw + 60, 14 + size + 40], 22, fill=bg); d.text((44, 14 + 16), txt, font=f, fill=fg)
    lay = layer(('pill', txt), W, size + 80, dr, blur=10, alpha=150); bb = lay.getbbox(); return lay.crop(bb)
def abcard(L, txt, col):
    def dr(d):
        d.rounded_rectangle([10, 10, 470, 230], 30, fill=col); d.ellipse([34, 34, 124, 124], fill='white')
        d.text((79, 79), L, font=F(FB, 60), fill=col, anchor='mm'); y = 136
        for ln in txt.split('\n'): d.text((36, y), ln, font=F(FB, 54), fill='white'); y += 60
    return layer(('ab', L), 480, 250, dr, blur=10, alpha=150)
EV = [
    (cs('Only things'), S[3], lambda: pill('BIOLUMINESCENCE', (40, 170, 160)), 'c', 430, -2),
    (cs('You just passed'), S[4], lambda: pill('TITANIC WRECK  ~3,800 m', (150, 70, 40)), 'c', 430, 2),
    (cs('The deepest fish'), S[6], lambda: pill('SNAILFISH  ·  FILMED 2022', (190, 110, 140)), 'c', 430, -2),
    (cs('Over a thousand'), S[7], lambda: pill('1,000× SURFACE PRESSURE', (214, 48, 49), size=62), 'c', 430, 2),
    (S[7] + 0.5, S[8], lambda: pill('EVEREST: 8,849 m', (90, 96, 110)), 'c', 430, 0),
    (cs('Drop Mount') + 2.2, S[8], lambda: pill('PEAK STILL ~2 KM UNDER', (40, 120, 200)), 'c', 540, 0),
    (cs('Or watch'), 99, lambda: pill('↻ WATCH AGAIN', (255, 214, 60), fg=(20, 20, 20), size=64), 'c', 430, 0),
]
AB = [(cs('A:'), 'A', 'turn back', (63, 120, 200), 50), (cs('B:'), 'B', 'keep sinking', (214, 72, 72), 550)]
MARKS = [(200, 'SUNLIGHT ENDS'), (1000, 'TOTAL DARK'), (3800, 'TITANIC'), (8336, 'DEEPEST FISH'), (10935, 'BOTTOM')]
G0, G1 = 560, 1330
def gy(dv): return G0 + (G1 - G0) * math.sqrt(max(0, dv) / 10935)
def gauge_base():
    def dr(d):
        x = W - 70
        d.rounded_rectangle([x - 7, G0, x + 7, G1], 7, fill=(255, 255, 255, 70))
        for dv, lab in MARKS:
            y = gy(dv); d.line([x - 22, y, x + 7, y], fill=(255, 255, 255, 200), width=4)
            d.text((x - 32, y), f'{dv:,} m', font=F(FS, 26), fill=(255, 255, 255, 230), anchor='rm', stroke_width=4, stroke_fill=(0, 0, 0))
            d.text((x - 32, y + 28), lab, font=F(FS, 19), fill=(255, 255, 255, 180), anchor='rm', stroke_width=3, stroke_fill=(0, 0, 0))
    return layer('gauge', W, H, dr)
def counter_layer(dv):
    txt = f'−{int(round(dv)):,} m' if dv >= 0.5 else '0 m'
    def dr(d):
        d.text((W / 2, 18), 'DEPTH', font=F(FS, 34), fill=(255, 255, 255), anchor='ma', stroke_width=5, stroke_fill=(0, 0, 0))
        stroke_text(d, (W / 2, 60), txt, F(FB, 150), (255, 255, 255), sw=12, anchor='ma')
    return layer(('ctr', txt), W, 240, dr)
def title_layer():
    def dr(d):
        lines = [('WHAT IF YOU', (255, 255, 255), 96), ('SANK TO THE', (255, 255, 255), 96), ('BOTTOM', YEL, 150), ('OF THE OCEAN?', (255, 255, 255), 96)]
        y = 10
        for s, c, sz in lines: stroke_text(d, (W / 2, y), s, F(FB, sz), c, sw=13, anchor='ma'); y += sz + 22
    return layer('title', W, 560, dr)
_sh = np.zeros((H, W, 4), np.uint8); _y = np.arange(H)
_sh[..., 3] = np.clip(np.maximum((380 - _y) / 380 * 110, (_y - 1400) / 520 * 140), 0, 140).astype(np.uint8)[:, None]; SHADE = Image.fromarray(_sh, 'RGBA')
def overlay(img, t):
    img = img.convert('RGBA'); img.alpha_composite(SHADE); dv = depth(t)
    img.alpha_composite(counter_layer(dv), (0, 150))
    if t >= S[1] - 0.1:
        img.alpha_composite(gauge_base())
        d = ImageDraw.Draw(img); y = gy(dv); x = W - 70
        d.polygon([(x + 12, y), (x + 40, y - 18), (x + 40, y + 18)], fill=YEL); d.ellipse([x - 13, y - 13, x + 13, y + 13], fill=YEL, outline=(0, 0, 0), width=4)
    if t < S[1] - 0.05:
        put(img, title_layer(), 0, 520, 0.0, t)
    for k, (a, b, fn, x, y, tilt) in enumerate(EV):
        if a <= t < b:
            lay = fn(); xx = (W - lay.size[0]) / 2 if x == 'c' else x; put(img, lay, xx, y, a, t, tilt)
    if S[4] <= t < S[5]:
        for a, L, txt, col, x in AB:
            if t >= a: put(img, abcard(L, txt, col), x, 440, a, t)
    for k, (a, b, g) in enumerate(GROUPS):
        nxt = GROUPS[k + 1][0] if k + 1 < len(GROUPS) else b + 0.6
        if t >= S[1] - 0.05 and a - 0.03 <= t < min(nxt - 0.03, b + 0.5):
            put(img, cap_layer(k), 0, 1440, a, t); break
    return img.convert('RGB')
if __name__ == '__main__':
    PORT = 8781
    srv = http.server.ThreadingHTTPServer(('127.0.0.1', PORT), functools.partial(http.server.SimpleHTTPRequestHandler, directory='.'))
    srv.RequestHandlerClass.log_message = lambda *a: None
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    with sync_playwright() as p:
        br = p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        pg = br.new_page(viewport={'width': W, 'height': H}); pg.on('pageerror', lambda e: print('PAGEERR', e))
        pg.goto(f'http://127.0.0.1:{PORT}/scene.html'); pg.wait_for_function('window.READY===true', timeout=90000)
        pg.evaluate('setSeg(' + json.dumps([[a, k] for a, k in zip(SEGS, KINDS)]) + ');window.DK=' + json.dumps(DK))
        def grab(t):
            u = pg.evaluate(f'renderAt({t})'); return overlay(Image.open(io.BytesIO(base64.b64decode(u.split(',')[1]))), t)
        if len(sys.argv) > 1:
            for tt in sys.argv[1:]: grab(float(tt)).save(f'/tmp/k_{tt}.jpg', quality=88)
        else:
            ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', 'mix.wav',
                                   '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', 'out.mp4'], stdin=subprocess.PIPE)
            t0 = time.time()
            for i in range(NF): ff.stdin.write(np.asarray(grab(i / FPS)).tobytes())
            ff.stdin.close(); ff.wait(); print('done', round(time.time() - t0))
        br.close()
    srv.shutdown()
