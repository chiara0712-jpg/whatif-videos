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
from build5 import car
import hires
from multiprocessing import Pool

# "The Raise": Sam vs Jules, same $800/mo raise at 27. Lifestyle creep vs $500/mo invested at ~7 %/yr.
LINES = ["Same eight-hundred-dollar raise. One built a quarter million.",
 "The other? A car payment.",
 "Sam and Jules, twenty-seven.", "Both get eight hundred more a month.",
 "Sam leases a brand-new car.", "Then a bigger apartment.", "A month later, the raise is gone.",
 "Jules keeps her old car.", "Five hundred a month, into an index fund.", "The rest, she enjoys.",
 "Age thirty-seven.", "Sam is on his second lease.", "Jules has eighty-six thousand.",
 "Age forty-seven.", "Sam. Zero.", "Jules. Two hundred sixty thousand.",
 "Same raise. One habit."]
STARTS = {0: "hook", 2: "raise", 4: "sam", 7: "jules", 10: "y37", 13: "reveal", 16: "end"}
HL = {"EIGHT-HUNDRED-DOLLAR", "RAISE.", "QUARTER", "MILLION.", "CAR", "PAYMENT.", "SAM", "JULES.", "JULES",
      "TWENTY-SEVEN.", "EIGHT", "HUNDRED", "MONTH.", "BRAND-NEW", "CAR.", "BIGGER", "APARTMENT.", "GONE.",
      "OLD", "FIVE", "INDEX", "FUND.", "ENJOYS.", "THIRTY-SEVEN.", "SECOND", "LEASE.", "EIGHTY-SIX",
      "THOUSAND.", "FORTY-SEVEN.", "SAM.", "ZERO.", "SIXTY", "HABIT."}

if __name__ == "__main__" and sys.argv[1] == "lines":
    json.dump({"lines": LINES, "starts": sorted(STARTS)}, open("lines.json", "w")); sys.exit()

SEG = [tuple(x) for x in json.load(open(os.path.join(EP, "seg.json")))]
TOTAL = round(SEG[-1][1] + 1.6, 2)
b3.SEG = SEG; b3.TOTAL = TOTAL; b3.HL = HL; b3.CAP = b3.mkcap()
S, E = b3.S, b3.E
def frac(i, f): return S(i) + (E(i) - S(i)) * f

SX, JX = 260, 820
def Sval(t):
    if t < S(2) - 0.2: return None
    return 0
def Jval(t):
    if t < S(2) - 0.2: return None
    return keyed(t, [(S(8), 0), (E(8), 6196), (S(12), 6196), (frac(12, 0.8), 86542),
                     (S(15), 86542), (frac(15, 0.7), 260463)])
JPK = [E(8), frac(12, 0.8), frac(15, 0.7)]
SPK = [frac(14, 0.6)]
def counters(d, t, sv=1, jv=1, y=560, size=72, sx=SX, jx=JX):
    networth(d, sx, Sval(t), sv, SPK, y=y, size=size, cap="SAM INVESTED")
    networth(d, jx, Jval(t), jv, JPK, y=y, size=size, cap="JULES INVESTED")

# --- characters: Sam wears glasses, Jules has a side ponytail ---
def sam(d, soft, cx, base, s, v, glow=True):
    fig2(d, soft, cx, base, s, v, glow)
    y = base - 262 * s
    for dx in (-17, 17):
        d.ellipse((cx + (dx - 13) * s, y - 11 * s, cx + (dx + 13) * s, y + 11 * s), fill=0, outline=0)
        d.ellipse((cx + (dx - 9) * s, y - 7 * s, cx + (dx + 9) * s, y + 7 * s), fill=g(v))
    d.line((cx - 4 * s, y, cx + 4 * s, y), fill=0, width=max(1, int(3 * s)))
def jules(d, soft, cx, base, s, v, glow=True):
    fig2(d, soft, cx, base, s, v, glow)
    hx, hy = cx + 40 * s, base - 270 * s
    d.ellipse((hx - 14 * s, hy - 14 * s, hx + 14 * s, hy + 14 * s), fill=g(v))
    d.polygon([(hx, hy), (hx + 30 * s, hy + 30 * s), (hx + 18 * s, hy + 78 * s), (hx - 4 * s, hy + 40 * s)], fill=g(v))

# --- props ---
def envelope(d, cx, cy, s, v, txt):
    if v <= 0: return
    w, h = 150 * s, 96 * s
    d.rectangle((cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), outline=g(v), width=max(2, int(5 * s)), fill=0)
    d.line((cx - w / 2, cy - h / 2, cx, cy + 4 * s, cx + w / 2, cy - h / 2), fill=g(v), width=max(2, int(4 * s)))
    label(d, cx, cy + h / 2 + 10 * s, txt, v, max(10, int(22 * s)), 3)

def apartment(d, soft, cx, base, s, v, floors=4):
    w = 170 * s; fh = 70 * s
    top = base - floors * fh
    d.rectangle((cx - w / 2, top, cx + w / 2, base), outline=g(v), width=max(2, int(5 * s)))
    for fl in range(floors):
        for c in (-1, 0, 1):
            x = cx + c * 50 * s; y = top + fl * fh + 18 * s
            d.rectangle((x - 14 * s, y, x + 14 * s, y + 32 * s), fill=g(0.75 * v) if (fl + c) % 2 == 0 else None, outline=g(0.75 * v), width=2)
    d.line((cx - w / 2 - 12 * s, top, cx + w / 2 + 12 * s, top), fill=g(v), width=max(2, int(6 * s)))
    ImageDraw.Draw(soft).rectangle((cx - w / 2 - 20, top - 20, cx + w / 2 + 20, base), fill=g(0.12 * v))

def coin_stack(d, soft, cx, base, n, v, cols=3):
    """n coins total, stacked in up to `cols` columns."""
    n = int(n)
    for j in range(n):
        col = j % cols; row = j // cols
        x = cx + (col - (cols - 1) / 2) * 76; y = base - 14 - row * 22
        d.ellipse((x - 34, y - 12, x + 34, y + 12), outline=g(v), width=4, fill=0)
    if n: ImageDraw.Draw(soft).ellipse((cx - 150, base - 40 - (n // cols) * 22, cx + 150, base + 20), fill=g(0.18 * v))

def cake(d, cx, cy, txt, v, s=1.0):
    if v <= 0: return
    w, h = 190 * s, 90 * s
    d.rounded_rectangle((cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), int(14 * s), outline=g(v), width=4)
    for k in range(5):
        x = cx - w / 2 + 12 * s + k * (w - 24 * s) / 4
        d.arc((x - 20 * s, cy - h / 2 - 14 * s, x + 20 * s, cy - h / 2 + 18 * s), 0, 180, fill=g(0.7 * v), width=3)
    for dx in (-40, 40):
        d.line((cx + dx * s, cy - h / 2, cx + dx * s, cy - h / 2 - 36 * s), fill=g(v), width=5)
        d.ellipse((cx + dx * s - 7 * s, cy - h / 2 - 56 * s, cx + dx * s + 7 * s, cy - h / 2 - 38 * s), fill=g(v))
    f = F(max(6, int(54 * s))); tw = d.textlength(txt, font=f)
    d.text((cx - tw / 2, cy - 30 * s), txt, font=f, fill=g(v))

def stamp(d, cx, cy, txt, k, rot=0.14, size=40):
    if k <= 0: return
    sc = 1 + 1.2 * (1 - ease(k)); f = F(max(6, int(size * sc))); tw = d.textlength(txt, font=f)
    w, h = tw + 40 * sc, size * sc + 30 * sc
    c, s = math.cos(rot), math.sin(rot)
    pts = [(cx + x * c - y * s, cy + x * s + y * c) for x, y in [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]]
    d.polygon(pts, outline=g(k), width=6, fill=0)
    d.text((cx - tw / 2, cy - size * sc * 0.6), txt, font=f, fill=g(k))

def money_fly(d, x0, y0, x1, y1, t, t0, t1, v, n=4):
    """bills flying from (x0,y0) to (x1,y1)."""
    if t < t0 or t > t1: return
    for j in range(n):
        ph = ((t - t0) * 1.6 + j / n) % 1
        x = x0 + (x1 - x0) * ph; y = y0 + (y1 - y0) * ph - 120 * math.sin(ph * math.pi)
        d.rectangle((x - 26, y - 14, x + 26, y + 14), outline=g(v * (1 - ph * 0.5)), width=3)
        d.text((x - 7, y - 14), "$", font=F(22), fill=g(v * (1 - ph * 0.5)))

def confetti(d, cx, cy, kk):
    for j in range(28):
        ang = j * 2.2; spd = 240 + (j * 37) % 200
        x = cx + math.cos(ang) * spd * kk; y = cy + math.sin(ang) * spd * kk * 0.5 + 420 * kk * kk
        if 0 < kk < 1.4: d.rectangle((x - 6, y - 6, x + 6, y + 6), outline=g(0.9 * (1 - kk / 1.4)), width=3)

def names(d, a, sv=0.75, jv=0.75, sx=SX, jx=JX):
    label(d, sx, GY + 22, "SAM", sv * a, 24); label(d, jx, GY + 22, "JULES", jv * a, 24)

# ---------------- scenes ----------------
def sc_hook(d, soft, t, T0):
    a = 1.0; dots(d)
    counters(d, t)
    spot(soft, SX, 0.8); spot(soft, JX, 1)
    sam(d, soft, SX, GY, 0.95, a); jules(d, soft, JX, GY, 0.95, a)
    envelope(d, 540, 760, 1.0, a, "+$800 / MO")
    chip(d, SX, 880, "CAR PAYMENT", cl((t - S(1)) / 0.3) if t > S(1) else 0, 24)
    chip(d, JX, 880, "$260K+", 1.0, 30, filled=True)
    floor_(d); divider(d, 0.6); names(d, a)

def desk(d, cx, base, v):
    d.line((cx - 120, base - 120, cx + 120, base - 120), fill=g(v), width=6)
    d.line((cx - 100, base - 120, cx - 100, base), fill=g(v), width=5); d.line((cx + 100, base - 120, cx + 100, base), fill=g(v), width=5)
    d.rectangle((cx - 50, base - 200, cx + 50, base - 130), outline=g(v), width=4)  # monitor
    d.line((cx, base - 130, cx, base - 120), fill=g(v), width=4)

def sc_raise(d, soft, t, T0):
    a = P(t, T0, 0.25); dots(d); counters(d, t, a, a)
    desk(d, SX + 60, GY, 0.6 * a); desk(d, JX - 60, GY, 0.6 * a)
    sam(d, soft, SX - 60, GY, 0.85, a); jules(d, soft, JX + 60, GY, 0.85, a)
    cake(d, 540, 790, "27", cl((t - S(2) - 0.3) / 0.3), 0.9)
    k = cl((t - S(3)) / 0.45)
    for x in (SX - 60, JX + 60):
        y = 760 + (1 - ebounce(k)) * -300
        envelope(d, x, y + 120, 0.9, k, "+$800/MO")
    floor_(d); names(d, a, sx=SX - 60, jx=JX + 60)

def sc_sam(d, soft, t, T0):
    a = P(t, T0, 0.25); dots(d); counters(d, t, a, 0.45 * a, sx=300)
    sam(d, soft, 140, GY, 0.85, a)
    ck = cl((t - frac(4, 0.3)) / 0.35)
    car(d, 470 + (1 - ease(ck)) * 600, GY - 6, 1.05, ck * a)
    ImageDraw.Draw(soft).ellipse((280, GY - 140, 680, GY + 30), fill=g(0.2 * ck * a))
    chip(d, 470, 900, "LEASE $520/MO", cl((t - frac(4, 0.6)) / 0.3), 24, filled=True)
    ak = cl((t - S(5)) / 0.4)
    if ak > 0:
        apartment(d, soft, 820, GY, 1.0, a, floors=max(1, int(1 + 4 * ease(ak))))
        chip(d, 820, 760, "RENT +$280", cl((t - frac(5, 0.5)) / 0.3), 24, filled=True)
    money_fly(d, 230, 1000, 470, 1100, t, frac(4, 0.6), E(6), 0.8 * a)
    money_fly(d, 230, 1000, 820, 900, t, frac(5, 0.5), E(6), 0.8 * a)
    stamp(d, 540, 1030, "RAISE: GONE", cl((t - frac(6, 0.65)) / 0.2), size=40)
    floor_(d); label(d, 140, GY + 22, "SAM", 0.75 * a, 24)

def old_car(d, cx, base, s, v):
    car(d, cx, base, s, v)
    # dent + patch on the door, rust spots
    d.arc((cx - 20 * s, base - 70 * s, cx + 30 * s, base - 30 * s), 200, 340, fill=g(0.8 * v), width=3)
    for dx in (-150, 160):
        d.ellipse((cx + dx * s - 5, base - 40 * s - 5, cx + dx * s + 5, base - 40 * s + 5), fill=g(0.6 * v))

def sc_jules(d, soft, t, T0):
    a = P(t, T0, 0.25); dots(d); counters(d, t, 0.45 * a, a, jx=780)
    old_car(d, 260, GY - 6, 0.85, 0.75 * a)
    chip(d, 260, 1000, "PAID OFF", cl((t - frac(7, 0.4)) / 0.3), 22)
    jules(d, soft, 560, GY, 0.85, a)
    n = keyed(t, [(S(8), 0), (E(9), 18)])
    coin_stack(d, soft, 820, GY, n, a)
    chip(d, 820, 880, "$500/MO  INDEX FUND", cl((t - frac(8, 0.3)) / 0.3), 22, filled=True)
    if t > S(9):
        for j, sym in enumerate(("PIZZA", "TRIP", "GYM")):
            kk = cl((t - S(9) - j * 0.15) / 0.3)
            chip(d, 420 + j * 140, 760 + (j % 2) * 60, sym, kk * 0.8, 18)
    floor_(d); label(d, 560, GY + 22, "JULES", 0.75 * a, 24)

def sc_y37(d, soft, t, T0):
    a = P(t, T0, 0.25); dots(d); counters(d, t, a, a)
    cake(d, 540, 790, "37", cl((t - T0) / 0.3), 0.9)
    sam(d, soft, 130, GY, 0.75, a)
    ck = cl((t - frac(11, 0.3)) / 0.35)
    old = 1 - ck
    if old > 0.02: car(d, 330, GY - 6, 0.7, 0.4 * a * old)
    car(d, 330 + (1 - ease(ck)) * -300, GY - 6, 0.7, ck * a)
    chip(d, 330, 1010, "LEASE #2", cl((t - frac(11, 0.55)) / 0.3), 22, filled=True)
    jules(d, soft, 950, GY, 0.75, a)
    n = keyed(t, [(T0, 18), (frac(12, 0.8), 36)])
    coin_stack(d, soft, 740, GY, n, a, cols=3)
    spot(soft, 740, 0.6 * cl((t - S(12)) / 0.3))
    floor_(d); divider(d, 0.5 * a); names(d, a, sx=130, jx=950)

def sc_reveal(d, soft, t, T0):
    a = P(t, T0, 0.25); dots(d)
    sd = t > frac(14, 0.6); jd = t > frac(15, 0.7)
    sv = 1 - 0.45 * P(t, frac(15, 0.7), 0.4)
    if sd and not jd: spot(soft, SX, 0.8)
    if jd: spot(soft, JX, 1.3)
    sam(d, soft, SX, GY, 0.95, a * sv); jules(d, soft, JX, GY, 0.95, a)
    networth(d, 300, Sval(t), a * sv, SPK, y=600, size=66, cap="SAM INVESTED")
    networth(d, 780, Jval(t), a, JPK, y=600, size=66, cap="JULES INVESTED")
    cake(d, 540, 820, "47", a, 1.0)
    if sd: chip(d, SX, 880, "STILL LEASING", cl((t - frac(14, 0.6)) / 0.3) * sv, 22)
    if jd:
        chip(d, JX, 760, "PUT IN $120K", cl((t - frac(15, 0.75)) / 0.3), 22, filled=True)
        confetti(d, JX, 900, t - frac(15, 0.7))
    floor_(d); divider(d, a); names(d, a, 0.75 * sv, 0.75)

def scale_(d, soft, cx, cy, tilt, v):
    d.line((cx, cy, cx, cy + 330), fill=g(v), width=6)
    d.polygon([(cx - 70, cy + 350), (cx + 70, cy + 350), (cx + 30, cy + 320), (cx - 30, cy + 320)], outline=g(v), width=4)
    dx, dy = 300 * math.cos(tilt), 300 * math.sin(tilt)
    lx, ly, rx, ry = cx - dx, cy - dy, cx + dx, cy + dy
    d.line((lx, ly, rx, ry), fill=g(v), width=7)
    d.ellipse((cx - 14, cy - 14, cx + 14, cy + 14), fill=g(v))
    for px, py in ((lx, ly), (rx, ry)):
        d.line((px, py, px - 80, py + 120), fill=g(0.7 * v), width=3); d.line((px, py, px + 80, py + 120), fill=g(0.7 * v), width=3)
        d.arc((px - 100, py + 70, px + 100, py + 170), 0, 180, fill=g(v), width=6)
    return (lx, ly + 120), (rx, ry + 120)

def sc_end(d, soft, t, T0):
    a = P(t, T0, 0.25); dots(d)
    k = ease(cl((t - T0 - 0.2) / 0.8))
    (lx, ly), (rx, ry) = scale_(d, soft, 540, 820, 0.28 * k, a)
    car(d, lx, ly - 4, 0.42, a)
    label(d, lx, ly + 60, "THE CAR", 0.7 * a, 20)
    coin_stack(d, soft, rx, ry, 9, a)
    label(d, rx, ry + 60, "THE HABIT", 0.7 * a, 20)
    ImageDraw.Draw(soft).ellipse((rx - 160, ry - 160, rx + 160, ry + 60), fill=g(0.25 * a * k))
    fk = cl((t - frac(16, 0.5)) / 0.3)
    chip(d, 540, 1360, "$500/MO x 20 YEARS = $260K", fk, 26, filled=True)
    floor_(d, 0.4)

SC = {"hook": sc_hook, "raise": sc_raise, "sam": sc_sam, "jules": sc_jules, "y37": sc_y37, "reveal": sc_reveal, "end": sc_end}
PILLS = {"hook": "SAME $800 RAISE", "raise": "AGE 27", "sam": "SAM'S MONTH", "jules": "JULES'S MONTH",
         "y37": "AGE 37", "reveal": "AGE 47", "end": "SAME RAISE"}
keys = sorted(STARTS); SCENES = []
for j, k in enumerate(keys):
    a0 = -0.6 if j == 0 else S(k) - 0.2
    b0 = (S(keys[j + 1]) - 0.2) if j + 1 < len(keys) else TOTAL
    SCENES.append((a0, b0, PILLS[STARTS[k]], SC[STARTS[k]]))

SHAKE = [S(1), frac(4, 0.6), frac(6, 0.65), frac(8, 0.3), frac(12, 0.8), frac(14, 0.6), frac(15, 0.7)]
def cam(i, t):
    T0, T1 = SCENES[i][0], SCENES[i][1]
    lt = t - T0; p = cl(lt / (T1 - T0))
    # new for this episode: slow lateral truck across each scene (alternating direction), steady zoom
    dirn = 1 if i % 2 == 0 else -1
    s = (1 + 0.10 * (1 - ease(lt / 0.45))) * 1.06
    tx = dirn * (-28 + 56 * ein(p)); ty = 6 * math.sin(t * 0.7 + i); rot = 0.35 * math.sin(t * 0.5 + i)
    for k in SHAKE:
        dt = t - k
        if 0 <= dt < 0.5:
            amp = 20 * math.exp(-dt * 8)
            tx += amp * math.sin(dt * 70); ty += amp * math.cos(dt * 55); rot += amp * 0.05 * math.sin(dt * 60)
            s *= 1 + 0.04 * math.exp(-dt * 10)
    return s, tx, ty, rot

b2.SCENES = list(SCENES); b2.cam = cam; b2.TD = 0.42
b2.TR_TYPES = ["slide", "whip", "zoom", "slide", "zoom", "whip"]

if __name__ == "__main__":
    os.chdir(EP)
    if sys.argv[1] == "preview":
        ts = [float(x) for x in sys.argv[2:]]
        ims = [Image.fromarray(hires.frame(int(t * 30))).resize((270, 480), Image.LANCZOS) for t in ts]
        sh = Image.new("L", (270 * len(ims), 480))
        for i, im in enumerate(ims): sh.paste(im, (i * 270, 0))
        sh.save("preview.png")
    elif sys.argv[1] == "times":
        for i, (a0, b0, s) in enumerate(SEG): print(i, round(a0, 2), round(b0, 2), s)
        print("TOTAL", TOTAL)
    else:
        N = int(TOTAL * 30); K = 16
        jobs = [(i, i * N // K, (i + 1) * N // K) for i in range(K)]
        with Pool(2) as pool:
            for ci in pool.imap_unordered(hires.render_chunk, jobs): print("chunk", ci, flush=True)
