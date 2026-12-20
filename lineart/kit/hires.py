"""Native 2x (4K 2160x3840) raster pipeline for the line-art engine.
Scenes keep drawing in 1080x1920 logical coordinates; SD scales every primitive."""
import math, os, subprocess
import numpy as np, cv2
from PIL import Image, ImageDraw
import build2 as b2, build3 as b3

K = 2
W1, H1 = 1080, 1920
W2, H2 = W1 * K, H1 * K
FPS = 30

class SD:
    def __init__(self, img):
        self.d = ImageDraw.Draw(img); self._image = img
    @staticmethod
    def _xy(xy):
        if len(xy) and isinstance(xy[0], (list, tuple)):
            return [(p[0] * K, p[1] * K) for p in xy]
        return [v * K for v in xy]
    @staticmethod
    def _kw(kw):
        if kw.get("width"): kw["width"] = max(1, int(round(kw["width"] * K)))
        return kw
    def line(self, xy, **kw): self.d.line(self._xy(xy), **self._kw(kw))
    def ellipse(self, xy, **kw): self.d.ellipse(self._xy(xy), **self._kw(kw))
    def rectangle(self, xy, **kw): self.d.rectangle(self._xy(xy), **self._kw(kw))
    def rounded_rectangle(self, xy, radius=0, **kw):
        self.d.rounded_rectangle(self._xy(xy), radius * K, **self._kw(kw))
    def polygon(self, xy, **kw): self.d.polygon(self._xy(xy), **self._kw(kw))
    def chord(self, xy, start, end, **kw): self.d.chord(self._xy(xy), start, end, **self._kw(kw))
    def arc(self, xy, start, end, **kw): self.d.arc(self._xy(xy), start, end, **self._kw(kw))
    def point(self, xy, fill=None):
        x, y = xy; self.d.rectangle((x * K, y * K, x * K + K - 1, y * K + K - 1), fill=fill)
    def text(self, xy, text, font=None, fill=None, **kw):
        self.d.text((xy[0] * K, xy[1] * K), text, font=b2.F(max(6, int(round(font.size * K)))), fill=fill)
    def textlength(self, text, font=None): return self.d.textlength(text, font=font)

def glow2(img, k1=0.85, k2=0.6):
    a = np.asarray(img, np.uint8)
    small = cv2.resize(a, (W1 // 2, H1 // 2), interpolation=cv2.INTER_AREA)
    g1 = cv2.resize(cv2.GaussianBlur(small, (0, 0), 4), (W2, H2), interpolation=cv2.INTER_LINEAR)
    g2 = cv2.resize(cv2.GaussianBlur(small, (0, 0), 16), (W2, H2), interpolation=cv2.INTER_LINEAR)
    return a.astype(np.float32) / 255 + g1.astype(np.float32) * (k1 / 255) + g2.astype(np.float32) * (k2 / 255)

def render_raw(i, t):
    b2.CUR_T[0] = t
    T0, T1, ptxt, fn = b2.SCENES[i]
    im = Image.new("L", (W2, H2), 0); soft = Image.new("L", (W1, H1), 0); ko = Image.new("L", (W2, H2), 0)
    d = SD(im); b2.KO[0] = SD(ko)
    fn(d, soft, t, T0)
    b2.pill(d, ptxt, b2.P(t, T0 + 0.15, 0.45))
    lum = glow2(im)
    sm = cv2.resize(np.asarray(soft, np.uint8), (W1 // 4, H1 // 4), interpolation=cv2.INTER_AREA)
    sm = cv2.resize(cv2.GaussianBlur(sm, (0, 0), 10), (W2, H2), interpolation=cv2.INTER_LINEAR)
    lum += sm.astype(np.float32) / 255
    np.minimum(lum, 1, out=lum)
    lum *= 1 - np.asarray(ko, np.float32) * (0.97 / 255)
    return lum

def render_scene(i, t, extra=(1, 0, 0, 0)):
    s, tx, ty, rot = b2.cam(i, t)
    es, etx, ety, erot = extra
    M = cv2.getRotationMatrix2D((W2 / 2, H2 / 2), -(rot + erot), s * es)
    M[0, 2] += (tx + etx) * K; M[1, 2] += (ty + ety) * K
    return cv2.warpAffine(render_raw(i, t), M, (W2, H2), flags=cv2.INTER_LINEAR, borderValue=0)

def mblur(arr, r, axis):
    r = int(r * K)
    if r < 3: return arr
    return cv2.blur(arr, (2 * r + 1, 1) if axis == 1 else (1, 2 * r + 1))

def scene_frame(t):
    SC = b2.SCENES; TD = b2.TD
    for j in range(1, len(SC)):
        bnd = SC[j][0]
        if bnd - TD / 2 <= t < bnd + TD / 2:
            u = (t - (bnd - TD / 2)) / TD; k = b2.ein(u); speed = math.sin(u * math.pi)
            typ = b2.TR_TYPES[(j - 1) % len(b2.TR_TYPES)]
            if typ == "slide":
                A = render_scene(j - 1, t, (1, -W1 * k, 0, -3 * k)); B = render_scene(j, t, (1, W1 * (1 - k), 0, 3 * (1 - k)))
                out = mblur(np.maximum(A, B), 70 * speed, 1)
            elif typ == "whip":
                A = render_scene(j - 1, t, (1, 0, -H1 * k, 0)); B = render_scene(j, t, (1, 0, H1 * (1 - k), 0))
                out = mblur(np.maximum(A, B), 90 * speed, 0)
            else:
                A = render_scene(j - 1, t, (1 + 2.2 * k * k, 0, 0, 6 * k)); B = render_scene(j, t, (0.55 + 0.45 * b2.ease(u), 0, 0, -6 * (1 - k)))
                out = A * (1 - k) + B * k
            return np.clip(out * (1 + 0.18 * speed), 0, 1)
    for i, (T0, T1, _, _) in enumerate(SC):
        if T0 <= t < T1 or i == len(SC) - 1:
            return render_scene(i, t)

def caption(t):
    P, cl, eback, g, F = b2.P, b2.cl, b3.eback, b2.g, b2.F
    for a, b, s in b3.CAP:
        if a - 0.05 <= t < b:
            vout = 1 - P(t, b - 0.1, 0.1)
            im = Image.new("L", (W2, H2), 0); d = SD(im)
            box = Image.new("L", (W2, H2), 0); bd = SD(box)
            ko = Image.new("L", (W2, H2), 0); kd = SD(ko)
            size = 84; f = F(size)
            while d.textlength(s, font=f) > 900: size -= 3; f = F(size)
            words = s.split(" "); spw = d.textlength(" ", font=f) + 14
            wl = [d.textlength(w, font=f) for w in words]
            x = W1 / 2 - (sum(wl) + spw * (len(words) - 1)) / 2
            cy = 1480; n = len(words)
            for i, (w, L) in enumerate(zip(words, wl)):
                ta = a - 0.05 + (b - a) * 0.6 * i / max(1, n)
                k = cl((t - ta) / 0.16)
                if k > 0:
                    sc = eback(k, 2.6); fs = max(6, int(size * sc)); ff = F(fs)
                    tw = d.textlength(w, font=ff); tx = x + L / 2 - tw / 2; ty = cy - fs / 2 - (1 - k) * 24
                    v = min(1, k * 2) * vout
                    if w in b3.HL:
                        bd.rounded_rectangle((tx - 14, ty - 6, tx + tw + 14, ty + fs * 1.05), 14, fill=g(v))
                        kd.text((tx, ty - fs * 0.12), w, font=ff, fill=g(v))
                    else:
                        d.text((tx, ty - fs * 0.12), w, font=ff, fill=g(v))
                x += L + spw
            lum = glow2(im, 0.4, 0.3) + glow2(box, 0.5, 0.3)
            kom = np.asarray(ko, np.float32) / 255; boxa = np.asarray(box, np.float32) / 255
            lum = np.clip(lum, 0, 1) * (1 - kom)
            return lum, np.clip(np.maximum(lum, boxa), 0, 1)
    return None

_ST = {}
def statics():
    if not _ST:
        s1 = b2.statics()
        up = lambda a: cv2.resize(a.astype(np.float32), (W2, H2), interpolation=cv2.INTER_LINEAR)
        rng = np.random.default_rng(5)
        _ST.update(st=up(s1["st"]), vig=up(s1["vig"]), bg=up(s1["bg"]),
                   grains=[rng.normal(0, 0.011, (H2, W2)).astype(np.float32) for _ in range(4)])
    return _ST

def particles(t):
    im = Image.new("L", (W2, H2), 0); d = SD(im)
    for x0, y0, sp, r, v in b2.PARTS:
        y = (y0 - t * sp) % H1; x = x0 + 20 * math.sin(t * 0.5 + y0)
        d.ellipse((x - r, y - r, x + r, y + r), fill=b2.g(v))
    return cv2.GaussianBlur(np.asarray(im, np.uint8), (0, 0), 3).astype(np.float32) / 255

def frame(fi):
    t = fi / FPS; S = statics()
    out = np.maximum(S["bg"] + np.roll(S["st"], int(-t * 20) % H2, axis=0) * (0.25 + 0.15 * math.sin(t * 1.7)), scene_frame(t))
    np.maximum(out, particles(t), out=out)
    c = caption(t)
    if c is not None: out = out * (1 - c[1]) + c[0] * c[1]
    fade = 1 - b2.P(t, b3.TOTAL - 0.8, 0.8)
    out = out * S["vig"] * fade + S["grains"][fi % 4]
    return (np.clip(out, 0, 1) * 255).astype(np.uint8)

def render_chunk(args):
    ci, f0, f1 = args
    tmp = f"k{ci:02d}.tmp.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "gray", "-s", f"{W2}x{H2}",
        "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-profile:v", "high",
        "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    for fi in range(f0, f1): p.stdin.write(frame(fi).tobytes())
    p.stdin.close()
    if p.wait() == 0: os.replace(tmp, f"k{ci:02d}.mp4")
    return ci
