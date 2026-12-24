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

# "The Bonus": Elif vs Marco, same $3,000 December bonus every year from age 25.
# Elif spends all of it every year (gifts, a trip, a new phone).
# Marco keeps $500 for gifts and invests $2,500 each December at ~7 %/yr:
#   2500 * ((1.07^10 - 1) / 0.07) = $34,541 after 10 bonuses (age 35); after 30 bonuses (age 55) = $236,152.
LINES = ["Same Christmas bonus. A quarter million dollar gap.",
 "Watch the counters.",
 "Elif and Marco, both twenty-five.", "Both get a three thousand dollar bonus.",
 "Elif spends all of it.", "Gifts, a trip, a new phone.",
 "Marco keeps five hundred for gifts.", "And invests the other twenty-five hundred.",
 "Every December. Same choice.",
 "Ten years later.", "Elif's bonus is gone by January.", "Marco has thirty-four thousand.",
 "Age fifty-five.", "Elif has a closet of old gifts.", "Marco has two hundred thirty-six thousand.",
 "Same bonus. Different December."]
STARTS = {0: "hook", 2: "day1", 4: "choice", 9: "y10", 12: "reveal", 15: "end"}
HL = {"SAME", "CHRISTMAS", "BONUS.", "QUARTER", "MILLION", "GAP.", "COUNTERS.", "ELIF", "MARCO,", "TWENTY-FIVE.",
      "THREE", "THOUSAND", "SPENDS", "ALL", "GIFTS,", "TRIP,", "PHONE.", "KEEPS", "FIVE", "HUNDRED", "INVESTS",
      "TWENTY-FIVE", "HUNDRED.", "EVERY", "DECEMBER.", "CHOICE.", "TEN", "GONE", "JANUARY.", "THIRTY-FOUR",
      "THOUSAND.", "FIFTY-FIVE.", "CLOSET", "OLD", "GIFTS.", "TWO", "THIRTY-SIX", "DIFFERENT", "BONUS", "ELIF'S"}

if __name__ == "__main__" and sys.argv[1] == "lines":
    json.dump({"lines": LINES, "starts": sorted(STARTS)}, open("lines.json", "w")); sys.exit()

SEG = [tuple(x) for x in json.load(open(os.path.join(EP, "seg.json")))]
TOTAL = round(SEG[-1][1] + 1.6, 2)
b3.SEG = SEG; b3.TOTAL = TOTAL; b3.HL = HL; b3.CAP = b3.mkcap()
S, E = b3.S, b3.E
def frac(i, f): return S(i) + (E(i) - S(i)) * f

AX, BX = 260, 820   # Elif left, Marco right
def Aval(t):
    if t < S(2) - 0.2: return None
    return keyed(t, [(frac(3, 0.6), 0), (E(3), 3000), (S(4), 3000), (frac(5, 0.9), 0),
                     (S(10), 0), (frac(10, 0.3), 3000), (frac(10, 0.9), 0)])
def Bval(t):
    if t < S(2) - 0.2: return None
    return keyed(t, [(frac(3, 0.6), 0), (E(3), 3000), (S(6), 3000), (frac(6, 0.8), 2500),
                     (S(11), 2500), (frac(11, 0.85), 34541), (S(14), 34541), (frac(14, 0.75), 236152)])
APK = [E(3), frac(10, 0.3)]
BPK = [E(3), frac(11, 0.85), frac(14, 0.75)]
def counters(d, t, av=1, bv=1, y=560, size=72, ax=AX, bx=BX):
    networth(d, ax, Aval(t), av, APK, y=y, size=size, cap="ELIF SAVED")
    networth(d, bx, Bval(t), bv, BPK, y=y, size=size, cap="MARCO INVESTED")

# --- characters: Elif has a long side braid, Marco wears round glasses and a scarf ---
def elif_(d, soft, cx, base, s, v, glow=True):
    fig2(d, soft, cx, base, s, v, glow)
    hy = base - 262 * s
    d.chord((cx - 42 * s, hy - 44 * s, cx + 42 * s, hy + 30 * s), 180, 360, fill=g(v))   # hair cap
    for j in range(6):   # braid over the right shoulder, drawn as outlined links
        y = hy + 20 * s + j * 30 * s; x = cx + 46 * s + j * 3 * s
        d.ellipse((x - 15 * s, y - 17 * s, x + 15 * s, y + 17 * s), fill=0, outline=g(v), width=max(2, int(5 * s)))
    d.line((cx + 61 * s, hy + 200 * s, cx + 61 * s, hy + 225 * s), fill=g(v), width=max(2, int(5 * s)))
def marco(d, soft, cx, base, s, v, glow=True):
    fig2(d, soft, cx, base, s, v, glow)
    hy = base - 262 * s
    for ox in (-15, 15):   # glasses cut into the head
        d.ellipse((cx + (ox - 12) * s, hy - 10 * s, cx + (ox + 12) * s, hy + 14 * s), outline=0, width=max(2, int(4 * s)))
    d.line((cx - 3 * s, hy + 2 * s, cx + 3 * s, hy + 2 * s), fill=0, width=max(2, int(3 * s)))
    d.line((cx - 60 * s, base - 200 * s, cx + 60 * s, base - 200 * s), fill=0, width=max(2, int(8 * s)))   # scarf band
    d.line([(cx - 30 * s, base - 196 * s), (cx - 92 * s, base - 120 * s), (cx - 70 * s, base - 108 * s)], fill=g(v), width=max(2, int(7 * s)))
    for j in range(3):
        d.line((cx - 92 * s + j * 9 * s, base - 116 * s, cx - 100 * s + j * 9 * s, base - 92 * s), fill=g(v), width=max(1, int(3 * s)))

# --- props ---
def gift(d, soft, cx, base, s, v, lid=0.0, dusty=False):
    """box with ribbon + bow; lid lifts with lid in 0..1."""
    if v <= 0: return
    w = max(2, int(5 * s)); hw = 70 * s; h = 110 * s
    d.rectangle((cx - hw, base - h, cx + hw, base), outline=g(v), width=w, fill=0)
    d.line((cx, base - h, cx, base), fill=g(0.8 * v), width=w)
    ly = base - h - 140 * s * ease(lid); la = -14 * ease(lid)
    d.rectangle((cx - hw - 10 * s, ly - 26 * s, cx + hw + 10 * s, ly), outline=g(v), width=w, fill=0)
    d.line((cx, ly - 26 * s, cx, ly), fill=g(0.8 * v), width=w)
    d.ellipse((cx - 44 * s, ly - 60 * s, cx - 2 * s, ly - 26 * s), outline=g(v), width=w)
    d.ellipse((cx + 2 * s, ly - 60 * s, cx + 44 * s, ly - 26 * s), outline=g(v), width=w)
    if dusty:
        for j in range(7):
            x = cx - hw + (j * 23 % 140) * s; y = base - (12 + j * 13 % 90) * s
            d.line((x, y, x + 10 * s, y + 2 * s), fill=g(0.45 * v), width=max(1, int(2 * s)))
    ImageDraw.Draw(soft).ellipse((cx - 90 * s, base - 16 * s, cx + 90 * s, base + 16 * s), fill=g(0.15 * v))

def envelope(d, cx, cy, s, v, amt="$3,000", opened=0.0):
    if v <= 0: return
    w = max(2, int(5 * s)); hw, hh = 110 * s, 70 * s
    d.rectangle((cx - hw, cy - hh, cx + hw, cy + hh), outline=g(v), width=w, fill=0)
    if opened <= 0:
        d.line([(cx - hw, cy - hh), (cx, cy + 6 * s), (cx + hw, cy - hh)], fill=g(0.8 * v), width=w)
    else:
        d.line([(cx - hw, cy - hh), (cx, cy - hh - 70 * s * ease(opened)), (cx + hw, cy - hh)], fill=g(0.8 * v), width=w)
    label(d, cx, cy + 14 * s, "BONUS", 0.7 * v, max(8, int(18 * s)), 5)
    f = F(max(8, int(34 * s))); tw = d.textlength(amt, font=f)
    d.text((cx - tw / 2, cy + 30 * s), amt, font=f, fill=g(v))

def bag(d, cx, base, s, v):
    if v <= 0: return
    w = max(2, int(5 * s))
    d.polygon([(cx - 55 * s, base - 150 * s), (cx + 55 * s, base - 150 * s), (cx + 66 * s, base), (cx - 66 * s, base)], outline=g(v), width=w, fill=0)
    d.arc((cx - 30 * s, base - 200 * s, cx + 30 * s, base - 110 * s), 180, 360, fill=g(v), width=w)

def lights(d, soft, t, v, y=700):
    """sagging string of party lights across the top, twinkling."""
    pts = [(60 + i * 24, y + 46 * math.sin(math.pi * ((i * 24) % 480) / 480)) for i in range(41)]
    d.line(pts, fill=g(0.4 * v), width=2)
    for j in range(0, 41, 3):
        x, yy = pts[j]; tw = 0.5 + 0.5 * math.sin(t * 5 + j * 1.7)
        d.ellipse((x - 8, yy + 4, x + 8, yy + 24), outline=g(v), width=3, fill=g(0.9 * v * tw))
        if tw > 0.7: ImageDraw.Draw(soft).ellipse((x - 26, yy - 12, x + 26, yy + 40), fill=g(0.35 * v * tw))

def tree(d, soft, cx, base, s, v, t):
    if v <= 0: return
    w = max(2, int(5 * s))
    for j, (y0, hw) in enumerate(((-380, 90), (-280, 130), (-170, 170))):
        d.polygon([(cx, base + (y0 - 30) * s), (cx + hw * s, base + (y0 + 130) * s), (cx - hw * s, base + (y0 + 130) * s)], outline=g(v), width=w)
    d.rectangle((cx - 22 * s, base - 40 * s, cx + 22 * s, base), outline=g(v), width=w)
    r = 22 * s; sy = base - 425 * s
    star = [(cx + (r if k % 2 == 0 else r * 0.45) * math.cos(-math.pi / 2 + k * math.pi / 5),
             sy + (r if k % 2 == 0 else r * 0.45) * math.sin(-math.pi / 2 + k * math.pi / 5)) for k in range(10)]
    d.polygon(star, fill=g(v))
    ImageDraw.Draw(soft).ellipse((cx - 50 * s, sy - 50 * s, cx + 50 * s, sy + 50 * s), fill=g(0.4 * v))
    for j in range(9):
        x = cx + ((j * 53) % 200 - 100) * s * (0.4 + (j % 3) * 0.3); y = base - (80 + (j * 97) % 300) * s
        tw = 0.5 + 0.5 * math.sin(t * 4 + j)
        d.ellipse((x - 6 * s, y - 6 * s, x + 6 * s, y + 6 * s), fill=g(v * tw))

def calendar(d, cx, cy, s, v, year, flip=0.0):
    if v <= 0: return
    w = max(2, int(4 * s)); hw, hh = 90 * s, 100 * s
    d.rounded_rectangle((cx - hw, cy - hh, cx + hw, cy + hh), int(10 * s), outline=g(v), width=w, fill=0)
    d.rectangle((cx - hw, cy - hh, cx + hw, cy - hh + 50 * s), fill=g(v))
    b2.KO[0].text((cx - d.textlength("DEC", font=F(max(8, int(32 * s)))) / 2, cy - hh + 6 * s), "DEC", font=F(max(8, int(32 * s))), fill=g(v))
    f = F(max(8, int(52 * s))); txt = str(year); tw = d.textlength(txt, font=f)
    d.text((cx - tw / 2, cy - 22 * s), txt, font=f, fill=g(v))
    if flip > 0:   # page peeling up
        k = ease(flip); yy = cy + hh - 2 * hh * k
        d.line((cx - hw + 6 * s, yy, cx + hw - 6 * s, yy), fill=g(0.6 * v), width=3)

def chart(d, soft, x0, base, w, h, p, v, label_txt="INDEX FUND"):
    if v <= 0: return
    d.line((x0, base - h, x0, base), fill=g(0.7 * v), width=4)
    d.line((x0, base, x0 + w, base), fill=g(0.7 * v), width=4)
    label(d, x0 + w / 2, base - h - 34, label_txt, 0.75 * v, 20, 4)
    n = max(2, int(60 * cl(p))); pts = []
    for i in range(n + 1):
        u = i / 60
        pts.append((x0 + w * u, base - h * ((math.exp(2.1 * u) - 1) / (math.exp(2.1) - 1))))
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

def snow(d, t, v):
    for j in range(26):
        x = (j * 157 + 40 * math.sin(t * 0.8 + j)) % 1000 + 40
        y = 260 + ((t * (40 + j % 5 * 12) + j * 233) % 1300)
        r = 3 + j % 3
        d.ellipse((x - r, y - r, x + r, y + r), fill=g(0.35 * v))

def confetti(d, cx, cy, kk):
    for j in range(30):
        ang = j * 2.3; spd = 230 + (j * 43) % 210
        x = cx + math.cos(ang) * spd * kk; y = cy + math.sin(ang) * spd * kk * 0.5 + 420 * kk * kk
        if 0 < kk < 1.4:
            r = 6 + (j % 3) * 2
            d.line((x - r, y, x + r, y), fill=g(0.9 * (1 - kk / 1.4)), width=4)

def names(d, a, av=0.75, bv=0.75, ax=AX, bx=BX):
    label(d, ax, GY + 22, "ELIF", av * a, 24); label(d, bx, GY + 22, "MARCO", bv * a, 24)

# ---------------- scenes ----------------
def sc_hook(d, soft, t, T0):
    a = 1.0; dots(d); snow(d, t, 1)
    counters(d, t)
    tree(d, soft, 540, GY, 0.85, 0.35, t)
    spot(soft, AX, 0.8); spot(soft, BX, 0.8)
    gift(d, soft, AX + 120, GY, 0.7, 0.8); gift(d, soft, AX + 150, GY - 105, 0.45, 0.7)
    bag(d, AX - 150, GY, 0.7, 0.7)
    elif_(d, soft, AX - 20, GY, 0.9, a); marco(d, soft, BX + 40, GY, 0.9, a)
    chip(d, 540, 800, "$236K GAP", 1.0, 40, filled=True)
    k = cl((t - S(1)) / 0.3)
    if k > 0:
        f = F(int(120 * eback(k, 2.2))); tw = d.textlength("?", font=f)
        d.text((540 - tw / 2, 880), "?", font=f, fill=g(k))
    floor_(d); divider(d, 0.4); names(d, a, ax=AX - 20, bx=BX + 40)

def sc_day1(d, soft, t, T0):
    a = P(t, T0, 0.25); dots(d); counters(d, t, a, a)
    lights(d, soft, t, a)
    badge(d, 540, 880, "25", cl((t - T0 - 0.1) / 0.3), 0.9)
    elif_(d, soft, AX, GY, 0.85, a); marco(d, soft, BX, GY, 0.85, a)
    k = cl((t - S(3)) / 0.45)
    if k > 0:
        for x, ph in ((AX + 10, 0), (BX - 10, 0.9)):
            y = 1000 - (1 - ebounce(k)) * 380 + 8 * math.sin(t * 3 + ph)
            envelope(d, x, y - 60, 0.75, k * a)
    floor_(d); names(d, a)

def sc_choice(d, soft, t, T0):
    a = P(t, T0, 0.25); dots(d); counters(d, t, a, a)
    # left: Elif spends it all, envelope empties, gifts pile up
    elif_(d, soft, 110, GY, 0.68, a)
    envelope(d, 300, 800 + 30, 0.6, a * (1 - cl((t - frac(5, 0.9)) / 0.3)), opened=cl((t - S(4)) / 0.3))
    coin_arc(d, 300, 830, 380, 1180, t, S(4), E(5) + 0.3, a, n=3, h=90)
    gift(d, soft, 300, GY, 0.6, a * cl((t - frac(4, 0.4)) / 0.3))
    for txt, f0, x, y in (("GIFTS", 0.05, 230, 960), ("TRIP", 0.4, 370, 960), ("NEW PHONE", 0.75, 300, 1045)):
        k = cl((t - frac(5, f0)) / 0.25)
        chip(d, x, y, txt, k * (1 - 0.6 * cl((t - E(5)) / 0.4)), 20)
    bag(d, 420, GY, 0.55, a * cl((t - frac(5, 0.4)) / 0.3))
    # right: Marco keeps $500 for one gift, invests the rest
    marco(d, soft, 960, GY, 0.68, a)
    envelope(d, 760, 830, 0.6, a * (1 - cl((t - E(7)) / 0.3)), opened=cl((t - S(6)) / 0.3))
    gk = cl((t - frac(6, 0.5)) / 0.3)
    gift(d, soft, 640, GY, 0.45, a * gk)
    if gk > 0: label(d, 640, GY - 150, "$500", a * gk, 22, 3)
    ck = cl((t - S(7)) / 0.3)
    chart(d, soft, 700, 1180, 200, 150, keyed(t, [(S(7), 0.0), (E(7), 0.25), (E(8), 0.45)]), a * ck)
    coin_arc(d, 760, 900, 760, 1110, t, S(7), E(7) + 0.3, a * ck, n=3, h=60)
    chip(d, 800, 960, "$2,500 INVESTED", cl((t - frac(7, 0.3)) / 0.3), 22, filled=True)
    # line 8: the calendar flips through Decembers
    ck8 = cl((t - S(8)) / 0.3)
    if ck8 > 0:
        yr = 2027 + int(cl((t - S(8)) / (E(8) - S(8) + 0.2)) * 4)
        fl = ((t - S(8)) * 3) % 1
        calendar(d, 540, 800, 0.8, ck8, yr, flip=fl)
    divider(d, 0.4 * a)
    floor_(d); label(d, 110, GY + 22, "ELIF", 0.75 * a, 24); label(d, 960, GY + 22, "MARCO", 0.75 * a, 24)

def sc_y10(d, soft, t, T0):
    a = P(t, T0, 0.25); dots(d); snow(d, t, 0.6); counters(d, t, a, a)
    badge(d, 540, 820, "35", cl((t - T0) / 0.3), 0.85)
    # left: a growing pile of last years' gifts, this year's envelope empties again
    for j, (x, y, sc) in enumerate(((250, GY, 0.55), (390, GY, 0.5), (320, GY - 92, 0.42), (200, GY - 92, 0.35))):
        gift(d, soft, x, y, sc, a * 0.7 * cl((t - T0 - 0.1 * j) / 0.3), dusty=True)
    ek = cl((t - S(10)) / 0.3)
    envelope(d, 310, 930, 0.55, a * ek * (1 - cl((t - frac(10, 0.9)) / 0.3)), opened=cl((t - frac(10, 0.35)) / 0.3))
    stamp(d, 310, 1010, "GONE BY JAN", cl((t - frac(10, 0.85)) / 0.3), 0.6)
    elif_(d, soft, 95, GY, 0.62, a)
    # right: Marco's curve keeps climbing
    marco(d, soft, 960, GY, 0.62, a)
    chart(d, soft, 640, 1150, 240, 250, keyed(t, [(T0, 0.45), (S(11), 0.5), (frac(11, 0.85), 0.68)]), a)
    spot(soft, 760, 0.5 * cl((t - S(11)) / 0.3))
    floor_(d); divider(d, 0.5 * a); names(d, a, ax=95, bx=960)

def sc_reveal(d, soft, t, T0):
    a = P(t, T0, 0.25); dots(d); snow(d, t, 0.8)
    ad = t > frac(13, 0.3); bd = t > frac(14, 0.75)
    av = 1 - 0.45 * P(t, frac(14, 0.75), 0.4)
    if ad and not bd: spot(soft, AX, 0.8)
    if bd: spot(soft, BX, 1.3)
    # Elif's closet: a door frame stuffed with dusty boxes
    ck = cl((t - S(13)) / 0.35)
    if ck > 0:
        d.rectangle((AX, 900, AX + 215, GY), outline=g(0.6 * a * av * ck), width=4)
        for j, (x, y, sc) in enumerate(((AX + 55, GY, 0.36), (AX + 160, GY, 0.36), (AX + 108, GY - 68, 0.32), (AX + 55, GY - 132, 0.27), (AX + 160, GY - 132, 0.27))):
            gift(d, soft, x, y - 4, sc, a * av * 0.8 * cl((t - S(13) - 0.08 * j) / 0.25), dusty=True)
    elif_(d, soft, AX - 130, GY, 0.85, a * av)
    marco(d, soft, BX + 40, GY, 0.95, a)
    if bd: chart(d, soft, BX - 270, 1150, 150, 220, 1.0, a * cl((t - frac(14, 0.75)) / 0.3), "")
    networth(d, 300, Aval(t), a * av, APK, y=600, size=66, cap="ELIF SAVED")
    networth(d, 780, Bval(t), a, BPK, y=600, size=66, cap="MARCO INVESTED")
    badge(d, 540, 820, "55", a, 0.85)
    if bd: confetti(d, BX, 880, t - frac(14, 0.75))
    floor_(d); divider(d, 0.6 * a); names(d, a, 0.75 * av, 0.75, ax=AX - 130, bx=BX + 40)

def sc_end(d, soft, t, T0):
    a = P(t, T0, 0.25); dots(d); snow(d, t, 0.8)
    k1 = cl((t - T0) / 0.4); k2 = cl((t - frac(15, 0.45)) / 0.4)
    gift(d, soft, 290, 1150, 1.5, a * k1, lid=0.25 * cl((t - T0 - 0.2) / 0.5))
    if k1 > 0.5: chip(d, 290, 650, "$0", cl((t - T0 - 0.5) / 0.3), 34)
    gift(d, soft, 790, 1150, 1.5, a * k2, lid=0.25 * cl((t - frac(15, 0.45) - 0.1) / 0.5))
    if k2 > 0:
        ImageDraw.Draw(soft).ellipse((600, 820, 980, 1160), fill=g(0.45 * a * k2))
        coin_arc(d, 790, 1010, 790, 720, t, frac(15, 0.45), TOTAL, a * k2, n=4, h=-40)
        chip(d, 790, 650, "$236K", cl((t - frac(15, 0.45) - 0.3) / 0.3), 34, filled=True)
    divider(d, 0.4 * a)
    floor_(d, 0.4); label(d, 290, GY + 22, "ELIF", 0.75 * a, 24); label(d, 790, GY + 22, "MARCO", 0.75 * a * k2, 24)

SC = {"hook": sc_hook, "day1": sc_day1, "choice": sc_choice, "y10": sc_y10, "reveal": sc_reveal, "end": sc_end}
PILLS = {"hook": "SAME BONUS", "day1": "AGE 25", "choice": "DECEMBER", "y10": "10 YEARS LATER",
         "reveal": "AGE 55", "end": "DIFFERENT DECEMBER"}
keys_ = sorted(STARTS); SCENES = []
for j, k in enumerate(keys_):
    a0 = -0.6 if j == 0 else S(k) - 0.2
    b0 = (S(keys_[j + 1]) - 0.2) if j + 1 < len(keys_) else TOTAL
    SCENES.append((a0, b0, PILLS[STARTS[k]], SC[STARTS[k]]))

SHAKE = [S(1), E(3), frac(5, 0.9), frac(7, 0.3), frac(10, 0.85), frac(11, 0.85), frac(14, 0.75)]
def cam(i, t):
    T0, T1 = SCENES[i][0], SCENES[i][1]
    lt = t - T0; p = cl(lt / (T1 - T0))
    # new for this episode: vertical crane (rise / descend, alternating) with a slow pull-out, no tilt
    dirn = 1 if i % 2 == 0 else -1
    s = (1 + 0.07 * (1 - ease(lt / 0.45))) * (1.075 - 0.035 * ein(p))
    tx = 0.0; ty = dirn * (34 - 68 * ein(p)); rot = 0.0
    for k in SHAKE:
        dt = t - k
        if 0 <= dt < 0.5:
            amp = 20 * math.exp(-dt * 8)
            tx += amp * math.sin(dt * 70); ty += amp * math.cos(dt * 55); rot += amp * 0.05 * math.sin(dt * 60)
            s *= 1 + 0.04 * math.exp(-dt * 10)
    return s, tx, ty, rot

b2.SCENES = list(SCENES); b2.cam = cam; b2.TD = 0.42
b2.TR_TYPES = ["zoom", "slide", "whip", "slide", "zoom"]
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
