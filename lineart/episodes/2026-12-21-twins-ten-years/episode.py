import sys, os, math, json
EP = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(EP, "..", "..", "kit"), os.environ.get("LINEART_KIT", "")]
os.environ.pop("SEG_FILE", None)
_cwd = os.getcwd(); pass
import build6 as b6
os.chdir(_cwd)
import build3 as b3, build2 as b2
from build2 import *
from build3 import bubble, eback, ebounce
from build6 import fig2, networth, chip, dots, floor_, spot, divider
from build5 import clock_face
import hires
from multiprocessing import Pool

LINES = ["Twins. One invested ten years. One, twenty-eight.", "Who has more at sixty?",
 "Nora starts at twenty-two.", "Three hundred a month.", "Theo says, later.",
 "At thirty-two, Nora stops.", "Total put in: thirty-six thousand.",
 "Then Theo starts.", "Same three hundred, for twenty-eight years.",
 "He puts in over a hundred thousand.", "Nora never adds another dollar.", "Her money keeps growing anyway.",
 "Age sixty.", "Theo. Three hundred twelve thousand.", "Nora. Three hundred sixty-six thousand.",
 "A third of the money. She still won.", "Ten years early beat twenty-eight years of effort."]
STARTS = {0: "hook", 2: "start", 5: "stop", 7: "theo", 10: "grow", 12: "reveal", 15: "diff"}
HL = {"TWINS.", "TEN", "TWENTY-EIGHT.", "SIXTY.", "NORA", "TWENTY-TWO.", "THREE", "HUNDRED", "MONTH.", "THEO",
      "LATER.", "SIXTY?", "YEARS.", "EFFORT.", "THIRTY-TWO,", "STOPS.", "THIRTY-SIX", "THOUSAND.", "FINALLY", "STRAIGHT.", "NEVER", "DOLLAR.",
      "GROWING", "THEO.", "NORA.", "SIXTY-SIX", "THIRD", "WON.", "EARLY", "TWENTY-EIGHT"}

if __name__ == "__main__" and sys.argv[1] == "lines":
    json.dump({"lines": LINES, "starts": sorted(STARTS)}, open("lines.json", "w")); sys.exit()

SEG = [tuple(x) for x in json.load(open(os.path.join(EP, "seg.json")))]
TOTAL = round(SEG[-1][1] + 1.6, 2)
b3.SEG = SEG; b3.TOTAL = TOTAL; b3.HL = HL; b3.CAP = b3.mkcap()
S, E = b3.S, b3.E
def frac(i, f): return S(i) + (E(i) - S(i)) * f

NX, TX = 260, 820
# ~7%/yr, $300/mo. Nora 22-32 then stops; Theo 32-60.
def Nval(t):
    if t < S(2) - 0.2: return None
    return keyed(t, [(S(3), 0), (E(3), 3700), (S(5), 3700), (E(5), 51925), (S(10), 51925), (E(11), 182390),
                     (S(14), 182390), (frac(14, 0.55), 366542)])
def Tval(t):
    if t < S(2) - 0.2: return None
    return keyed(t, [(S(8), 0), (E(8), 38460), (S(10), 38460), (E(11), 129216), (S(13), 129216), (frac(13, 0.85), 311606)])
NPK = [E(3), E(5), E(11), frac(14, 0.55)]
TPK = [E(8), E(11), frac(13, 0.85)]
def counters(d, t, nv=1, tv=1, y=560, size=72):
    networth(d, NX, Nval(t), nv, NPK, y=y, size=size, cap="NORA")
    networth(d, TX, Tval(t), tv, TPK, y=y, size=size, cap="THEO")

def nora(d, soft, cx, base, s, v, glow=True):
    fig2(d, soft, cx, base, s, v, glow)
    d.ellipse((cx - 22 * s, base - 336 * s, cx + 22 * s, base - 292 * s), fill=g(v))  # top bun
def theo(d, soft, cx, base, s, v, glow=True):
    fig2(d, soft, cx, base, s, v, glow)
    d.chord((cx - 42 * s, base - 306 * s, cx + 42 * s, base - 232 * s), 180, 360, fill=g(v))  # cap
    d.line((cx, base - 270 * s, cx + 70 * s, base - 266 * s), fill=g(v), width=max(2, int(9 * s)))

def pot(d, cx, base, s, v):
    d.polygon([(cx - 45 * s, base - 70 * s), (cx + 45 * s, base - 70 * s), (cx + 32 * s, base), (cx - 32 * s, base)], outline=g(v), width=max(2, int(5 * s)))
    d.line((cx - 52 * s, base - 70 * s, cx + 52 * s, base - 70 * s), fill=g(v), width=max(2, int(6 * s)))

def tree(d, soft, cx, base, k, v, coins=True):
    """k 0..1 growth; recursive branches with coin leaves."""
    if k <= 0.01: return
    h = 40 + 330 * k
    def br(x, y, ang, ln, dep, w):
        x2 = x + math.cos(ang) * ln; y2 = y - math.sin(ang) * ln
        d.line((x, y, x2, y2), fill=g(v), width=max(2, int(w)))
        if dep <= 0:
            if coins:
                r = 9 + 10 * k
                d.ellipse((x2 - r, y2 - r, x2 + r, y2 + r), outline=g(v), width=3)
                d.line((x2, y2 - r * 0.5, x2, y2 + r * 0.5), fill=g(0.8 * v), width=2)
            return
        for da in (-0.45, 0.42):
            br(x2, y2, ang + da, ln * 0.7, dep - 1, w * 0.68)
    depth = 1 + int(4 * k)
    br(cx, base - 70 * 0.9, math.pi / 2, h * 0.42, depth, 4 + 10 * k)
    ImageDraw.Draw(soft).ellipse((cx - 160 * k, base - 70 - h, cx + 160 * k, base - 70 - h * 0.2), fill=g(0.16 * v * k))

def coin_drop(d, cx, top, bottom, t, t0, t1, v, n=4):
    if t < t0 or t > t1 + 0.4: return
    for j in range(n):
        ph = ((t - t0) * 1.8 + j / n) % 1
        if t > t1 and ph > (t1 + 0.4 - t) * 2.5: continue
        y = top + (bottom - top) * ph * ph
        d.ellipse((cx - 16, y - 16, cx + 16, y + 16), outline=g(v), width=4)
        d.text((cx - 8, y - 15), "$", font=F(24), fill=g(v))

def couch(d, cx, base, v):
    d.rounded_rectangle((cx - 170, base - 120, cx + 170, base - 40), 22, outline=g(v), width=5)
    d.rounded_rectangle((cx - 190, base - 180, cx - 140, base - 30), 18, outline=g(v), width=5)
    d.rounded_rectangle((cx + 140, base - 180, cx + 190, base - 30), 18, outline=g(v), width=5)
    d.line((cx - 150, base - 30, cx - 150, base), fill=g(v), width=5); d.line((cx + 150, base - 30, cx + 150, base), fill=g(v), width=5)

def age_card(d, cx, cy, txt, v, s=1.0):
    if v <= 0: return
    w, h = 150 * s, 120 * s
    d.rounded_rectangle((cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), int(16 * s), outline=g(v), width=4)
    d.line((cx - w / 2, cy - h / 2 + 30 * s, cx + w / 2, cy - h / 2 + 30 * s), fill=g(v), width=3)
    for j in (-1, 1): d.line((cx + j * 35 * s, cy - h / 2 - 12 * s, cx + j * 35 * s, cy - h / 2 + 12 * s), fill=g(v), width=4)
    f = F(max(6, int(58 * s))); tw = d.textlength(txt, font=f)
    d.text((cx - tw / 2, cy - 22 * s), txt, font=f, fill=g(v))
    label(d, cx, cy - h / 2 + 4 * s, "AGE", 0.7 * v, max(8, int(16 * s)), 4)

def hourglass(d, soft, cx, cy, s, v, fl):
    w, h = 80 * s, 120 * s
    d.line((cx - w, cy - h, cx + w, cy - h), fill=g(v), width=6); d.line((cx - w, cy + h, cx + w, cy + h), fill=g(v), width=6)
    d.line((cx - w * 0.8, cy - h, cx + w * 0.8, cy + h), fill=g(v), width=4); d.line((cx + w * 0.8, cy - h, cx - w * 0.8, cy + h), fill=g(v), width=4)
    top = 1 - fl
    if top > 0.02: d.polygon([(cx - w * 0.7 * top, cy - h * top), (cx + w * 0.7 * top, cy - h * top), (cx, cy)], fill=g(0.8 * v))
    if fl > 0.02: d.polygon([(cx - w * 0.75, cy + h - 4), (cx + w * 0.75, cy + h - 4), (cx, cy + h - h * 0.8 * fl)], fill=g(0.8 * v))
    d.line((cx, cy, cx, cy + h - 6), fill=g(0.6 * v), width=2)
    ImageDraw.Draw(soft).ellipse((cx - 2 * w, cy - 1.4 * h, cx + 2 * w, cy + 1.4 * h), fill=g(0.18 * v))

def confetti(d, cx, cy, kk):
    for j in range(30):
        ang = j * 2.4; spd = 260 + (j * 41) % 220
        x = cx + math.cos(ang) * spd * kk; y = cy + math.sin(ang) * spd * kk * 0.5 + 430 * kk * kk
        if 0 < kk < 1.4: d.ellipse((x - 7, y - 7, x + 7, y + 7), outline=g(0.9 * (1 - kk / 1.4)), width=3)

def names(d, a, nv=0.75, tv=0.75, nx=NX, tx=TX):
    label(d, nx, GY + 22, "NORA", nv * a, 24); label(d, tx, GY + 22, "THEO", tv * a, 24)

# ---------------- scenes ----------------
def sc_hook(d, soft, t, T0):
    a = 1.0; dots(d)
    counters(d, t)
    spot(soft, NX, 1); spot(soft, TX, 1)
    nora(d, soft, NX, GY, 0.95, a); theo(d, soft, TX, GY, 0.95, a)
    chip(d, NX, 700, "10 YEARS", 1.0, 30, filled=True)
    chip(d, TX, 700, "28 YEARS", 1.0, 30)
    chip(d, 540, 790, "SAME $300/MO", 1.0, 24)
    hourglass(d, soft, 540, 1010, 0.8, a, cl((t + 0.6) / (E(1) + 0.6)))
    k = cl((t - S(1)) / 0.3)
    if k > 0:
        f = F(int(150 * eback(k, 2.2) * (1 + 0.05 * math.sin(t * 8)))); tw = d.textlength("?", font=f)
        d.text((540 - tw / 2, 1110), "?", font=f, fill=g(k))
    floor_(d); divider(d, 0.6); names(d, a)

def sc_start(d, soft, t, T0):
    a = P(t, T0, 0.25); dots(d); counters(d, t, a, 0.6 * a)
    age_card(d, 540, 760, "22", cl((t - T0) / 0.3), 1.0)
    nora(d, soft, 170, GY, 0.85, a)
    pot(d, 400, GY, 1.0, a)
    tree(d, soft, 400, GY, keyed(t, [(S(3), 0.05), (E(4), 0.22)]), a)
    coin_drop(d, 400, 930, GY - 120, t, S(3), E(4), a)
    chip(d, 400, 880, "$300 / MONTH", cl((t - frac(3, 0.3)) / 0.3), 24, filled=True)
    couch(d, 830, GY, 0.7 * a)
    theo(d, soft, 830, GY - 40, 0.72, 0.7 * a, glow=False)
    d.rounded_rectangle((870, 1010, 905, 1065), 6, outline=g(a), width=3)
    ImageDraw.Draw(soft).ellipse((840, 980, 940, 1090), fill=g(0.3 * a))
    bubble(d, 790, 880, "I'LL START LATER", cl((t - frac(4, 0.4)) / 0.25))
    floor_(d); names(d, a, nx=170, tx=830)

def sc_stop(d, soft, t, T0):
    a = P(t, T0, 0.25); dots(d); counters(d, t, a, 0.5 * a)
    flip = cl((t - T0) / 0.5)
    age_card(d, 540, 760, str(int(22 + 10 * ease(flip))), 1.0, 1.0 + 0.15 * (1 - flip))
    nora(d, soft, 170, GY, 0.85, a)
    pot(d, 400, GY, 1.0, a)
    tree(d, soft, 400, GY, keyed(t, [(T0, 0.22), (E(5), 0.4)]), a)
    stamp(d, 400, 960, "STOPPED", cl((t - frac(5, 0.6)) / 0.2), size=40)
    chip(d, 300, 690, "PUT IN: $36,000", cl((t - frac(6, 0.35)) / 0.3), 26, filled=True)
    couch(d, 830, GY, 0.45 * a)
    theo(d, soft, 830, GY - 40, 0.72, 0.45 * a, glow=False)
    for j in range(2):
        ph = (t * 0.8 + j * 0.5) % 1
        label(d, 880 + ph * 30, 930 - ph * 90, "Z", 0.5 * math.sin(ph * math.pi), 24 + int(ph * 14))
    floor_(d); names(d, a, nx=170, tx=830)

def stamp(d, cx, cy, txt, k, rot=-0.18, size=40):
    if k <= 0: return
    sc = 1 + 1.2 * (1 - ease(k)); f = F(max(6, int(size * sc))); tw = d.textlength(txt, font=f)
    w, h = tw + 40 * sc, size * sc + 30 * sc
    c, s = math.cos(rot), math.sin(rot)
    pts = [(cx + x * c - y * s, cy + x * s + y * c) for x, y in [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]]
    d.polygon(pts, outline=g(k), width=6, fill=0)
    d.text((cx - tw / 2, cy - size * sc * 0.6), txt, font=f, fill=g(k))

def sc_theo(d, soft, t, T0):
    a = P(t, T0, 0.25); dots(d); counters(d, t, 0.6 * a, a)
    age = int(32 + 8 * cl((t - S(8)) / (E(8) - S(8))))
    age_card(d, 430, 790, str(age), a, 0.9)
    # Nora's tree keeps growing quietly in the background
    pot(d, 170, GY, 0.8, 0.5 * a); tree(d, soft, 170, GY, keyed(t, [(T0, 0.4), (E(9), 0.55)]), 0.5 * a)
    k = cl((t - frac(7, 0.4)) / 0.35)
    theo(d, soft, 940, GY + (1 - eback(k)) * 80 if k > 0 else GY, 0.85, a)
    pot(d, 720, GY, 1.0, a)
    tree(d, soft, 720, GY, keyed(t, [(S(8), 0.05), (E(9), 0.3)]), a)
    coin_drop(d, 720, 930, GY - 120, t, S(8), E(9), a, n=6)
    chip(d, 720, 880, "$300 / MONTH", cl((t - frac(8, 0.3)) / 0.3), 24, filled=True)
    chip(d, 720, 690, "PUT IN: $100,800", cl((t - frac(9, 0.45)) / 0.3), 26, filled=True)
    chip(d, 300, 690, "PUT IN: $36,000", 0.5 * cl((t - frac(9, 0.8)) / 0.3), 22)
    floor_(d); names(d, a, 0.4, 0.75, nx=170, tx=940)

def sc_grow(d, soft, t, T0):
    a = P(t, T0, 0.25); dots(d); counters(d, t, a, 0.7 * a)
    age = int(40 + 10 * cl((t - S(10)) / (E(11) - S(10))))
    age_card(d, 540, 760, str(age), a, 0.9)
    gk = keyed(t, [(T0, 0.55), (E(11), 0.95)])
    pot(d, 300, GY, 1.1, a); tree(d, soft, 300, GY, gk, a)
    spot(soft, 300, 0.7)
    # Nora relaxing in a chair next to her tree
    d.line((60, GY - 140, 110, GY), fill=g(0.8 * a), width=5); d.line((60, GY - 140, 150, GY - 140), fill=g(0.8 * a), width=5)
    nora(d, soft, 105, GY - 60, 0.55, a, glow=False)
    chip(d, 300, 690, "+$0 ADDED", cl((t - frac(10, 0.5)) / 0.3), 24)
    sk = cl((t - S(11)) / 0.3)
    if sk > 0:
        for j in range(4):
            ph = ((t - S(11)) * 0.9 + j / 4) % 1
            label(d, 300 + (j - 1.5) * 90, 960 - ph * 220, "+", 0.9 * math.sin(ph * math.pi) * sk, 40)
    pot(d, 820, GY, 0.85, 0.6 * a); tree(d, soft, 820, GY, keyed(t, [(T0, 0.3), (E(11), 0.55)]), 0.6 * a)
    theo(d, soft, 960, GY, 0.7, 0.6 * a, glow=False)
    coin_drop(d, 820, 760, GY - 100, t, T0, E(11), 0.6 * a, n=5)
    floor_(d); divider(d, 0.5 * a); names(d, a, 0.75, 0.5, nx=105, tx=960)

def sc_reveal(d, soft, t, T0):
    a = P(t, T0, 0.25); dots(d)
    td = t > frac(13, 0.85); nd = t > frac(14, 0.55)
    tv = 1 - 0.45 * P(t, frac(14, 0.55), 0.4)
    if td and not nd: spot(soft, TX, 0.9)
    if nd: spot(soft, NX, 1.3)
    nora(d, soft, NX, GY, 0.95, a); theo(d, soft, TX, GY, 0.95, a * tv)
    networth(d, 300, Nval(t), a, NPK, y=600, size=66, cap="NORA")
    networth(d, 780, Tval(t), a * tv, TPK, y=600, size=66, cap="THEO")
    age_card(d, 540, 820, "60", a, 1.1)
    if nd:
        chip(d, NX, 760, "WINNER", cl((t - frac(14, 0.55)) / 0.3), 28, filled=True)
        confetti(d, NX, 900, t - frac(14, 0.55))
    floor_(d); divider(d, a); names(d, a, 0.75, 0.75 * tv)

def bar(d, soft, x, base, hpx, v, txt, filled):
    if hpx < 2: return
    if filled: d.rectangle((x - 55, base - hpx, x + 55, base), fill=g(v)); ImageDraw.Draw(soft).rectangle((x - 70, base - hpx, x + 70, base), fill=g(0.2 * v))
    else: d.rectangle((x - 55, base - hpx, x + 55, base), outline=g(v), width=4)
    label(d, x, base - hpx - 42, txt, v, 22, 3)

def sc_diff(d, soft, t, T0):
    a = P(t, T0, 0.25); dots(d)
    label(d, 290, 600, "PUT IN", 0.7 * a, 26); label(d, 790, 600, "ENDED WITH", 0.7 * a, 26)
    base = 1160; scale = 420 / 366542
    k1 = ease(cl((t - frac(15, 0.05)) / 0.5)); k2 = ease(cl((t - frac(15, 0.45)) / 0.6))
    bar(d, soft, 220, base, 36000 * scale * 3 * k1, a, "$36K", True)
    bar(d, soft, 360, base, 100800 * scale * 3 * k1, 0.6 * a, "$100K", False)
    bar(d, soft, 720, base, 366542 * scale * k2, a, "$367K", True)
    bar(d, soft, 860, base, 311606 * scale * k2, 0.6 * a, "$312K", False)
    d.line((120, base, 960, base), fill=g(0.6 * a), width=3)
    for x, n, v in ((220, "NORA", 1), (360, "THEO", 0.6), (720, "NORA", 1), (860, "THEO", 0.6)):
        label(d, x, base + 16, n, 0.8 * v * a, 18, 3)
    fk = cl((t - S(16) + 0.05) / 0.3)
    if fk > 0:
        ImageDraw.Draw(soft).rectangle((0, 1180, W, GY + 60), fill=0)
        chip(d, 540, 1225, "10 YEARS EARLY > 28 YEARS OF TRYING", fk, 26, filled=True)
    floor_(d, 0.4)

SC = {"hook": sc_hook, "start": sc_start, "stop": sc_stop, "theo": sc_theo, "grow": sc_grow, "reveal": sc_reveal, "diff": sc_diff}
PILLS = {"hook": "SAME $300 A MONTH", "start": "AGE 22", "stop": "AGE 32", "theo": "AGE 32-40",
         "grow": "AGE 40-50", "reveal": "AGE 60", "diff": "THE DIFFERENCE"}
keys = sorted(STARTS); SCENES = []
for j, k in enumerate(keys):
    a0 = -0.6 if j == 0 else S(k) - 0.2
    b0 = (S(keys[j + 1]) - 0.2) if j + 1 < len(keys) else TOTAL
    SCENES.append((a0, b0, PILLS[STARTS[k]], SC[STARTS[k]]))

SHAKE = [S(1), frac(5, 0.6), frac(6, 0.35), frac(7, 0.4), frac(9, 0.45), frac(13, 0.85), frac(14, 0.55), S(16)]
def cam(i, t):
    T0, T1 = SCENES[i][0], SCENES[i][1]
    lt = t - T0
    # slow push-in on reveal, gentle pull-out elsewhere (different from the last episodes)
    drift = 0.08 if SCENES[i][3] is sc_diff else (0.0 if SCENES[i][3] is sc_reveal else -0.05)
    s = (1 + 0.12 * (1 - ease(lt / 0.5))) * (1.05 + drift * cl(lt / (T1 - T0)))
    tx = 10 * math.sin(t * 0.8 + i); ty = 8 * math.sin(t * 0.6 + i * 2); rot = 0.5 * math.sin(t * 0.4 + i)
    for k in SHAKE:
        dt = t - k
        if 0 <= dt < 0.5:
            amp = 22 * math.exp(-dt * 8)
            tx += amp * math.sin(dt * 70); ty += amp * math.cos(dt * 55); rot += amp * 0.05 * math.sin(dt * 60)
            s *= 1 + 0.04 * math.exp(-dt * 10)
    return s, tx, ty, rot

b2.SCENES = list(SCENES); b2.cam = cam; b2.TD = 0.42
b2.TR_TYPES = ["whip", "zoom", "slide", "zoom", "whip", "slide"]

if __name__ == "__main__":
    os.chdir(EP)
    if sys.argv[1] == "preview":
        ts = [float(x) for x in sys.argv[2:]]
        ims = [Image.fromarray(hires.frame(int(t * 30))).resize((270, 480), Image.LANCZOS) for t in ts]
        sh = Image.new("L", (270 * len(ims), 480))
        for i, im in enumerate(ims): sh.paste(im, (i * 270, 0))
        sh.save("preview.png")
    elif sys.argv[1] == "times":
        for i, (a0, b0, s) in enumerate(SEG): print(i, round(a0, 2), round(b0, 2), s)
        print("TOTAL", TOTAL)
    else:
        N = int(TOTAL * 30); K = 16
        jobs = [(i, i * N // K, (i + 1) * N // K) for i in range(K)]
        with Pool(2) as pool:
            for ci in pool.imap_unordered(hires.render_chunk, jobs): print("chunk", ci, flush=True)
