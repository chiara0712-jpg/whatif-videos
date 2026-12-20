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
from build6 import fig2, networth, chip, dots, floor_, spot
from build5 import clock_face
import hires
from multiprocessing import Pool

LINES = ["She sold one old hoodie for twelve dollars.", "Five years later, she's a millionaire.",
 "It started in her bedroom.", "She photographed clothes on her bed.", "And sold them online.",
 "Twelve dollars. Twenty. Thirty-five.", "Her friends called it a cute hobby.", "Then she noticed something.",
 "Vintage jackets sold out in hours.", "So every Saturday...", "she hunted flea markets at six a.m.",
 "Bought for five. Sold for sixty.", "Year two. Her bedroom became a warehouse.", "Year three. She hired her first friend.",
 "Then three more.", "Year five. Her own brand.", "Fifty thousand orders a year.", "The friends who called it a hobby...",
 "now ask if she's hiring.", "Her net worth? One point one million.", "Start with what you have.", "Follow for the next story."]
STARTS = {0: "hook", 2: "bedroom", 7: "jacket", 9: "market", 12: "warehouse", 15: "brand", 17: "reversal", 20: "outro"}
HL = {"HOODIE", "TWELVE", "MILLIONAIRE.", "BEDROOM.", "BED.", "ONLINE.", "TWENTY.", "THIRTY-FIVE.", "HOBBY.", "SOMETHING.",
      "VINTAGE", "HOURS.", "SATURDAY...", "SIX", "FIVE.", "SIXTY.", "WAREHOUSE.", "FIRST", "MORE.", "BRAND.", "FIFTY",
      "THOUSAND", "HOBBY...", "HIRING.", "MILLION.", "HAVE.", "FOLLOW", "STORY."}

if __name__ == "__main__" and sys.argv[1] == "lines":
    json.dump({"lines": LINES, "starts": sorted(STARTS)}, open("lines.json", "w")); sys.exit()

SEG = [tuple(x) for x in json.load(open(os.path.join(EP, "seg.json")))]
TOTAL = round(SEG[-1][1] + 2.0, 2)
b3.SEG = SEG; b3.TOTAL = TOTAL; b3.HL = HL; b3.CAP = b3.mkcap()
S, E = b3.S, b3.E
def frac(i, f): return S(i) + (E(i) - S(i)) * f

HOOK_LAND = frac(1, 0.55)
def Lval(t):
    if t < S(1): return keyed(t, [(frac(0, 0.6), 0), (E(0), 12)])
    if t < HOOK_LAND: return None
    if t < S(2) - 0.2: return 1100000
    if t < S(2) + 0.4: return keyed(t, [(S(2) - 0.2, 1100000), (S(2) + 0.4, 12)])
    return keyed(t, [(S(5), 12), (E(5), 79), (S(11), 79), (E(11), 4200), (S(12), 4200), (E(12), 28000),
                     (S(13), 28000), (E(13), 95000), (S(14), 95000), (E(14), 240000), (S(15), 240000), (E(15), 520000),
                     (S(16), 520000), (E(16), 780000), (S(19), 780000), (frac(19, 0.8), 1100000)])
LPK = [E(0), HOOK_LAND, E(11), E(12), E(13), E(14), E(15), E(16), frac(19, 0.8)]
CAP_ = "HER NET WORTH"
def counter_top(d, t, v=1, y=560, size=80):
    networth(d, 540, Lval(t), v, LPK, y=y, size=size, cap=CAP_)

def lena(d, soft, cx, base, s, v):
    fig2(d, soft, cx, base, s, v)
    # ponytail
    d.ellipse((cx + 26 * s, base - 300 * s, cx + 62 * s, base - 240 * s), fill=g(v))

def hoodie(d, cx, cy, s, v, fill=0):
    pts = [(-60, -110), (-25, -125), (25, -125), (60, -110), (120, -40), (95, -15), (70, -45), (70, 110), (-70, 110), (-70, -45), (-95, -15), (-120, -40)]
    d.polygon([(cx + x * s, cy + y * s) for x, y in pts], outline=g(v), fill=g(fill * v), width=max(2, int(5 * s)))
    d.arc((cx - 30 * s, cy - 150 * s, cx + 30 * s, cy - 95 * s), 0, 180, fill=g(v), width=max(2, int(5 * s)))
    d.rounded_rectangle((cx - 40 * s, cy + 20 * s, cx + 40 * s, cy + 70 * s), int(10 * s), outline=g(0.7 * v), width=max(2, int(4 * s)))

def jacket(d, cx, cy, s, v):
    pts = [(-55, -110), (0, -80), (55, -110), (115, -30), (90, -5), (65, -35), (65, 110), (-65, 110), (-65, -35), (-90, -5), (-115, -30)]
    d.polygon([(cx + x * s, cy + y * s) for x, y in pts], outline=g(v), fill=0, width=max(2, int(5 * s)))
    d.line((cx, cy - 80 * s, cx, cy + 110 * s), fill=g(v), width=max(2, int(4 * s)))
    for j in range(4): d.ellipse((cx + 10 * s - 5 * s, cy - 50 * s + j * 40 * s - 5 * s, cx + 10 * s + 5 * s, cy - 50 * s + j * 40 * s + 5 * s), fill=g(v))

def tag(d, cx, cy, s, v, txt):
    d.polygon([(cx - 70 * s, cy - 40 * s), (cx + 40 * s, cy - 40 * s), (cx + 75 * s, cy), (cx + 40 * s, cy + 40 * s), (cx - 70 * s, cy + 40 * s)], outline=g(v), fill=0, width=max(2, int(5 * s)))
    d.ellipse((cx + 32 * s, cy - 8 * s, cx + 48 * s, cy + 8 * s), outline=g(v), width=3)
    f = F(max(6, int(40 * s))); tw = d.textlength(txt, font=f)
    d.text((cx - 15 * s - tw / 2, cy - 25 * s), txt, font=f, fill=g(v))

def stamp(d, cx, cy, txt, k, rot=-0.18, size=40):
    if k <= 0: return
    sc = 1 + 1.2 * (1 - ease(k)); f = F(max(6, int(size * sc))); tw = d.textlength(txt, font=f)
    w, h = tw + 40 * sc, size * sc + 30 * sc
    c, s = math.cos(rot), math.sin(rot)
    pts = [(cx + x * c - y * s, cy + x * s + y * c) for x, y in [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]]
    d.polygon(pts, outline=g(k), width=6, fill=0)
    d.text((cx - tw / 2, cy - size * sc * 0.6), txt, font=f, fill=g(k))

def confetti(d, cx, cy, kk):
    for j in range(28):
        ang = j * 2.4; spd = 280 + (j * 37) % 220
        x = cx + math.cos(ang) * spd * kk; y = cy + math.sin(ang) * spd * kk * 0.5 + 420 * kk * kk
        if 0 < kk < 1.4: d.rectangle((x - 6, y - 6, x + 6, y + 6), fill=g(0.9 * (1 - kk / 1.4)))

# ---------------- scenes ----------------
def sc_hook(d, soft, t, T0):
    a = P(t, T0, 0.3); dots(d); counter_top(d, t, a)
    d.line((540, 700, 540, 760), fill=g(0.8 * a), width=4); d.arc((520, 680, 560, 720), 180, 360, fill=g(0.8 * a), width=4)
    d.line((440, 800, 540, 760, 640, 800), fill=g(0.8 * a), width=4)
    hoodie(d, 540, 940, 1.1, a)
    tag(d, 760, 900, 0.9, cl((t - frac(0, 0.5)) / 0.3), "$12")
    lena(d, soft, 220, GY, 0.85, a)
    if t >= HOOK_LAND:
        k = cl((t - HOOK_LAND) / 0.3)
        chip(d, 220, 880, "MILLIONAIRE", k, 30, filled=True); spot(soft, 220, k)
        confetti(d, 220, 980, t - HOOK_LAND)
    floor_(d)

def sc_bedroom(d, soft, t, T0):
    a = P(t, T0, 0.25); dots(d); counter_top(d, t, a)
    # bed
    d.rounded_rectangle((90, 1100, 760, 1170), 18, outline=g(a), width=5)
    d.line((100, 1170, 100, GY), fill=g(a), width=5); d.line((750, 1170, 750, GY), fill=g(a), width=5)
    d.rounded_rectangle((90, 980, 125, 1170), 10, outline=g(a), width=5)
    for i, x in enumerate((260, 430, 600)):
        k = cl((t - (T0 + 0.2 + i * 0.15)) / 0.3)
        if k > 0: (hoodie if i != 1 else jacket)(d, x, 1080 - 20 * eback(k), 0.45, k)
    # phone + flash
    lena(d, soft, 900, GY, 0.82, a)
    d.rounded_rectangle((800, 930, 850, 1010), 8, outline=g(a), width=4)
    for j in range(3):
        ft = frac(3, 0.15 + j * 0.3)
        fk = 1 - cl((t - ft) / 0.25) if t >= ft else 0
        if fk > 0:
            ImageDraw.Draw(soft).rectangle((0, 600, W, GY), fill=g(0.35 * fk))
            d.ellipse((815, 950, 835, 970), fill=g(fk))
    for i, txt in enumerate(["$12 SOLD", "$20 SOLD", "$35 SOLD"]):
        k = cl((t - frac(5, i * 0.33)) / 0.25)
        chip(d, 260 + i * 170, 860 - (i % 2) * 60, txt, k, 22, filled=True)
    if t > S(6) - 0.1:
        for i, (x, txt) in enumerate([(300, "CUTE HOBBY"), (560, "LOL")]):
            k = cl((t - frac(6, i * 0.35)) / 0.25)
            bubble(d, x, 760 + i * 30, txt, k)
    if t < S(4):
        label(d, 900, GY + 22, "LENA, 17", 0.7 * a, 20)
    floor_(d)

def sc_jacket(d, soft, t, T0):
    a = P(t, T0, 0.25); dots(d); counter_top(d, t, a)
    spot(soft, 540, 1.0)
    jacket(d, 540, 960, 1.3, a)
    label(d, 540, 760, "VINTAGE JACKET", 0.8 * a, 26)
    hrs = keyed(t, [(S(8), 0), (E(8) - 0.2, 3.4)])
    hh = int(hrs); mm = int((hrs - hh) * 60)
    f = F(56); s_ = "%02d:%02d" % (hh, mm); tw = d.textlength(s_, font=f)
    d.text((540 - tw / 2, 1170), s_, font=f, fill=g(0.8 * a))
    stamp(d, 540, 960, "SOLD OUT", cl((t - (E(8) - 0.25)) / 0.2), size=56)
    for i, x in enumerate((150, 930)):
        k = cl((t - (E(8) - 0.05 + i * 0.12)) / 0.2)
        if k > 0: jacket(d, x, 1000, 0.6, 0.6 * k); stamp(d, x, 1000, "SOLD", k, size=26)

def stall(d, cx, base, s, v):
    w, h = 170 * s, 230 * s
    for j in range(6):
        x0 = cx - w + j * (2 * w) / 6
        d.polygon([(x0, base - h), (x0 + 2 * w / 6, base - h), (x0 + 2 * w / 6, base - h + 50 * s), (x0, base - h + 50 * s)], fill=g(v if j % 2 == 0 else 0.15 * v), outline=g(v))
    d.line((cx - w + 10 * s, base - h + 50 * s, cx - w + 10 * s, base), fill=g(v), width=max(2, int(4 * s)))
    d.line((cx + w - 10 * s, base - h + 50 * s, cx + w - 10 * s, base), fill=g(v), width=max(2, int(4 * s)))
    d.line((cx - w, base - 90 * s, cx + w, base - 90 * s), fill=g(v), width=max(2, int(5 * s)))

def sc_market(d, soft, t, T0):
    a = P(t, T0, 0.25); dots(d); counter_top(d, t, a)
    ck = cl((t - S(10) + 0.1) / 0.3)
    if t < S(11):
        cs = eback(ck, 2.2) if ck > 0 else 0.01
        clock_face(d, 540, 860, 110 * max(0.05, cs), max(ck, 0.001), math.pi / 2, -math.pi / 2, w=5)
        if ck > 0: label(d, 540, 1000, "6:00 AM", ck, 30)
        sun = cl((t - S(9)) / 1.5)
        d.arc((780, 760 + 120 * (1 - sun), 960, 940 + 120 * (1 - sun)), 180, 360, fill=g(0.7 * a), width=5)
    for i, x in enumerate((180, 540, 900)):
        stall(d, x, GY, 0.95, (0.45 if t < S(11) else 0.3) * a)
    lena(d, soft, 540 if t >= S(11) else 360 + 200 * cl((t - S(9)) / 2.0), GY, 0.75, a)
    if t >= S(11) - 0.1:
        hoodie(d, 340, 940, 0.55, a)
        flip = cl((t - frac(11, 0.55)) / 0.25)
        tag(d, 340, 1110, 0.9, a, "$5")
        d.line((450, 1000, 600, 1000), fill=g(a), width=6); d.polygon([(600, 980), (640, 1000), (600, 1020)], fill=g(a))
        if flip > 0:
            tag(d, 760, 1000, 1.1 * eback(flip, 2.2), flip, "$60")
            ImageDraw.Draw(soft).ellipse((620, 860, 900, 1140), fill=g(0.35 * flip))
            chip(d, 760, 860, "x12", flip, 30, filled=True)

def box(d, x, y, s, v):
    d.rectangle((x - 55 * s, y - 80 * s, x + 55 * s, y), outline=g(v), width=max(2, int(4 * s)), fill=0)
    d.line((x - 55 * s, y - 55 * s, x + 55 * s, y - 55 * s), fill=g(0.6 * v), width=max(2, int(3 * s)))
    d.line((x, y - 80 * s, x, y - 55 * s), fill=g(v), width=max(2, int(4 * s)))

def sc_warehouse(d, soft, t, T0):
    a = P(t, T0, 0.25); dots(d); counter_top(d, t, a)
    span = (E(12) + 0.4) - T0
    n = 0
    for r in range(6):
        for c in range(4):
            idx = r * 4 + c
            tk = T0 + 0.1 + idx * span / 24
            k = cl((t - tk) / 0.35)
            if k <= 0: continue
            n += 1
            box(d, 560 + c * 110 + (r % 2) * 20, GY - r * 82 - (1 - ebounce(k)) * 260, 1.0, min(1, k * 3))
    lena(d, soft, 220, GY, 0.8, a)
    hk = cl((t - frac(13, 0.5)) / 0.3)
    if hk > 0:
        fig2(d, soft, 380, GY + (1 - eback(hk)) * 120, 0.7, hk)
        chip(d, 380, 900, "HIRED", hk, 24, filled=True)
    for i, x in enumerate((80, 480, 540)):
        k = cl((t - frac(14, 0.05 + i * 0.25)) / 0.3)
        if k > 0: fig2(d, soft, x, GY + (1 - eback(k)) * 120, 0.5, 0.8 * k, glow=False)
    floor_(d)

def sc_brand(d, soft, t, T0):
    a = P(t, T0, 0.25); dots(d); counter_top(d, t, a)
    k1 = eback(cl((t - frac(15, 0.35)) / 0.4), 1.6)
    s = 0.95 * max(0.01, k1)
    if k1 > 0:
        cx, base = 400, GY
        w, h = 260 * s, 380 * s
        d.rectangle((cx - w, base - h, cx + w, base), outline=g(1), width=max(2, int(5 * s)))
        d.rectangle((cx - w + 30 * s, base - h + 120 * s, cx + 30 * s, base - 30 * s), outline=g(1), width=max(2, int(4 * s)), fill=g(0.3))
        d.rectangle((cx + 70 * s, base - h + 140 * s, cx + w - 30 * s, base), outline=g(1), width=max(2, int(4 * s)))
        hoodie(d, cx - 100 * s, base - h + 260 * s, 0.4 * s, 1)
        d.rounded_rectangle((cx - 150 * s, base - h - 90 * s, cx + 150 * s, base - h - 10 * s), int(20 * s), fill=g(1))
        b2.KO[0].text((cx - 70 * s, base - h - 80 * s), "LENA", font=F(max(6, int(56 * s))), fill=255)
        ImageDraw.Draw(soft).rectangle((cx - w, base - h, cx + w, base), fill=g(0.18))
    ok = cl((t - S(16)) / 0.3)
    if ok > 0:
        for j in range(7):
            q = ((t - S(16)) * 1.3 + j / 7) % 1
            x = 660 + q * 280; y = 1050 - 140 * math.sin(q * math.pi) + (j % 3) * 30
            box(d, x, y, 0.5, 0.9 * math.sin(q * math.pi))
        chip(d, 820, 800, "50,000 ORDERS / YEAR", ok, 24, filled=True)
    lena(d, soft, 820 if ok <= 0 else 760, GY, 0.75, a)
    floor_(d)

def sc_reversal(d, soft, t, T0):
    a = P(t, T0, 0.25); dots(d)
    big = t > S(19)
    counter_top(d, t, a, y=600 if big else 560, size=110 if big else 80)
    spot(soft, 760, 0.6 + 0.6 * P(t, S(18), 0.3))
    lena(d, soft, 760, GY, 0.85, a)
    chip(d, 760, 880, "CEO", cl((t - S(18)) / 0.3), 28, filled=True)
    for i, (x, txt) in enumerate([(240, "ARE YOU HIRING?"), (440, "NEED ANYONE?")]):
        fig2(d, soft, x, GY, 0.62, 0.45 * a, glow=False)
        k = cl((t - frac(18, 0.1 + i * 0.35)) / 0.25)
        bubble(d, x, GY - 270 - i * 100, txt, k)
        if t < S(18):
            kk = cl((t - frac(17, 0.3 + i * 0.2)) / 0.25)
            label(d, x, GY - 330, "CUTE HOBBY", 0.4 * kk, 18)
    if t > frac(19, 0.8): confetti(d, 760, 980, t - frac(19, 0.8))
    floor_(d)

def sc_outro(d, soft, t, T0):
    a = P(t, T0, 0.25); dots(d)
    sc = eback(a, 2.0)
    for i, ln in enumerate(["START WITH", "WHAT YOU HAVE."]):
        f = F(max(6, int(96 * sc))); tw = d.textlength(ln, font=f)
        d.text((540 - tw / 2, 470 + i * 112 - 48 * sc), ln, font=f, fill=g(a))
    spot(soft, 540, 0.9)
    hoodie(d, 540, 1040, 0.8, a)
    chip(d, 540, 820, "+ FOLLOW", cl((t - frac(21, 0.05)) / 0.3), 34, filled=True)
    floor_(d)

SC = {"hook": sc_hook, "bedroom": sc_bedroom, "jacket": sc_jacket, "market": sc_market, "warehouse": sc_warehouse,
      "brand": sc_brand, "reversal": sc_reversal, "outro": sc_outro}
PILLS = {"hook": "PART 8 - THE HOODIE", "bedroom": "AGE 17", "jacket": "AGE 17", "market": "EVERY SATURDAY",
         "warehouse": "YEAR 2-3", "brand": "YEAR 5", "reversal": "TODAY", "outro": "QUIET COMPOUND"}
keys = sorted(STARTS); SCENES = []
for j, k in enumerate(keys):
    a0 = -0.6 if j == 0 else S(k) - 0.2  # frame 1 already fully drawn (no fade-in)
    b0 = (S(keys[j + 1]) - 0.2) if j + 1 < len(keys) else TOTAL
    SCENES.append((a0, b0, PILLS[STARTS[k]], SC[STARTS[k]]))

SHAKE = [HOOK_LAND, frac(3, 0.15), E(8) - 0.25, S(10), frac(11, 0.55), frac(13, 0.5), frac(15, 0.35), S(18), frac(19, 0.8)]
def cam(i, t):
    T0, T1 = SCENES[i][0], SCENES[i][1]
    lt = t - T0
    s = (1 + 0.14 * (1 - ease(lt / 0.5))) * (1 + 0.07 * cl(lt / (T1 - T0)))
    tx = 14 * math.sin(t * 0.9 + i); ty = 10 * math.sin(t * 0.7 + i * 2); rot = 0.7 * math.sin(t * 0.5 + i)
    for k in SHAKE:
        dt = t - k
        if 0 <= dt < 0.5:
            amp = 22 * math.exp(-dt * 8)
            tx += amp * math.sin(dt * 70); ty += amp * math.cos(dt * 55); rot += amp * 0.05 * math.sin(dt * 60)
            s *= 1 + 0.04 * math.exp(-dt * 10)
    return s, tx, ty, rot

b2.SCENES = list(SCENES); b2.cam = cam; b2.TD = 0.42
b2.TR_TYPES = ["zoom", "slide", "whip", "zoom", "slide", "whip", "zoom"]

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
