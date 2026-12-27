import re, json, sys, base64, io, threading, subprocess, functools, http.server, time, math, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from playwright.sync_api import sync_playwright

W, H, FPS = 1080, 1920, 30
S = json.load(open('script.json')); tim = json.load(open('timing.json'))
DUR = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', 'mix.wav']).decode())
NF = int(DUR * FPS)
SERIF = '/usr/share/fonts/truetype/google-fonts/ofl/crimsontext/CrimsonText-Regular.ttf'
SERIFB = SERIF.replace('Regular', 'Bold')
SANS = '/usr/share/fonts/opentype/inter/Inter-SemiBold.otf'
SANSB = SANS.replace('SemiBold', 'Bold')
import os
if not os.path.exists(SERIFB): SERIFB = SERIF
if not os.path.exists(SANSB): SANSB = SANS
_F = {}
def F(p, s):
    k = (p, s)
    if k not in _F: _F[k] = ImageFont.truetype(p, s)
    return _F[k]
SEGS = [round(x[0], 3) if k else 0 for k, x in enumerate(tim[0] if isinstance(tim[0][0], list) else tim)]
KINDS = [('hook', 'morning'), ('espresso', 'morning'), ('capp', 'morning'), ('pasta', 'day'), ('daily', 'day'), ('dinner', 'night'), ('parents', 'evening'), ('crime', 'evening'), ('end', 'day')]
CH0 = json.load(open('chunks.json'))
def _split(c):
    n, txt, a, b = c
    if len(txt) <= 56 or ', ' not in txt: return [c]
    ks = [m.end() for m in re.finditer(', ', txt)]; k = min(ks, key=lambda x: abs(x - len(txt) / 2))
    m = a + (b - a) * k / len(txt)
    return _split([n, txt[:k].strip(), a, m - 0.02]) + _split([n, txt[k:].strip(), m, b])
CH = [x for c in CH0 for x in _split(c)]
END = DUR
def cs(txt):
    for c in CH:
        if c[1].startswith(txt): return c[2]
    raise KeyError(txt)
CLOCK = ['7:30 AM', '8:00 AM', '11:05 AM', '1:00 PM', '1:15 PM', '9:00 PM', '10:30 PM', '11:00 PM', 'TOMORROW']
def subs(i, t):
    if i == 3:
        n = round(23 * min(1, max(0, (t - cs('About twenty')) / 1.6))); return (f'YOUR PASTA THIS YEAR: {n} KG', 'MOST IN THE EU (~23 KG EACH)')
    return [('NEW NATIONALITY UNLOCKED', 'RULES INCOMING'), ('ESPRESSO AT THE BAR: €1.29 AVG', 'DRUNK STANDING · ~1 MINUTE'), ('CAPPUCCINO AFTER 11 AM', 'MORNING-ONLY DRINK (CUSTOM)'), None,
            ('PASTA EVERY DAY: ONLY 17%', 'YOUGOV ITALIA SURVEY'), ('DINNER TIME', 'LATER THAN MOST OF EUROPE'), ('AVG AGE LEAVING HOME: 30.1', 'EU AVERAGE: 26.2 (EUROSTAT 2024)'),
            ('YOUR CHOICE', 'COMMENT A OR B'), ('NEXT EPISODE: YOUR COUNTRY', 'COMMENT IT BELOW')][i]
def seg(t):
    i = 0
    while i + 1 < len(SEGS) and t >= SEGS[i + 1]: i += 1
    return i
def panel(t):
    i = seg(t); a, b = subs(i, t)
    return ('YOU · ITALIAN · DAY 1', CLOCK[i], a, b)
def tracked(d, xy, txt, f, fill, sp):
    x, y = xy
    for ch in txt: d.text((x, y), ch, font=f, fill=fill); x += d.textlength(ch, font=f) + sp
    return x
_C = {}
def shadowed(key, w, h, fn, blur=7, alpha=150):
    if key in _C: return _C[key]
    lay = Image.new('RGBA', (w, h), (0, 0, 0, 0)); fn(ImageDraw.Draw(lay))
    sh = Image.new('RGBA', (w, h), (0, 0, 0, 0)); sh.putalpha(lay.split()[3].point(lambda v: v * alpha // 255).filter(ImageFilter.GaussianBlur(blur)))
    out = Image.alpha_composite(sh, lay); _C[key] = out; return out
def title_layer():
    def dr(d):
        f = F(SERIF, 84); l1 = [('What if ', 0), ('you', 1), (' were', 0)]
        tw = sum(d.textlength(s, font=f) for s, _ in l1); x = (W - tw) / 2
        for s, c in l1: d.text((x, 30), s, font=f, fill=(255, 214, 90) if c else 'white'); x += d.textlength(s, font=f)
        f2 = F(SERIF, 150); d.text((W / 2, 120), 'an INTP?', font=f2, fill='white', anchor='ma')
    return shadowed('title', W, 330, dr)
def chip_title():
    def dr(d):
        f = F(SERIF, 58); txt = 'What if you were an INTP?'; d.text((W / 2, 20), txt, font=f, fill='white', anchor='ma')
    return shadowed('chip', W, 110, dr)
def hud_layer(t):
    lab, val, sub, tg = panel(t)
    def dr(dd):
        tracked(dd, (40, 10), lab, F(SANS, 30), (255, 255, 255), 6)
        f = F(SERIF, 130)
        if dd.textlength(val, font=f) > W - 120: f = F(SERIF, int(130 * (W - 120) / dd.textlength(val, font=f)))
        dd.text((34, 46), val, font=f, fill='white')
        tracked(dd, (40, 212), sub, F(SANS, 26), (255, 255, 255), 5)
        dd.rectangle([40, 258, 52, 270], fill=(255, 80, 80)); tracked(dd, (66, 252), tg, F(SANS, 26), (255, 255, 255), 5)
    return shadowed(('hud', lab, val, sub, tg), W, 320, dr, blur=6, alpha=170)
# ---- phrase captions (one spoken phrase at a time, word highlight inside it)
DISP = [('One euro thirty', '€1.30'), ('after eleven', 'after 11'), ('twenty-three kilos', '23 kilos'), ('seventeen percent', '17%'), ('at nine', 'at 9 PM'), ('Not six', 'Not 6'), ('Nine.', '9!'), ('until thirty', 'until 30')]
def disp(s):
    for x, y in DISP: s = s.replace(x, y)
    return s
def chunk_words(c):
    _, txt, a, b = c; ws = disp(txt).split(); wt = [len(w) + 2 + (3 if w[-1] in '.?:,' else 0) for w in ws]; tot = sum(wt); st = []; x = a
    for w_ in wt: st.append(x); x += (b - a) * w_ / tot
    return ws, st
CW = [chunk_words(c) for c in CH]
def caption_layer(i, k):
    ws, _ = CW[i]
    def dr(d):
        f = F(SERIF, 80); lines = [[]]; cur = 0
        for j, w in enumerate(ws):
            wl = d.textlength(w + ' ', font=f)
            if cur + wl > W - 140 and lines[-1]: lines.append([]); cur = 0
            lines[-1].append(j); cur += wl
        y = 20
        for ln in lines:
            tw = d.textlength(' '.join(ws[j] for j in ln), font=f); x = (W - tw) / 2
            for j in ln: d.text((x, y), ws[j], font=f, fill=(255, 214, 90) if j == k else 'white'); x += d.textlength(ws[j] + ' ', font=f)
            y += 88
    return shadowed(('cap', i, k), W, 300, dr, blur=8, alpha=210)
# ---- pop elements
def rr(d, box, r, fill, outline=None, w=0): d.rounded_rectangle(box, r, fill=fill, outline=outline, width=w)
def pill(txt, bg, fg='white', size=68, font=None):
    def dr(d):
        f = F(font or SANSB, size); tw = d.textlength(txt, font=f); rr(d, [20, 14, 20 + tw + 64, 14 + size + 44], 26, bg)
        d.text((52, 14 + 18), txt, font=f, fill=fg)
    return shadowed(('pill', txt, bg, size), W, size + 90, dr, blur=10, alpha=140)
def search(txt):
    def dr(d):
        f = F(SANS, 52); tw = d.textlength(txt, font=f); rr(d, [20, 14, 20 + tw + 140, 114], 50, (255, 255, 255))
        d.ellipse([52, 38, 82, 68], outline=(110, 110, 120), width=5); d.line([79, 65, 94, 80], fill=(110, 110, 120), width=6)
        d.text((116, 34), txt, font=f, fill=(40, 40, 48))
    return shadowed(('srch', txt), W, 130, dr, blur=10, alpha=120)
def bubble(txt, tail='left'):
    def dr(d):
        f = F(SANS, 56); tw = d.textlength(txt, font=f); rr(d, [20, 14, 20 + tw + 80, 130], 40, (255, 255, 255))
        tx = 90 if tail == 'left' else 20 + tw - 10
        d.polygon([(tx, 120), (tx + 50, 120), (tx + (10 if tail == 'left' else 60), 175)], fill=(255, 255, 255))
        d.text((60, 42), txt, font=f, fill=(35, 35, 40))
    return shadowed(('bub', txt), W, 190, dr, blur=10, alpha=120)
def error_box():
    def dr(d):
        rr(d, [20, 14, 760, 270], 24, (214, 48, 49)); rr(d, [20, 14, 760, 80], 24, (170, 30, 32)); d.rectangle([20, 50, 760, 80], fill=(170, 30, 32))
        d.text((50, 22), '⚠  brain.exe', font=F(SANS, 40), fill='white')
        d.text((50, 105), 'ERROR 404', font=F(SANSB, 76), fill='white'); d.text((52, 200), 'small talk data not found', font=F(SANS, 40), fill=(255, 225, 225))
    return shadowed('err', 800, 300, dr, blur=12, alpha=160)
def stamp(txt):
    def dr(d):
        f = F(SERIFB, 96); tw = d.textlength(txt, font=f); rr(d, [10, 10, 10 + tw + 70, 160], 20, (30, 24, 20, 225)); d.text((45, 25), txt, font=f, fill=(255, 214, 90))
    return shadowed(('stamp', txt), W, 190, dr, blur=10, alpha=140)
TYPES = ['INTJ', 'INTP', 'ENTJ', 'ENTP', 'INFJ', 'INFP', 'ENFJ', 'ENFP', 'ISTJ', 'ISFJ', 'ESTJ', 'ESFJ', 'ISTP', 'ISFP', 'ESTP', 'ESFP']
TCOL = [(120, 90, 170)] * 4 + [(70, 150, 100)] * 4 + [(60, 120, 190)] * 4 + [(200, 150, 50)] * 4
def type_chip(i):
    def dr(d):
        hl = TYPES[i] == 'ISFJ'; rr(d, [8, 8, 222, 98], 22, (255, 214, 90) if hl else TCOL[i]); d.text((115, 53), TYPES[i], font=F(SANSB, 46), fill=(30, 30, 30) if hl else 'white', anchor='mm')
    return shadowed(('tc', i), 232, 110, dr, blur=8, alpha=130)
def letter_card(L, word):
    def dr(d):
        rr(d, [10, 10, 470, 120], 26, (30, 34, 60, 215)); d.text((40, 65), L, font=F(SERIFB, 84), fill=(255, 214, 90), anchor='lm')
        d.text((110, 65), word, font=F(SANSB, 46), fill='white', anchor='lm')
    return shadowed(('lc', L), 480, 135, dr, blur=10, alpha=140)
LETTERS = [('I', 'Introverted', 0.0), ('S', 'Sensing', 0.55), ('F', 'Feeling', 1.05), ('J', 'Judging', 1.55)]
def abcard(letter, txt, col):
    def dr(d):
        rr(d, [10, 10, 470, 250], 30, col); d.ellipse([34, 34, 124, 124], fill=(255, 255, 255))
        d.text((79, 79), letter, font=F(SANSB, 60), fill=col, anchor='mm')
        y = 140
        for ln in txt.split('\\n'): d.text((36, y), ln, font=F(SANSB, 44), fill='white'); y += 52
    return shadowed(('ab', letter), 480, 270, dr, blur=10, alpha=140)
EV = [
    (cs('Here are'), SEGS[1], lambda: pill('YOU = ITALIAN NOW', (46, 139, 87), size=70), 160, 380, -2),
    (cs('Espresso,'), cs('One euro'), lambda: pill('NO SITTING DOWN', (107, 58, 30), size=66), 140, 380, 2),
    (cs('Gone in'), SEGS[2], lambda: pill('60 SECONDS', (63, 111, 176), size=80), 300, 380, -3),
    (cs("Don't"), cs('People will'), lambda: pill("DON'T.", (224, 56, 58), size=110), 330, 380, 4),
    (cs('People will'), SEGS[3], lambda: pill('EVERYONE STARES', (60, 60, 90), size=70), 170, 380, -2),
    (cs('Just you'), SEGS[4], lambda: pill('JUST YOU', (46, 139, 87), size=90), 320, 380, 3),
    (cs('Nope'), cs('Only seventeen'), lambda: pill('NOPE', (224, 56, 58), size=110), 360, 380, -4),
    (cs('Not six'), cs('Nine.'), lambda: pill('NOT 6 PM', (224, 56, 58), size=90), 300, 380, -3),
    (cs('Nine.'), SEGS[6], lambda: pill('9 PM', (46, 139, 87), size=120), 360, 380, 3),
    (cs("And you'll") + 1.7, SEGS[7], lambda: pill('ROOMMATE: MUM', (138, 95, 168), size=74), 210, 380, -2),
    (cs('Comment it'), END + 1, lambda: pill('COMMENT YOUR COUNTRY', (224, 56, 58), size=62), 90, 380, -2),
]
AB = [(cs('A: breaking'), 'A', 'breaking the\\nspaghetti', (214, 150, 40), 40), (cs('B: pineapple'), 'B', 'pineapple\\non pizza', (224, 56, 58), 560)]
CUTS = [1.75] + SEGS[1:]
def scale_pop(lay, t0, t):
    x = min(1, max(0, (t - t0) / 0.22)); s = (1 - (1 - x) ** 3) * (1 + 0.18 * math.sin(x * math.pi))
    if s >= 0.999 and x >= 1: return lay, 0, 0
    s = max(0.05, s); w, h = lay.size; nw, nh = max(1, int(w * s)), max(1, int(h * s))
    return lay.resize((nw, nh), Image.BILINEAR), (w - nw) // 2, (h - nh) // 2
def place(img, lay, x, y, t0, t, tilt=0):
    if tilt: lay = lay.rotate(tilt, resample=Image.BICUBIC, expand=True)
    l2, dx, dy = scale_pop(lay, t0, t)
    # pill layers are full-width; crop to content for nicer scaling
    img.alpha_composite(l2, (int(x + dx), int(y + dy)))
_crop = {}
def cropped(key, lay):
    if key not in _crop: bb = lay.getbbox(); _crop[key] = lay.crop(bb) if bb else lay
    return _crop[key]
def fit(d, txt, path, size, maxw):
    f = F(path, size)
    while d.textlength(txt, font=f) > maxw: size -= 2; f = F(path, size)
    return f
def title_layer():
    def dr(d):
        f = F(SERIF, 84); l1 = [('What if ', 0), ('you', 1)]
        tw = sum(d.textlength(s, font=f) for s, _ in l1); x = (W - tw) / 2
        for s, c in l1: d.text((x, 30), s, font=f, fill=(255, 214, 90) if c else 'white'); x += d.textlength(s, font=f)
        d.text((W / 2, 125), 'woke up Italian?', font=fit(d, 'woke up Italian?', SERIF, 150, W - 80), fill='white', anchor='ma')
    return shadowed('title_it', W, 330, dr, blur=8, alpha=230)
def chip_title():
    def dr(d):
        txt = 'What if you woke up Italian?'; d.text((W / 2, 14), txt, font=fit(d, txt, SERIF, 58, W - 70), fill='white', anchor='ma')
        tracked_c(d, 90, 'YOUR NEW RULES · EPISODE 1', F(SANS, 26), 4)
    return shadowed('chip_it', W, 140, dr, blur=6, alpha=230)
def tracked_c(d, y, txt, f, sp):
    w = sum(d.textlength(c, font=f) + sp for c in txt) - sp; tracked(d, ((W - w) / 2, y), txt, f, (255, 255, 255), sp)
_sh = np.zeros((H, W, 4), np.uint8); _y = np.arange(H)
_a = np.clip(np.maximum((420 - _y) / 420 * 120, (_y - 1350) / 570 * 150), 0, 150).astype(np.uint8)
_sh[..., 3] = _a[:, None]; SHADE = Image.fromarray(_sh, 'RGBA')
def progress(img, t):
    d = ImageDraw.Draw(img); x0, x1, y = 60, W - 60, 92
    d.rounded_rectangle([x0, y, x1, y + 14], 7, fill=(0, 0, 0, 110)); fr = min(1, t / END)
    d.rounded_rectangle([x0, y, x0 + max(14, int((x1 - x0) * fr)), y + 14], 7, fill=(255, 214, 90, 255))
    for k, lab in [(0, '7 AM'), (0.59, '9 PM'), (1, 'TOMORROW')]:
        xx = x0 + (x1 - x0) * k; d.text((xx, y + 22), lab, font=F(SANS, 24), fill=(255, 255, 255, 220), anchor='ma')
def overlay(img, t):
    img = img.convert('RGBA')
    img.alpha_composite(SHADE)
    ov = Image.new('RGBA', img.size, (0, 0, 0, 0)); progress(ov, t); img.alpha_composite(ov)
    if t < SEGS[1] - 0.05:
        img.alpha_composite(title_layer(), (0, 150))
    else:
        img.alpha_composite(chip_title(), (0, 150))
        img.alpha_composite(hud_layer(t), (0, 1030))
    for k, (a, b, fn, x, y, tilt) in enumerate(EV):
        if a <= t < b: place(img, cropped(('ev', k), fn()), x, y, a, t, tilt)
    if SEGS[7] <= t < SEGS[8]:
        for a, L, txt, col, x in AB:
            if t >= a: place(img, abcard(L, txt, col), x, 330, a, t)
    for i, c in enumerate(CH):
        nxt = CH[i + 1][2] if i + 1 < len(CH) else c[3] + 0.6
        if c[2] - 0.03 <= t < min(nxt - 0.03, c[3] + 0.6):
            ws, st = CW[i]; k = max(j for j in range(len(ws)) if st[j] <= max(t, c[2]))
            img.alpha_composite(caption_layer(i, k), (0, 1470)); break
    return img.convert('RGB')
if __name__ == '__main__':
    PORT = 8791
    srv = http.server.ThreadingHTTPServer(('127.0.0.1', PORT), functools.partial(http.server.SimpleHTTPRequestHandler, directory='.'))
    srv.RequestHandlerClass.log_message = lambda *a: None
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    with sync_playwright() as p:
        br = p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        pg = br.new_page(viewport={'width': W, 'height': H}); pg.on('pageerror', lambda e: print('PAGEERR', e))
        pg.goto(f'http://127.0.0.1:{PORT}/scene.html'); pg.wait_for_function('window.READY===true', timeout=90000); pg.evaluate('window.TT=' + json.dumps(dict(price=cs('One euro'), gone=cs('Gone in'), dont=cs("Don't"), stare=cs('People will'), kilos=cs('About twenty'), only=cs('Only seventeen'), nope=cs('Nope'), notsix=cs('Not six'), nine2=cs('Nine.'), thirty=cs("And you'll") + 1.7, aa=cs('A: breaking'), bb=cs('B: pineapple'), pick=cs('Now you pick'), loop=DUR - 1.0 - SEGS[8]))); pg.evaluate('setSeg(' + json.dumps([[a, k, l] for a, (k, l) in zip(SEGS, KINDS)]) + ')')
        def grab(t):
            u = pg.evaluate(f'renderAt({t})'); return overlay(Image.open(io.BytesIO(base64.b64decode(u.split(',')[1]))), t)
        if len(sys.argv) > 1:
            for tt in sys.argv[1:]: grab(float(tt)).save(f'/tmp/s_{tt}.jpg', quality=88)
        else:
            ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', 'mix.wav',
                                   '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', 'out.mp4'], stdin=subprocess.PIPE)
            t0 = time.time()
            for i in range(NF): ff.stdin.write(np.asarray(grab(i / FPS)).tobytes())
            ff.stdin.close(); ff.wait(); print('done', round(time.time() - t0))
        br.close()
    srv.shutdown()
