import sys, os, math, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build2 as b2
from build2 import *  # helpers
from multiprocessing import Pool

# ---------------- script & timing ----------------
LINES = ["Stop scrolling.", "This one's for you.", "Nobody sees the hours you put in.",
 "Day one.", "Nineteen dollars.", "Day ninety.", "Still almost nothing.",
 "And that's exactly where most people quit.", "Because the first brick never looks like a house.",
 "But you keep stacking.", "Alone.", "At night.", "While everyone sleeps.",
 "Then one day...", "the curve bends.", "Twelve thousand.", "Eighty thousand.", "Four hundred thousand.",
 "Not luck.", "You just didn't stop.", "They'll call it overnight success.", "You'll know it took a thousand nights.",
 "So keep building.", "Brick by brick.", "Day by day.", "Until the life you're building...", "builds you back.",
 "Follow for part two."]
SCENE_STARTS = {0: "phone", 2: "desk1", 3: "desk2", 5: "quit", 8: "brick", 9: "tower", 13: "curve",
                18: "stayed", 20: "lucky", 21: "nights", 22: "home", 27: "follow"}
SEG = []; t = 0.4
for i, ln in enumerate(LINES):
    if i in SCENE_STARTS and i > 0: t += 0.2
    n = len(ln.split())
    dur = max(0.6, 0.34 * n + 0.22)
    SEG.append((t, t + dur, ln)); t += dur + 0.32
TOTAL = round(t + 1.6, 2)
if os.environ.get("SEG_FILE"):
    import json
    SEG = [tuple(x) for x in json.load(open(os.environ["SEG_FILE"]))]
    TOTAL = round(SEG[-1][1] + 1.7, 2)
def S(i): return SEG[i][0]
def E(i): return SEG[i][1]

HL = {"SCROLLING.", "YOU.", "NOBODY", "NINETEEN", "NINETY.", "QUIT.", "HOUSE.", "ALONE.", "NIGHT.", "CURVE",
      "TWELVE", "EIGHTY", "HUNDRED", "LUCK.", "STOP.", "OVERNIGHT", "THOUSAND", "BUILDING.", "BACK.", "FOLLOW", "TWO."}

def mkcap():
    out = []
    for a, b, txt in SEG:
        w = txt.upper().split()
        groups = [w[i:i + 3] for i in range(0, len(w), 3)]
        if len(groups) > 1 and len(groups[-1]) == 1: last = groups.pop(); groups[-1] += last
        tot = sum(len(" ".join(gp)) for gp in groups); x = a
        for gp in groups:
            dd = (b - a) * len(" ".join(gp)) / tot
            out.append([x, x + dd, " ".join(gp)]); x += dd
    for i in range(len(out) - 1): out[i][1] = min(out[i + 1][0], out[i][1] + 0.3)
    return out
CAP = mkcap()

# ---------------- scenes ----------------
def paste_clip(d, img, box):
    d._image.paste(img, box[:2], None)

def sc_phone(d, soft, t, T0):
    a = P(t, T0, 0.4)
    px0, py0, px1, py1 = 350, 560, 730, 1330
    stop = E(0) + 0.1
    pos = keyed(t, [(T0, 0), (stop, 3200)])
    clip = Image.new("L", (px1 - px0 - 24, py1 - py0 - 60), 0); cd = ImageDraw.Draw(clip)
    for k in range(-1, 20):
        y = 20 + k * 230 - (pos % 230) - 230 * int(pos // 230) + 230 * int(pos // 230)
        y = 20 + k * 230 - (pos % 230)
        if -230 < y < clip.size[1]:
            cd.rounded_rectangle((14, y, clip.size[0] - 14, y + 200), 18, outline=g(0.55 * a), width=3)
            cd.ellipse((34, y + 20, 74, y + 60), fill=g(0.5 * a))
            cd.line((90, y + 32, 230, y + 32), fill=g(0.45 * a), width=8)
            cd.line((34, y + 100, clip.size[0] - 40, y + 100), fill=g(0.3 * a), width=8)
            cd.line((34, y + 130, clip.size[0] - 90, y + 130), fill=g(0.3 * a), width=8)
    # motion blur on fast scroll
    spd = abs(keyed(t + 0.03, [(T0, 0), (stop, 3200)]) - pos)
    if spd > 20:
        clip = clip.filter(ImageFilter.BoxBlur(0)).resize((clip.size[0], max(1, clip.size[1] // 3))).resize(clip.size)
    paste_clip(d, clip, (px0 + 12, py0 + 40))
    d.rounded_rectangle((px0, py0, px1, py1), 46, outline=g(a), width=6)
    d.rounded_rectangle((490, py0 + 14, 590, py0 + 30), 8, fill=g(a))
    # thumb swiping
    if t < stop:
        ph = (t * 2.6) % 1
        ty = 1260 - ph * 330
        d.ellipse((610 - 40, ty - 40, 610 + 40, ty + 40), fill=g(0.85 * a * math.sin(ph * math.pi)))
    # "for you" card pops
    k = cl((t - S(1) + 0.1) / 0.35)
    if k > 0:
        sc = eback(k, 2.2); cx, cy = 540, 945
        w, h = 330 * sc, 230 * sc
        d.rounded_rectangle((cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), int(22 * sc), fill=g(k))
        figure_ko(cx - 80 * sc, cy + 70 * sc, 0.45 * sc)
        label(d, cx + 55 * sc, cy - 30 * sc, "FOR", 0, max(6, int(40 * sc)), 4, ko=True)
        label(d, cx + 55 * sc, cy + 15 * sc, "YOU", 0, max(6, int(40 * sc)), 4, ko=True)
        ImageDraw.Draw(soft).rounded_rectangle((cx - w / 2 - 40, cy - h / 2 - 40, cx + w / 2 + 40, cy + h / 2 + 40), 40, fill=g(0.4 * k))

def figure_ko(cx, base, s):
    figure(b2.KO[0], cx, base, s, 1)

def sc_desk1(d, soft, t, T0):
    desk_scene(d, soft, t, P(t, T0, 0.6))
    label(d, 470, GY + 28, "YOU", P(t, T0 + 0.4) * 0.8)
    for k in range(6):
        ph = ((t * 0.9 + k / 6) % 1)
        label(d, 640 + 50 * math.sin(k * 2 + t * 2), 980 - ph * 260, ["+1H", "0$", "+1H", "+1H", "0$", "+1H"][k],
              0.7 * math.sin(ph * math.pi) * P(t, T0 + 0.3), 24)
    # clock spinning fast
    cx, cy, r = 760, 820, 46
    d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=g(0.8), width=4)
    an = t * 6
    d.line((cx, cy, cx + 34 * math.cos(an), cy + 34 * math.sin(an)), fill=g(0.9), width=4)
    d.line((cx, cy, cx + 22 * math.cos(an / 12), cy + 22 * math.sin(an / 12)), fill=g(0.9), width=5)

def sc_desk2(d, soft, t, T0):
    desk_scene(d, soft, t, 1)
    label(d, 470, GY + 28, "YOU", 0.8)
    calendar_pop(d, t, T0, "1")
    counter(d, keyed(t, [(S(4), 0), (E(4), 19)]), "EARNED", P(t, S(4) - 0.2, 0.3))

def calendar_pop(d, t, T0, num, flip=None):
    a = P(t, T0, 0.4); sc = eback(a)
    if a <= 0: return
    cx, cy = 715, 835
    if flip is not None: num = str(int(flip))
    x = cx - 75 * sc; y = cy - 75 * sc
    d.rounded_rectangle((x, y, x + 150 * sc, y + 150 * sc), int(14 * sc), outline=g(a), width=4)
    d.rectangle((x, y, x + 150 * sc, y + 40 * sc), fill=g(a))
    label(d, cx, y + 8 * sc, "DAY", 0, max(6, int(22 * sc)), 5 * sc, ko=True)
    f = F(max(6, int(56 * sc))); tw = d.textlength(num, font=f)
    d.text((cx - tw / 2, y + 52 * sc), num, font=f, fill=g(a))

def sc_quit(d, soft, t, T0):
    xs = [180, 360, 540, 720, 900]
    q0 = S(7) + 0.5
    for i, x in enumerate(xs):
        main = i == 2
        a = P(t, T0 + 0.08 * i, 0.4)
        rise = (1 - eback(a)) * 120
        if main:
            bob = abs(math.sin(t * 6)) * 12
            figure(d, x, GY - bob + rise, 0.72, a)
            ImageDraw.Draw(soft).polygon([(x - 30, 700), (x + 30, 700), (x + 150, GY), (x - 150, GY)], fill=g(0.3 * a))
            label(d, x, GY + 28, "YOU", 0.8 * a, 22)
        else:
            q = P(t, q0 + 0.18 * abs(i - 2), 0.5)
            v = (0.75 - 0.6 * q) * a
            s = 0.72 - 0.25 * q
            drift = (x - 540) * 0.35 * q
            figure(d, x + drift, GY + rise, s, v)
            # big X when they quit
            if q > 0:
                xx = x + drift; yy = GY - 230 * s
                r = 34 * eback(q)
                d.line((xx - r, yy - r, xx + r, yy + r), fill=g(q * 0.9), width=7)
                d.line((xx - r, yy + r, xx + r, yy - r), fill=g(q * 0.9), width=7)
            label(d, x + drift, GY + 28, "QUIT", 0.7 * q * a, 22)
    ground(d)
    counter(d, keyed(t, [(S(6), 19), (E(6), 212)]), "DAY 90 - EARNED", P(t, T0, 0.4))

def sc_brick(d, soft, t, T0):
    a = P(t, T0, 0.4)
    figure(d, 230, GY + (1 - eback(a)) * 100, 0.85, a)
    label(d, 230, GY + 28, "YOU", 0.8 * a)
    sp = (E(8) - S(8)) / 7
    for i in range(6):
        k = cl((t - (S(8) + 0.15 + sp * i)) / 0.45)
        if k > 0: brick(d, 360 + i * 100, GY - 50 - (1 - ebounce(k)) * 300, min(1, k * 3))
    # dashed house outline appears = "never looks like a house"
    hv = P(t, S(8) + (E(8) - S(8)) * 0.6, 0.4) * 0.35
    if hv > 0:
        for (x1, y1, x2, y2) in [(360, GY - 50, 360, 900), (950, GY - 50, 950, 900), (330, 910, 655, 700), (655, 700, 980, 910)]:
            n = 14
            for j in range(0, n, 2):
                d.line((x1 + (x2 - x1) * j / n, y1 + (y2 - y1) * j / n, x1 + (x2 - x1) * (j + 1) / n, y1 + (y2 - y1) * (j + 1) / n), fill=g(hv), width=3)
        label(d, 655, 840, "?", hv * 2, 70)
    ground(d)

def sc_tower(d, soft, t, T0):
    T1 = S(13) - 0.1
    figure(d, 260, GY, 0.85, 1, arms="up" if (t * 2.2) % 2 < 1 else None)
    label(d, 260, GY + 28, "YOU", 0.8)
    span = T1 - T0 - 0.3
    for r in range(11):
        tr = T0 + 0.1 + (r / 11) * span
        k = cl((t - tr) / 0.35)
        if k <= 0: break
        drop = (1 - ebounce(k)) * 320
        for c in range(3):
            w = 92 if not (r % 2 and c == 2) else 42
            x = 480 + c * 100 + (50 if r % 2 else 0) - (50 if r % 2 and c == 2 else 0)
            brick(d, x, GY - 50 - r * 52 - drop, min(1, k * 3), w)
    p = cl((t - T0) / (T1 - T0))
    mx = 160 + p * 760; my = 760 - math.sin(p * math.pi) * 90
    moon(d, mx, my, 26, 0.9)
    for j, (sx, sy) in enumerate([(200, 820), (880, 840), (640, 700), (360, 740)]):
        d.ellipse((sx - 4, sy - 4, sx + 4, sy + 4), fill=g(0.35 + 0.35 * math.sin(t * 5 + j * 1.7)))
    for j in range(2):
        ph = (t * 0.8 + j * 0.5) % 1
        label(d, 900 + ph * 40, GY - 100 - ph * 120, "Z", 0.5 * math.sin(ph * math.pi), 24 + int(ph * 20))
    ground(d)

def curve_prog(t):
    return keyed(t, [(S(13), 0.0), (E(14), 0.5), (S(15), 0.55), (E(17), 1.0)])

def sc_curve(d, soft, t, T0):
    x0, x1, y0, y1 = 150, 930, GY, 760
    a = P(t, T0, 0.4)
    d.line((x0, y0, x1, y0), fill=g(0.6 * a), width=3)
    d.line((x0, y0, x0, y1 - 40), fill=g(0.6 * a), width=3)
    label(d, x0 + 20, y0 + 26, "DAY 1", 0.6 * a, 20)
    label(d, x1 - 40, y0 + 26, "TIME", 0.6 * a, 20)
    prog = curve_prog(t)
    pts = [(x0 + (i / 120) * (x1 - x0), y0 - 6 - curve_y(i / 120) * (y0 - y1)) for i in range(int(120 * prog) + 1)]
    if len(pts) > 1: d.line(pts, fill=g(a), width=7, joint="curve")
    px, py = pts[-1]
    d.ellipse((px - 15, py - 15, px + 15, py + 15), fill=255)
    ImageDraw.Draw(soft).ellipse((px - 80, py - 80, px + 80, py + 80), fill=g(0.5))
    # sparks trailing on climb
    if prog > 0.55:
        for j in range(8):
            ph = (t * 2 + j / 8) % 1
            sx = px - 30 - ph * 120 + 15 * math.sin(j * 3); sy = py + ph * 90 + 20 * math.cos(j * 5)
            d.ellipse((sx - 4, sy - 4, sx + 4, sy + 4), fill=g(0.8 * (1 - ph)))
    val = keyed(t, [(S(13), 900), (E(14), 4800), (S(15), 4800), (E(15), 12000), (S(16), 12000), (E(16), 80000), (S(17), 80000), (E(17), 435156)])
    counter(d, val, "NET WORTH", a)

def sc_stayed(d, soft, t, T0):
    mountain(d, 0.55 * P(t, T0, 0.5))
    ImageDraw.Draw(soft).ellipse((660, 580, 790, 720), fill=g(0.4 * P(t, T0)))
    ImageDraw.Draw(soft).polygon([(500, 640), (580, 640), (720, GY), (360, GY)], fill=g(0.35))
    up = t > S(19)
    jump = abs(math.sin((t - S(19)) * 7)) * 40 * (1 - P(t, S(19) + 0.9, 0.5)) if up else 0
    figure(d, 540, GY - jump, 1.0, 1, arms="up" if up else None)
    label(d, 540, GY + 28, "YOU", 0.85)
    # confetti burst
    if up:
        k = t - S(19)
        for j in range(26):
            ang = j * 2.4; spd = 300 + (j * 37) % 200
            x = 540 + math.cos(ang) * spd * k; y = 900 + math.sin(ang) * spd * k * 0.6 + 400 * k * k
            if 0 < k < 1.6: d.rectangle((x - 5, y - 5, x + 5, y + 5), fill=g(0.9 * (1 - k / 1.6)))
    for x in (170, 900): figure(d, x, GY, 0.55, 0.25)
    ground(d)

def bubble(d, cx, cy, text, k):
    if k <= 0: return
    sc = eback(k, 2.4)
    f = F(max(6, int(30 * sc))); tw = d.textlength(text, font=f)
    w, h = tw + 40 * sc, 64 * sc
    d.rounded_rectangle((cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), int(24 * sc), outline=g(k), width=4)
    d.polygon([(cx - 14 * sc, cy + h / 2), (cx + 6 * sc, cy + h / 2), (cx - 10 * sc, cy + h / 2 + 26 * sc)], fill=g(k))
    d.text((cx - tw / 2, cy - 18 * sc), text, font=f, fill=g(k))

def sc_lucky(d, soft, t, T0):
    ImageDraw.Draw(soft).polygon([(500, 640), (580, 640), (700, GY), (380, GY)], fill=g(0.35 * P(t, T0)))
    figure(d, 540, GY, 0.9, P(t, T0, 0.3))
    label(d, 540, GY + 28, "YOU", 0.8)
    crowd = [(150, "LUCKY"), (330, "OVERNIGHT?"), (760, "SO EASY"), (940, "LUCKY")]
    for i, (x, txt) in enumerate(crowd):
        a = P(t, T0 + 0.05 * i, 0.3)
        figure(d, x, GY + (1 - eback(a)) * 100, 0.55, 0.4 * a)
        k = cl((t - (T0 + 0.25 + i * 0.35)) / 0.3)
        bubble(d, x + (40 if i < 2 else -40), GY - 260 - (i % 2) * 90, txt, k)
    ground(d)

def sc_nights(d, soft, t, T0):
    s = 0.31
    names = ["NIGHT 1", "NIGHT 365", "NIGHT 1,000"]
    moons = [180, 260, 320]
    for i in range(3):
        a = P(t, T0 + 0.05 + i * 0.5, 0.35)
        if a <= 0: continue
        sc_y = (1 - eback(a)) * 200
        ox = 30 + i * 345
        d.rectangle((ox + 6, 860 + sc_y, ox + 330, GY + 6 + sc_y), outline=g(0.5 * a), width=3)
        desk_scene(d, soft, t, a, s=s, ox=ox, oy=-10 + sc_y, moonx=moons[i], base=GY)
        label(d, ox + 168, GY + 30 + sc_y, names[i], 0.7 * a, 20, 5)

def sc_home(d, soft, t, T0):
    a = P(t, T0, 0.5)
    sd = ImageDraw.Draw(soft)
    cx, cy = 660, 960
    rays = P(t, S(25), 1.0)
    if rays > 0:
        for k in range(12):
            ang = t * 0.35 + k * math.pi / 6
            sd.polygon([(cx, cy), (cx + 900 * math.cos(ang - 0.07), cy + 900 * math.sin(ang - 0.07)),
                        (cx + 900 * math.cos(ang + 0.07), cy + 900 * math.sin(ang + 0.07))], fill=g(0.18 * rays))
    lit = [P(t, S(26), 0.4), P(t, S(23), 0.2), P(t, S(23) + 0.4, 0.2), P(t, S(24), 0.2), P(t, S(24) + 0.4, 0.2)]
    house(d, soft, t, a, lit)
    sd.ellipse((360, 650, 960, GY + 60), fill=g(0.2 * P(t, S(25), 1.5)))
    wx = keyed(t, [(T0 + 0.3, 200), (S(26), 660)])
    walking = T0 + 0.3 < t < S(26)
    bob = abs(math.sin(t * 7)) * 12 if walking else 0
    fv = 1 - P(t, S(26) + 0.1, 0.5)
    if fv > 0: figure(d, wx, GY - bob, 0.7, fv)
    ground(d)

def sc_follow(d, soft, t, T0):
    a = P(t, T0, 0.35); sc = eback(a, 2.2) * (1 + 0.05 * math.sin(t * 8))
    # PART 2 big text
    f = F(max(6, int(150 * sc))); tw = d.textlength("PART 2", font=f)
    d.text((540 - tw / 2, 700 - 75 * sc), "PART 2", font=f, fill=g(a))
    # follow button
    bw, bh = 420 * sc, 120 * sc; cy = 1000
    d.rounded_rectangle((540 - bw / 2, cy - bh / 2, 540 + bw / 2, cy + bh / 2), int(60 * sc), fill=g(a))
    label(d, 560, cy - 26 * sc, "FOLLOW", 0, max(6, int(48 * sc)), 6, ko=True)
    kd = b2.KO[0]
    kd.line((540 - bw / 2 + 50 * sc, cy, 540 - bw / 2 + 90 * sc, cy), fill=255, width=max(2, int(10 * sc)))
    kd.line((540 - bw / 2 + 70 * sc, cy - 20 * sc, 540 - bw / 2 + 70 * sc, cy + 20 * sc), fill=255, width=max(2, int(10 * sc)))
    ImageDraw.Draw(soft).rounded_rectangle((540 - bw / 2 - 40, cy - bh / 2 - 40, 540 + bw / 2 + 40, cy + bh / 2 + 40), 80, fill=g(0.35 * a))
    # bouncing arrow pointing to TikTok follow (+) on the right
    bounce = abs(math.sin(t * 6)) * 30
    ax = 820 + bounce; ay = 1180
    d.line((ax - 90, ay, ax, ay), fill=g(a), width=8)
    d.polygon([(ax, ay - 22), (ax + 36, ay), (ax, ay + 22)], fill=g(a))
    figure(d, 300, GY, 0.7, a, arms="up")
    ground(d)

SC = {"phone": sc_phone, "desk1": sc_desk1, "desk2": sc_desk2, "quit": sc_quit, "brick": sc_brick, "tower": sc_tower,
      "curve": sc_curve, "stayed": sc_stayed, "lucky": sc_lucky, "nights": sc_nights, "home": sc_home, "follow": sc_follow}
PILLS = {"phone": "WAIT", "desk1": "NOBODY SEES THIS", "desk2": "DAY 1", "quit": "DAY 90", "brick": "THE FIRST BRICK",
         "tower": "WHILE THEY SLEEP", "curve": "THE CURVE BENDS", "stayed": "YOU DIDN'T STOP", "lucky": "OVERNIGHT?",
         "nights": "A THOUSAND NIGHTS", "home": "KEEP BUILDING", "follow": "PART 2 SOON"}
keys = sorted(SCENE_STARTS)
SCENES = []
for j, k in enumerate(keys):
    a = 0.0 if j == 0 else S(k) - 0.25
    b = (S(keys[j + 1]) - 0.25) if j + 1 < len(keys) else TOTAL
    nm = SCENE_STARTS[k]
    fn = SC[nm]; fn.__name__ = "sc_" + nm
    SCENES.append((a, b, PILLS[nm], fn))

SHAKE = [E(0), E(4), E(6), S(7) + 0.5, E(15), E(16), E(17), S(18), S(19), E(26)]
b2.PUNCH_KEYS = [E(4), E(6), E(15), E(16), E(17)]

def cam(i, t):
    T0, T1 = SCENES[i][0], SCENES[i][1]
    lt = t - T0
    s = (1 + 0.16 * (1 - ease(lt / 0.6))) * (1 + 0.07 * cl(lt / (T1 - T0)))
    tx = 16 * math.sin(t * 0.9 + i); ty = 12 * math.sin(t * 0.7 + i * 2)
    rot = 0.9 * math.sin(t * 0.5 + i)
    for k in SHAKE:
        dt = t - k
        if 0 <= dt < 0.5:
            amp = 22 * math.exp(-dt * 8)
            tx += amp * math.sin(dt * 70); ty += amp * math.cos(dt * 55); rot += amp * 0.05 * math.sin(dt * 60)
            s *= 1 + 0.04 * math.exp(-dt * 10)
    nm = SCENES[i][3].__name__
    if nm == "sc_tower": ty += 150 * cl(lt / (T1 - T0)) - 40
    if nm == "sc_curve":
        prog = curve_prog(t)
        px = 150 + prog * 780; py = GY - 6 - curve_y(prog) * (GY - 760)
        s *= 1 + 0.12 * prog
        tx -= (px - W / 2) * 0.35 * prog; ty -= (py - 900) * 0.3 * prog
    if nm in ("sc_stayed", "sc_follow"): s *= 1 + 0.1 * cl(lt / (T1 - T0))
    return s, tx, ty, rot

b2.SCENES = SCENES; b2.cam = cam; b2.TD = 0.5
b2.TR_TYPES = ["zoom", "slide", "whip", "zoom", "slide", "whip", "zoom", "slide", "whip", "zoom", "slide"]

def caption(t):
    for a, b, s in CAP:
        if a - 0.05 <= t < b:
            vout = 1 - P(t, b - 0.1, 0.1)
            im = Image.new("L", (W, H), 0); d = ImageDraw.Draw(im)
            box = Image.new("L", (W, H), 0); bd = ImageDraw.Draw(box)
            ko = Image.new("L", (W, H), 0); kd = ImageDraw.Draw(ko)
            size = 84; f = F(size)
            while d.textlength(s, font=f) > 900: size -= 3; f = F(size)
            words = s.split(" "); spw = d.textlength(" ", font=f) + 14
            wl = [d.textlength(w, font=f) for w in words]
            x = W / 2 - (sum(wl) + spw * (len(words) - 1)) / 2
            cy = 1480; n = len(words)
            for i, (w, L) in enumerate(zip(words, wl)):
                ta = a - 0.05 + (b - a) * 0.6 * i / max(1, n)
                k = cl((t - ta) / 0.16)
                if k > 0:
                    sc = eback(k, 2.6); fs = max(6, int(size * sc)); ff = F(fs)
                    tw = d.textlength(w, font=ff); tx = x + L / 2 - tw / 2; ty = cy - fs / 2 - (1 - k) * 24
                    v = min(1, k * 2) * vout
                    if w in HL:
                        bd.rounded_rectangle((tx - 14, ty - 6, tx + tw + 14, ty + fs * 1.05), 14, fill=g(v))
                        kd.text((tx, ty - fs * 0.12), w, font=ff, fill=g(v))
                    else:
                        d.text((tx, ty - fs * 0.12), w, font=ff, fill=g(v))
                x += L + spw
            lum = glowify(im, 0.4, 0.3) + glowify(box, 0.5, 0.3)
            kom = np.asarray(ko, np.float32) / 255
            boxa = np.asarray(box, np.float32) / 255
            lum = np.clip(lum, 0, 1) * (1 - kom)
            alpha = np.clip(np.maximum(lum, boxa), 0, 1)
            return lum, alpha
    return None

def frame(fi):
    t = fi / FPS
    St = statics()
    sc = b2.scene_frame(t)
    st = np.roll(St["st"], int(-t * 10) % H, axis=0)
    out = np.maximum(St["bg"] + st * (0.25 + 0.15 * math.sin(t * 1.7)), sc)
    out = np.maximum(out, b2.particles(t))
    c = caption(t)
    if c is not None: out = out * (1 - c[1]) + c[0] * c[1]
    fade = 1 - P(t, TOTAL - 0.8, 0.8)
    out = out * St["vig"] * fade + St["grains"][fi % 6]
    return (np.clip(out, 0, 1) * 255).astype(np.uint8)

def render_chunk(args):
    ci, f0, f1 = args
    tmp = f"c{ci:02d}.tmp.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "gray", "-s", f"{W}x{H}",
        "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "24", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    for fi in range(f0, f1): p.stdin.write(frame(fi).tobytes())
    p.stdin.close()
    if p.wait() == 0: os.replace(tmp, f"c{ci:02d}.mp4")
    return ci

if __name__ == "__main__":
    pass
    if sys.argv[1] == "times":
        for i, (a, b, s) in enumerate(SEG): print(i, round(a, 2), round(b, 2), s)
        print("TOTAL", TOTAL)
    elif sys.argv[1] == "preview":
        ts = [float(x) for x in sys.argv[2:]]
        ims = [Image.fromarray(frame(int(t * FPS))).resize((360, 640)) for t in ts]
        sh = Image.new("L", (360 * len(ims), 640))
        for i, im in enumerate(ims): sh.paste(im, (i * 360, 0))
        sh.save("preview.png")
    else:
        N = int(TOTAL * FPS); K = 12
        jobs = [(i, i * N // K, (i + 1) * N // K) for i in range(K)]
        with Pool(2) as pool:
            for ci in pool.imap_unordered(render_chunk, jobs): pass
