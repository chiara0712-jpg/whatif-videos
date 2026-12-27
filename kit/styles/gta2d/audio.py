"""Original beat + voice + sound effects for a gta2d episode. Run from the episode folder; reads voice.wav, chunks.json, cues.json.
cues.json: {"whoosh":[phrase...], "stop":[phrase...], "sfx":[[phrase, offset_s, kind]...]}; phrases match the start of a spoken chunk.
The tempo is nudged (100-110 bpm) so the video holds a whole number of bars and the music loops cleanly."""
import json, sys, os, numpy as np, soundfile as sf
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../..')); import musicgen as mg
SR = 48000; CH = json.load(open('chunks.json')); Q = json.load(open('cues.json'))
def st(p):
    for c in CH:
        if c[1].startswith(p): return c[2]
    raise SystemExit(f'cues.json: no phrase starts with {p!r}')
v, r = sf.read('voice.wav', dtype='float32'); v = v if v.ndim == 1 else v.mean(1)
DUR = round(len(v) / r * 30) / 30; N = int(DUR * SR); t = np.arange(N) / SR
voice = np.interp(t, np.arange(len(v)) / r, v, right=0)
bars = max(b for b in range(4, 60) if 100 <= b * 240 / DUR <= 110); BPM = bars * 240 / DUR; beat = 60 / BPM; s16 = beat / 4; print('bpm', round(BPM, 2), 'bars', bars)
rng = np.random.default_rng(Q.get('seed', 5)); mus = {k: np.zeros(N) for k in ('drum', 'bass', 'lead', 'pad')}; fx = np.zeros(N)
def put(buf, at, x, g=1.0, wrap=True):
    i = int(at * SR)
    if wrap: np.add.at(buf, (i + np.arange(len(x))) % N, x * g)
    else:
        i = max(0, i); n = min(len(x), N - i)
        if n > 0: buf[i:i + n] += x[:n] * g
T = lambda d: np.arange(int(d * SR)) / SR
hp = lambda x: np.diff(np.concatenate([[0], x])); hz = lambda m: 440 * 2 ** ((m - 69) / 12)
k_ = T(.38); kick = np.sin(2 * np.pi * (46 * k_ + 9 * (1 - np.exp(-k_ * 28)))) * np.exp(-k_ * 8.5) + .25 * np.exp(-k_ * 300)
c_ = T(.2); nz = rng.standard_normal(len(c_)); clap = hp(nz) * (np.exp(-c_ * 26) + .7 * np.exp(-np.abs(c_ - .012) * 260) + .7 * np.exp(-np.abs(c_ - .024) * 260)) * .55
h_ = T(.05); hat = hp(hp(rng.standard_normal(len(h_)))) * np.exp(-h_ * 90) * .3; o_ = T(.22); ohat = hp(hp(rng.standard_normal(len(o_)))) * np.exp(-o_ * 16) * .22
R0 = Q.get('root', 57)  # A3
CHORD = [(0, 3, 7), (-4, 0, 3), (3, 7, 10), (-2, 2, 5)]  # i VI III VII
# the earworm: (step, length in 16ths, semitones above the root an octave up)
MEL = [[(0, 3, 7), (3, 3, 7), (6, 2, 5), (8, 2, 3), (10, 2, 5), (12, 3, 7)], [(0, 3, 8), (3, 3, 7), (6, 2, 3), (8, 2, 0), (10, 4, 3)],
       [(0, 3, 7), (3, 3, 7), (6, 2, 10), (8, 2, 7), (10, 2, 5), (12, 3, 3)], [(0, 3, 5), (3, 3, 5), (6, 2, 7), (8, 2, 5), (10, 2, 2), (12, 3, -2)]]
def lead(f, d):
    x = T(d + .25); e = np.minimum(1, x / .004) * np.exp(-x * 5.5); w = 2 * np.pi * f * x
    return e * (np.sin(w + 1.6 * np.exp(-x * 14) * np.sin(2 * w)) + .35 * np.sin(2 * w) * np.exp(-x * 9) + .2 * np.sin(4.01 * w) * np.exp(-x * 24))
for b in range(bars):
    t0 = b * 4 * beat; ch = CHORD[b % 4]; last = b % 4 == 3; thin = b % 8 in (4, 5)
    for s in (0, 6, 8, 11): put(mus['drum'], t0 + s * s16, kick, .95 if s in (0, 8) else .6)
    for s in (4, 12): put(mus['drum'], t0 + s * s16, clap, .8)
    for s in range(0, 16, 2): put(mus['drum'], t0 + s * s16 + (.012 if s % 4 else 0), hat, .8 if s % 4 else .5)
    put(mus['drum'], t0 + 14 * s16, ohat, .8)
    if last: [put(mus['drum'], t0 + (13 + i / 2) * s16, hat, .4 + .1 * i) for i in range(6)]
    for s, l in ((0, 3), (3, 3), (6, 2), (8, 3), (11, 3), (14, 2)):
        x = T(l * s16 * .95); f = hz(R0 - 24 + ch[0] + (12 if s == 14 else 0)); e = np.minimum(1, x / .004) * np.minimum(1, (x[-1] - x) / .02 + 1e-6) * np.exp(-x * 2.2)
        put(mus['bass'], t0 + s * s16, e * np.tanh(1.8 * (np.sin(2 * np.pi * f * x) + .35 * np.sin(4 * np.pi * f * x))), .55)
    for s in (2, 6, 10, 14):  # off-beat chord stabs
        x = T(.2); put(mus['pad'], t0 + s * s16, sum(np.sin(2 * np.pi * hz(R0 + c) * x) + .4 * np.sin(4 * np.pi * hz(R0 + c) * x) for c in ch) * np.exp(-x * 17) * np.minimum(1, x / .003), .16)
    for s, l, m in MEL[b % 4]:
        f = hz(R0 + 12 + m)
        put(mus['lead'], t0 + s * s16, lead(f, l * s16), .34 if not thin else .2)
        n = int(.9 * SR); put(mus['lead'], t0 + s * s16, mg._ks(f, n, .996, .5, seed=b * 31 + s), .3)   # plucked double
        if not thin: put(mus['lead'], t0 + s * s16, lead(2 * f, l * s16), .1)
ph = (t % beat) / beat; side = .55 + .45 * np.minimum(1, ph * 3.2)
wet = mg._reverb(mus['lead'], .9, .2, 3); m = mus['drum'] * .85 + mus['bass'] * side + (wet[:N] + mus['pad']) * side
m /= np.abs(m).max()
gate = np.ones(N)  # full stops: the beat cuts out under a punch word, then drops back in
for p in Q.get('stop', []):
    a = int((st(p) - .03) * SR); b = int((st(p) + .42) * SR); gate[a:b] = 0
gate = np.convolve(gate, np.ones(480) / 480, 'same'); m *= gate
noise = lambda d, k: np.convolve(rng.standard_normal(int(d * SR)), np.ones(k) / k, 'same')
def SFX(kind):
    if kind == 'whoosh': x = T(.36); return noise(.36, 26)[:len(x)] * np.sin(np.pi * x / .36) ** 2 * 1.5
    if kind == 'pop': x = T(.11); return np.sin(2 * np.pi * (420 * x + 4200 * x * x)) * np.exp(-x * 34) * .6
    if kind == 'hit': x = T(.7); return (np.sin(2 * np.pi * (62 * x + 5 * (1 - np.exp(-x * 30)))) * np.exp(-x * 6) + noise(.7, 5)[:len(x)] * np.exp(-x * 22) * .8) * .9
    if kind == 'ting': x = T(.9); return (np.sin(2 * np.pi * 2093 * x) + .5 * np.sin(2 * np.pi * 3520 * x)) * np.exp(-x * 7) * .3
    if kind == 'coin': x = T(.5); f = np.where(x < .08, 988, 1319); return np.sign(np.sin(2 * np.pi * f * x)) * np.exp(-x * 7) * .16
    if kind == 'buzz': x = T(.32); return np.tanh(3 * np.sin(2 * np.pi * 112 * x)) * np.minimum(1, (x[-1] - x) / .05) * .34
    if kind == 'snap': x = T(.09); return noise(.09, 2)[:len(x)] * np.exp(-x * 60) * 1.5
    if kind == 'riser': x = T(.6); return noise(.6, 9)[:len(x)] * (x / .6) ** 2.5 * 1.1
    if kind == 'stack': out = np.zeros(int(1.45 * SR)); [out.__setitem__(slice(int(i * .057 * SR), int(i * .057 * SR) + 2400), out[int(i * .057 * SR):int(i * .057 * SR) + 2400] + np.sin(2 * np.pi * (240 + 22 * i) * np.arange(2400) / SR) * np.exp(-np.arange(2400) / SR * 70) * .5) for i in range(23)]; return out
    raise SystemExit(f'unknown sfx {kind!r}')
for p in Q.get('whoosh', []): put(fx, max(0, st(p) - .06), SFX('whoosh'), 1, False)
for p, off, kind in Q.get('sfx', []): put(fx, (DUR if p == 'END' else st(p)) + off, SFX(kind), 1, False)
env = np.convolve(np.abs(voice), np.ones(3600) / 3600, 'same'); duck = 1 - .30 * np.clip(env / (np.percentile(env, 90) + 1e-9), 0, 1)
voice = voice / np.abs(voice).max(); mix = voice * .95 + m * duck * .60 + fx * .36
mix = np.tanh(mix * 1.15) / np.tanh(1.15 * max(1, np.abs(mix).max())); sf.write('mix.wav', np.stack([mix * .92] * 2, 1), SR); sf.write('music.wav', m * .9, SR); json.dump({'beat': beat}, open('music.json', 'w')); print('ok', DUR)
