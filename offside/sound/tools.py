"""Building blocks for the sounds of the Offside series. Everything is computed from noise and waves: nothing is sampled, nothing needs a licence."""
import os, sys
import numpy as np
from scipy.signal import fftconvolve, lfilter

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from engine.sound import SR, axis, band, room  # noqa: E402
from engine import music as mus  # noqa: E402

G = np.random.default_rng(7)
PI2 = 2 * np.pi


def seed(n):
    global G
    G = np.random.default_rng(n)
    mus.R = np.random.default_rng(n + 1)


def curve(v, d, geo=True):
    "breakpoints spread over d seconds"
    v = np.atleast_1d(np.array(v, float))
    x = np.linspace(0, 1, len(v)) if len(v) > 1 else [0]
    k = axis(d) / d
    return np.exp(np.interp(k, x, np.log(v))) if geo and (v > 0).all() else np.interp(k, x, v)


def fit(x, n):
    return x[:n] if len(x) >= n else np.concatenate([x, np.zeros(n - len(x))])


def AR(x, a=0.005, r=0.02):
    n = len(x)
    k = np.arange(n) / SR
    return x * np.minimum(1, k / max(a, 1e-5)) * np.clip((n / SR - k) / max(r, 1e-5), 0, 1)


def X(d, tau):
    return np.exp(-axis(d) / tau)


def T(f, d, w="sin", vib=0, vf=6, a=0.005, r=0.03, tau=0):
    "a tone; f = one frequency or breakpoints"
    q = curve(np.atleast_1d(f), d) * (1 + vib * np.sin(PI2 * vf * axis(d)))
    p = np.cumsum(q) / SR
    if w == "sin":
        o = np.sin(PI2 * p)
    else:
        o = 0
        for k in range(1, 26):
            if w in ("sq", "tri") and k % 2 == 0:
                continue
            c = {"saw": 1 / k, "sq": 1 / k, "tri": (-1) ** (k // 2) / k**2}[w]
            o = o + c * np.sin(PI2 * k * p) * (q * k < 14000)
        o = o * 0.7
    o = AR(o, a, r)
    return o * X(d, tau) if tau else o


def NZ(d, lo=200, hi=6000, tau=0, a=0.003, r=0.02):
    o = AR(band(G.normal(size=int(d * SR)), lo, hi), a, r)
    return o * X(d, tau) if tau else o


def SW(f, d, width=0.5, a=0.02, r=0.05):
    "noise whose colour glides; f = breakpoints"
    q = curve(f, d)
    lo, hi = max(60, q.min() * 0.7), min(16000, q.max() * 1.4)
    B = np.geomspace(lo, hi, 9)
    n, o = G.normal(size=int(d * SR)), 0
    for c in B:
        w = np.exp(-((np.log(q / c) / width) ** 2))
        o = o + band(n, c * 0.8, min(c * 1.25, SR * 0.48)) * w
    return AR(o, a, r)


VOW = dict(a=(800, 1200, 2700), e=(520, 1850, 2700), i=(300, 2350, 3100), o=(460, 850, 2600), u=(330, 720, 2400), O=(600, 950, 2600), m=(260, 950, 2200), A=(700, 1700, 2600), n=(300, 1500, 2500))


def V(f, vow, d, breath=0.08, size=1.0, rough=0.0, vib=0.01, vf=5.5, a=0.03, r=0.08, nas=0.0):
    "a voice: glottal pulses through the shape of a mouth; vow = letters it moves through; size below 1 = bigger body"
    x = axis(d)
    q = curve(np.atleast_1d(f), d) * (1 + vib * np.sin(PI2 * vf * x))
    if rough:
        q = q * (1 + rough * band(G.normal(size=len(x)), 20, 90) * 3)
    p = np.cumsum(q) / SR
    g = np.diff(np.maximum(0, np.sin(np.pi * (p % 1) ** 0.8)) ** 2, prepend=0)
    g = g / (np.abs(g).max() + 1e-9) + breath * G.normal(size=len(x)) * 0.5
    L, o = len(vow), 0
    for i, c in enumerate(vow):
        w = np.clip(1 - np.abs(x / d * max(1, L - 1) - i), 0, 1) if L > 1 else 1
        y = 0
        for k, F in enumerate(VOW[c]):
            F, B = min(F * size, SR * 0.45), (70, 110, 180)[k]
            r_ = np.exp(-np.pi * B / SR)
            y = y + (1, 0.6, 0.25)[k] * lfilter([1 - r_], [1, -2 * r_ * np.cos(PI2 * F / SR), r_ * r_], g)
        o = o + y * w
    o = AR(o, a, r)
    return o / (np.abs(o).max() + 1e-9)


def M(d, *it):
    "put sounds together: (when, sound[, loudness])"
    o = np.zeros(int(d * SR))
    for v in it:
        t, x, g = v if len(v) == 3 else (*v, 1.0)
        i = max(0, int(t * SR))
        x = np.asarray(x)
        x = x if x.ndim == 1 else x.mean(1)
        if i < len(o):
            x = x[: len(o) - i]
            o[i : i + len(x)] += x * g
    return o


def RP(fn, n, gap, d, jit=0.0, gj=0.2, at=0.0):
    "the same kind of sound n times; gap = seconds or a function of the number"
    t, it = at, []
    for i in range(n):
        it.append((max(0, t + G.normal(0, jit)), fn(i) if fn.__code__.co_argcount else fn(), G.uniform(1 - gj, 1)))
        t += gap(i) if callable(gap) else gap
    return M(d, *it)


def PK(f, d=0.6, damp=0.996, bright=0.5):
    "a plucked string"
    n, P = int(d * SR), max(2, int(SR / f))
    o = np.zeros(n + P)
    b = G.uniform(-1, 1, P)
    b = bright * b + (1 - bright) * np.convolve(b, np.ones(5) / 5, "same")
    o[:P] = b - b.mean()
    for i in range(P, n, P):
        s = o[i - P : i]
        q = damp * 0.5 * (s + np.roll(s, 1))
        o[i : i + P] = q[: len(o[i : i + P])]
    return AR(o[:n], 0.001, 0.02)


PART = dict(bell=((0.5, 0.5, 1.6), (1, 1, 1), (1.19, 0.6, 0.8), (1.5, 0.4, 0.6), (2, 0.6, 0.5), (2.67, 0.3, 0.35)), glass=((1, 1, 1), (2.32, 0.6, 0.6), (4.25, 0.35, 0.4), (6.63, 0.2, 0.25)), metal=((1, 1, 1), (1.47, 0.8, 0.8), (2.09, 0.7, 0.7), (2.56, 0.5, 0.6), (3.2, 0.4, 0.4), (4.13, 0.3, 0.3)), bar=((1, 1, 1), (2.76, 0.5, 0.45), (5.4, 0.25, 0.25)), wood=((1, 1, 1), (2.4, 0.45, 0.6), (3.9, 0.2, 0.4)))


def BL(f, d=1.0, tau=0.4, kind="bell"):
    x = axis(d)
    return AR(sum(a * np.sin(PI2 * f * m * x) * np.exp(-x / (tau * k)) for m, a, k in PART[kind] if f * m < 16000), 0.001, 0.03)


def KN(f=300, d=0.18, tau=0.025, click=0.5):
    return BL(f, d, tau, "wood") + click * NZ(d, 800, 5000, 0.006, 0.0005)


def TH(f=80, d=0.4, drop=2.0, tau=0.09, dirt=0.4):
    x = axis(d)
    return np.sin(PI2 * (f * x + drop * 0.6 * (1 - np.exp(-x * 40)))) * np.exp(-x / tau) + dirt * NZ(d, 120, 1400, 0.03, 0.001)


def GR(d, rate, lo=800, hi=6000, tau=0.004, spread=1.0):
    "crackle: rate = grains a second, a number or breakpoints"
    q = curve(np.atleast_1d(rate), d, False)
    m = (G.uniform(size=len(q)) < q / SR) * G.uniform(1 - spread, 1, len(q)) ** 2
    k = axis(max(0.01, tau * 6))
    return fftconvolve(m, band(G.normal(size=len(k)), lo, hi) * np.exp(-k / tau))[: len(q)]


def CRK(d, rate=(30, 90, 40), f=(420, 1100, 2300), tau=0.012):
    "a creak: small slips through a wooden or metal body"
    q = curve(rate, d) * (1 + 0.12 * band(G.normal(size=int(d * SR)), 3, 20) * 8)
    p = np.floor(np.cumsum(np.maximum(1, q)) / SR)
    m = np.diff(p, prepend=0) > 0
    m = m * G.uniform(0.5, 1, len(m))
    k = axis(0.08)
    ir = sum(a * np.sin(PI2 * F * k) * np.exp(-k / tau) for F, a in zip(f, (1, 0.7, 0.4)))
    return AR(fftconvolve(m, ir)[: len(q)], 0.02, 0.06)


def RV(x, d=0.8, wet=0.4, s=5):
    n = len(x) + int(d * SR * 0.8)
    x = fit(x, n)
    w = fftconvolve(x, room(d, s))[:n]
    return x + wet * w * (np.abs(x).max() / (np.abs(w).max() + 1e-9))


def TR(x, f=8, k=0.6):
    return x * (1 - k * (0.5 + 0.5 * np.sin(PI2 * f * np.arange(len(x)) / SR)))


def REV(x):
    return x[::-1].copy()


def ENV(x, v):
    return x * np.interp(np.linspace(0, 1, len(x)), np.linspace(0, 1, len(v)), v)


def SP(x, k):
    "play faster or slower; k = one number or breakpoints"
    q = curve(np.atleast_1d(k), len(x) / SR, False)
    p = np.cumsum(q)
    p = p[p < len(x) - 1]
    return np.interp(p, np.arange(len(x)), x)


def FL(x, lo, hi):
    return band(x, lo, hi)


def TEL(x):
    "through a small loudspeaker"
    y = band(x / (np.abs(x).max() + 1e-9), 500, 3000)
    return np.tanh(y * 5) * 0.6


def N1(x, p=1.0):
    return x / (np.abs(x).max() + 1e-9) * p


def LOOP(x, xf=1.0):
    "make the end run into the start"
    n = int(xf * SR)
    w = np.linspace(0, 1, n)[:, None] if x.ndim > 1 else np.linspace(0, 1, n)
    o = x[:-n].copy()
    o[:n] = x[:n] * np.sqrt(w) + x[-n:] * np.sqrt(1 - w)
    return o


def ST(x, w=0.35, s=9):
    "from one channel to two, with a little width"
    a = fftconvolve(x, room(0.05, s))[: len(x)]
    b = fftconvolve(x, room(0.05, s + 1))[: len(x)]
    k = w * np.abs(x).max() / (max(np.abs(a).max(), np.abs(b).max()) + 1e-9)
    return np.stack([x + k * a, x + k * b], 1)


def BED(d, *it):
    "a stereo background of d seconds that loops; it = (sound of d+1 seconds, loudness, left-right)"
    o = np.zeros((int((d + 1) * SR), 2))
    for x, g, p in it:
        x = np.asarray(x)
        if x.ndim == 1:
            x = np.stack([x * (1 - max(0, p)), x * (1 + min(0, p))], 1)
        n = min(len(o), len(x))
        o[:n] += x[:n] * g
    return LOOP(o, 1.0)


def SC(fn, d, n, spread=(-0.8, 0.8)):
    "scatter n sounds over d seconds, left and right"
    o = np.zeros((int(d * SR), 2))
    for i in range(n):
        x = fn() if not fn.__code__.co_argcount else fn(i)
        t, p, g = int(G.uniform(0, 0.97) * d * SR), G.uniform(*spread), G.uniform(0.35, 1)
        x = x[: len(o) - t]
        o[t : t + len(x), 0] += x * g * (1 - max(0, p))
        o[t : t + len(x), 1] += x * g * (1 + min(0, p))
    return o


def mono(x):
    return x if x.ndim == 1 else x.mean(1)


def talk(d=1.2, f=150, n=7, size=1.0, rough=0.01, seed_=None):
    "somebody says something nobody can understand"
    it, t = [], 0.0
    for i in range(n):
        L = d / n * G.uniform(0.6, 1.1)
        q = f * G.uniform(0.85, 1.25)
        it.append((t, V([q, q * G.uniform(0.85, 1.15)], "".join(G.choice(list("aeiouO"), 2)), L, 0.08, size, rough, a=0.02, r=0.04), G.uniform(0.5, 1)))
        if G.uniform() < 0.5:
            it.append((max(0, t - 0.02), NZ(0.04, 2500, 7000, 0.012), 0.35))
        t += d / n
    return M(d + 0.1, *it)


def babble(d, n=10, f=(110, 260), size=(0.85, 1.2), wet=0.5):
    "a room full of people talking"
    o = np.zeros((int(d * SR), 2))
    for i in range(n):
        q, p = np.exp(G.uniform(np.log(f[0]), np.log(f[1]))), G.uniform(-0.9, 0.9)
        t = G.uniform(-0.5, 0.6)
        while t < d:
            L = G.uniform(0.6, 1.8)
            x = talk(L, q, max(2, int(L * 5.5)), G.uniform(*size)) * G.uniform(0.4, 1)
            a = int(max(0, t) * SR)
            x = x[: max(0, len(o) - a)]
            o[a : a + len(x), 0] += x * (1 - max(0, p))
            o[a : a + len(x), 1] += x * (1 + min(0, p))
            t += L + G.uniform(0.2, 1.4)
    return mus.hall(o, 0.7, wet)
