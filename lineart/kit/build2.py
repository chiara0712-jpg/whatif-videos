import numpy as np, math, os, sys, subprocess, glob
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from multiprocessing import Pool

W, H, FPS = 1080, 1920, 30
TOTAL = 56.4
GY = 1250  # ground line
FB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts", "ArchivoBlack-Regular.ttf")
_fc = {}
def F(s):
    if s not in _fc: _fc[s] = ImageFont.truetype(FB, s)
    return _fc[s]

def cl(x, a=0, b=1): return max(a, min(b, x))
def ease(x): x = cl(x); return 1 - (1 - x) ** 3
def ein(x): x = cl(x); return x * x * (3 - 2 * x)
def P(t, a, d=0.6): return ease((t - a) / d)
def g(v): return int(cl(v, 0, 1) * 255)

# ---------- speech segments (from silence detection) ----------
SEG = [(0.97,3.09,"Most people will never see it."),(3.71,5.94,"The hours nobody pays you for."),
 (6.67,7.31,"Day one..."),(7.86,8.96,"nineteen dollars."),(9.55,10.36,"Day ninety..."),(10.93,12.70,"still almost nothing."),
 (13.24,16.17,"And this is where nearly everyone stops."),(16.64,19.69,"Because the first brick never looks like a house."),
 (20.20,21.73,"But you keep laying them."),(22.24,22.81,"Alone."),(23.32,24.07,"In the dark."),(24.54,26.03,"While the world sleeps."),
 (26.65,28.78,"Then something quiet happens."),(29.26,30.62,"The curve bends."),(31.11,32.16,"Twelve thousand..."),
 (32.60,33.65,"eighty thousand..."),(34.01,35.76,"four hundred thousand."),(36.25,37.68,"Not because you got lucky."),
 (38.10,39.26,"Because you stayed."),(39.81,42.01,"They will call it overnight success."),(42.46,44.82,"You'll know it took a thousand nights."),
 (45.29,46.70,"So build anyway."),(47.19,48.18,"Brick by brick."),(48.57,49.60,"Day by day."),
 (50.10,51.70,"Until the life you're building..."),(52.01,53.71,"finally builds you back.")]

def chunks():
    out = []
    for a, b, txt in SEG:
        w = txt.split()
        n = 1 if len(w) <= 4 else 2
        if n == 1: out.append((a, b, txt.upper())); continue
        k = math.ceil(len(w) / 2)
        p1, p2 = " ".join(w[:k]), " ".join(w[k:])
        m = a + (b - a) * len(p1) / (len(p1) + len(p2) + 1)
        out.append((a, m, p1.upper())); out.append((m, b, p2.upper()))
    # hold each chunk until next starts (max +0.5s)
    res = []
    for i, (a, b, s) in enumerate(out):
        nb = out[i + 1][0] if i + 1 < len(out) else b + 1
        res.append((a, min(nb, b + 0.5), s))
    return res
CAP = chunks()

# ---------- drawing helpers ----------
def figure(d, cx, base, s, v, arms=None):
    f = g(v)
    r = 32 * s
    d.ellipse((cx - r, base - 240 * s - r, cx + r, base - 240 * s + r), fill=f)
    bw, bh = 58 * s, 170 * s
    d.rounded_rectangle((cx - bw, base - bh, cx + bw, base), int(bw), fill=f)
    d.rectangle((cx - bw, base - bh / 2, cx + bw, base), fill=f)
    if arms == "up":
        for sg in (-1, 1):
            d.line((cx + sg * bw * 0.7, base - bh * 0.8, cx + sg * bw * 1.6, base - bh * 1.45), fill=f, width=int(16 * s))
            d.ellipse((cx + sg * bw * 1.6 - 10 * s, base - bh * 1.45 - 10 * s, cx + sg * bw * 1.6 + 10 * s, base - bh * 1.45 + 10 * s), fill=f)

def seated(d, cx, base, s, v):
    f = g(v)
    # chair
    d.line((cx - 70 * s, base - 110 * s, cx - 70 * s, base), fill=g(v * 0.7), width=4)
    d.line((cx - 70 * s, base - 110 * s, cx + 40 * s, base - 110 * s), fill=g(v * 0.7), width=4)
    d.line((cx + 40 * s, base - 110 * s, cx + 40 * s, base), fill=g(v * 0.7), width=4)
    d.line((cx - 80 * s, base - 230 * s, cx - 70 * s, base - 110 * s), fill=g(v * 0.7), width=4)
    r = 30 * s
    d.ellipse((cx - r, base - 300 * s - r, cx + r, base - 300 * s + r), fill=f)
    d.rounded_rectangle((cx - 50 * s, base - 255 * s, cx + 50 * s, base - 112 * s), int(48 * s), fill=f)
    d.line((cx + 30 * s, base - 200 * s, cx + 115 * s, base - 175 * s), fill=f, width=int(14 * s))

def ground(d, x0=90, x1=W - 90, v=0.5):
    for x in range(x0, x1, 26): d.line((x, GY, x + 14, GY), fill=g(v), width=3)

KO = [None]
def label(d, cx, y, text, v, size=24, sp=7, ko=False):
    if ko and KO[0] is not None:
        label(KO[0], cx, y, text, 1, size, sp)
    f = F(size)
    ws = [d.textlength(c, font=f) for c in text]
    x = cx - (sum(ws) + sp * (len(text) - 1)) / 2
    for c, w in zip(text, ws): d.text((x, y), c, font=f, fill=g(v)); x += w + sp

def moon(d, cx, cy, r, v):
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=g(v))
    d.ellipse((cx - r + r * 0.55, cy - r - r * 0.25, cx + r + r * 0.55, cy + r - r * 0.25), fill=0)

def desk_scene(d, soft, t, a, s=1.0, ox=0, oy=0, moonx=None, base=GY):
    """a: overall fade (0..1). s: scale. returns nothing"""
    X = lambda x: ox + x * s
    Y = lambda y: oy + base - (GY - y) * s
    v = a
    # window
    d.rectangle((X(130), Y(760), X(330), Y(960)), outline=g(v * 0.8), width=max(2, int(4 * s)))
    d.line((X(230), Y(760), X(230), Y(960)), fill=g(v * 0.5), width=max(2, int(3 * s)))
    d.line((X(130), Y(860), X(330), Y(860)), fill=g(v * 0.5), width=max(2, int(3 * s)))
    mx = moonx if moonx is not None else 290
    moon(d, X(mx), Y(800), 20 * s, v)
    # desk
    d.line((X(420), Y(1120), X(780), Y(1120)), fill=g(v), width=max(2, int(5 * s)))
    d.line((X(440), Y(1120), X(440), Y(GY)), fill=g(v * 0.8), width=max(2, int(4 * s)))
    d.line((X(760), Y(1120), X(760), Y(GY)), fill=g(v * 0.8), width=max(2, int(4 * s)))
    # monitor (glowing)
    d.rectangle((X(560), Y(990), X(720), Y(1095)), outline=g(v), width=max(2, int(4 * s)), fill=g(v * 0.35))
    d.line((X(640), Y(1095), X(640), Y(1120)), fill=g(v), width=max(2, int(4 * s)))
    seated(d, X(470), Y(GY), s, v)
    # lamp
    lx = 930
    d.line((X(lx), Y(GY), X(lx), Y(960)), fill=g(v * 0.8), width=max(2, int(4 * s)))
    d.polygon([(X(lx - 40), Y(960)), (X(lx + 40), Y(960)), (X(lx + 25), Y(910)), (X(lx - 25), Y(910))], fill=g(v))
    ImageDraw.Draw(soft).polygon([(X(lx - 40), Y(960)), (X(lx + 40), Y(960)), (X(lx + 130), Y(GY)), (X(lx - 130), Y(GY))], fill=g(v * 0.25))
    ImageDraw.Draw(soft).polygon([(X(560), Y(990)), (X(720), Y(990)), (X(760), Y(1120)), (X(520), Y(1120))], fill=g(v * 0.2))

def calendar(d, x, y, word, num, v):
    d.rounded_rectangle((x, y, x + 150, y + 150), 14, outline=g(v), width=4)
    d.rectangle((x, y, x + 150, y + 40), fill=g(v))
    label(d, x + 75, y + 8, word, 0, 22, 5, ko=True)
    f = F(56); tw = d.textlength(num, font=f)
    d.text((x + 75 - tw / 2, y + 52), num, font=f, fill=g(v))

def counter(d, value, caption, v, y=520):
    s = "${:,}".format(int(round(value)))
    f = F(118)
    cw = d.textlength("0", font=f)
    widths = [cw if c.isdigit() else d.textlength(c, font=f) for c in s]
    x = W / 2 - sum(widths) / 2
    for c, w in zip(s, widths):
        tw = d.textlength(c, font=f)
        d.text((x + (w - tw) / 2, y), c, font=f, fill=g(v)); x += w
    label(d, W / 2, y - 46, caption, v * 0.7, 26, 9)

def keyed(t, keys):
    for (t0, v0), (t1, v1) in zip(keys, keys[1:]):
        if t < t0: return v0
        if t <= t1: return v0 + (v1 - v0) * ein((t - t0) / (t1 - t0))
    return keys[-1][1]

# ---------- scenes: (start, end, pill, fn) ----------
def sc_desk1(d, soft, t, T0):
    desk_scene(d, soft, t, P(t, T0, 1.0))
    label(d, 470, GY + 28, "YOU", P(t, T0 + 0.8) * 0.8)

def sc_desk2(d, soft, t, T0):
    desk_scene(d, soft, t, 1)
    label(d, 470, GY + 28, "YOU", 0.8)
    calendar(d, 640, 760, "DAY", "1", P(t, T0))
    counter(d, keyed(t, [(7.9, 0), (8.9, 19)]), "EARNED", P(t, 7.7, 0.5))

def sc_quit(d, soft, t, T0):
    xs = [180, 360, 540, 720, 900]
    for i, x in enumerate(xs):
        main = i == 2
        if main:
            v = 1; dy = 0
        else:
            q = P(t, 13.6 + 0.35 * abs(i - 2), 1.2)
            v = 0.75 - 0.5 * q; dy = 0
        a = P(t, T0 + 0.1 * i)
        figure(d, x, GY, 0.72, v * a)
        if main: ImageDraw.Draw(soft).polygon([(x - 30, 700), (x + 30, 700), (x + 150, GY), (x - 150, GY)], fill=g(0.3 * a))
        lab = "YOU" if main else "QUIT"
        lv = 0.8 if main else 0.6 * P(t, 14.2 + 0.35 * abs(i - 2))
        label(d, x, GY + 28, lab, lv * a, 22)
    ground(d)
    counter(d, keyed(t, [(10.9, 19), (12.7, 212)]), "DAY 90 - EARNED", P(t, T0, 0.5))

def brick(d, x, y, v, w=92, h=46):
    d.rounded_rectangle((x, y, x + w, y + h), 6, outline=g(v), width=4)

def sc_brick(d, soft, t, T0):
    figure(d, 230, GY, 0.85, P(t, T0))
    label(d, 230, GY + 28, "YOU", 0.8 * P(t, T0))
    for i in range(6):
        a = P(t, 17.0 + 0.45 * i, 0.4)
        if a > 0: brick(d, 360 + i * 100, GY - 50 - (1 - a) * 40, a)
    label(d, 406, GY + 28, "BRICK 1", 0.6 * P(t, 17.3), 20)
    ground(d)

def sc_tower(d, soft, t, T0):
    figure(d, 260, GY, 0.85, 1, arms="up" if (t * 1.6) % 2 < 1 else None)
    label(d, 260, GY + 28, "YOU", 0.8)
    rows = int(cl((t - T0) / (26.4 - T0)) * 11) + 1
    for r in range(min(rows, 11)):
        for c in range(3):
            a = 1 if r < rows - 1 else P(t, T0 + (r / 11) * (26.4 - T0), 0.3)
            brick(d, 480 + c * 100 + (50 if r % 2 else 0) - (50 if r % 2 and c == 2 else 0), GY - 50 - r * 52, a, 92 if not (r % 2 and c == 2) else 42)
    # moon arc
    p = cl((t - T0) / (26.6 - T0))
    mx = 160 + p * 760; my = 760 - math.sin(p * math.pi) * 90
    moon(d, mx, my, 26, 0.9)
    for (sx, sy) in [(200, 820), (880, 840), (640, 700)]:
        d.ellipse((sx - 3, sy - 3, sx + 3, sy + 3), fill=g(0.6))
    label(d, 900, GY - 120, "Z Z", 0.4, 30)
    ground(d)

def curve_y(p):  # p 0..1 -> height 0..1
    return (math.exp(5.2 * p) - 1) / (math.exp(5.2) - 1)

def sc_curve(d, soft, t, T0):
    x0, x1, y0, y1 = 150, 930, GY, 760
    a = P(t, T0)
    d.line((x0, y0, x1, y0), fill=g(0.6 * a), width=3)
    d.line((x0, y0, x0, y1 - 40), fill=g(0.6 * a), width=3)
    label(d, x0 + 20, y0 + 26, "DAY 1", 0.6 * a, 20)
    label(d, x1 - 40, y0 + 26, "TIME", 0.6 * a, 20)
    prog = keyed(t, [(26.9, 0.0), (29.2, 0.45), (30.6, 0.62), (35.8, 1.0)])
    pts = []
    n = 120
    for i in range(int(n * prog) + 1):
        p = i / n
        pts.append((x0 + p * (x1 - x0), y0 - 6 - curve_y(p) * (y0 - y1)))
    if len(pts) > 1: d.line(pts, fill=g(a), width=6, joint="curve")
    px, py = pts[-1]
    d.ellipse((px - 14, py - 14, px + 14, py + 14), fill=255)
    ImageDraw.Draw(soft).ellipse((px - 70, py - 70, px + 70, py + 70), fill=g(0.45))
    val = keyed(t, [(26.9, 900), (30.6, 4800), (31.1, 4800), (32.1, 12600), (32.6, 12600), (33.6, 80000), (34.0, 80000), (35.7, 435156)])
    counter(d, val, "NET WORTH", a)

def mountain(d, v):
    pts = [(120, GY), (420, 960), (520, 1040), (720, 740), (1000, GY)]
    d.line(pts, fill=g(v), width=4, joint="curve")
    d.line((720, 740, 720, 650), fill=g(v), width=4)
    d.polygon([(720, 650), (790, 672), (720, 694)], fill=g(v))

def sc_stayed(d, soft, t, T0):
    mountain(d, 0.55 * P(t, T0, 0.8))
    ImageDraw.Draw(soft).ellipse((720 - 60, 640 - 60, 790, 700 + 20), fill=g(0.4 * P(t, T0)))
    ImageDraw.Draw(soft).polygon([(500, 640), (580, 640), (720, GY), (360, GY)], fill=g(0.35))
    figure(d, 540, GY, 1.0, 1, arms="up" if t > 38.2 else None)
    label(d, 540, GY + 28, "YOU", 0.85)
    for x in (170, 900):
        figure(d, x, GY, 0.55, 0.25)
    ground(d)

def sc_nights(d, soft, t, T0):
    s = 0.31
    names = ["NIGHT 1", "NIGHT 365", "NIGHT 1,000"]
    moons = [180, 260, 320]
    for i in range(3):
        a = P(t, T0 + 0.25 + i * 1.2, 0.6)
        if a <= 0: continue
        ox = 30 + i * 345
        d.rectangle((ox + 6, 860, ox + 330, GY + 6), outline=g(0.5 * a), width=3)
        desk_scene(d, soft, t, a, s=s, ox=ox + 0, oy=-10, moonx=moons[i], base=GY)
        label(d, ox + 168, GY + 30, names[i], 0.7 * a, 20, 5)

def house(d, soft, t, a, lit):
    x0, x1, top = 460, 860, 900
    d.line((x0, GY, x0, top), fill=g(a), width=5)
    d.line((x1, GY, x1, top), fill=g(a), width=5)
    d.line((x0 - 40, top + 10, (x0 + x1) / 2, 700, x1 + 40, top + 10), fill=g(a), width=5, joint="curve")
    # door
    d.rounded_rectangle((620, 1080, 700, GY), 10, outline=g(a), width=4, fill=g(a * lit[0]))
    for i, (wx, wy) in enumerate([(510, 950), (750, 950), (510, 1100), (750, 1100)]):
        on = lit[1 + i]
        d.rectangle((wx, wy, wx + 60, wy + 60), outline=g(a), width=4, fill=g(a * on * 0.9))
        if on > 0: ImageDraw.Draw(soft).rectangle((wx - 30, wy - 30, wx + 90, wy + 90), fill=g(0.25 * on))
    d.line((800, 780, 800, 700), fill=g(a), width=4)
    d.polygon([(800, 700), (860, 718), (800, 736)], fill=g(a))

def sc_home(d, soft, t, T0):
    a = P(t, T0, 0.8)
    lit = [P(t, 52.2, 0.8), P(t, 47.3, 0.4), P(t, 47.8, 0.4), P(t, 48.6, 0.4), P(t, 49.1, 0.4)]
    house(d, soft, t, a, lit)
    glow_all = P(t, 50.2, 2.5)
    ImageDraw.Draw(soft).ellipse((360, 650, 960, GY + 60), fill=g(0.18 * glow_all))
    wx = keyed(t, [(46.5, 200), (52.2, 660)])
    fv = 1 - P(t, 52.4, 0.8)
    if fv > 0: figure(d, wx, GY, 0.7, fv)
    ground(d)

SCENES = [
    (0.0, 6.65, "NOBODY SEES THIS", sc_desk1),
    (6.65, 9.55, "DAY 1", sc_desk2),
    (9.55, 16.64, "DAY 90", sc_quit),
    (16.64, 20.2, "THE FIRST BRICK", sc_brick),
    (20.2, 26.65, "WHILE THEY SLEEP", sc_tower),
    (26.65, 36.25, "THE CURVE BENDS", sc_curve),
    (36.25, 39.81, "YOU STAYED", sc_stayed),
    (39.81, 45.29, "A THOUSAND NIGHTS", sc_nights),
    (45.29, TOTAL, "BUILD ANYWAY", sc_home),
]

def pill(d, text, v, y=300):
    f = F(30); sp = 8
    tw = sum(d.textlength(c, font=f) for c in text) + sp * (len(text) - 1)
    d.rounded_rectangle((W / 2 - tw / 2 - 40, y, W / 2 + tw / 2 + 40, y + 62), 31, fill=g(v))
    label(d, W / 2, y + 13, text, 0, 30, sp, ko=True)

def glowify(im, k1=0.85, k2=0.6):
    a = np.asarray(im, np.float32) / 255
    sm = im.resize((W // 2, H // 2), Image.BILINEAR)
    b1 = np.asarray(sm.filter(ImageFilter.GaussianBlur(4)).resize((W, H), Image.BILINEAR), np.float32) / 255
    b2 = np.asarray(sm.filter(ImageFilter.GaussianBlur(16)).resize((W, H), Image.BILINEAR), np.float32) / 255
    return a + b1 * k1 + b2 * k2

def render_scene(i, t):
    T0, T1, ptxt, fn = SCENES[i]
    im = Image.new("L", (W, H), 0); soft = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(im)
    ko = Image.new("L", (W, H), 0); KO[0] = ImageDraw.Draw(ko)
    fn(d, soft, t, T0)
    pill(d, ptxt, P(t, T0 + 0.05, 0.5))
    lum = glowify(im)
    sm = soft.resize((W // 4, H // 4), Image.BILINEAR).filter(ImageFilter.GaussianBlur(10)).resize((W, H), Image.BILINEAR)
    lum = lum + np.asarray(sm, np.float32) / 255
    kom = np.asarray(ko, np.float32) / 255
    lum = np.minimum(lum, 1) * (1 - kom * 0.97)
    # slow push-in
    z = 1 + 0.05 * cl((t - T0) / (T1 - T0))
    img = Image.fromarray((np.clip(lum, 0, 1) * 255).astype(np.uint8))
    cw, ch = W / z, H / z
    img = img.resize((W, H), Image.BILINEAR, box=((W - cw) / 2, (H - ch) * 0.45, (W + cw) / 2, (H - ch) * 0.45 + ch))
    return np.asarray(img, np.float32) / 255

XF = 0.4
def scene_frame(t):
    for i, (T0, T1, _, _) in enumerate(SCENES):
        if T0 <= t < T1 or i == len(SCENES) - 1:
            cur = render_scene(i, t)
            if i > 0 and t < T0 + XF / 2:
                k = 0.5 + (t - T0) / XF
                return render_scene(i - 1, t) * (1 - k) + cur * k
            if i < len(SCENES) - 1 and t > T1 - XF / 2:
                k = 0.5 - (T1 - t) / XF
                return cur * (1 - k) + render_scene(i + 1, t) * k
            return cur

def caption_layer(t):
    for a, b, s in CAP:
        if a - 0.05 <= t < b:
            v = min(P(t, a - 0.05, 0.15), 1 - P(t, b - 0.12, 0.12))
            im = Image.new("L", (W, H), 0); d = ImageDraw.Draw(im)
            size = 66; f = F(size)
            while d.textlength(s, font=f) > 880: size -= 3; f = F(size)
            tw = d.textlength(s, font=f)
            d.text((W / 2 - tw / 2, 1440), s, font=f, fill=g(v))
            return glowify(im, 0.4, 0.3)
    return None

_stat = {}
def statics():
    if not _stat:
        rng = np.random.default_rng(3)
        st = np.zeros((H, W), np.float32)
        n = 240; st[rng.integers(0, H, n), rng.integers(0, W, n)] = rng.uniform(0.3, 0.9, n)
        st = np.asarray(Image.fromarray((st * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.1)), np.float32) / 255 * 3
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        vig = np.clip(1.15 - (((xx - W / 2) / W) ** 2 + ((yy - H / 2) / H) ** 2) * 1.5, 0.4, 1)
        bg = 0.025 + 0.04 * np.exp(-(((xx - W / 2) / 520) ** 2 + ((yy - 1000) / 700) ** 2))
        grains = [rng.normal(0, 0.022, (H, W)).astype(np.float32) for _ in range(6)]
        _stat.update(st=st, vig=vig, bg=bg, grains=grains)
    return _stat

def frame(fi):
    t = fi / FPS
    S = statics()
    sc = scene_frame(t)
    out = np.maximum(S["bg"] + S["st"] * (0.25 + 0.15 * math.sin(t * 1.7)), sc)
    cap = caption_layer(t)
    if cap is not None: out = np.maximum(out, cap)
    fade = 1 - P(t, 54.4, 1.6)
    out = out * S["vig"] * fade + S["grains"][fi % 6]
    return (np.clip(out, 0, 1) * 255).astype(np.uint8)

def render_chunk(args):
    ci, f0, f1 = args
    tmp = f"dchunk{ci:02d}.tmp.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "gray", "-s", f"{W}x{H}",
        "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "24", "-pix_fmt", "yuv420p", tmp],
        stdin=subprocess.PIPE)
    for fi in range(f0, f1): p.stdin.write(frame(fi).tobytes())
    p.stdin.close()
    if p.wait() == 0: os.replace(tmp, f"dchunk{ci:02d}.mp4")
    return ci

# ===== dynamic overrides (inserted before main) =====
def eback(x, s=1.9):
    x = cl(x); x -= 1
    return 1 + (s + 1) * x ** 3 + s * x ** 2

def ebounce(x):
    x = cl(x); n, dd = 7.5625, 2.75
    if x < 1 / dd: return n * x * x
    if x < 2 / dd: x -= 1.5 / dd; return n * x * x + 0.75
    if x < 2.5 / dd: x -= 2.25 / dd; return n * x * x + 0.9375
    x -= 2.625 / dd; return n * x * x + 0.984375

CUR_T = [0.0]

def seated(d, cx, base, s, v):
    t = CUR_T[0]
    f = g(v)
    d.line((cx - 70 * s, base - 110 * s, cx - 70 * s, base), fill=g(v * 0.7), width=4)
    d.line((cx - 70 * s, base - 110 * s, cx + 40 * s, base - 110 * s), fill=g(v * 0.7), width=4)
    d.line((cx + 40 * s, base - 110 * s, cx + 40 * s, base), fill=g(v * 0.7), width=4)
    d.line((cx - 80 * s, base - 230 * s, cx - 70 * s, base - 110 * s), fill=g(v * 0.7), width=4)
    bob = 3 * s * math.sin(t * 3)
    r = 30 * s
    d.ellipse((cx - r, base - 300 * s - r + bob, cx + r, base - 300 * s + r + bob), fill=f)
    d.rounded_rectangle((cx - 50 * s, base - 255 * s, cx + 50 * s, base - 112 * s), int(48 * s), fill=f)
    ty = 8 * s * math.sin(t * 22)  # typing
    d.line((cx + 30 * s, base - 200 * s, cx + 115 * s, base - 175 * s + ty), fill=f, width=int(14 * s))

PUNCH_KEYS = [8.9, 12.7, 32.1, 33.6, 35.7]
def counter(d, value, caption, v, y=520):
    t = CUR_T[0]
    pk = max([math.exp(-(t - k) * 7) for k in PUNCH_KEYS if t >= k] + [0])
    # live jitter while counting
    sc = 1 + 0.16 * pk
    s = "${:,}".format(int(round(value)))
    f = F(int(118 * sc))
    cw = d.textlength("0", font=f)
    widths = [cw if c.isdigit() else d.textlength(c, font=f) for c in s]
    x = W / 2 - sum(widths) / 2
    yy = y - (118 * sc - 118) / 2
    for c, w in zip(s, widths):
        tw = d.textlength(c, font=f)
        d.text((x + (w - tw) / 2, yy), c, font=f, fill=g(v)); x += w
    label(d, W / 2, y - 46, caption, v * 0.7, 26, 9)

def pill(d, text, v, y=300):
    t = CUR_T[0]
    sc = max(0.01, eback((v if v < 1 else 1)))
    fs = max(6, int(30 * sc)); sp = 8 * sc
    f = F(fs)
    tw = sum(d.textlength(c, font=f) for c in text) + sp * (len(text) - 1)
    hh = 62 * sc; cy = y + 31
    d.rounded_rectangle((W / 2 - tw / 2 - 40 * sc, cy - hh / 2, W / 2 + tw / 2 + 40 * sc, cy + hh / 2), int(31 * sc), fill=g(min(1, v * 1.5)))
    label(d, W / 2, cy - hh / 2 + 13 * sc, text, 0, fs, sp, ko=True)

def sc_desk1(d, soft, t, T0):
    desk_scene(d, soft, t, P(t, T0, 1.0))
    label(d, 470, GY + 28, "YOU", P(t, T0 + 0.8) * 0.8)
    # floating "hours" ticks rising from monitor
    for k in range(5):
        ph = ((t * 0.5 + k / 5) % 1)
        label(d, 640 + 40 * math.sin(k * 2 + t), 980 - ph * 220, ["+1H", "+1H", "0$", "+1H", "0$"][k], 0.6 * math.sin(ph * math.pi) * P(t, 2.0), 22)

def sc_desk2(d, soft, t, T0):
    desk_scene(d, soft, t, 1)
    label(d, 470, GY + 28, "YOU", 0.8)
    a = P(t, T0, 0.5); sc = eback(a)
    if a > 0:
        cx, cy = 715, 835
        x = cx - 75 * sc; y = cy - 75 * sc
        d.rounded_rectangle((x, y, x + 150 * sc, y + 150 * sc), int(14 * sc), outline=g(a), width=4)
        d.rectangle((x, y, x + 150 * sc, y + 40 * sc), fill=g(a))
        label(d, cx, y + 8 * sc, "DAY", 0, max(6, int(22 * sc)), 5 * sc, ko=True)
        f = F(max(6, int(56 * sc))); tw = d.textlength("1", font=f)
        d.text((cx - tw / 2, y + 52 * sc), "1", font=f, fill=g(a))
    counter(d, keyed(t, [(7.9, 0), (8.9, 19)]), "EARNED", P(t, 7.7, 0.5))

def sc_quit(d, soft, t, T0):
    xs = [180, 360, 540, 720, 900]
    for i, x in enumerate(xs):
        main = i == 2
        a = P(t, T0 + 0.12 * i, 0.5)
        rise = (1 - eback(a)) * 120
        if main:
            bob = abs(math.sin(t * 5)) * 10
            figure(d, x, GY - bob + rise, 0.72, a)
            ImageDraw.Draw(soft).polygon([(x - 30, 700), (x + 30, 700), (x + 150, GY), (x - 150, GY)], fill=g(0.3 * a))
            label(d, x, GY + 28, "YOU", 0.8 * a, 22)
        else:
            q = P(t, 13.6 + 0.35 * abs(i - 2), 0.9)
            v = (0.75 - 0.55 * q) * a
            s = 0.72 - 0.22 * q
            drift = (x - 540) * 0.25 * q
            figure(d, x + drift, GY + rise, s, v)
            label(d, x + drift, GY + 28, "QUIT", 0.6 * P(t, 14.2 + 0.35 * abs(i - 2)) * a, 22)
    ground(d)
    counter(d, keyed(t, [(10.9, 19), (12.7, 212)]), "DAY 90 - EARNED", P(t, T0, 0.5))

def sc_brick(d, soft, t, T0):
    a = P(t, T0, 0.5)
    figure(d, 230, GY + (1 - eback(a)) * 100, 0.85, a, arms="up" if 17.0 + 0.45 * int(cl((t - 17.0) / 0.45, 0, 5)) + 0.2 > t > 17.0 else None)
    label(d, 230, GY + 28, "YOU", 0.8 * a)
    for i in range(6):
        k = cl((t - (17.0 + 0.45 * i)) / 0.5)
        if k > 0: brick(d, 360 + i * 100, GY - 50 - (1 - ebounce(k)) * 260, min(1, k * 3))
    label(d, 406, GY + 28, "BRICK 1", 0.6 * P(t, 17.3), 20)
    ground(d)

def sc_tower(d, soft, t, T0):
    figure(d, 260, GY, 0.85, 1, arms="up" if (t * 1.6) % 2 < 1 else None)
    label(d, 260, GY + 28, "YOU", 0.8)
    span = 26.2 - T0
    for r in range(11):
        tr = T0 + 0.2 + (r / 11) * span
        k = cl((t - tr) / 0.45)
        if k <= 0: break
        drop = (1 - ebounce(k)) * 300
        for c in range(3):
            w = 92 if not (r % 2 and c == 2) else 42
            x = 480 + c * 100 + (50 if r % 2 else 0) - (50 if r % 2 and c == 2 else 0)
            brick(d, x, GY - 50 - r * 52 - drop, min(1, k * 3), w)
    p = cl((t - T0) / (26.6 - T0))
    mx = 160 + p * 760; my = 760 - math.sin(p * math.pi) * 90
    moon(d, mx, my, 26, 0.9)
    for j, (sx, sy) in enumerate([(200, 820), (880, 840), (640, 700), (360, 740)]):
        tw_ = 0.35 + 0.35 * math.sin(t * 4 + j * 1.7)
        d.ellipse((sx - 4, sy - 4, sx + 4, sy + 4), fill=g(tw_))
    for j in range(2):
        ph = (t * 0.6 + j * 0.5) % 1
        label(d, 900 + ph * 40, GY - 100 - ph * 120, "Z", 0.5 * math.sin(ph * math.pi), 24 + int(ph * 20))
    ground(d)

def sc_home(d, soft, t, T0):
    a = P(t, T0, 0.8)
    # rotating light rays behind the house
    sd = ImageDraw.Draw(soft)
    cx, cy = 660, 960
    rays = P(t, 49.5, 2.0)
    if rays > 0:
        for k in range(12):
            ang = t * 0.25 + k * math.pi / 6
            a1, a2 = ang - 0.07, ang + 0.07
            sd.polygon([(cx, cy), (cx + 900 * math.cos(a1), cy + 900 * math.sin(a1)), (cx + 900 * math.cos(a2), cy + 900 * math.sin(a2))], fill=g(0.16 * rays))
    lit = [P(t, 52.2, 0.8), P(t, 47.3, 0.3), P(t, 47.8, 0.3), P(t, 48.6, 0.3), P(t, 49.1, 0.3)]
    house(d, soft, t, a, lit)
    glow_all = P(t, 50.2, 2.5)
    sd.ellipse((360, 650, 960, GY + 60), fill=g(0.18 * glow_all))
    wx = keyed(t, [(46.5, 200), (52.2, 660)])
    walking = 46.5 < t < 52.2
    bob = abs(math.sin(t * 6)) * 12 if walking else 0
    fv = 1 - P(t, 52.4, 0.8)
    if fv > 0: figure(d, wx, GY - bob, 0.7, fv)
    ground(d)

SCENES = [(a, b, p, globals()[fn.__name__]) for a, b, p, fn in SCENES]

# camera per scene: returns (scale, tx, ty, rot_deg)
def cam(i, t):
    T0, T1 = SCENES[i][0], SCENES[i][1]
    lt = t - T0
    settle = 1 + 0.14 * (1 - ease(lt / 0.9))          # punch-in settle on arrival
    push = 1 + 0.06 * cl(lt / (T1 - T0))
    s = settle * push
    tx = 14 * math.sin(t * 0.7 + i); ty = 10 * math.sin(t * 0.5 + i * 2)
    rot = 0.7 * math.sin(t * 0.35 + i)
    name = SCENES[i][3].__name__
    if name == "sc_tower":
        ty += 140 * cl(lt / (T1 - T0)) - 40
    if name == "sc_curve":
        prog = keyed(t, [(26.9, 0.0), (29.2, 0.45), (30.6, 0.62), (35.8, 1.0)])
        px = 150 + prog * 780; py = GY - 6 - curve_y(prog) * (GY - 760)
        s *= 1 + 0.12 * prog
        tx -= (px - W / 2) * 0.35 * prog; ty -= (py - 900) * 0.3 * prog
    if name == "sc_stayed":
        s *= 1 + 0.12 * cl(lt / (T1 - T0))
    return s, tx, ty, rot

def apply_cam(img, s, tx, ty, rot):
    th = math.radians(rot); c, sn = math.cos(th), math.sin(th)
    a, b, dd, e = c / s, sn / s, -sn / s, c / s
    Cx, Cy = W / 2, H / 2
    cc = Cx - a * (Cx + tx) - b * (Cy + ty)
    ff = Cy - dd * (Cx + tx) - e * (Cy + ty)
    return img.transform((W, H), Image.AFFINE, (a, b, cc, dd, e, ff), resample=Image.BILINEAR)

def render_raw(i, t):
    CUR_T[0] = t
    T0, T1, ptxt, fn = SCENES[i]
    im = Image.new("L", (W, H), 0); soft = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(im)
    ko = Image.new("L", (W, H), 0); KO[0] = ImageDraw.Draw(ko)
    fn(d, soft, t, T0)
    pill(d, ptxt, P(t, T0 + 0.15, 0.45))
    lum = glowify(im)
    sm = soft.resize((W // 4, H // 4), Image.BILINEAR).filter(ImageFilter.GaussianBlur(10)).resize((W, H), Image.BILINEAR)
    lum = lum + np.asarray(sm, np.float32) / 255
    kom = np.asarray(ko, np.float32) / 255
    lum = np.minimum(lum, 1) * (1 - kom * 0.97)
    return Image.fromarray((np.clip(lum, 0, 1) * 255).astype(np.uint8))

def render_scene(i, t, extra=(1, 0, 0, 0)):
    s, tx, ty, rot = cam(i, t)
    es, etx, ety, erot = extra
    img = apply_cam(render_raw(i, t), s * es, tx + etx, ty + ety, rot + erot)
    return np.asarray(img, np.float32) / 255

def shifted2(a, k, axis):
    if k == 0: return a
    o = np.zeros_like(a)
    if axis == 0:
        if k > 0: o[k:] = a[:-k]
        else: o[:k] = a[-k:]
    else:
        if k > 0: o[:, k:] = a[:, :-k]
        else: o[:, :k] = a[:, -k:]
    return o

def mblur(arr, r, axis):
    r = int(r)
    if r < 2: return arr
    n = 7; acc = np.zeros_like(arr)
    for k in range(n):
        acc += shifted2(arr, int(-r + 2 * r * k / (n - 1)), axis)
    return acc / n

TR_TYPES = ["slide", "zoom", "whip", "slide", "zoom", "whip", "slide", "zoom"]
TD = 0.6
def scene_frame(t):
    for j in range(1, len(SCENES)):
        b = SCENES[j][0]
        if b - TD / 2 <= t < b + TD / 2:
            u = (t - (b - TD / 2)) / TD
            k = ein(u)
            speed = math.sin(u * math.pi)  # 0..1..0
            typ = TR_TYPES[(j - 1) % len(TR_TYPES)]
            if typ == "slide":
                A = render_scene(j - 1, t, (1, -W * k, 0, -3 * k))
                B = render_scene(j, t, (1, W * (1 - k), 0, 3 * (1 - k)))
                out = mblur(np.maximum(A, B), 70 * speed, 1)
            elif typ == "whip":
                A = render_scene(j - 1, t, (1, 0, -H * k, 0))
                B = render_scene(j, t, (1, 0, H * (1 - k), 0))
                out = mblur(np.maximum(A, B), 90 * speed, 0)
            else:
                A = render_scene(j - 1, t, (1 + 2.2 * k * k, 0, 0, 6 * k))
                B = render_scene(j, t, (0.55 + 0.45 * ease(u), 0, 0, -6 * (1 - k)))
                out = A * (1 - k) + B * k
            return np.clip(out + 0.18 * speed * out, 0, 1)  # bloom flash mid-transition
    for i, (T0, T1, _, _) in enumerate(SCENES):
        if T0 <= t < T1 or i == len(SCENES) - 1:
            return render_scene(i, t)

def caption_layer(t):
    for a, b, s in CAP:
        if a - 0.05 <= t < b:
            vout = 1 - P(t, b - 0.12, 0.12)
            im = Image.new("L", (W, H), 0); d = ImageDraw.Draw(im)
            size = 70; f = F(size)
            while d.textlength(s, font=f) > 880: size -= 3; f = F(size)
            words = s.split(" ")
            spw = d.textlength(" ", font=f)
            wl = [d.textlength(w, font=f) for w in words]
            x = W / 2 - (sum(wl) + spw * (len(words) - 1)) / 2
            tot = sum(len(w) for w in words) + 1; cum = 0
            cy = 1440 + size / 2
            for w, L in zip(words, wl):
                ta = a - 0.05 + (b - a) * 0.8 * cum / tot
                k = cl((t - ta) / 0.2)
                cum += len(w) + 1
                if k > 0:
                    sc = eback(k, 2.4)
                    fs = max(6, int(size * sc)); ff = F(fs)
                    tw = d.textlength(w, font=ff)
                    d.text((x + L / 2 - tw / 2, cy - fs / 2 - (1 - k) * 20), w, font=ff, fill=g(min(1, k * 2) * vout))
                x += L + spw
            return glowify(im, 0.4, 0.3)
    return None

_rngp = np.random.default_rng(11)
PARTS = [(_rngp.uniform(0, W), _rngp.uniform(0, H), _rngp.uniform(15, 60), _rngp.uniform(1.5, 4), _rngp.uniform(0.15, 0.5)) for _ in range(45)]
def particles(t):
    im = Image.new("L", (W, H), 0); d = ImageDraw.Draw(im)
    for x0, y0, sp, r, v in PARTS:
        y = (y0 - t * sp) % H; x = x0 + 20 * math.sin(t * 0.5 + y0)
        d.ellipse((x - r, y - r, x + r, y + r), fill=g(v))
    return np.asarray(im.filter(ImageFilter.GaussianBlur(1.5)), np.float32) / 255

def frame(fi):
    t = fi / FPS
    S = statics()
    sc = scene_frame(t)
    st = np.roll(S["st"], int(-t * 8) % H, axis=0)
    out = np.maximum(S["bg"] + st * (0.25 + 0.15 * math.sin(t * 1.7)), sc)
    out = np.maximum(out, particles(t))
    cap = caption_layer(t)
    if cap is not None: out = np.maximum(out, cap)
    fade = 1 - P(t, 54.4, 1.6)
    out = out * S["vig"] * fade + S["grains"][fi % 6]
    return (np.clip(out, 0, 1) * 255).astype(np.uint8)


if __name__ == "__main__":
    if sys.argv[1] == "preview":
        ts = [float(x) for x in sys.argv[2:]]
        ims = [Image.fromarray(frame(int(t * FPS))).resize((360, 640)) for t in ts]
        sheet = Image.new("L", (360 * len(ims), 640))
        for i, im in enumerate(ims): sheet.paste(im, (i * 360, 0))
        sheet.save("preview.png")
    else:
        N = int(TOTAL * FPS)
        K = 12
        jobs = [(i, i * N // K, (i + 1) * N // K) for i in range(K)]
        with Pool(2) as pool:
            for ci in pool.imap_unordered(render_chunk, jobs): print("chunk", ci, flush=True)
