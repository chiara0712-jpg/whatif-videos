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

# "Dollar Steps": easy advice for YOU = the 52-week savings challenge, started on New Year's Day (Fri 1 Jan 2027).
# Week n: save $n. Week 26 total = 26*27/2 = $351. Week 52 total = 52*53/2 = $1,378.
# Repeat every year for 20 years at ~7 %/yr: 1,378 x ((1.07^20 - 1) / 0.07) = 1,378 x 40.995 ~ $56,491.
LINES = ["Want thirteen seventy-eight next Christmas? Start Friday.",
 "Week one, save one dollar.",
 "Week two, two dollars.",
 "Week three, three.",
 "So small, you won't feel it.",
 "By June? Three hundred fifty-one.",
 "Be honest. Who got your money this year?",
 "Stores. Apps. Card interest.",
 "Next year, you get paid first.",
 "Week fifty-two? Fifty-two dollars.",
 "Total: thirteen seventy-eight. All yours.",
 "Twenty years. Two versions of you.",
 "Spender you? Zero.",
 "Saver you? About fifty-six thousand.",
 "Tonight, open a savings pot.",
 "Next Christmas, thirteen seventy-eight is yours."]
STARTS = {0: "hook", 1: "steps", 6: "mirror", 9: "total", 11: "twoyou", 14: "end"}
HL = {"THIRTEEN", "SEVENTY-EIGHT", "CHRISTMAS?", "FRIDAY.", "ONE", "DOLLAR.", "TWO", "DOLLARS.", "THREE,", "THREE.",
      "SMALL,", "FEEL", "JUNE?", "FIFTY-ONE.", "HONEST.", "YOUR", "MONEY", "STORES.", "APPS.", "CARD", "INTEREST.",
      "YOU", "PAID", "FIRST.", "FIFTY-TWO?", "FIFTY-TWO", "TOTAL:", "YOURS.", "TWENTY", "YEARS.", "OPEN", "SAVINGS", "VERSIONS", "SPENDER", "ZERO.",
      "SAVER", "FIFTY-SIX", "THOUSAND.", "TONIGHT,", "POT", "TWENTY-SEVEN.", "CHRISTMAS,", "YOURS.", "SEVENTY-EIGHT."}

if __name__ == "__main__" and sys.argv[1] == "lines":
    json.dump({"lines": LINES, "starts": sorted(STARTS)}, open("lines.json", "w")); sys.exit()

SEG = [tuple(x) for x in json.load(open(os.path.join(EP, "seg.json")))]
TOTAL = round(SEG[-1][1] + 1.0, 2)
b3.SEG = SEG; b3.TOTAL = TOTAL; b3.HL = HL; b3.CAP = b3.mkcap()
S, E = b3.S, b3.E
def frac(i, f): return S(i) + (E(i) - S(i)) * f

GOAL = 1378; FV = 56491
def Mval(t):
    return keyed(t, [(frac(0, 0.9), GOAL), (S(1) - 0.1, 0), (frac(1, 0.6), 0), (frac(1, 0.8), 1), (frac(2, 0.6), 1),
                     (frac(2, 0.8), 3), (frac(3, 0.4), 3), (frac(3, 0.6), 6), (frac(5, 0.3), 6), (frac(5, 0.85), 351),
                     (frac(10, 0.2), 351), (frac(10, 0.6), GOAL), (S(14), GOAL)])
MPK = [frac(0, 0.05), frac(1, 0.8), frac(2, 0.8), frac(3, 0.6), frac(5, 0.85), frac(10, 0.6), frac(15, 0.7)]
def counter(d, t, v=1, cx=540, y=540, size=84):
    cap = "NEXT CHRISTMAS" if t < S(1) - 0.1 else "YOUR MONEY"
    networth(d, cx, Mval(t), v, MPK, y=y, size=size, cap=cap)

# --- character: YOU wears earmuffs (new accessory, winter) ---
def you(d, soft, cx, base, s, v, glow=True, crown=0.0, bags=0.0, sad=False):
    fig2(d, soft, cx, base, s, v, glow)
    if v <= 0: return
    hy = base - 262 * s; w = max(2, int(6 * s))
    d.arc((cx - 48 * s, hy - 52 * s, cx + 48 * s, hy + 30 * s), 190, 350, fill=g(v), width=w)
    for sx in (-1, 1):
        x = cx + sx * 44 * s
        d.ellipse((x - 20 * s, hy - 8 * s, x + 20 * s, hy + 32 * s), fill=0, outline=g(v), width=w)
        d.ellipse((x - 9 * s, hy + 3 * s, x + 9 * s, hy + 21 * s), fill=g(0.6 * v))
    if crown > 0:
        e = ease(crown); cy = hy - 62 * s - 30 * (1 - e)
        pts = [(cx - 38 * s, cy), (cx - 38 * s, cy - 38 * s), (cx - 19 * s, cy - 16 * s), (cx, cy - 44 * s),
               (cx + 19 * s, cy - 16 * s), (cx + 38 * s, cy - 38 * s), (cx + 38 * s, cy)]
        d.polygon(pts, fill=g(v * crown))
    if bags > 0:
        for sx, dx in ((-1, 95), (1, 95)):
            x = cx + sx * dx * s; y = base - 60 * s
            d.rectangle((x - 30 * s, y - 40 * s, x + 30 * s, y + 40 * s), outline=g(v * bags), width=w, fill=0)
            d.arc((x - 16 * s, y - 62 * s, x + 16 * s, y - 22 * s), 180, 360, fill=g(v * bags), width=w)

# --- props ---
def coin_col(d, x, base, n, w, ch, v, top_lab=None):
    """a column of n flat coins (one per dollar), x = centre."""
    for k in range(n):
        y = base - k * ch
        d.rounded_rectangle((x - w / 2, y - ch + 3, x + w / 2, y), int(ch / 2), outline=g(v * (0.55 + 0.45 * (k == n - 1))), width=3, fill=0)
    if top_lab: label(d, x, base - n * ch - 40, top_lab, v, 26, 2)

def big_steps(d, soft, t, a):
    """weeks 1-3 as three big coin columns; YOU hops onto the newest one."""
    xs = [300, 540, 780]; ch = 70; w = 170
    on = 0; hop = 0
    for j in range(3):
        k = cl((t - frac(1 + j, 0.55)) / 0.3)
        if k <= 0: continue
        n = j + 1
        rise = 1 - eback(k, 2)
        coin_col(d, xs[j], GY + rise * 60, n, w, ch, a * k)
        chip(d, xs[j], GY + 60, "WEEK {}".format(n), k * a, 24)
        label(d, xs[j], GY - n * ch - 46, "+${}".format(n), a * k, 34, 2)
        on = j; hop = cl((t - frac(1 + j, 0.6)) / 0.35)
    if t >= frac(1, 0.55):
        prev_x = xs[on - 1] if on > 0 else 140; prev_h = on * ch if on > 0 else 0
        e = ein(hop)
        x = prev_x + (xs[on] - prev_x) * e
        hgt = prev_h + ((on + 1) * ch - prev_h) * e + 120 * math.sin(math.pi * e)
        you(d, soft, x, GY - hgt, 0.62, a, glow=False)
    else:
        you(d, soft, 140, GY, 0.62, a, glow=False)

def coffee(d, cx, cy, v):
    if v <= 0: return
    d.polygon([(cx - 55, cy - 70), (cx + 55, cy - 70), (cx + 42, cy + 70), (cx - 42, cy + 70)], fill=0, outline=g(v))
    d.line([(cx - 55, cy - 70), (cx + 55, cy - 70), (cx + 42, cy + 70), (cx - 42, cy + 70), (cx - 55, cy - 70)], fill=g(v), width=5)
    d.rounded_rectangle((cx - 64, cy - 92, cx + 64, cy - 70), 8, outline=g(v), width=5)
    d.line((cx - 50, cy - 10, cx + 50, cy - 10), fill=g(0.5 * v), width=3)
    for j in range(3):
        x = cx - 26 + j * 26
        d.arc((x - 12, cy - 150, x + 12, cy - 100), 90, 270, fill=g(0.5 * v), width=3)

def many_steps(d, soft, t, a, p):
    """26 weeks of steps growing into a staircase (p 0..1)."""
    n = 26; x0, x1 = 130, 950; w = (x1 - x0) / n; unit = 13
    shown = int(1 + (n - 1) * ein(p))
    for j in range(shown):
        x = x0 + w * (j + 0.5); h = (j + 1) * unit
        d.rounded_rectangle((x - w / 2 + 3, GY - h, x + w / 2 - 3, GY), 4, outline=g(a * (0.45 + 0.55 * (j == shown - 1))), width=3, fill=0)
    xt = x0 + w * (shown - 0.5); ht = shown * unit
    you(d, soft, xt, GY - ht, 0.42, a, glow=False)
    label(d, x0 + 40, GY + 20, "JAN", 0.6 * a, 22, 3)
    if p > 0.9: label(d, x1 - 40, GY + 20, "JUNE", a, 24, 3)

def grab_box(d, cx, cy, txt, v, wob):
    d.rounded_rectangle((cx - 110, cy - 60 + wob, cx + 110, cy + 60 + wob), 16, outline=g(v), width=5, fill=0)
    label(d, cx, cy - 16 + wob, txt, v, 28, 3)

def flying_coin(d, x0, y0, x1, y1, k, v, r=22):
    if k <= 0 or k >= 1: return
    e = ein(k); x = x0 + (x1 - x0) * e; y = y0 + (y1 - y0) * e - 140 * math.sin(math.pi * e)
    d.ellipse((x - r, y - r, x + r, y + r), outline=g(v), width=4, fill=0)
    label(d, x, y - 13, "$", v, 22, 0)

def week_grid(d, cx, cy, v, p, t):
    """52 small squares (4 x 13), filling in order; the last one is big."""
    cols, rows = 13, 4; sz = 58; gap = 8
    W0 = cols * sz + (cols - 1) * gap; x0 = cx - W0 / 2; y0 = cy - (rows * sz + (rows - 1) * gap) / 2
    filled = int(52 * ein(p))
    for j in range(52):
        r, c = divmod(j, cols)
        x = x0 + c * (sz + gap); y = y0 + r * (sz + gap)
        on = j < filled
        d.rounded_rectangle((x, y, x + sz, y + sz), 8, outline=g(v * (0.8 if on else 0.3)), width=3, fill=g(v * 0.35) if on else 0)
    label(d, cx, y0 - 50, "52 WEEKS", 0.75 * v, 24, 5)

def gift(d, soft, cx, base, v, open_k, tag="$1,378"):
    if v <= 0: return
    w, h = 300, 220
    d.rectangle((cx - w / 2, base - h, cx + w / 2, base), outline=g(v), width=6, fill=0)
    d.line((cx, base - h, cx, base), fill=g(0.7 * v), width=6)
    e = ease(open_k); ly = base - h - 40 - 150 * e; rot = 18 * e
    lx = cx + 270 * e
    d.rectangle((lx - w / 2 - 20, ly, lx + w / 2 + 20, ly + 40), outline=g(v), width=6, fill=0)
    for sx in (-1, 1):
        d.ellipse((lx + sx * 50 - 40, ly - 50, lx + sx * 50 + 40, ly), outline=g(v), width=5)
    if open_k > 0:
        ImageDraw.Draw(soft).ellipse((cx - 200, base - h - 220, cx + 200, base - h + 60), fill=g(0.35 * v * e))
        chip(d, cx, base - h - 110 * e, tag, e * v, 44, filled=True)
    else:
        d.rounded_rectangle((cx - 85, base - h / 2 - 32, cx + 85, base - h / 2 + 32), 10, outline=g(v), width=4, fill=0)
        label(d, cx, base - h / 2 - 18, tag, v, 28, 1)

def stamp(d, cx, cy, txt, k, s=1.0):
    if k <= 0: return
    sc = 1.8 - 0.8 * ease(k); f = F(max(8, int(40 * s * sc))); tw = d.textlength(txt, font=f)
    d.rounded_rectangle((cx - tw / 2 - 18 * sc, cy - 32 * s * sc, cx + tw / 2 + 18 * sc, cy + 32 * s * sc), int(8 * sc), outline=g(k), width=max(2, int(6 * sc)))
    d.text((cx - tw / 2, cy - 22 * s * sc), txt, font=f, fill=g(k))

def phone_pot(d, cx, cy, v, t, typed):
    if v <= 0: return
    w, h = 300, 520
    d.rounded_rectangle((cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), 44, outline=g(v), width=6, fill=0)
    d.rounded_rectangle((cx - 40, cy - h / 2 + 18, cx + 40, cy - h / 2 + 30), 6, fill=g(0.6 * v))
    label(d, cx, cy - 180, "NEW SAVINGS POT", 0.7 * v, 20, 2)
    d.rounded_rectangle((cx - 120, cy - 120, cx + 120, cy - 40), 14, outline=g(v), width=4)
    name = "2027"[:typed]
    f = F(46); tw = d.textlength(name, font=f)
    d.text((cx - tw / 2, cy - 108), name, font=f, fill=g(v))
    if typed < 4 and int(t * 3) % 2 == 0:
        d.line((cx + tw / 2 + 6, cy - 108, cx + tw / 2 + 6, cy - 54), fill=g(v), width=4)
    if typed >= 4:
        d.rounded_rectangle((cx - 110, cy + 20, cx + 110, cy + 90), 35, fill=g(v))
        b2.KO[0].text((cx - 56, cy + 34), "SAVE", font=F(36), fill=g(v))
    # coin slot
    d.ellipse((cx - 50, cy + 130, cx + 50, cy + 230), outline=g(0.6 * v), width=4)
    label(d, cx, cy + 162, "$", 0.6 * v, 34, 0)

def sparkles(d, cx, cy, kk):
    if kk <= 0: return
    for j in range(12):
        ang = j * 0.52 + kk; r = 200 + 60 * math.sin(j * 1.7 + kk * 3)
        x = cx + r * math.cos(ang); y = cy + r * 0.55 * math.sin(ang)
        s = 10 + 6 * math.sin(kk * 6 + j); vv = 0.8 * (0.5 + 0.5 * math.sin(kk * 5 + j))
        d.line((x - s, y, x + s, y), fill=g(vv), width=3); d.line((x, y - s, x, y + s), fill=g(vv), width=3)

# ---------------- scenes ----------------
def sc_hook(d, soft, t, T0):
    dots(d); counter(d, t)
    spot(soft, 380, 1.0)
    you(d, soft, 380, GY, 1.0, 1.0)
    gift(d, soft, 780, GY, 1.0, 0)
    chip(d, 540, 740, "START FRIDAY · JAN 1", cl((t - frac(0, 0.7)) / 0.3), 32, filled=True)
    floor_(d); label(d, 380, GY + 22, "YOU", 0.8, 26)

def sc_steps(d, soft, t, T0):
    a = P(t, T0, 0.25); dots(d); counter(d, t, a)
    zk = cl((t - S(5)) / 0.35)
    if zk < 1:
        v = a * (1 - zk)
        big_steps(d, soft, t, v)
        ck = cl((t - frac(4, 0.15)) / 0.3) * (1 - zk)
        if ck > 0:
            coffee(d, 300, 900, ck * a)
            chip(d, 300, 760, "LESS THAN A COFFEE", ck * a, 22)
    if zk > 0:
        p = cl((t - S(5)) / (frac(5, 0.85) - S(5)))
        many_steps(d, soft, t, a * zk, p)
        chip(d, 540, 720, "26 WEEKS", zk * a, 34, filled=True)
    floor_(d)

def sc_mirror(d, soft, t, T0):
    a = P(t, T0, 0.25); dots(d)
    flip = cl((t - S(8)) / 0.35)
    counter(d, t, a * 0.85)
    spot(soft, 540, a)
    you(d, soft, 540, GY, 0.9, a)
    boxes = [(220, 760, "STORES"), (540, 700, "APPS"), (860, 760, "CARD %")]
    for j, (bx, by, txt) in enumerate(boxes):
        k = cl((t - (frac(7, 0.1) + 0.35 * j)) / 0.25) if t > S(7) else 0
        grab_box(d, bx, by, txt, a * max(0.35, k) * (1 - 0.7 * flip), 6 * math.sin(t * 8 + j) * (1 - flip))
        if flip < 1:
            for m in range(3):
                kk = ((t - S(6)) * 1.3 + m / 3 + j * 0.21) % 1
                flying_coin(d, 540, GY - 160, bx, by + 60, kk, a * (1 - flip) * (0.6 if t < S(7) else 1))
    if flip > 0:
        for m in range(5):
            kk = ((t - S(8)) * 1.6 + m / 5) % 1
            flying_coin(d, 220 + 640 * (m % 3) / 2, 760, 540, GY - 300, kk, a * flip)
        chip(d, 540, 900, "YOU GET PAID FIRST", flip * a, 34, filled=True)
    floor_(d); label(d, 540, GY + 22, "YOU", 0.8 * a, 26)

def sc_total(d, soft, t, T0):
    a = P(t, T0, 0.25); dots(d); counter(d, t, a)
    p = cl((t - T0 - 0.1) / (frac(9, 0.9) - T0 - 0.1))
    gk = cl((t - S(10)) / 0.35)
    if gk < 1:
        v = a * (1 - gk)
        week_grid(d, 540, 860, v, p, t)
        chip(d, 540, 1080, "WEEK 52 = +$52", cl((t - frac(9, 0.55)) / 0.3) * v, 34, filled=True)
    if gk > 0:
        gift(d, soft, 540, GY, a * gk, cl((t - frac(10, 0.45)) / 0.35))
        you(d, soft, 860, GY, 0.6, a * gk, glow=False)
        stamp(d, 540, 700, "ALL YOURS", cl((t - frac(10, 0.75)) / 0.25), 1.0)
        sparkles(d, 540, 950, (t - frac(10, 0.5)) if t > frac(10, 0.5) else 0)
    floor_(d)

LX, RX = 270, 810
def sc_twoyou(d, soft, t, T0):
    a = P(t, T0, 0.25); dots(d); divider(d, a)
    chip(d, 540, 400, "20 YEARS LATER", a, 30, filled=True)
    lk = cl((t - frac(12, 0.4)) / 0.3); rk = cl((t - frac(13, 0.3)) / (frac(13, 0.8) - frac(13, 0.3)))
    networth(d, LX, 0, a * (0.4 + 0.6 * lk), [frac(12, 0.4)], y=560, size=64, cap="SPENDER YOU")
    networth(d, RX, FV * ein(rk), a, [frac(13, 0.8)], y=560, size=64, cap="SAVER YOU")
    you(d, soft, LX, GY, 0.8, a * (1 - 0.35 * lk), glow=False, bags=1.0)
    stamp(d, LX, 800, "$0", lk, 1.1)
    # saver side: a staircase of 20 yearly steps behind
    n = 20; x0 = RX - 210; w = 330 / n
    shown = int(1 + (n - 1) * ein(rk)) if t > frac(13, 0.3) else 0
    for j in range(shown):
        h = 18 + j * 15 * (1 + j / 25)
        d.rounded_rectangle((x0 + j * w + 2, GY - h, x0 + (j + 1) * w - 2, GY), 3, outline=g(0.5 * a), width=2, fill=0)
    spot(soft, RX, a * (0.4 + 0.6 * rk))
    you(d, soft, RX, GY, 0.8, a, crown=cl((t - frac(13, 0.8)) / 0.3))
    floor_(d)
    label(d, LX, GY + 22, "SPENDER YOU", 0.8 * a, 22, 3); label(d, RX, GY + 22, "SAVER YOU", 0.8 * a, 22, 3)

def sc_end(d, soft, t, T0):
    a = P(t, T0, 0.25); dots(d)
    k15 = cl((t - S(15)) / 0.3)
    if k15 < 1:
        v = a * (1 - k15)
        chip(d, 540, 420 + 20, "TONIGHT", v, 34, filled=True)
        typed = int(cl((t - frac(14, 0.55)) / 0.4) * 4.99)
        phone_pot(d, 600, 900, v, t, typed)
        you(d, soft, 240, GY, 0.7, v, glow=False)
    if k15 > 0:
        counter(d, t, k15)
        spot(soft, 380, k15)
        you(d, soft, 380, GY, 1.0, a * k15, crown=cl((t - frac(15, 0.7)) / 0.3))
        gift(d, soft, 780, GY, a * k15, cl((t - frac(15, 0.6)) / 0.35))
        chip(d, 540, 740, "NEXT CHRISTMAS", k15 * a, 32, filled=True)
        label(d, 380, GY + 22, "YOU", 0.8 * k15, 26)
    floor_(d)

SC = {"hook": sc_hook, "steps": sc_steps, "mirror": sc_mirror, "total": sc_total, "twoyou": sc_twoyou, "end": sc_end}
PILLS = {"hook": "THE 52-WEEK TRICK", "steps": "ONE DOLLAR MORE", "mirror": "BE HONEST", "total": "WEEK 52",
         "twoyou": "TWO VERSIONS OF YOU", "end": "YOUR MOVE"}
keys_ = sorted(STARTS); SCENES = []
for j, k in enumerate(keys_):
    a0 = -0.6 if j == 0 else S(k) - 0.2
    b0 = (S(keys_[j + 1]) - 0.2) if j + 1 < len(keys_) else TOTAL
    SCENES.append((a0, b0, PILLS[STARTS[k]], SC[STARTS[k]]))

SHAKE = [frac(1, 0.85), frac(2, 0.85), frac(3, 0.65), frac(5, 0.85), frac(10, 0.6), frac(12, 0.4), frac(13, 0.8), frac(15, 0.7)]
def cam(i, t):
    T0, T1 = SCENES[i][0], SCENES[i][1]
    lt = t - T0; p = cl(lt / (T1 - T0))
    # new camera: "stair-climb" rise: the frame steps upward in small eased jumps (one every 0.8 s)
    # with a gentle side-to-side lean that alternates per scene
    n = lt / 0.8; stp = int(n) + ein((n - int(n)) / 0.35 if (n - int(n)) < 0.35 else 1)
    s = 1.05 + 0.04 * p
    ty = 45 - min(90, 12 * stp)
    side = 1 if i % 2 else -1
    tx = side * (18 - 36 * ein(p))
    rot = side * 0.7 * math.sin(math.pi * p)
    for k in SHAKE:
        dt = t - k
        if 0 <= dt < 0.5:
            amp = 22 * math.exp(-dt * 8)
            tx += amp * math.sin(dt * 70); ty += amp * math.cos(dt * 55); rot += amp * 0.05 * math.sin(dt * 60)
            s *= 1 + 0.045 * math.exp(-dt * 10)
    return s, tx, ty, rot

b2.SCENES = list(SCENES); b2.cam = cam; b2.TD = 0.38
b2.TR_TYPES = ["slide", "whip", "zoom", "slide", "whip"]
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
        jobs = [(i, i * N // K, (i + 1) * N // K) for i in range(K) if not os.path.exists(f"k{i:02d}.mp4")]
        with Pool(2) as pool:
            for ci in pool.imap_unordered(hires.render_chunk, jobs): print("chunk", ci, flush=True)
