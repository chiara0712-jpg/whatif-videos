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

# "Fifteen Days": life advice (not money) for YOU, three rules to win back time and energy in 2027.
# Rule 1: phone charges outside the bedroom -> ~30 min/day of late-night scrolling back.
# Rule 2: 10-minute walk after eating (energy/mood, costs nothing; no counter change).
# Rule 3: say no to one thing a day -> ~30 min/day back.
# 1 hour/day x 365 = 365 h = ~15 days a year.
LINES = ["Want fifteen free days next year? Steal this.",
 "One. Your phone sleeps outside your bedroom.",
 "No midnight scrolling. Half an hour back.",
 "Two. Walk ten minutes after you eat.",
 "Clearer head. Better mood. Costs nothing.",
 "Be honest. Who owns your time right now?",
 "Three. Say no to one thing a day.",
 "Every no buys you half an hour.",
 "One hour a day, back to you.",
 "That's fifteen days a year.",
 "Scrolling you? Same tired year again.",
 "Rested you? Fifteen free days.",
 "Tonight, charge your phone in the kitchen.",
 "Fifteen free days. Starting tonight."]
STARTS = {0: "hook", 1: "phone", 3: "walk", 5: "mirror", 6: "sayno", 8: "total", 10: "twoyou", 12: "end"}
HL = {"FIFTEEN", "FREE", "DAYS", "STEAL", "THIS.", "ONE.", "PHONE", "SLEEPS", "OUTSIDE", "BEDROOM.", "MIDNIGHT",
      "HALF", "HOUR", "BACK.", "TWO.", "WALK", "TEN", "MINUTES", "CLEARER", "BETTER", "MOOD.", "NOTHING.", "HONEST.",
      "OWNS", "YOUR", "TIME", "THREE.", "SAY", "NO", "NO.", "HOUR.", "YOU.", "DAYS.", "SCROLLING", "TIRED", "RESTED",
      "TONIGHT,", "CHARGE", "KITCHEN.", "TONIGHT.", "YEAR."}

if __name__ == "__main__" and sys.argv[1] == "lines":
    json.dump({"lines": LINES, "starts": sorted(STARTS)}, open("lines.json", "w")); sys.exit()

SEG = [tuple(x) for x in json.load(open(os.path.join(EP, "seg.json")))]
TOTAL = round(SEG[-1][1] + 1.0, 2)
b3.SEG = SEG; b3.TOTAL = TOTAL; b3.HL = HL; b3.CAP = b3.mkcap()
S, E = b3.S, b3.E
def frac(i, f): return S(i) + (E(i) - S(i)) * f

def bigcount(d, cx, txt, v, pks, y=540, size=84, cap=""):
    t = b2.CUR_T[0]
    pk = max([math.exp(-(t - k) * 7) for k in pks if t >= k] + [0])
    sc = 1 + 0.22 * pk
    f = F(int(size * sc)); tw = d.textlength(txt, font=f)
    d.text((cx - tw / 2, y - (size * sc - size) / 2), txt, font=f, fill=g(v))
    label(d, cx, y - 40, cap, 0.65 * v, 22, 7)

def Hval(t):   # hours back per day
    return keyed(t, [(frac(2, 0.6), 0), (frac(2, 0.85), 0.5), (frac(7, 0.5), 0.5), (frac(7, 0.8), 1.0)])
def Dval(t):   # free days a year
    return keyed(t, [(S(9), 0), (frac(9, 0.75), 15)])
HPK = [frac(2, 0.85), frac(7, 0.8)]; DPK = [frac(0, 0.05), frac(9, 0.75), frac(13, 0.3)]
def hours_counter(d, t, v=1):
    h = Hval(t); txt = "+0 MIN" if h < 0.01 else ("+{} MIN".format(int(round(h * 60))) if h < 0.99 else "+1 HOUR")
    bigcount(d, 540, txt, v, HPK, cap="YOUR TIME BACK / DAY")
def days_counter(d, t, v=1, val=None):
    n = 15 if val is None else val
    bigcount(d, 540, "{} DAYS".format(int(round(n))), v, DPK, cap="YOUR FREE DAYS / YEAR")

# --- character: YOU wears a sleep mask pushed up on the forehead (new accessory) ---
def you(d, soft, cx, base, s, v, glow=True, mask_down=False, tired=False, sun=0.0):
    if sun > 0:
        ImageDraw.Draw(soft).ellipse((cx - 160 * s, base - 430 * s, cx + 160 * s, base - 110 * s), fill=g(0.3 * v * sun))
    fig2(d, soft, cx, base, s, v, glow)
    if v <= 0: return
    hy = base - 262 * s; w = max(2, int(5 * s))
    my = hy + (2 if mask_down else -26) * s
    d.rounded_rectangle((cx - 44 * s, my - 13 * s, cx + 44 * s, my + 13 * s), int(12 * s), fill=0, outline=g(v), width=w)
    d.line((cx - 44 * s, my, cx - 52 * s, my - 4 * s), fill=g(v), width=w); d.line((cx + 44 * s, my, cx + 52 * s, my - 4 * s), fill=g(v), width=w)
    if not mask_down:
        for sx in (-1, 1):   # little closed-eye curves printed on the mask
            d.arc((cx + sx * 20 * s - 10 * s, my - 6 * s, cx + sx * 20 * s + 10 * s, my + 6 * s), 0, 180, fill=g(0.7 * v), width=max(1, int(3 * s)))
    if tired:
        for sx in (-1, 1):
            d.arc((cx + sx * 16 * s - 11 * s, hy + 8 * s, cx + sx * 16 * s + 11 * s, hy + 22 * s), 0, 180, fill=0, width=max(2, int(4 * s)))

# --- props ---
def phone(d, cx, cy, s, v, glow_soft=None, screen=0.0):
    if v <= 0: return
    w, h = 70 * s, 130 * s
    d.rounded_rectangle((cx - w, cy - h, cx + w, cy + h), int(18 * s), outline=g(v), width=max(2, int(5 * s)), fill=g(v * 0.5 * screen))
    if glow_soft is not None and screen > 0:
        ImageDraw.Draw(glow_soft).ellipse((cx - 160 * s, cy - 200 * s, cx + 160 * s, cy + 200 * s), fill=g(0.35 * v * screen))

def moon(d, cx, cy, r, v):
    if v <= 0: return
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=g(v)); d.ellipse((cx - r + r * 0.55, cy - r - r * 0.2, cx + r + r * 0.55, cy + r - r * 0.2), fill=0)

def sun_icon(d, cx, cy, r, v, t):
    if v <= 0: return
    d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=g(v), width=6)
    for j in range(10):
        a = j * math.pi / 5 + t * 0.6
        d.line((cx + (r + 14) * math.cos(a), cy + (r + 14) * math.sin(a), cx + (r + 40) * math.cos(a), cy + (r + 40) * math.sin(a)), fill=g(v), width=5)

def bed(d, soft, cx, base, v, sleeping, t):
    if v <= 0: return
    d.rectangle((cx - 260, base - 120, cx + 260, base - 40), outline=g(v), width=6, fill=0)
    d.line((cx - 260, base - 40, cx - 260, base), fill=g(v), width=6); d.line((cx + 260, base - 40, cx + 260, base), fill=g(v), width=6)
    d.rounded_rectangle((cx - 280, base - 260, cx - 250, base), 10, outline=g(v), width=6, fill=0)
    if sleeping:
        d.ellipse((cx - 235, base - 190, cx - 165, base - 120), fill=g(v))
        d.rounded_rectangle((cx - 175, base - 175, cx + 220, base - 112), 30, outline=g(v), width=5, fill=0)
        for j in range(3):
            k = ((t * 0.7 + j / 3) % 1)
            label(d, cx - 150 + 60 * k + 30 * j, base - 260 - 160 * k, "Z", v * (1 - k), int(30 + 16 * j), 0)

def door(d, cx, base, v, txt):
    if v <= 0: return
    d.rectangle((cx - 90, base - 330, cx + 90, base), outline=g(v), width=6, fill=0)
    d.ellipse((cx + 50, base - 175, cx + 66, base - 159), fill=g(v))
    label(d, cx, base - 380, txt, 0.8 * v, 24, 3)

def plate(d, cx, cy, v):
    if v <= 0: return
    d.ellipse((cx - 110, cy - 34, cx + 110, cy + 34), outline=g(v), width=5)
    d.ellipse((cx - 70, cy - 20, cx + 70, cy + 20), outline=g(0.5 * v), width=3)

def timer_ring(d, cx, cy, r, v, p, txt):
    if v <= 0: return
    d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=g(0.3 * v), width=8)
    if p > 0: d.arc((cx - r, cy - r, cx + r, cy + r), -90, -90 + 360 * p, fill=g(v), width=10)
    f = F(40); tw = d.textlength(txt, font=f); d.text((cx - tw / 2, cy - 26), txt, font=f, fill=g(v))

def cloud(d, cx, cy, v):
    if v <= 0: return
    for dx, dy, r in ((-60, 10, 50), (0, -20, 65), (65, 10, 50)):
        d.ellipse((cx + dx - r, cy + dy - r, cx + dx + r, cy + dy + r), fill=0, outline=g(v), width=5)
    d.rectangle((cx - 100, cy + 10, cx + 105, cy + 58), fill=0)
    d.line((cx - 110, cy + 58, cx + 115, cy + 58), fill=g(v), width=5)

def clock(d, soft, cx, cy, r, v, t, slices):
    """clock face; slices = [(label, hours, value)] drawn as arcs around the dial."""
    if v <= 0: return
    d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=g(v), width=7)
    a0 = -90
    for lab, hrs, vv in slices:
        span = 360 * hrs / 24
        if vv > 0:
            d.arc((cx - r + 18, cy - r + 18, cx + r - 18, cy + r - 18), a0 + 2, a0 + span - 2, fill=g(vv * v), width=22)
            mid = math.radians(a0 + span / 2)
            label(d, cx + (r + 70) * math.cos(mid), cy + (r + 60) * math.sin(mid) - 14, lab, vv * v, 24, 2)
        a0 += span
    for j in range(12):
        a = j * math.pi / 6
        d.line((cx + (r - 40) * math.cos(a), cy + (r - 40) * math.sin(a), cx + (r - 26) * math.cos(a), cy + (r - 26) * math.sin(a)), fill=g(0.6 * v), width=4)
    d.line((cx, cy, cx + 0.6 * r * math.cos(t * 3), cy + 0.6 * r * math.sin(t * 3)), fill=g(v), width=6)
    d.line((cx, cy, cx + 0.4 * r * math.cos(t * 0.5), cy + 0.4 * r * math.sin(t * 0.5)), fill=g(v), width=8)

def invite(d, cx, cy, v, txt):
    if v <= 0: return
    d.rounded_rectangle((cx - 95, cy - 55, cx + 95, cy + 55), 10, outline=g(v), width=5, fill=0)
    d.line([(cx - 95, cy - 50), (cx, cy + 5), (cx + 95, cy - 50)], fill=g(0.6 * v), width=3)
    label(d, cx, cy + 12, txt, v, 20, 2)

def no_shield(d, soft, cx, cy, k):
    if k <= 0: return
    sc = eback(k, 2.2); r = 120 * sc
    d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=g(k), width=10, fill=0)
    f = F(max(8, int(86 * sc))); tw = d.textlength("NO", font=f)
    d.text((cx - tw / 2, cy - 58 * sc), "NO", font=f, fill=g(k))
    ImageDraw.Draw(soft).ellipse((cx - r * 1.4, cy - r * 1.4, cx + r * 1.4, cy + r * 1.4), fill=g(0.25 * k))

def day_bar(d, cx, cy, v, k):
    """24-hour bar; the last hour lights up as YOURS."""
    if v <= 0: return
    w = 760; x0 = cx - w / 2; cw = w / 24
    for j in range(24):
        on = j == 23 and k > 0
        d.rounded_rectangle((x0 + j * cw + 2, cy - 30, x0 + (j + 1) * cw - 2, cy + 30), 5, outline=g(v * (1 if on else 0.35)), width=3,
                            fill=g(v * k) if on else 0)
    label(d, cx, cy - 74, "24 HOURS", 0.7 * v, 22, 5)
    if k > 0: chip(d, x0 + w - 40, cy + 80, "YOURS", k * v, 26, filled=True)

def year_grid(d, cx, cy, v, n_on):
    """365 small dots (15 rows x ~25); the first n_on*24/... -> 15 big squares light up."""
    cols = 25; sz = 18; gap = 6
    x0 = cx - (cols * (sz + gap)) / 2; y0 = cy - 190
    label(d, cx, y0 - 44, "365 DAYS", 0.7 * v, 22, 5)
    for j in range(365):
        r, c = divmod(j, cols)
        x = x0 + c * (sz + gap); y = y0 + r * (sz + gap)
        on = j < n_on
        d.rounded_rectangle((x, y, x + sz, y + sz), 4, outline=g(v * (1 if on else 0.4)), width=2, fill=g(v) if on else 0)

def stamp(d, cx, cy, txt, k, s=1.0):
    if k <= 0: return
    sc = 1.8 - 0.8 * ease(k); f = F(max(8, int(40 * s * sc))); tw = d.textlength(txt, font=f)
    d.rounded_rectangle((cx - tw / 2 - 18 * sc, cy - 32 * s * sc, cx + tw / 2 + 18 * sc, cy + 32 * s * sc), int(8 * sc), outline=g(k), width=max(2, int(6 * sc)))
    d.text((cx - tw / 2, cy - 22 * s * sc), txt, font=f, fill=g(k))

def charger(d, soft, cx, base, v, t):
    """kitchen counter with a phone charging (bolt) and a kettle."""
    if v <= 0: return
    d.line((360, base - 200, 950, base - 200), fill=g(v), width=7)
    d.rectangle((380, base - 200, 930, base), outline=g(0.4 * v), width=3)
    phone(d, cx, base - 200 - 120, 0.75, v, soft, 0.25)
    bx = cx; by = base - 200 - 120
    d.polygon([(bx + 6, by - 46), (bx - 22, by + 6), (bx, by + 6), (bx - 8, by + 46), (bx + 22, by - 8), (bx, by - 8)], fill=g(v))
    d.line((cx, base - 222, cx + 60, base - 200), fill=g(0.6 * v), width=4)
    # kettle
    kx = cx - 190
    d.rounded_rectangle((kx - 70, base - 330, kx + 70, base - 205), 30, outline=g(v), width=5, fill=0)
    d.arc((kx + 50, base - 310, kx + 110, base - 240), 270, 90, fill=g(v), width=5)
    label(d, cx + 10, base - 180, "KITCHEN", 0.7 * v, 22, 4)

# ---------------- scenes ----------------
def sc_hook(d, soft, t, T0):
    dots(d); days_counter(d, t)
    year_grid(d, 620, 900, 1.0, 15)
    you(d, soft, 220, GY, 0.85, 1.0, sun=1.0)
    chip(d, 620, 1190, "STEAL THIS", cl((t - frac(0, 0.7)) / 0.3), 34, filled=True)
    floor_(d); label(d, 220, GY + 22, "YOU", 0.8, 26)

def sc_phone(d, soft, t, T0):
    a = P(t, T0, 0.25); dots(d); hours_counter(d, t, a)
    go = cl((t - frac(1, 0.55)) / 0.45)    # phone walks out to the kitchen door
    door(d, 870, GY, a, "KITCHEN")
    moon(d, 230, 760, 50, a)
    sleeping = t > S(2)
    bed(d, soft, 450, GY, a, sleeping, t)
    if not sleeping:
        you(d, soft, 300, GY - 120, 0.7, a, glow=False)
    e = ein(go)
    px = 640 + (870 - 640) * e; py = GY - 170 - 140 * math.sin(math.pi * e)
    phone(d, px, py, 0.55, a * (1 - cl((go - 0.85) / 0.15)), soft, 1 - e)
    if t > S(2):
        chip(d, 460, 900, "+30 MIN SLEEP", cl((t - frac(2, 0.6)) / 0.3) * a, 32, filled=True)
    floor_(d)

def sc_walk(d, soft, t, T0):
    a = P(t, T0, 0.25); dots(d); hours_counter(d, t, a * 0.85)
    p = cl((t - frac(3, 0.3)) / (E(4) - frac(3, 0.3)))
    plate(d, 180, GY - 30, a)
    x = 260 + 520 * ein(p)
    for j in range(int(p * 10)):    # footprints behind
        fx = 260 + 52 * j; d.ellipse((fx - 12, GY - 14 + (j % 2) * 10, fx + 12, GY - 2 + (j % 2) * 10), outline=g(0.4 * a), width=3)
    bob = 10 * abs(math.sin(t * 7)) * (0 < p < 1)
    you(d, soft, x, GY - bob, 0.75, a, glow=False)
    timer_ring(d, 330, 800, 95, a, p, "10 MIN")
    ck = cl((t - S(4)) / 0.5)
    cloud(d, x, GY - 330 - 60 * ck, a * (1 - ck))
    sun_icon(d, x, GY - 340, 36, a * ck, t)
    if t > S(4):
        chip(d, 640, 700, "COSTS $0", cl((t - frac(4, 0.6)) / 0.3) * a, 30)
    floor_(d)

def sc_mirror(d, soft, t, T0):
    a = P(t, T0, 0.25); dots(d)
    k = lambda f: cl((t - frac(5, f)) / 0.25)
    clock(d, soft, 520, 830, 210, a, t, [("PHONE", 7, k(0.2)), ("OTHERS", 9, k(0.4)), ("WORK", 7, k(0.55)), ("YOU?", 1, k(0.75))])
    you(d, soft, 870, GY, 0.5, a * 0.9, glow=False)
    chip(d, 520, 1180, "WHO OWNS YOUR TIME?", k(0.8), 30, filled=True)
    floor_(d)

def sc_sayno(d, soft, t, T0):
    a = P(t, T0, 0.25); dots(d); hours_counter(d, t, a)
    you(d, soft, 300, GY, 0.85, a)
    labs = ["FAVOR?", "1 MORE CALL?", "QUICK DRINK?"]
    nk = cl((t - frac(6, 0.55)) / 0.3)
    for j, lab in enumerate(labs):
        st = S(6) + 0.25 + j * 0.35
        kk = cl((t - st) / 1.2)
        x = 900 - 300 * ein(kk); y = 720 + j * 150
        bounced = nk > 0 and kk > 0.5
        if bounced:
            back = cl((t - frac(6, 0.6) - j * 0.12) / 0.5)
            x += 260 * ein(back); y -= 80 * ein(back)
            vv = a * (1 - back)
        else:
            vv = a * cl(kk * 3)
        invite(d, x, y, vv, lab)
    no_shield(d, soft, 470, 870, nk * a)
    if t > S(7):
        chip(d, 300, 760, "+30 MIN", cl((t - frac(7, 0.6)) / 0.3) * a, 34, filled=True)
    floor_(d); label(d, 300, GY + 22, "YOU", 0.8 * a, 26)

def sc_total(d, soft, t, T0):
    a = P(t, T0, 0.25); dots(d)
    yk = cl((t - S(9)) / 0.35)
    if yk < 1:
        v = a * (1 - yk)
        hours_counter(d, t, v)
        day_bar(d, 540, 860, v, cl((t - frac(8, 0.5)) / 0.3))
        you(d, soft, 540, GY, 0.85, v, sun=cl((t - frac(8, 0.5)) / 0.4))
    if yk > 0:
        days_counter(d, t, a * yk, Dval(t))
        n = int(15 * cl((t - frac(9, 0.3)) / (frac(9, 0.75) - frac(9, 0.3))))
        year_grid(d, 540, 900, a * yk, n)
        stamp(d, 540, 1170, "15 DAYS = YOURS", cl((t - frac(9, 0.8)) / 0.25), 0.9)
    floor_(d)

LX, RX = 270, 810
def sc_twoyou(d, soft, t, T0):
    a = P(t, T0, 0.25); dots(d); divider(d, a)
    chip(d, 540, 420, "NEXT YEAR", a, 30, filled=True)
    lk = cl((t - frac(10, 0.3)) / 0.3); rk = cl((t - frac(11, 0.3)) / 0.4)
    bigcount(d, LX, "0 DAYS", a * (0.4 + 0.6 * lk), [frac(10, 0.6)], y=560, size=60, cap="SCROLLING YOU")
    bigcount(d, RX, "15 DAYS", a * (0.4 + 0.6 * rk), [frac(11, 0.7)], y=560, size=60, cap="RESTED YOU")
    phone(d, LX + 70, GY - 230, 0.35, a, soft, 1.0)
    you(d, soft, LX, GY, 0.8, a * (1 - 0.3 * lk), glow=False, mask_down=False, tired=True)
    stamp(d, LX, 800, "SAME YEAR", lk, 0.8)
    sun_icon(d, RX, 820, 60, a * rk, t)
    you(d, soft, RX, GY, 0.8, a, sun=rk)
    floor_(d)
    label(d, LX, GY + 22, "SCROLLING YOU", 0.8 * a, 22, 3); label(d, RX, GY + 22, "RESTED YOU", 0.8 * a, 22, 3)

def sc_end(d, soft, t, T0):
    a = P(t, T0, 0.25); dots(d)
    k13 = cl((t - S(13)) / 0.3)
    if k13 < 1:
        v = a * (1 - k13)
        chip(d, 540, 440, "TONIGHT", v, 34, filled=True)
        moon(d, 850, 660, 46, v)
        charger(d, soft, 640, GY, v, t)
        you(d, soft, 220, GY, 0.7, v, glow=False)
    if k13 > 0:
        days_counter(d, t, k13)
        year_grid(d, 620, 900, k13, 15)
        you(d, soft, 220, GY, 0.85, a * k13, sun=k13, mask_down=False)
        chip(d, 620, 1190, "STARTING TONIGHT", k13 * a, 32, filled=True)
        label(d, 220, GY + 22, "YOU", 0.8 * k13, 26)
    floor_(d)

SC = {"hook": sc_hook, "phone": sc_phone, "walk": sc_walk, "mirror": sc_mirror, "sayno": sc_sayno, "total": sc_total,
      "twoyou": sc_twoyou, "end": sc_end}
PILLS = {"hook": "3 RULES FOR 2027", "phone": "RULE 1", "walk": "RULE 2", "mirror": "BE HONEST", "sayno": "RULE 3",
         "total": "ADD IT UP", "twoyou": "TWO VERSIONS OF YOU", "end": "YOUR MOVE"}
keys_ = sorted(STARTS); SCENES = []
for j, k in enumerate(keys_):
    a0 = -0.6 if j == 0 else S(k) - 0.2
    b0 = (S(keys_[j + 1]) - 0.2) if j + 1 < len(keys_) else TOTAL
    SCENES.append((a0, b0, PILLS[STARTS[k]], SC[STARTS[k]]))

SHAKE = [frac(2, 0.85), frac(6, 0.6), frac(7, 0.8), frac(9, 0.75), frac(10, 0.6), frac(11, 0.7)]
def cam(i, t):
    T0, T1 = SCENES[i][0], SCENES[i][1]
    lt = t - T0; p = cl(lt / (T1 - T0))
    # new camera: slow pendulum swing (side drift + matching roll) with a soft breathing zoom
    sw = math.sin(2 * math.pi * t / 3.4)
    s = 1.05 + 0.025 * math.sin(2 * math.pi * t / 1.7) ** 2 + 0.03 * p
    tx = 24 * sw; ty = 8 * math.cos(2 * math.pi * t / 1.7)
    rot = 0.9 * sw
    for k in SHAKE:
        dt = t - k
        if 0 <= dt < 0.5:
            amp = 22 * math.exp(-dt * 8)
            tx += amp * math.sin(dt * 70); ty += amp * math.cos(dt * 55); rot += amp * 0.05 * math.sin(dt * 60)
            s *= 1 + 0.045 * math.exp(-dt * 10)
    return s, tx, ty, rot

b2.SCENES = list(SCENES); b2.cam = cam; b2.TD = 0.38
b2.TR_TYPES = ["zoom", "slide", "whip", "slide", "zoom", "whip", "slide"]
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
