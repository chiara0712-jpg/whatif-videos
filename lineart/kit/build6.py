import sys, os, math, json, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.pop("SEG_FILE", None)
_cwd = os.getcwd(); pass
import build5 as b5
os.chdir(_cwd)
import build3 as b3
import build2 as b2
from build2 import *
from build3 import bubble, eback, ebounce
from build5 import car, clock_face
from multiprocessing import Pool

LINES = ["Leo and Mia. Same job. Same salary.", "Ten years later...", "one is broke. One is free.",
 "Here's what happened.", "Year one. Leo buys a brand new car.", "Mia keeps her old one.",
 "Year three. Leo gets a raise...", "and moves to a bigger apartment.", "Mia gets a raise too.",
 "She invests every cent of it.", "Year five. Leo is exhausted.", "Mia's money is working while she sleeps.",
 "Year ten.", "Leo. Eight hundred fifty dollars.", "Mia. Two hundred sixty thousand.",
 "Same salary.", "Different decisions.", "So be honest...", "which one are you right now?",
 "Follow. Part five is Mia's exact plan."]
STARTS = {0: "intro", 3: "rewind", 4: "y1", 6: "y3", 10: "y5", 12: "y10", 15: "compare", 17: "choice", 19: "follow"}
HL = {"SAME", "SALARY.", "BROKE.", "FREE.", "NEW", "CAR.", "OLD", "RAISE...", "BIGGER", "INVESTS", "EXHAUSTED.",
      "SLEEPS.", "TEN.", "EIGHT", "HUNDRED", "FIFTY", "TWO", "SIXTY", "THOUSAND.", "DIFFERENT", "DECISIONS.",
      "HONEST...", "YOU", "EXACT", "PLAN.", "LEO", "MIA", "LEO.", "MIA."}

if __name__ == "__main__" and sys.argv[1] == "lines":
    json.dump({"lines": LINES, "starts": sorted(STARTS)}, open("lines.json", "w")); sys.exit()

SEG = [tuple(x) for x in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "seg6.json")))]
TOTAL = round(SEG[-1][1] + 1.2, 2)
b3.SEG = SEG; b3.TOTAL = TOTAL; b3.HL = HL; b3.CAP = b3.mkcap()
S, E = b3.S, b3.E
def frac(i, f): return S(i) + (E(i) - S(i)) * f

LX, MX = 260, 820

# ---------------- net worth timelines ----------------
def Lval(t):
    if t < S(1): return 0
    if t < S(2): return None
    if t < S(3): return 850
    if t < E(3): return keyed(t, [(S(3), 850), (E(3), 0)])
    return keyed(t, [(S(4), 0), (E(4), -18000), (S(6), -18000), (E(6), -14000), (S(7), -14000), (E(7), -15500),
                     (S(10), -15500), (E(10), -6000), (S(13), -6000), (E(13), 850)])
def Mval(t):
    if t < S(1): return 0
    if t < S(2): return None
    if t < S(3): return 260000
    if t < E(3): return keyed(t, [(S(3), 260000), (E(3), 0)])
    return keyed(t, [(S(5), 0), (E(5), 6000), (S(8), 6000), (E(8), 10000), (S(9), 10000), (E(9), 42000),
                     (S(11), 42000), (E(11), 118000), (S(14), 118000), (E(14), 260000)])
LPK = [S(2), E(4), E(7), E(13)]
MPK = [S(2), E(5), E(9), E(11), E(14)]

def fmt(v):
    s = "${:,}".format(abs(int(round(v))))
    return ("-" + s) if v < -0.5 else s

def networth(d, cx, val, v, pks, y=560, size=72, cap="NET WORTH"):
    t = b2.CUR_T[0]
    pk = max([math.exp(-(t - k) * 7) for k in pks if t >= k] + [0])
    sc = 1 + 0.22 * pk
    if val is None:
        rnd = random.Random(int(t * 30) * 7 + int(cx))
        s = "$" + "{:,}".format(rnd.randint(100, 999999))
    else:
        s = fmt(val)
    f = F(int(size * sc)); cw = d.textlength("0", font=f)
    widths = [cw if c.isdigit() else d.textlength(c, font=f) for c in s]
    x = cx - sum(widths) / 2; yy = y - (size * sc - size) / 2
    for c, w in zip(s, widths):
        tw = d.textlength(c, font=f); d.text((x + (w - tw) / 2, yy), c, font=f, fill=g(v)); x += w
    label(d, cx, y - 40, cap, 0.65 * v, 22, 7)

def fig2(d, soft, cx, base, s, v, glow=True):
    f = g(v)
    r = 38 * s
    d.ellipse((cx - r, base - 262 * s - r, cx + r, base - 262 * s + r), fill=f)
    d.rounded_rectangle((cx - 66 * s, base - 208 * s, cx + 66 * s, base), int(58 * s), fill=f)
    d.polygon([(cx - 66 * s, base - 90 * s), (cx - 76 * s, base), (cx + 76 * s, base), (cx + 66 * s, base - 90 * s)], fill=f)
    if glow and v > 0.5: ImageDraw.Draw(soft).ellipse((cx - 120 * s, base - 30 * s, cx + 120 * s, base + 30 * s), fill=g(0.3 * v))

def dots(d):
    for y in range(240, 1700, 60):
        for x in range(30, W, 60):
            d.point((x, y), fill=40)

def floor_(d, v=1):
    d.line((60, GY, W - 60, GY), fill=g(0.55 * v), width=3)
    for x in range(60, W - 60, 28): d.line((x, GY + 40, x + 14, GY + 40), fill=g(0.25 * v), width=2)

def divider(d, v=1):
    for y in range(700, GY, 28): d.line((540, y, 540, y + 14), fill=g(0.3 * v), width=2)

def spot(soft, cx, v):
    ImageDraw.Draw(soft).polygon([(cx - 40, 640), (cx + 40, 640), (cx + 170, GY), (cx - 170, GY)], fill=g(0.3 * v))

def chip(d, cx, cy, text, k, size=26, filled=False):
    if k <= 0: return
    sc = eback(k, 2.3); f = F(max(6, int(size * sc))); tw = d.textlength(text, font=f)
    w, h = tw + 40 * sc, size * sc + 26 * sc
    if filled:
        d.rounded_rectangle((cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), int(h / 2), fill=g(k))
        b2.KO[0].text((cx - tw / 2, cy - size * sc * 0.62), text, font=f, fill=g(k))
    else:
        d.rounded_rectangle((cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), int(h / 2), outline=g(k), width=3)
        d.text((cx - tw / 2, cy - size * sc * 0.62), text, font=f, fill=g(k))

def both_counters(d, t, lv=1, mv=1):
    networth(d, LX, Lval(t), lv, LPK)
    networth(d, MX, Mval(t), mv, MPK)

def names(d, a=1, lv=0.75, mv=0.75):
    label(d, LX, GY + 22, "LEO", lv * a, 24); label(d, MX, GY + 22, "MIA", mv * a, 24)

# ---------------- scenes ----------------
def sc_intro(d, soft, t, T0):
    a = P(t, T0, 0.3); dots(d)
    landed = t >= S(2)
    lv = 0.45 if landed else 1
    spot(soft, LX, a * (0.3 if landed else 1)); spot(soft, MX, a)
    fig2(d, soft, LX, GY, 0.95, a * lv); fig2(d, soft, MX, GY, 0.95, a)
    both_counters(d, t, a * lv, a)
    if landed:
        chip(d, LX, 760, "BROKE", cl((t - S(2)) / 0.3), 30)
        chip(d, MX, 760, "FREE", cl((t - frac(2, 0.5)) / 0.3), 30, filled=True)
    elif t < S(1):
        chip(d, 540, 760, "$4,000 / MONTH", cl((t - frac(0, 0.55)) / 0.3), 28)
    floor_(d); divider(d, a); names(d, a)

def sc_rewind(d, soft, t, T0):
    a = P(t, T0, 0.25); dots(d)
    fig2(d, soft, LX, GY, 0.95, 0.6 * a); fig2(d, soft, MX, GY, 0.95, 0.6 * a)
    both_counters(d, t, a, a)
    sp = (t - T0) * -14
    clock_face(d, 540, 900, 130, a, math.pi + sp / 12, -math.pi / 2 + sp, w=5)
    for j in range(2):
        x = 470 + j * 70 - 40
        d.polygon([(x + 60, 1080), (x + 60, 1160), (x, 1120)], fill=g(a))
    ImageDraw.Draw(soft).ellipse((390, 750, 690, 1050), fill=g(0.25 * a))
    floor_(d); names(d, a)

def sparkle(d, x, y, r, v):
    d.line((x - r, y, x + r, y), fill=g(v), width=3); d.line((x, y - r, x, y + r), fill=g(v), width=3)

def sc_y1(d, soft, t, T0):
    a = P(t, T0, 0.25); dots(d)
    fig2(d, soft, 150, GY, 0.85, a); fig2(d, soft, 930, GY, 0.85, a)
    networth(d, LX, Lval(t), a, LPK); networth(d, MX, Mval(t), a, MPK)
    k = cl((t - frac(4, 0.35)) / 0.45)
    if k > 0:
        cx = -200 + 570 * ease(k)
        car(d, cx, GY - 4, 0.75, 1)
        for j in range(3):
            ph = (t * 1.5 + j / 3) % 1
            sparkle(d, cx - 100 + j * 100, GY - 120 - 30 * j, 14 * math.sin(ph * math.pi), math.sin(ph * math.pi))
        chip(d, 370, 800, "NEW CAR  -$18K", cl((t - frac(4, 0.6)) / 0.3), 24)
    k2 = cl((t - S(5) + 0.1) / 0.35)
    if k2 > 0:
        car(d, 700, GY - 4, 0.62 * eback(k2, 1.5), 0.45 * k2)
        d.line((640, GY - 50, 670, GY - 40), fill=g(0.6 * k2), width=3)
        for j in range(8): d.point((650 + j * 15, GY - 60 - (j % 3) * 8), fill=g(0.5 * k2))
        chip(d, 710, 800, "OLD CAR  +$500/MO", cl((t - frac(5, 0.4)) / 0.3), 24, filled=True)
    floor_(d); divider(d, a)
    label(d, 150, GY + 22, "LEO", 0.75 * a, 24); label(d, 930, GY + 22, "MIA", 0.75 * a, 24)

def sc_y3(d, soft, t, T0):
    a = P(t, T0, 0.25); dots(d)
    # Leo's apartment grows
    k = cl((t - S(7)) / 0.6)
    if k > 0:
        h = 520 * ease(k)
        d.rectangle((80, GY - h, 470, GY), outline=g(0.75 * k), width=4)
        for r in range(int(h // 90)):
            for c in range(4):
                lit = ((r * 4 + c) * 37 + int(t * 2)) % 5 != 0
                d.rectangle((105 + c * 92, GY - 80 - r * 90, 155 + c * 92, GY - 40 - r * 90), outline=g(0.6 * k), width=3, fill=g(0.35 * k if lit else 0))
        chip(d, 275, GY - h - 50, "RENT  x2", cl((t - frac(7, 0.6)) / 0.3), 24)
    fig2(d, soft, LX, GY, 0.95, a); fig2(d, soft, 900, GY, 0.95, a)
    both_counters(d, t, a, a)
    chip(d, LX, 680, "+ RAISE", cl((t - frac(6, 0.5)) / 0.3), 26, filled=True)
    chip(d, MX, 680, "+ RAISE", cl((t - frac(8, 0.5)) / 0.3), 26, filled=True)
    # Mia's jar
    jk = cl((t - S(9) + 0.1) / 0.3)
    if jk > 0:
        jx0, jx1, jt = 610, 760, 980
        d.rounded_rectangle((jx0, jt, jx1, GY), 24, outline=g(jk), width=5)
        d.rectangle((jx0 + 20, jt - 30, jx1 - 20, jt), outline=g(jk), width=4)
        lvl = cl((t - S(9)) / (E(9) - S(9) + 0.6))
        d.rounded_rectangle((jx0 + 10, GY - 10 - lvl * 240, jx1 - 10, GY - 8), 16, fill=g(0.75 * jk))
        for j in range(5):
            ph = ((t - S(9)) * 2.2 + j / 5) % 1
            if t < E(9) + 0.4:
                cy = 760 + ph * (GY - 20 - lvl * 240 - 760)
                d.ellipse((685 - 18, cy - 8, 685 + 18, cy + 8), outline=g(0.9), width=3)
        label(d, 685, jt - 80, "INVESTED", 0.75 * jk, 22)
    floor_(d); divider(d, a)
    label(d, LX, GY + 22, "LEO", 0.75 * a, 24); label(d, 900, GY + 22, "MIA", 0.75 * a, 24)

def sc_y5(d, soft, t, T0):
    a = P(t, T0, 0.25); dots(d)
    # Leo: slumped at desk, late night
    d.line((70, 1090, 470, 1090), fill=g(0.8 * a), width=5)
    d.line((90, 1090, 90, GY), fill=g(0.6 * a), width=4); d.line((450, 1090, 450, GY), fill=g(0.6 * a), width=4)
    d.rectangle((300, 990, 430, 1080), outline=g(0.8 * a), width=4, fill=g(0.25 * a))
    tired = P(t, frac(10, 0.6), 0.4)
    fig2(d, soft, 200, GY, 0.85, a * (1 - 0.45 * tired), glow=False)
    for j in range(2):
        ph = (t * 0.8 + j * 0.5) % 1
        label(d, 250 + ph * 40, 880 - ph * 110, "Z", 0.6 * tired * math.sin(ph * math.pi), 26 + int(ph * 18))
    clock_face(d, 140, 760, 50, 0.7 * a, math.pi * 0.25, -math.pi / 2 + 0.3, w=4)
    label(d, 140, 830, "2:13 AM", 0.6 * a, 18)
    # Mia: sleeping, money arriving
    d.rectangle((900, 690, 1010, 800), outline=g(0.7 * a), width=4); moon(d, 980, 725, 16, 0.85 * a)
    d.rounded_rectangle((590, 1130, 1010, 1190), 18, outline=g(a), width=5)
    d.line((600, 1190, 600, GY), fill=g(a), width=5); d.line((1000, 1190, 1000, GY), fill=g(a), width=5)
    d.rounded_rectangle((600, 1050, 630, 1190), 10, outline=g(a), width=5)
    d.ellipse((645, 1078, 705, 1136), fill=g(a))
    d.chord((690, 1070, 990, 1180), 180, 360, fill=g(0.85 * a))
    for i, txt in enumerate(["+$97 DIVIDEND", "+$212 DIVIDEND", "+$64 INTEREST"]):
        k = cl((t - frac(11, 0.05 + i * 0.28)) / 0.3)
        if k > 0:
            y = 960 - i * 84 - (1 - eback(k)) * 40
            chip(d, 735, y, txt, k, 22, filled=(i == 0))
    for j in range(2):
        ph = (t * 0.7 + j * 0.5) % 1
        label(d, 700 + ph * 30, 1040 - ph * 100, "Z", 0.5 * math.sin(ph * math.pi), 24 + int(ph * 16))
    both_counters(d, t, a * (1 - 0.3 * tired), a)
    floor_(d); divider(d, a)

def sc_y10(d, soft, t, T0):
    a = P(t, T0, 0.25); dots(d)
    leo_done = t > S(13); mia_done = t > S(14)
    lv = 1 - 0.5 * P(t, S(14), 0.4)
    if leo_done and not mia_done: spot(soft, LX, 0.8)
    if mia_done: spot(soft, MX, 1.2)
    fig2(d, soft, LX, GY, 0.95, a * lv); fig2(d, soft, MX, GY, 0.95, a)
    networth(d, LX, Lval(t), a * lv, LPK, y=600, size=84)
    networth(d, MX, Mval(t), a, MPK, y=600, size=84)
    if mia_done:
        k = t - E(14)
        for j in range(26):
            ang = j * 2.4; sp = 260 + (j * 37) % 200
            x = MX + math.cos(ang) * sp * k; y = 900 + math.sin(ang) * sp * k * 0.6 + 420 * k * k
            if 0 < k < 1.5: d.rectangle((x - 5, y - 5, x + 5, y + 5), fill=g(0.9 * (1 - k / 1.5)))
    floor_(d); divider(d, a); names(d, a, 0.75 * lv)

def sc_compare(d, soft, t, T0):
    a = P(t, T0, 0.25); dots(d)
    fig2(d, soft, LX, GY, 0.95, 0.55 * a); fig2(d, soft, MX, GY, 0.95, a)
    chip(d, LX, 640, "$4,000/MO", cl((t - frac(15, 0.2)) / 0.3), 28)
    chip(d, MX, 640, "$4,000/MO", cl((t - frac(15, 0.35)) / 0.3), 28)
    k = cl((t - frac(15, 0.5)) / 0.3)
    if k > 0: label(d, 540, 615, "=", k, int(60 * eback(k)))
    for i, (lt, mt) in enumerate([("NEW CAR", "OLD CAR"), ("BIG APARTMENT", "INVESTED RAISES"), ("UPGRADES", "COMPOUNDING")]):
        kk = cl((t - (S(16) - 0.05 + i * 0.22)) / 0.3)
        chip(d, LX, 760 + i * 80, lt, kk * 0.6, 22)
        chip(d, MX, 760 + i * 80, mt, kk, 22, filled=True)
    floor_(d); divider(d, a); names(d, a)

def sc_choice(d, soft, t, T0):
    a = P(t, T0, 0.25); dots(d)
    pul = 1 + 0.04 * math.sin(t * 7)
    spot(soft, LX, 0.6); spot(soft, MX, 0.6)
    fig2(d, soft, LX, GY, 0.95, a); fig2(d, soft, MX, GY, 0.95, a)
    f = F(int(108 * pul))
    for txt, cx in (("LEO", LX), ("MIA", MX)):
        tw = d.textlength(txt, font=f); d.text((cx - tw / 2, 560), txt, font=f, fill=g(a))
    label(d, 540, 600, "OR", a, 40)
    k = cl((t - frac(18, 0.4)) / 0.3)
    if k > 0:
        chip(d, 540, 820, "COMMENT BELOW", k, 34, filled=True)
        bo = abs(math.sin(t * 6)) * 24
        d.polygon([(510, 900 + bo), (570, 900 + bo), (540, 950 + bo)], fill=g(k))
    floor_(d); divider(d, a); names(d, a)

def sc_follow(d, soft, t, T0):
    a = P(t, T0, 0.3); dots(d)
    spot(soft, 540, 1.2)
    fig2(d, soft, 540, GY, 1.0, a)
    sc = eback(a, 2.2) * (1 + 0.04 * math.sin(t * 7))
    f = F(max(6, int(130 * sc))); tw = d.textlength("PART 5", font=f)
    d.text((540 - tw / 2, 560 - 65 * sc), "PART 5", font=f, fill=g(a))
    label(d, 540, 720, "MIA'S EXACT PLAN", a, 34, 6)
    chip(d, 540, 860, "+ FOLLOW", cl((t - frac(19, 0.1)) / 0.3), 40, filled=True)
    floor_(d)

SC = {"intro": sc_intro, "rewind": sc_rewind, "y1": sc_y1, "y3": sc_y3, "y5": sc_y5, "y10": sc_y10,
      "compare": sc_compare, "choice": sc_choice, "follow": sc_follow}
def pill_for(nm, t):
    if nm == "intro": return "10 YEARS LATER" if t >= S(1) - 0.1 else "SAME SALARY"
    return {"rewind": "10 YEARS EARLIER", "y1": "YEAR 1", "y3": "YEAR 3", "y5": "YEAR 5", "y10": "YEAR 10",
            "compare": "THE DIFFERENCE", "choice": "BE HONEST", "follow": "QUIET COMPOUND"}[nm]
keys = sorted(STARTS); SCENES = []
for j, k in enumerate(keys):
    a = 0.0 if j == 0 else S(k) - 0.2
    b = (S(keys[j + 1]) - 0.2) if j + 1 < len(keys) else TOTAL
    SCENES.append((a, b, pill_for(STARTS[k], 0), SC[STARTS[k]]))

# pill text can change inside intro: patch render_raw's pill via scene tuple swap
_orig_render_raw = b2.render_raw
def render_raw(i, t):
    if SCENES[i][3] is sc_intro:
        b2.SCENES[i] = (SCENES[i][0], SCENES[i][1], pill_for("intro", t), sc_intro)
    return _orig_render_raw(i, t)
b2.render_raw = render_raw

SHAKE = [S(2), E(4) - 0.3, frac(7, 0.4), E(9), E(13), E(14), S(16), frac(18, 0.4)]
def cam(i, t):
    T0, T1 = SCENES[i][0], SCENES[i][1]
    lt = t - T0
    s = (1 + 0.14 * (1 - ease(lt / 0.5))) * (1 + 0.07 * cl(lt / (T1 - T0)))
    tx = 14 * math.sin(t * 0.9 + i); ty = 10 * math.sin(t * 0.7 + i * 2); rot = 0.7 * math.sin(t * 0.5 + i)
    for k in SHAKE:
        dt = t - k
        if 0 <= dt < 0.5:
            amp = 24 * math.exp(-dt * 8)
            tx += amp * math.sin(dt * 70); ty += amp * math.cos(dt * 55); rot += amp * 0.05 * math.sin(dt * 60)
            s *= 1 + 0.045 * math.exp(-dt * 10)
    return s, tx, ty, rot

b2.SCENES = list(SCENES); b2.cam = cam; b2.TD = 0.42
b2.TR_TYPES = ["whip", "zoom", "slide", "slide", "zoom", "whip", "zoom", "slide"]
b2.PUNCH_KEYS = []

if __name__ == "__main__":
    pass
    if sys.argv[1] == "preview":
        ts = [float(x) for x in sys.argv[2:]]
        ims = [Image.fromarray(b3.frame(int(t * FPS))).resize((270, 480)) for t in ts]
        sh = Image.new("L", (270 * len(ims), 480))
        for i, im in enumerate(ims): sh.paste(im, (i * 270, 0))
        sh.save("preview.png")
    elif sys.argv[1] == "times":
        for i, (a, b, s) in enumerate(SEG): print(i, round(a, 2), round(b, 2), s)
    else:
        N = int(TOTAL * FPS); K = 12
        jobs = [(i, i * N // K, (i + 1) * N // K) for i in range(K)]
        with Pool(2) as pool:
            for _ in pool.imap_unordered(b3.render_chunk, jobs): pass
