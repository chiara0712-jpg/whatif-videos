import sys, os, math, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.pop("SEG_FILE", None)
import build3 as b3
import build2 as b2
from build2 import *
from build3 import bubble, eback, ebounce
from multiprocessing import Pool

LINES = ["Rich people have a 9 PM rule.", "And it's not what you think.", "Most people end their day like this.",
 "Phone. Food. Scroll.", "Sleep at 2 AM.", "Wake up tired.", "Repeat.", "The rich do the opposite.",
 "At 9, the phone goes in a drawer.", "Ten minutes to plan tomorrow.", "Thirty minutes to learn.", "Then lights out.",
 "Sounds boring?", "That's the point.", "One night changes nothing.", "But three hundred nights...", "changes everything.",
 "Better sleep.", "Sharper mind.", "Bigger money.", "Start tonight.", "Drawer. Plan. Learn. Sleep.",
 "And when someone asks your secret...", "tell them about the 9 PM rule."]
TTS = [l.replace("9 PM", "nine p.m.").replace("2 AM", "two a.m.").replace("At 9,", "At nine,") for l in LINES]
STARTS = {0: "clock", 2: "average", 7: "drawer", 9: "plan", 10: "learn", 11: "lights", 12: "boring", 14: "grid",
          17: "rich", 20: "steps", 22: "secret"}
HL = {"9", "PM", "RULE.", "NOT", "PHONE.", "FOOD.", "SCROLL.", "2", "AM.", "TIRED.", "REPEAT.", "OPPOSITE.", "DRAWER.",
      "TEN", "PLAN", "THIRTY", "LEARN.", "OUT.", "BORING?", "POINT.", "NOTHING.", "THREE", "HUNDRED", "EVERYTHING.",
      "SLEEP.", "MIND.", "MONEY.", "TONIGHT.", "SECRET...", "9,", "PLAN."}

if __name__ == "__main__" and sys.argv[1] == "lines":
    json.dump({"lines": TTS, "starts": sorted(STARTS)}, open("lines.json", "w")); sys.exit()

SEG = [tuple(x) for x in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "seg5.json")))]
SEG = [(a, b, LINES[i]) for i, (a, b, _) in enumerate(SEG)]
TOTAL = round(SEG[-1][1] + 1.0, 2)
b3.SEG = SEG; b3.TOTAL = TOTAL; b3.HL = HL; b3.CAP = b3.mkcap()
S, E = b3.S, b3.E
def frac(i, f): return S(i) + (E(i) - S(i)) * f

PK = []
def big_text(d, text, caption, v, y=520, size=112):
    t = b2.CUR_T[0]
    pk = max([math.exp(-(t - k) * 7) for k in PK if t >= k] + [0])
    sc = 1 + 0.18 * pk
    f = F(int(size * sc)); tw = d.textlength(text, font=f)
    while tw > 900: size -= 6; f = F(int(size * sc)); tw = d.textlength(text, font=f)
    d.text((W / 2 - tw / 2, y - (size * sc - size) / 2), text, font=f, fill=g(v))
    if caption: label(d, W / 2, y - 46, caption, v * 0.7, 26, 9)

def rich_fig(d, cx, base, s, v, arms=None):
    figure(d, cx, base, s, v, arms)
    if v <= 0.05: return
    kd = b2.KO[0]; k = g(min(1, v * 1.2))
    kd.polygon([(cx - 12 * s, base - 168 * s), (cx + 12 * s, base - 168 * s), (cx + 6 * s, base - 150 * s), (cx - 6 * s, base - 150 * s)], fill=k)
    kd.polygon([(cx - 6 * s, base - 150 * s), (cx + 6 * s, base - 150 * s), (cx + 16 * s, base - 70 * s), (cx, base - 52 * s), (cx - 16 * s, base - 70 * s)], fill=k)
    kd.line((cx - 40 * s, base - 165 * s, cx - 14 * s, base - 120 * s), fill=k, width=max(2, int(5 * s)))
    kd.line((cx + 40 * s, base - 165 * s, cx + 14 * s, base - 120 * s), fill=k, width=max(2, int(5 * s)))

def car(d, cx, base, s, v):
    pts = [(-200, -20), (-190, -60), (-90, -75), (-40, -118), (70, -118), (130, -78), (200, -64), (210, -20)]
    d.line([(cx + x * s, base + y * s) for x, y in pts] + [(cx - 200 * s, base - 20 * s)], fill=g(v), width=max(2, int(5 * s)), joint="curve")
    d.line((cx - 30 * s, base - 112 * s, cx - 10 * s, base - 78 * s, cx + 110 * s, base - 78 * s), fill=g(v * 0.7), width=max(2, int(4 * s)))
    for wx in (-120, 130):
        d.ellipse((cx + (wx - 36) * s, base - 56 * s, cx + (wx + 36) * s, base + 16 * s), outline=g(v), width=max(2, int(6 * s)), fill=0)
        d.ellipse((cx + (wx - 12) * s, base - 32 * s, cx + (wx + 12) * s, base - 8 * s), fill=g(v))

def clock_face(d, cx, cy, r, v, hour_ang, min_ang, w=6):
    d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=g(v), width=w)
    for i in range(12):
        a = i * math.pi / 6; r1 = r * (0.82 if i % 3 else 0.74)
        d.line((cx + r1 * math.cos(a), cy + r1 * math.sin(a), cx + r * 0.92 * math.cos(a), cy + r * 0.92 * math.sin(a)), fill=g(v), width=max(2, w - 1))
    d.line((cx, cy, cx + r * 0.5 * math.cos(hour_ang), cy + r * 0.5 * math.sin(hour_ang)), fill=g(v), width=w + 6)
    d.line((cx, cy, cx + r * 0.78 * math.cos(min_ang), cy + r * 0.78 * math.sin(min_ang)), fill=g(v), width=w + 2)
    d.ellipse((cx - w * 2, cy - w * 2, cx + w * 2, cy + w * 2), fill=g(v))

# ---------------- scenes ----------------
def sc_clock(d, soft, t, T0):
    a = P(t, T0, 0.3)
    settle = E(0) - 0.35
    if t < settle:
        k = cl((t - T0) / (settle - T0))
        spin = (1 - ease(k)) * 6 * 2 * math.pi
    else:
        spin = 0
    mn = -math.pi / 2 + spin * 1.0; hr = math.pi + spin / 12
    wob = math.sin((t - S(1)) * 14) * 0.06 * (1 - P(t, S(1) + 0.8, 0.4)) if t > S(1) else 0
    clock_face(d, 540, 930, 240, a, hr + wob, mn + wob)
    ImageDraw.Draw(soft).ellipse((540 - 300, 930 - 300, 840, 1230), fill=g(0.25 * a))
    if t > settle: big_text(d, "9:00 PM", "THE RULE", 1)
    for i, (x, y) in enumerate([(230, 760), (860, 820), (250, 1120), (830, 1140)]):
        k = cl((t - (S(1) + 0.15 * i)) / 0.3)
        if k > 0: label(d, x, y - 30 * math.sin(t * 5 + i) , "?", k, int(60 * eback(k, 2.4)))

def couch_person(d, soft, t, v, a):
    d.rounded_rectangle((330, 1080, 750, 1180), 30, outline=g(0.7 * a), width=5)
    d.rounded_rectangle((300, 1120, 360, GY), 20, outline=g(0.7 * a), width=5)
    d.rounded_rectangle((720, 1120, 780, GY), 20, outline=g(0.7 * a), width=5)
    cx, base = 540, 1190
    d.ellipse((cx - 32, base - 235, cx + 32, base - 171), fill=g(v * a))
    d.rounded_rectangle((cx - 58, base - 160, cx + 58, base), 56, fill=g(v * a))
    px, py = cx + 70, base - 150
    d.rounded_rectangle((px - 18, py - 30, px + 18, py + 30), 6, fill=g(a))
    ImageDraw.Draw(soft).ellipse((px - 110, py - 110, px + 110, py + 110), fill=g(0.3 * a * (0.8 + 0.2 * math.sin(t * 9))))

def mini_icon(d, cx, cy, kind, k):
    if k <= 0: return
    sc = eback(k, 2.4); r = 70 * sc
    d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=g(k), width=4)
    if kind == "phone":
        d.rounded_rectangle((cx - 22 * sc, cy - 38 * sc, cx + 22 * sc, cy + 38 * sc), int(6 * sc), outline=g(k), width=4)
    elif kind == "food":
        d.chord((cx - 40 * sc, cy - 36 * sc, cx + 40 * sc, cy + 10 * sc), 180, 360, fill=g(k))
        d.rectangle((cx - 42 * sc, cy - 4 * sc, cx + 42 * sc, cy + 6 * sc), fill=g(k * 0.6))
        d.rounded_rectangle((cx - 40 * sc, cy + 12 * sc, cx + 40 * sc, cy + 30 * sc), int(8 * sc), fill=g(k))
    else:
        for j in range(3):
            y = cy - 30 * sc + j * 26 * sc - ((b2.CUR_T[0] * 60) % 26) * sc
            d.line((cx - 30 * sc, y, cx + 30 * sc, y), fill=g(k), width=5)

def sc_average(d, soft, t, T0):
    a = P(t, T0, 0.4)
    tired = P(t, S(5), 0.4)
    couch_person(d, soft, t, 1 - 0.5 * tired, a)
    label(d, 540, GY + 28, "MOST PEOPLE", 0.6 * a, 22)
    if t < S(3) - 0.1: big_text(d, "11:00 PM", "AVERAGE NIGHT", a)
    elif t < S(4) - 0.1:
        for i, kind in enumerate(["phone", "food", "scroll"]):
            mini_icon(d, 260 + i * 280, 560, kind, cl((t - frac(3, i / 3) + 0.05) / 0.25))
    elif t < S(5) - 0.1: big_text(d, "2:00 AM", "LIGHTS OFF", 1); moon(d, 860, 760, 34, 0.9)
    elif t < S(6) - 0.1:
        big_text(d, "TIRED", "7:00 AM", 1)
        for j in range(2):
            ph = (t * 0.9 + j * 0.5) % 1
            label(d, 640 + ph * 50, 940 - ph * 130, "Z", 0.6 * math.sin(ph * math.pi), 28 + int(ph * 20))
    else:
        big_text(d, "x 365", "REPEAT", 1)
        cx, cy, r = 540, 1060, 280; rot = (t - S(6)) * 5
        for j in range(2):
            st = rot + j * math.pi
            pts = [(cx + r * math.cos(st + q * 0.06), cy + r * 0.62 * math.sin(st + q * 0.06)) for q in range(36)]
            d.line(pts, fill=g(0.9), width=6)
            ex, ey = pts[-1]; an = st + 35 * 0.06 + math.pi / 2
            d.polygon([(ex + 22 * math.cos(an), ey + 14 * math.sin(an)), (ex - 16 * math.cos(an - 1.2), ey - 12 * math.sin(an - 1.2)), (ex - 16 * math.cos(an + 1.2), ey - 12 * math.sin(an + 1.2))], fill=g(0.9))
    ground(d)

def sc_drawer(d, soft, t, T0):
    a = P(t, T0, 0.3)
    ImageDraw.Draw(soft).polygon([(250, 640), (330, 640), (460, GY), (120, GY)], fill=g(0.35 * a))
    rich_fig(d, 290, GY, 0.9, a)
    label(d, 290, GY + 28, "THE RICH", 0.8 * a, 22)
    big_text(d, "9:00 PM", "PHONE AWAY", a)
    # desk + drawer
    d.line((580, 1040, 960, 1040), fill=g(a), width=6)
    d.line((600, 1040, 600, GY), fill=g(0.8 * a), width=4); d.line((940, 1040, 940, GY), fill=g(0.8 * a), width=4)
    open_ = P(t, S(8), 0.3) * (1 - P(t, E(8) - 0.25, 0.15))
    ox = -170 * open_
    d.rectangle((630 + ox, 1070, 910 + ox, 1160), outline=g(a), width=5, fill=0)
    d.rounded_rectangle((740 + ox, 1105, 800 + ox, 1120), 6, fill=g(a))
    # phone path: from hand to drawer
    k = cl((t - (S(8) + 0.25)) / max(0.3, (E(8) - 0.35) - (S(8) + 0.25)))
    if k < 1:
        px = 360 + (700 - 360) * k; py = 1040 - 200 * math.sin(k * math.pi) - (1040 - 1090) * k + (-70 if k == 0 else 0)
        if t < S(8) + 0.25: px, py = 370, 1080
        ang = k * 3
        w, h = 24, 42; c, s_ = math.cos(ang), math.sin(ang)
        d.polygon([(px + x * c - y * s_, py + x * s_ + y * c) for x, y in [(-w, -h), (w, -h), (w, h), (-w, h)]], fill=g(a))
        ImageDraw.Draw(soft).ellipse((px - 80, py - 80, px + 80, py + 80), fill=g(0.3 * a))
    if t > E(8) - 0.1:
        kk = 1 - P(t, E(8) + 0.4, 0.3)
        label(d, 770, 960, "CLICK", kk, int(44 * eback(cl((t - E(8) + 0.1) / 0.2), 2.4)))
    ground(d)

def sc_plan(d, soft, t, T0):
    a = P(t, T0, 0.3)
    rich_fig(d, 210, GY, 0.75, a)
    big_text(d, "10 MIN", "PLAN TOMORROW", a)
    x0, y0, x1, y1 = 380, 700, 900, 1200
    d.rounded_rectangle((x0, y0, x1, y1), 20, outline=g(a), width=5)
    label(d, (x0 + x1) / 2, y0 + 30, "TOMORROW", 0.85 * a, 28)
    for i in range(4):
        y = y0 + 120 + i * 90
        d.rectangle((x0 + 40, y, x0 + 90, y + 50), outline=g(a), width=4)
        k = cl((t - (T0 + 0.35 + i * 0.35)) / 0.2)
        d.line((x0 + 120, y + 25, x0 + 120 + (x1 - x0 - 170) * cl(k * 2), y + 25), fill=g(0.6 * a), width=8)
        if k > 0.5:
            kk = cl((k - 0.5) * 2)
            d.line([(x0 + 48, y + 26), (x0 + 62, y + 42), (x0 + 48 + 50 * kk, y + 4 + 20 * (1 - kk))], fill=g(a), width=7)
    ground(d)

def sc_learn(d, soft, t, T0):
    a = P(t, T0, 0.3)
    rich_fig(d, 210, GY, 0.75, a)
    big_text(d, "30 MIN", "LEARN SOMETHING", a)
    cx, cy = 620, 980
    d.polygon([(cx, cy - 140), (cx - 300, cy - 170), (cx - 300, cy + 120), (cx, cy + 150)], outline=g(a), width=5)
    d.polygon([(cx, cy - 140), (cx + 300, cy - 170), (cx + 300, cy + 120), (cx, cy + 150)], outline=g(a), width=5)
    for i in range(5):
        y = cy - 100 + i * 45
        d.line((cx - 260, y - 10, cx - 40, y), fill=g(0.5 * a), width=6)
        d.line((cx + 40, y, cx + 260, y - 10), fill=g(0.5 * a), width=6)
    fl = (t * 2.5) % 1
    px = cx + 300 * math.cos(fl * math.pi)
    d.polygon([(cx, cy - 140), (px, cy - 170 + 30 * math.sin(fl * math.pi)), (px, cy + 120 - 20 * math.sin(fl * math.pi)), (cx, cy + 150)], outline=g(a), width=4, fill=0)
    ImageDraw.Draw(soft).ellipse((cx - 330, cy - 260, cx + 330, cy + 220), fill=g(0.22 * a))
    for j in range(5):  # sparkles = knowledge
        ph = (t * 1.2 + j / 5) % 1
        sx = cx - 200 + j * 100; sy = cy - 190 - ph * 160
        d.ellipse((sx - 5, sy - 5, sx + 5, sy + 5), fill=g(0.8 * math.sin(ph * math.pi)))

def sc_lights(d, soft, t, T0):
    a = P(t, T0, 0.3)
    off = P(t, frac(11, 0.55), 0.15)
    dim = 1 - 0.55 * off
    d.rectangle((130, 760, 330, 960), outline=g(0.8 * a * dim), width=4)
    moon(d, 280, 810, 26, (0.5 + 0.5 * off) * a)
    # bed
    d.rounded_rectangle((380, 1120, 900, 1190), 20, outline=g(a * dim), width=5)
    d.line((390, 1190, 390, GY), fill=g(a * dim), width=5); d.line((890, 1190, 890, GY), fill=g(a * dim), width=5)
    d.rounded_rectangle((390, 1040, 420, 1190), 10, outline=g(a * dim), width=5)
    d.ellipse((440, 1062, 500, 1122), fill=g(a * dim))
    d.rounded_rectangle((500, 1080, 880, 1125), 22, fill=g(0.8 * a * dim))
    # lamp
    lx = 960
    d.line((lx, GY, lx, 980), fill=g(0.8 * a * dim), width=4)
    d.polygon([(lx - 40, 980), (lx + 40, 980), (lx + 25, 930), (lx - 25, 930)], fill=g(a * (1 - 0.7 * off)))
    if off < 1: ImageDraw.Draw(soft).polygon([(lx - 40, 980), (lx + 40, 980), (lx + 150, GY), (lx - 150, GY)], fill=g(0.35 * (1 - off)))
    big_text(d, "10:30 PM", "LIGHTS OUT", a * (1 - 0.3 * off))
    if off > 0:
        for j in range(3):
            ph = (t * 0.9 + j / 3) % 1
            label(d, 560 + ph * 60, 1020 - ph * 160, "Z", off * 0.7 * math.sin(ph * math.pi), 26 + int(ph * 22))
    ground(d, v=0.5 * dim)

def sc_boring(d, soft, t, T0):
    a = P(t, T0, 0.3)
    hot = P(t, S(13), 0.25)
    ImageDraw.Draw(soft).polygon([(500, 640), (580, 640), (720, GY), (360, GY)], fill=g((0.3 + 0.4 * hot) * a))
    rich_fig(d, 540, GY, 0.95, a)
    label(d, 540, GY + 28, "YOU", 0.85 * a)
    crowd = [(150, "BORING"), (330, "LAME"), (760, "NERD"), (940, "BORING")]
    for i, (x, txt) in enumerate(crowd):
        fa = (0.4 - 0.25 * hot) * a
        figure(d, x, GY, 0.55, fa)
        k = cl((t - (T0 + 0.1 + i * 0.18)) / 0.25) * (1 - hot)
        bubble(d, x + (40 if i < 2 else -40), GY - 260 - (i % 2) * 90, txt, k)
    if hot > 0: big_text(d, "THE POINT", "", hot, y=560)
    ground(d)

def sc_grid(d, soft, t, T0):
    a = P(t, T0, 0.3)
    cols, rows = 20, 15; x0, y0, dx, dy = 150, 720, 41, 34
    n = 1 if t < S(15) else int(keyed(t, [(S(15), 1), (E(15) + 0.1, 300)]))
    glow_all = P(t, S(16), 0.3)
    for i in range(n):
        r, c = divmod(i, cols)
        x = x0 + c * dx; y = y0 + r * dy
        rr = 7 + 4 * glow_all if i else 12
        d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=g(a * (0.65 + 0.35 * glow_all)))
    if n == 1: ImageDraw.Draw(soft).ellipse((x0 - 60, y0 - 60, x0 + 60, y0 + 60), fill=g(0.4 * a))
    if glow_all > 0:
        ImageDraw.Draw(soft).rectangle((x0 - 40, y0 - 40, x0 + 19 * dx + 40, y0 + 14 * dy + 40), fill=g(0.25 * glow_all))
        pts = [(x0 + p / 60 * 19 * dx, y0 + 14 * dy - b2.curve_y(p / 60) * 14 * dy) for p in range(int(61 * glow_all))]
        if len(pts) > 1: d.line(pts, fill=255, width=9, joint="curve")
    big_text(d, "%d NIGHT%s" % (n, "" if n == 1 else "S"), "ONE AT A TIME", a)

def icon_circle(d, soft, cx, cy, k, kind, name):
    if k <= 0: return
    sc = eback(k, 2.4); r = 110 * sc
    d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=g(k), width=5)
    ImageDraw.Draw(soft).ellipse((cx - 150, cy - 150, cx + 150, cy + 150), fill=g(0.25 * k))
    if kind == "sleep":
        moon(d, cx, cy - 5 * sc, 48 * sc, k)
        label(d, cx + 40 * sc, cy - 70 * sc, "Z", k, max(6, int(30 * sc)))
    else:
        d.ellipse((cx - 42 * sc, cy - 62 * sc, cx + 42 * sc, cy + 22 * sc), outline=g(k), width=5)
        d.rectangle((cx - 20 * sc, cy + 24 * sc, cx + 20 * sc, cy + 52 * sc), outline=g(k), width=4)
        for j in range(5):
            an = -math.pi / 2 + (j - 2) * 0.55
            d.line((cx + 58 * sc * math.cos(an), cy - 20 * sc + 58 * sc * math.sin(an), cx + 78 * sc * math.cos(an), cy - 20 * sc + 78 * sc * math.sin(an)), fill=g(k), width=4)
    label(d, cx, cy + 130, name, 0.8 * k, 24)

def sc_rich(d, soft, t, T0):
    icon_circle(d, soft, 270, 830, cl((t - (S(17) - 0.05)) / 0.3), "sleep", "SLEEP")
    icon_circle(d, soft, 810, 830, cl((t - (S(18) - 0.05)) / 0.3), "mind", "MIND")
    k = cl((t - (S(19) - 0.15)) / 0.5)
    if k > 0:
        cx = -300 + 840 * ease(k)
        car(d, cx, GY - 6, 1.0, 1)
        if k < 1:
            for j in range(5):
                y = GY - 30 - j * 22
                d.line((cx - 230 - j * 15, y, cx - 420 - j * 30, y), fill=g(0.6 * (1 - k)), width=4)
        ImageDraw.Draw(soft).ellipse((cx - 300, GY - 200, cx + 300, GY + 60), fill=g(0.2 * k))
        big_text(d, "$%s" % format(int(keyed(t, [(S(19), 0), (E(19) + 0.2, 250000)])), ","), "BIGGER MONEY", 1)
    else:
        big_text(d, "THE PAYOFF", "", P(t, T0, 0.3), size=100)
    ground(d)

def sc_steps(d, soft, t, T0):
    a = P(t, T0, 0.3)
    big_text(d, "9:00 PM", "START TONIGHT", a)
    hr = math.pi; mn = -math.pi / 2
    if t < S(21) - 0.1:
        clock_face(d, 540, 960, 200, a, hr, mn + math.sin(t * 3) * 0.02)
        ImageDraw.Draw(soft).ellipse((290, 710, 790, 1210), fill=g(0.25 * a))
    else:
        for i, name in enumerate(["DRAWER", "PLAN", "LEARN", "SLEEP"]):
            k = cl((t - (frac(21, i / 4) - 0.08)) / 0.25)
            if k <= 0: continue
            sc = eback(k, 2.2); y = 720 + i * 125
            w = 560 * sc; h = 96 * sc
            d.rounded_rectangle((540 - w / 2, y - h / 2, 540 + w / 2, y + h / 2), int(48 * sc), outline=g(k), width=5)
            label(d, 540 - w / 2 + 70 * sc, y - 22 * sc, str(i + 1), k, max(6, int(40 * sc)))
            label(d, 560, y - 20 * sc, name, k, max(6, int(38 * sc)), 6)
            ck = cl((k - 0.4) / 0.6)
            cx0 = 540 + w / 2 - 80 * sc
            d.line([(cx0, y), (cx0 + 16 * sc * ck, y + 18 * sc * ck)], fill=g(k), width=7)
            if ck > 0.5: d.line([(cx0 + 16 * sc, y + 18 * sc), (cx0 + 16 * sc + 34 * sc * (ck - 0.5) * 2, y + 18 * sc - 40 * sc * (ck - 0.5) * 2)], fill=g(k), width=7)
    ground(d)

def sc_secret(d, soft, t, T0):
    a = P(t, T0, 0.3)
    # mansion
    x0, x1, top = 600, 1000, 860
    d.line((x0, GY, x0, top), fill=g(0.7 * a), width=5); d.line((x1, GY, x1, top), fill=g(0.7 * a), width=5)
    d.line((x0 - 30, top + 6, (x0 + x1) / 2, 720, x1 + 30, top + 6), fill=g(0.7 * a), width=5)
    for i, (wx, wy) in enumerate([(640, 900), (760, 900), (880, 900), (640, 1040), (880, 1040)]):
        lit = P(t, T0 + 0.2 + i * 0.12, 0.2)
        d.rectangle((wx, wy, wx + 60, wy + 60), outline=g(0.7 * a), width=4, fill=g(0.8 * lit))
    d.rounded_rectangle((765, 1110, 835, GY), 8, outline=g(0.7 * a), width=4)
    car(d, 760, GY - 4, 0.55, 0.85 * a)
    rich_fig(d, 420, GY, 0.9, a)
    label(d, 420, GY + 28, "YOU", 0.8 * a)
    figure(d, 150, GY, 0.6, 0.4 * a)
    bubble(d, 190, GY - 230, "SECRET?", cl((t - (S(22) + 0.2)) / 0.3))
    k = cl((t - S(23)) / 0.35)
    if k > 0:
        clock_face(d, 420, 830, 90 * eback(k, 2.2), k, math.pi, -math.pi / 2, w=5)
        big_text(d, "9 PM RULE", "SAVE THIS", k)
    ground(d)

SC = {"clock": sc_clock, "average": sc_average, "drawer": sc_drawer, "plan": sc_plan, "learn": sc_learn, "lights": sc_lights,
      "boring": sc_boring, "grid": sc_grid, "rich": sc_rich, "steps": sc_steps, "secret": sc_secret}
PILLS = {"clock": "RICH HABITS", "average": "MOST PEOPLE", "drawer": "THE RICH", "plan": "STEP 1", "learn": "STEP 2",
         "lights": "STEP 3", "boring": "BORING?", "grid": "COMPOUND", "rich": "THE PAYOFF", "steps": "SAVE THIS", "secret": "THE SECRET"}
keys = sorted(STARTS); SCENES = []
for j, k in enumerate(keys):
    a = 0.0 if j == 0 else S(k) - 0.22
    b = (S(keys[j + 1]) - 0.22) if j + 1 < len(keys) else TOTAL
    SCENES.append((a, b, PILLS[STARTS[k]], SC[STARTS[k]]))

PK[:] = [E(0) - 0.35, S(4), S(9) + 0.1, S(10) + 0.1, E(15), S(16), E(19), S(23)]
SHAKE = [E(0) - 0.35, S(3), S(6), S(7), E(8) - 0.1, frac(11, 0.55), S(13), S(16), S(19) + 0.3, S(23)]
def cam(i, t):
    T0, T1 = SCENES[i][0], SCENES[i][1]
    lt = t - T0
    s = (1 + 0.16 * (1 - ease(lt / 0.5))) * (1 + 0.08 * cl(lt / (T1 - T0)))
    tx = 16 * math.sin(t * 0.9 + i); ty = 12 * math.sin(t * 0.7 + i * 2); rot = 0.9 * math.sin(t * 0.5 + i)
    for k in SHAKE:
        dt = t - k
        if 0 <= dt < 0.5:
            amp = 24 * math.exp(-dt * 8)
            tx += amp * math.sin(dt * 70); ty += amp * math.cos(dt * 55); rot += amp * 0.05 * math.sin(dt * 60)
            s *= 1 + 0.045 * math.exp(-dt * 10)
    return s, tx, ty, rot

b2.SCENES = SCENES; b2.cam = cam; b2.TD = 0.45
b2.TR_TYPES = ["whip", "zoom", "slide", "slide", "zoom", "whip", "zoom", "slide", "whip", "zoom"]
b2.PUNCH_KEYS = []

if __name__ == "__main__":
    pass
    if sys.argv[1] == "preview":
        ts = [float(x) for x in sys.argv[2:]]
        ims = [Image.fromarray(b3.frame(int(t * FPS))).resize((270, 480)) for t in ts]
        sh = Image.new("L", (270 * len(ims), 480))
        for i, im in enumerate(ims): sh.paste(im, (i * 270, 0))
        sh.save("preview.png")
    else:
        N = int(TOTAL * FPS); K = 12
        jobs = [(i, i * N // K, (i + 1) * N // K) for i in range(K)]
        with Pool(2) as pool:
            for _ in pool.imap_unordered(b3.render_chunk, jobs): pass
