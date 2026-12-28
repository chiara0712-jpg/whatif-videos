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

# "Respect": life advice (not money) for YOU, three rules that make people respect you.
# Rule 1: show up five minutes early. Rule 2: say no in one sentence. Rule 3: phone down when someone talks.
# On-screen RESPECT meter is illustrative (0 -> 35 -> 70 -> 100 %).
LINES = ["Want people to respect you instantly? Steal these three.",
 "One. Show up five minutes early.",
 "Early people look like they run things.",
 "Two. Say no in one sentence.",
 "No long excuse. No sorry. Just no.",
 "Be honest. Who decides your yes right now?",
 "Three. Phone down when someone talks.",
 "Eyes up. They'll remember you for it.",
 "Two versions of you, one year later.",
 "Late you? Nobody waits for you.",
 "Early you? First name they call.",
 "Tonight, set your alarm ten minutes earlier.",
 "Then watch people respect you. Instantly."]
STARTS = {0: "hook", 1: "early", 3: "sayno", 5: "mirror", 6: "phone", 8: "twoyou", 11: "end"}
HL = {"RESPECT", "INSTANTLY?", "INSTANTLY.", "STEAL", "THREE.", "ONE.", "SHOW", "FIVE", "MINUTES", "EARLY.", "EARLY",
      "RUN", "THINGS.", "TWO.", "NO", "ONE", "SENTENCE.", "EXCUSE.", "SORRY.", "JUST", "NO.", "HONEST.", "DECIDES",
      "YOUR", "YES", "PHONE", "DOWN", "TALKS.", "EYES", "UP.", "REMEMBER", "VERSIONS", "YEAR", "LATE", "NOBODY",
      "WAITS", "FIRST", "NAME", "CALL.", "TONIGHT,", "ALARM", "TEN", "EARLIER.", "WATCH", "YOU."}

if __name__ == "__main__" and sys.argv[1] == "lines":
    json.dump({"lines": LINES, "starts": sorted(STARTS)}, open("lines.json", "w")); sys.exit()

SEG = [tuple(x) for x in json.load(open(os.path.join(EP, "seg.json")))]
TOTAL = round(SEG[-1][1] + 1.0, 2)
b3.SEG = SEG; b3.TOTAL = TOTAL; b3.HL = HL; b3.CAP = b3.mkcap()
S, E = b3.S, b3.E
def frac(i, f): return S(i) + (E(i) - S(i)) * f

def Rval(t):
    return keyed(t, [(frac(0, 0.9), 100), (S(1) - 0.1, 0), (frac(2, 0.4), 0), (frac(2, 0.8), 35), (frac(4, 0.6), 35),
                     (frac(4, 0.95), 70), (frac(7, 0.3), 70), (frac(7, 0.7), 100)])
RPK = [frac(0, 0.05), frac(2, 0.8), frac(4, 0.95), frac(7, 0.7), frac(12, 0.6)]
def meter(d, soft, t, v=1, cx=540, y=520, val=None, w=520):
    """RESPECT meter: big % + a segmented bar."""
    if v <= 0: return
    r = Rval(t) if val is None else val
    pk = max([math.exp(-(t - k) * 7) for k in RPK if t >= k] + [0]); sc = 1 + 0.22 * pk
    txt = "{}%".format(int(round(r))); f = F(int(80 * sc)); tw = d.textlength(txt, font=f)
    d.text((cx - tw / 2, y - (80 * sc - 80) / 2), txt, font=f, fill=g(v))
    label(d, cx, y - 40, "RESPECT", 0.65 * v, 22, 7)
    x0 = cx - w / 2; n = 20; cw = w / n; on = int(round(r / 100 * n))
    for j in range(n):
        d.rounded_rectangle((x0 + j * cw + 3, y + 104, x0 + (j + 1) * cw - 3, y + 128), 5, outline=g(v * (1 if j < on else 0.3)),
                            width=2, fill=g(v) if j < on else 0)

# --- character: YOU wears a necktie (new accessory) ---
def you(d, soft, cx, base, s, v, glow=True, sweat=0.0, eyes_up=False):
    fig2(d, soft, cx, base, s, v, glow)
    if v <= 0: return
    ty = base - 206 * s
    d.polygon([(cx - 16 * s, ty), (cx + 16 * s, ty), (cx + 8 * s, ty + 18 * s), (cx - 8 * s, ty + 18 * s)], fill=0)
    d.polygon([(cx - 8 * s, ty + 18 * s), (cx + 8 * s, ty + 18 * s), (cx + 18 * s, ty + 120 * s), (cx, ty + 142 * s), (cx - 18 * s, ty + 120 * s)], fill=0)
    d.line([(cx - 8 * s, ty + 18 * s), (cx + 8 * s, ty + 18 * s), (cx + 18 * s, ty + 120 * s), (cx, ty + 142 * s), (cx - 18 * s, ty + 120 * s), (cx - 8 * s, ty + 18 * s)],
           fill=g(0.8 * v), width=max(2, int(3 * s)))
    if sweat > 0:
        hy = base - 262 * s
        for j, dx in enumerate((-58, 62)):
            yy = hy - 10 * s + 30 * s * ((b2.CUR_T[0] * 2 + j * 0.5) % 1)
            d.ellipse((cx + dx * s - 7 * s, yy - 10 * s, cx + dx * s + 7 * s, yy + 10 * s), outline=g(v * sweat), width=max(2, int(3 * s)))

def mini(d, cx, base, s, v, look=0):
    """small background person; look = head turn toward YOU (-1 left, 1 right)."""
    if v <= 0: return
    r = 30 * s
    d.ellipse((cx - r, base - 200 * s - r, cx + r, base - 200 * s + r), outline=g(v), width=max(2, int(4 * s)), fill=0)
    if look:
        d.ellipse((cx + look * 14 * s - 5 * s, base - 205 * s, cx + look * 14 * s + 5 * s, base - 195 * s), fill=g(v))
    d.rounded_rectangle((cx - 48 * s, base - 160 * s, cx + 48 * s, base), int(40 * s), outline=g(v), width=max(2, int(4 * s)), fill=0)

def wall_clock(d, cx, cy, r, v, hm, txt=None):
    if v <= 0: return
    h, m = hm
    d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=g(v), width=6, fill=0)
    for j in range(12):
        a = j * math.pi / 6
        d.line((cx + (r - 18) * math.cos(a), cy + (r - 18) * math.sin(a), cx + (r - 8) * math.cos(a), cy + (r - 8) * math.sin(a)), fill=g(0.6 * v), width=3)
    am = math.radians(m * 6 - 90); ah = math.radians((h % 12 + m / 60) * 30 - 90)
    d.line((cx, cy, cx + 0.8 * r * math.cos(am), cy + 0.8 * r * math.sin(am)), fill=g(v), width=5)
    d.line((cx, cy, cx + 0.5 * r * math.cos(ah), cy + 0.5 * r * math.sin(ah)), fill=g(v), width=8)
    if txt: label(d, cx, cy + r + 16, txt, 0.8 * v, 24, 3)

def door(d, cx, base, v, txt, open_k=0.0):
    if v <= 0: return
    d.rectangle((cx - 100, base - 340, cx + 100, base), outline=g(v), width=6, fill=0)
    if open_k > 0:
        x = cx - 100 + 200 * (1 - 0.7 * ease(open_k))
        d.polygon([(cx - 100, base - 340), (x, base - 310), (x, base - 30), (cx - 100, base)], fill=0, outline=g(v))
        d.line([(cx - 100, base - 340), (x, base - 310), (x, base - 30), (cx - 100, base)], fill=g(v), width=5)
    label(d, cx, base - 390, txt, 0.8 * v, 24, 3)

def bubble_box(d, cx, cy, w, h, v, tail=(0, 1)):
    d.rounded_rectangle((cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), 26, outline=g(v), width=5, fill=0)
    tx = cx + tail[0] * w * 0.25
    d.polygon([(tx - 20, cy + h / 2 - 2), (tx + 20, cy + h / 2 - 2), (tx - 10, cy + h / 2 + 40)], fill=0)
    d.line([(tx - 20, cy + h / 2), (tx - 10, cy + h / 2 + 40), (tx + 20, cy + h / 2)], fill=g(v), width=5)

def eye(d, cx, cy, s, v, open_=1.0):
    if v <= 0: return
    h = 40 * s * open_
    d.chord((cx - 70 * s, cy - h, cx + 70 * s, cy + h), 0, 360, outline=g(v), width=max(2, int(5 * s)))
    if open_ > 0.3: d.ellipse((cx - 20 * s, cy - 20 * s, cx + 20 * s, cy + 20 * s), fill=g(v))

def phone(d, soft, cx, cy, s, v, face_down=0.0):
    if v <= 0: return
    w = 70 * s; h = 130 * s * (1 - 0.82 * ease(face_down))
    d.rounded_rectangle((cx - w, cy - h, cx + w, cy + h), int(min(18 * s, h)), outline=g(v), width=max(2, int(5 * s)),
                        fill=g(0.45 * v * (1 - face_down)))
    if face_down < 0.5:
        ImageDraw.Draw(soft).ellipse((cx - 150 * s, cy - 200 * s, cx + 150 * s, cy + 200 * s), fill=g(0.3 * v * (1 - 2 * face_down)))

def table(d, cx, top, v):
    if v <= 0: return
    d.line((cx - 330, top, cx + 330, top), fill=g(v), width=7)
    d.line((cx - 290, top, cx - 290, GY), fill=g(0.7 * v), width=5); d.line((cx + 290, top, cx + 290, GY), fill=g(0.7 * v), width=5)

def stamp(d, cx, cy, txt, k, s=1.0):
    if k <= 0: return
    sc = 1.8 - 0.8 * ease(k); f = F(max(8, int(40 * s * sc))); tw = d.textlength(txt, font=f)
    d.rounded_rectangle((cx - tw / 2 - 18 * sc, cy - 32 * s * sc, cx + tw / 2 + 18 * sc, cy + 32 * s * sc), int(8 * sc), outline=g(k), width=max(2, int(6 * sc)))
    d.text((cx - tw / 2, cy - 22 * s * sc), txt, font=f, fill=g(k))

def alarm(d, cx, cy, v, hm, ring=0.0):
    if v <= 0: return
    wob = 6 * math.sin(b2.CUR_T[0] * 40) * ring
    for sx in (-1, 1):
        d.ellipse((cx + sx * 80 - 38 + wob, cy - 150, cx + sx * 80 + 38 + wob, cy - 96), outline=g(v), width=6, fill=0)
    d.line((cx - 60, cy + 110, cx - 90, cy + 150), fill=g(v), width=6); d.line((cx + 60, cy + 110, cx + 90, cy + 150), fill=g(v), width=6)
    wall_clock(d, cx + wob, cy, 130, v, hm)

# ---------------- scenes ----------------
def sc_hook(d, soft, t, T0):
    dots(d); meter(d, soft, t)
    for j, x in enumerate((140, 940)):
        mini(d, x, GY, 0.9, 0.6, look=(1 if x < 540 else -1))
    for j, x in enumerate((300, 780)):
        mini(d, x, GY - 20, 0.7, 0.45, look=(1 if x < 540 else -1))
    spot(soft, 540, 1.0)
    you(d, soft, 540, GY, 1.0, 1.0)
    chip(d, 540, 760, "STEAL THESE 3", cl((t - frac(0, 0.7)) / 0.3), 34, filled=True)
    floor_(d); label(d, 540, GY + 22, "YOU", 0.8, 26)

def sc_early(d, soft, t, T0):
    a = P(t, T0, 0.25); dots(d); meter(d, soft, t, a)
    p = cl((t - frac(1, 0.2)) / (frac(1, 0.95) - frac(1, 0.2)))
    mm = 50 + int(5 * ein(p))
    wall_clock(d, 820, 820, 90, a, (8, mm), "8:{:02d}".format(mm))
    door(d, 250, GY, a, "MEETING 9:00", cl((t - frac(1, 0.1)) / 0.4))
    x = 250 + 300 * ein(p)
    you(d, soft, x, GY, 0.8, a)
    if t > S(2):
        for j in range(3):   # the others come in late and look at YOU
            k = cl((t - frac(2, 0.1) - j * 0.35) / 0.5)
            if k > 0:
                mx = 250 + 80 * ease(k) - j * 10 + (j - 1) * 30 + 520 * 0 + (j * 120 if j else 0)
                mx = 150 + j * 110 + 60 * ease(k)
                mini(d, mx, GY, 0.6, a * k, look=1)
                chip(d, mx, GY - 160, "LATE", a * k, 18)
        chip(d, x, GY - 300, "5 MIN EARLY", cl((t - frac(2, 0.3)) / 0.3) * a, 28, filled=True)
    floor_(d)

def sc_sayno(d, soft, t, T0):
    a = P(t, T0, 0.25); dots(d); meter(d, soft, t, a)
    you(d, soft, 300, GY, 0.85, a)
    mini(d, 860, GY, 0.85, a * 0.8, look=-1)
    sh = cl((t - frac(4, 0.35)) / 0.45)     # long excuse shrinks to "NO."
    lines_ = ["SORRY, I'D LOVE TO", "BUT I HAVE THIS THING", "AND MY CAT IS SICK", "AND, UM, SORRY..."]
    if sh < 1:
        h = 300 * (1 - sh) + 110 * sh; w = 600 * (1 - sh) + 220 * sh
        bubble_box(d, 470, 800, w, h, a, (-1, 1))
        for j, ln in enumerate(lines_):
            vv = a * (1 - sh) * cl((t - S(3) - 0.2 - j * 0.25) / 0.2)
            label(d, 470, 680 + j * 62, ln, vv, 26, 2)
            if t > S(4): d.line((470 - 250, 696 + j * 62, 470 + 250, 696 + j * 62), fill=g(vv * cl((t - S(4) - j * 0.15) / 0.2)), width=4)
    if sh > 0:
        h = 300 * (1 - sh) + 140 * sh; w = 600 * (1 - sh) + 260 * sh
        bubble_box(d, 470, 800, w, h, a, (-1, 1))
        f = F(int(90 * eback(sh, 2))); tw = d.textlength("NO.", font=f)
        d.text((470 - tw / 2, 800 - 62), "NO.", font=f, fill=g(a * sh))
    chip(d, 540, 1110 - 20, "ONE SENTENCE", cl((t - frac(3, 0.6)) / 0.3) * a, 28)
    floor_(d); label(d, 300, GY + 22, "YOU", 0.8 * a, 26)

def sc_mirror(d, soft, t, T0):
    a = P(t, T0, 0.25); dots(d)
    spot(soft, 540, a)
    you(d, soft, 540, GY, 0.9, a)
    asks = [(180, 720, "HELP ME MOVE?"), (860, 700, "COVER MY SHIFT?"), (200, 960, "LEND ME $50?"), (880, 960, "ONE MORE FAVOR?")]
    for j, (x, y, txt) in enumerate(asks):
        k = cl((t - S(5) - 0.15 - j * 0.3) / 0.3)
        if k <= 0: continue
        bx = x + (540 - x) * 0.05 * math.sin(t * 3 + j)
        chip(d, bx, y, txt, k * a, 22)
        yk = cl((t - S(5) - 0.45 - j * 0.3) / 0.3)
        label(d, bx, y + 34, "YES...", 0.6 * a * yk, 20, 3)
    chip(d, 540, 840, "WHO DECIDES YOUR YES?", cl((t - frac(5, 0.6)) / 0.3) * a, 30, filled=True)
    floor_(d); label(d, 540, GY + 22, "YOU", 0.8 * a, 26)

def sc_phone(d, soft, t, T0):
    a = P(t, T0, 0.25); dots(d); meter(d, soft, t, a)
    table(d, 540, GY - 100, a)
    fd = cl((t - frac(6, 0.5)) / 0.35)
    you(d, soft, 260, GY, 0.85, a)
    mini(d, 820, GY, 1.0, a * 0.85, look=-1)
    phone(d, soft, 420, GY - 100 - 75 + 68 * ease(fd), 0.5, a, fd)
    bubble_box(d, 800, 720, 170, 90, a * 0.8, (0, 1))
    for j in range(3):
        d.ellipse((760 + j * 40 - 8, 712, 760 + j * 40 + 8, 728), fill=g(a * (0.5 + 0.5 * math.sin(t * 6 + j))))
    if t > S(7):
        ek = cl((t - S(7)) / 0.3)
        eye(d, 260, 830, 0.7, a * ek, 0.4 + 0.6 * ek)
        chip(d, 540, 950, "THEY REMEMBER", cl((t - frac(7, 0.6)) / 0.3) * a, 30, filled=True)
    floor_(d); label(d, 260, GY + 22, "YOU", 0.8 * a, 26)

LX, RX = 270, 810
def sc_twoyou(d, soft, t, T0):
    a = P(t, T0, 0.25); dots(d); divider(d, a)
    chip(d, 540, 420, "ONE YEAR LATER", a, 30, filled=True)
    lk = cl((t - frac(9, 0.4)) / 0.3); rk = cl((t - frac(10, 0.3)) / 0.4)
    meter(d, soft, t, a * (0.5 + 0.5 * lk), cx=LX, y=600, val=10, w=340)
    meter(d, soft, t, a * (0.5 + 0.5 * rk), cx=RX, y=600, val=100, w=340)
    # late you: rushing, empty chairs
    for j in range(2):
        d.rounded_rectangle((LX - 150 + j * 230, GY - 120, LX - 70 + j * 230, GY - 80), 8, outline=g(0.5 * a), width=3)
        d.line((LX - 140 + j * 230, GY - 80, LX - 140 + j * 230, GY), fill=g(0.5 * a), width=3)
    you(d, soft, LX + 20 * math.sin(t * 9) * (1 - lk), GY, 0.75, a * (1 - 0.3 * lk), glow=False, sweat=1.0)
    stamp(d, LX, 880, "NOBODY WAITS", lk, 0.6)
    # early you: people turn to look
    for j, (x, lk2) in enumerate(((RX - 170, 1), (RX + 170, -1))):
        mini(d, x, GY, 0.55, a * 0.8, look=lk2)
    spot(soft, RX, a * (0.4 + 0.6 * rk))
    you(d, soft, RX, GY, 0.8, a)
    chip(d, RX, 880, "FIRST CALL", rk * a, 26, filled=True)
    floor_(d)
    label(d, LX, GY + 22, "LATE YOU", 0.8 * a, 22, 3); label(d, RX, GY + 22, "EARLY YOU", 0.8 * a, 22, 3)

def sc_end(d, soft, t, T0):
    a = P(t, T0, 0.25); dots(d)
    k12 = cl((t - S(12)) / 0.3)
    if k12 < 1:
        v = a * (1 - k12)
        chip(d, 540, 440, "TONIGHT", v, 34, filled=True)
        p = cl((t - frac(11, 0.45)) / 0.4)
        mm = 50 - int(10 * ein(p))
        alarm(d, 600, 860, v, (6, mm))
        label(d, 600, 1060, "6:{:02d}".format(mm), v, 40, 3)
        chip(d, 600, 1140, "-10 MIN", cl((t - frac(11, 0.8)) / 0.3) * v, 28, filled=True)
        you(d, soft, 220, GY, 0.7, v, glow=False)
    if k12 > 0:
        meter(d, soft, t, k12, val=100)
        for x in (140, 940):
            mini(d, x, GY, 0.9, 0.6 * k12, look=(1 if x < 540 else -1))
        for x in (300, 780):
            mini(d, x, GY - 20, 0.7, 0.45 * k12, look=(1 if x < 540 else -1))
        spot(soft, 540, k12)
        you(d, soft, 540, GY, 1.0, a * k12)
        stamp(d, 540, 790, "RESPECTED", cl((t - frac(12, 0.6)) / 0.25), 1.0)
        label(d, 540, GY + 22, "YOU", 0.8 * k12, 26)
    floor_(d)

SC = {"hook": sc_hook, "early": sc_early, "sayno": sc_sayno, "mirror": sc_mirror, "phone": sc_phone,
      "twoyou": sc_twoyou, "end": sc_end}
PILLS = {"hook": "3 RULES", "early": "RULE 1", "sayno": "RULE 2", "mirror": "BE HONEST", "phone": "RULE 3",
         "twoyou": "TWO VERSIONS OF YOU", "end": "YOUR MOVE"}
keys_ = sorted(STARTS); SCENES = []
for j, k in enumerate(keys_):
    a0 = -0.6 if j == 0 else S(k) - 0.2
    b0 = (S(keys_[j + 1]) - 0.2) if j + 1 < len(keys_) else TOTAL
    SCENES.append((a0, b0, PILLS[STARTS[k]], SC[STARTS[k]]))

SHAKE = [frac(2, 0.8), frac(4, 0.6), frac(4, 0.95), frac(7, 0.7), frac(9, 0.5), frac(10, 0.5), frac(12, 0.6)]
def cam(i, t):
    T0, T1 = SCENES[i][0], SCENES[i][1]
    lt = t - T0; p = cl(lt / (T1 - T0))
    # new camera: each scene starts low and wide, then rises to a confident eye-level close-up (hero tilt-up)
    s = 1.02 + 0.08 * ein(p)
    ty = -50 + 80 * ein(p)
    tx = 8 * math.sin(t * 1.1)
    rot = -0.8 * (1 - ein(p)) * (1 if i % 2 else -1)
    for k in SHAKE:
        dt = t - k
        if 0 <= dt < 0.5:
            amp = 22 * math.exp(-dt * 8)
            tx += amp * math.sin(dt * 70); ty += amp * math.cos(dt * 55); rot += amp * 0.05 * math.sin(dt * 60)
            s *= 1 + 0.045 * math.exp(-dt * 10)
    return s, tx, ty, rot

b2.SCENES = list(SCENES); b2.cam = cam; b2.TD = 0.38
b2.TR_TYPES = ["whip", "zoom", "slide", "whip", "zoom", "slide"]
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
