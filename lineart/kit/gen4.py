"""Smooth voiceover: one Kokoro pass per scene (natural prosody across lines), soft-edged joins,
then line timings found from the audio itself (the n-1 longest pauses inside each scene)."""
import sys, os, json, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro

k = Kokoro(os.path.expanduser("~/kokoro/kokoro.onnx"), os.path.expanduser("~/kokoro/voices.bin"))
cfg = json.load(open(sys.argv[1])); LINES, starts = cfg["lines"], sorted(cfg["starts"])
tts = cfg.get("tts", LINES)
voice, speed, outdir = sys.argv[2], float(sys.argv[3]), sys.argv[4]
if "," in voice or ":" in voice:  # blend, e.g. "af_heart:0.6,af_bella:0.4"
    import numpy as _np
    _parts = [p.split(":") for p in voice.split(",")]
    voice = sum(k.get_voice_style(n) * float(w) for n, w in _parts).astype(_np.float32)
SR = 24000
groups = []
for j, s0 in enumerate(starts):
    e0 = starts[j + 1] if j + 1 < len(starts) else len(LINES)
    groups.append(list(range(s0, e0)))

def soft_trim(x):
    env = np.abs(x)
    idx = np.where(env > 0.003)[0]
    a = max(0, idx[0] - int(0.04 * SR)); b = min(len(x), idx[-1] + int(0.18 * SR))
    y = x[a:b].copy()
    f = int(0.012 * SR); y[:f] *= np.linspace(0, 1, f); y[-f:] *= np.linspace(1, 0, f)
    return y

def rms_env(x, win=0.01):
    n = int(win * SR); m = len(x) // n
    return np.sqrt((x[: m * n].reshape(m, n) ** 2).mean(1)), n

out = [np.zeros(int(0.08 * SR), np.float32)]; t = 0.08; seg = [None] * len(LINES)
for gi, grp in enumerate(groups):
    text = " ".join(tts[i] for i in grp)
    x, sr = k.create(text, voice=voice, speed=speed, lang="en-us")
    x = soft_trim(x.astype(np.float32))
    env, n = rms_env(x)
    thr = max(env.max() * 0.02, 1e-4)
    silent = env < thr
    runs = []; i = 0
    while i < len(silent):
        if silent[i]:
            j = i
            while j < len(silent) and silent[j]: j += 1
            if i > 0 and j < len(silent): runs.append((j - i, i, j))
            i = j
        else: i += 1
    need = len(grp) - 1
    L = [len(tts[i]) + 6 for i in grp]; tot = sum(L); acc = 0; expected = []
    for q in L[:-1]:
        acc += q; expected.append(len(env) * acc / tot)
    cand = [r for r in runs if r[0] >= 4]
    cuts = []; lo = 0
    for k_, e in enumerate(expected):
        best = None; bs = -1e9
        for r in cand:
            mid = (r[1] + r[2]) / 2
            if r[1] <= lo: continue
            remaining = need - k_ - 1
            score = r[0] * 1.0 - abs(mid - e) * 1.6
            if score > bs: bs, best = score, r
        if best is None:
            c = int(e); best = (0, c, c)
        cuts.append(best); lo = best[2]
    bounds = [0] + [c[1] for c in cuts] + [len(env)]
    starts_ = [0] + [c[2] for c in cuts]
    for li, gidx in enumerate(grp):
        a = t + starts_[li] * n / SR
        b = t + bounds[li + 1] * n / SR
        seg[gidx] = [round(a, 3), round(b, 3), LINES[gidx]]
    out.append(x); t += len(x) / SR
    if gi < len(groups) - 1:
        out.append(np.zeros(int(0.32 * SR), np.float32)); t += 0.32
tail = 2.0
out.append(np.zeros(int(tail * SR), np.float32))
sf.write(outdir + "/voice.wav", np.concatenate(out), SR)
json.dump(seg, open(outdir + "/seg.json", "w"))
print("speech ends", round(t, 2), "file", round(t + tail, 2))
