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

# "The Keys": Rosa vs Kai, same paycheck at 26, both need a car.
# Rosa: new $42K SUV, ~$716/mo for 6 yrs (~7 % loan), then trades up again and again.
# Kai: used $9K car, cash; invests $600/mo at ~7 %/yr -> $103,851 after 10 yrs, $731,983 after 30 yrs.
LINES = ["Same paycheck. One car, a seven hundred grand gap.",
 "Watch the counters.",
 "Rosa and Kai, both twenty-six.", "Both need a car.",
 "Rosa signs for a new SUV.", "Seven hundred a month.",
 "Kai buys a used one for nine grand cash.", "Invests six hundred a month.",
 "Ten years later.", "Her SUV is worth fourteen grand.", "So she trades up for a new loan.",
 "Kai has a hundred and four thousand.",
 "Age fifty-six.", "Rosa drives SUV number three.", "Kai has seven hundred thirty thousand.",
 "Same paycheck. Different keys."]
STARTS = {0: "hook", 2: "day1", 4: "choice", 8: "y10", 12: "reveal", 15: "end"}
HL = {"SAME", "PAYCHECK.", "SEVEN", "HUNDRED", "THOUSAND", "GAP.", "COUNTERS.", "ROSA", "KAI,", "TWENTY-SIX.",
      "CAR.", "BRAND", "NEW", "SUV.", "MONTH,", "SIX", "YEARS.", "USED", "NINE", "GRAND,", "CASH.", "INVESTS",
      "INSTEAD.", "TEN", "FOURTEEN", "THOUSAND.", "TRADES", "LOAN.", "FOUR", "CASH.", "DRIVES", "HAS", "GRAND", "USED.", "GRAND.", "WORTH", "THREE.", "ROSA:", "KAI:", "MONTH.", "SUV?", "FIFTY-SIX.", "ROSA.", "THIRD",
      "KAI.", "THIRTY", "DIFFERENT", "KEYS.", "KAI'S", "ROSA'S"}

if __name__ == "__main__" and sys.argv[1] == "lines":
    json.dump({"lines": LINES, "starts": sorted(STARTS)}, open("lines.json", "w")); sys.exit()

SEG = [tuple(x) for x in json.load(open(os.path.join(EP, "seg.json")))]
TOTAL = round(SEG[-1][1] + 1.6, 2)
b3.SEG = SEG; b3.TOTAL = TOTAL; b3.HL = HL; b3.CAP = b3.mkcap()
S, E = b3.S, b3.E
def frac(i, f): return S(i) + (E(i) - S(i)) * f

RX, KX = 260, 820   # Rosa left, Kai right
def Rval(t):
    if t < S(2) - 0.2: return None
    return keyed(t, [(S(4), 0), (frac(4, 0.8), 42000), (S(9), 42000), (frac(9, 0.85), 14000),
                     (S(13), 14000), (frac(13, 0.7), 17000)])
def Kval(t):
    if t < S(2) - 0.2: return None
    return keyed(t, [(S(7), 0), (E(7), 7436), (S(11), 7436), (frac(11, 0.85), 103851),
                     (S(14), 103851), (frac(14, 0.75), 731983)])
RPK = [frac(4, 0.8), frac(9, 0.85)]
KPK = [E(7), frac(11, 0.85), frac(14, 0.75)]
def counters(d, t, rv=1, kv=1, y=560, size=72, rx=RX, kx=KX):
    networth(d, rx, Rval(t), rv, RPK, y=y, size=size, cap="ROSA'S CAR")
    networth(d, kx, Kval(t), kv, KPK, y=y, size=size, cap="KAI INVESTED")

# --- characters: Rosa has a high bun, Kai wears a cap ---
def rosa(d, soft, cx, base, s, v, glow=True):
    fig2(d, soft, cx, base, s, v, glow)
    hy = base - 262 * s
    d.ellipse((cx - 22 * s, hy - 74 * s, cx + 22 * s, hy - 32 * s), fill=g(v))
    d.line((cx - 26 * s, hy - 36 * s, cx + 26 * s, hy - 36 * s), fill=0, width=max(2, int(5 * s)))
def kai(d, soft, cx, base, s, v, glow=True):
    fig2(d, soft, cx, base, s, v, glow)
    hy = base - 262 * s
    d.chord((cx - 42 * s, hy - 50 * s, cx + 42 * s, hy + 14 * s), 180, 360, fill=g(v))
    d.line((cx - 8 * s, hy - 14 * s, cx + 74 * s, hy - 10 * s), fill=g(v), width=max(2, int(9 * s)))
    d.line((cx - 44 * s, hy - 16 * s, cx + 40 * s, hy - 16 * s), fill=0, width=max(2, int(4 * s)))

# --- props ---
def suv(d, soft, cx, base, s, v, worn=0.0, tag=None):
    """tall boxy SUV facing right."""
    if v <= 0: return
    w = max(2, int(5 * s))
    body = [(-230, -30), (-232, -150), (-180, -160), (-140, -240), (110, -240), (170, -160), (228, -140), (232, -30)]
    pts = [(cx + x * s, base + y * s) for x, y in body]
    d.line(pts + [pts[0]], fill=g(v), width=w, joint="curve")
    for x0, x1 in ((-125, -15), (5, 100)):
        d.polygon([(cx + x0 * s, base - 225 * s), (cx + x1 * s, base - 225 * s), (cx + (x1 + 40) * s, base - 165 * s), (cx + (x0 - 30) * s, base - 165 * s)],
                  outline=g(0.75 * v), width=max(2, int(4 * s)))
    d.line((cx - 200 * s, base - 255 * s, cx + 80 * s, base - 255 * s), fill=g(0.7 * v), width=max(2, int(4 * s)))  # roof rails
    for wx in (-140, 150):
        d.ellipse((cx + (wx - 46) * s, base - 72 * s, cx + (wx + 46) * s, base + 20 * s), outline=g(v), width=max(2, int(7 * s)), fill=0)
        d.ellipse((cx + (wx - 16) * s, base - 42 * s, cx + (wx + 16) * s, base - 10 * s), fill=g(v))
    d.rectangle((cx + 200 * s, base - 125 * s, cx + 226 * s, base - 108 * s), fill=g(v))  # headlight
    if worn > 0:  # scratches, dent, rust dots
        k = ease(worn)
        d.line((cx - 60 * s, base - 120 * s, cx - 60 * s + 120 * s * k, base - 98 * s), fill=g(0.6 * v), width=max(1, int(3 * s)))
        d.arc((cx + 40 * s, base - 150 * s, cx + 120 * s, base - 70 * s), 200, 200 + 120 * k, fill=g(0.6 * v), width=max(1, int(3 * s)))
        for j in range(int(8 * k)):
            x = cx + (-200 + j * 50) * s; y = base - (40 + (j * 37) % 50) * s
            d.ellipse((x - 4 * s, y - 4 * s, x + 4 * s, y + 4 * s), fill=g(0.5 * v))
    if tag: price_tag(d, cx - 60 * s, base - 320 * s, tag, v, s)
    ImageDraw.Draw(soft).ellipse((cx - 260 * s, base - 30 * s, cx + 260 * s, base + 30 * s), fill=g(0.18 * v))

def hatch(d, soft, cx, base, s, v, tag=None):
    """small rounded hatchback facing left."""
    if v <= 0: return
    w = max(2, int(5 * s))
    body = [(170, -28), (172, -110), (120, -190), (-40, -192), (-110, -120), (-168, -100), (-172, -28)]
    pts = [(cx + x * s, base + y * s) for x, y in body]
    d.line(pts + [pts[0]], fill=g(v), width=w, joint="curve")
    d.polygon([(cx - 30 * s, base - 178 * s), (cx + 105 * s, base - 178 * s), (cx + 140 * s, base - 120 * s), (cx - 85 * s, base - 120 * s)],
              outline=g(0.75 * v), width=max(2, int(4 * s)))
    for wx in (-100, 105):
        d.ellipse((cx + (wx - 36) * s, base - 60 * s, cx + (wx + 36) * s, base + 12 * s), outline=g(v), width=max(2, int(6 * s)), fill=0)
        d.ellipse((cx + (wx - 11) * s, base - 35 * s, cx + (wx + 11) * s, base - 13 * s), fill=g(v))
    if tag: price_tag(d, cx + 40 * s, base - 280 * s, tag, v, s)
    ImageDraw.Draw(soft).ellipse((cx - 200 * s, base - 26 * s, cx + 200 * s, base + 26 * s), fill=g(0.15 * v))

def price_tag(d, cx, cy, txt, v, s=1.0):
    f = F(max(8, int(34 * s))); tw = d.textlength(txt, font=f)
    w = tw + 50 * s; h = 58 * s
    d.polygon([(cx - w / 2, cy - h / 2), (cx + w / 2 - 20 * s, cy - h / 2), (cx + w / 2, cy), (cx + w / 2 - 20 * s, cy + h / 2), (cx - w / 2, cy + h / 2)],
              outline=g(v), width=max(2, int(4 * s)), fill=0)
    d.ellipse((cx + w / 2 - 34 * s, cy - 6 * s, cx + w / 2 - 22 * s, cy + 6 * s), outline=g(v), width=2)
    d.text((cx - w / 2 + 16 * s, cy - 20 * s), txt, font=f, fill=g(v))

def stamp(d, cx, cy, txt, k, s=1.0):
    if k <= 0: return
    sc = 1.8 - 0.8 * ease(k); f = F(max(8, int(40 * s * sc))); tw = d.textlength(txt, font=f)
    d.rounded_rectangle((cx - tw / 2 - 18 * sc, cy - 32 * s * sc, cx + tw / 2 + 18 * sc, cy + 32 * s * sc), int(8 * sc), outline=g(k), width=max(2, int(6 * sc)))
    d.text((cx - tw / 2, cy - 22 * s * sc), txt, font=f, fill=g(k))

def chart(d, soft, x0, base, w, h, p, v, label_txt="INDEX FUND"):
    """axes + compounding curve drawn up to p (0..1)."""
    if v <= 0: return
    d.line((x0, base - h, x0, base), fill=g(0.7 * v), width=4)
    d.line((x0, base, x0 + w, base), fill=g(0.7 * v), width=4)
    label(d, x0 + w / 2, base - h - 34, label_txt, 0.75 * v, 20, 4)
    n = max(2, int(60 * cl(p)))
    pts = []
    for i in range(n + 1):
        u = i / 60
        pts.append((x0 + w * u, base - h * ((math.exp(2.1 * u) - 1) / (math.exp(2.1) - 1))))
    if p > 0.02:
        d.line(pts, fill=g(v), width=6, joint="curve")
        x, y = pts[-1]
        d.ellipse((x - 11, y - 11, x + 11, y + 11), fill=g(v))
        ImageDraw.Draw(soft).ellipse((x - 60, y - 60, x + 60, y + 60), fill=g(0.35 * v))

def keys(d, cx, cy, s, v, ang=0.0, tagtxt=None):
    """key ring + key, swinging by ang (radians)."""
    if v <= 0: return
    r = 34 * s
    d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=g(v), width=max(2, int(6 * s)))
    ca, sa = math.cos(ang + math.pi / 2), math.sin(ang + math.pi / 2)
    def P2(a, b): return (cx + ca * a - sa * b, cy + sa * a + ca * b)
    d.line([P2(r, 0), P2(r + 150 * s, 0)], fill=g(v), width=max(2, int(14 * s)))
    for j in range(3):
        a = r + 90 * s + j * 22 * s
        d.line([P2(a, 0), P2(a, 22 * s)], fill=g(v), width=max(2, int(8 * s)))
    d.ellipse((P2(r + 10 * s, 0)[0] - 30 * s, P2(r + 10 * s, 0)[1] - 30 * s, P2(r + 10 * s, 0)[0] + 30 * s, P2(r + 10 * s, 0)[1] + 30 * s), outline=g(v), width=max(2, int(6 * s)), fill=0)
    if tagtxt:
        tx, ty = P2(-r - 70 * s, 0)
        f = F(max(8, int(30 * s))); tw = d.textlength(tagtxt, font=f)
        d.line((cx, cy - r, tx, ty), fill=g(0.6 * v), width=3)
        d.rounded_rectangle((tx - tw / 2 - 18 * s, ty - 26 * s, tx + tw / 2 + 18 * s, ty + 26 * s), int(10 * s), outline=g(v), width=4, fill=0)
        d.text((tx - tw / 2, ty - 18 * s), tagtxt, font=f, fill=g(v))

def coin_arc(d, x0, y0, x1, y1, t, t0, t1, v, n=4, h=160):
    if t < t0 or t > t1: return
    for j in range(n):
        ph = ((t - t0) * 1.4 + j / n) % 1
        x = x0 + (x1 - x0) * ph; y = y0 + (y1 - y0) * ph - h * math.sin(ph * math.pi)
        d.ellipse((x - 17, y - 17, x + 17, y + 17), outline=g(v), width=4, fill=0)
        d.text((x - 8, y - 16), "$", font=F(24), fill=g(v))

def badge(d, cx, cy, txt, v, s=1.0, sub="AGE"):
    if v <= 0: return
    r = 74 * s
    d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=g(v), width=4, fill=0)
    d.ellipse((cx - r + 10 * s, cy - r + 10 * s, cx + r - 10 * s, cy + r - 10 * s), outline=g(0.4 * v), width=2)
    label(d, cx, cy - 48 * s, sub, 0.7 * v, max(8, int(16 * s)), 4)
    f = F(max(6, int(58 * s))); tw = d.textlength(txt, font=f)
    d.text((cx - tw / 2, cy - 24 * s), txt, font=f, fill=g(v))

def pennants(d, t, v):
    d.line((60, 330 + 380, 1020, 330 + 380), fill=g(0.4 * v), width=2)
    for j in range(12):
        x = 90 + j * 80; sw = 6 * math.sin(t * 3 + j)
        d.polygon([(x, 710), (x + 40, 710), (x + 20 + sw, 760)], outline=g(0.55 * v), width=2)

def confetti(d, cx, cy, kk):
    for j in range(30):
        ang = j * 2.3; spd = 230 + (j * 43) % 210
        x = cx + math.cos(ang) * spd * kk; y = cy + math.sin(ang) * spd * kk * 0.5 + 420 * kk * kk
        if 0 < kk < 1.4:
            r = 6 + (j % 3) * 2
            d.line((x - r, y, x + r, y), fill=g(0.9 * (1 - kk / 1.4)), width=4)

def names(d, a, rv=0.75, kv=0.75, rx=RX, kx=KX):
    label(d, rx, GY + 22, "ROSA", rv * a, 24); label(d, kx, GY + 22, "KAI", kv * a, 24)

# ---------------- scenes ----------------
def sc_hook(d, soft, t, T0):
    a = 1.0; dots(d)
    counters(d, t)
    spot(soft, RX, 0.8); spot(soft, KX, 0.8)
    suv(d, soft, RX + 10, GY - 60, 0.62, 0.55)
    hatch(d, soft, KX, GY - 60, 0.62, 0.55)
    rosa(d, soft, RX - 40, GY, 0.9, a); kai(d, soft, KX + 40, GY, 0.9, a)
    chip(d, 540, 800, "$730K GAP", 1.0, 40, filled=True)
    k = cl((t - S(1)) / 0.3)
    if k > 0:
        f = F(int(120 * eback(k, 2.2))); tw = d.textlength("?", font=f)
        d.text((540 - tw / 2, 900), "?", font=f, fill=g(k))
    floor_(d); divider(d, 0.5); names(d, a, rx=RX - 40, kx=KX + 40)

def sc_day1(d, soft, t, T0):
    a = P(t, T0, 0.25); dots(d); counters(d, t, a, a)
    pennants(d, t, a)
    badge(d, 540, 870, "26", cl((t - T0 - 0.1) / 0.3), 0.9)
    rosa(d, soft, RX, GY, 0.85, a); kai(d, soft, KX, GY, 0.85, a)
    k = cl((t - S(3)) / 0.4)
    if k > 0:
        for x, ph in ((RX + 120, 0), (KX - 120, 1.3)):
            keys(d, x, 960 + (1 - ebounce(k)) * -160, 0.6, k * a, ang=0.5 * math.sin(t * 4 + ph) * (1 - 0.5 * k))
    floor_(d); names(d, a)

def sc_choice(d, soft, t, T0):
    a = P(t, T0, 0.25); dots(d); counters(d, t, a, a)
    # left: Rosa + new SUV, price tag, monthly payments flying away
    sk = cl((t - T0) / 0.5)
    suv(d, soft, 330 - (1 - ease(sk)) * 600, GY, 0.55, a * sk, tag="$42,000")
    rosa(d, soft, 115, GY, 0.68, a)
    chip(d, 290, 760, "$716/MO x 6 YRS", cl((t - S(5)) / 0.3), 24)
    coin_arc(d, 140, 1020, -40, 760, t, S(5), E(5) + 0.4, a, n=3, h=120)
    # right: Kai + used hatchback, PAID stamp, then invests into a growing chart
    hk = cl((t - S(6)) / 0.4)
    hatch(d, soft, 700 + (1 - ease(hk)) * 500, GY, 0.55, a * hk, tag="$9,000")
    kai(d, soft, 915, GY, 0.68, a)
    stamp(d, 700, 1130, "PAID", cl((t - frac(6, 0.6)) / 0.3), 0.8)
    ck = cl((t - S(7)) / 0.3)
    chart(d, soft, 620, 1010, 290, 170, keyed(t, [(S(7), 0.0), (E(7), 0.25)]), a * ck)
    coin_arc(d, 915, 1040, 760, 950, t, S(7), E(7) + 0.3, a * ck, n=3, h=110)
    chip(d, 790, 760, "$600/MO INVESTED", cl((t - frac(7, 0.3)) / 0.3), 22, filled=True)
    divider(d, 0.4 * a)
    floor_(d); label(d, 115, GY + 22, "ROSA", 0.75 * a, 24); label(d, 915, GY + 22, "KAI", 0.75 * a, 24)

def sc_y10(d, soft, t, T0):
    a = P(t, T0, 0.25); dots(d); counters(d, t, a, a)
    badge(d, 540, 820, "36", cl((t - T0) / 0.3), 0.85)
    # left: SUV ages, value falls, then a new one slides in on a new loan
    nk = cl((t - S(10)) / 0.45)
    wear = cl((t - S(9)) / 0.9)
    suv(d, soft, 330 - 620 * ease(nk), GY, 0.55, a * (1 - nk), worn=wear)
    if nk > 0:
        suv(d, soft, 330 + (1 - ease(nk)) * 420, GY, 0.55, a * nk)
        stamp(d, 330, 1080, "NEW LOAN", cl((t - frac(10, 0.55)) / 0.3), 0.7)
    rosa(d, soft, 110, GY, 0.62, a)
    # right: Kai's curve keeps climbing
    kai(d, soft, 950, GY, 0.62, a)
    chart(d, soft, 650, 1150, 260, 250, keyed(t, [(T0, 0.25), (S(11), 0.35), (frac(11, 0.85), 0.62)]), a)
    spot(soft, 760, 0.5 * cl((t - S(11)) / 0.3))
    floor_(d); divider(d, 0.5 * a); names(d, a, rx=110, kx=950)

def sc_reveal(d, soft, t, T0):
    a = P(t, T0, 0.25); dots(d)
    rd = t > frac(13, 0.3); kd = t > frac(14, 0.75)
    rv = 1 - 0.45 * P(t, frac(14, 0.75), 0.4)
    if rd and not kd: spot(soft, RX, 0.8)
    if kd: spot(soft, KX, 1.3)
    suv(d, soft, RX + 20, GY - 40, 0.5, 0.6 * a * rv, tag="SUV #3" if rd else None)
    rosa(d, soft, RX - 120, GY, 0.85, a * rv)
    kai(d, soft, KX + 40, GY, 0.95, a)
    keys(d, KX - 110, 1010, 0.5, a * cl((t - frac(14, 0.75)) / 0.3), ang=0.4 * math.sin(t * 3))
    networth(d, 300, Rval(t), a * rv, RPK, y=600, size=66, cap="ROSA'S CAR")
    networth(d, 780, Kval(t), a, KPK, y=600, size=66, cap="KAI INVESTED")
    badge(d, 540, 860, "56", a, 0.95)
    if kd: confetti(d, KX, 880, t - frac(14, 0.75))
    floor_(d); divider(d, a); names(d, a, 0.75 * rv, 0.75, rx=RX - 120, kx=KX + 40)

def sc_end(d, soft, t, T0):
    a = P(t, T0, 0.25); dots(d)
    k1 = cl((t - T0) / 0.4); k2 = cl((t - frac(15, 0.45)) / 0.4)
    keys(d, 290, 800, 1.45, a * k1, ang=0.35 * math.sin(t * 3.2), tagtxt="$716/MO")
    keys(d, 790, 800, 1.45, a * k2, ang=0.35 * math.sin(t * 3.2 + 1.5), tagtxt="$730K")
    ImageDraw.Draw(soft).ellipse((560, 640, 1000, 1100), fill=g(0.2 * a * k2))
    divider(d, 0.4 * a)
    floor_(d, 0.4); label(d, 300, GY + 22, "ROSA", 0.75 * a, 24); label(d, 780, GY + 22, "KAI", 0.75 * a * k2, 24)

SC = {"hook": sc_hook, "day1": sc_day1, "choice": sc_choice, "y10": sc_y10, "reveal": sc_reveal, "end": sc_end}
PILLS = {"hook": "SAME PAYCHECK", "day1": "AGE 26", "choice": "THE DEALERSHIP", "y10": "10 YEARS LATER",
         "reveal": "AGE 56", "end": "DIFFERENT KEYS"}
keys_ = sorted(STARTS); SCENES = []
for j, k in enumerate(keys_):
    a0 = -0.6 if j == 0 else S(k) - 0.2
    b0 = (S(keys_[j + 1]) - 0.2) if j + 1 < len(keys_) else TOTAL
    SCENES.append((a0, b0, PILLS[STARTS[k]], SC[STARTS[k]]))

SHAKE = [S(1), frac(4, 0.8), frac(6, 0.6), frac(9, 0.85), frac(10, 0.55), frac(11, 0.85), frac(14, 0.75)]
def cam(i, t):
    T0, T1 = SCENES[i][0], SCENES[i][1]
    lt = t - T0; p = cl(lt / (T1 - T0))
    # new for this episode: diagonal dolly (corner to corner, alternating) with a slow Dutch-tilt swing
    dirn = 1 if i % 2 == 0 else -1
    s = (1 + 0.08 * (1 - ease(lt / 0.45))) * (1.05 + 0.025 * ein(p))
    tx = dirn * (-22 + 44 * ein(p)); ty = -16 + 32 * ein(p); rot = dirn * (-0.7 + 1.4 * ein(p))
    for k in SHAKE:
        dt = t - k
        if 0 <= dt < 0.5:
            amp = 20 * math.exp(-dt * 8)
            tx += amp * math.sin(dt * 70); ty += amp * math.cos(dt * 55); rot += amp * 0.05 * math.sin(dt * 60)
            s *= 1 + 0.04 * math.exp(-dt * 10)
    return s, tx, ty, rot

b2.SCENES = list(SCENES); b2.cam = cam; b2.TD = 0.42
b2.TR_TYPES = ["whip", "zoom", "slide", "whip", "zoom"]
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
