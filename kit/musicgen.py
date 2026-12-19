"""Original procedural music bed: pulsing bass, plucked arpeggio, pad, reverb, rising intensity."""
import numpy as np

SR = 48000

def _note(m):  # midi -> Hz
    return 440.0 * 2 ** ((m - 69) / 12)

def _saw(f, n, harm=12):
    t = np.arange(n) / SR; x = np.zeros(n)
    for k in range(1, harm + 1):
        if f * k > 9000: break
        x += np.sin(2 * np.pi * f * k * t) / k
    return x

def _reverb(x, secs=1.4, mix=0.25, seed=1):
    rng = np.random.default_rng(seed); n = int(secs * SR)
    ir = rng.standard_normal(n) * np.exp(-np.arange(n) / SR * 4.5); ir[0] = 0
    L = len(x) + n; F = 1 << (L - 1).bit_length()
    wet = np.fft.irfft(np.fft.rfft(x, F) * np.fft.rfft(ir, F), F)[:len(x)]
    wet *= np.abs(x).max() / (np.abs(wet).max() + 1e-9)
    return x * (1 - mix) + wet * mix

def make(dur, bpm=100, root=57, prog=((0, 3, 7), (-4, 0, 3), (-9, -5, 0), (-2, 2, 5)), rise=(0.45, 1.0), seed=3):
    """root: midi of tonic. prog: chord tones relative to root. rise: intensity at start/end."""
    N = int(dur * SR); out = np.zeros(N); beat = 60 / bpm; bar = 4 * beat
    inten = np.linspace(rise[0], rise[1], N)
    nb = int(dur / bar) + 1
    for b in range(nb):
        ch = prog[b % len(prog)]; t0 = b * bar
        # pad
        s = int(t0 * SR); n = min(int((bar + 0.3) * SR), N - s)
        if n <= 0: break
        tt = np.arange(n) / SR; env = np.minimum(1, tt / 0.4) * np.minimum(1, (bar + 0.3 - tt) / 0.4)
        for iv in ch:
            f = _note(root + iv)
            out[s:s + n] += 0.05 * env * (np.sin(2 * np.pi * f * tt) + 0.35 * np.sin(2 * np.pi * 2.003 * f * tt) + 0.2 * np.sin(2 * np.pi * f * 0.5 * tt))
        # bass 8ths
        for i in range(8):
            st = t0 + i * beat / 2; si = int(st * SR); n = int(beat / 2 * SR * 0.9)
            if si + n > N: continue
            tt = np.arange(n) / SR; e = np.exp(-tt * 7) * np.minimum(1, tt / 0.004)
            out[si:si + n] += 0.11 * e * _saw(_note(root - 24 + ch[0]), n, 6)
        # arpeggio 16ths
        pat = [0, 1, 2, 1, 2, 0, 1, 2]
        for i in range(16):
            st = t0 + i * beat / 4; si = int(st * SR); n = int(0.35 * SR)
            if si + n > N: continue
            iv = ch[pat[i % 8]] + (12 if (i // 8) % 2 else 0)
            tt = np.arange(n) / SR; e = np.exp(-tt * 14) * np.minimum(1, tt / 0.002)
            f = _note(root + 12 + iv)
            out[si:si + n] += 0.045 * e * (np.sin(2 * np.pi * f * tt) + 0.5 * np.sin(2 * np.pi * 2 * f * tt) + 0.25 * np.sin(2 * np.pi * 3 * f * tt))
        # kick on beats + soft clap on 2 & 4
        for i in range(4):
            si = int((t0 + i * beat) * SR); n = int(0.4 * SR)
            if si + n > N: continue
            tt = np.arange(n) / SR
            out[si:si + n] += 0.22 * np.sin(2 * np.pi * (48 + 70 * np.exp(-tt * 30)) * tt) * np.exp(-tt * 9)
            if i % 2 == 1:
                rng = np.random.default_rng(seed + b * 4 + i); m = int(0.15 * SR)
                c = rng.standard_normal(m) * np.exp(-np.arange(m) / SR * 30); c = np.diff(np.concatenate([[0], c]))
                out[si:si + m] += 0.06 * c
    out *= inten
    # sidechain pump on beats
    t = np.arange(N) / SR; ph = (t % beat) / beat
    out *= 0.72 + 0.28 * np.minimum(1, ph * 4)
    out = _reverb(out, mix=0.22, seed=seed)
    return (out / (np.abs(out).max() + 1e-9) * 0.9).astype(np.float32)


def make_lofi(dur, bpm=80, root=53, prog=((0, 4, 7, 11), (-3, 0, 4, 7), (2, 5, 9, 12), (-5, -1, 2, 5)), seed=5, rise=(0.8, 1.0)):
    """Warm lo-fi / chill bed: soft e-piano chords, round bass, swung hats, brushed snare."""
    rng = np.random.default_rng(seed); N = int(dur * SR); out = np.zeros(N); beat = 60 / bpm; bar = 4 * beat
    for b in range(int(dur / bar) + 1):
        ch = prog[b % len(prog)]; t0 = b * bar
        for hit, ln in ((0, 1.6), (2.5, 1.3)):      # e-piano stabs (beat 1 and the "and" of 3)
            si = int((t0 + hit * beat) * SR); n = min(int(ln * beat * SR), N - si)
            if n <= 0: continue
            tt = np.arange(n) / SR; env = np.exp(-tt * 2.2) * np.minimum(1, tt / 0.01)
            trem = 1 + 0.12 * np.sin(2 * np.pi * 5.2 * tt)
            for iv in ch:
                f = _note(root + 12 + iv) * (1 + rng.uniform(-0.002, 0.002))
                out[si:si + n] += 0.05 * env * trem * (np.sin(2 * np.pi * f * tt) + 0.25 * np.sin(2 * np.pi * 2 * f * tt) * np.exp(-tt * 6) + 0.1 * np.sin(2 * np.pi * 3 * f * tt) * np.exp(-tt * 9))
        for hit in (0, 1.5, 2, 3.5):                # round sine bass
            si = int((t0 + hit * beat) * SR); n = min(int(0.9 * beat * SR), N - si)
            if n <= 0: continue
            tt = np.arange(n) / SR; f = _note(root - 12 + ch[0] + (7 if hit in (1.5, 3.5) else 0))
            out[si:si + n] += 0.16 * np.sin(2 * np.pi * f * tt) * np.exp(-tt * 3) * np.minimum(1, tt / 0.01)
        for i in range(4):                          # soft kick 1 & 3, brushed snare 2 & 4
            si = int((t0 + i * beat) * SR); n = min(int(0.35 * SR), N - si)
            if n <= 0: continue
            tt = np.arange(n) / SR
            if i % 2 == 0: out[si:si + n] += 0.2 * np.sin(2 * np.pi * (50 + 40 * np.exp(-tt * 25)) * tt) * np.exp(-tt * 10)
            else:
                x = rng.standard_normal(n) * np.exp(-tt * 18); x = np.convolve(x, np.ones(6) / 6, 'same'); out[si:si + n] += 0.07 * x
        for i in range(8):                          # swung hats
            sw = 0.0 if i % 2 == 0 else 0.11 * beat
            si = int((t0 + i * beat / 2 + sw) * SR); n = min(int(0.05 * SR), N - si)
            if n <= 0: continue
            x = rng.standard_normal(n) * np.exp(-np.arange(n) / SR * 80); x = np.diff(np.concatenate([[0], x]))
            out[si:si + n] += (0.035 if i % 2 == 0 else 0.022) * x
    out *= np.linspace(rise[0], rise[1], N)
    # gentle low-pass for warmth
    k = np.exp(-np.arange(40) / 8); out = np.convolve(out, k / k.sum(), 'same')
    out = _reverb(out, secs=1.8, mix=0.2, seed=seed)
    return (out / (np.abs(out).max() + 1e-9) * 0.9).astype(np.float32)


def _ks(f, n, decay=0.996, bright=0.5, seed=0):
    """Karplus-Strong plucked string (lute-like)."""
    rng = np.random.default_rng(seed); p = max(2, int(SR / f))
    buf = rng.uniform(-1, 1, p); buf = np.convolve(buf, [bright, 1 - bright], 'same')
    out = np.empty(n); i = 0
    while i < n:                       # vectorised per period
        m = min(p, n - i); out[i:i + m] = buf[:m]
        nb = decay * 0.5 * (buf + np.roll(buf, -1)); buf = nb; i += m
    return out

def make_medieval(dur, bpm=76, root=50, bright_at=None, seed=9):
    """Plucked lute, drone and frame drum in D minor (dorian colour); lifts to major after bright_at."""
    rng = np.random.default_rng(seed); N = int(dur * SR); out = np.zeros(N); beat = 60 / bpm; bar = 4 * beat
    t = np.arange(N) / SR
    # drone: soft bowed fifth with slow swell
    for f, g in ((_note(root - 12), 0.07), (_note(root - 5), 0.045)):
        out += g * (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * 2 * f * t) + 0.12 * np.sin(2 * np.pi * 3 * f * t)) * (0.75 + 0.25 * np.sin(2 * np.pi * t / 7))
    minor = [(0, 3, 7, 10), (-2, 2, 5, 9), (-4, 0, 3, 7), (-5, -2, 2, 5)]
    major = [(0, 4, 7, 12), (-5, -1, 2, 7), (-3, 0, 4, 9), (0, 4, 7, 11)]
    pat = [0, 2, 1, 3, 2, 1, 3, 2]
    for b in range(int(dur / bar) + 1):
        t0 = b * bar
        lift = bright_at is not None and t0 >= bright_at - 0.01
        ch = (major if lift else minor)[b % 4]
        for i in range(8):
            st = t0 + i * beat / 2 + rng.uniform(-0.008, 0.008); si = max(0, int(st * SR)); n = min(int(1.4 * SR), N - si)
            if n <= 0: continue
            f = _note(root + 12 + ch[pat[i]]); x = _ks(f, n, 0.9965, 0.45, seed=b * 8 + i)
            out[si:si + n] += (0.16 if i % 2 == 0 else 0.11) * x
        # melody note on beats 1 and 3 an octave up
        for i in (0, 4):
            si = int((t0 + i * beat / 2) * SR); n = min(int(1.8 * SR), N - si)
            if n <= 0: continue
            f = _note(root + 24 + ch[(b + i) % 4]); out[si:si + n] += 0.09 * _ks(f, n, 0.998, 0.6, seed=99 + b * 2 + i)
        # frame drum: boom . tak . boom boom tak .
        for pos, kind in ((0, 'b'), (1, 't'), (2, 'b'), (2.5, 'b'), (3, 't')):
            si = int((t0 + pos * beat) * SR); n = min(int(0.4 * SR), N - si)
            if n <= 0: continue
            tt = np.arange(n) / SR
            if kind == 'b': x = np.sin(2 * np.pi * (70 + 40 * np.exp(-tt * 20)) * tt) * np.exp(-tt * 9)
            else: x = rng.standard_normal(n) * np.exp(-tt * 28); x = np.convolve(x, np.ones(8) / 8, 'same')
            out[si:si + n] += (0.22 if kind == 'b' else 0.09) * (0.6 if lift else 1.0) * x
    out = _reverb(out, secs=2.2, mix=0.28, seed=seed)
    return (out / (np.abs(out).max() + 1e-9) * 0.9).astype(np.float32)
