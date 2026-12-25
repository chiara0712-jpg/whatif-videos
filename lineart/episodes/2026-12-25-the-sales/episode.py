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

# "The Sales": two versions of YOU on 26 December, from age 25.
# Sale-you spends ~$400 on after-Christmas deals, then January is a normal month.
# No-spend-you skips the sales and does a no-spend January: $400 + $600 trimmed = $1,000, invested every January at ~7 %/yr:
#   1000 * ((1.07^10 - 1) / 0.07) = $13,816 after 10 Januaries (age 35)
#   1000 * ((1.07^40 - 1) / 0.07) = $199,635 after 40 Januaries (age 65)
LINES = ["Shopping the sales tomorrow? You're making a two hundred thousand dollar choice.",
 "Two versions of you.",
 "December twenty-sixth. You're twenty-five.", "Sale you spends four hundred on deals.",
 "January? Business as usual.",
 "No-spend you skips the sales.", "Then does a no-spend January.",
 "A thousand dollars. Invested.", "Be honest. Which one are you?",
 "Ten years later.", "Sale you has a closet of deals.", "No-spend you has almost fourteen thousand.",
 "Age sixty-five.", "One month a year.", "Nearly two hundred thousand dollars.",
 "Automate the transfer before the sales start.",
 "So which December twenty-sixth are you having?"]
STARTS = {0: "hook", 2: "dec26", 5: "nospend", 9: "y10", 12: "reveal", 15: "end"}
HL = {"SHOPPING", "TOMORROW?", "MAKING", "JANUARY?", "USUAL.", "YEARS", "AUTOMATE", "HAVING?", "YOU'RE", "SALES", "TOMORROW,", "TWO", "HUNDRED", "THOUSAND", "CHOICE.", "VERSIONS", "YOU.", "PAYCHECK.",
      "TWENTY-SIXTH.", "TWENTY-FIVE.", "SALE", "SPENDS", "FOUR", "DEALS.", "JANUARY", "EVERY", "NO-SPEND", "SKIPS",
      "JANUARY.", "THOUSAND", "INVESTED.", "HONEST.", "WHICH", "YOU?", "TEN", "JANUARIES", "CLOSET", "FOURTEEN",
      "THOUSAND.", "SIXTY-FIVE.", "ONE", "MONTH", "NEARLY", "DOLLARS.", "TRANSFER", "BEFORE", "START.", "TWENTY-SIXTH",
      "YOU", "TOMORROW?"}

if __name__ == "__main__" and sys.argv[1] == "lines":
    json.dump({"lines": LINES, "starts": sorted(STARTS)}, open("lines.json", "w")); sys.exit()

SEG = [tuple(x) for x in json.load(open(os.path.join(EP, "seg.json")))]
TOTAL = round(SEG[-1][1] + 1.6, 2)
b3.SEG = SEG; b3.TOTAL = TOTAL; b3.HL = HL; b3.CAP = b3.mkcap()
S, E = b3.S, b3.E
def frac(i, f): return S(i) + (E(i) - S(i)) * f

AX, BX = 260, 820   # sale-you left, no-spend-you right
def Aval(t):
    return 0
def Bval(t):
    return keyed(t, [(S(5), 0), (frac(5, 0.8), 400), (S(6), 400), (frac(6, 0.9), 1000),
                     (S(11), 1000), (frac(11, 0.85), 13816), (S(14), 13816), (frac(14, 0.75), 199635)])
APK = []
BPK = [frac(5, 0.8), frac(6, 0.9), frac(11, 0.85), frac(14, 0.75)]
def counters(d, t, av=1, bv=1, y=560, size=72, ax=AX, bx=BX):
    networth(d, ax, Aval(t), av, APK, y=y, size=size, cap="SALE YOU")
    networth(d, bx, Bval(t), bv, BPK, y=y, size=size, cap="NO-SPEND YOU")

# --- characters: sale-you wears a pom-pom beanie, no-spend-you wears headphones ---
def saleyou(d, soft, cx, base, s, v, glow=True):
    fig2(d, soft, cx, base, s, v, glow)
    hy = base - 262 * s
    d.chord((cx - 44 * s, hy - 46 * s, cx + 44 * s, hy + 34 * s), 180, 360, fill=0)
    d.chord((cx - 44 * s, hy - 46 * s, cx + 44 * s, hy + 34 * s), 180, 360, outline=g(v), width=max(2, int(5 * s)))
    d.rectangle((cx - 48 * s, hy - 8 * s, cx + 48 * s, hy + 6 * s), outline=g(v), width=max(2, int(4 * s)), fill=0)
    d.ellipse((cx - 14 * s, hy - 72 * s, cx + 14 * s, hy - 44 * s), fill=g(v))
def nospend(d, soft, cx, base, s, v, glow=True):
    fig2(d, soft, cx, base, s, v, glow)
    hy = base - 262 * s
    d.arc((cx - 50 * s, hy - 56 * s, cx + 50 * s, hy + 40 * s), 190, 350, fill=g(v), width=max(2, int(7 * s)))
    for ox in (-1, 1):
        d.rounded_rectangle((cx + ox * 46 * s - 11 * s, hy - 12 * s, cx + ox * 46 * s + 11 * s, hy + 22 * s), int(6 * s), fill=g(v))
        d.rounded_rectangle((cx + ox * 46 * s - 11 * s, hy - 12 * s, cx + ox * 46 * s + 11 * s, hy + 22 * s), int(6 * s), outline=0, width=max(1, int(3 * s)))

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

def names(d, a, av=0.75, bv=0.75, ax=AX, bx=BX):
    label(d, ax, GY + 22, "SALE YOU", av * a, 24); label(d, bx, GY + 22, "NO-SPEND YOU", bv * a, 24)

# ---------------- scenes ----------------
def sc_hook(d, soft, t, T0):
    a = 1.0; dots(d)
    counters(d, t)
    storefront(d, soft, AX, 690, 400, 0.8, t)
    spot(soft, AX, 0.7); spot(soft, BX, 0.7)
    cart(d, AX + 150, GY, 0.8, 0.85, load=1.0)
    saleyou(d, soft, AX - 40, GY, 0.9, a)
    jar(d, soft, BX - 150, GY, 0.7, 0.85, fill_=0.65)
    nospend(d, soft, BX + 50, GY, 0.9, a)
    chip(d, 540, 900, "$200K CHOICE", 1.0, 38, filled=True)
    k = cl((t - S(1)) / 0.3)
    if k > 0:
        chip(d, AX - 40, 1000, "YOU", k, 30); chip(d, BX + 50, 1000, "ALSO YOU", k, 30)
    floor_(d); divider(d, 0.4); names(d, a, ax=AX - 40, bx=BX + 50)

def sc_dec26(d, soft, t, T0):
    a = P(t, T0, 0.25); dots(d); counters(d, t, a, a)
    badge(d, 690, 840, "25", cl((t - T0 - 0.1) / 0.3), 0.85, sub="DEC 26")
    jk = cl((t - S(4)) / 0.3); fo = 1 - 0.85 * jk
    # left: the sale, cart filling, receipt unrolling
    storefront(d, soft, 280, 690, 380, a * 0.8 * fo, t)
    falling_tags(d, t, S(3) - 0.2, a * fo, 60, 480)
    cart(d, 330, GY, 0.75, a * fo, load=cl((t - S(3)) / (E(3) - S(3))) * 1.0)
    saleyou(d, soft, 120, GY, 0.72, a)
    receipt(d, 400, 800, 0.7, a * fo, cl((t - frac(3, 0.3)) / 0.6))
    # line 4: an ordinary January page, nothing crossed out
    jan_grid(d, 300, 960, 0.95, a * jk, plain=True)
    if jk > 0: chip(d, 300, 1110, "NORMAL MONTH", jk, 20)
    # right: no-spend-you waits, dimmed
    nospend(d, soft, BX + 40, GY, 0.72, a * 0.45)
    floor_(d); divider(d, 0.4 * a); names(d, a, 0.75, 0.35, ax=120, bx=BX + 40)

def sc_nospend(d, soft, t, T0):
    a = P(t, T0, 0.25); dots(d); counters(d, t, a, a)
    m = t > S(8) - 0.05   # mirror line: both lit, arrows
    saleyou(d, soft, 150, GY, 0.72, a * (1.0 if m else 0.45))
    # right: skip the sale tag, cross off January, lock the wallet, fill the jar
    nospend(d, soft, 900, GY, 0.72, a)
    tk = cl((t - S(5)) / 0.3)
    tag(d, 700, 760, 0.9, a * tk * (1 - cl((t - E(5)) / 0.3)), "70% OFF", ang=-0.15)
    if tk > 0:
        sk = cl((t - frac(5, 0.45)) / 0.2)
        d.line((630, 720, 630 + 150 * sk, 720 + 80 * sk), fill=g(a * (1 - cl((t - E(5)) / 0.3))), width=8)
    jk = cl((t - S(6)) / 0.3)
    jan_grid(d, 430, 930, 1.05, a * jk * (1 - 0.7 * cl((t - S(8)) / 0.3)), xs=cl((t - S(6)) / (E(6) - S(6) + 0.2)))
    wk = cl((t - frac(6, 0.5)) / 0.3)
    wallet(d, 790, 760, 0.6, a * wk * (1 - cl((t - S(7)) / 0.3))); lock(d, 790, 760, 0.55, a * wk * (1 - cl((t - S(7)) / 0.3)), cl((t - frac(6, 0.7)) / 0.3))
    ik = cl((t - S(7)) / 0.3)
    jar(d, soft, 760, 1240, 0.75, a * ik, fill_=keyed(t, [(S(7), 0.0), (E(7), 0.45)]), txt="INVESTED")
    coin_arc(d, 480, 900, 760, 1060, t, S(7), E(7) + 0.3, a * ik, n=3, h=100)
    chip(d, 760, 830, "$1,000 / YEAR", ik * (1 - cl((t - S(8)) / 0.2)), 24, filled=True)
    if m:
        k = cl((t - S(8)) / 0.3)
        chip(d, 540, 760, "WHICH ONE ARE YOU?", k, 30, filled=True)
        for x, dirn in ((310, -1), (770, 1)):
            yy = 960 + 10 * math.sin(t * 6)
            d.line((x - 50 * dirn * k, yy, x + 50 * dirn * k, yy), fill=g(k), width=6)
            d.polygon([(x + 50 * dirn * k, yy), (x + 30 * dirn * k, yy - 16), (x + 30 * dirn * k, yy + 16)], fill=g(k))
        spot(soft, 150, 0.6 * k); spot(soft, 900, 0.6 * k)
    floor_(d); divider(d, 0.3 * a); names(d, a, 0.75 if m else 0.35, 0.75, ax=150, bx=900)

def sc_y10(d, soft, t, T0):
    a = P(t, T0, 0.25); dots(d); counters(d, t, a, a)
    badge(d, 540, 820, "35", cl((t - T0) / 0.3), 0.85)
    # left: closet of shopping bags with tags still on
    ck = cl((t - S(10)) / 0.35)
    if ck > 0:
        d.rectangle((150, 880, 440, GY), outline=g(0.6 * a * ck), width=4)
        d.line((150, 930, 440, 930), fill=g(0.4 * a * ck), width=3)
        for j, (x, y, sc) in enumerate(((210, GY, 0.55), (300, GY, 0.6), (390, GY, 0.5), (250, GY - 110, 0.45), (350, GY - 110, 0.45), (300, GY - 200, 0.38))):
            shopbag(d, x, y - 4, sc, a * 0.8 * cl((t - S(10) - 0.07 * j) / 0.25), tagtxt=True)
    saleyou(d, soft, 85, GY, 0.6, a)
    # right: curve climbs
    nospend(d, soft, 930, GY, 0.6, a)
    chart(d, soft, 620, 1150, 240, 250, keyed(t, [(T0, 0.25), (S(11), 0.3), (frac(11, 0.85), 0.55)]), a)
    spot(soft, 740, 0.5 * cl((t - S(11)) / 0.3))
    floor_(d); divider(d, 0.5 * a); names(d, a, ax=110, bx=880)

def sc_reveal(d, soft, t, T0):
    a = P(t, T0, 0.25); dots(d)
    bd = t > frac(14, 0.75)
    av = 1 - 0.45 * P(t, frac(14, 0.75), 0.4)
    if bd: spot(soft, BX, 1.3)
    # line 13: one January highlighted out of a row of 12 months
    mk = cl((t - S(13)) / 0.3) * (1 - cl((t - S(14)) / 0.3))
    if mk > 0:
        for j in range(12):
            x = 120 + j * 70; on = j == 0
            d.rounded_rectangle((x, 950, x + 56, 1010), 8, outline=g(a * mk * (1 if on else 0.4)), width=4, fill=g(a * mk) if on else 0)
        label(d, 148, 1024, "JAN", a * mk, 18, 2)
    saleyou(d, soft, AX - 100, GY, 0.85, a * av)
    shopbag(d, AX + 40, GY, 0.6, a * av * 0.7, True); shopbag(d, AX + 130, GY, 0.5, a * av * 0.6, True)
    nospend(d, soft, BX + 60, GY, 0.95, a)
    if bd:
        jar(d, soft, BX - 140, GY, 0.85, a * cl((t - frac(14, 0.75)) / 0.3), fill_=0.95)
        confetti(d, BX, 880, t - frac(14, 0.75))
    networth(d, 300, Aval(t), a * av, APK, y=600, size=66, cap="SALE YOU")
    networth(d, 780, Bval(t), a, BPK, y=600, size=66, cap="NO-SPEND YOU")
    badge(d, 540, 820, "65", a, 0.85)
    floor_(d); divider(d, 0.6 * a); names(d, a, 0.75 * av, 0.75, ax=AX - 100, bx=BX + 60)

def sc_end(d, soft, t, T0):
    a = P(t, T0, 0.25); dots(d)
    # line 15: the advice, a payday arrow straight into the jar
    k1 = cl((t - T0) / 0.4)
    wallet(d, 300, 900, 1.0, a * k1)
    chip(d, 540, 720, "AUTO-TRANSFER FIRST", k1, 32, filled=True)
    jar(d, soft, 780, 1150, 1.2, a * k1, fill_=keyed(t, [(T0, 0.2), (E(15), 0.9)]))
    if k1 > 0:
        p = cl((t - T0 - 0.2) / 0.6)
        d.line((400, 900, 400 + 230 * ease(p), 900 + 40 * ease(p)), fill=g(a * k1), width=8)
        if p > 0.9: d.polygon([(640, 940), (612, 916), (606, 950)], fill=g(a))
    coin_arc(d, 380, 900, 780, 960, t, T0 + 0.4, E(15), a * k1, n=3, h=120)
    # line 16: loop back to tomorrow
    k2 = cl((t - S(16)) / 0.35)
    if k2 > 0:
        storefront(d, soft, 300, 1010, 360, a * k2 * 0.8, t)
        label(d, 300, 1140, "DEC 26", a * k2, 30, 6)
        f = F(max(6, int(120 * eback(cl((t - S(16) - 0.2) / 0.3), 2.2)))); tw = d.textlength("?", font=f)
        d.text((540 - tw / 2, 1180), "?", font=f, fill=g(a * k2))
    floor_(d, 0.4)

SC = {"hook": sc_hook, "dec26": sc_dec26, "nospend": sc_nospend, "y10": sc_y10, "reveal": sc_reveal, "end": sc_end}
PILLS = {"hook": "TWO VERSIONS OF YOU", "dec26": "DEC 26", "nospend": "NO-SPEND JANUARY", "y10": "10 YEARS LATER",
         "reveal": "AGE 65", "end": "YOUR MOVE"}
keys_ = sorted(STARTS); SCENES = []
for j, k in enumerate(keys_):
    a0 = -0.6 if j == 0 else S(k) - 0.2
    b0 = (S(keys_[j + 1]) - 0.2) if j + 1 < len(keys_) else TOTAL
    SCENES.append((a0, b0, PILLS[STARTS[k]], SC[STARTS[k]]))

SHAKE = [S(1), E(3), frac(5, 0.45), frac(6, 0.9), frac(11, 0.85), frac(14, 0.75), S(16)]
def cam(i, t):
    T0, T1 = SCENES[i][0], SCENES[i][1]
    lt = t - T0; p = cl(lt / (T1 - T0))
    # new for this episode: slow push-in with a gentle handheld roll and side drift (no crane, no truck)
    s = (1 + 0.06 * (1 - ease(lt / 0.45))) * (1.03 + 0.06 * ein(p))
    tx = 18 * math.sin(t * 0.9 + i); ty = 8 * math.sin(t * 1.3 + i * 2)
    rot = 0.8 * math.sin(t * 0.7 + i)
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
