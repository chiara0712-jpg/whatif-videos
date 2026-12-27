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

# "Two Million": new type = motivational with a shock-statement hook (Virlo money data Oct-Nov 2026: motivational
# has the highest median breakout, 7.9x; shock-statement hooks beat 2x views 33.1 % of the time).
# Illustrative: $50,000/yr x 40 yrs = $2,000,000 lifetime pay. Taxes ~$400K, rent ~$600K ($1,250/mo),
# cars/phones/takeout ~$500K, everything else ~$500K -> $0 left.
# Keep 10 % ($5,000/yr ~ $417/mo) at ~7 %/yr for 40 yrs -> $1,093,672.
LINES = ["You'll make two million dollars. And keep nothing.",
 "Fifty thousand a year. Forty years.",
 "Watch where your two million goes.",
 "Taxes take the first slice.",
 "Rent takes the biggest bite.",
 "Cars. Phones. Takeout. Gone.",
 "The rest? Stuff you forgot you bought.",
 "Forty years of work. Nothing left.",
 "Be honest. Is that your plan?",
 "Now keep ten cents of every dollar.",
 "About four hundred a month. Growing.",
 "You won't even miss it.",
 "Forty years later?",
 "Over one million dollars. Yours.",
 "Next payday, keep ten percent first.",
 "You'll make two million. Keep one."]
STARTS = {0: "hook", 2: "pie", 7: "empty", 8: "mirror", 9: "keep", 14: "end"}
HL = {"TWO", "MILLION", "NOTHING.", "FIFTY", "FORTY", "YEARS.", "WATCH", "YOUR", "TAXES", "SLICE.", "RENT",
      "BIGGEST", "BITE.", "GONE.", "REST?", "FORGOT", "NOTHING", "LEFT.", "HONEST.", "PLAN?", "TEN", "CENTS",
      "DOLLAR.", "FOUR", "GROWING.", "MISS", "LATER?", "ONE", "YOURS.", "PAYDAY,", "PERCENT", "FIRST.", "ONE."}

if __name__ == "__main__" and sys.argv[1] == "lines":
    json.dump({"lines": LINES, "starts": sorted(STARTS)}, open("lines.json", "w")); sys.exit()

SEG = [tuple(x) for x in json.load(open(os.path.join(EP, "seg.json")))]
TOTAL = round(SEG[-1][1] + 1.0, 2)
b3.SEG = SEG; b3.TOTAL = TOTAL; b3.HL = HL; b3.CAP = b3.mkcap()
S, E = b3.S, b3.E
def frac(i, f): return S(i) + (E(i) - S(i)) * f

FV = 1093672
# pie slices: (label, amount, line index that removes it)
SLICES = [("TAXES", 400000, 3), ("RENT", 600000, 4), ("CARS + TAKEOUT", 500000, 5), ("STUFF", 500000, 6)]
def slice_k(t, li):
    return cl((t - frac(li, 0.35)) / 0.45)
def Mval(t):
    if t < S(9):
        v = 2000000
        if t > S(3) - 0.3:
            v = 2000000 - sum(a * ein(slice_k(t, li)) for _, a, li in SLICES)
        return v
    return keyed(t, [(S(9), 0), (frac(10, 0.3), 0), (frac(10, 0.8), 417), (frac(12, 0.3), 417), (frac(13, 0.6), FV)])
MPK = [frac(0, 0.05)] + [frac(li, 0.8) for _, _, li in SLICES] + [frac(10, 0.8), frac(13, 0.6)]
def counter(d, t, v=1, y=540, size=84):
    cap = "YOUR LIFETIME PAY" if t < S(9) else ("KEPT EACH MONTH" if t < frac(12, 0.3) else "YOURS AT 65")
    networth(d, 540, Mval(t), v, MPK, y=y, size=size, cap=cap)

# --- character: YOU wears a hard hat (new accessory: forty years of work); old=True adds a cane and a stoop ---
def you(d, soft, cx, base, s, v, glow=True, old=False, crown=0.0):
    if old:
        s2 = s * 0.92
        fig2(d, soft, cx, base, s2, v * 0.75, glow=False)
        d.line((cx + 80 * s2, base - 150 * s2, cx + 95 * s2, base), fill=g(v), width=max(2, int(6 * s2)))
        d.arc((cx + 60 * s2, base - 175 * s2, cx + 100 * s2, base - 135 * s2), 180, 360, fill=g(v), width=max(2, int(6 * s2)))
        return
    fig2(d, soft, cx, base, s, v, glow)
    if v <= 0: return
    hy = base - 262 * s
    d.chord((cx - 46 * s, hy - 58 * s, cx + 46 * s, hy + 22 * s), 180, 360, fill=0, outline=g(v), width=max(2, int(5 * s)))
    d.line((cx - 60 * s, hy - 18 * s, cx + 60 * s, hy - 18 * s), fill=g(v), width=max(2, int(7 * s)))
    d.line((cx, hy - 58 * s, cx, hy - 22 * s), fill=g(0.7 * v), width=max(2, int(4 * s)))
    if crown > 0:
        e = ease(crown); cy = hy - 70 * s - 30 * (1 - e)
        pts = [(cx - 40 * s, cy), (cx - 40 * s, cy - 40 * s), (cx - 20 * s, cy - 18 * s), (cx, cy - 46 * s),
               (cx + 20 * s, cy - 18 * s), (cx + 40 * s, cy - 40 * s), (cx + 40 * s, cy)]
        d.polygon(pts, fill=g(v * crown))

# --- props ---
def cash_stacks(d, soft, cx, base, v, t, n=7, h=1.0):
    """a wall of cash stacks (the two million)."""
    if v <= 0: return
    for j in range(n):
        x = cx - (n - 1) * 46 + j * 92
        hh = int((6 + (j * 5) % 5) * h)
        for k in range(hh):
            y = base - 14 - k * 26
            d.rounded_rectangle((x - 42, y - 20, x + 42, y), 5, outline=g(v * (0.55 + 0.45 * (k == hh - 1))), width=3, fill=0)
            if k == hh - 1:
                label(d, x, y - 17, "$", v, 16, 0)

def wedge(d, box, a0, a1, fill=0, outline=255, width=4):
    x0, y0, x1, y1 = box; cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; r = (x1 - x0) / 2
    n = max(3, int(abs(a1 - a0) / 4))
    pts = [(cx, cy)] + [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * k / n)), cy + r * math.sin(math.radians(a0 + (a1 - a0) * k / n))) for k in range(n + 1)]
    d.polygon(pts, fill=fill)
    d.line(pts + [pts[0]], fill=outline, width=width, joint="curve")

def pie(d, soft, cx, cy, r, v, t):
    """$2M pie; slices fly off to their label boxes as they are spent."""
    if v <= 0: return
    a0 = -90
    tot = 2000000
    for j, (lab, amt, li) in enumerate(SLICES):
        span = 360 * amt / tot
        k = slice_k(t, li); e = ease(k)
        mid = math.radians(a0 + span / 2)
        if k < 1:
            off = 70 * e; sc = 1 - 0.5 * e
            ox, oy = cx + off * math.cos(mid), cy + off * math.sin(mid)
            rr = r * sc
            fillv = 0.22 if k > 0 else 0.1
            wedge(d, (ox - rr, oy - rr, ox + rr, oy + rr), a0, a0 + span, fill=g(v * fillv * (1 - k)), outline=g(v * (1 - k)), width=5)
            lx, ly = ox + rr * 0.6 * math.cos(mid), oy + rr * 0.6 * math.sin(mid)
            label(d, lx, ly - 12, lab if len(lab) < 8 else "CARS", v * (1 - k) * 0.85, 22, 2)
        else:
            d.arc((cx - r, cy - r, cx + r, cy + r), a0, a0 + span, fill=g(0.25 * v), width=2)
        a0 += span
    if all(slice_k(t, li) >= 1 for _, _, li in SLICES):
        d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=g(0.35 * v), width=3)

def bin_box(d, cx, cy, txt, amt, k, v=1.0):
    """destination box a slice lands in, with its amount."""
    if k <= 0: return
    sc = eback(min(k, 1), 2); w, h = 210 * sc, 90 * sc
    d.rounded_rectangle((cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), int(14 * sc), outline=g(v), width=4, fill=0)
    label(d, cx, cy - 36 * sc, txt, 0.75 * v, max(8, int(20 * sc)), 3)
    f = F(max(8, int(34 * sc))); tw = d.textlength(amt, font=f)
    d.text((cx - tw / 2, cy - 6 * sc), amt, font=f, fill=g(v))

def flying_slice(d, x0, y0, x1, y1, k, v):
    if k <= 0 or k >= 1: return
    e = ease(k); x = x0 + (x1 - x0) * e; y = y0 + (y1 - y0) * e - 120 * math.sin(e * math.pi)
    r = 50 * (1 - 0.5 * e)
    wedge(d, (x - r, y - r, x + r, y + r), -30, 40, fill=g(0.5 * v), outline=g(v), width=4)

def plate(d, cx, cy, s, v):
    if v <= 0: return
    d.ellipse((cx - 210 * s, cy - 60 * s, cx + 210 * s, cy + 60 * s), outline=g(v), width=6)
    d.ellipse((cx - 150 * s, cy - 38 * s, cx + 150 * s, cy + 38 * s), outline=g(0.5 * v), width=3)
    for sx in (-1, 1):   # fork and knife
        x = cx + sx * 270 * s
        d.line((x, cy - 90 * s, x, cy + 90 * s), fill=g(0.7 * v), width=5)
    for j in (-14, 0, 14):
        d.line((cx - 270 * s + j * s, cy - 90 * s, cx - 270 * s + j * s, cy - 50 * s), fill=g(0.7 * v), width=3)

def years_bar(d, cx, cy, v, p, txt="40 YEARS OF WORK"):
    if v <= 0: return
    w = 640
    d.rounded_rectangle((cx - w / 2, cy - 18, cx + w / 2, cy + 18), 18, outline=g(v), width=3)
    if p > 0: d.rounded_rectangle((cx - w / 2 + 5, cy - 13, cx - w / 2 + 5 + (w - 10) * p, cy + 13), 13, fill=g(0.8 * v))
    label(d, cx, cy + 32, txt, 0.75 * v, 22, 4)
    label(d, cx - w / 2 + 20, cy - 52, "25", 0.6 * v, 22, 2); label(d, cx + w / 2 - 20, cy - 52, "65", 0.6 * v, 22, 2)

def mirror_frame(d, soft, cx, base, v, t):
    if v <= 0: return
    w, h = 170, 300
    top = base - h - 40
    d.rounded_rectangle((cx - w, top - h * 0.2, cx + w, base - 20), 120, outline=g(v), width=7)
    d.rounded_rectangle((cx - w + 18, top - h * 0.2 + 18, cx + w - 18, base - 38), 104, outline=g(0.35 * v), width=3)
    for j in range(2):
        x = cx - 90 + j * 50 + 20 * math.sin(t * 1.3)
        d.line((x, top + 20, x + 60, top - 40), fill=g(0.3 * v), width=4)

def dollar_bill(d, cx, cy, s, v, cut=0.0):
    """a dollar bill; `cut` slides a 10-cent strip off the left end."""
    if v <= 0: return
    hw, hh = 190 * s, 85 * s; w = max(2, int(5 * s))
    strip = 0.1 * 2 * hw
    off = 90 * ease(cut)
    d.rounded_rectangle((cx - hw + strip, cy - hh, cx + hw, cy + hh), int(10 * s), outline=g(v), width=w, fill=0)
    d.ellipse((cx + strip / 2 - 55 * s, cy - 55 * s, cx + strip / 2 + 55 * s, cy + 55 * s), outline=g(0.7 * v), width=max(2, int(4 * s)))
    f = F(max(8, int(60 * s))); tw = d.textlength("$1", font=f)
    d.text((cx + strip / 2 - tw / 2, cy - 36 * s), "$1", font=f, fill=g(v))
    x0 = cx - hw - off; y0 = cy - 30 * ease(cut)
    d.rounded_rectangle((x0, y0 - hh, x0 + strip, y0 + hh), int(8 * s), outline=g(v), width=w, fill=g(0.5 * v * cut))
    if cut > 0.5:
        label(d, x0 + strip / 2 + 20, y0 + hh + 14, "10 CENTS", v, 26, 2)
    for k in range(5):   # dashed cut line
        yy = cy - hh + k * 2 * hh / 5
        d.line((cx - hw + strip, yy, cx - hw + strip, yy + hh / 5), fill=g(0.6 * v * (1 - cut)), width=3)

def money_tree(d, soft, cx, base, v, t, p):
    """pot with a sapling that grows into a tree full of coins (p 0..1)."""
    if v <= 0: return
    d.polygon([(cx - 70, base), (cx + 70, base), (cx + 90, base - 90), (cx - 90, base - 90)], fill=0, outline=g(v))
    d.line([(cx - 70, base), (cx + 70, base), (cx + 90, base - 90), (cx - 90, base - 90), (cx - 70, base)], fill=g(v), width=6)
    h = 60 + 360 * ease(p)
    top = base - 90 - h
    d.line((cx, base - 90, cx, top), fill=g(v), width=int(6 + 10 * p))
    for j in range(int(2 + 6 * p)):
        yy = base - 120 - (h - 40) * (j + 1) / (2 + 6 * p); side = 1 if j % 2 else -1
        ln = (40 + 130 * p) * (1 - 0.08 * j)
        d.line((cx, yy, cx + side * ln, yy - 50 - 20 * p), fill=g(v), width=max(3, int(4 + 4 * p)))
        r = 14 + 8 * p
        xx, yy2 = cx + side * ln, yy - 50 - 20 * p
        bob = 4 * math.sin(t * 3 + j)
        d.ellipse((xx - r, yy2 - r + bob, xx + r, yy2 + r + bob), outline=g(v), width=4, fill=0)
        if r > 16: label(d, xx, yy2 - 11 + bob, "$", v, int(r), 0)
    if p > 0.6:
        ImageDraw.Draw(soft).ellipse((cx - 220, top - 60, cx + 220, top + 280), fill=g(0.25 * v * (p - 0.6) / 0.4))

def stamp(d, cx, cy, txt, k, s=1.0):
    if k <= 0: return
    sc = 1.8 - 0.8 * ease(k); f = F(max(8, int(40 * s * sc))); tw = d.textlength(txt, font=f)
    d.rounded_rectangle((cx - tw / 2 - 18 * sc, cy - 32 * s * sc, cx + tw / 2 + 18 * sc, cy + 32 * s * sc), int(8 * sc), outline=g(k), width=max(2, int(6 * sc)))
    d.text((cx - tw / 2, cy - 22 * s * sc), txt, font=f, fill=g(k))

def confetti(d, cx, cy, kk):
    for j in range(30):
        ang = j * 2.3; spd = 230 + (j * 43) % 210
        x = cx + math.cos(ang) * spd * kk; y = cy + math.sin(ang) * spd * kk * 0.5 + 420 * kk * kk
        if 0 < kk < 1.4:
            r = 6 + (j % 3) * 2
            d.line((x - r, y, x + r, y), fill=g(0.9 * (1 - kk / 1.4)), width=4)

# ---------------- scenes ----------------
def sc_hook(d, soft, t, T0):
    dots(d)
    counter(d, t)
    shatter = cl((t - frac(0, 0.6)) / 0.4)   # "And keep nothing." -> stacks flicker to outlines
    cash_stacks(d, soft, 540, GY, 1.0 - 0.6 * shatter, t, h=1.0)
    spot(soft, 540, 1.0)
    you(d, soft, 540, GY, 1.0, 1.0)
    chip(d, 540, 730, "$50K x 40 YEARS", cl((t - S(1)) / 0.3), 36, filled=True)
    stamp(d, 540, 850, "YOU KEEP $0", shatter, 1.0)
    if t > S(1):
        years_bar(d, 540, 1420 - 120, 0, 0)
    floor_(d); label(d, 540, GY + 22, "YOU", 0.8, 26)

def sc_pie(d, soft, t, T0):
    a = P(t, T0, 0.25); dots(d); counter(d, t, a)
    pie(d, soft, 540, 920, 230, a, t)
    spots = [(220, 700), (860, 700), (220, 1160), (860, 1160)]
    for (lab, amt, li), (bx, by) in zip(SLICES, spots):
        k = slice_k(t, li)
        flying_slice(d, 540, 920, bx, by, k, a)
        bin_box(d, bx, by, lab if len(lab) < 9 else "CARS ETC", "-${}K".format(amt // 1000), cl((k - 0.7) / 0.3), a)
    if t < S(3):
        chip(d, 540, 640 + 20, "WATCH", cl((t - frac(2, 0.2)) / 0.3), 30)
    floor_(d)

def sc_empty(d, soft, t, T0):
    a = P(t, T0, 0.25); dots(d); counter(d, t, a)
    p = cl((t - T0 - 0.1) / (E(7) - T0 - 0.3))
    years_bar(d, 540, 720, a, ein(p))
    plate(d, 540, 855, 0.85, a)
    ag = int(25 + 40 * ein(p))
    you(d, soft, 540, GY, 1.0, a, old=(p > 0.85))
    label(d, 540, GY + 22, "YOU AT {}".format(ag), 0.8 * a, 26, 4)
    stamp(d, 540, 855, "$0 LEFT", cl((t - frac(7, 0.65)) / 0.25), 1.2)
    floor_(d)

def sc_mirror(d, soft, t, T0):
    a = P(t, T0, 0.25); dots(d)
    mirror_frame(d, soft, 540, GY, a, t)
    you(d, soft, 540, GY - 40, 0.8, a * 0.85)
    chip(d, 540, 700, "IS THIS YOUR PLAN?", cl((t - frac(8, 0.4)) / 0.3), 34, filled=True)
    floor_(d)

def sc_keep(d, soft, t, T0):
    a = P(t, T0, 0.25); dots(d)
    grow_k = cl((t - S(12)) / 0.3)
    counter(d, t, a)
    if grow_k < 1:
        v = a * (1 - grow_k)
        cut = cl((t - frac(9, 0.55)) / 0.4)
        dollar_bill(d, 560, 880, 1.0, v, cut)
        if t > S(10):
            chip(d, 540, 1060, "~$417 / MONTH", cl((t - frac(10, 0.6)) / 0.3) * v, 32, filled=True)
        if t > S(11):
            chip(d, 540, 1150, "90% STILL YOURS TO SPEND", cl((t - frac(11, 0.2)) / 0.3) * v, 26)
        you(d, soft, 880, GY, 0.6, v, glow=False)
    if grow_k > 0:
        p = cl((t - S(12)) / (frac(13, 0.6) - S(12)))
        money_tree(d, soft, 400, GY, a * grow_k, t, p)
        you(d, soft, 790, GY, 0.95, a * grow_k, crown=cl((t - frac(13, 0.6)) / 0.3))
        chip(d, 540, 700, "40 YEARS AT ~7%", grow_k * a, 28)
        if t > frac(13, 0.6):
            confetti(d, 540, 760, t - frac(13, 0.6))
    floor_(d)

def sc_end(d, soft, t, T0):
    a = P(t, T0, 0.25); dots(d)
    k15 = cl((t - S(15)) / 0.3)
    if k15 < 1:
        v = a * (1 - k15)
        counter(d, t, v)
        chip(d, 540, 720, "NEXT PAYDAY", v, 34, filled=True)
        # paycheck splits: 10 % slides to a KEEP box first
        sp = cl((t - frac(14, 0.45)) / 0.4)
        d.rounded_rectangle((300, 860, 780, 1000), 12, outline=g(v), width=5, fill=0)
        label(d, 540, 880, "PAYCHECK", 0.7 * v, 22, 4)
        label(d, 630, 930, "$4,167", v, 40, 3)
        x = 390 - 150 * ease(sp)
        d.rounded_rectangle((x - 60, 920 + 120 * ease(sp), x + 60, 980 + 120 * ease(sp)), 10, fill=g(v))
        b2.KO[0].text((x - 32, 928 + 120 * ease(sp)), "10%", font=F(32), fill=g(v))
        bin_box(d, 240, 1150, "KEEP FIRST", "10%", cl((t - frac(14, 0.3)) / 0.3), v)
    if k15 > 0:
        counter(d, t, k15)
        cash_stacks(d, soft, 540, GY, 0.45 * k15, t, h=1.0)
        spot(soft, 540, k15)
        you(d, soft, 540, GY, 1.0, a * k15, crown=cl((t - frac(15, 0.6)) / 0.3))
        chip(d, 540, 730, "MAKE $2M", k15, 40, filled=True)
        stamp(d, 540, 850, "KEEP $1M", cl((t - frac(15, 0.6)) / 0.25), 1.0)
        label(d, 540, GY + 22, "YOU", 0.8 * k15, 26)
    floor_(d)

SC = {"hook": sc_hook, "pie": sc_pie, "empty": sc_empty, "mirror": sc_mirror, "keep": sc_keep, "end": sc_end}
PILLS = {"hook": "YOUR LIFETIME PAY", "pie": "WHERE IT GOES", "empty": "AGE 65", "mirror": "BE HONEST",
         "keep": "ONE RULE", "end": "YOUR MOVE"}
keys_ = sorted(STARTS); SCENES = []
for j, k in enumerate(keys_):
    a0 = -0.6 if j == 0 else S(k) - 0.2
    b0 = (S(keys_[j + 1]) - 0.2) if j + 1 < len(keys_) else TOTAL
    SCENES.append((a0, b0, PILLS[STARTS[k]], SC[STARTS[k]]))

SHAKE = [frac(0, 0.6)] + [frac(li, 0.8) for _, _, li in SLICES] + [frac(7, 0.65), frac(9, 0.6), frac(13, 0.6), frac(15, 0.6)]
def cam(i, t):
    T0, T1 = SCENES[i][0], SCENES[i][1]
    lt = t - T0; p = cl(lt / (T1 - T0))
    # new camera: slow push-in while the frame rises (crane up), with a gentle figure-eight float
    s = 1.03 + 0.07 * ein(p)
    ty = 30 - 60 * ein(p) + 6 * math.sin(t * 1.7)
    tx = 10 * math.sin(t * 0.85)
    rot = 0.6 * math.sin(t * 0.85)
    for k in SHAKE:
        dt = t - k
        if 0 <= dt < 0.5:
            amp = 22 * math.exp(-dt * 8)
            tx += amp * math.sin(dt * 70); ty += amp * math.cos(dt * 55); rot += amp * 0.05 * math.sin(dt * 60)
            s *= 1 + 0.045 * math.exp(-dt * 10)
    return s, tx, ty, rot

b2.SCENES = list(SCENES); b2.cam = cam; b2.TD = 0.38
b2.TR_TYPES = ["whip", "zoom", "slide", "zoom", "whip"]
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
