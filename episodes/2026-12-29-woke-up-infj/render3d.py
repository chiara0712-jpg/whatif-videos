import json, sys, base64, io, threading, subprocess, functools, http.server, time, math, numpy as np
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
SEGS = [0, 2.505, 7.396, 12.158, 15.812, 20.746, 24.72, 32.076, 36.507, 41.555]
KINDS = [('wake', 'dawn'), ('rare', 'dawn'), ('roommate', 'morning'), ('texts', 'morning'), ('journal', 'day'), ('plumber', 'day'), ('choice2', 'evening'),
         ('door', 'evening'), ('caveat2', 'night'), ('end', 'night')]
CH = json.load(open('chunks.json'))
END = 48.9
def cs(txt):
    for c in CH:
        if c[1].startswith(txt): return c[2]
    raise KeyError(txt)
CLOCK = ['6:30 AM', '6:30 AM', '7:00 AM', '9:00 AM', '12:00 PM', '2:00 PM', '6:00 PM', '8:00 PM', '10:00 PM', '12:00 AM']
def subs(i, t):
    if i == 3:
        n = int(min(212, max(2, (t - cs('You reply') - 0.2) / 1.3 * 212))); return ('THEIR MESSAGE: 2 WORDS', f'YOUR REPLY: {n} WORDS')
    if i == 4:
        n = int(min(3, max(1, 1 + (t - cs('Three pages') - 0.1) / 0.6))); return (f'PAGES PLANNED: {n}/3', 'COLOURS USED: 5')
    return [('', ''), ('1.5% OF U.S. ADULTS', 'THE LEAST COMMON TYPE'), ('ROOMMATE: "GOOD MORNING"', 'VIBE DETECTED: STORMY'), None, None,
            ('LEAK: TINY', 'LIFE STORY: 40 MINUTES'), ('YOUR CHOICE', 'COMMENT A OR B'), ('RUDE MOMENTS: 1', 'SECOND CHANCES: 0'),
            ('MBTI RETEST', 'UP TO HALF GET A NEW TYPE'), ('REPLAYING: 2019', 'SLEEP: LOADING…')][i]
def seg(t):
    i = 0
    while i + 1 < len(SEGS) and t >= SEGS[i + 1]: i += 1
    return i
def panel(t):
    i = seg(t); a, b = subs(i, t)
    return ('YOU · INFJ · DAY 1', CLOCK[i], a, b)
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
def disp(s): return s.replace('I-N-F-J', 'INFJ').replace('one and a half percent', '1.5%')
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
def type_chip(i, on=False):
    def dr(d):
        hl = on; rr(d, [8, 8, 222, 98], 22, (255, 214, 90) if hl else TCOL[i]); d.text((115, 53), TYPES[i], font=F(SANSB, 46), fill=(30, 30, 30) if hl else 'white', anchor='mm')
    return shadowed(('tc', i, on), 232, 110, dr, blur=8, alpha=130)
def letter_card(L, word):
    def dr(d):
        rr(d, [10, 10, 470, 120], 26, (30, 34, 60, 215)); d.text((40, 65), L, font=F(SERIFB, 84), fill=(255, 214, 90), anchor='lm')
        d.text((110, 65), word, font=F(SANSB, 46), fill='white', anchor='lm')
    return shadowed(('lc', L), 480, 135, dr, blur=10, alpha=140)
LETTERS = [('I', 'Introverted', 0.3), ('N', 'Intuitive', 0.75), ('F', 'Feeling', 1.2), ('J', 'Judging', 1.65)]
HL = 'INFJ'
def abcard(letter, txt, col):
    def dr(d):
        rr(d, [10, 10, 470, 250], 30, col); d.ellipse([34, 34, 124, 124], fill=(255, 255, 255))
        d.text((79, 79), letter, font=F(SANSB, 60), fill=col, anchor='mm')
        y = 140
        for ln in txt.split('\\n'): d.text((36, y), ln, font=F(SANSB, 44), fill='white'); y += 52
    return shadowed(('ab', letter), 480, 270, dr, blur=10, alpha=140)
EV = [
    (cs("Today"), SEGS[2], lambda: pill("THAT'S YOU", (61, 53, 119), size=90), 300, 420, -3),
    (cs('Your roommate') + 0.2, cs('Your roommate') + 1.8, lambda: bubble('morning!'), 520, 340, 0),
    (cs('Your roommate') + 1.9, SEGS[3], lambda: pill('SOMETHING IS WRONG', (90, 96, 112), size=54), 20, 340, -2),
    (cs('Three pages'), SEGS[5], lambda: pill('2027: PLANNED', (232, 106, 90), size=72), 300, 340, -3),
    (cs('The plumber') + 0.3, cs('The plumber') + 1.2, lambda: bubble('so back in 1998...'), 60, 340, 0),
    (cs('The plumber') + 1.2, cs('You only'), lambda: bubble('...then my cousin moved', 'right'), 220, 340, 0),
    (cs('You only'), SEGS[6], lambda: pill('THE LEAK: STILL LEAKING', (47, 109, 181), size=56), 120, 340, 2),
    (cs("New Year's"), cs('A: you go'), lambda: pill("NEW YEAR'S PARTY?", (232, 106, 90), size=70), 160, 340, -2),
    (cs('Someone is rude') + 0.5, cs('You quietly') + 0.4, lambda: bubble('ugh, whatever.', 'right'), 420, 340, 0),
    (cs('Forever'), SEGS[8], lambda: stamp('CLOSED. FOREVER.'), 170, 360, -4),
]
AB = [(cs('A: you go'), 'A', 'go, and leave\\nby ten', (232, 106, 90), 40), (cs('B: tea'), 'B', 'tea, a book\\nand the rain', (61, 53, 119), 560)]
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
def title_layer():
    def dr(d):
        f = F(SERIF, 80); l1 = [('What if ', 0), ('you', 1), (' woke up', 0)]
        tw = sum(d.textlength(s, font=f) for s, _ in l1); x = (W - tw) / 2
        for s, c in l1: d.text((x, 30), s, font=f, fill=(255, 214, 90) if c else 'white'); x += d.textlength(s, font=f)
        d.text((W / 2, 125), 'as an INFJ?', font=F(SERIF, 140), fill='white', anchor='ma')
    return shadowed('title4', W, 330, dr, blur=8, alpha=230)
def chip_title():
    def dr(d):
        d.text((W / 2, 14), 'What if you woke up as an INFJ?', font=F(SERIF, 56), fill='white', anchor='ma')
        tracked_c(d, 90, 'INTROVERTED · INTUITIVE · FEELING · JUDGING', F(SANS, 26), 4)
    return shadowed('chip4', W, 140, dr, blur=6, alpha=230)
def tracked_c(d, y, txt, f, sp):
    w = sum(d.textlength(c, font=f) + sp for c in txt) - sp; tracked(d, ((W - w) / 2, y), txt, f, (255, 255, 255), sp)
_sh = np.zeros((H, W, 4), np.uint8); _y = np.arange(H)
_a = np.clip(np.maximum((420 - _y) / 420 * 120, (_y - 1350) / 570 * 150), 0, 150).astype(np.uint8)
_sh[..., 3] = _a[:, None]; SHADE = Image.fromarray(_sh, 'RGBA')
def progress(img, t):
    d = ImageDraw.Draw(img); x0, x1, y = 60, W - 60, 92
    d.rounded_rectangle([x0, y, x1, y + 14], 7, fill=(0, 0, 0, 110)); fr = min(1, t / END)
    d.rounded_rectangle([x0, y, x0 + max(14, int((x1 - x0) * fr)), y + 14], 7, fill=(255, 214, 90, 255))
    for k, lab in [(0, '6AM'), (0.5, '3PM'), (1, '12AM')]:
        xx = x0 + (x1 - x0) * k; d.text((xx, y + 22), lab, font=F(SANS, 24), fill=(255, 255, 255, 220), anchor='ma')
def dots_layer(n_on):
    def dr(d):
        cols, rows, sp = 25, 8, 36; x0 = (W - cols * sp) / 2
        for r in range(rows):
            for c in range(cols):
                k = r * cols + c; on = k in (61, 118, 187)
                if k < n_on: d.ellipse([x0 + c * sp, r * sp, x0 + c * sp + 24, r * sp + 24], fill=(232, 106, 90) if on else (255, 255, 255, 170))
        d.text((W / 2, rows * sp + 14), '1.5 IN 100', font=F(SANSB, 46), fill=(255, 214, 90), anchor='ma')
    return shadowed(('dots', n_on), W, 360, dr, blur=6, alpha=150)
def chat_layer(t):
    a = cs('Your friend') + 0.7; b = cs('You reply') + 0.2
    nl = 0 if t < b else int(min(9, 1 + (t - b) / 0.15))
    def dr(d):
        rr(d, [0, 0, 620, 780], 50, (24, 26, 34, 235)); rr(d, [30, 30, 590, 750], 34, (242, 240, 236))
        d.text((310, 52), 'Maya', font=F(SANSB, 34), fill=(40, 40, 48), anchor='ma')
        if t >= a: rr(d, [56, 120, 300, 196], 30, (220, 220, 226)); d.text((84, 136), "i'm fine", font=F(SANS, 38), fill=(30, 30, 36))
        if nl:
            rr(d, [130, 224, 566, 250 + nl * 48], 30, (61, 53, 119))
            for k in range(nl): d.rounded_rectangle([158, 250 + k * 48, 158 + [380, 350, 390, 300, 370, 340, 385, 320, 210][k], 268 + k * 48], 9, fill=(255, 255, 255, 200))
    return shadowed(('chat', t >= a, nl), 640, 800, dr, blur=10, alpha=150)
def overlay(img, t):
    img = img.convert('RGBA')
    img.alpha_composite(SHADE)
    ov = Image.new('RGBA', img.size, (0, 0, 0, 0)); progress(ov, t); img.alpha_composite(ov)
    if t < SEGS[1] - 0.05:
        img.alpha_composite(title_layer(), (0, 150))
    else:
        img.alpha_composite(chip_title(), (0, 150))
        if t < SEGS[2]:
            if t < cs('Today'): img.alpha_composite(dots_layer(int(min(200, max(0, (t - SEGS[1] - 0.1) / 1.2 * 200)))), (0, 330))
            for n, (L, word, off) in enumerate(LETTERS):
                a = cs('Only about') + off
                if t >= a: place(img, letter_card(L, word), 60 + (n % 2) * 490, 730 + (n // 2) * 140, a, t)
        img.alpha_composite(hud_layer(t), (0, 1030))
        if SEGS[3] <= t < SEGS[4]: place(img, chat_layer(t).resize((464, 580), Image.BILINEAR), 590, 330, SEGS[3] + 0.1, t, 3)
        if SEGS[8] <= t < SEGS[9]:
            hop = [4, 9, 4, 13, 1, 4, 7, 4][min(7, int((t - SEGS[8]) / 0.55))]
            for j in range(16):
                a0 = SEGS[8] + 0.2 + j * 0.05
                if t >= a0:
                    lay = type_chip(j, j == hop).resize((186, 88), Image.BILINEAR); place(img, lay, 150 + (j % 4) * 200, 330 + (j // 4) * 92, a0, t)
    for k, (a, b, fn, x, y, tilt) in enumerate(EV):
        if a <= t < b: place(img, cropped(('ev', k), fn()), x, y, a, t, tilt)
    if SEGS[6] <= t < SEGS[7]:
        for a, L, txt, col, x in AB:
            if t >= a: place(img, abcard(L, txt, col), x, 330, a, t)
    for i, c in enumerate(CH):
        nxt = CH[i + 1][2] if i + 1 < len(CH) else c[3] + 0.6
        if c[2] - 0.03 <= t < min(nxt - 0.03, c[3] + 0.6):
            ws, st = CW[i]; k = max(j for j in range(len(ws)) if st[j] <= max(t, c[2]))
            img.alpha_composite(caption_layer(i, k), (0, 1470)); break
    return img.convert('RGB')
if __name__ == '__main__':
    PORT = 8793
    srv = http.server.ThreadingHTTPServer(('127.0.0.1', PORT), functools.partial(http.server.SimpleHTTPRequestHandler, directory='.'))
    srv.RequestHandlerClass.log_message = lambda *a: None
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    with sync_playwright() as p:
        br = p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        pg = br.new_page(viewport={'width': W, 'height': H}); pg.on('pageerror', lambda e: print('PAGEERR', e))
        pg.goto(f'http://127.0.0.1:{PORT}/scene.html'); pg.wait_for_function('window.READY===true', timeout=90000); pg.evaluate('window.TT=' + json.dumps(dict(today=cs('Today'), know=cs('Your roommate') + 1.9, pages=cs('Three pages'), only=cs('You only'), A=cs('A: you go'), B=cs('B: tea'), close=cs('You quietly') + 0.25, tom=cs('And tomorrow')))); pg.evaluate('setSeg(' + json.dumps([[a, k, l] for a, (k, l) in zip(SEGS, KINDS)]) + ')')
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
