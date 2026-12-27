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

# "The Wish": two versions of YOU (party hat, New Year 2027 wish trend), same $3,000/month paycheck.
# Spend-it-all you: $800 car repair goes on a ~24 % card, paid at $50/mo -> ~$970 total.
# Cushion you: $50 auto-moved every payday (26 paydays = $1,300/yr), pays the $800 repair in cash.
# Keep $1,300/yr growing at ~7 %/yr for 20 years (incl. the $800 withdrawal at month 6) -> $53,314.
LINES = ["Your wish for twenty twenty-seven? Never be broke.",
 "Two versions of you.",
 "Same paycheck. Three thousand a month.",
 "This you spends every dollar.",
 "Then the car breaks. Eight hundred dollars.",
 "On a credit card? You pay nine seventy.",
 "This you moves fifty dollars every payday.",
 "Automatically. Into a cushion.",
 "Same car. Already paid. No stress.",
 "Be honest. Which you are you right now?",
 "That's thirteen hundred a year. All yours.",
 "Keep it growing for twenty years.",
 "Spend-it-all you? Zero.",
 "Cushion you? Fifty-three thousand dollars.",
 "Tonight, open a savings account for emergencies.",
 "Your twenty twenty-seven wish? Granted."]
STARTS = {0: "hook", 2: "pay", 3: "broke", 6: "cushion", 9: "mirror", 10: "grow", 14: "end"}
HL = {"YOUR", "WISH", "TWENTY-SEVEN?", "NEVER", "BROKE.", "TWO", "VERSIONS", "YOU.", "SAME", "THREE", "THOUSAND",
      "SPENDS", "EVERY", "DOLLAR.", "CAR", "BREAKS.", "EIGHT", "HUNDRED", "CREDIT", "NINE", "SEVENTY.", "MOVES",
      "CUSHION.", "FIFTY", "PAYDAY.", "AUTOMATICALLY.", "PAID.", "NO", "STRESS.", "HONEST.", "WHICH",
      "THIRTEEN", "YOURS.", "GROWING", "TWENTY", "ZERO.", "CUSHION", "FIFTY-THREE", "TONIGHT,", "SAVINGS",
      "EMERGENCIES.", "GRANTED."}

if __name__ == "__main__" and sys.argv[1] == "lines":
    json.dump({"lines": LINES, "starts": sorted(STARTS)}, open("lines.json", "w")); sys.exit()

SEG = [tuple(x) for x in json.load(open(os.path.join(EP, "seg.json")))]
TOTAL = round(SEG[-1][1] + 1.0, 2)
b3.SEG = SEG; b3.TOTAL = TOTAL; b3.HL = HL; b3.CAP = b3.mkcap()
S, E = b3.S, b3.E
def frac(i, f): return S(i) + (E(i) - S(i)) * f

FV20 = 53314
def payk(t):
    """0..1 progress of the paydays filling the cushion during line 7."""
    return cl((t - frac(6, 0.35)) / (frac(7, 0.6) - frac(6, 0.35)))
def Mval(t):
    if frac(6, 0.35) <= t < S(8):
        return 50 * round(26 * payk(t))
    return keyed(t, [(frac(2, 0.55), 0), (frac(2, 0.85), 3000), (frac(3, 0.4), 3000), (frac(3, 0.9), 0),
                     (frac(5, 0.45), 0), (frac(5, 0.85), -970), (frac(5, 0.97), -970), (frac(6, 0.3), 0),
                     (S(8), 1300), (frac(8, 0.25), 1300), (frac(8, 0.5), 500), (frac(10, 0.3), 500), (frac(10, 0.7), 1300),
                     (frac(11, 0.2), 1300), (E(11), 20000), (S(13), 20000), (frac(13, 0.85), FV20)])
MPK = [frac(2, 0.85), frac(3, 0.9), frac(5, 0.85), frac(8, 0.5), frac(10, 0.7), frac(13, 0.85)]
def counter(d, t, v=1, y=540, size=84, cap="YOUR MONEY"):
    networth(d, 540, Mval(t), v, MPK, y=y, size=size, cap=cap)

# --- character: YOU wears a New Year party hat (new accessory); droop tilts it sadly ---
def you(d, soft, cx, base, s, v, glow=True, droop=0.0, bow=False):
    fig2(d, soft, cx, base, s, v, glow)
    if v <= 0: return
    hy = base - 262 * s - 30 * s
    ang = -0.15 + 0.75 * droop
    def R(px, py):
        return (cx + px * math.cos(ang) - py * math.sin(ang), hy + px * math.sin(ang) + py * math.cos(ang))
    tri = [R(-34 * s, 0), R(34 * s, 0), R(0, -92 * s)]
    d.polygon(tri, fill=0, outline=g(v))
    d.line(tri + [tri[0]], fill=g(v), width=max(2, int(5 * s)), joint="curve")
    for k in (0.33, 0.66):   # stripes
        a_ = R(-34 * s * (1 - k), -92 * s * k); b_ = R(34 * s * (1 - k), -92 * s * k)
        d.line((a_, b_), fill=g(0.7 * v), width=max(1, int(3 * s)))
    px, py = R(0, -100 * s); r = 11 * s
    d.ellipse((px - r, py - r, px + r, py + r), fill=g(v))
    if bow:   # cushion-you also gets a bow tie
        by = base - 200 * s
        d.polygon([(cx, by), (cx - 30 * s, by - 16 * s), (cx - 30 * s, by + 16 * s)], fill=0)
        d.polygon([(cx, by), (cx + 30 * s, by - 16 * s), (cx + 30 * s, by + 16 * s)], fill=0)

# --- props ---
def star(d, cx, cy, r, v, rot=0.0, fill_=True):
    if v <= 0: return
    pts = []
    for k in range(10):
        rr = r if k % 2 == 0 else r * 0.45
        a = rot + k * math.pi / 5 - math.pi / 2
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    if fill_: d.polygon(pts, fill=g(v))
    else: d.line(pts + [pts[0]], fill=g(v), width=4, joint="curve")

def shooting_star(d, soft, t, t0, v, x0=-80, y0=780, x1=1000, y1=640, dur=1.2):
    k = (t - t0) / dur
    if k <= 0 or v <= 0: return
    k = min(k, 1.0); e = ease(k)
    x = x0 + (x1 - x0) * e; y = y0 + (y1 - y0) * e - 80 * math.sin(e * math.pi)
    for j in range(6):
        kk = max(0.0, e - 0.05 * (j + 1)); xx = x0 + (x1 - x0) * kk; yy = y0 + (y1 - y0) * kk - 80 * math.sin(kk * math.pi)
        d.ellipse((xx - 6 + j, yy - 6 + j, xx + 6 - j, yy + 6 - j), fill=g(v * (0.7 - 0.1 * j)))
    star(d, x, y, 30, v, rot=t * 3)
    ImageDraw.Draw(soft).ellipse((x - 60, y - 60, x + 60, y + 60), fill=g(0.35 * v))

def firework(d, cx, cy, t, t0, v, r=110, n=12):
    k = (t - t0) / 0.9
    if k <= 0 or k > 1.6 or v <= 0: return
    e = ease(min(k, 1)); fade = v * (1 - cl((k - 0.6) / 1.0))
    for j in range(n):
        a = j * 2 * math.pi / n
        r0, r1 = r * 0.35 * e, r * e
        d.line((cx + r0 * math.cos(a), cy + r0 * math.sin(a), cx + r1 * math.cos(a), cy + r1 * math.sin(a)), fill=g(fade), width=4)
        d.ellipse((cx + r1 * math.cos(a) - 4, cy + r1 * math.sin(a) - 4, cx + r1 * math.cos(a) + 4, cy + r1 * math.sin(a) + 4), fill=g(fade))

def big_year(d, cx, cy, v, txt="2027", size=150):
    if v <= 0: return
    f = F(size); tw = d.textlength(txt, font=f)
    for dx, dy in ((-3, 0), (3, 0), (0, -3), (0, 3)):
        d.text((cx - tw / 2 + dx, cy + dy), txt, font=f, fill=g(v))
    d.text((cx - tw / 2, cy), txt, font=f, fill=0)

def paycheck(d, cx, cy, s, v, amt="$3,000"):
    if v <= 0: return
    w = max(2, int(5 * s)); hw, hh = 150 * s, 66 * s
    d.rounded_rectangle((cx - hw, cy - hh, cx + hw, cy + hh), int(10 * s), outline=g(v), width=w, fill=0)
    label(d, cx - 50 * s, cy - 44 * s, "PAYCHECK", 0.7 * v, max(8, int(18 * s)), 4)
    f = F(max(8, int(48 * s))); tw = d.textlength(amt, font=f)
    d.text((cx - tw / 2, cy - 12 * s), amt, font=f, fill=g(v))

def shopbag(d, cx, base, s, v, txt=None):
    if v <= 0: return
    w = max(2, int(5 * s))
    d.rectangle((cx - 50 * s, base - 120 * s, cx + 50 * s, base), outline=g(v), width=w, fill=0)
    d.arc((cx - 26 * s, base - 160 * s, cx + 26 * s, base - 90 * s), 180, 360, fill=g(v), width=w)
    if txt: label(d, cx, base - 74 * s, txt, 0.8 * v, max(8, int(18 * s)), 2)

def coin(d, x, y, v, r=18, txt="$"):
    if v <= 0: return
    d.ellipse((x - r, y - r, x + r, y + r), outline=g(v), width=4, fill=0)
    f = F(int(r * 1.3)); tw = d.textlength(txt, font=f)
    d.text((x - tw / 2, y - r * 0.85), txt, font=f, fill=g(v))

def car(d, soft, cx, base, s, v, t, smoke=0.0, fixed=0.0):
    if v <= 0: return
    w = max(2, int(6 * s))
    body = [(cx - 190 * s, base - 50 * s), (cx - 190 * s, base - 105 * s), (cx - 120 * s, base - 115 * s),
            (cx - 70 * s, base - 175 * s), (cx + 80 * s, base - 175 * s), (cx + 135 * s, base - 115 * s),
            (cx + 190 * s, base - 105 * s), (cx + 190 * s, base - 50 * s)]
    d.line(body, fill=g(v), width=w, joint="curve")
    d.line((cx - 190 * s, base - 50 * s, cx + 190 * s, base - 50 * s), fill=g(v), width=w)
    d.line([(cx - 55 * s, base - 160 * s), (cx + 5 * s, base - 160 * s), (cx + 5 * s, base - 118 * s), (cx - 95 * s, base - 118 * s), (cx - 55 * s, base - 160 * s)], fill=g(0.7 * v), width=max(2, int(4 * s)))
    d.line([(cx + 25 * s, base - 160 * s), (cx + 75 * s, base - 160 * s), (cx + 110 * s, base - 118 * s), (cx + 25 * s, base - 118 * s), (cx + 25 * s, base - 160 * s)], fill=g(0.7 * v), width=max(2, int(4 * s)))
    for x in (-110, 110):
        d.ellipse((cx + x * s - 42 * s, base - 84 * s, cx + x * s + 42 * s, base), outline=g(v), width=w, fill=0)
        d.ellipse((cx + x * s - 12 * s, base - 54 * s, cx + x * s + 12 * s, base - 30 * s), fill=g(0.6 * v))
    if smoke > 0:   # broken: smoke puffs from the hood
        for j in range(4):
            ph = (t * 0.8 + j / 4) % 1
            x = cx + 150 * s + 25 * s * math.sin(ph * 5 + j); y = base - 120 * s - ph * 230 * s; r = (16 + 34 * ph) * s
            d.ellipse((x - r, y - r, x + r, y + r), outline=g(smoke * v * (1 - ph)), width=max(2, int(4 * s)))
    if fixed > 0:
        for j in range(4):
            a = t * 2 + j * math.pi / 2; x = cx + 220 * s * math.cos(a) * 0.9; y = base - 120 * s + 80 * s * math.sin(a)
            star(d, x, y, 14 * s, fixed * v, rot=t * 2)

def price_tag(d, cx, cy, txt, k, s=1.0):
    if k <= 0: return
    sc = eback(k, 2) * s; f = F(max(8, int(40 * sc))); tw = d.textlength(txt, font=f)
    hw, hh = tw / 2 + 22 * sc, 34 * sc
    d.polygon([(cx - hw - 26 * sc, cy), (cx - hw, cy - hh), (cx + hw, cy - hh), (cx + hw, cy + hh), (cx - hw, cy + hh)], fill=0, outline=g(k))
    d.line([(cx - hw - 26 * sc, cy), (cx - hw, cy - hh), (cx + hw, cy - hh), (cx + hw, cy + hh), (cx - hw, cy + hh), (cx - hw - 26 * sc, cy)], fill=g(k), width=4)
    d.ellipse((cx - hw - 8 * sc, cy - 6 * sc, cx - hw + 4 * sc, cy + 6 * sc), fill=g(k))
    d.text((cx - tw / 2 + 4, cy - 24 * sc), txt, font=f, fill=g(k))

def card(d, cx, cy, s, v):
    if v <= 0: return
    w = max(2, int(5 * s)); hw, hh = 140 * s, 88 * s
    d.rounded_rectangle((cx - hw, cy - hh, cx + hw, cy + hh), int(16 * s), outline=g(v), width=w, fill=0)
    d.rectangle((cx - hw, cy - 50 * s, cx + hw, cy - 24 * s), fill=g(0.8 * v))
    d.rounded_rectangle((cx - 105 * s, cy + 4 * s, cx - 60 * s, cy + 36 * s), int(5 * s), outline=g(v), width=max(2, int(3 * s)))
    label(d, cx + 35 * s, cy + 34 * s, "CREDIT", 0.7 * v, max(8, int(20 * s)), 3)

def meter(d, cx, cy, v, val, w=420):
    """interest meter: bar from $800 that keeps filling to $970."""
    if v <= 0: return
    d.rounded_rectangle((cx - w / 2, cy - 22, cx + w / 2, cy + 22), 22, outline=g(v), width=4)
    p = cl((val - 800) / 170)
    base_w = (w - 12) * 800 / 970
    d.rounded_rectangle((cx - w / 2 + 6, cy - 16, cx - w / 2 + 6 + base_w, cy + 16), 16, fill=g(0.45 * v))
    if p > 0:
        d.rounded_rectangle((cx - w / 2 + 6 + base_w - 10, cy - 16, cx - w / 2 + 6 + base_w + (w - 12 - base_w) * p, cy + 16), 16, fill=g(v))
    label(d, cx, cy + 40, "YOU PAY ${:,}".format(int(round(val))), v, 30, 3)

def cushion(d, soft, cx, base, s, v, t, fill_=0.0):
    """a pillow labelled CUSHION that puffs up as it fills."""
    if v <= 0: return
    p = cl(fill_); hw = (120 + 40 * p) * s; hh = (30 + 70 * p) * s
    cy = base - hh - 6 * s
    w = max(2, int(6 * s))
    pts = []
    for k in range(64):
        a = k / 64 * 2 * math.pi
        bulge = 1 + 0.08 * math.cos(4 * a)
        pts.append((cx + hw * math.cos(a) * (1 + 0.1 * abs(math.sin(a))) , cy + hh * math.sin(a) * bulge))
    d.polygon(pts, fill=g(0.06 * v + 0.06 * p * v))
    d.line(pts + [pts[0]], fill=g(v), width=w, joint="curve")
    for sx in (-1, 1):
        for sy in (-1, 1):
            x = cx + sx * hw * 0.98; y = cy + sy * hh * 0.9
            d.line((x, y, x + sx * 16 * s, y + sy * 12 * s), fill=g(v), width=w)
    label(d, cx, cy - 12 * s, "CUSHION", 0.85 * v, max(8, int(24 * s)), 4, ko=False)
    if p > 0.5: ImageDraw.Draw(soft).ellipse((cx - hw - 30, cy - hh - 30, cx + hw + 30, cy + hh + 30), fill=g(0.1 * v * p))

def payday_strip(d, cx, cy, v, k):
    """26 tiny payday dots in two rows, ticked off as k goes 0..1."""
    if v <= 0: return
    n = 26; on = int(round(n * k))
    for j in range(n):
        r_, c_ = divmod(j, 13)
        x = cx - 6 * 52 + c_ * 52; y = cy + r_ * 52
        d.ellipse((x - 16, y - 16, x + 16, y + 16), outline=g(0.5 * v), width=3, fill=g(v) if j < on else 0)
    label(d, cx, cy - 56, "26 PAYDAYS", 0.75 * v, 24, 5)

def stamp(d, cx, cy, txt, k, s=1.0):
    if k <= 0: return
    sc = 1.8 - 0.8 * ease(k); f = F(max(8, int(40 * s * sc))); tw = d.textlength(txt, font=f)
    d.rounded_rectangle((cx - tw / 2 - 18 * sc, cy - 32 * s * sc, cx + tw / 2 + 18 * sc, cy + 32 * s * sc), int(8 * sc), outline=g(k), width=max(2, int(6 * sc)))
    d.text((cx - tw / 2, cy - 22 * s * sc), txt, font=f, fill=g(k))

def arrow(d, x0, y0, x1, y1, v, k=1.0, wdt=6):
    if v <= 0 or k <= 0: return
    x1 = x0 + (x1 - x0) * ease(k); y1 = y0 + (y1 - y0) * ease(k)
    d.line((x0, y0, x1, y1), fill=g(v), width=wdt)
    a = math.atan2(y1 - y0, x1 - x0)
    d.polygon([(x1, y1), (x1 - 24 * math.cos(a - 0.45), y1 - 24 * math.sin(a - 0.45)), (x1 - 24 * math.cos(a + 0.45), y1 - 24 * math.sin(a + 0.45))], fill=g(v))

def growth(d, soft, x0, base, w, h, p, v):
    """money-that-grows curve drawn left to right, with a year marker."""
    if v <= 0: return
    d.line((x0, base, x0 + w, base), fill=g(0.5 * v), width=3)
    d.line((x0, base, x0, base - h), fill=g(0.5 * v), width=3)
    n = max(2, int(60 * p)); pts = []
    for k in range(n + 1):
        q = p * k / n
        y = ((1.0725 ** (20 * q)) - 1) / (1.0725 ** 20 - 1)
        pts.append((x0 + w * q, base - h * (0.08 * q + 0.92 * y)))
    d.line(pts, fill=g(v), width=7, joint="curve")
    ex, ey = pts[-1]
    d.ellipse((ex - 12, ey - 12, ex + 12, ey + 12), fill=g(v))
    ImageDraw.Draw(soft).ellipse((ex - 50, ey - 50, ex + 50, ey + 50), fill=g(0.35 * v))
    label(d, ex, base + 18, "YEAR {}".format(max(1, int(round(20 * p)))), 0.8 * v, 24, 3)

def glass_case(d, soft, cx, cy, s, v, t, k=0.0):
    """'IN CASE OF EMERGENCY' glass box with a savings piggy-coin inside; k opens a new-account tick."""
    if v <= 0: return
    w = max(2, int(6 * s)); hw, hh = 190 * s, 210 * s
    d.rounded_rectangle((cx - hw, cy - hh, cx + hw, cy + hh), int(12 * s), outline=g(v), width=w, fill=0)
    d.rounded_rectangle((cx - hw + 22 * s, cy - hh + 70 * s, cx + hw - 22 * s, cy + hh - 22 * s), int(8 * s), outline=g(0.6 * v), width=max(2, int(3 * s)))
    label(d, cx, cy - hh + 18 * s, "IN CASE OF", 0.8 * v, max(8, int(22 * s)), 4)
    label(d, cx, cy - hh + 44 * s, "EMERGENCY", v, max(8, int(22 * s)), 4)
    for j in range(3):   # glass glints
        x = cx - 120 * s + j * 40 * s + 30 * s * math.sin(t * 1.5)
        d.line((x, cy - 60 * s, x + 40 * s, cy - 120 * s), fill=g(0.35 * v), width=max(2, int(3 * s)))
    coin(d, cx, cy + 50 * s, v, r=int(70 * s), txt="$")
    label(d, cx, cy + 140 * s, "SAVINGS", 0.85 * v, max(8, int(24 * s)), 4)
    if k > 0:
        e = ease(k); bx, by = cx + hw - 10 * s, cy - hh + 10 * s; r = 40 * s * eback(k, 2)
        d.ellipse((bx - r, by - r, bx + r, by + r), fill=g(v))
        b2.KO[0].line([(bx - r * 0.45, by), (bx - r * 0.1, by + r * 0.35), (bx + r * 0.5, by - r * 0.35)], fill=g(v), width=max(2, int(8 * s)))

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
    split = cl((t - frac(1, 0.35)) / 0.45)
    big_year(d, 540, 640, 0.9 * (1 - 0.6 * split), size=120)
    shooting_star(d, soft, t, -0.6, 1.0)
    firework(d, 230, 820, t, 0.35, 1.0); firework(d, 860, 760, t, 0.75, 1.0, r=90)
    firework(d, 760, 900, t, frac(0, 0.8), 1.0, r=80)
    if split <= 0:
        spot(soft, 540, 1.0); you(d, soft, 540, GY, 1.0, 1.0)
        chip(d, 540, 820, "NEVER BROKE AGAIN", 1.0, 36, filled=True)
        label(d, 540, GY + 22, "YOU", 0.8, 26)
    else:
        e = ease(split)
        you(d, soft, 540 - 270 * e, GY, 1.0 - 0.1 * e, 1.0)
        you(d, soft, 540 + 270 * e, GY, 1.0 - 0.1 * e, 1.0)
        chip(d, 540, 815, "2 VERSIONS OF YOU", split, 34, filled=True)
        label(d, 540 - 270 * e, GY + 22, "YOU A", 0.8 * split, 26); label(d, 540 + 270 * e, GY + 22, "YOU B", 0.8 * split, 26)
    floor_(d)

def sc_pay(d, soft, t, T0):
    a = P(t, T0, 0.25); dots(d); counter(d, t, a)
    for j, x in enumerate((270, 810)):
        you(d, soft, x, GY, 0.9, a)
        k = cl((t - frac(2, 0.15) - 0.15 * j) / 0.4)
        paycheck(d, x, 760 + 200 * (1 - ebounce(k)), 0.85, a * k)
        label(d, x, GY + 22, "YOU A" if j == 0 else "YOU B", 0.8 * a, 26)
    chip(d, 540, 950, "SAME $3,000", cl((t - frac(2, 0.5)) / 0.3), 34, filled=True)
    floor_(d)

def sc_broke(d, soft, t, T0):
    a = P(t, T0, 0.25); dots(d)
    counter(d, t, a, cap="SPEND-IT-ALL YOU")
    car_k = cl((t - S(4)) / 0.35)
    droop = cl((t - frac(5, 0.5)) / 0.5)
    yx = 300 if car_k <= 0 else 300 - 120 * ease(car_k)
    you(d, soft, yx, GY, 0.95 - 0.15 * ease(car_k), a, droop=droop)
    label(d, yx, GY + 22, "YOU A", 0.8 * a, 26)
    # line 3: paycheck melts into coins flying to shopping bags
    k3 = 1 - car_k
    if k3 > 0:
        pk = cl((t - frac(3, 0.3)) / 0.6)
        paycheck(d, 560, 770, 0.8, a * k3 * (1 - pk))
        for j in range(6):
            kk = cl((t - frac(3, 0.3) - 0.07 * j) / 0.5)
            if 0 < kk < 1:
                x = 560 + (700 + (j % 3) * 110 - 560) * kk; y = 770 + (GY - 160 - 770) * kk - 150 * math.sin(kk * math.pi)
                coin(d, x, y, a * k3)
        for j, txt in enumerate(("SHOES", "FOOD", "GAME")):
            shopbag(d, 700 + j * 110, GY, 0.85, a * k3 * cl((t - frac(3, 0.35) - 0.1 * j) / 0.3), txt)
    if car_k > 0:
        card_k = cl((t - S(5)) / 0.35)
        car(d, soft, 640, GY, 0.95 - 0.25 * ease(card_k), a * car_k, t, smoke=1.0)
        price_tag(d, 640, 920 - 60 * ease(card_k), "$800", cl((t - frac(4, 0.55)) / 0.3) * (1 - card_k))
        if card_k > 0:
            card(d, 640, 860, 0.9, a * card_k)
            val = keyed(t, [(frac(5, 0.4), 800), (frac(5, 0.9), 970)])
            meter(d, 540, 1010, a * card_k, val)
            chip(d, 640, 712, "24% INTEREST", cl((t - frac(5, 0.3)) / 0.3), 28)
    floor_(d)

def sc_cushion(d, soft, t, T0):
    a = P(t, T0, 0.25); dots(d)
    counter(d, t, a, cap="CUSHION YOU")
    car_k = cl((t - S(8)) / 0.35)
    smile = cl((t - frac(8, 0.7)) / 0.3)
    yx = 780 + 80 * ease(car_k)
    if smile > 0: yx = 860 - 480 * ease(smile)
    you(d, soft, yx, GY, 0.95, a, bow=True)
    label(d, yx, GY + 22, "YOU B", 0.8 * a, 26)
    fill_ = payk(t) if t < S(8) else max(1.0 - 0.6 * cl((t - frac(8, 0.3)) / 0.3), 0.4 + 0.6 * smile)
    cx_ = 380 - 170 * ease(car_k) + 510 * ease(smile)
    if t >= T0:
        k7 = 1 - car_k
        if k7 > 0:
            payday_strip(d, 540, 760, a * k7, payk(t))
            # coins drop into the cushion on each payday
            ph = (payk(t) * 26) % 1
            if 0 < payk(t) < 1: coin(d, 380, 860 + 260 * ph, a * k7 * (1 - ph * 0.5), txt="50")
            chip(d, 540, 960, "$50 EVERY PAYDAY", cl((t - frac(6, 0.5)) / 0.3) * k7 * (1 - cl((t - S(7)) / 0.2)), 30)
            chip(d, 540, 960, "AUTOMATIC", cl((t - frac(7, 0.1)) / 0.25) * k7, 30)
        cushion(d, soft, cx_, GY, 1.0 - 0.25 * car_k * (1 - smile), a, t, fill_)
    if car_k > 0 and smile < 1:
        v8 = a * car_k * (1 - smile)
        car(d, soft, 560, GY - 0, 0.9, v8, t, smoke=1 - cl((t - frac(8, 0.4)) / 0.2), fixed=cl((t - frac(8, 0.4)) / 0.2))
        price_tag(d, 560, 920, "$800", cl((t - frac(8, 0.05)) / 0.25) * (1 - smile))
        stamp(d, 560, 800, "PAID", cl((t - frac(8, 0.4)) / 0.2) * (1 - smile), 1.3)
    if smile > 0:
        spot(soft, yx, smile)
        for j in range(5):
            a_ = t * 1.6 + j * 2 * math.pi / 5
            star(d, yx + 150 * math.cos(a_), GY - 170 + 90 * math.sin(a_), 16, smile * a, rot=t * 2)
        chip(d, 540, 820, "NO STRESS", smile, 36, filled=True)
    floor_(d)

def sc_mirror(d, soft, t, T0):
    a = P(t, T0, 0.25); dots(d)
    divider(d, a)
    you(d, soft, 270, GY, 0.9, a * 0.75, droop=1.0)
    you(d, soft, 810, GY, 0.9, a, bow=True)
    label(d, 270, GY + 22, "SPEND-IT-ALL", 0.8 * a, 24, 4); label(d, 810, GY + 22, "CUSHION", 0.8 * a, 24, 4)
    chip(d, 540, 760, "WHICH ONE ARE YOU?", cl((t - frac(9, 0.35)) / 0.3), 34, filled=True)
    bob = 18 * math.sin(t * 6)
    arrow(d, 470, 860 + bob, 300, 900 + bob, a, cl((t - frac(9, 0.5)) / 0.3))
    arrow(d, 610, 860 - bob, 780, 900 - bob, a, cl((t - frac(9, 0.6)) / 0.3))
    for j in range(3):
        k = cl((t - frac(9, 0.2) - 0.12 * j) / 0.3)
        if k > 0: d.text((480 + j * 40, 980 - 6 * math.sin(t * 4 + j)), "?", font=F(int(56 * eback(k, 2))), fill=g(0.8 * a * k))
    floor_(d)

def sc_grow(d, soft, t, T0):
    a = P(t, T0, 0.25); dots(d)
    split = cl((t - S(12)) / 0.4)
    k0 = 1 - split
    if k0 > 0:
        counter(d, t, a * k0, cap="CUSHION YOU")
        gk = cl((t - S(11)) / (E(11) - S(11)))
        if t < S(11):
            chip(d, 540, 760, "$50 x 26 = $1,300", cl((t - frac(10, 0.3)) / 0.3) * k0, 34, filled=True)
            chip(d, 540, 870, "ALL YOURS", cl((t - frac(10, 0.7)) / 0.3) * k0, 30)
            cushion(d, soft, 360, GY, 0.9, a * k0, t, 1.0)
            you(d, soft, 760, GY, 0.95, a * k0, bow=True)
        else:
            growth(d, soft, 160, GY - 30, 640, 460, gk, a * k0)
            you(d, soft, 900, GY, 0.6, a * k0, glow=False, bow=True)
            chip(d, 480, 700, "~7% A YEAR", cl((t - frac(11, 0.2)) / 0.3) * k0, 28)
    if split > 0:
        v = a * split
        divider(d, v)
        chip(d, 540, 700, "20 YEARS LATER", v, 30, filled=True)
        lv = cl((t - frac(12, 0.4)) / 0.3)
        rv = keyed(t, [(S(13), 20000), (frac(13, 0.85), FV20)]) if t >= S(13) else 20000
        networth(d, 280, 0, v * (0.4 + 0.6 * lv), [frac(12, 0.4)], y=560, size=60, cap="SPEND-IT-ALL")
        networth(d, 790, rv, v * (0.35 + 0.65 * cl((t - S(13)) / 0.3)), [frac(13, 0.85)], y=560, size=60, cap="CUSHION YOU")
        you(d, soft, 270, GY, 0.8, v * 0.7, glow=False, droop=1.0)
        you(d, soft, 790, GY, 0.8, v, bow=True)
        stamp(d, 280, 800, "$0", lv, 1.5)
        if t > frac(13, 0.85):
            confetti(d, 790, 820, t - frac(13, 0.85))
            spot(soft, 790, 0.9)
    floor_(d)

def sc_end(d, soft, t, T0):
    a = P(t, T0, 0.25); dots(d)
    k15 = 1 - cl((t - S(15)) / 0.3)
    if k15 > 0:
        counter(d, t, a * k15, cap="CUSHION YOU")
        glass_case(d, soft, 540, 1000, 1.0, a * k15, t, k=cl((t - frac(14, 0.6)) / 0.3))
        chip(d, 540, 730, "TONIGHT", k15 * a, 34, filled=True)
    k16 = cl((t - S(15)) / 0.3)
    if k16 > 0:
        counter(d, t, k16)
        big_year(d, 540, 640, 0.5 * k16, size=120)
        shooting_star(d, soft, t, S(15) - 0.1, k16, x0=1100, y0=650, x1=-100, y1=820, dur=1.3)
        spot(soft, 540, k16)
        you(d, soft, 540, GY, 1.0, a * k16, bow=True)
        stamp(d, 540, 950, "WISH GRANTED", cl((t - frac(15, 0.6)) / 0.25), 1.1)
        firework(d, 220, 800, t, frac(15, 0.6), k16); firework(d, 860, 820, t, frac(15, 0.75), k16, r=90)
        label(d, 540, GY + 22, "YOU", 0.8 * k16, 26)
    floor_(d)

SC = {"hook": sc_hook, "pay": sc_pay, "broke": sc_broke, "cushion": sc_cushion, "mirror": sc_mirror, "grow": sc_grow, "end": sc_end}
PILLS = {"hook": "YOUR 2027 WISH", "pay": "SAME PAYCHECK", "broke": "YOU A", "cushion": "YOU B",
         "mirror": "BE HONEST", "grow": "20 YEARS", "end": "YOUR MOVE"}
keys_ = sorted(STARTS); SCENES = []
for j, k in enumerate(keys_):
    a0 = -0.6 if j == 0 else S(k) - 0.2
    b0 = (S(keys_[j + 1]) - 0.2) if j + 1 < len(keys_) else TOTAL
    SCENES.append((a0, b0, PILLS[STARTS[k]], SC[STARTS[k]]))

SHAKE = [frac(2, 0.85), frac(4, 0.5), frac(5, 0.85), frac(8, 0.45), frac(10, 0.7), frac(12, 0.4), frac(13, 0.85), frac(15, 0.6)]
def cam(i, t):
    T0, T1 = SCENES[i][0], SCENES[i][1]
    lt = t - T0; p = cl(lt / (T1 - T0))
    # new for this episode: each scene starts tight and slowly pulls back while rolling through a gentle tilt
    # (alternating direction), like a camera drifting back to reveal more of the room.
    s = 1.11 - 0.07 * ein(p)
    direction = 1 if i % 2 else -1
    rot = direction * (-1.8 + 3.6 * ein(p))
    tx = 0.0; ty = 18 - 36 * ein(p)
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
