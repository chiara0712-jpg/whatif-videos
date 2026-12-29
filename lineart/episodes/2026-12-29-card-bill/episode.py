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

# "The Card Bill": two versions of YOU with the same $1,240 holiday card bill (LendingTree Dec 2026 average).
# ~22 % APR. Minimum you: 1 % + interest (~$35/mo at first) -> 92 months (~8 yrs), $2,446 paid, $1,206 interest.
# Plan you: $250/mo -> 6 months (debt free by summer), $72 interest -> keeps $1,134 (~eleven hundred).
# Then plan you keeps sending $250/mo into investing at ~7 %/yr for the remaining 86 months -> $27,817.
LINES = ["Want eleven hundred back? Fix your card bill.",
 "Your holiday bill: twelve forty.",
 "Two versions of you. Same bill.",
 "This you pays the minimum.",
 "Thirty-five a month. Feels easy.",
 "But the bank adds interest every month.",
 "Eight years later, you've paid twenty-four hundred.",
 "Be honest. Who eats your paycheck right now?",
 "This you pays two fifty.",
 "You're debt free by summer.",
 "Eleven hundred stays in your pocket.",
 "Then that two fifty grows for you.",
 "Same eight years? Twenty-eight thousand.",
 "Tonight, set autopay above the minimum.",
 "Eleven hundred back. Which you gets it?"]
STARTS = {0: "hook", 2: "split", 3: "minimum", 7: "mirror", 8: "plan", 11: "grow", 13: "end"}
HL = {"ELEVEN", "HUNDRED", "BACK?", "BACK.", "FIX", "CARD", "BILL.", "HOLIDAY", "TWELVE", "FORTY.", "VERSIONS", "SAME",
      "MINIMUM.", "THIRTY-FIVE", "EASY.", "BANK", "INTEREST", "EIGHT", "YEARS.", "TWENTY-FOUR", "TOTAL.", "HONEST.",
      "EATS", "YOUR", "PAYCHECK", "TWO", "FIFTY", "DEBT", "FREE", "SUMMER.", "POCKET.", "GROWS", "YOU.", "YEARS",
      "LATER?", "TWENTY-EIGHT", "THOUSAND.", "TONIGHT,", "AUTOPAY", "ABOVE", "WHICH", "IT?"}

if __name__ == "__main__" and sys.argv[1] == "lines":
    json.dump({"lines": LINES, "starts": sorted(STARTS)}, open("lines.json", "w")); sys.exit()

SEG = [tuple(x) for x in json.load(open(os.path.join(EP, "seg.json")))]
TOTAL = round(SEG[-1][1] + 0.6, 2)
b3.SEG = SEG; b3.TOTAL = TOTAL; b3.HL = HL; b3.CAP = b3.mkcap()
S, E = b3.S, b3.E
def frac(i, f): return S(i) + (E(i) - S(i)) * f

# ---- the one counter (caption changes with the scene) ----
def Mval(t):
    return keyed(t, [(frac(0, 0.05), 1134), (S(1), 1134), (frac(1, 0.7), 1240)])
def Pval(t):   # minimum you: total paid
    return keyed(t, [(S(4), 0), (frac(4, 0.8), 35), (frac(5, 0.2), 35), (frac(6, 0.1), 1900), (frac(6, 0.6), 2446)])
def Kval(t):   # plan you: kept
    return keyed(t, [(frac(10, 0.2), 0), (frac(10, 0.8), 1134)])
def Gval(t):   # plan you: invested after payoff
    return keyed(t, [(frac(11, 0.3), 0), (frac(11, 0.95), 3000), (frac(12, 0.25), 3000), (frac(12, 0.8), 27817)])
PK = [frac(0, 0.05), frac(1, 0.7), frac(4, 0.8), frac(6, 0.6), frac(10, 0.8), frac(12, 0.8)]
def counter(d, t, val, cap, v=1, cx=540, y=520, size=84):
    networth(d, cx, val, v, PK, y=y, size=size, cap=cap)

# --- character: YOU wears "2027" New Year novelty glasses (new accessory) ---
def you(d, soft, cx, base, s, v, glow=True, sweat=0.0, crown=0.0):
    fig2(d, soft, cx, base, s, v, glow)
    if v <= 0: return
    hy = base - 262 * s; w = max(2, int(4 * s))
    for k, dx in enumerate((-30, 30)):   # two lenses shaped like the 0s of 2027
        d.ellipse((cx + dx * s - 22 * s, hy - 16 * s, cx + dx * s + 22 * s, hy + 16 * s), fill=0, outline=g(v), width=w)
    d.line((cx - 8 * s, hy, cx + 8 * s, hy), fill=g(v), width=w)
    f = F(max(8, int(20 * s)))
    for txt, dx in (("2", -66), ("7", 66)):   # the 2 and the 7 stick out on the sides
        tw = d.textlength(txt, font=f); d.text((cx + dx * s - tw / 2, hy - 30 * s), txt, font=f, fill=g(v))
    for dx in (-30, 30):
        d.text((cx + dx * s - d.textlength("0", font=F(max(6, int(14 * s)))) / 2, hy - 9 * s), "0", font=F(max(6, int(14 * s))), fill=g(0.8 * v))
    if sweat > 0:
        for j, dx in enumerate((-58, 62)):
            yy = hy - 10 * s + 30 * s * ((b2.CUR_T[0] * 2 + j * 0.5) % 1)
            d.ellipse((cx + dx * s - 7 * s, yy - 10 * s, cx + dx * s + 7 * s, yy + 10 * s), outline=g(v * sweat), width=w)
    if crown > 0:
        k = ease(crown); cy = hy - 76 * s - 30 * s * (1 - k)
        pts = [(cx - 40 * s, cy + 26 * s), (cx - 40 * s, cy - 10 * s), (cx - 20 * s, cy + 8 * s), (cx, cy - 22 * s),
               (cx + 20 * s, cy + 8 * s), (cx + 40 * s, cy - 10 * s), (cx + 40 * s, cy + 26 * s)]
        d.polygon(pts, outline=g(v * k), width=w, fill=0)
        ImageDraw.Draw(soft).ellipse((cx - 70 * s, cy - 50 * s, cx + 70 * s, cy + 50 * s), fill=g(0.3 * v * k))

# --- props ---
def card(d, cx, cy, s, v, rot_k=0.0):
    if v <= 0: return
    w, h = 170 * s, 106 * s
    d.rounded_rectangle((cx - w, cy - h, cx + w, cy + h), int(18 * s), outline=g(v), width=max(2, int(6 * s)), fill=0)
    d.rectangle((cx - w, cy - h + 40 * s, cx + w, cy - h + 72 * s), fill=g(0.7 * v))
    d.rounded_rectangle((cx - w + 30 * s, cy + 0 * s, cx - w + 90 * s, cy + 44 * s), int(6 * s), outline=g(v), width=max(2, int(4 * s)))
    for j in range(4):
        d.line((cx - 20 * s + j * 50 * s, cy + 70 * s, cx + 20 * s + j * 50 * s, cy + 70 * s), fill=g(0.6 * v), width=max(2, int(5 * s)))

def bill(d, cx, top, v, amount, unroll=1.0, w=300, lines_=None):
    """a receipt-style bill that unrolls downward"""
    if v <= 0: return
    h = 120 + 360 * ease(unroll)
    d.rectangle((cx - w / 2, top, cx + w / 2, top + h), outline=g(v), width=5, fill=0)
    zz = [(cx - w / 2 + j * w / 10, top + h + (14 if j % 2 else 0)) for j in range(11)]
    d.line(zz, fill=g(v), width=5)
    label(d, cx, top + 22, "CARD BILL", 0.8 * v, 24, 4)
    items = lines_ or ["GIFTS", "TRAVEL", "PARTY", "FOOD"]
    for j, it in enumerate(items):
        k = cl((ease(unroll) * 4 - j) / 1.0)
        if k <= 0: continue
        yy = top + 80 + j * 62
        d.text((cx - w / 2 + 24, yy), it, font=F(24), fill=g(0.7 * v * k))
        d.line((cx + 40, yy + 16, cx + w / 2 - 24, yy + 16), fill=g(0.4 * v * k), width=3)
    if unroll > 0.8:
        k = cl((unroll - 0.8) / 0.2)
        txt = "DUE " + amount; f = F(34); tw = d.textlength(txt, font=f)
        d.text((cx - tw / 2, top + h - 64), txt, font=f, fill=g(v * k))

def snail(d, cx, base, s, v, t):
    if v <= 0: return
    w = max(2, int(5 * s))
    d.ellipse((cx - 60 * s, base - 120 * s, cx + 60 * s, base), outline=g(v), width=w, fill=0)
    d.arc((cx - 36 * s, base - 96 * s, cx + 36 * s, base - 24 * s), 0, 300, fill=g(v), width=w)
    d.arc((cx - 14 * s, base - 74 * s, cx + 14 * s, base - 46 * s), 0, 300, fill=g(v), width=w)
    d.rounded_rectangle((cx - 80 * s, base - 22 * s, cx + 110 * s, base), int(10 * s), outline=g(v), width=w, fill=0)
    hx = cx + 100 * s; bob = 4 * s * math.sin(t * 3)
    d.line((hx, base - 20 * s, hx + 10 * s, base - 70 * s + bob), fill=g(v), width=w)
    d.ellipse((hx + 4 * s, base - 82 * s + bob, hx + 18 * s, base - 68 * s + bob), fill=g(v))

def vacuum(d, soft, cx, cy, v, t, suck=1.0):
    """the BANK: a box with a hose that sucks coins out"""
    if v <= 0: return
    d.rounded_rectangle((cx - 120, cy - 90, cx + 120, cy + 90), 20, outline=g(v), width=6, fill=0)
    label(d, cx, cy - 18, "BANK", v, 34, 4)
    d.polygon([(cx - 100, cy - 90), (cx, cy - 150), (cx + 100, cy - 90)], outline=g(v), fill=0)
    d.line([(cx - 100, cy - 90), (cx, cy - 150), (cx + 100, cy - 90)], fill=g(v), width=6)
    for j in range(3):
        d.line((cx - 70 + j * 70, cy + 40, cx - 70 + j * 70, cy + 70), fill=g(0.6 * v), width=8)

def coin(d, x, y, r, v):
    if v <= 0: return
    d.ellipse((x - r, y - r, x + r, y + r), outline=g(v), width=max(2, int(r / 6)), fill=0)
    f = F(max(6, int(r * 1.1))); tw = d.textlength("$", font=f)
    d.text((x - tw / 2, y - r * 0.72), "$", font=f, fill=g(v))

def year_cal(d, cx, cy, v, year, flip=0.0):
    if v <= 0: return
    d.rounded_rectangle((cx - 110, cy - 90, cx + 110, cy + 90), 14, outline=g(v), width=6, fill=0)
    d.rectangle((cx - 110, cy - 90, cx + 110, cy - 46), fill=g(0.8 * v))
    for j in (-50, 50): d.line((cx + j, cy - 110, cx + j, cy - 70), fill=g(v), width=8)
    f = F(52); txt = str(year); tw = d.textlength(txt, font=f)
    d.text((cx - tw / 2, cy - 30 + 20 * (1 - ease(flip))), txt, font=f, fill=g(v * (0.3 + 0.7 * ease(flip))))

def chain(d, x0, y0, x1, y1, v, n=7):
    if v <= 0: return
    for j in range(n):
        p = (j + 0.5) / n; x = x0 + (x1 - x0) * p; y = y0 + (y1 - y0) * p
        if j % 2: d.ellipse((x - 16, y - 10, x + 16, y + 10), outline=g(v), width=5)
        else: d.ellipse((x - 10, y - 16, x + 10, y + 16), outline=g(v), width=5)

def flames(d, soft, cx, base, v, t, sc=1.0):
    if v <= 0: return
    for j in range(5):
        x = cx + (j - 2) * 46 * sc; h = (90 + 50 * math.sin(t * 9 + j * 1.7)) * sc
        d.line([(x - 22 * sc, base), (x - 8 * sc, base - h * 0.6), (x, base - h), (x + 10 * sc, base - h * 0.55), (x + 22 * sc, base)],
               fill=g(v), width=5, joint="curve")
    ImageDraw.Draw(soft).ellipse((cx - 160 * sc, base - 160 * sc, cx + 160 * sc, base + 20 * sc), fill=g(0.35 * v))

def stamp(d, cx, cy, txt, k, s=1.0):
    if k <= 0: return
    sc = 1.8 - 0.8 * ease(k); f = F(max(8, int(40 * s * sc))); tw = d.textlength(txt, font=f)
    d.rounded_rectangle((cx - tw / 2 - 18 * sc, cy - 32 * s * sc, cx + tw / 2 + 18 * sc, cy + 32 * s * sc), int(8 * sc), outline=g(k), width=max(2, int(6 * sc)))
    d.text((cx - tw / 2, cy - 22 * s * sc), txt, font=f, fill=g(k))

def bar_progress(d, cx, cy, w, v, p, n=6, labels=("JAN", "FEB", "MAR", "APR", "MAY", "JUN")):
    if v <= 0: return
    x0 = cx - w / 2; cw = w / n; on = p * n
    for j in range(n):
        k = cl(on - j)
        d.rounded_rectangle((x0 + j * cw + 4, cy - 30, x0 + (j + 1) * cw - 4, cy + 30), 8, outline=g(v), width=3,
                            fill=g(v * k) if k > 0.99 else 0)
        label(d, x0 + (j + 0.5) * cw, cy + 46, labels[j], 0.6 * v, 18, 2)

def plant(d, soft, cx, base, v, grow):
    if v <= 0: return
    d.polygon([(cx - 60, base - 90), (cx + 60, base - 90), (cx + 44, base), (cx - 44, base)], outline=g(v), fill=0)
    d.line([(cx - 60, base - 90), (cx + 60, base - 90), (cx + 44, base), (cx - 44, base), (cx - 60, base - 90)], fill=g(v), width=5)
    h = 380 * ease(grow)
    if h > 4:
        d.line((cx, base - 90, cx, base - 90 - h), fill=g(v), width=6)
        for j in range(int(h // 70)):
            y = base - 140 - j * 70; sd = 1 if j % 2 else -1
            d.chord((cx + (0 if sd > 0 else -70), y - 22, cx + (70 if sd > 0 else 0), y + 22), 0, 360, outline=g(v), width=4)
        coin(d, cx, base - 110 - h, 34, v)
        ImageDraw.Draw(soft).ellipse((cx - 90, base - 200 - h, cx + 90, base - 20 - h), fill=g(0.3 * v))

def phone(d, soft, cx, cy, v, on_k):
    if v <= 0: return
    d.rounded_rectangle((cx - 190, cy - 330, cx + 190, cy + 330), 40, outline=g(v), width=7, fill=0)
    d.line((cx - 40, cy - 300, cx + 40, cy - 300), fill=g(0.6 * v), width=6)
    label(d, cx, cy - 240, "AUTOPAY", v, 34, 4)
    for j, (txt, sel) in enumerate((("MINIMUM  $35", 1 - on_k), ("$250 / MONTH", on_k))):
        y = cy - 120 + j * 130
        d.rounded_rectangle((cx - 150, y - 46, cx + 150, y + 46), 20, outline=g(v * (0.4 + 0.6 * sel)), width=4,
                            fill=g(v * sel) if sel > 0.5 else 0)
        f = F(28); tw = d.textlength(txt, font=f)
        tgt = b2.KO[0] if sel > 0.5 else d
        tgt.text((cx - tw / 2, y - 18), txt, font=f, fill=g(v * (0.5 + 0.5 * sel)))
    # toggle
    ty = cy + 200; tx = cx - 50 + 100 * ease(on_k)
    d.rounded_rectangle((cx - 90, ty - 40, cx + 90, ty + 40), 40, outline=g(v), width=5, fill=g(v * on_k) if on_k > 0.5 else 0)
    d.ellipse((tx - 32, ty - 32, tx + 32, ty + 32), fill=g(v) if on_k <= 0.5 else 0, outline=g(v), width=4)

# ---------------- scenes ----------------
def sc_hook(d, soft, t, T0):
    dots(d)
    cap = "YOU COULD KEEP" if t < S(1) else "YOUR HOLIDAY BILL"
    counter(d, t, Mval(t), cap)
    spot(soft, 360, 1.0)
    you(d, soft, 360, GY, 1.0, 1.0)
    un = cl((t - S(1)) / (E(1) - S(1)))
    card(d, 790, 820, 0.85, 1.0 - 0.5 * un)
    if t > S(1): bill(d, 790, 720, cl((t - S(1)) / 0.25), "$1,240", un, w=280)
    chip(d, 360, 800, "FIX YOUR CARD BILL", cl((t - frac(0, 0.6)) / 0.3) * (1 - cl((t - S(1)) / 0.3)), 30, filled=True)
    floor_(d); label(d, 360, GY + 22, "YOU", 0.8, 26)

LX, RX = 270, 810
def sc_split(d, soft, t, T0):
    a = P(t, T0, 0.25); dots(d); divider(d, a)
    chip(d, 540, 430, "SAME BILL: $1,240", a, 32, filled=True)
    for x, k in ((LX, 0), (RX, 1)):
        kk = cl((t - S(2) - 0.15 - 0.3 * k) / 0.35)
        you(d, soft, x, GY, 0.75, a * kk)
        card(d, x, 760, 0.55, a * kk)
    floor_(d)
    label(d, LX, GY + 22, "YOU A", 0.8 * a, 24, 3); label(d, RX, GY + 22, "YOU B", 0.8 * a, 24, 3)

def sc_minimum(d, soft, t, T0):
    a = P(t, T0, 0.25); dots(d)
    counter(d, t, Pval(t), "YOU PAID", a)
    # snail carrying the bill (the minimum is slow)
    sx = 150 + 120 * cl((t - S(3)) / (E(6) - S(3)))
    you(d, soft, sx - 20, GY, 0.7, a, glow=False, sweat=cl((t - frac(6, 0.3)) / 0.4))
    snail(d, sx + 170, GY, 0.8, a, t)
    chip(d, sx + 180, GY - 140, "MIN $35", cl((t - frac(4, 0.3)) / 0.3) * a, 24, filled=True)
    if t > S(5):   # bank sucks coins out of YOU
        bv = cl((t - S(5)) / 0.3) * a
        vacuum(d, soft, 820, 880, bv, t)
        for j in range(6):
            ph = ((t - S(5)) * 0.9 + j / 6) % 1
            x = sx + (820 - sx) * ph; y = GY - 220 - 260 * math.sin(math.pi * ph) * 0.5 - (GY - 220 - 880) * ph
            coin(d, x, y, 18, bv * (1 - ph))
        chip(d, 820, 1030, "+ INTEREST", bv, 26)
    if t > frac(5, 0.3):
        yk = cl((t - frac(5, 0.3)) / (frac(6, 0.5) - frac(5, 0.3)))
        yr = 2027 + min(7, int(yk * 8))
        year_cal(d, 820, 630, a, yr, ((yk * 8) % 1) if yr < 2034 else 1)
    if t > S(6):
        stamp(d, 820, 1110, "+$1,206", cl((t - frac(6, 0.7)) / 0.25), 0.7)
    floor_(d); label(d, sx - 20, GY + 22, "MINIMUM YOU", 0.8 * a, 22, 3)

def sc_mirror(d, soft, t, T0):
    a = P(t, T0, 0.25); dots(d)
    spot(soft, 540, a)
    you(d, soft, 540, GY, 0.9, a)
    # paycheck held up, hands grabbing it from all sides
    pk = cl((t - S(7)) / 0.3)
    d.rectangle((420, 620, 660, 740), outline=g(a * pk), width=5, fill=0)
    label(d, 540, 645, "PAYCHECK", 0.8 * a * pk, 24, 3); label(d, 540, 690, "$$$", a * pk, 30, 4)
    grab = [(130, 560, "CARD"), (950, 560, "BANK"), (130, 930, "FEES"), (950, 930, "INTEREST")]
    for j, (x, y, txt) in enumerate(grab):
        k = cl((t - S(7) - 0.2 - j * 0.25) / 0.35)
        if k <= 0: continue
        reach = ease(k) * 0.35 + 0.04 * math.sin(t * 7 + j)
        hx = x + (540 - x) * reach; hy = y + (680 - y) * reach
        d.line((x, y, hx, hy), fill=g(a * k), width=8)
        d.ellipse((hx - 22, hy - 22, hx + 22, hy + 22), outline=g(a * k), width=5, fill=0)
        chip(d, x + (60 if x < 540 else -60), y + (-50 if y < 700 else 50), txt, a * k, 22)
    chip(d, 540, 860, "WHO EATS YOUR PAYCHECK?", cl((t - frac(7, 0.6)) / 0.3) * a, 30, filled=True)
    floor_(d); label(d, 540, GY + 22, "YOU", 0.8 * a, 26)

def sc_plan(d, soft, t, T0):
    a = P(t, T0, 0.25); dots(d)
    if t < S(10): counter(d, t, 250, "YOU PAY / MONTH", a)
    else: counter(d, t, Kval(t), "YOU KEEP", a)
    p = cl((t - frac(8, 0.4)) / (frac(9, 0.6) - frac(8, 0.4)))
    bar_progress(d, 540, 700, 720, a, p)
    burn = cl((t - frac(9, 0.55)) / 0.5)
    # the bill shrinks as it's paid off, then burns
    bh = 1 - 0.75 * ein(p)
    bill(d, 760, 840, a * (1 - burn), "$1,240", bh * (1 - 0.2 * burn), w=240)
    if burn > 0:
        flames(d, soft, 760, 1150, a * (1 - cl((t - S(10) - 0.2) / 0.5)), t, 0.9)
        stamp(d, 760, 960, "DEBT FREE", cl((t - frac(9, 0.7)) / 0.25), 0.8)
    if t > S(10):   # coins fly back to YOU
        for j in range(5):
            ph = cl((t - frac(10, 0.1) - j * 0.12) / 0.6)
            if 0 < ph < 1: coin(d, 760 + (300 - 760) * ph, 900 + 120 * math.sin(math.pi * ph) * -1 + (GY - 300 - 900) * ph, 20, a)
        chip(d, 300, GY - 420, "IN YOUR POCKET", cl((t - frac(10, 0.6)) / 0.3) * a, 26, filled=True)
    you(d, soft, 300, GY, 0.85, a, crown=cl((t - frac(10, 0.7)) / 0.4))
    floor_(d); label(d, 300, GY + 22, "PLAN YOU", 0.8 * a, 22, 3)

def sc_grow(d, soft, t, T0):
    a = P(t, T0, 0.25); dots(d); divider(d, a)
    counter(d, t, 2446, "MIN YOU PAID", a, cx=LX, y=600, size=58)
    counter(d, t, Gval(t), "PLAN YOU HAS", a, cx=RX, y=600, size=58)
    # minimum you: still chained to the card
    you(d, soft, LX, GY, 0.72, a, glow=False, sweat=1.0)
    card(d, LX + 40, GY - 70, 0.35, a)
    chain(d, LX - 10, GY - 30, LX + 40, GY - 70, a, 5)
    if t > S(12): stamp(d, LX, 920, "$0 SAVED", cl((t - frac(12, 0.5)) / 0.25), 0.6)
    # plan you: the $250 becomes a plant that grows money
    gk = cl((t - frac(11, 0.3)) / (E(12) - frac(11, 0.3)))
    plant(d, soft, RX + 110, GY, a, gk)
    you(d, soft, RX - 80, GY, 0.72, a, crown=1.0)
    chip(d, RX, GY - 380 if gk < 0.5 else 930, "+$250 / MONTH", cl((t - frac(11, 0.4)) / 0.3) * a, 22)
    floor_(d)
    label(d, LX, GY + 22, "MINIMUM YOU", 0.8 * a, 20, 3); label(d, RX, GY + 22, "PLAN YOU", 0.8 * a, 20, 3)

def sc_end(d, soft, t, T0):
    a = P(t, T0, 0.25); dots(d)
    k15 = cl((t - S(14)) / 0.3)
    if k15 < 1:
        v = a * (1 - k15)
        chip(d, 540, 420, "TONIGHT", v, 34, filled=True)
        on = cl((t - frac(13, 0.45)) / 0.35)
        phone(d, soft, 640, 860, v, on)
        you(d, soft, 220, GY, 0.7, v, glow=False)
    if k15 > 0:
        counter(d, t, 1134, "YOU KEEP", k15)
        for x, kk in ((LX, 0), (RX, 1)):
            you(d, soft, x, GY, 0.8, k15, glow=bool(kk), sweat=0 if kk else 1.0, crown=1.0 if kk else 0)
        spot(soft, RX, k15)
        chip(d, 540, 820, "WHICH YOU GETS IT?", cl((t - frac(14, 0.5)) / 0.3), 32, filled=True)
        label(d, LX, GY + 22, "MINIMUM YOU", 0.8 * k15, 20, 3); label(d, RX, GY + 22, "PLAN YOU", 0.8 * k15, 20, 3)
    floor_(d)

SC = {"hook": sc_hook, "split": sc_split, "minimum": sc_minimum, "mirror": sc_mirror, "plan": sc_plan,
      "grow": sc_grow, "end": sc_end}
PILLS = {"hook": "HOLIDAY CARD BILL", "split": "TWO VERSIONS OF YOU", "minimum": "YOU A: MINIMUM", "mirror": "BE HONEST",
         "plan": "YOU B: $250 A MONTH", "grow": "8 YEARS LATER", "end": "YOUR MOVE"}
keys_ = sorted(STARTS); SCENES = []
for j, k in enumerate(keys_):
    a0 = -0.6 if j == 0 else S(k) - 0.2
    b0 = (S(keys_[j + 1]) - 0.2) if j + 1 < len(keys_) else TOTAL
    SCENES.append((a0, b0, PILLS[STARTS[k]], SC[STARTS[k]]))

SHAKE = [frac(1, 0.7), frac(5, 0.3), frac(6, 0.6), frac(9, 0.7), frac(10, 0.8), frac(12, 0.8)]
def cam(i, t):
    T0, T1 = SCENES[i][0], SCENES[i][1]
    lt = t - T0; p = cl(lt / (T1 - T0))
    # new camera: "corkscrew push": slow push-in while rotating through a small angle, with a circular drift
    d_ = 1 if i % 2 == 0 else -1
    s = 1.0 + 0.10 * ein(p)
    rot = d_ * (-1.6 + 3.2 * ein(p))
    ang = t * 1.3
    tx = 14 * math.cos(ang) * d_; ty = 10 * math.sin(ang)
    for k in SHAKE:
        dt = t - k
        if 0 <= dt < 0.5:
            amp = 22 * math.exp(-dt * 8)
            tx += amp * math.sin(dt * 70); ty += amp * math.cos(dt * 55); rot += amp * 0.05 * math.sin(dt * 60)
            s *= 1 + 0.045 * math.exp(-dt * 10)
    return s, tx, ty, rot

b2.SCENES = list(SCENES); b2.cam = cam; b2.TD = 0.38
b2.TR_TYPES = ["zoom", "whip", "slide", "zoom", "whip", "slide"]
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
