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

# "Three Rules": advice for the viewer, one character (YOU), one counter (YOUR MONEY).
# Rule 1: pay yourself first, 10 % of $3,000/mo = $300/mo.
# Rule 2: no interest on wants: a $1,000 phone on a ~24 % APR card paid over 2 years costs ~$1,270 ("can cost you thirteen hundred").
# Rule 3: $300/mo at ~7 %/yr (monthly): 10 yrs = $51,925; 30 yrs = $365,991.
LINES = ["Want more money than everyone you know? Steal these three rules.",
 "One. Pay yourself first.",
 "Payday hits, ten percent goes to you. Before rent.",
 "On three thousand a month, that's three hundred. Yours.",
 "Two. Never pay interest on stuff you want.",
 "A thousand dollar phone on a card can cost you thirteen hundred.",
 "Be honest. Who gets more of your money than you?",
 "Three. Let your money work while you sleep.",
 "Three hundred a month at seven percent.",
 "Ten years? Fifty-two thousand.",
 "Thirty years? Three hundred sixty-six thousand.",
 "Nobody gets that but you.",
 "Tonight, set an auto-transfer for payday.",
 "Then you'll have more than everyone you know."]
STARTS = {0: "hook", 1: "r1", 4: "r2", 6: "mirror", 7: "r3", 11: "end"}
HL = {"YEARS?", "AUTO-TRANSFER", "WANT.", "WHO", "LET", "RULES.", "THAT", "RENT.", "MORE", "MONEY", "EVERYONE", "KNOW?", "THREE", "RULES.", "STEAL", "ONE.", "YOURSELF", "FIRST.", "PAYDAY", "TEN",
      "PERCENT", "YOU.", "RENT.", "ANYTHING.", "THOUSAND", "HUNDRED.", "YOURS.", "TWO.", "NEVER", "INTEREST", "WANT.",
      "PHONE", "CREDIT", "CARD", "THIRTEEN", "HONEST.", "YOUR", "SOMEONE", "ELSE'S", "POCKET?", "THREE.", "WORK", "SLEEP.",
      "SEVEN", "PERCENT.", "YEARS.", "FIFTY-TWO", "THOUSAND.", "THIRTY", "SIXTY-SIX", "NOBODY", "YOU.", "TONIGHT,",
      "AUTOMATIC", "TRANSFER", "PAYDAY.", "YOU'LL", "KNOW."}

if __name__ == "__main__" and sys.argv[1] == "lines":
    json.dump({"lines": LINES, "starts": sorted(STARTS)}, open("lines.json", "w")); sys.exit()

SEG = [tuple(x) for x in json.load(open(os.path.join(EP, "seg.json")))]
TOTAL = round(SEG[-1][1] + 1.6, 2)
b3.SEG = SEG; b3.TOTAL = TOTAL; b3.HL = HL; b3.CAP = b3.mkcap()
S, E = b3.S, b3.E
def frac(i, f): return S(i) + (E(i) - S(i)) * f


def Mval(t):
    return keyed(t, [(frac(3, 0.3), 0), (frac(3, 0.8), 300), (frac(9, 0.2), 300), (frac(9, 0.8), 51925),
                     (S(10), 51925), (frac(10, 0.8), 365991)])
MPK = [frac(3, 0.8), frac(9, 0.8), frac(10, 0.8)]
def counter(d, t, v=1, y=540, size=84):
    networth(d, 540, Mval(t), v, MPK, y=y, size=size, cap="YOUR MONEY")

# --- character: YOU wears a backwards cap; other people are grey and smaller ---
def you(d, soft, cx, base, s, v, glow=True, crown=0.0):
    fig2(d, soft, cx, base, s, v, glow)
    hy = base - 262 * s
    d.chord((cx - 42 * s, hy - 44 * s, cx + 42 * s, hy + 24 * s), 180, 360, fill=0)
    d.chord((cx - 42 * s, hy - 44 * s, cx + 42 * s, hy + 24 * s), 180, 360, outline=g(v), width=max(2, int(5 * s)))
    d.rounded_rectangle((cx - 78 * s, hy - 14 * s, cx - 30 * s, hy - 2 * s), int(5 * s), fill=g(v))   # brim backwards
    if crown > 0:
        k = ease(crown); cy = hy - 70 * s - 30 * s * (1 - k)
        pts = [(cx - 40 * s, cy + 26 * s), (cx - 40 * s, cy - 10 * s), (cx - 20 * s, cy + 8 * s), (cx, cy - 22 * s),
               (cx + 20 * s, cy + 8 * s), (cx + 40 * s, cy - 10 * s), (cx + 40 * s, cy + 26 * s)]
        d.polygon(pts, outline=g(v * k), width=max(2, int(5 * s)), fill=0)
        ImageDraw.Draw(soft).ellipse((cx - 70 * s, cy - 50 * s, cx + 70 * s, cy + 50 * s), fill=g(0.3 * v * k))
def other(d, soft, cx, base, s, v):
    fig2(d, soft, cx, base, s, 0.32 * v, glow=False)
def crowd(d, soft, v, t, xs=(90, 220, 860, 990), s=0.55):
    for j, x in enumerate(xs):
        other(d, soft, x, GY + 4 * math.sin(t * 2 + j), s, v)

# --- props ---
def storefront(d, soft, cx, top, w, v, t):
    """awning with scallops and a blinking SALE sign."""
    if v <= 0: return
    x0, x1 = cx - w / 2, cx + w / 2
    d.rectangle((x0, top, x1, top + 70), outline=g(v), width=4, fill=0)
    n = 8
    for j in range(n):
        xa = x0 + j * w / n
        d.arc((xa, top + 40, xa + w / n, top + 100), 0, 180, fill=g(v), width=4)
        if j % 2 == 0: d.line((xa + w / n / 2, top, xa + w / n / 2, top + 70), fill=g(0.5 * v), width=3)
    blink = 0.65 + 0.35 * (math.sin(t * 7) > 0)
    label(d, cx, top + 18, "SALE", v * blink, 34, 12)
    if blink > 0.9: ImageDraw.Draw(soft).rectangle((cx - 110, top - 10, cx + 110, top + 80), fill=g(0.25 * v))

def tag(d, cx, cy, s, v, txt="70% OFF", ang=0.0):
    if v <= 0: return
    hw, hh = 70 * s, 34 * s; ca, sa = math.cos(ang), math.sin(ang)
    pts = [(-hw, -hh), (hw - 22 * s, -hh), (hw, 0), (hw - 22 * s, hh), (-hw, hh)]
    pts = [(cx + x * ca - y * sa, cy + x * sa + y * ca) for x, y in pts]
    d.polygon(pts, outline=g(v), width=max(2, int(4 * s)), fill=0)
    hx, hy = cx + (hw - 26 * s) * ca, cy + (hw - 26 * s) * sa
    d.ellipse((hx - 5 * s, hy - 5 * s, hx + 5 * s, hy + 5 * s), outline=g(v), width=2)
    f = F(max(8, int(22 * s))); tw = d.textlength(txt, font=f)
    d.text((cx - 10 * s - tw / 2, cy - 14 * s), txt, font=f, fill=g(v))

def cart(d, cx, base, s, v, load=0.0):
    if v <= 0: return
    w = max(2, int(5 * s))
    d.line([(cx - 120 * s, base - 190 * s), (cx - 90 * s, base - 190 * s), (cx - 60 * s, base - 50 * s), (cx + 90 * s, base - 50 * s), (cx + 110 * s, base - 150 * s), (cx - 78 * s, base - 150 * s)], fill=g(v), width=w, joint="curve")
    for x in (-40, 0, 40, 80): d.line((cx + x * s, base - 150 * s, cx + (x - 6) * s, base - 50 * s), fill=g(0.5 * v), width=max(1, int(3 * s)))
    for x in (-40, 70): d.ellipse((cx + x * s - 14 * s, base - 30 * s, cx + x * s + 14 * s, base - 2 * s), outline=g(v), width=w, fill=0)
    for j in range(int(4 * cl(load) + 0.001)):   # boxes piling up
        bx = cx - 50 * s + (j % 3) * 50 * s; by = base - 150 * s - (j // 3) * 46 * s
        d.rectangle((bx, by - 46 * s, bx + 44 * s, by), outline=g(v), width=max(2, int(4 * s)), fill=0)

def receipt(d, cx, top, s, v, p, total="-$400"):
    """unrolling receipt, p 0..1."""
    if v <= 0 or p <= 0: return
    h = 40 * s + 300 * s * ease(p); hw = 70 * s
    pts = [(cx - hw, top), (cx + hw, top), (cx + hw, top + h)]
    for j in range(8):
        pts.append((cx + hw - (j + 0.5) * hw / 4, top + h + (10 * s if j % 2 == 0 else 0)))
    pts.append((cx - hw, top + h))
    d.polygon(pts, outline=g(v), width=max(2, int(4 * s)), fill=0)
    for j in range(int(cl(p) * 7)):
        y = top + 24 * s + j * 36 * s
        d.line((cx - hw + 16 * s, y, cx + hw * 0.3, y), fill=g(0.5 * v), width=max(1, int(3 * s)))
        d.line((cx + hw * 0.5, y, cx + hw - 16 * s, y), fill=g(0.5 * v), width=max(1, int(3 * s)))
    if p > 0.8:
        f = F(max(8, int(30 * s))); tw = d.textlength(total, font=f)
        d.text((cx - tw / 2, top + h - 44 * s), total, font=f, fill=g(v))

def jan_grid(d, cx, cy, s, v, xs=0.0, plain=False):
    """January calendar, 7x5 grid; xs 0..1 = share of days crossed out."""
    if v <= 0: return
    cw = 36 * s; hw = 3.5 * cw; top = cy - 2.5 * cw - 40 * s
    d.rounded_rectangle((cx - hw - 12 * s, top - 8 * s, cx + hw + 12 * s, cy + 2.5 * cw + 12 * s), int(10 * s), outline=g(v), width=max(2, int(4 * s)), fill=0)
    d.rectangle((cx - hw - 12 * s, top - 8 * s, cx + hw + 12 * s, top + 34 * s), fill=g(v))
    f = F(max(8, int(26 * s))); tw = d.textlength("JAN", font=f)
    b2.KO[0].text((cx - tw / 2, top - 2 * s), "JAN", font=f, fill=g(v))
    n = int(31 * cl(xs))
    for k in range(31):
        r, c = divmod(k, 7); x = cx - hw + c * cw; y = cy - 2.5 * cw + r * cw
        d.rectangle((x + 3 * s, y + 3 * s, x + cw - 3 * s, y + cw - 3 * s), outline=g(0.45 * v), width=max(1, int(2 * s)))
        if k < n and not plain:
            d.line((x + 8 * s, y + 8 * s, x + cw - 8 * s, y + cw - 8 * s), fill=g(v), width=max(2, int(4 * s)))
            d.line((x + cw - 8 * s, y + 8 * s, x + 8 * s, y + cw - 8 * s), fill=g(v), width=max(2, int(4 * s)))

def jar(d, soft, cx, base, s, v, fill_=0.0, txt=None):
    if v <= 0: return
    w = max(2, int(5 * s)); hw, h = 80 * s, 200 * s
    d.rounded_rectangle((cx - hw, base - h, cx + hw, base), int(30 * s), outline=g(v), width=w, fill=0)
    d.rectangle((cx - hw * 0.7, base - h - 26 * s, cx + hw * 0.7, base - h + 4 * s), outline=g(v), width=w, fill=0)
    fh = (h - 20 * s) * cl(fill_)
    if fh > 4:
        d.rounded_rectangle((cx - hw + 12 * s, base - 10 * s - fh, cx + hw - 12 * s, base - 10 * s), int(20 * s), fill=g(0.75 * v))
        ImageDraw.Draw(soft).ellipse((cx - 140 * s, base - 40 * s - fh, cx + 140 * s, base + 30 * s), fill=g(0.25 * v))
    if txt:
        label(d, cx, base - h - 70 * s, txt, v, max(8, int(26 * s)), 4)

def shopbag(d, cx, base, s, v, tagtxt=None):
    if v <= 0: return
    w = max(2, int(4 * s))
    d.polygon([(cx - 50 * s, base - 130 * s), (cx + 50 * s, base - 130 * s), (cx + 58 * s, base), (cx - 58 * s, base)], outline=g(v), width=w, fill=0)
    d.arc((cx - 26 * s, base - 176 * s, cx + 26 * s, base - 96 * s), 180, 360, fill=g(v), width=w)
    if tagtxt: d.line((cx + 30 * s, base - 120 * s, cx + 46 * s, base - 70 * s), fill=g(0.6 * v), width=2)

def lock(d, cx, cy, s, v, k=1.0):
    if v <= 0: return
    w = max(2, int(5 * s))
    lift = 30 * s * (1 - ease(k))
    d.arc((cx - 34 * s, cy - 86 * s - lift, cx + 34 * s, cy - 10 * s - lift), 180, 360, fill=g(v), width=w)
    d.line((cx - 34 * s, cy - 48 * s - lift, cx - 34 * s, cy - 20 * s), fill=g(v), width=w)
    d.line((cx + 34 * s, cy - 48 * s - lift, cx + 34 * s, cy - 20 * s - lift), fill=g(v), width=w)
    d.rounded_rectangle((cx - 52 * s, cy - 24 * s, cx + 52 * s, cy + 52 * s), int(10 * s), fill=g(v))
    d.ellipse((cx - 8 * s, cy + 4 * s, cx + 8 * s, cy + 20 * s), fill=0)

def wallet(d, cx, cy, s, v):
    if v <= 0: return
    w = max(2, int(5 * s))
    d.rounded_rectangle((cx - 90 * s, cy - 56 * s, cx + 90 * s, cy + 56 * s), int(14 * s), outline=g(v), width=w, fill=0)
    d.rounded_rectangle((cx + 30 * s, cy - 22 * s, cx + 100 * s, cy + 22 * s), int(10 * s), outline=g(v), width=w, fill=0)

def chart(d, soft, x0, base, w, h, p, v, label_txt="INDEX FUND"):
    if v <= 0: return
    d.line((x0, base - h, x0, base), fill=g(0.7 * v), width=4)
    d.line((x0, base, x0 + w, base), fill=g(0.7 * v), width=4)
    if label_txt: label(d, x0 + w / 2, base - h - 34, label_txt, 0.75 * v, 20, 4)
    n = max(2, int(60 * cl(p))); pts = []
    for i in range(n + 1):
        u = i / 60
        pts.append((x0 + w * u, base - h * ((math.exp(2.4 * u) - 1) / (math.exp(2.4) - 1))))
    if p > 0.02:
        d.line(pts, fill=g(v), width=6, joint="curve")
        x, y = pts[-1]
        d.ellipse((x - 11, y - 11, x + 11, y + 11), fill=g(v))
        ImageDraw.Draw(soft).ellipse((x - 60, y - 60, x + 60, y + 60), fill=g(0.35 * v))

def stamp(d, cx, cy, txt, k, s=1.0):
    if k <= 0: return
    sc = 1.8 - 0.8 * ease(k); f = F(max(8, int(40 * s * sc))); tw = d.textlength(txt, font=f)
    d.rounded_rectangle((cx - tw / 2 - 18 * sc, cy - 32 * s * sc, cx + tw / 2 + 18 * sc, cy + 32 * s * sc), int(8 * sc), outline=g(k), width=max(2, int(6 * sc)))
    d.text((cx - tw / 2, cy - 22 * s * sc), txt, font=f, fill=g(k))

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

def falling_tags(d, t, t0, v, x0=60, x1=500):
    if t < t0 or v <= 0: return
    for j in range(6):
        x = x0 + (j * 97) % (x1 - x0); y = 700 + ((t - t0) * (160 + j * 25) + j * 90) % 560
        tag(d, x, y, 0.45, 0.55 * v, ("50% OFF", "70% OFF", "-30%")[j % 3], ang=0.4 * math.sin(t * 2 + j))

def confetti(d, cx, cy, kk):
    for j in range(30):
        ang = j * 2.3; spd = 230 + (j * 43) % 210
        x = cx + math.cos(ang) * spd * kk; y = cy + math.sin(ang) * spd * kk * 0.5 + 420 * kk * kk
        if 0 < kk < 1.4:
            r = 6 + (j % 3) * 2
            d.line((x - r, y, x + r, y), fill=g(0.9 * (1 - kk / 1.4)), width=4)


def paycheck(d, cx, cy, s, v, amt="$3,000"):
    if v <= 0: return
    w = max(2, int(5 * s)); hw, hh = 170 * s, 70 * s
    d.rounded_rectangle((cx - hw, cy - hh, cx + hw, cy + hh), int(10 * s), outline=g(v), width=w, fill=0)
    label(d, cx - 60 * s, cy - 46 * s, "PAYDAY", 0.7 * v, max(8, int(20 * s)), 5)
    f = F(max(8, int(52 * s))); tw = d.textlength(amt, font=f)
    d.text((cx - tw / 2, cy - 14 * s), amt, font=f, fill=g(v))
    d.line((cx + 70 * s, cy - 40 * s, cx + 140 * s, cy - 40 * s), fill=g(0.5 * v), width=max(1, int(3 * s)))

def box(d, cx, cy, txt, v, w=170, h=80):
    if v <= 0: return
    d.rounded_rectangle((cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), 12, outline=g(v), width=4, fill=0)
    label(d, cx, cy - 12, txt, v, 22, 3)

def arrow(d, x0, y0, x1, y1, v, k=1.0, wdt=6):
    if v <= 0 or k <= 0: return
    x1 = x0 + (x1 - x0) * ease(k); y1 = y0 + (y1 - y0) * ease(k)
    d.line((x0, y0, x1, y1), fill=g(v), width=wdt)
    a = math.atan2(y1 - y0, x1 - x0)
    d.polygon([(x1, y1), (x1 - 24 * math.cos(a - 0.45), y1 - 24 * math.sin(a - 0.45)), (x1 - 24 * math.cos(a + 0.45), y1 - 24 * math.sin(a + 0.45))], fill=g(v))

def phone(d, soft, cx, cy, s, v, screen=None, t=0.0):
    if v <= 0: return
    w = max(2, int(6 * s)); hw, hh = 95 * s, 180 * s
    d.rounded_rectangle((cx - hw, cy - hh, cx + hw, cy + hh), int(28 * s), outline=g(v), width=w, fill=0)
    d.rounded_rectangle((cx - 26 * s, cy - hh + 14 * s, cx + 26 * s, cy - hh + 26 * s), int(6 * s), fill=g(v))
    if screen: screen(d, soft, cx, cy, s, v)

def card(d, cx, cy, s, v):
    if v <= 0: return
    w = max(2, int(5 * s)); hw, hh = 120 * s, 76 * s
    d.rounded_rectangle((cx - hw, cy - hh, cx + hw, cy + hh), int(14 * s), outline=g(v), width=w, fill=0)
    d.rectangle((cx - hw, cy - 40 * s, cx + hw, cy - 18 * s), fill=g(0.8 * v))
    d.rounded_rectangle((cx - 90 * s, cy + 6 * s, cx - 50 * s, cy + 34 * s), int(5 * s), outline=g(v), width=max(2, int(3 * s)))
    label(d, cx + 30 * s, cy + 30 * s, "CREDIT", 0.7 * v, max(8, int(18 * s)), 3)

def big_x(d, cx, cy, r, k):
    if k <= 0: return
    e = ease(k)
    d.line((cx - r * e, cy - r * e, cx + r * e, cy + r * e), fill=g(k), width=14)
    d.line((cx + r * e, cy - r * e, cx - r * e, cy + r * e), fill=g(k), width=14)

def bed(d, soft, cx, base, s, v, t):
    if v <= 0: return
    w = max(2, int(5 * s))
    d.rectangle((cx - 200 * s, base - 90 * s, cx + 200 * s, base - 30 * s), outline=g(v), width=w, fill=0)
    d.line((cx - 200 * s, base - 160 * s, cx - 200 * s, base), fill=g(v), width=w)
    d.line((cx + 200 * s, base - 110 * s, cx + 200 * s, base), fill=g(v), width=w)
    d.rounded_rectangle((cx - 190 * s, base - 125 * s, cx - 100 * s, base - 90 * s), int(14 * s), outline=g(v), width=w, fill=0)
    d.ellipse((cx - 150 * s, base - 165 * s, cx - 80 * s, base - 95 * s), fill=g(v))   # sleeping head
    d.chord((cx - 100 * s, base - 150 * s, cx + 190 * s, base - 50 * s), 180, 360, fill=g(0.85 * v))   # blanket
    for j in range(3):
        ph = (t * 0.8 + j / 3) % 1
        x = cx - 60 * s + 60 * s * ph + j * 10; y = base - 200 * s - 120 * s * ph
        f = F(max(8, int((26 + 12 * j) * s))); d.text((x, y), "z", font=f, fill=g(v * (1 - ph)))

def moon(d, cx, cy, r, v):
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=g(v))
    d.ellipse((cx - r + r * 0.55, cy - r - r * 0.25, cx + r + r * 0.55, cy + r - r * 0.25), fill=0)

def toggle_screen(k):
    def scr(d, soft, cx, cy, s, v):
        label(d, cx, cy - 120 * s, "AUTO", 0.8 * v, max(8, int(22 * s)), 4)
        label(d, cx, cy - 88 * s, "TRANSFER", 0.8 * v, max(8, int(22 * s)), 4)
        e = ease(k); tw, th = 120 * s, 60 * s
        d.rounded_rectangle((cx - tw / 2, cy - th / 2, cx + tw / 2, cy + th / 2), int(th / 2), outline=g(v), width=max(2, int(4 * s)), fill=g(v * e))
        kx = cx - tw / 2 + th / 2 + (tw - th) * e
        d.ellipse((kx - th / 2 + 8 * s, cy - th / 2 + 8 * s, kx + th / 2 - 8 * s, cy + th / 2 - 8 * s), fill=0 if e > 0.5 else g(v))
        label(d, cx, cy + 60 * s, "ON" if e > 0.5 else "OFF", v, max(8, int(26 * s)), 4)
        label(d, cx, cy + 110 * s, "PAYDAY", 0.6 * v, max(8, int(18 * s)), 3)
    return scr

# ---------------- scenes ----------------
def sc_hook(d, soft, t, T0):
    a = 1.0; dots(d)
    counter(d, t)
    crowd(d, soft, a, t)
    spot(soft, 540, 1.0)
    you(d, soft, 540, GY, 1.05, a, crown=cl((t - 0.3) / 0.4))
    chip(d, 540, 720, "3 RULES", 1.0, 52, filled=True)
    k = cl((t - frac(0, 0.75)) / 0.25)
    chip(d, 540, 815, "STEAL THEM", k, 30)
    floor_(d); label(d, 540, GY + 22, "YOU", 0.8, 26)

def sc_r1(d, soft, t, T0):
    a = P(t, T0, 0.25); dots(d); counter(d, t, a)
    pk = cl((t - S(2)) / 0.3)
    paycheck(d, 540, 810, 0.85, a * pk)
    ak = cl((t - frac(2, 0.35)) / 0.35)
    arrow(d, 440, 880, 260, 1000, a, ak)            # 10 % to you
    arrow(d, 640, 880, 800, 935, 0.5 * a, cl((t - frac(2, 0.65)) / 0.35), 4)
    if ak > 0: chip(d, 320, 915, "10% TO YOU", ak, 22, filled=True)
    box(d, 830, 980, "RENT", 0.5 * a * cl((t - frac(2, 0.65)) / 0.3)); box(d, 830, 1080, "BILLS", 0.5 * a * cl((t - frac(2, 0.8)) / 0.3))
    jar(d, soft, 260, 1240, 0.75, a * cl((t - frac(2, 0.4)) / 0.3), fill_=keyed(t, [(frac(2, 0.5), 0), (E(3), 0.5)]), txt="YOU")
    you(d, soft, 470, GY, 0.75, a)
    if t > S(3): chip(d, 540, 690, "$300 / MONTH = YOURS", cl((t - frac(3, 0.6)) / 0.3), 26)
    coin_arc(d, 440, 880, 260, 1050, t, frac(2, 0.5), E(3) + 0.3, a, n=3, h=80)
    floor_(d); label(d, 470, GY + 22, "YOU", 0.8 * a, 26)

def sc_r2(d, soft, t, T0):
    a = P(t, T0, 0.25); dots(d); counter(d, t, a)
    phone(d, soft, 380, 900, 0.95, a * cl((t - frac(4, 0.4)) / 0.3))
    price = keyed(t, [(frac(5, 0.45), 1000), (frac(5, 0.85), 1300)])
    tk = cl((t - S(5)) / 0.3)
    if tk > 0:
        tag(d, 380, 1150, 1.3, a * tk, "${:,}".format(int(round(price, -1))))
    ck = cl((t - frac(5, 0.3)) / 0.3)
    card(d, 760, 880, 0.9, a * ck)
    stamp(d, 770, 1040, "+$300 INTEREST", cl((t - frac(5, 0.85)) / 0.3), 0.7)
    big_x(d, 760, 880, 130, cl((t - E(5) + 0.15) / 0.25))
    you(d, soft, 540, GY, 0.6, a * 0.8)
    floor_(d)

def sc_mirror(d, soft, t, T0):
    a = P(t, T0, 0.25); dots(d); counter(d, t, a)
    you(d, soft, 540, GY, 0.9, a); spot(soft, 540, 0.9)
    for j, (x, y, txt) in enumerate(((210, 820, "LANDLORD"), (540, 760, "BANK"), (870, 820, "STORES"))):
        k = cl((t - S(6) - 0.15 * j) / 0.3)
        box(d, x if x < 860 else 830, y, txt, a * k, w=200)
        coin_arc(d, 540, 1000, x if x < 860 else 830, y + 40, t, S(6) + 0.15 * j, TOTAL, a * k, n=2, h=60)
    chip(d, 540, 930, "WHO GETS YOUR MONEY?", cl((t - frac(6, 0.5)) / 0.3), 28, filled=True)
    floor_(d); label(d, 540, GY + 22, "YOU", 0.8 * a, 26)

def sc_r3(d, soft, t, T0):
    a = P(t, T0, 0.25); dots(d); counter(d, t, a)
    moon(d, 840, 760, 46, 0.8 * a)
    bed(d, soft, 300, GY, 0.95, a, t)
    p = keyed(t, [(S(8), 0.05), (E(8), 0.15), (frac(9, 0.8), 0.45), (frac(10, 0.8), 1.0)])
    chart(d, soft, 600, 1180, 300, 330, p, a * cl((t - frac(7, 0.4)) / 0.3), "YOUR MONEY, ~7%/YR")
    for txt, i in (("10 YRS", 9), ("30 YRS", 10)):
        k = cl((t - S(i)) / 0.3) * (1 - (cl((t - S(10)) / 0.3) if i == 9 else 0))
        chip(d, 450, 720, txt, k, 28, filled=True)
    if t > S(8): chip(d, 300, 880, "$300 / MONTH", cl((t - S(8)) / 0.3) * (1 - cl((t - S(9)) / 0.3)), 24)
    if t > frac(10, 0.8): confetti(d, 760, 850, t - frac(10, 0.8))
    floor_(d)

def sc_end(d, soft, t, T0):
    a = P(t, T0, 0.25); dots(d); counter(d, t, a)
    # line 11: only you
    k11 = 1 - cl((t - S(12)) / 0.3)
    if k11 > 0:
        spot(soft, 540, 1.2 * k11)
        you(d, soft, 540, GY, 1.0, a * k11, crown=1.0)
        chip(d, 540, 760, "ONLY YOU", cl((t - T0) / 0.3) * k11, 40, filled=True)
    # line 12: the advice, toggle switches on
    k12 = cl((t - S(12)) / 0.3) * (1 - cl((t - S(13)) / 0.3))
    if k12 > 0:
        phone(d, soft, 540, 960, 1.15, a * k12, screen=toggle_screen(cl((t - frac(12, 0.55)) / 0.25)))
        chip(d, 540, 720, "DO IT TONIGHT", k12, 32, filled=True)
    # line 13: back to the crowd, YOU on top
    k13 = cl((t - S(13)) / 0.3)
    if k13 > 0:
        crowd(d, soft, a * k13, t)
        spot(soft, 540, k13)
        you(d, soft, 540, GY, 1.05, a * k13, crown=cl((t - S(13) - 0.2) / 0.4))
        label(d, 540, GY + 22, "YOU", 0.8 * k13, 26)
    floor_(d)

SC = {"hook": sc_hook, "r1": sc_r1, "r2": sc_r2, "mirror": sc_mirror, "r3": sc_r3, "end": sc_end}
PILLS = {"hook": "STEAL THESE 3 RULES", "r1": "RULE 1", "r2": "RULE 2", "mirror": "BE HONEST",
         "r3": "RULE 3", "end": "YOUR MOVE"}
keys_ = sorted(STARTS); SCENES = []
for j, k in enumerate(keys_):
    a0 = -0.6 if j == 0 else S(k) - 0.2
    b0 = (S(keys_[j + 1]) - 0.2) if j + 1 < len(keys_) else TOTAL
    SCENES.append((a0, b0, PILLS[STARTS[k]], SC[STARTS[k]]))

SHAKE = [frac(0, 0.75), frac(2, 0.35), frac(3, 0.8), frac(5, 0.85), E(5) - 0.15, frac(9, 0.8), frac(10, 0.8), frac(12, 0.55)]
def cam(i, t):
    T0, T1 = SCENES[i][0], SCENES[i][1]
    lt = t - T0; p = cl(lt / (T1 - T0))
    # new for this episode: punchy zoom-in on every scene start, then a slow orbit-like sway
    s = (1 + 0.12 * (1 - ease(lt / 0.35))) * (1.02 + 0.05 * ein(p))
    tx = 24 * math.sin(p * math.pi * 1.0 + i) ; ty = -10 * ein(p)
    rot = 1.2 * math.sin(p * math.pi + i * 1.3)
    for k in SHAKE:
        dt = t - k
        if 0 <= dt < 0.5:
            amp = 22 * math.exp(-dt * 8)
            tx += amp * math.sin(dt * 70); ty += amp * math.cos(dt * 55); rot += amp * 0.05 * math.sin(dt * 60)
            s *= 1 + 0.045 * math.exp(-dt * 10)
    return s, tx, ty, rot

b2.SCENES = list(SCENES); b2.cam = cam; b2.TD = 0.38
b2.TR_TYPES = ["zoom", "whip", "slide", "zoom", "whip"]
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
