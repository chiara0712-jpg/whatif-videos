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

# "Three Leaks": stop-doing-this advice for the viewer, one character (YOU in sunglasses), one YOUR MONEY counter.
# Trend: "lock in" before the New Year (2027). Leaks: forgotten subscriptions ~$50/mo, delivery fees/markups vs
# cooking ~$200/mo, impulse buys ~$150/mo -> $400/mo kept.
# $400/mo at ~7 %/yr (monthly): 10 yrs $69,234; 20 yrs $208,371; 30 yrs $487,988.
LINES = ["Keep more of your paycheck in twenty twenty-seven.",
 "Stop these three money leaks.",
 "Leak one. Apps you forgot you pay for.",
 "Cancel them. Keep fifty dollars a month.",
 "Leak two. Paying extra for delivery.",
 "Cook at home more. Keep two hundred.",
 "Be honest. Where did last month's money go?",
 "Leak three. Buying the second you want it.",
 "Sleep on it. Keep one hundred fifty.",
 "That's four hundred a month. Back to you.",
 "Two versions of you. Twenty years later.",
 "Leaky you? Zero.",
 "Locked-in you? Two hundred eight thousand.",
 "Tonight, cancel one app you never open.",
 "Keep more of your paycheck. Starting now."]
STARTS = {0: "hook", 2: "r1", 4: "r2", 6: "mirror", 7: "r3", 9: "twin", 13: "end"}
HL = {"KEEP", "MORE", "YOUR", "PAYCHECK", "TWENTY-SEVEN.", "STOP", "THREE", "LEAKS.", "ONE.", "APPS", "FORGOT",
      "CANCEL", "FIFTY", "MONTH.", "TWO.", "EXTRA", "DELIVERY.", "COOK", "HUNDRED.", "HONEST.", "WHERE", "MONEY",
      "GO?", "THREE.", "SECOND", "WANT", "SLEEP", "FIFTY.", "FOUR", "YOU.", "VERSIONS", "YEARS", "LEAKY", "ZERO.",
      "LOCKED-IN", "THOUSAND.", "TONIGHT,", "NEVER", "NOW."}

if __name__ == "__main__" and sys.argv[1] == "lines":
    json.dump({"lines": LINES, "starts": sorted(STARTS)}, open("lines.json", "w")); sys.exit()

SEG = [tuple(x) for x in json.load(open(os.path.join(EP, "seg.json")))]
TOTAL = round(SEG[-1][1] + 1.6, 2)
b3.SEG = SEG; b3.TOTAL = TOTAL; b3.HL = HL; b3.CAP = b3.mkcap()
S, E = b3.S, b3.E
def frac(i, f): return S(i) + (E(i) - S(i)) * f

FV20 = 208371
def Mval(t):
    return keyed(t, [(frac(3, 0.5), 0), (frac(3, 0.85), 50), (frac(5, 0.5), 50), (frac(5, 0.85), 250),
                     (frac(8, 0.5), 250), (frac(8, 0.85), 400), (S(12), 400), (frac(12, 0.85), FV20)])
MPK = [frac(3, 0.85), frac(5, 0.85), frac(8, 0.85), frac(12, 0.85)]
def counter(d, t, v=1, y=540, size=84):
    networth(d, 540, Mval(t), v, MPK, y=y, size=size, cap="YOUR MONEY")

def plugged(t):
    return (t > frac(3, 0.6)) + (t > frac(5, 0.6)) + (t > frac(8, 0.6))

# --- character: YOU wears sunglasses (new accessory) ---
def you(d, soft, cx, base, s, v, glow=True, shades=True):
    fig2(d, soft, cx, base, s, v, glow)
    if not shades or v <= 0: return
    hy = base - 262 * s
    for sx in (-1, 1):
        x0 = cx + sx * 4 * s if sx > 0 else cx - 34 * s
        d.rounded_rectangle((x0, hy - 12 * s, x0 + 30 * s, hy + 8 * s), int(7 * s), fill=0)
    d.line((cx - 40 * s, hy - 8 * s, cx + 40 * s, hy - 8 * s), fill=0, width=max(2, int(4 * s)))
    ImageDraw.Draw(soft).line((cx + 10 * s, hy - 10 * s, cx + 26 * s, hy - 10 * s), fill=g(0.6 * v), width=max(2, int(4 * s)))

# --- props ---
def bucket(d, soft, cx, base, s, v, t, fill_=0.7, holes=3, plug=0, drip=True, label_txt="PAYCHECK"):
    """bucket with up to 3 holes; `plug` holes are corked; open holes drip coins."""
    if v <= 0: return
    w = max(2, int(6 * s)); tw, bw, h = 130 * s, 100 * s, 230 * s
    top = base - h
    fh = (h - 30 * s) * cl(fill_)
    if fh > 4:
        k = fh / h
        d.polygon([(cx - bw + 8 * s - (tw - bw) * k, base - 12 * s - fh), (cx + bw - 8 * s + (tw - bw) * k, base - 12 * s - fh),
                   (cx + bw - 8 * s, base - 12 * s), (cx - bw + 8 * s, base - 12 * s)], fill=g(0.35 * v))
        for j in range(3):   # ripples
            yy = base - 12 * s - fh + 4 * s
            xx = cx - 60 * s + j * 60 * s + 10 * s * math.sin(t * 3 + j)
            d.arc((xx - 20 * s, yy - 6 * s, xx + 20 * s, yy + 6 * s), 0, 180, fill=g(0.8 * v), width=max(1, int(3 * s)))
    d.line([(cx - tw, top), (cx - bw, base), (cx + bw, base), (cx + tw, top)], fill=g(v), width=w, joint="curve")
    d.ellipse((cx - tw, top - 18 * s, cx + tw, top + 18 * s), outline=g(v), width=w)
    d.arc((cx - tw * 0.9, top - 150 * s, cx + tw * 0.9, top + 40 * s), 200, 340, fill=g(0.7 * v), width=max(2, int(4 * s)))
    if label_txt: label(d, cx, top + 50 * s, label_txt, 0.75 * v, max(8, int(22 * s)), 4)
    for j in range(holes):
        hx = cx - 60 * s + j * 60 * s; hy = base - 60 * s
        if j < plug:
            d.rounded_rectangle((hx - 14 * s, hy - 12 * s, hx + 14 * s, hy + 12 * s), int(5 * s), fill=g(v))
        else:
            d.ellipse((hx - 9 * s, hy - 9 * s, hx + 9 * s, hy + 9 * s), fill=0, outline=g(v), width=max(1, int(3 * s)))
            if drip:
                for q in range(2):
                    ph = (t * 1.3 + q * 0.5 + j * 0.27) % 1
                    yy = hy + 14 * s + ph * 190 * s; xx = hx + 6 * s * ph
                    r = 11 * s
                    d.ellipse((xx - r, yy - r, xx + r, yy + r), outline=g(v * (1 - ph * 0.7)), width=max(1, int(3 * s)), fill=0)
                    d.text((xx - 5 * s, yy - 9 * s), "$", font=F(max(8, int(15 * s))), fill=g(v * (1 - ph * 0.7)))

def mini_bucket(d, soft, t, v):
    """small bucket in the lower right that shows how many leaks are plugged."""
    bucket(d, soft, 800, GY - 2, 0.55, v, t, fill_=0.25 + 0.2 * plugged(t), plug=plugged(t), label_txt=None)

def app_grid(scr_t, marks):
    def scr(d, soft, cx, cy, s, v):
        for k in range(9):
            r, c = divmod(k, 3)
            x = cx - 60 * s + c * 60 * s; y = cy - 90 * s + r * 70 * s
            hot = k in marks
            d.rounded_rectangle((x - 22 * s, y - 22 * s, x + 22 * s, y + 22 * s), int(9 * s), outline=g(v if hot else 0.45 * v), width=max(2, int(3 * s)), fill=0)
            if hot:
                kk = marks[k]
                if kk > 0:
                    d.line((x - 16 * s, y - 16 * s, x + 16 * s, y + 16 * s), fill=g(v * kk), width=max(2, int(5 * s)))
                    d.line((x + 16 * s, y - 16 * s, x - 16 * s, y + 16 * s), fill=g(v * kk), width=max(2, int(5 * s)))
        label(d, cx, cy + 130 * s, "SUBSCRIPTIONS", 0.6 * v, max(8, int(16 * s)), 3)
    return scr

def phone(d, soft, cx, cy, s, v, screen=None):
    if v <= 0: return
    w = max(2, int(6 * s)); hw, hh = 95 * s, 180 * s
    d.rounded_rectangle((cx - hw, cy - hh, cx + hw, cy + hh), int(28 * s), outline=g(v), width=w, fill=0)
    d.rounded_rectangle((cx - 26 * s, cy - hh + 14 * s, cx + 26 * s, cy - hh + 26 * s), int(6 * s), fill=g(v))
    if screen: screen(d, soft, cx, cy, s, v)

def price_pop(d, x, y, txt, k):
    if k <= 0: return
    f = F(max(8, int(30 * eback(k, 2)))); tw = d.textlength(txt, font=f)
    d.rounded_rectangle((x - tw / 2 - 12, y - 22, x + tw / 2 + 12, y + 22), 10, outline=g(k), width=3, fill=0)
    d.text((x - tw / 2, y - 18), txt, font=f, fill=g(k))

def scooter(d, cx, base, s, v, t):
    if v <= 0: return
    w = max(2, int(5 * s))
    for x in (-90, 90):
        d.ellipse((cx + x * s - 32 * s, base - 64 * s, cx + x * s + 32 * s, base), outline=g(v), width=w, fill=0)
        a = t * 9; d.line((cx + x * s, base - 32 * s, cx + x * s + 26 * s * math.cos(a), base - 32 * s + 26 * s * math.sin(a)), fill=g(0.6 * v), width=max(1, int(3 * s)))
    d.line([(cx - 90 * s, base - 32 * s), (cx - 40 * s, base - 70 * s), (cx + 60 * s, base - 70 * s), (cx + 90 * s, base - 32 * s)], fill=g(v), width=w)
    d.line([(cx + 60 * s, base - 70 * s), (cx + 80 * s, base - 170 * s), (cx + 115 * s, base - 170 * s)], fill=g(v), width=w)
    d.rectangle((cx - 110 * s, base - 200 * s, cx - 10 * s, base - 100 * s), outline=g(v), width=w, fill=0)   # delivery box
    label(d, cx - 60 * s, base - 162 * s, "FOOD", 0.8 * v, max(8, int(18 * s)), 3)
    for j in range(3):   # speed lines
        y = base - 150 * s + j * 40 * s; x0 = cx - 150 * s - ((t * 400 + j * 60) % 120) * s
        d.line((x0 - 60 * s, y, x0, y), fill=g(0.45 * v), width=max(1, int(3 * s)))

def pot(d, soft, cx, base, s, v, t):
    if v <= 0: return
    w = max(2, int(6 * s))
    d.rectangle((cx - 170 * s, base - 40 * s, cx + 170 * s, base), outline=g(v), width=w, fill=0)   # stove
    for x in (-90, 90):
        d.ellipse((cx + x * s - 50 * s, base - 52 * s, cx + x * s + 50 * s, base - 36 * s), outline=g(0.6 * v), width=max(1, int(3 * s)))
    d.rounded_rectangle((cx - 120 * s, base - 170 * s, cx + 40 * s, base - 52 * s), int(18 * s), outline=g(v), width=w, fill=0)
    d.line((cx + 40 * s, base - 140 * s, cx + 120 * s, base - 150 * s), fill=g(v), width=w)
    d.rounded_rectangle((cx - 130 * s, base - 186 * s, cx + 50 * s, base - 170 * s), int(6 * s), fill=g(v))
    for j in range(3):
        ph = (t * 0.9 + j / 3) % 1; x = cx - 80 * s + j * 40 * s
        pts = [(x + 12 * s * math.sin(ph * 6 + q * 0.8 + j), base - 200 * s - ph * 160 * s - q * 18 * s) for q in range(5)]
        d.line(pts, fill=g(v * (1 - ph)), width=max(2, int(4 * s)), joint="curve")

def buy_button(d, soft, cx, cy, s, v, press=0.0, locked=0.0):
    if v <= 0: return
    hw, hh = 190 * s, 62 * s; dy = 8 * s * press
    d.rounded_rectangle((cx - hw, cy - hh + 12 * s, cx + hw, cy + hh + 12 * s), int(hh), fill=g(0.35 * v))
    d.rounded_rectangle((cx - hw, cy - hh + dy, cx + hw, cy + hh + dy), int(hh), fill=g(v * (1 - 0.6 * locked)))
    f = F(max(8, int(46 * s))); tw = d.textlength("BUY NOW", font=f)
    b2.KO[0].text((cx - tw / 2, cy - 28 * s + dy), "BUY NOW", font=f, fill=g(v))
    if press > 0.5 and locked < 0.5:
        ImageDraw.Draw(soft).ellipse((cx - hw - 40, cy - hh - 40, cx + hw + 40, cy + hh + 40), fill=g(0.3 * v))

def cursor(d, x, y, s, v):
    if v <= 0: return
    pts = [(0, 0), (0, 64), (16, 50), (28, 76), (40, 70), (28, 46), (50, 44)]
    d.polygon([(x + a * s, y + b * s) for a, b in pts], fill=0, outline=g(v), width=max(2, int(4 * s)))

def hourglass(d, soft, cx, cy, s, v, t, k):
    if v <= 0 or k <= 0: return
    e = ease(k); s = s * (0.6 + 0.4 * e); v = v * e
    w = max(2, int(5 * s)); hw, hh = 60 * s, 90 * s
    d.line((cx - hw - 10 * s, cy - hh, cx + hw + 10 * s, cy - hh), fill=g(v), width=w)
    d.line((cx - hw - 10 * s, cy + hh, cx + hw + 10 * s, cy + hh), fill=g(v), width=w)
    d.line([(cx - hw, cy - hh), (cx - 8 * s, cy), (cx - hw, cy + hh)], fill=g(v), width=w)
    d.line([(cx + hw, cy - hh), (cx + 8 * s, cy), (cx + hw, cy + hh)], fill=g(v), width=w)
    p = (t * 0.25) % 1
    top_h = (hh - 14 * s) * (1 - p); bot_h = (hh - 14 * s) * p
    if top_h > 2: d.polygon([(cx - hw * top_h / hh, cy - top_h), (cx + hw * top_h / hh, cy - top_h), (cx, cy - 6 * s)], fill=g(0.7 * v))
    if bot_h > 2: d.polygon([(cx - hw + 6 * s, cy + hh - 4 * s), (cx + hw - 6 * s, cy + hh - 4 * s), (cx, cy + hh - 4 * s - bot_h)], fill=g(0.7 * v))
    d.line((cx, cy, cx, cy + hh - 6 * s), fill=g(0.6 * v), width=max(1, int(2 * s)))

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

def flyaway(d, t, t0, v):
    """coins flying off in all directions with question marks (the mirror line)."""
    if t < t0 or v <= 0: return
    for j in range(8):
        a = j * math.pi / 4 + 0.3; ph = ((t - t0) * 0.9 + j * 0.13) % 1
        r = 120 + 380 * ph; x = 540 + math.cos(a) * r; y = 980 + math.sin(a) * r * 0.75
        if y > GY - 20 or x > 930 or x < 90: continue
        vv = v * (1 - ph)
        d.ellipse((x - 18, y - 18, x + 18, y + 18), outline=g(vv), width=4, fill=0)
        d.text((x - 8, y - 16), "$", font=F(24), fill=g(vv))
    for j, (x, y) in enumerate(((230, 820), (850, 860), (300, 1110), (800, 1120))):
        k = cl((t - t0 - 0.12 * j) / 0.3)
        if k > 0: d.text((x - 16, y - 34 - 8 * math.sin(t * 4 + j)), "?", font=F(int(60 * eback(k, 2))), fill=g(0.8 * v * k))

def cancel_screen(k):
    def scr(d, soft, cx, cy, s, v):
        d.rounded_rectangle((cx - 44 * s, cy - 130 * s, cx + 44 * s, cy - 42 * s), int(16 * s), outline=g(v), width=max(2, int(4 * s)))
        label(d, cx, cy - 22 * s, "UNUSED APP", 0.7 * v, max(8, int(18 * s)), 3)
        label(d, cx, cy + 14 * s, "$12 / MONTH", v, max(8, int(22 * s)), 3)
        e = ease(k); bw, bh = 140 * s, 54 * s
        d.rounded_rectangle((cx - bw / 2, cy + 60 * s, cx + bw / 2, cy + 60 * s + bh), int(bh / 2), outline=g(v), width=max(2, int(4 * s)), fill=g(v * e))
        f = F(max(8, int(22 * s))); txt = "CANCELLED" if e > 0.5 else "CANCEL"; tw = d.textlength(txt, font=f)
        (b2.KO[0] if e > 0.5 else d).text((cx - tw / 2, cy + 72 * s), txt, font=f, fill=g(v))
    return scr

# ---------------- scenes ----------------
def sc_hook(d, soft, t, T0):
    a = 1.0; dots(d)
    counter(d, t)
    spot(soft, 380, 1.0)
    you(d, soft, 380, GY, 1.0, a)
    bucket(d, soft, 720, GY, 0.95, a, t, fill_=0.75)
    chip(d, 540, 730, "KEEP MORE IN 2027", 1.0, 40, filled=True)
    k = cl((t - S(1)) / 0.3)
    if k > 0:
        chip(d, 720, 850, "3 LEAKS", k, 34)
        for j in range(3):
            kk = cl((t - frac(1, 0.3) - 0.12 * j) / 0.25)
            if kk > 0: label(d, 720 - 57 + j * 57, GY + 30, str(j + 1), kk, 26, 2)
    floor_(d); label(d, 380, GY + 22, "YOU", 0.8, 26)

def sc_r1(d, soft, t, T0):
    a = P(t, T0, 0.25); dots(d); counter(d, t, a)
    pk = cl((t - frac(2, 0.2)) / 0.3)
    marks = {}
    for j, k_ in enumerate((1, 5, 7)):
        marks[k_] = cl((t - frac(3, 0.15) - 0.12 * j) / 0.2)
    phone(d, soft, 360, 960, 1.15, a * pk, screen=app_grid(t, marks))
    for j, (x, y, txt) in enumerate(((560, 820, "$12"), (600, 920, "$15"), (560, 1020, "$23"))):
        price_pop(d, x, y, txt, a * cl((t - frac(2, 0.55) - 0.12 * j) / 0.25) * (1 - cl((t - frac(3, 0.2)) / 0.3)))
    if t > S(3): chip(d, 360, 720, "+$50 / MONTH", cl((t - frac(3, 0.6)) / 0.3), 30, filled=True)
    mini_bucket(d, soft, t, a)
    floor_(d)

def sc_r2(d, soft, t, T0):
    a = P(t, T0, 0.25); dots(d); counter(d, t, a)
    k_out = cl((t - S(5)) / 0.3)
    sx = 380 + 600 * ease(k_out) - 80 * (1 - ease(cl((t - T0) / 0.6)))
    scooter(d, sx, GY, 1.0, a * (1 - k_out), t)
    for j, (x, y, txt) in enumerate(((300, 820, "FEE +$5"), (560, 880, "TIP +$4"), (380, 960, "MARKUP +$6"))):
        price_pop(d, x, y, txt, a * cl((t - frac(4, 0.45) - 0.12 * j) / 0.25) * (1 - k_out))
    if k_out > 0:
        pot(d, soft, 380, GY, 1.05, a * k_out, t)
        chip(d, 380, 760, "+$200 / MONTH", cl((t - frac(5, 0.6)) / 0.3), 30, filled=True)
    mini_bucket(d, soft, t, a)
    floor_(d)

def sc_mirror(d, soft, t, T0):
    a = P(t, T0, 0.25); dots(d); counter(d, t, a)
    you(d, soft, 540, GY, 0.95, a); spot(soft, 540, 0.9)
    flyaway(d, t, S(6), a)
    chip(d, 540, 720, "WHERE DID IT GO?", cl((t - frac(6, 0.45)) / 0.3), 34, filled=True)
    floor_(d); label(d, 540, GY + 22, "YOU", 0.8 * a, 26)

def sc_r3(d, soft, t, T0):
    a = P(t, T0, 0.25); dots(d); counter(d, t, a)
    lock_k = cl((t - S(8)) / 0.3)
    # cursor flies toward the button, stops when the hourglass appears
    cp = keyed(t, [(T0 + 0.2, 0), (E(7), 0.85)])
    cx_ = 760 - 300 * cp; cy_ = 1180 - 210 * cp
    press = cl((t - frac(7, 0.75)) / 0.15) * (1 - lock_k)
    buy_button(d, soft, 420, 900, 1.0, a, press=press, locked=lock_k)
    cursor(d, cx_, cy_ + 6 * press, 1.2, a * (1 - lock_k))
    hourglass(d, soft, 720, 1100, 1.0, a, t, lock_k)
    if lock_k > 0:
        chip(d, 420, 1060, "WAIT 48 HOURS", lock_k, 30)
        chip(d, 420, 760, "+$150 / MONTH", cl((t - frac(8, 0.6)) / 0.3), 30, filled=True)
    floor_(d)

def sc_twin(d, soft, t, T0):
    a = P(t, T0, 0.25); dots(d)
    split = cl((t - S(10)) / 0.4)
    # line 9: full bucket, all holes plugged
    k9 = 1 - split
    if k9 > 0:
        counter(d, t, a * k9)
        you(d, soft, 380, GY, 1.0, a * k9)
        bucket(d, soft, 720, GY, 0.95, a * k9, t, fill_=0.25 + 0.6 * cl((t - S(9)) / 1.2), plug=3)
        chip(d, 540, 740, "$400 / MONTH BACK TO YOU", cl((t - frac(9, 0.3)) / 0.3) * k9, 30, filled=True)
    if split > 0:
        v = a * split
        divider(d, v)
        chip(d, 540, 700, "20 YEARS LATER", v, 30, filled=True)
        lv = cl((t - frac(11, 0.3)) / 0.3)
        rv = keyed(t, [(S(12), 0), (frac(12, 0.85), FV20)])
        networth(d, 280, 0, v * (0.4 + 0.6 * lv), [frac(11, 0.3)], y=560, size=60, cap="LEAKY YOU")
        networth(d, 770, rv, v, [frac(12, 0.85)], y=560, size=60, cap="LOCKED-IN YOU")
        you(d, soft, 200, GY, 0.72, v * 0.7, glow=False, shades=False)
        bucket(d, soft, 380, GY, 0.55, v * 0.7, t, fill_=0.03, plug=0, label_txt=None)
        you(d, soft, 660, GY, 0.72, v)
        bucket(d, soft, 840, GY, 0.55, v, t, fill_=0.85, plug=3, label_txt=None)
        stamp(d, 280, 880, "$0", lv, 1.5)
        if t > frac(12, 0.85):
            confetti(d, 770, 820, t - frac(12, 0.85))
            spot(soft, 700, 0.9)
    floor_(d)

def sc_end(d, soft, t, T0):
    a = P(t, T0, 0.25); dots(d); counter(d, t, a)
    k13 = 1 - cl((t - S(14)) / 0.3)
    if k13 > 0:
        phone(d, soft, 540, 980, 1.2, a * k13, screen=cancel_screen(cl((t - frac(13, 0.6)) / 0.2)))
        chip(d, 540, 720, "DO IT TONIGHT", k13, 32, filled=True)
    k14 = cl((t - S(14)) / 0.3)
    if k14 > 0:
        spot(soft, 380, k14)
        you(d, soft, 380, GY, 1.0, a * k14)
        bucket(d, soft, 720, GY, 0.95, a * k14, t, fill_=0.9, plug=3)
        chip(d, 540, 730, "KEEP MORE IN 2027", k14, 40, filled=True)
        label(d, 380, GY + 22, "YOU", 0.8 * k14, 26)
    floor_(d)

SC = {"hook": sc_hook, "r1": sc_r1, "r2": sc_r2, "mirror": sc_mirror, "r3": sc_r3, "twin": sc_twin, "end": sc_end}
PILLS = {"hook": "LOCK IN BEFORE 2027", "r1": "LEAK 1", "r2": "LEAK 2", "mirror": "BE HONEST",
         "r3": "LEAK 3", "twin": "LOCKED IN", "end": "YOUR MOVE"}
keys_ = sorted(STARTS); SCENES = []
for j, k in enumerate(keys_):
    a0 = -0.6 if j == 0 else S(k) - 0.2
    b0 = (S(keys_[j + 1]) - 0.2) if j + 1 < len(keys_) else TOTAL
    SCENES.append((a0, b0, PILLS[STARTS[k]], SC[STARTS[k]]))

SHAKE = [frac(3, 0.85), frac(5, 0.85), frac(7, 0.8), frac(8, 0.85), frac(11, 0.3), frac(12, 0.85), frac(13, 0.6)]
def cam(i, t):
    T0, T1 = SCENES[i][0], SCENES[i][1]
    lt = t - T0; p = cl(lt / (T1 - T0))
    # new for this episode: each scene "drips" in from above with a small bounce, then a slow lateral pan
    drop = -90 * (1 - ebounce(cl(lt / 0.55))) if lt < 0.55 else 0.0
    s = 1.04 + 0.03 * ein(p)
    direction = -1 if i % 2 else 1
    tx = direction * (30 - 60 * ein(p)); ty = drop
    rot = 0.0
    for k in SHAKE:
        dt = t - k
        if 0 <= dt < 0.5:
            amp = 22 * math.exp(-dt * 8)
            tx += amp * math.sin(dt * 70); ty += amp * math.cos(dt * 55); rot += amp * 0.05 * math.sin(dt * 60)
            s *= 1 + 0.045 * math.exp(-dt * 10)
    return s, tx, ty, rot

b2.SCENES = list(SCENES); b2.cam = cam; b2.TD = 0.38
b2.TR_TYPES = ["slide", "zoom", "slide", "whip", "zoom", "slide"]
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
