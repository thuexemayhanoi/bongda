"""Music beds and small sounds of the explainer films, made here note by note.  lib(A, film) -> the sounds engine/tallsound.py mixes.

Every bed is a loop of 16 bars with its own tempo, chords and band; a film names one in its head (music: curious) and may change it
with a line "! noir" in the script.   python3 engine/tunes.py <name> out.wav   to hear one
"""
import os, sys
import numpy as np

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path[:0] = [ROOT]
from engine.sound import SR, band, whistle

T = lambda d: np.arange(int(d * SR)) / SR
hz = lambda n: 440 * 2 ** ((n - 69) / 12)
R = np.random.default_rng(11)


def env(t, a=0.004, k=6.0):
    return np.minimum(1, t / a) * np.exp(-t * k)


def pluck(n, d=0.6, k=7.0, b=0.45):
    t, f = T(d), hz(n)
    return (np.sin(2 * np.pi * f * t) + b * np.sin(4 * np.pi * f * t) * np.exp(-t * 10) + 0.2 * np.sin(6 * np.pi * f * t) * np.exp(-t * 18)) * env(t, 0.003, k)


def marimba(n, d=0.5):
    t, f = T(d), hz(n)
    return (np.sin(2 * np.pi * f * t) * np.exp(-t * 8) + 0.5 * np.sin(2 * np.pi * 3.93 * f * t) * np.exp(-t * 26) + 0.14 * np.sin(2 * np.pi * 9.2 * f * t) * np.exp(-t * 60)) * np.minimum(1, t / 0.002)


def string(n, d=0.9, damp=0.5, seed=1):
    "a plucked string (Karplus-Strong)"
    N = int(SR / hz(n))
    q = np.random.default_rng(seed * 7 + n).uniform(-1, 1, N)
    q = np.convolve(np.pad(q, 3, "wrap"), np.ones(4) / 4, "same")[3:-3]
    o, m = np.empty(int(d * SR)), int(d * SR)
    for i in range(0, m, N):
        o[i : i + N] = q[: min(N, m - i)]
        q = (damp * q + (1 - damp) * np.roll(q, 1)) * 0.994
    return o * np.minimum(1, (m - np.arange(m)) / (0.05 * SR))


def bass(n, d=0.45, k=5.0):
    t, f = T(d), hz(n)
    return np.tanh(1.6 * (np.sin(2 * np.pi * f * t) + 0.35 * np.sin(4 * np.pi * f * t))) * env(t, 0.006, k) * np.minimum(1, (d - t) / 0.03)


def pad(L, d, bright=0.25):
    t = T(d)
    x = sum(np.sin(2 * np.pi * hz(n) * (1 + v) * t + p) + bright * np.sin(4 * np.pi * hz(n) * (1 + v) * t) for n in L for v, p in ((-0.0016, 0), (0.0017, 1.3)))
    return x / (2 * len(L)) * np.minimum(1, t / 0.35) * np.minimum(1, (d - t) / 0.4)


def organ(n, d):
    t, f = T(d), hz(n)
    return (np.sin(2 * np.pi * f * t) + 0.5 * np.sin(4 * np.pi * f * t) + 0.3 * np.sin(6 * np.pi * f * t) + 0.12 * np.sin(10 * np.pi * f * t)) * np.minimum(1, t / 0.01) * np.minimum(1, (d - t) / 0.03)


def horn(n, d):
    t, f = T(d), hz(n) * (1 + 0.004 * np.sin(2 * np.pi * 5.2 * T(d)) * np.minimum(1, T(d) / 0.3))
    ph = 2 * np.pi * np.cumsum(f) / SR
    return sum(np.sin(k * ph) / k ** 1.35 for k in range(1, 8)) * np.minimum(1, t / 0.04) * np.minimum(1, (d - t) / 0.06) * 0.6


def kick(v=1.0):
    t = T(0.3)
    return v * np.sin(2 * np.pi * (47 * t + 62 * (1 - np.exp(-t * 34)) / 34)) * np.exp(-t * 11)


def snare(v=1.0, brush=False):
    t = T(0.22)
    n = band(R.normal(size=len(t)), 1200 if not brush else 2500, 7000)
    return v * (n * np.exp(-t * (20 if not brush else 15)) * (0.9 if not brush else 0.5) + (0 if brush else 0.5) * np.sin(2 * np.pi * 185 * t) * np.exp(-t * 26))


def hat(v=1.0, k=70):
    t = T(0.12)
    return v * 0.35 * band(R.normal(size=len(t)), 6000, 14000) * np.exp(-t * k)


def snap(v=1.0):
    t = T(0.14)
    return v * 0.8 * band(R.normal(size=len(t)), 1500, 4200) * (np.exp(-t * 60) + 0.5 * np.exp(-(((t - 0.012) * 400) ** 2)))


def tom(n, v=1.0):
    t = T(0.45)
    return v * np.sin(2 * np.pi * (hz(n) * t + 9 * (1 - np.exp(-t * 20)) / 20 * 3)) * np.exp(-t * 8)


def room(x, g=0.18):
    "a small room"
    o = x.copy()
    for d, a in ((0.031, 0.5), (0.047, 0.42), (0.071, 0.34), (0.103, 0.26), (0.149, 0.18)):
        k = int(d * SR)
        o += g * a * np.roll(x[:, ::-1], k, 0)
    return o


class Band:
    def __init__(s, bpm, bars=16, beats=4):
        s.q, s.bars, s.beats = 60 / bpm, bars, beats
        s.N = int(bars * beats * s.q * SR)
        s.o = np.zeros((s.N, 2))

    def put(s, x, bar, beat, g=1.0, pan=0.0):
        i = int((bar * s.beats + beat) * s.q * SR)
        k = (i + np.arange(len(x))) % s.N
        s.o[k, 0] += x * g * (1 - max(0, pan))
        s.o[k, 1] += x * g * (1 + min(0, pan))

    def done(s, wet=0.18):
        x = room(s.o, wet)
        return (x / np.sqrt((x**2).mean()) * 0.075).clip(-0.9, 0.9).astype(np.float32)


def curious():
    b = Band(104)
    C = [(57, (64, 69, 72)), (53, (65, 69, 72)), (48, (64, 67, 72)), (55, (62, 67, 71))] * 2 + [(50, (62, 65, 69)), (53, (65, 69, 72)), (57, (64, 69, 72)), (52, (64, 68, 71))] * 2
    for i, (r, c) in enumerate(C):
        for k, n in zip((0, 1.5, 2.5, 3.5), (r - 12, r - 12, r - 5, r - 12)):
            b.put(bass(n, 0.4), i, k, 0.5)
        for j, k in enumerate((0, 0.5, 1.5, 2, 3)):
            b.put(marimba(c[(j * 2 + i) % 3] + (12 if j == 3 else 0)), i, k, 0.42, 0.35 if j % 2 else -0.35)
        for k in (1, 3):
            b.put(snap(), i, k, 0.34, 0.1)
        for k in np.arange(0, 4, 0.5):
            b.put(hat(0.5 if k % 1 else 0.25), i, k + (0.04 if k % 1 else 0), 0.5, -0.2)
        if i >= 8:
            b.put(pad([n for n in c], 4 * b.q), i, 0, 0.30)
        b.put(kick(0.6), i, 0, 0.8)
        b.put(kick(0.5), i, 2.5 if i % 2 else 2, 0.7)
    return b.done()


def drive():
    b = Band(116)
    C = [(45, (57, 60, 64)), (41, (57, 60, 65)), (48, (55, 60, 64)), (43, (55, 59, 62))] * 4
    for i, (r, c) in enumerate(C):
        for k in np.arange(0, 4, 0.5):
            b.put(bass(r - (0 if r > 42 else 0), 0.26, 8), i, k, 0.42 if k % 1 else 0.55)
            b.put(hat(0.8 if k % 1 else 0.4), i, k, 0.5, 0.25)
        for k in (0, 2, 2.5) if i % 2 else (0, 2):
            b.put(kick(), i, k, 0.8)
        for k in (1, 3):
            b.put(snare(0.8), i, k, 0.42)
        for j, k in enumerate((0, 0.75, 1.5, 2.25, 3, 3.5)):
            b.put(pluck(c[(j + i) % 3] + 12, 0.4, 9), i, k, 0.26 if i < 8 else 0.34, (-0.5, 0.5)[j % 2])
        if i >= 8:
            b.put(pad([n + 12 for n in c], 4 * b.q, 0.4), i, 0, 0.22)
    return b.done(0.12)


def noir():
    b = Band(84)
    C = [(50, (62, 65, 69)), (50, (62, 65, 70)), (55, (62, 65, 70)), (57, (61, 64, 67))] * 4
    for i, (r, c) in enumerate(C):
        for k, n in enumerate((r - 12, r - 5, r - 12 + (3 if i % 4 < 2 else 4), r - 7)):
            b.put(bass(n, 0.62, 3.2), i, k, 0.5)
        for k in range(4):
            b.put(snare(0.5, True), i, k, 0.35 if k % 2 else 0.16, 0.2)
            b.put(hat(0.5, 40), i, k + 0.66, 0.35, -0.3)
        for k in (1.66, 3.66) if i % 2 else (1,):
            for j, n in enumerate(c):
                b.put(pluck(n, 0.8, 5), i, k, 0.17, (-0.3, 0, 0.3)[j])
        if i % 4 == 3 or i >= 12:
            b.put(horn(c[1] + 12 if i % 2 else c[2] + 12, 1.3 * b.q), i, 2, 0.10, -0.25)
            b.put(horn(c[0] + 12, 1.6 * b.q), i, 0.5, 0.08, -0.25)
    return b.done(0.26)


def retro():
    "an old dance band in three"
    b = Band(138, 16, 3)
    C = [(48, (64, 67, 72)), (48, (64, 67, 72)), (55, (62, 65, 71)), (55, (62, 65, 71)), (50, (65, 69, 74)), (55, (62, 65, 71)), (48, (64, 67, 72)), (52, (62, 68, 71))] * 2
    tune = [76, 79, 84, 83, 79, 76, 77, 81, 86, 84, 83, 79, 81, 79, 76, 72] * 3
    for i, (r, c) in enumerate(C):
        b.put(bass(r - 12 if r > 50 else r, 0.42), i, 0, 0.6)
        for k in (1, 2):
            for j, n in enumerate(c):
                b.put(string(n, 0.35, 0.5, j + 1), i, k, 0.20, (-0.4, 0, 0.4)[j])
            b.put(snare(0.4, True), i, k, 0.3)
        for k in (0, 1, 2) if i % 2 else (0, 2):
            b.put(pluck(tune[(i * 3 + k) % 48] - 12, 0.5, 6, 0.7), i, k, 0.26, 0.15)
        if i >= 8:
            b.put(organ(c[1], 2.6 * b.q), i, 0, 0.035, -0.3)
    return b.done(0.2)


def tension():
    b = Band(96)
    C = [(45, (57, 60, 64)), (45, (57, 60, 65)), (46, (58, 62, 65)), (44, (56, 59, 62))] * 4
    for i, (r, c) in enumerate(C):
        for k in np.arange(0, 4, 0.25):
            b.put(string(r + (12 if (k * 4) % 4 == 2 else 0), 0.16, 0.6, 3), i, k, 0.24 if k % 1 else 0.36, 0.2 if int(k * 4) % 2 else -0.2)
        b.put(tom(38), i, 0, 0.7), b.put(tom(38), i, 1.5, 0.45), b.put(tom(43), i, 3.5, 0.3)
        b.put(pad([r, *c], 4 * b.q, 0.5), i, 0, 0.28)
        if i % 4 == 3:
            for k in (2, 2.5, 3, 3.25, 3.5, 3.75):
                b.put(snare(0.3 + 0.1 * k), i, k, 0.25)
        for k in (1, 3):
            b.put(hat(0.7, 30), i, k, 0.5, 0.3)
    return b.done(0.22)


def samba():
    b = Band(100)
    C = [(48, (64, 67, 71)), (45, (64, 67, 72)), (50, (65, 69, 72)), (43, (65, 69, 71))] * 4
    for i, (r, c) in enumerate(C):
        for k, n in ((0, r), (1.5, r), (2, r - 5 if r > 47 else r + 7), (3.5, r)):
            b.put(bass(n - (12 if n > 52 else 0), 0.36), i, k, 0.5)
        for k in (0, 0.75, 1.5, 2.25, 3, 3.5) if i % 2 else (0.5, 1.25, 2, 2.75, 3.5):
            for j, n in enumerate(c):
                b.put(string(n, 0.3, 0.55, j + 2), i, k, 0.17, (-0.35, 0, 0.35)[j])
        for k in np.arange(0, 4, 0.25):
            b.put(hat(0.35 + 0.35 * (k % 1 == 0.75), 55), i, k, 0.5, 0.3)
        for k in (0, 1, 2, 3):
            b.put(tom(33 if k % 2 else 36, 0.8), i, k, 0.28 if k % 2 else 0.16)
        for k in (0.5, 1.25, 2, 3, 3.75) if i % 2 else (0, 0.75, 1.5, 2.5, 3.25):
            b.put(snap(0.5), i, k, 0.2, -0.4)
        if i >= 8 and i % 2 == 0:
            for j, n in enumerate((c[2] + 12, c[1] + 12, c[0] + 12)):
                b.put(pluck(n, 0.7, 5), i, 0.5 + j * 1.25, 0.2, 0.2)
    return b.done(0.16)


def warm():
    b = Band(78)
    C = [(48, (60, 64, 67, 71)), (45, (60, 64, 67, 69)), (53, (60, 65, 69, 72)), (43, (59, 62, 65, 67))] * 4
    for i, (r, c) in enumerate(C):
        b.put(bass(r - (12 if r > 50 else 0), 1.4, 2), i, 0, 0.5), b.put(bass(r - (12 if r > 50 else 0), 0.7, 3), i, 2.5, 0.35)
        for j, k in enumerate(np.arange(0, 4, 0.5)):
            b.put(pluck(c[[0, 1, 2, 3, 2, 1, 2, 1][j]] + (12 if j == 3 else 0), 1.1, 3.4, 0.3), i, k, 0.28, 0.25 * math_sin(j))
        b.put(pad(list(c), 4 * b.q, 0.2), i, 0, 0.34)
        if i >= 4:
            b.put(snare(0.35, True), i, 1, 0.3), b.put(snare(0.35, True), i, 3, 0.3), b.put(kick(0.5), i, 0, 0.6)
    return b.done(0.28)


def math_sin(j):
    return float(np.sin(j * 1.7))


def quirky():
    "low wind and short strings: something is odd here"
    b = Band(112)
    C = [(43, (55, 58, 62)), (43, (55, 58, 63)), (48, (55, 60, 63)), (50, (54, 57, 62))] * 4
    for i, (r, c) in enumerate(C):
        for k, n in ((0, r), (1, r + 7), (2, r), (3, r + 7 - (i % 2))):
            b.put(horn(n, 0.3 * b.q * 1.5), i, k, 0.26)
        for k in (0.5, 1.5, 2.5, 3.5):
            for j, n in enumerate(c):
                b.put(string(n + 12, 0.2, 0.5, j + 1), i, k, 0.16, (-0.4, 0, 0.4)[j])
        if i % 2:
            for j, k in enumerate((0, 0.5, 1, 2, 2.5)):
                b.put(marimba(c[(j * 2 + i) % 3] + 24), i, k, 0.24, 0.3)
        b.put(snap(0.7), i, 1, 0.25), b.put(snap(0.7), i, 3, 0.25)
        if i >= 8:
            for k in np.arange(0, 4, 0.5):
                b.put(hat(0.5), i, k, 0.4, -0.25)
    return b.done(0.15)


BEDS = dict(curious=curious, drive=drive, noir=noir, retro=retro, tension=tension, samba=samba, warm=warm, quirky=quirky)


def lib(A, film):
    st = lambda x: np.stack([x, x], 1).astype(np.float32)
    t = T(0.11)
    A["pop"] = st(0.5 * np.sin(2 * np.pi * (420 * t + 1900 * t**2)) * np.exp(-t * 34) * np.minimum(1, t / 0.002))
    t = T(0.06)
    A["blip"] = st(0.5 * np.sin(2 * np.pi * 950 * t) * np.exp(-t * 60) * np.minimum(1, t / 0.002))
    t = T(0.5)
    A["freeze"] = st(0.5 * (np.sin(2 * np.pi * (700 * t - 560 * t**2)) * np.exp(-t * 7) + 0.3 * band(R.normal(size=len(t)), 900, 4000) * np.exp(-t * 16)) * np.minimum(1, t / 0.003))
    A["whistle_long"] = st(whistle(1.0))
    E, _ = film.sounds()
    for _, n, _, _, L in E:
        if n.startswith("beat:"):
            x = BEDS[n[5:]]()
            k = int((L + 1) * SR) // len(x) + 1
            if n not in A or len(A[n]) < k * len(x):
                A[n] = np.tile(x, (k, 1))
    return A


if __name__ == "__main__":
    import soundfile as sf

    sf.write(sys.argv[2], BEDS[sys.argv[1]](), SR)
