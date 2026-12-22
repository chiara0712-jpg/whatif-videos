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
import hires
from multiprocessing import Pool

FPS = 60
hires.FPS = FPS

# "The Form": Ava vs Ben, same $5,000/mo job at 25. Ava takes the 5 % employer match ($250 + $250/mo), Ben skips it.
# ~7 %/yr: $500/mo -> $86.5K after 10 yrs, $610K after 30 yrs; the match half grows to ~$305K.
LINES = ["Same job, same pay. One left three hundred grand on the table.",
 "Without even noticing.",
 "Ava and Ben, both twenty-five.", "HR slides over one form.",
 "Put in five percent, the company matches it.", "Ben skips it. Bigger paycheck.",
 "Ava signs.", "Two hundred fifty from her. Two hundred fifty, free.",
 "Ten years in.", "Ava's plan: eighty-six thousand.", "Ben's extra cash? Takeout and a new phone.",
 "Age fifty-five.", "Ben. Zero.", "Ava. Six hundred ten thousand.",
 "Half of it came from the match.",
 "It was one signature."]
STARTS = {0: "hook", 2: "day1", 4: "choice", 8: "y10", 11: "reveal", 15: "end"}
HL = {"SAME", "PAY.", "THREE", "HUNDRED", "THOUSAND", "DOLLARS.", "NOTICING.", "AVA", "BEN.", "TWENTY-FIVE.",
      "ONE", "FORM.", "FIVE", "PERCENT,", "MATCHES", "SKIPS", "PAYCHECK.", "SIGNS.", "FIFTY", "FREE.",
      "TEN", "YEARS", "EIGHTY-SIX", "THOUSAND.", "TAKEOUT", "UPGRADES.", "FIFTY-FIVE.", "ZERO.", "AVA.",
      "SIX", "MATCH.", "SIGNATURE.", "GRAND", "TABLE.", "HALF", "PHONE."}

if __name__ == "__main__" and sys.argv[1] == "lines":
    json.dump({"lines": LINES, "starts": sorted(STARTS)}, open("lines.json", "w")); sys.exit()

SEG = [tuple(x) for x in json.load(open(os.path.join(EP, "seg.json")))]
TOTAL = round(SEG[-1][1] + 1.6, 2)
b3.SEG = SEG; b3.TOTAL = TOTAL; b3.HL = HL; b3.CAP = b3.mkcap()
S, E = b3.S, b3.E
def frac(i, f): return S(i) + (E(i) - S(i)) * f

BX, AX = 260, 820   # Ben left, Ava right
def Bval(t):
    if t < S(2) - 0.2: return None
    return 0
def Aval(t):
    if t < S(2) - 0.2: return None
    return keyed(t, [(S(7), 0), (E(7), 6196), (S(9), 6196), (frac(9, 0.85), 86542),
                     (S(13), 86542), (frac(13, 0.75), 609985)])
APK = [E(7), frac(9, 0.85), frac(13, 0.75)]
BPK = [frac(12, 0.5)]
def counters(d, t, bv=1, av=1, y=560, size=72, bx=BX, ax=AX):
    networth(d, bx, Bval(t), bv, BPK, y=y, size=size, cap="BEN'S PLAN")
    networth(d, ax, Aval(t), av, APK, y=y, size=size, cap="AVA'S PLAN")

# --- characters: Ben wears headphones, Ava has curly hair ---
def ben(d, soft, cx, base, s, v, glow=True):
    fig2(d, soft, cx, base, s, v, glow)
    hy = base - 262 * s
    d.arc((cx - 50 * s, hy - 52 * s, cx + 50 * s, hy + 40 * s), 190, 350, fill=g(v), width=max(2, int(7 * s)))
    for dx in (-1, 1):
        d.rounded_rectangle((cx + dx * 50 * s - 11 * s, hy - 10 * s, cx + dx * 50 * s + 11 * s, hy + 26 * s), int(8 * s), fill=g(v))
def ava(d, soft, cx, base, s, v, glow=True):
    fig2(d, soft, cx, base, s, v, glow)
    hy = base - 262 * s
    for j in range(7):
        ang = math.pi * (0.95 + j * 0.185)
        x = cx + math.cos(ang) * 40 * s; y = hy + math.sin(ang) * 40 * s
        d.ellipse((x - 15 * s, y - 15 * s, x + 15 * s, y + 15 * s), fill=g(v))

# --- props ---
def form(d, cx, cy, s, v, signed=0.0, crossed=0.0):
    if v <= 0: return
    w, h = 170 * s, 220 * s
    d.rectangle((cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), outline=g(v), width=max(2, int(5 * s)), fill=0)
    d.rectangle((cx - 40 * s, cy - h / 2 - 12 * s, cx + 40 * s, cy - h / 2 + 10 * s), fill=g(v))  # clip
    label(d, cx, cy - h / 2 + 24 * s, "MATCH 5%", v, max(8, int(20 * s)), 2)
    for j in range(4):
        y = cy - 40 * s + j * 26 * s
        d.line((cx - w / 2 + 22 * s, y, cx + w / 2 - 22 * s - (j % 2) * 30 * s, y), fill=g(0.5 * v), width=max(1, int(3 * s)))
    yl = cy + h / 2 - 34 * s
    d.line((cx - w / 2 + 22 * s, yl, cx + w / 2 - 22 * s, yl), fill=g(v), width=max(1, int(3 * s)))
    if signed > 0: signature(d, cx, yl - 12 * s, 0.55 * s, signed, v)
    if crossed > 0:
        k = ease(crossed)
        d.line((cx - w / 2, cy - h / 2, cx - w / 2 + w * k, cy - h / 2 + h * k), fill=g(v), width=max(2, int(8 * s)))
        if crossed > 0.5:
            k2 = ease((crossed - 0.5) * 2)
            d.line((cx + w / 2, cy - h / 2, cx + w / 2 - w * k2, cy - h / 2 + h * k2), fill=g(v), width=max(2, int(8 * s)))

def signature(d, cx, cy, s, k, v, width=4):
    """a looping hand-drawn signature, revealed left to right by k (0..1)."""
    pts = []
    n = 90
    for i in range(int(n * cl(k)) + 1):
        u = i / n
        ph = 2 * math.pi * 3.5 * u
        amp = (1 - 0.55 * u) * (0.75 + 0.35 * math.sin(u * 9))
        x = cx + (-120 + 240 * u - 16 * math.sin(ph) * amp) * s
        y = cy + (-34 * math.cos(ph) * amp + 26 * math.sin(u * math.pi) * 0.4 + 30 * (u - 0.5) ** 3 * 4) * s
        pts.append((x, y))
    if len(pts) > 1: d.line(pts, fill=g(v), width=max(2, int(width * max(0.6, s))), joint="curve")

def tower(d, soft, cx, base, s, v):
    w = 150 * s; top = base - 360 * s
    d.rectangle((cx - w / 2, top, cx + w / 2, base), outline=g(v), width=max(2, int(5 * s)))
    for r in range(6):
        for c in (-1, 1):
            x = cx + c * 36 * s; y = top + 40 * s + r * 50 * s
            d.rectangle((x - 13 * s, y, x + 13 * s, y + 26 * s), outline=g(0.7 * v), width=2)
    label(d, cx, top - 40 * s, "THE COMPANY", 0.8 * v, max(10, int(20 * s)), 4)
    ImageDraw.Draw(soft).rectangle((cx - w, top - 20, cx + w, base), fill=g(0.1 * v))

def jar(d, soft, cx, base, fill, v, s=1.0):
    w, h = 150 * s, 220 * s
    d.rounded_rectangle((cx - w / 2, base - h, cx + w / 2, base), int(26 * s), outline=g(v), width=max(2, int(5 * s)))
    d.rectangle((cx - w / 2 + 14 * s, base - h - 26 * s, cx + w / 2 - 14 * s, base - h), outline=g(v), width=max(2, int(5 * s)))
    fh = (h - 16 * s) * cl(fill)
    if fh > 2:
        rows = int(fh / (22 * s))
        for r in range(rows):
            y = base - 14 * s - r * 22 * s
            for c in (-1, 0, 1):
                x = cx + c * 38 * s + (r % 2) * 8 * s
                d.ellipse((x - 18 * s, y - 9 * s, x + 18 * s, y + 9 * s), outline=g(v), width=3, fill=0)
        ImageDraw.Draw(soft).ellipse((cx - w, base - fh - 40, cx + w, base + 20), fill=g(0.2 * v))

def coin_arc(d, x0, y0, x1, y1, t, t0, t1, v, n=4, h=160):
    if t < t0 or t > t1: return
    for j in range(n):
        ph = ((t - t0) * 1.4 + j / n) % 1
        x = x0 + (x1 - x0) * ph; y = y0 + (y1 - y0) * ph - h * math.sin(ph * math.pi)
        d.ellipse((x - 17, y - 17, x + 17, y + 17), outline=g(v), width=4, fill=0)
        d.text((x - 8, y - 16), "$", font=F(24), fill=g(v))

def badge(d, cx, cy, txt, v, s=1.0, sub="AGE"):
    if v <= 0: return
    d.line((cx - 40 * s, cy - 130 * s, cx, cy - 70 * s), fill=g(0.6 * v), width=3)
    d.line((cx + 40 * s, cy - 130 * s, cx, cy - 70 * s), fill=g(0.6 * v), width=3)
    w, h = 140 * s, 150 * s
    d.rounded_rectangle((cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), int(14 * s), outline=g(v), width=4, fill=0)
    d.rectangle((cx - 16 * s, cy - h / 2 + 8 * s, cx + 16 * s, cy - h / 2 + 16 * s), fill=g(v))
    label(d, cx, cy - h / 2 + 26 * s, sub, 0.7 * v, max(8, int(16 * s)), 4)
    f = F(max(6, int(62 * s))); tw = d.textlength(txt, font=f)
    d.text((cx - tw / 2, cy - 18 * s), txt, font=f, fill=g(v))

def takeout(d, cx, base, s, v):
    d.polygon([(cx - 40 * s, base - 80 * s), (cx + 40 * s, base - 80 * s), (cx + 30 * s, base), (cx - 30 * s, base)], outline=g(v), width=max(2, int(4 * s)))
    d.arc((cx - 26 * s, base - 120 * s, cx + 26 * s, base - 60 * s), 180, 360, fill=g(v), width=max(2, int(4 * s)))

def phone(d, cx, cy, s, v):
    d.rounded_rectangle((cx - 34 * s, cy - 60 * s, cx + 34 * s, cy + 60 * s), int(12 * s), outline=g(v), width=max(2, int(4 * s)))
    label(d, cx, cy - 12 * s, "NEW", v, max(8, int(16 * s)), 2)

def confetti(d, cx, cy, kk):
    for j in range(30):
        ang = j * 2.3; spd = 230 + (j * 43) % 210
        x = cx + math.cos(ang) * spd * kk; y = cy + math.sin(ang) * spd * kk * 0.5 + 420 * kk * kk
        if 0 < kk < 1.4:
            r = 6 + (j % 3) * 2
            d.line((x - r, y, x + r, y), fill=g(0.9 * (1 - kk / 1.4)), width=4)

def names(d, a, bv=0.75, av=0.75, bx=BX, ax=AX):
    label(d, bx, GY + 22, "BEN", bv * a, 24); label(d, ax, GY + 22, "AVA", av * a, 24)

# ---------------- scenes ----------------
def sc_hook(d, soft, t, T0):
    a = 1.0; dots(d)
    counters(d, t)
    spot(soft, BX, 0.7); spot(soft, AX, 1)
    ben(d, soft, BX, GY, 0.95, a); ava(d, soft, AX, GY, 0.95, a)
    form(d, 540, 820, 0.85, a, signed=cl((t + 0.6) / 1.6))
    chip(d, AX, 880, "$305K FREE", 1.0, 28, filled=True)
    k = cl((t - S(1)) / 0.3)
    if k > 0:
        f = F(int(130 * eback(k, 2.2))); tw = d.textlength("?", font=f)
        d.text((BX - tw / 2, 760), "?", font=f, fill=g(k))
    floor_(d); divider(d, 0.6); names(d, a)

def sc_day1(d, soft, t, T0):
    a = P(t, T0, 0.25); dots(d); counters(d, t, a, a)
    badge(d, 540, 840, "25", cl((t - T0 - 0.1) / 0.3), 0.9)
    ben(d, soft, BX, GY, 0.85, a); ava(d, soft, AX, GY, 0.85, a)
    # table
    d.line((150, GY - 130, 930, GY - 130), fill=g(0.6 * a), width=6)
    for x in (190, 890): d.line((x, GY - 130, x, GY), fill=g(0.6 * a), width=5)
    k = cl((t - S(3)) / 0.5)
    if k > 0:
        for x in (BX + 130, AX - 130):
            fx = 540 + (x - 540) * ease(k)
            form(d, fx, GY - 230, 0.55, k)
    floor_(d); names(d, a)

def sc_choice(d, soft, t, T0):
    a = P(t, T0, 0.25); dots(d); counters(d, t, a, a)
    # left: Ben pushes the form away, paycheck chip
    ben(d, soft, 140, GY, 0.8, a)
    cr = cl((t - S(5)) / 0.5)
    form(d, 330 - 60 * ease(cr), GY - 200, 0.6, a * (1 - 0.5 * cr), crossed=cr)
    chip(d, 230, 790, "+$250 PAYCHECK", cl((t - frac(5, 0.55)) / 0.3), 22)
    # right: Ava signs, money from her and from the company flows into a jar
    ava(d, soft, 640, GY, 0.8, a)
    form(d, 640, GY - 105, 0.5, a * (1 - cl((t - S(7)) / 0.4)), signed=cl((t - S(6)) / 0.7))
    tk = cl((t - S(7)) / 0.4)
    if tk > 0:
        tower(d, soft, 960 + (1 - ease(tk)) * 200, GY, 0.62, tk * a)
    jar(d, soft, 800, GY, keyed(t, [(S(7), 0.0), (E(7), 0.3)]), a, 0.75)
    coin_arc(d, 650, 1050, 800, GY - 160, t, S(7), E(7) + 0.3, a, n=3, h=120)
    coin_arc(d, 960, 1000, 800, GY - 160, t, frac(7, 0.5), E(7) + 0.3, a, n=3, h=120)
    chip(d, 640, 790, "$250 HER", cl((t - frac(7, 0.1)) / 0.3), 22, filled=True)
    chip(d, 880, 860, "$250 FREE", cl((t - frac(7, 0.55)) / 0.3), 22, filled=True)
    divider(d, 0.4 * a)
    floor_(d); label(d, 140, GY + 22, "BEN", 0.75 * a, 24); label(d, 640, GY + 22, "AVA", 0.75 * a, 24)

def sc_y10(d, soft, t, T0):
    a = P(t, T0, 0.25); dots(d); counters(d, t, a, a)
    badge(d, 540, 840, "35", cl((t - T0) / 0.3), 0.85)
    ava(d, soft, 940, GY, 0.75, a)
    jar(d, soft, 740, GY, keyed(t, [(T0, 0.3), (frac(9, 0.85), 0.85)]), a, 1.0)
    spot(soft, 740, 0.6 * cl((t - S(9)) / 0.3))
    ben(d, soft, 140, GY, 0.75, a)
    bk = cl((t - S(10)) / 0.3)
    for j in range(3):
        kk = cl((t - S(10) - j * 0.18) / 0.3)
        if kk > 0: takeout(d, 270 + j * 70, GY - (1 - ebounce(kk)) * 200, 0.8, kk * a)
    pk = cl((t - frac(10, 0.55)) / 0.3)
    if pk > 0: phone(d, 330, 1000, eback(pk, 2.0), a)
    chip(d, 290, 880, "SPENT", cl((t - frac(10, 0.8)) / 0.3), 22)
    floor_(d); divider(d, 0.5 * a); names(d, a, bx=140, ax=940)

def sc_reveal(d, soft, t, T0):
    a = P(t, T0, 0.25); dots(d)
    bd = t > frac(12, 0.5); ad = t > frac(13, 0.75)
    bv = 1 - 0.45 * P(t, frac(13, 0.75), 0.4)
    if bd and not ad: spot(soft, BX, 0.8)
    if ad: spot(soft, AX, 1.3)
    ben(d, soft, BX, GY, 0.95, a * bv); ava(d, soft, AX, GY, 0.95, a)
    networth(d, 300, Bval(t), a * bv, BPK, y=600, size=66, cap="BEN'S PLAN")
    networth(d, 780, Aval(t), a, APK, y=600, size=66, cap="AVA'S PLAN")
    badge(d, 540, 850, "55", a, 0.95)
    if ad:
        confetti(d, AX, 880, t - frac(13, 0.75))
    mk = cl((t - S(14)) / 0.35)
    if mk > 0:
        chip(d, AX, 760, "$305K = THE MATCH", mk, 22, filled=True)
    floor_(d); divider(d, a); names(d, a, 0.75 * bv, 0.75)

def sc_end(d, soft, t, T0):
    a = P(t, T0, 0.25); dots(d)
    k = cl((t - T0 - 0.1) / 1.1)
    d.line((240, 1060, 840, 1060), fill=g(0.7 * a), width=4)
    label(d, 270, 1080, "X", 0.7 * a, 30)
    signature(d, 560, 1010, 1.9, k, a, width=6)
    ImageDraw.Draw(soft).ellipse((260, 900, 860, 1120), fill=g(0.18 * a * k))
    fk = cl((t - frac(15, 0.55)) / 0.3)
    chip(d, 540, 820, "1 SIGNATURE = $305K", fk, 30, filled=True)
    floor_(d, 0.4)

SC = {"hook": sc_hook, "day1": sc_day1, "choice": sc_choice, "y10": sc_y10, "reveal": sc_reveal, "end": sc_end}
PILLS = {"hook": "SAME JOB, SAME PAY", "day1": "DAY ONE", "choice": "THE FORM", "y10": "10 YEARS IN",
         "reveal": "AGE 55", "end": "ONE SIGNATURE"}
keys = sorted(STARTS); SCENES = []
for j, k in enumerate(keys):
    a0 = -0.6 if j == 0 else S(k) - 0.2
    b0 = (S(keys[j + 1]) - 0.2) if j + 1 < len(keys) else TOTAL
    SCENES.append((a0, b0, PILLS[STARTS[k]], SC[STARTS[k]]))

SHAKE = [S(1), frac(5, 0.3), S(6), frac(7, 0.55), frac(9, 0.85), frac(12, 0.5), frac(13, 0.75), S(14)]
def cam(i, t):
    T0, T1 = SCENES[i][0], SCENES[i][1]
    lt = t - T0; p = cl(lt / (T1 - T0))
    # new for this episode: slow vertical crane (alternating up/down), gentle push-in
    dirn = 1 if i % 2 == 0 else -1
    s = (1 + 0.09 * (1 - ease(lt / 0.45))) * (1.04 + 0.03 * ein(p))
    tx = 7 * math.sin(t * 0.6 + i); ty = dirn * (-24 + 48 * ein(p)); rot = 0.3 * math.sin(t * 0.45 + i)
    for k in SHAKE:
        dt = t - k
        if 0 <= dt < 0.5:
            amp = 20 * math.exp(-dt * 8)
            tx += amp * math.sin(dt * 70); ty += amp * math.cos(dt * 55); rot += amp * 0.05 * math.sin(dt * 60)
            s *= 1 + 0.04 * math.exp(-dt * 10)
    return s, tx, ty, rot

b2.SCENES = list(SCENES); b2.cam = cam; b2.TD = 0.42
b2.TR_TYPES = ["zoom", "slide", "whip", "zoom", "slide"]

if __name__ == "__main__":
    os.chdir(EP)
    if sys.argv[1] == "preview":
        ts = [float(x) for x in sys.argv[2:]]
        ims = [Image.fromarray(hires.frame(int(t * FPS))).resize((270, 480), Image.LANCZOS) for t in ts]
        sh = Image.new("L", (270 * len(ims), 480))
        for i, im in enumerate(ims): sh.paste(im, (i * 270, 0))
        sh.save("preview.png")
    elif sys.argv[1] == "times":
        for i, (a0, b0, s) in enumerate(SEG): print(i, round(a0, 2), round(b0, 2), s)
        print("TOTAL", TOTAL)
    else:
        N = int(TOTAL * FPS); K = 24
        jobs = [(i, i * N // K, (i + 1) * N // K) for i in range(K)]
        with Pool(2) as pool:
            for ci in pool.imap_unordered(hires.render_chunk, jobs): print("chunk", ci, flush=True)
