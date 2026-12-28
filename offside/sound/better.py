"""Second version of the sounds that a sound recogniser did not know the first time. Same rule: made from noise, waves and, for people talking, the free reading voice of this repo (bank/)."""
import glob, os
import numpy as np
import soundfile as sf
from scipy.signal import fftconvolve, lfilter, resample_poly, butter, sosfilt
import tools
from tools import *  # noqa: F403

HERE = os.path.dirname(os.path.abspath(__file__))
_B = {}


def g_():
    return tools.G


def bank(i):
    if not _B:
        for p in sorted(glob.glob(os.path.join(HERE, "bank", "*.ogg"))):
            x, sr = sf.read(p)
            _B[int(os.path.basename(p)[:2])] = resample_poly(x, 2, 1)
    return _B[i % len(_B)]


def say(i, k=1.0):
    "one of the townspeople; k above 1 = higher and faster"
    return SP(bank(i), k)


def noise(n):
    return g_().normal(size=n)


def pink(d):
    n = len(axis(d))
    X_ = np.fft.rfft(noise(n))
    X_ /= np.maximum(1, np.arange(len(X_))) ** 0.5
    x = np.fft.irfft(X_, n)
    return x / x.std()


def smooth(d, f):
    "a slow random curve around 0, spread 1"
    n = len(axis(d))
    k = max(4, int(d * f) + 3)
    return np.interp(np.linspace(0, k - 1, n), np.arange(k), g_().normal(size=k))


def reson(x, F, B):
    F = min(F, SR * 0.45)
    r = np.exp(-np.pi * B / SR)
    return lfilter([1 - r], [1, -2 * r * np.cos(2 * np.pi * F / SR), r * r], x)


FM = dict(a=(800, 1250, 2700, 3600), e=(530, 1850, 2600, 3600), i=(300, 2300, 3000, 3700), o=(450, 800, 2700, 3400), u=(320, 700, 2300, 3300), A=(700, 1700, 2600, 3700), O=(600, 950, 2600, 3400), m=(250, 1000, 2200, 3300))


def throat(f, vow, d, size=1.0, noise_=0.15, jit=0.012, tilt=0.93, rough=0.0, sub=0.0, vib=0.0, vf=5, a=0.03, r=0.08, B=1.0, drive=0.0):
    "a throat with an edge: sharp pulses with small irregularities, breath that comes with each pulse, and a mouth that moves"
    x = axis(d)
    n = len(x)
    q = curve(np.atleast_1d(f), d) * (1 + vib * np.sin(PI2 * vf * x)) * (1 + jit * smooth(d, 45)) * (1 + rough * smooth(d, 160))
    p = np.cumsum(q) / SR
    k = np.floor(p)
    hit = np.diff(k, prepend=k[0]) > 0
    amp = np.ones(n) + 0.12 * smooth(d, 60)
    if sub:
        amp = amp * (1 - sub * (k % 2))
    e = hit * amp * np.sqrt(SR / np.maximum(q, 1)) * 0.2
    fr = p % 1
    br = noise(n) * (0.25 + np.exp(-fr * 5)) * noise_ * 0.35
    s = lfilter([1], [1, -tilt], e) + br
    s = s - lfilter([0.004], [1, -0.996], s)
    L, o = len(vow), 0
    for i, c in enumerate(vow):
        w = np.clip(1 - np.abs(x / d * max(1, L - 1) - i), 0, 1) if L > 1 else 1
        y = 0
        for j, F in enumerate(FM[c]):
            y = y + (1, 0.75, 0.45, 0.25)[j] * reson(s, F * size, (80, 110, 160, 220)[j] * B)
        o = o + y * w
    o = o + 0.02 * s
    o = AR(o, a, r)
    o = o / (np.abs(o).max() + 1e-9)
    return np.tanh(o * (1 + drive)) / np.tanh(1 + drive) if drive else o


def air(x, d=0.35, wet=0.22, floor=0.0012, s=5):
    "a place around the sound: a short echo and a trace of air, so that nothing stands in a vacuum"
    y = RV(x, d, wet, s)
    return y + floor * np.abs(y).max() * fit(pink(len(y) / SR + 0.01), len(y)) if floor else y


def blow(d, f, w=0.6, a=0.02, r=0.1):
    "wind and cloth: pink noise through a moving mouth"
    return SW(f, d, w, a, r)


def smack(d=0.12, lo=700, hi=5000, tau=0.012):
    n = int(d * SR)
    return band(noise(n), lo, hi) * np.exp(-np.arange(n) / SR / tau)


def clap(big=1.0):
    n = int(0.09 * SR)
    f = g_().uniform(900, 1700) / big
    y = noise(n) * np.exp(-np.arange(n) / SR / 0.004)
    for t in (0.006, 0.011):
        i = int(t * SR)
        y[i:] += noise(n - i) * np.exp(-np.arange(n - i) / SR / g_().uniform(0.006, 0.014)) * 0.8
    return N1(reson(y, f, 500) + 0.25 * band(y, 1500, 9000))


def many(fn, n, d, late=0.0, curve_=None):
    "n sounds spread over d seconds, more at the start if curve_ says so"
    o = np.zeros(int(d * SR))
    for i in range(n):
        u = g_().uniform()
        t = u if curve_ is None else np.interp(u, np.linspace(0, 1, len(curve_)), curve_)
        x = fn()
        a = int(t * max(0.01, d - len(x) / SR) * SR)
        x = x[: len(o) - a]
        o[a : a + len(x)] += x * g_().uniform(0.35, 1)
    return o


def folk(d, n=22, wet=0.35, k=(0.86, 1.2), far=0.5, lo=0):
    "people talking all at once: n sentences of the bank over d seconds, left and right"
    o = np.zeros((int(d * SR), 2))
    R = g_()
    for i in range(n):
        x = say(int(R.integers(lo, 29)), R.uniform(*k))
        t = int(R.uniform(-0.3, d - 0.4) * SR)
        if t < 0:
            x, t = x[-t:], 0
        x = x[: len(o) - t]
        p, g = R.uniform(-0.9, 0.9), R.uniform(0.3, 1) ** 1.5
        o[t : t + len(x), 0] += x * g * (1 - max(0, p))
        o[t : t + len(x), 1] += x * g * (1 + min(0, p))
    h = np.stack([RV(o[:, 0], 1.0, wet, 5)[: len(o)], RV(o[:, 1], 1.0, wet, 6)[: len(o)]], 1)
    return h / (np.abs(h).max() + 1e-9)


def shout(vow, f, d, n=26, sp=0.12, size=(0.85, 1.2), wet=0.4, noise_=0.35, sweep=(1, 1.1, 1.0), hum=0.0, a=0.08, r=0.5):
    "a crowd that calls the same thing, everybody at a slightly different height and moment"
    R = g_()
    o = np.zeros((int((d + sp * 3 + 0.3) * SR), 2))
    for i in range(n):
        q = np.exp(R.uniform(np.log(f[0]), np.log(f[1])))
        L = d * R.uniform(0.75, 1.05)
        x = throat([q * s for s in sweep], vow, L, R.uniform(*size), noise_, 0.016, 0.9, a=a * R.uniform(0.6, 1.5), r=r * R.uniform(0.6, 1.2), vib=0.008, vf=R.uniform(4, 7))
        t, p, g = int(abs(R.normal(0, sp)) * SR), R.uniform(-0.9, 0.9), R.uniform(0.25, 1)
        x = x[: len(o) - t]
        o[t : t + len(x), 0] += x * g * (1 - max(0, p))
        o[t : t + len(x), 1] += x * g * (1 + min(0, p))
    o = np.stack([RV(o[:, 0], 1.4, wet, 5)[: len(o)], RV(o[:, 1], 1.4, wet, 6)[: len(o)]], 1)
    return o / np.abs(o).max()


def ha(f, vow="a", n=6, gap=0.17, size=1.0, d=0.1, fall=0.05, breath=0.5):
    "laughing: each ha starts with breath and falls"
    it = []
    for i in range(n):
        q = f * (1.12 - fall * i) * g_().uniform(0.96, 1.05)
        L = d * g_().uniform(0.85, 1.2)
        it += [(i * gap, band(noise(int(0.05 * SR)), 500, 5000) * np.hanning(int(0.05 * SR)), 0.09 * breath), (i * gap + 0.03, throat([q * 1.12, q, q * 0.82], vow, L, size, 0.3, 0.015, 0.9, a=0.012, r=0.05), 1 - 0.06 * i)]
    return M(n * gap + 0.3, *it)


def cry(f=430, d=0.95, size=1.45):
    return throat([f * 0.95, f * 1.25, f * 1.2, f * 1.12, f * 0.8], "AaaA", d, size, 0.25, 0.012, 0.86, rough=0.03, a=0.05, r=0.16, B=0.8, drive=0.8)


def dog(f=330, d=0.17, size=1.0):
    x = throat([f * 0.8, f * 1.5, f * 1.25, f * 0.6], "OaaO", d, size, 0.9, 0.05, 0.8, rough=0.14, a=0.008, r=0.07, B=1.6, drive=2.2)
    return x + 0.12 * ENV(band(noise(len(x)), 1200, 6000), [0, 1, 0.5, 0])


def roar(f, d, size=0.55, lo=90, hi=3200):
    "a big animal: a rattling low throat and a lot of air"
    x = throat(f, "OaaO", d, size, 1.6, 0.06, 0.88, rough=0.22, sub=0.55, a=0.12, r=0.5, B=1.5, drive=3)
    w = band(noise(len(x)), lo, hi) * (0.55 + 0.45 * np.sign(np.sin(PI2 * np.cumsum(curve(f, d) * 0.5) / SR)))
    return N1(x + 0.35 * ENV(w, [0, 0.8, 1, 0.8, 0.3, 0]))


def pig(f, d):
    return throat(f, "OA", d, 0.9, 1.0, 0.06, 0.85, rough=0.2, sub=0.5, a=0.01, r=0.06, B=1.5, drive=2)


def boots(n, gap, d, f=95, crunch=0.5, heel=0.5, lo=250, hi=2600, jit=0.01):
    def one():
        x = M(0.24, (0, TH(f * g_().uniform(0.9, 1.1), 0.2, 1.4, 0.028, 0.5), 0.8), (0.004, smack(0.12, lo, hi, 0.022), heel), (0.055, smack(0.14, lo * 1.5, hi * 1.6, 0.03), crunch))
        return x
    return air(RP(one, n, gap, d, jit, 0.25), 0.3, 0.25)


def crumbs(d, rate, lo, hi, tau, body=0.0, f=90):
    x = GR(d, rate, lo, hi, tau)
    return N1(x) + body * TH(f, d, 2, 0.05, 0.8)


def tin(f, d=0.8, tau=0.22, k=9, dirt=0.4):
    "thin metal: many partials that do not agree"
    x = axis(d)
    R = g_()
    o = 0
    for i in range(k):
        q = f * (1 + i * 0.77 + R.uniform(-0.15, 0.15)) ** 1.08
        if q < 15000:
            o = o + np.sin(PI2 * q * x * (1 + 0.0008 * np.sin(PI2 * 9 * x)) + R.uniform(0, 6)) * np.exp(-x / (tau / (1 + i * 0.35))) / (1 + i * 0.25)
    return AR(N1(o) + dirt * NZ(d, 1500, 12000, 0.012, 0.0005), 0.0006, 0.03)


def flame(d, roar_=1.0, crack=40):
    b = band(pink(d), 60, 900) * (1 + 0.5 * smooth(d, 14)) + 0.35 * band(noise(len(axis(d))), 900, 5000) * (1 + 0.6 * smooth(d, 22))
    return b * roar_ + 2.2 * GR(d, crack, 900, 7000, 0.0025)


def rain(d, n=2600, lo=1200, hi=9000):
    return N1(0.6 * band(noise(len(axis(d))), 900, 9000) * 0.5 + 6 * GR(d, n, lo, hi, 0.0012) + 1.5 * GR(d, n / 14, 500, 3000, 0.006))


def gale(d, f=(260, 520, 330, 640, 300), k=0.55, gust=0.5, howl=0.25):
    "wind: low air that swells, and a thin whistle in it"
    n = int(d * SR)
    base = band(pink(d), 30, 700) * (1 + gust * smooth(d, 1.6)) + 0.35 * SW(f, d, k, 0.3, 0.4) * (1 + 0.6 * smooth(d, 2.5))
    h = reson(noise(n), 1, 1) * 0
    c = curve(f, d) * 1.6 * (1 + 0.05 * smooth(d, 3))
    t = np.sin(PI2 * np.cumsum(c) / SR + 2.5 * np.cumsum(smooth(d, 60)) / SR * 40)
    return AR(base + howl * t * np.clip(0.5 + 0.6 * smooth(d, 1.3), 0, 1.5) + h, 0.25, 0.4)


def purr(d, f=26):
    x = axis(d)
    p = (np.cumsum(f * (1 + 0.05 * smooth(d, 6))) / SR) % 1
    b = band(noise(len(axis(d))), 60, 1500) * np.exp(-p * 7) + 0.5 * band(noise(len(axis(d))), 1500, 4000) * np.exp(-p * 14) * 0.4
    return b * (0.7 + 0.3 * np.sin(PI2 * 0.45 * x))


def sneeze(size=1.0, f=300):
    n = int(0.5 * SR)
    burst = band(noise(n), 700, 9000) * np.exp(-np.arange(n) / SR / 0.075) + 0.6 * reson(noise(n), 2600 * size, 700) * np.exp(-np.arange(n) / SR / 0.1)
    return M(1.5, (0, throat([f, f * 1.2, f * 1.4], "aa", 0.32, size, 1.2, 0.02, a=0.09, r=0.05), 0.28), (0.36, band(noise(int(0.16 * SR)), 600, 3000) * np.hanning(int(0.16 * SR)), 0.35), (0.55, N1(burst), 1.0), (0.555, throat([f * 1.7, f * 1.3, f * 0.8], "iuu", 0.32, size, 0.9, 0.03, drive=1, a=0.004, r=0.16), 0.75))


def fart(d=1.1, f=(95, 80, 130, 70)):
    x = axis(d)
    q = curve(f, d) * (1 + 0.14 * smooth(d, 26))
    p = (np.cumsum(q) / SR) % 1
    s = np.where(p < 0.32, np.sin(np.pi * p / 0.32), -0.12) + 0.5 * noise(len(x)) * (p < 0.32)
    y = reson(s, 330, 180) + 0.7 * reson(s, 820, 260) + 0.35 * reson(s, 1900, 500)
    return AR(np.tanh(N1(y) * 2.4) * (0.75 + 0.25 * np.clip(1 + smooth(d, 9), 0, 2)), 0.02, 0.1)


def splash(d=0.7, n=60):
    return N1(M(d, (0, smack(0.35, 300, 6000, 0.07), 1), (0.03, many(lambda: T([g_().uniform(300, 900), g_().uniform(900, 2400)], 0.045, tau=0.013) * 0.35, n, d - 0.05, 0, [0, 0.12, 0.35, 1]), 1)))


def drops(d, n, f=(260, 1200)):
    def one():
        q = np.exp(g_().uniform(np.log(f[0]), np.log(f[1])))
        return T([q, q * g_().uniform(1.4, 2.3)], g_().uniform(0.03, 0.09), tau=g_().uniform(0.012, 0.035), a=0.002)
    return many(one, n, d)


def motor(d, f=48, body=(110, 260, 520), dirt=0.6, wob=0.03):
    p = (np.cumsum(f * (1 + wob * smooth(d, 7))) / SR)
    s = np.exp(-(p % 1) * 9) + 0.55 * np.exp(-((p * 0.5) % 1) * 14) + dirt * 0.4 * noise(len(axis(d))) * np.exp(-(p % 1) * 4)
    y = sum(reson(s, F, F * 0.5) for F in body) + 0.1 * band(noise(len(axis(d))), 600, 4000)
    return N1(y - y.mean())


def rub(d, f=(900, 2600, 1100), a=0.03, r=0.06, g=0.5):
    x = SW(f, d, 0.7, a, r)
    return N1(x * (1 + 0.8 * smooth(d, 90)) + g * GR(d, 500, 900, 7000, 0.0016))


def paper2(d=0.3, rate=1500):
    x = GR(d, (rate * 0.4, rate, rate * 0.3), 1800, 12000, 0.0011) + 0.5 * GR(d, (rate / 8, rate / 5), 700, 4000, 0.003)
    return N1(x)


def door(f=(210, 520, 1250), d=1.1, rate=(16, 38, 24, 52)):
    "wood and iron that rub: the slips are uneven and the body is wide"
    q = curve(rate, d) * np.clip(1 + 0.35 * smooth(d, 16), 0.3, 2)
    k = np.floor(np.cumsum(q) / SR)
    m = (np.diff(k, prepend=0) > 0) * g_().uniform(0.3, 1, int(d * SR))
    n = int(0.05 * SR)
    e = np.arange(n) / SR
    ir = sum(a * np.sin(PI2 * F * (1 + 0.02 * i) * e) * np.exp(-e / t) for i, (F, a, t) in enumerate(zip([*f, f[2] * 2.1, f[2] * 3.3], (0.7, 1, 0.8, 0.5, 0.3), (0.012, 0.009, 0.006, 0.004, 0.002)))) + 0.5 * noise(n) * np.exp(-e / 0.0015)
    s = fftconvolve(m, ir)[: len(q)]
    squeal = np.sin(PI2 * np.cumsum(curve([f[2] * 0.8, f[2] * 1.15, f[2] * 0.95], d) * (1 + 0.02 * smooth(d, 25))) / SR) * np.clip(smooth(d, 5) * 0.25, 0, 0.5)
    return AR(N1(s) + 0.3 * squeal, 0.03, 0.08)


def slam(f=60, d=0.9, metal=0.0, wood=0.6):
    return air(M(d, (0, TH(f, 0.5, 2.4, 0.075, 1.6), 1), (0, smack(0.2, 150, 3500, 0.03), 0.9), (0.012, KN(f * 3.1, 0.25, 0.035, 0.6), wood), (0.05, smack(0.25, 300, 2500, 0.05), 0.25), (0, tin(f * 2.4, d, 0.25, 8), metal)), 0.7, 0.4)


# ---------------------------------------------------------------- the sounds
# Every U() below is a choice (height, speed, size) made from the seed in picks.json, so a sound is the same each time it is made.
def U(a, b):
    return float(g_().uniform(a, b))


def LU(a, b):
    return float(np.exp(g_().uniform(np.log(a), np.log(b))))


def pick(*a):
    return a[int(g_().integers(len(a)))]


def dogs(n=3):
    f, z, t, it = LU(300, 620), U(0.95, 1.4), 0.0, []
    for i in range(n):
        it.append((t, dog(f * U(0.95, 1.06), U(0.11, 0.18), z)))
        t += (0.3, 0.52, 0.34)[i % 3] * U(0.9, 1.15)
    return air(M(t + 0.4, *it), 0.4, 0.2)


def goose(n=(0.24, 0.13, 0.13, 0.42)):
    f, z, br, tl, dr, ro = LU(260, 640), U(1.05, 1.5), U(0.2, 0.9), U(0.6, 0.86), U(1, 4), U(0.02, 0.14)
    it, t, v = [], 0.0, pick("AO", "aA", "eA", "aO")
    for i, L in enumerate(n):
        k = 1 if i < 3 else U(0.7, 0.9)
        it.append((t, throat([f * k, f * 1.35 * k, f * 1.05 * k], v, L, z, br, 0.03, tl, rough=ro, sub=U(0, 0.3), a=0.008, r=0.05, B=U(0.6, 1.2), drive=dr)))
        t += L + (0.3, 0.07, 0.3, 0)[i % 4]
    return air(M(t + 0.2, *it), 0.4, 0.2)


def goat():
    f, z = LU(280, 520), U(0.95, 1.3)
    d = U(0.8, 1.2)
    x = throat([f, f * 1.12, f * 1.05, f * 0.8], pick("eAA", "AeA", "aAe", "eee"), d, z, U(0.2, 1), U(0.02, 0.05), U(0.7, 0.88), rough=U(0.02, 0.12), vib=U(0.03, 0.1), vf=U(7, 13), B=U(0.6, 1.1), drive=U(0.6, 3), a=0.02, r=0.15)
    return air(x * (1 - U(0.3, 0.75) * (0.5 + 0.5 * np.sin(PI2 * U(7, 13) * axis(d)))), 0.4, 0.2)


def big(kind):
    f = LU(45, 110) if kind == "bear" else LU(80, 210)
    d = U(1.6, 2.6)
    z = U(0.5, 0.9)
    q = [f, f * U(1.3, 1.8), f * U(1.1, 1.5), f * 0.7]
    x = throat(q, pick("OaaO", "oaA", "AaO", "aaa"), d, z, U(0.8, 3), U(0.04, 0.12), U(0.7, 0.92), rough=U(0.1, 0.5), sub=U(0, 0.7), a=0.1, r=0.5, B=U(1, 2.4), drive=U(1, 5))
    w = band(noise(len(x)), 100, U(1500, 5000)) * (0.6 + 0.4 * smooth(d, U(20, 60)))
    return air(N1(x) + U(0.2, 0.9) * ENV(N1(w), [0, 0.7, 1, 0.8, 0.3, 0]), 0.9, 0.3)


def cat():
    f, z = LU(420, 880), U(1.1, 1.7)
    x = throat([f * 0.8, f * U(1.1, 1.4), f * 1.15, f * 0.75], pick("iAau", "iaau", "eAO", "iAAo", "mAau"), U(0.6, 1.0), z, U(0.05, 0.4), U(0.004, 0.015), U(0.65, 0.9), vib=U(0, 0.015), a=0.06, r=0.25, B=U(0.5, 1), drive=U(0, 2))
    return air(x, 0.4, 0.2)


def wolf():
    f, z = LU(260, 620), U(0.8, 1.1)
    y = 0
    d = U(2.6, 3.4)
    for k in range(pick(1, 1, 2, 3)):
        q = f * (1 + 0.13 * k)
        x = throat([q * 0.55, q * 0.95, q, q * U(0.94, 1.0), q * 0.92, q * 0.6], pick("uuoou", "uooou", "ouuuo"), d, z, U(0.15, 0.7), U(0.004, 0.014), U(0.8, 0.95), rough=U(0, 0.03), vib=U(0.004, 0.018), vf=U(4, 6.5), a=0.25, r=0.8, B=U(0.8, 1.4))
        y = y + (np.concatenate([np.zeros(int(0.35 * k * SR)), x])[: len(x)] if k else x) * (1 - 0.25 * k)
    return RV(y, 2.0, U(0.3, 0.8)) + 0.002 * pink(len(RV(y, 2.0, 0.3)) / SR + 0.01)[: len(RV(y, 2.0, 0.3))]


def gulls():
    f, z = LU(900, 2000), U(1.2, 1.9)
    it, t = [], 0.0
    for i in range(6):
        L = 0.55 if i in (0, 5) else U(0.18, 0.28)
        it.append((t, throat([f * 0.8, f * U(1.2, 1.5), f * 1.1, f * 0.75], pick("iAa", "iaA"), L, z, U(0.05, 0.5), 0.015, U(0.5, 0.85), rough=U(0, 0.06), a=0.02, r=0.08, B=U(0.5, 0.9), drive=U(0.5, 3)), U(0.7, 1)))
        t += L + U(0.06, 0.16)
    return air(M(t + 0.2, *it), 0.9, 0.3) 


def hens():
    f, z = LU(380, 760), U(1.1, 1.6)
    c = lambda k=1.0, L=0.08: throat([f * k, f * 1.3 * k, f * 0.85 * k], "oA", L, z, U(0.3, 1.2), 0.04, U(0.6, 0.85), rough=U(0.04, 0.2), a=0.004, r=0.03, B=U(0.6, 1.2), drive=U(1, 4))
    it, t = [], 0.0
    for i in range(5):
        it.append((t, c(U(0.95, 1.1)), U(0.6, 0.9)))
        t += U(0.16, 0.27)
    it.append((t, throat([f, f * 1.9, f * 1.75, f * 1.2], "oAA", 0.42, z, 0.5, 0.03, 0.75, rough=0.06, a=0.01, r=0.1, B=0.7, drive=2.5)))
    return air(M(t + 0.7, *it), 0.4, 0.2)


def donkey():
    f, z = LU(420, 800), U(0.9, 1.3)
    it, t = [], 0.0
    for i in range(3):
        it.append((t, throat([f, f * 1.15, f * 1.05], pick("iA", "eA"), 0.42, z, U(0.8, 1.6), 0.03, U(0.6, 0.8), rough=U(0.04, 0.15), drive=U(1, 3), a=0.04, r=0.05), 0.8))
        it.append((t + 0.46, throat([f * 0.42, f * 0.36, f * 0.3], "Aa", 0.45, z * 0.85, U(0.4, 1), 0.04, U(0.7, 0.85), rough=U(0.05, 0.16), sub=U(0, 0.4), drive=U(1.5, 4), a=0.02, r=0.1)))
        t += U(0.92, 1.05)
    return air(M(t + 0.2, *it), 0.8, 0.3)


def elephant():
    f, z = LU(260, 620), U(0.6, 1.0)
    x = throat([f * 0.6, f * U(1, 1.2), f * U(1.1, 1.35), f, f * 0.6], pick("AaaA", "aAe", "eaa"), U(1.2, 1.9), z, U(0.4, 1.6), U(0.015, 0.05), U(0.3, 0.75), rough=U(0.05, 0.3), sub=U(0, 0.4), B=U(0.5, 1.2), a=0.03, r=0.35, drive=U(2, 7))
    return air(x, 1.2, 0.35)


def camel():
    f = LU(85, 230)
    x = throat([f, f * U(1.1, 1.4), f * 0.95, f * U(1.1, 1.5), f * 0.7], pick("OAaOo", "OaOaO", "uoaoO", "mOaO"), U(1.5, 2.1), U(0.65, 1.0), U(0.3, 1.2), 0.04, U(0.75, 0.92), rough=U(0.06, 0.25), sub=U(0, 0.6), B=U(0.8, 1.6), drive=U(1, 4), a=0.08, r=0.35)
    return air(x, 0.6, 0.25)


def scream(d, f=(620, 1200), v="aaaA"):
    q = LU(*f)
    x = throat([q * 0.8, q * U(1.1, 1.3), q * 1.15, q * 1.1, q * 0.8], v, d, U(1.0, 1.35), U(0.4, 1.4), U(0.012, 0.03), U(0.4, 0.85), rough=U(0.04, 0.22), sub=U(0, 0.35), vib=U(0, 0.02), a=0.03, r=min(0.4, d / 3), B=U(0.6, 1.4), drive=U(1, 5))
    return air(x, 0.7, 0.28)


def laughs(n, f, size, d=2.6, stereo=True):
    o = np.zeros((int(d * SR), 2))
    for i in range(n):
        q = LU(*f)
        x = ha(q, pick("a", "A", "e", "O"), int(g_().integers(5, 10)), U(0.13, 0.22), U(*size), U(0.07, 0.12), U(0.02, 0.07), U(0.5, 2))
        t, p, g = int(U(0, d * 0.4) * SR), U(-0.9, 0.9), U(0.35, 1)
        x = x[: len(o) - t]
        o[t : t + len(x), 0] += x * g * (1 - max(0, p))
        o[t : t + len(x), 1] += x * g * (1 + min(0, p))
    h = np.stack([RV(o[:, 0], 1.0, 0.3, 5)[: len(o)], RV(o[:, 1], 1.0, 0.3, 6)[: len(o)]], 1)
    return h + 0.003 * pink(d)[:, None]


def tots(d, n=26, k=(1.35, 1.75), extra=14):
    "children: the bank read higher, and calls in between"
    a = folk(d, n, 0.3, k)
    for i in range(extra):
        f = LU(380, 820)
        x = throat([f, f * U(1.1, 1.5), f * U(0.8, 1.2)], pick("ea", "ie", "aA", "iA", "eA"), U(0.3, 0.8), U(1.2, 1.5), U(0.3, 1), 0.02, U(0.6, 0.86), rough=U(0, 0.08), drive=U(0.5, 3), a=0.03, r=0.1)
        t = int(U(0, max(0.05, d - 0.9)) * SR)
        x = x[: len(a) - t]
        p = U(-0.9, 0.9)
        a[t : t + len(x)] += x[:, None] * U(0.15, 0.45) * np.array([1 - max(0, p), 1 + min(0, p)])
    return a


def steps2(n, gap, d, floor="hard", f=(70, 120), jit=0.012):
    F, c = LU(*f), U(0.5, 1.6)
    lo, hi, tau = dict(hard=(700, 4200, 0.012), wood=(200, 1700, 0.02), sand=(500, 4500, 0.045), snow=(700, 5200, 0.05), stone=(900, 6000, 0.01))[floor]
    lo, hi = lo * U(0.7, 1.4), hi * U(0.7, 1.4)

    def one():
        k = U(0.9, 1.1)
        if floor in ("sand", "snow"):
            x = N1(GR(0.26, (900, 3000, 1500, 200), lo, hi, 0.0012 * c)) + 0.5 * ENV(band(noise(len(axis(0.26))), lo, hi), [0, 1, 0.5, 0.1, 0]) / 3
            return M(0.3, (0, x), (0, TH(F * k, 0.2, 1, 0.03, 0.2), 0.35))
        body = KN(LU(140, 420) if floor == "wood" else LU(300, 900), 0.12, 0.014, 0.3)
        return M(0.3, (0, smack(0.05, lo, hi, tau * c), 0.7), (0, TH(F * k, 0.22, 1.2, 0.026, 0.4), 0.7), (0, body, U(0.2, 0.6)), (U(0.05, 0.09), smack(0.08, lo, hi * 1.2, tau * 1.3 * c), U(0.25, 0.6)), (U(0.09, 0.13), rub(0.07, (lo, hi / 2, lo)), 0.12))

    return air(RP(one, n, gap, d, jit, 0.3), U(0.25, 0.6), U(0.2, 0.5), 0.002)


def applause(n, d, tail=False):
    o = np.zeros((int(d * SR), 2))
    b = U(0.7, 1.4)
    who = [(U(0, 0.3), U(0.19, 0.3), U(-0.9, 0.9), U(0.2, 1), LU(700, 2400), U(0.004, 0.012)) for _ in range(n)]
    for s, gap, p, g, f, tau in who:
        t = s
        while t < d - 0.12:
            m = len(axis(0.07))
            e = np.arange(m) / SR
            y = noise(m) * np.exp(-e / tau)
            y = N1(reson(y, f * U(0.9, 1.1), f * 0.55 * b)) + 0.35 * N1(band(y, 1500, 10000))
            i = int(t * SR)
            o[i : i + m, 0] += y * g * (1 - max(0, p))
            o[i : i + m, 1] += y * g * (1 + min(0, p))
            t += gap * U(0.86, 1.14)
    r = U(0.2, 0.5)
    return np.stack([RV(o[:, 0], 0.9, r, 5)[: len(o)], RV(o[:, 1], 0.9, r, 6)[: len(o)]], 1)


def bells(f, d, tau, k=1.0):
    "a church bell: hum, prime, tierce, quint, nominal and the high ones, each pair slightly apart"
    x = axis(d)
    P = ((0.5, 0.6, 1.0), (1, 0.8, 0.75), (1.19, 0.7, 0.55), (1.5, 0.35, 0.4), (2, 1.0, 0.42), (2.52, 0.4, 0.24), (3.01, 0.5, 0.2), (4.1, 0.4, 0.13), (5.43, 0.3, 0.09), (6.8, 0.2, 0.06))
    y = sum(a * (np.sin(PI2 * f * m * x + i) + 0.7 * np.sin(PI2 * f * m * (1 + 0.0016 * U(0.5, 1.5)) * x)) * np.exp(-x / (tau * t)) for i, (m, a, t) in enumerate(P) if f * m < 15000)
    return AR(y + 1.4 * k * NZ(d, 1200, 8000, 0.012, 0.0004) + 0.5 * NZ(d, 200, 1500, 0.03, 0.0004), 0.0005, 0.05)


def bubbling(d, n):
    a, b, z = LU(120, 400), LU(500, 1700), U(0.05, 0.6)
    y = drops(d, n, (a, b)) + 0.5 * drops(d, n // 2, (a * 0.6, b * 0.6))
    return N1(y) + z * N1(band(noise(len(y)), 300, U(1200, 5000)) * (1 + 0.6 * smooth(d, 14)))


def flush():
    d = U(3.2, 4.2)
    n = len(axis(d))
    w = band(noise(n), U(80, 300), U(2500, 7000)) * np.interp(axis(d), [0, 0.15, 1.6, 2.6, d], [0, 1, 0.9, 0.45, 0.1]) * (1 + 0.35 * smooth(d, U(14, 40)))
    g = drops(d, 170, (150, 900)) * np.interp(axis(d), [0, 0.8, 2.2, d - 0.3, d], [0.4, 0.7, 1.6, 1.4, 0])
    return air(N1(w) + U(0.3, 1.1) * N1(g), 0.5, 0.3)


def static(d, lo=300, hi=9000):
    return N1(band(noise(len(axis(d))), lo, hi) + 3 * GR(d, 160, 800, 9000, 0.001))


def talkers(d, n, k=(0.86, 1.18), tel=False):
    x = folk(d, n, 0.3, k)
    return x


def loop(fn, d):
    "a background that runs into itself"
    x = np.asarray(fn(d + 1.0))
    if x.ndim == 1:
        x = ST(x, 0.5)
    return LOOP(x[: int((d + 1) * SR)], 1.0)


def mix(d, *it):
    o = np.zeros((int(d * SR), 2))
    for x, g in it:
        x = np.asarray(x)
        x = x if x.ndim == 2 else np.stack([x, x], 1)
        n = min(len(o), len(x))
        o[:n] += x[:n] / (np.sqrt((x[:n] ** 2).mean()) + 1e-9) * g
    return o


def sp(d, n, fn):
    "single noises here and there in a background"
    return SC(lambda: fn(), d, n)


FAT = {
 1: lambda: air(RP(lambda i: cry(400 + 25 * (i % 3), 0.95, 1.45), 4, 1.05, 4.4), 0.4, 0.2),
 2: lambda: air(M(3.4, *[(i * 0.55 + U(-0.05, 0.05), say(j, U(1.4, 1.75)), U(0.7, 1)) for i, j in enumerate((24, 25, 26, 27, 24, 28))]), 0.9, 0.35),
 4: lambda: air(RP(lambda: rub(U(0.1, 0.18), (LU(300, 900), LU(1500, 4500), LU(400, 1200)), 0.008, 0.06, U(0.1, 0.6)) * 0.8 + 0.3 * fit(smack(0.05, 200, 2500, 0.01), len(axis(0.1)))[0], 8, U(0.13, 0.2), 1.7, 0.02, 0.5), 0.3, 0.2, 0.004),
 7: goose,
 8: lambda: air(RP(lambda: ENV(rub(0.1, (LU(250, 700), LU(900, 3000), LU(300, 800)), 0.02, 0.05, U(0, 0.3)), [0.1, 1, 0.5, 0]) + 0.5 * fit(TH(LU(60, 160), 0.1, 1, 0.02, 0.8), len(axis(0.1))), 12, U(0.085, 0.15), 1.9, 0.008, 0.35), 0.3, 0.2, 0.004),
 12: lambda: air(M(0.7, (0, smack(0.12, LU(300, 900), LU(3000, 9000), LU(0.006, 0.02))), (0, TH(LU(90, 180), 0.25, 3, 0.03, 1.2), 0.7), (0.012, clap(U(0.9, 1.6)), 0.6), (0.14, say(35, U(1.0, 1.2)), 0.45)), 0.3, 0.2),
 13: lambda: scream(2.4),
 15: lambda: air(RP(lambda: M(0.4, (0, KN(LU(150, 420), 0.25, LU(0.012, 0.035), 0.9)), (0, smack(0.06, 500, LU(3000, 8000), 0.005), 0.8), (0, TH(LU(80, 150), 0.25, 2, 0.03, 0.8), 0.6)), 3, U(0.36, 0.5), 1.9, 0.01, 0.1), 1.0, U(0.3, 0.7)),
 16: lambda: shout(pick("uoo", "ooo", "OOo", "oOu", "uou"), (LU(90, 140), LU(260, 460)), U(1.4, 2.2), 40, U(0.06, 0.2), noise_=U(0.2, 1.4), wet=U(0.2, 0.7), sweep=(U(0.9, 1.05), 1.1, U(0.75, 1.0))),
 17: lambda: air(M(3.0, (0, ENV(motor(1.7, LU(24, 60), (90, 210, LU(380, 700)), U(0.4, 1.6)), [1, 0.8, 0.3]), 0.7), (0.25, T([LU(2000, 3400), LU(1300, 2100)], 1.25, "tri", 0.01, 28) * 0.18), (1.55, N1(ENV(band(noise(len(axis(1.0))), LU(600, 2000), 11000), [0, 1, 0.55, 0.3, 0.12, 0])), 0.9), (1.5, TH(60, 0.4, 2, 0.05, 1), 0.4)), 0.4, 0.2, 0.004),
 20: lambda: RV(sneeze(U(0.9, 1.3), LU(170, 360)), 1.6, U(0.3, 0.8)),
 22: lambda: air(np.concatenate([SP(say(j), np.linspace(a, b, 6)) for j, a, b in ((8, 1.6, 2.6), (3, 2.6, 3.4), (10, 3.2, 3.8), (17, 3.6, 4.0), (6, 3.8, 3.0), (2, 3.0, 2.6))]) * 0.8, 0.2, 0.1),
 24: lambda: air(M(2.6, *[(i * 0.12 + U(0, 0.02), M(0.05, (0, KN(LU(1500, 4200), 0.04, 0.003, 1.2)), (0.008, smack(0.03, 2000, 9000, 0.002), 0.6)), U(0.35, 0.6)) for i in range(8)], (1.12, slam(LU(70, 130), 0.5, 0.35)[: int(0.5 * SR)], 0.7), (1.35, door((LU(180, 420), LU(500, 900), LU(1100, 2200)), 1.1), 0.8)), 0.6, 0.3, 0.003),
 26: lambda: air(M(2.1, (0, RP(lambda: paper2(0.03, 3500) + 0.5 * fit(smack(0.02, 1500, 9000, 0.002), len(axis(0.03))), 44, U(0.032, 0.045), 1.75, 0.001, 0.15)), (0, ENV(motor(1.75, LU(60, 130), (LU(200, 500), LU(700, 1400), 2600), 1.2), [0.2, 1, 1, 0.8, 0]), U(0.1, 0.35)), (1.78, KN(1400, 0.08, 0.008, 1), 0.7)), 0.2, 0.15, 0.003),
 27: lambda: slam(LU(45, 90), 1.2, U(0.2, 0.7), U(0.2, 0.7)),
 28: lambda: air(M(2.0, *[(i * 0.45, door((LU(180, 500), LU(500, 1100), LU(1200, 2600)), U(0.28, 0.4), (LU(20, 60), LU(50, 140), LU(30, 80)))) for i in range(3)], (1.45, slam(80, 0.4)[: int(0.4 * SR)], 0.6)), 0.5, 0.3, 0.003),
 30: lambda: RV(M(5.0, (0, bells(LU(180, 420), 4.8, 1.8)), (1.9, bells(LU(180, 420), 3.0, 1.6), 0.85)), 2.2, U(0.2, 0.5)),
 31: lambda: air(M(1.3, *[(t, FL(np.tanh(T([q * 0.85, q, q * 0.98, q * 0.8], L, "saw", U(0.01, 0.05), U(22, 40), 0.01, 0.04) * 2), 350, LU(3500, 8000)) + 0.12 * NZ(L, 1500, 9000), 1) for q in [LU(260, 620)] for t, L in ((0, 0.28), (0.4, 0.75))]), 0.4, 0.25),
 34: lambda: air(M(1.6, (0, TH(LU(90, 220), 0.25, 5, 0.03, 2.2)), (0, smack(0.2, 300, 12000, LU(0.008, 0.03)), 1.4), (0.03, GR(1.4, (LU(400, 1500), 200, 40, 8), 1500, 12000, 0.0012), 1.2)), U(0.5, 1.3), 0.4, 0.002),
 35: lambda: air(M(2.9, *[(t * 0.19, fit(PK(mus.hz(n), 0.32, 0.985, 0.6), len(axis(0.32))) + 0.4 * fit(PK(mus.hz(n + 12), 0.25, 0.98, 0.5), len(axis(0.32)))) for t, n in ((0, 52), (2, 55), (4, 54), (6, 51), (9, 52), (11, 47), (12, 40))]), 0.9, 0.35),
 36: lambda: air(M(0.5, (0, smack(0.03, LU(800, 2500), 9000, 0.0025)), (0, KN(LU(900, 2600), 0.04, 0.004, 0.8), 0.7), (0.028, rub(0.05, (3000, 6000, 4000)), 0.25), (U(0.07, 0.13), smack(0.03, LU(600, 2000), 8000, 0.003), 0.9), (U(0.075, 0.135), KN(LU(500, 1500), 0.05, 0.005, 0.8), 0.7)), 0.15, 0.15, 0.003),
 37: cat,
 43: lambda: mix(3.6, (folk(3.6, 40, 0.3), 1), (steps2(16, 0.21, 3.6, "hard", jit=0.06), 0.16)),
 44: lambda: air(M(2.2, (0, door((LU(500, 900), LU(1200, 2200), LU(2400, 4200)), 1.5, (30, 60, 38, 50))), *[(0.18 + i * 0.32, M(0.08, (0, KN(LU(600, 1300), 0.07, 0.006, 1)), (0.01, tin(LU(900, 1800), 0.07, 0.02, 5), 0.5)), 0.7) for i in range(5)], (1.75, slam(120, 0.35, 0.5)[: int(0.35 * SR)], 0.7)), 0.4, 0.3, 0.003),
 46: lambda: air(bubbling(3.4, int(U(60, 260))), 0.25, 0.15),
 50: lambda: ENV(N1(band(pink(3.8), 22, LU(110, 320)) * (1 + 0.5 * smooth(3.8, U(5, 12)))) + U(0.05, 0.25) * N1(GR(3.8, 60, 120, 1400, 0.02)) + 0.08 * band(pink(3.8), 200, 2500), [0.1, 0.8, 1, 0.9, 1, 0.5, 0.05]),
 51: wolf,
 53: lambda: air(TEL(np.concatenate([say(j, U(0.92, 1.05)) for j in (15, 11, 18)])) + 0.0, 1.2, 0.5, 0.01),
 54: lambda: air(M(1.1, (0, TH(LU(90, 170), 0.3, 3, 0.04, 1.6)), (0, crumbs(0.9, (LU(1200, 4000), 700, 120, 10), LU(400, 900), LU(4000, 9000), 0.0018), 0.9), (0.03, crumbs(0.5, (500, 90), 200, 1400, 0.007), 0.6)), 0.3, 0.2),
 55: lambda: big("rex"),
 57: lambda: air(RP(lambda: M(0.22, (0, N1(GR(0.13, (LU(1200, 5000), 900, 100), LU(900, 2200), LU(6000, 12000), 0.0011)), 1), (0.005, N1(GR(0.12, (400, 60), 300, 2000, 0.004)), 0.5)), 6, U(0.28, 0.36), 2.2, 0.02, 0.3), 0.12, 0.12, 0.004),
 60: lambda: air(M(0.8, (0, TH(LU(48, 95), 0.4, LU(1.2, 3), LU(0.035, 0.09), 1.6)), (0, smack(0.3, 120, LU(1200, 4000), LU(0.02, 0.05)), 0.9), (0.03, rub(0.25, (900, 1800, 500), 0.01, 0.15), 0.18)), 0.35, 0.3, 0.003),
 61: lambda: air(door((LU(160, 480), LU(480, 1100), LU(1200, 3000)), 1.9, (LU(10, 30), LU(25, 70), LU(14, 40), LU(30, 90))), U(0.3, 0.8), 0.3, 0.004),
 64: lambda: air(M(3.4, *[(i * 1.7, N1(ENV(sum(reson(noise(len(axis(0.95))) * (np.exp(-((np.cumsum(LU(22, 60) * (1 + 0.1 * smooth(0.95, 8))) / SR) % 1) * U(3, 9))), F, F * 0.5) for F in (LU(180, 380), LU(500, 1100), LU(1500, 2600))), [0, 0.6, 1, 0.9, 0.2]))) for i in range(2)], *[(1.0 + i * 1.7, N1(blow(0.6, (900, 600, 400), 0.5, 0.15, 0.3)), 0.22) for i in range(2)]), 0.35, 0.25, 0.003),
 65: lambda: air(M(0.7, (0, KN(LU(380, 1100), 0.25, LU(0.015, 0.05), 0.8)), (0, smack(0.05, 700, 6000, 0.004), 0.6), (0, TH(LU(110, 200), 0.2, 2, 0.025, 0.5), 0.4)), 0.3, 0.25),
 71: lambda: air(np.concatenate([say(39, 1.05)[: int(L * SR)] * np.minimum(1, np.arange(int(L * SR))[::-1] / 900) for L in (0.12, 0.13, 0.12, 0.15)] + [say(39, 1.05)]), 0.25, 0.15),
 72: lambda: air(M(1.1, (0, N1(ENV(band(noise(len(axis(0.85))), LU(500, 1500), 12000) * (0.25 + np.exp(-((np.cumsum(LU(60, 260) * (1 + 0.15 * smooth(0.85, 20))) / SR) % 1) * U(3, 10))), [0.4, 1, 0.9, 1])), 1), (0.85, smack(0.1, 800, 10000, 0.012), 1)), 0.2, 0.15, 0.003),
 73: lambda: air(ha(LU(360, 620), pick("A", "a", "e", "i"), 7, U(0.17, 0.24), U(1.3, 1.6), U(0.09, 0.14), U(-0.01, 0.05), U(0.3, 1.5)), 0.35, 0.2),
 74: lambda: air(RP(lambda: M(0.2, (0, KN(LU(300, 700), 0.12, LU(0.008, 0.02), 1.0)), (0, smack(0.04, 600, 5000, 0.004), 0.5), (0, TH(130, 0.15, 1.5, 0.02, 0.4), 0.3)), 6, 0.42, 2.8, 0.03, 0.2), 0.6, 0.35, 0.002),
 75: lambda: air(M(2.2, *[(t, M(0.3, (0, TH(LU(80, 170) * k, 0.25, LU(2, 5), LU(0.02, 0.05), 0.9)), (0, smack(0.06, LU(300, 800), LU(2500, 6000), 0.006), 0.8), (0.004, KN(LU(260, 480) * k, 0.12, 0.018, 0.2), 0.4)), g) for t, k, g in ((0, 1, 1), (0.6, 1.5, 0.75), (1.2, 0.7, 1))]), 0.4, 0.25, 0.002),
 76: lambda: M(3.0, (0, N1(blow(0.75, (LU(500, 1100), LU(1600, 3200)), U(0.4, 0.8), 0.15, 0.03)), 0.9), *[(1.0 + i * 0.8 + j, TH(f, 0.3, 1.0, 0.05, 0.25), g) for i in range(2) for j, f, g in ((0, 58, 0.9), (0.24, 50, 0.6))], (0, band(pink(3.0), 100, 4000), 0.004)),
 78: hens,
 79: lambda: air(N1(sum(fit(np.zeros(int(t * SR)).tolist() + list(M(0.03, (0, KN(LU(2200, 3400), 0.02, 0.0015, 1.4)), (0, smack(0.02, 2500, 12000, 0.0012), 1)) * U(0.5, 1)), len(axis(0.95))) for t in np.cumsum(np.linspace(U(0.016, 0.026), U(0.006, 0.011), int(U(38, 60))))) + 0.3 * fit(rub(0.8, (1800, 4500, 6500)), len(axis(0.95)))), 0.15, 0.15, 0.003),
 80: lambda: FL(M(3.6, *[(i * 1.7, N1(blow(0.7, (LU(300, 700), LU(900, 1900)), U(0.4, 0.9), 0.2, 0.1)), 0.7) for i in range(2)], *[(0.85 + i * 1.7, N1(blow(0.75, (LU(900, 2000), LU(350, 700)), U(0.4, 0.9), 0.1, 0.35)), 1) for i in range(2)]), 120, LU(1800, 4500)) + 0.004 * pink(3.6)[: len(axis(3.6))],
 81: lambda: air(M(1.9, (0, crumbs(1.7, (20, 200, 700, 1800, 200, 20), 700, 8000, 0.0016), 0.8), *[(t, M(0.12, (0, smack(0.05, 900, 9000, 0.004)), (0, KN(LU(300, 900), 0.1, 0.012, 1), 0.7)), g) for t, g in ((0.35, 0.7), (0.62, 0.8), (0.95, 1), (1.02, 0.8))], (0.95, TH(70, 0.4, 2, 0.06, 1.4), 0.7)), 0.5, 0.3, 0.003),
 82: lambda: air(M(3.0, *[(i * 0.95, M(0.2, (0, KN(LU(280, 600), 0.14, 0.014, 1)), (0, smack(0.04, 700, 5000, 0.004), 0.5)), 0.9) for i in range(3)], *[(0.42 + i * 0.95, M(0.3, (0, TH(90, 0.2, 1.2, 0.025, 0.6)), (0, smack(0.08, 400, 3500, 0.012), 0.8), (0.06, smack(0.1, 500, 4000, 0.02), 0.4)), 0.7) for i in range(3)]), 0.5, 0.35, 0.002),
 83: lambda: air(M(1.5, (0, paper2(0.35, LU(900, 5000))), (0.45, paper2(0.25, LU(900, 5000)), 0.7), (0.78, paper2(0.4, LU(900, 5000)), 0.9)), 0.12, 0.1, 0.003),
 84: lambda: RV(say(pick(1, 7, 13, 21), 0.96), 2.0, 0.55),
 88: lambda: air(RP(lambda: M(0.2, (0, throat([LU(1100, 1700), LU(1700, 2800), LU(1300, 1900)], "i", 0.1, 1.6, 0.1, 0.02, 0.4, a=0.01, r=0.03, B=0.6, drive=2), 0.8), (0.02, smack(0.08, 500, 4000, 0.012), 0.35)), 5, 0.38, 2.2, 0.02, 0.2), 0.4, 0.25, 0.002),
 89: lambda: air(RP(lambda: M(0.05, (0, KN(LU(1800, 3800), 0.03, 0.002, 1.3)), (0.004, smack(0.02, 2500, 10000, 0.0015), 0.7)), 26, lambda i: 0.032 + i * i * 0.00028, 2.1, 0.001, 0.25), 0.2, 0.2, 0.003),
 96: lambda: air(M(2.6, (0, N1(blow(0.9, (300, 900, 1600), 0.7, 0.4, 0.05)), 0.35), (0.1, big("bear")[: int(0.7 * SR)] * np.linspace(0.2, 1, int(0.7 * SR)), 0.4), (0.95, N1(ENV(band(noise(len(axis(1.3))), 150, 8000), [1, 0.6, 0.25, 0.1, 0])), 1), (0.95, throat([210, 150, 80], "iaO", 0.6, 0.7, 1.5, 0.06, rough=0.2, drive=4, a=0.004, r=0.3), 0.8), (0.95, TH(52, 0.8, 3, 0.15, 1.5), 0.8)), 1.3, 0.35),
 97: lambda: ENV(N1(flame(1.9, 1.0, LU(20, 300))) + U(0.1, 0.5) * N1(band(noise(len(axis(1.9))), 500, 7000)), [0, 1, 0.85, 0.7, 0.4, 0]),
 98: lambda: air(RP(lambda: tin(LU(1400, 4500), 0.3, LU(0.03, 0.12), 6, 0.5), 16, U(0.08, 0.14), 2.2, 0.04, 0.7), 0.3, 0.2, 0.002),
 101: lambda: RV(throat([LU(55, 90), LU(110, 180), LU(100, 160), LU(50, 70)], pick("oaaOu", "OaaO", "uaaOu"), 3.0, U(0.5, 0.8), U(0.8, 2), 0.02, U(0.86, 0.94), rough=U(0.02, 0.12), sub=U(0, 0.4), a=0.5, r=1.0, B=1.2, drive=U(0.3, 2)), 1.6, 0.4),
 105: lambda: air(FL(purr(3.0, U(22, 30)), 90, LU(900, 3500)), 0.15, 0.1, 0.002),
 106: lambda: tots(2.0, 14, (1.7, 2.2), 26),
 107: lambda: mix(3.8, (M(3.8, (0, sneeze(1.1, LU(200, 320)), 1.0)), 0.5), (M(3.8, (0.75, gale(3.0, (400, 1300, 700, 1200, 300), 0.7, 0.4, U(0, 0.3)), 1)), 1)),
 109: lambda: air(fart(U(0.8, 1.4), (LU(60, 130), LU(60, 130), LU(70, 180), LU(50, 100))), 0.25, 0.15, 0.002),
 110: lambda: air(RP(lambda: N1(ENV(rub(0.16, (LU(400, 900), LU(1500, 3200), LU(600, 1100)), 0.03, 0.05, 0.1), [0.2, 1, 0.6, 0.1]) + 0.9 * fit(drops(0.15, 9, (500, 1800)), len(axis(0.16)))), 7, U(0.2, 0.28), 2.0, 0.02, 0.4), 0.12, 0.12, 0.004),
 113: lambda: M(3.4, *[(i * 0.92 + j, FL(TH(f, 0.35, 0.9, t, 0.5), 25, LU(160, 420)), g) for i in range(4) for j, f, t, g in ((0, LU(48, 62), 0.05, 1), (U(0.26, 0.32), LU(56, 74), 0.035, 0.7))], (0, FL(pink(3.4), 25, 300), 0.01)),
 119: lambda: air(many(lambda: smack(0.02, LU(1500, 3000), 11000, 0.0012) * U(0.3, 1), int(U(90, 260)), 3.0) + 0.5 * RP(lambda: smack(0.03, 1200, 8000, 0.002), 34, 0.085, 3.0, 0.004, 0.4), 0.2, 0.2, 0.003),
 121: lambda: air(M(2.4, (0, ENV(N1(TR(sum(reson(noise(len(axis(2.2))) * (1 + 0.8 * smooth(2.2, 40)), F, 60) for F in (LU(700, 1100), LU(1500, 2300), LU(3000, 4200))), U(5, 9), 0.7)) + 0.3 * N1(GR(2.2, (160, 90, 40), 1500, 9000, 0.002)), [1, 0.8, 0.6, 0.3, 0])), *[(t, tin(LU(800, 1500), 0.3, 0.06, 7, 0.6), g) for t, g in ((0, 1), (0.42, 0.7), (0.95, 0.5), (1.6, 0.35))]), 0.5, 0.3, 0.002),
 122: lambda: tots(2.4, 18, (1.3, 1.65), 34),
 124: lambda: air(RP(lambda: N1(ENV(rub(U(0.1, 0.2), (LU(2000, 4000), LU(3000, 6000), LU(2000, 4000)), 0.006, 0.02, 0.8), [1, 0.7, 0.5])), 9, U(0.18, 0.26), 2.3, 0.03, 0.4) + 0.4 * RP(lambda: smack(0.03, 700, 6000, 0.003), 9, 0.22, 2.3, 0.03), 0.3, 0.2, 0.003),
 125: lambda: air(M(2.6, *[(sum(0.5 * 0.68**j for j in range(i)), tin(LU(480, 900), 0.9, LU(0.1, 0.35) * 0.85**i, 8, 0.7), 0.85**i) for i in range(9)]), 0.8, 0.3, 0.002),
 126: gulls,
 127: lambda: air(M(2.0, (0, N1(blow(1.6, (LU(1400, 3200), LU(700, 1200), LU(300, 600)), U(0.5, 1), 0.12, 0.9)), 1), (0.05, GR(1.0, (500, 60), 2500, 10000, 0.0011), 0.25), (0.1, throat([190, 150, 110], "aou", 1.3, 0.95, 2.5, 0.02, 0.9, a=0.2, r=0.7), 0.16)), 0.35, 0.2, 0.002),
 128: lambda: air(M(2.4, (0, door((LU(200, 380), LU(600, 1100), LU(1500, 2600)), 1.2, (18, 40, 26))), (1.25, slam(LU(55, 100), 0.9, U(0.4, 1.0))[: int(1.1 * SR)], 1)), 1.4, 0.45, 0.003),
 129: lambda: air(np.concatenate([FL(np.tanh(T([f, f * k], L, "saw", 0, 1, 0.004, 0.01) * 2.5), 300, 7000) for f, k, L in [(LU(480, 1000), U(1.0, 1.6), U(0.25, 0.5))] for _ in range(6)]), 0.8, 0.35),
 130: lambda: air(M(2.0, (0, tin(LU(260, 600), 1.2, 0.25, 10, 1.2)), (0, smack(0.1, 500, 9000, 0.01), 0.7), *[(U(0.03, 1.0) ** 1.3, tin(LU(900, 3800), 0.4, LU(0.03, 0.1), 6, 0.7), U(0.2, 0.7)) for _ in range(16)], *[(0.5 + 0.3 * 0.7**j * j, tin(520, 0.4, 0.09, 8, 0.6), 0.5 * 0.8**j) for j in range(6)]), 0.7, 0.3),
 131: flush,
 133: lambda: mix(3.0, (np.stack([RV(folk(3.0, 26, 0.2)[:, c], 2.2, 0.8, 5 + c)[: int(3.0 * SR)] for c in (0, 1)], 1), 1)),
 136: lambda: steps2(12, 0.235, 3.0, "hard", (70, 120), 0.006),
 147: lambda: applause(int(U(18, 46)), 3.4),
 148: lambda: air(RP(lambda i: N1(ENV(band(noise(len(axis(0.32))), LU(400, 1200), LU(4000, 9000)), [0.2, 1, 0.9, 0.3])) if i % 2 == 0 else 0.45 * N1(ENV(band(noise(len(axis(0.24))), LU(900, 1800), 9000), [0.1, 0.8, 0.5, 0])) + 0.2 * fit(KN(600, 0.06, 0.006), len(axis(0.24))), 8, 0.38, 3.3, 0.02, 0.1), 0.25, 0.2, 0.003),
 149: lambda: air(M(1.0, *[(t, M(0.22, (0, ENV(rub(0.16, (LU(2500, 5000), LU(5000, 9000)), 0.01, 0.01, 0.3), [0.3, 0.7, 1])), (0.16, smack(0.04, 2500, 12000, 0.003), 1), (0.16, tin(LU(2600, 5200), 0.06, 0.012, 5, 0.5), 0.4)), 1) for t in (0, 0.33)], (0.62, paper2(0.2, 3000), 0.4)), 0.2, 0.15, 0.003),
 154: goat,
 155: lambda: air(RP(lambda: rub(U(0.2, 0.3), (LU(900, 1600), LU(2200, 4200), LU(1100, 1900)), 0.05, 0.1, 0.4), 4, 0.33, 1.7, 0.03, 0.3), 0.15, 0.1, 0.003),
 156: lambda: big("bear"),
 161: dogs,
 166: lambda: shout(pick("uuu", "uu", "ouu", "uuo"), (LU(70, 110), LU(180, 330)), U(2.2, 3.0), 44, U(0.1, 0.25), (0.85, 1.1), U(0.2, 0.6), U(0.1, 0.8), (U(1.0, 1.12), 1.0, U(0.8, 0.95)), a=0.2),
 172: elephant,
 177: lambda: mix(4.8, (gale(4.8, (LU(200, 500), LU(600, 1500), LU(300, 700), LU(700, 1500), LU(200, 500)), U(0.4, 0.9), U(0.3, 0.7), U(0.1, 0.5)), 1), (rain(4.8), U(0.1, 0.6)), (M(4.8, (1.5, ENV(N1(band(pink(3.2), 25, LU(140, 400)) * (1 + 0.6 * smooth(3.2, 9))), [0.2, 1, 0.7, 0.8, 0.3, 0.1, 0]))), U(0.2, 1.0))),
 178: lambda: steps2(7, 0.36, 2.9, "wood", (80, 150)),
 180: lambda: air(M(3.0, (0, door((LU(120, 260), LU(350, 700), LU(900, 1700)), 1.8, (9, 18, 12, 30))), (1.95, slam(LU(45, 80), 0.9, 0, 0.9)[: int(1.0 * SR)], 1)), 1.5, 0.45, 0.003),
 185: lambda: RV(M(3.0, (0, SP(say(30, U(1.0, 1.3)), np.linspace(1.05, U(0.55, 0.8), 9))), (0, band(pink(3.0), 200, 3000), 0.003)), 1.8, 0.45),
 186: lambda: air(M(2.8, (0, N1(band(pink(2.8), 25, 260) * (1 + 0.6 * smooth(2.8, 14))), 0.8), (0, RP(lambda: M(0.1, (0, KN(LU(250, 1300), 0.08, 0.008, 1)), (0, smack(0.03, 500, 6000, 0.003), 0.6)), 44, 0.06, 2.8, 0.02, 0.7), 0.5), (0, RP(lambda: BL(U(2200, 4800), 0.15, 0.02, "glass"), 18, 0.15, 2.8, 0.05, 0.7), 0.2)), 0.4, 0.3, 0.003),
 187: lambda: air(bubbling(2.6, int(U(16, 60))), 0.3, 0.2),
 189: lambda: air(RP(lambda: rub(U(0.22, 0.34), (LU(700, 1500), LU(1600, 3200), LU(800, 1600)), 0.06, 0.1, U(0.3, 1.2)), 4, 0.45, 2.1, 0.03, 0.3), 0.15, 0.12, 0.003),
 191: lambda: air(M(3.4, (0, ENV(N1(band(pink(3.2), 35, LU(200, 600)) * np.clip(1 + 0.9 * smooth(3.2, U(9, 18)), 0, 4)), [0.6, 0.9, 1, 1, 0.5]), 1), (0, ENV(N1(GR(3.2, (90, 160, 260, 200), 200, 3500, 0.005)), [0.5, 0.8, 1, 0.6]), U(0.2, 0.6)), *[(sum(0.4 - 0.022 * j for j in range(i)), M(0.3, (0, TH(LU(60, 110), 0.25, 1.5, 0.04, 1.6)), (0, KN(LU(110, 260), 0.15, 0.02, 0.8), 0.5)), U(0.3, 0.7)) for i in range(9)]), 0.8, 0.35, 0.002),
 195: donkey,
 197: lambda: steps2(5, 0.55, 3.0, "snow", (60, 100)),
 201: lambda: REV(air(M(1.6, (0, smack(0.12, 1500, 12000, 0.02), 1), *[(U(0, 1) ** 2 * 1.0, tin(LU(2400, 7000), 0.35, LU(0.02, 0.08), 5, 0.8), U(0.1, 0.6)) for _ in range(46)]), 0.5, 0.25, 0.002)),
 204: lambda: air(throat([LU(110, 190), LU(170, 260), LU(120, 190), LU(80, 120)], pick("eAOo", "uaAO", "OeAu", "iAO"), U(0.7, 1.1), U(0.85, 1.05), U(0.6, 2), 0.05, U(0.75, 0.9), rough=U(0.15, 0.5), sub=U(0.1, 0.7), drive=U(1, 5), a=0.02, r=0.2, B=1.4), 0.3, 0.2, 0.002),
 209: lambda: air(M(2.4, (0, motor(1.7, LU(45, 110), (LU(180, 400), LU(600, 1200), 2400), 0.8), 0.5), (0.05, door((LU(500, 900), LU(1100, 1900), LU(2300, 3800)), 1.6, (20, 34, 26)), 0.7), (1.8, slam(90, 0.45, 0.6)[: int(0.45 * SR)], 0.9)), 0.4, 0.25, 0.003),
 212: lambda: air(M(2.4, (0, door((LU(300, 700), LU(800, 1600), LU(1800, 3400)), 0.95, (14, 40, 22))), (1.15, door((LU(300, 700), LU(800, 1600), LU(1800, 3400)), 0.9, (30, 16, 44)), 0.8), (2.1, KN(260, 0.2, 0.03, 0.8), 0.5)), 0.4, 0.25, 0.003),
}


# ---------------------------------------------------------------- third try for the hard ones: doors, big animals, cloth, wings, chewing
def creak(d, f=None, bright=None, gaps=None):
    "a hinge: it sticks and slips so fast that it sings, the note wanders and breaks off"
    f = f or [LU(90, 700) for _ in range(5)]
    n = len(axis(d))
    q = curve(f, d) * (1 + U(0.01, 0.06) * smooth(d, U(12, 40)))
    p = np.cumsum(q) / SR
    k = np.floor(p)
    m = (np.diff(k, prepend=0) > 0) * (1 + 0.3 * noise(n))
    e = lfilter([1], [1, -(U(0.2, 0.85) if bright is None else bright)], m) + U(0.0, 0.05) * noise(n)
    y = 0
    for i in range(6):
        F = LU(250, 6500)
        y = y + LU(0.3, 1) * reson(e, F, F * U(0.05, 0.3))
    y = N1(y) + U(0, 0.25) * N1(e)
    g = np.clip(U(0.3, 1.2) + (gaps if gaps is not None else U(0.3, 1.2)) * smooth(d, U(3, 9)), 0, 1.6)
    return AR(y * g, 0.03, 0.08)


def beast(kind):
    d = U(1.7, 2.6)
    n = len(axis(d))
    f = LU(35, 85) if kind == "bear" else LU(60, 200)
    q = curve([f, f * U(1.1, 1.8), f * U(1, 1.6), f * U(0.6, 0.9)], d) * (1 + U(0.03, 0.2) * smooth(d, U(15, 60)))
    p = np.cumsum(q) / SR
    ph = p % 1
    air_ = noise(n) * (U(0.1, 0.6) + np.exp(-ph * U(2, 8)))
    hit = (np.diff(np.floor(p), prepend=0) > 0) * (1 + 0.5 * noise(n)) * U(0, 12)
    s = lfilter([1], [1, -U(0.3, 0.9)], air_ + hit)
    z = U(0.45, 0.85)
    y = 0
    v = pick("OaaO", "oaAu", "aaao", "eaaO")
    for i, c in enumerate(v):
        w = np.clip(1 - np.abs(axis(d) / d * 3 - i), 0, 1)
        y = y + w * sum(a * reson(s, F * z, B) for a, F, B in zip((1, U(0.4, 1), U(0.2, 0.6), U(0.1, 0.4)), FM[c], (U(100, 260), U(120, 300), U(160, 400), 400)))
    y = N1(ENV(N1(y), [0, U(0.4, 1), 1, U(0.5, 0.9), 0.3, 0]))
    dr = U(0.5, 4)
    return air(np.tanh(y * dr) / np.tanh(dr), U(0.5, 1.2), U(0.2, 0.45), 0.002)


def crowdsay(ids, n, d, k, stretch=1.0, extra=0.3, sp=0.25):
    "the bank calls it out together"
    o = np.zeros((int(d * SR), 2))
    for i in range(n):
        x = say(int(ids[i % len(ids)]), LU(*k))
        t, p, g = int(abs(g_().normal(0, sp)) * SR), U(-0.9, 0.9), U(0.35, 1)
        x = x[: len(o) - t]
        o[t : t + len(x), 0] += x * g * (1 - max(0, p))
        o[t : t + len(x), 1] += x * g * (1 + min(0, p))
    a = o / np.abs(o).max() + extra * folk(d, 14, 0.3)
    return np.stack([RV(a[:, c], 1.3, 0.35, 5 + c)[: len(a)] for c in (0, 1)], 1)


def flaps(n, gap, d, lo, hi, tau, low):
    def one():
        L = 0.13
        m = len(axis(L))
        e = np.arange(m) / SR
        y = band(noise(m), lo, hi) * (np.minimum(1, e / 0.004) * np.exp(-e / tau) + U(0, 0.35) * np.sin(np.pi * np.minimum(1, e / L)))
        return N1(y) + low * TH(LU(70, 160), L, 1.2, 0.018, 0.6)
    return RP(one, n, gap, d, gap * 0.05, 0.4)


def chew(n, gap, d):
    a, b, t1, r = LU(300, 1500), LU(3000, 10000), LU(0.0008, 0.005), LU(250, 2500)
    lp = LU(2500, 9000)

    def one():
        x = M(0.3, (0, N1(GR(0.14, (r, r * 0.6, r * 0.1), a, b, t1)), 1), (U(0.1, 0.17), N1(GR(0.1, (r * 0.5, r * 0.1), a, b, t1)), U(0.2, 0.7)), (0, FL(noise(len(axis(0.12))), 100, 700) * np.hanning(len(axis(0.12))), U(0, 0.3)))
        return FL(x, 80, lp)
    return air(RP(one, n, gap, d, 0.02, 0.35), 0.1, 0.1, 0.004)


def claps2(n, d):
    o = np.zeros((int(d * SR), 2))
    lo, hi, t0 = LU(400, 1100), LU(3000, 9000), LU(0.002, 0.012)
    m = len(axis(0.05))
    e = np.arange(m) / SR
    B = [N1(band(noise(m), lo * U(0.8, 1.4), hi * U(0.7, 1.2)) * np.exp(-e / (t0 * U(0.6, 1.6)))) for _ in range(60)]
    for i in range(n):
        t, gap, p, g = U(0, 0.35), U(0.16, 0.3), U(-0.9, 0.9), U(0.15, 1) ** 1.4
        while t < d - 0.08:
            y, j = B[int(g_().integers(60))], int(t * SR)
            o[j : j + m, 0] += y * g * (1 - max(0, p))
            o[j : j + m, 1] += y * g * (1 + min(0, p))
            t += gap * U(0.85, 1.15)
    r = U(0.1, 0.5)
    return np.stack([RV(o[:, c], 1.0, r, 5 + c)[: len(o)] for c in (0, 1)], 1)


def tape(d):
    "sticky tape: hundreds of tiny snaps a second"
    r = LU(300, 3000)
    x = GR(d, (r, r * U(0.6, 1.6), r, r * U(1, 2)), LU(700, 2500), LU(7000, 14000), LU(0.0006, 0.003))
    return N1(x) * (1 + 0.5 * smooth(d, U(8, 30))) + U(0, 0.4) * N1(band(noise(len(axis(d))), 1000, 9000) * (1 + 0.8 * smooth(d, 60)))


FAT_A = dict(FAT)  # the second version, kept where it was the better one
FAT.update({
 4: lambda: air(flaps(9, U(0.1, 0.19), 1.9, LU(100, 500), LU(1500, 6000), LU(0.012, 0.05), U(0.1, 0.9)), 0.3, 0.15, 0.004),
 8: lambda: air(flaps(14, U(0.07, 0.13), 1.8, LU(120, 700), LU(1500, 8000), LU(0.008, 0.04), U(0.1, 0.8)), 0.3, 0.15, 0.004),
 13: lambda: scream(U(1.8, 2.6), (420, 1500), pick("aaaA", "AAAA", "eaaA", "iaaa", "aaee")),
 24: lambda: air(M(2.8, *[(i * 0.12 + U(0, 0.02), M(0.05, (0, KN(LU(1500, 4200), 0.04, 0.003, 1.2)), (0.008, smack(0.03, 2000, 9000, 0.002), 0.6)), U(0.35, 0.6)) for i in range(8)], (1.12, slam(LU(70, 130), 0.5, 0.35)[: int(0.5 * SR)], 0.6), (1.4, creak(1.25), 0.9)), 0.6, 0.3, 0.003),
 27: lambda: air(M(1.6, (0, creak(0.35, [LU(100, 300), LU(200, 500)]), U(0, 0.35)), (0.35, TH(LU(45, 90), 0.6, 2.5, LU(0.05, 0.12), 2), 1), (0.35, smack(0.3, LU(120, 400), LU(2500, 9000), LU(0.015, 0.06)), U(0.7, 1.3)), (0.37, tin(LU(120, 320), 0.9, U(0.1, 0.3), 9, 0.8), U(0.1, 0.6)), (0.45, KN(LU(200, 500), 0.2, 0.03, 0.8), 0.4)), U(0.6, 1.5), U(0.3, 0.6), 0.002),
 28: lambda: air(M(2.4, *[(i * 0.5, creak(U(0.28, 0.42))) for i in range(3)], (1.7, KN(LU(150, 300), 0.3, 0.04, 0.8), 0.7)), U(0.3, 0.9), 0.3, 0.003),
 37: lambda: air(throat([LU(380, 700), LU(600, 1100), LU(550, 1000), LU(350, 650)], pick("iAau", "miau", "eAAo", "iaAu", "mAAu", "ieAo"), U(0.55, 1.1), U(1.0, 1.8), U(0.02, 0.6), U(0.004, 0.02), U(0.45, 0.92), rough=U(0, 0.05), vib=U(0, 0.02), a=0.06, r=0.25, B=U(0.4, 1.2), drive=U(0, 3)), 0.4, 0.2),
 44: lambda: air(M(2.4, (0, creak(1.7, [LU(400, 1500) for _ in range(6)])), *[(0.18 + i * 0.32, KN(LU(600, 1300), 0.07, 0.006, 1), 0.5) for i in range(5)], (1.8, slam(120, 0.4, 0.5)[: int(0.4 * SR)], 0.7)), 0.4, 0.3, 0.003),
 51: lambda: RV(sum(np.concatenate([np.zeros(int(t * SR)), throat([q * 0.6, q * 0.98, q, q * 0.99, q * 0.9, q * 0.55], pick("uuooou", "uoooou", "oooouu"), 2.7, U(0.75, 1.25), U(0.3, 2.0), U(0.005, 0.02), U(0.6, 0.93), rough=U(0, 0.06), vib=U(0.004, 0.02), vf=U(4, 7), a=0.25, r=0.7, B=U(0.8, 1.8), drive=U(0, 2)), np.zeros(int((0.9 - t) * SR) + 5)])[: int(3.6 * SR)] * g for q0 in [LU(280, 700)] for t, q, g in ((0, q0, 1), (0.45, q0 * U(1.08, 1.3), U(0, 0.8)), (0.85, q0 * U(0.75, 0.93), U(0, 0.7)))), 1.8, U(0.2, 0.6)),
 55: lambda: beast("rex"),
 57: lambda: chew(7, U(0.26, 0.36), 2.4),
 61: lambda: air(creak(2.0), U(0.3, 1.0), 0.3, 0.004),
 64: lambda: air(M(3.4, *[(i * 1.7, N1(ENV(sum(reson(noise(len(axis(1.0))) * (U(0.05, 0.3) + np.exp(-((np.cumsum(f * (1 + 0.12 * smooth(1.0, 9))) / SR) % 1) * U(2, 7))), F, F * U(0.3, 0.8)) * a for F, a in ((LU(200, 500), 1), (LU(700, 1500), U(0.4, 1)), (LU(1800, 3500), U(0.2, 0.8)))), [0, 0.6, 1, 0.9, 0.2]))) for f in [LU(24, 75)] for i in range(2)], *[(1.05 + i * 1.7, N1(blow(0.55, (900, 600, 400), 0.5, 0.15, 0.3)), 0.2) for i in range(2)]), 0.3, 0.2, 0.003),
 72: lambda: air(M(1.2, (0, tape(0.95)), (0.95, smack(0.1, 800, 10000, 0.012), 1)), 0.15, 0.1, 0.003),
 76: lambda: M(3.0, (0, ENV(sum(reson(noise(len(axis(0.8))), F, F * U(0.2, 0.6)) * a for F, a in ((LU(400, 900), 1), (LU(1100, 2000), 1), (LU(2300, 3600), 0.7))), [0, 0.4, 1, 0.9, 0]) * U(8, 30), 1), *[(1.1 + i * 0.85 + j, TH(f, 0.3, 1.0, 0.05, 0.25), g) for i in range(2) for j, f, g in ((0, 58, 0.5), (0.26, 50, 0.35))], (0, pink(3.0), 0.003)),
 101: lambda: beast("bear"),
 110: lambda: air(RP(lambda: N1(ENV(rub(0.13, (LU(500, 1300), LU(1500, 5000), LU(700, 1600)), 0.01, 0.03, U(0, 0.4)), [0.4, 1, 0.5, 0.1]) + U(0.3, 1.5) * fit(drops(0.12, 7, (400, 1500)), len(axis(0.13)))), 9, U(0.16, 0.26), 2.2, 0.015, 0.4) + 0.18 * RP(lambda: N1(blow(0.18, (900, 1800), 0.6, 0.05, 0.05)), 6, 0.36, 2.2), 0.1, 0.1, 0.004),
 124: lambda: air(RP(lambda: N1(M(0.26, (0, smack(0.04, LU(500, 1500), 9000, 0.004), 1), (0.012, ENV(rub(U(0.08, 0.2), (LU(1200, 5000), LU(2000, 7000)), 0.004, 0.02, U(0.2, 1.6)), [1, 0.7, 0.4]), U(0.3, 0.9)))), 9, U(0.2, 0.28), 2.6, 0.03, 0.4), 0.35, 0.25, 0.003),
 128: lambda: air(M(2.6, (0, creak(1.3, [LU(120, 900) for _ in range(5)])), (1.35, slam(LU(55, 100), 0.9, U(0.4, 1.0))[: int(1.1 * SR)], 1)), 1.4, 0.45, 0.003),
 147: lambda: claps2(int(U(25, 160)), 3.4),
 149: lambda: air(M(1.1, *[(t, M(0.25, (0, ENV(tape(0.15), [0.2, 0.7, 1]), U(0.2, 0.8)), (0.15, smack(0.03, 2000, 12000, 0.003), 1), (0.15, tin(LU(2200, 6000), 0.09, LU(0.01, 0.03), 5, 0.5), U(0.3, 1))), 1) for t in (0, 0.33, 0.62)]), 0.2, 0.15, 0.003),
 155: lambda: air(RP(lambda: rub(U(0.18, 0.34), (LU(300, 1600), LU(1200, 6000), LU(500, 1900)), 0.05, 0.1, U(0, 1.5)), 4, 0.33, 1.7, 0.03, 0.3), 0.15, 0.1, 0.003),
 156: lambda: beast("bear"),
 166: lambda: crowdsay((34, 34, 34, 36, 34), int(U(14, 36)), 3.0, (LU(0.45, 0.65), LU(0.8, 1.1)), extra=U(0.05, 0.5)),
 172: lambda: air(throat([LU(200, 420), LU(420, 800), LU(450, 900), LU(400, 700), LU(180, 380)], pick("AaaaA", "aAeea", "eaaae", "oaaao"), U(1.2, 2.0), U(0.6, 1.3), U(0.2, 2), U(0.01, 0.08), U(0.0, 0.7), rough=U(0.02, 0.4), sub=U(0, 0.6), B=U(0.4, 1.4), a=0.03, r=0.35, drive=U(1, 8)), 1.2, U(0.2, 0.5)),
 180: lambda: air(M(3.2, (0, creak(1.9, [LU(60, 350) for _ in range(6)])), (2.0, slam(LU(45, 80), 0.9, 0, 0.9)[: int(1.0 * SR)], U(0.5, 1))), 1.5, 0.4, 0.003),
 186: lambda: air(M(2.8, (0, N1(band(pink(2.8), 25, LU(150, 500)) * (1 + 0.6 * smooth(2.8, 14))), U(0.8, 1.4)), (0, RP(lambda: M(0.1, (0, KN(LU(180, 900), 0.08, 0.008, 1)), (0, smack(0.03, 300, 5000, 0.004), 0.8)), 60, 0.045, 2.8, 0.012, 0.7), U(0.4, 1)), (0, RP(lambda: BL(U(2200, 4800), 0.12, 0.012, "glass"), 14, 0.2, 2.8, 0.05, 0.7), 0.07)), 0.4, 0.3, 0.003),
 189: lambda: air(M(2.2, *[(t, tape(L), g) for t, L, g in ((0, 0.4, 1), (0.55, 0.25, 0.7), (0.95, 0.5, 1), (1.6, 0.3, 0.8))]), 0.12, 0.1, 0.004),
 209: lambda: air(M(2.6, (0, motor(1.7, LU(45, 160), (LU(180, 400), LU(600, 1200), LU(1800, 3500)), U(0.4, 1.6)), U(0.4, 1)), (0.05, creak(1.6), U(0.2, 0.8)), (1.85, slam(90, 0.45, 0.6)[: int(0.45 * SR)], 0.9)), 0.4, 0.25, 0.003),
 212: lambda: air(M(2.6, (0, creak(1.05)), (1.25, creak(1.0), 0.8), (2.3, KN(260, 0.2, 0.03, 0.8), 0.5)), 0.5, 0.25, 0.003),
})


def cloth(n, gap, d, lo, hi, w):
    def one():
        L = min(0.2, gap * 1.5)
        m = len(axis(L))
        e = np.linspace(0, 1, m)
        return N1(band(noise(m), lo, hi)) * np.sin(np.pi * e**0.6) ** w * (1 + 0.6 * smooth(L, 70))
    return RP(one, n, gap, d, gap * 0.08, 0.4)


FAT_B = dict(FAT)
FAT.update({
 4: lambda: air(cloth(9, U(0.11, 0.2), 2.0, LU(80, 500), LU(900, 5000), U(0.7, 3)) + U(0.05, 0.4) * fit(N1(band(pink(2.0), 60, 900) * (1 + 0.4 * smooth(2.0, 6))), len(axis(2.0))) + U(0, 0.3) * GR(2.0, 200, 600, 5000, 0.002), 0.2, 0.12, 0.004),
 8: lambda: air(cloth(15, U(0.075, 0.13), 1.9, LU(150, 900), LU(1500, 9000), U(0.7, 4)) + U(0, 0.3) * fit(RP(lambda: TH(LU(70, 140), 0.1, 1, 0.02, 0.5), 15, 0.1, 1.9), len(axis(1.9))), 0.25, 0.15, 0.004),
 37: lambda: air(throat([LU(420, 620), LU(620, 1000), LU(640, 1000), LU(560, 800), LU(330, 520)], pick("iiAau", "mieAu", "ieAAu", "iiaau", "eeAAo"), U(0.6, 1.3), U(1.1, 1.9), U(0.02, 0.5), U(0.004, 0.015), U(0.3, 0.9), rough=U(0, 0.04), vib=U(0, 0.02), a=0.07, r=0.3, B=U(0.3, 0.9), drive=U(0, 2)), 0.4, 0.15),
 110: lambda: air(RP(lambda: N1(ENV(rub(0.16, (LU(500, 1200), LU(1500, 4000), LU(600, 1300)), 0.02, 0.04, U(0, 0.3)), [0.2, 1, 0.7, 0.1]) + U(0.5, 2) * fit(drops(0.15, 14, (LU(300, 700), LU(900, 2500))), len(axis(0.16)))), 7, U(0.24, 0.34), 2.5, 0.02, 0.35), 0.1, 0.08, 0.004),
 149: lambda: air(M(1.3, *[(t, M(0.3, (0, ENV(N1(band(noise(len(axis(0.17))), LU(1500, 4000), LU(8000, 14000))), [0.1, 0.5, 1]) * (1 + 0.5 * smooth(0.17, 80)), U(0.3, 0.9)), (0.17, smack(0.03, 2500, 14000, 0.002), 1), (0.17, tin(LU(3000, 7000), 0.12, LU(0.01, 0.04), 5, 0.5), U(0.2, 0.7))), 1) for t in (0, 0.4, 0.78)]), 0.15, 0.12, 0.003),
})


def shoes(d, n, floor="hard", f=(70, 120), g=1.0):
    "somebody walks past in a background"
    o = np.zeros((int(d * SR), 2))
    x = steps2(n, U(0.5, 0.62), min(d, n * 0.62 + 0.6), floor, f)
    t = int(U(0, max(0.01, d - len(x) / SR)) * SR)
    x = x[: len(o) - t]
    p = np.linspace(U(-0.8, 0), U(0, 0.8), len(x))
    o[t : t + len(x), 0] = x * (1 - np.maximum(0, p))
    o[t : t + len(x), 1] = x * (1 + np.minimum(0, p))
    return o * g


def birds(d, n, f=(2600, 5200)):
    def one():
        a, L = LU(*f), U(0.05, 0.16)
        k = pick([1, 1.35], [1.3, 1], [1, 1.4, 1.1], [1.2, 1, 1.3])
        x = T([a * j for j in k], L, "sin", U(0, 0.05), U(25, 60), 0.006, 0.02)
        m = int(g_().integers(1, 6))
        return M(m * (L + 0.05) + 0.05, *[(i * (L + U(0.02, 0.07)), x * U(0.6, 1)) for i in range(m)])
    return SC(lambda: air(one(), 0.6, 0.4, 0), d, n)


def cricks(d, n=5):
    o = np.zeros((int(d * SR), 2))
    for i in range(n):
        f, L, p, t = LU(3800, 5400), U(0.35, 0.7), U(-0.9, 0.9), U(0, 0.4)
        one = M(0.2, *[(j * U(0.03, 0.036), T(f, 0.022, "tri", tau=0.012), 0.6 + 0.12 * j) for j in range(4)])
        while t < d - 0.25:
            a = int(t * SR)
            o[a : a + len(one)] += one[:, None] * np.array([1 - max(0, p), 1 + min(0, p)]) * (0.3 + 0.7 / (1 + i))
            t += L * U(0.95, 1.05)
    return o


def surf(d):
    x = axis(d)
    y = 0
    for i in range(int(d / 3.2) + 2):
        t0 = i * 3.4 + U(-0.5, 0.5) - 1
        e = np.clip((x - t0) / U(0.8, 1.4), 0, 1) * np.exp(-np.maximum(0, x - t0 - 1.1) / U(0.9, 1.6))
        y = y + e * (band(noise(len(x)), 200, 6000) + 0.8 * band(pink(d), 60, 600))
    return y + 0.25 * band(noise(len(x)), 300, 5000)


def machine(d):
    b = U(0.45, 0.75)
    r = np.zeros(int(d * SR))
    k = M(0.4, (0, TH(LU(60, 110), 0.3, 2, 0.05, 1.8)), (0, tin(LU(260, 700), 0.35, 0.05, 8, 0.8), U(0.2, 0.7)), (U(0.1, 0.2), N1(ENV(band(noise(len(axis(0.18))), 1500, 10000), [0, 1, 0.4, 0])), U(0.2, 0.7)))
    t = 0.0
    while t < d - 0.45:
        a = int(t * SR)
        r[a : a + len(k)] += k * U(0.8, 1)
        t += b
    return r


def beep(f, d):
    return T(f, d, a=0.003, r=0.01)


BG = {
 1: lambda d: mix(d, (band(pink(d), 40, 900), 0.5), (birds(d, 9), 0.25), (folk(d, 6, 0.4), 0.3), (shoes(d, 7), 0.25), (motor(d, 38), 0.12)),
 2: lambda d: mix(d, (cricks(d), 0.6), (band(pink(d), 60, 1500), 0.25), (M(d, (U(1, 5), dogs(2))), 0.2)),
 3: lambda d: mix(d, (tots(d, int(5 * d), (1.35, 1.7), int(2.5 * d)), 1), (sp(d, int(d * 2), lambda: KN(LU(300, 900), 0.1, 0.012, 0.8)), 0.12), (band(pink(d), 80, 2500), 0.08)),
 4: lambda d: mix(d, (tots(d, int(3 * d), (1.35, 1.7), int(4 * d)), 0.9), (birds(d, 8), 0.2), (sp(d, int(d), lambda: TH(LU(100, 170), 0.25, 3, 0.03, 0.8)), 0.2), (band(pink(d), 60, 1500), 0.08)),
 5: lambda d: mix(d, (folk(d, int(9 * d), 0.25), 1), (sp(d, int(d * 1.6), lambda: pick(tin(LU(900, 2600), 0.3, 0.05, 6), KN(LU(200, 600), 0.15, 0.02, 0.9), paper2(0.25))), 0.15), (shoes(d, 9), 0.12), (band(pink(d), 60, 1200), 0.1)),
 6: lambda d: mix(d, (bubbling(d, int(d * U(25, 80))), U(0.3, 0.9)), (N1(band(noise(len(axis(d))), 2500, 12000) + 4 * GR(d, 260, 1500, 9000, 0.002)), U(0.2, 0.7)), (sp(d, int(d * 1.2), lambda: tin(LU(900, 3400), 0.4, 0.07, 6, 0.7)), 0.2), (band(pink(d), 50, 500), 0.1)),
 7: lambda d: mix(d, (M(d, *[(i * 1.0, KN(1900 if i % 2 else 1500, 0.05, 0.004, 1.2)) for i in range(int(d))]), 0.14), (flame(d, 0.5, LU(8, 30)), 0.5), (band(pink(d), 50, 800), 0.1)),
 8: lambda d: mix(d, (np.stack([RV(folk(d, int(1.6 * d), 0.2)[:, c], 2.4, 0.9, 5 + c)[: int(d * SR)] for c in (0, 1)], 1), 1), (sp(d, int(d * 0.8), lambda: RV(pick(KN(LU(180, 420), 0.15, 0.02, 0.8), paper2(0.3)), 1.8, 0.7)), 0.15), (band(pink(d), 40, 900), 0.12)),
 9: lambda d: mix(d, (M(d, *[(i * 1.05, RV(beep(LU(900, 980), 0.09), 0.8, 0.4)) for i in range(int(d))]), 0.3), (folk(d, int(1.2 * d), 0.6), 0.4), (shoes(d, 9), 0.25), (band(pink(d), 60, 1500), 0.12)),
 10: lambda d: mix(d, (motor(d, LU(26, 48), (LU(70, 120), LU(150, 260), LU(350, 700)), U(0.5, 2)), 1), (band(pink(d), 30, 500) * (1 + 0.4 * smooth(d, 4)), U(0.3, 1)), (folk(d, int(1.4 * d), 0.2), 0.2), (sp(d, int(d * 1.5), lambda: tin(LU(500, 1500), 0.2, 0.04, 6)), 0.08)),
 11: lambda d: mix(d, (surf(d), 1), (SC(lambda: gulls() * 0.5, d, 2), 0.18)),
 12: lambda d: mix(d, (birds(d, int(3 * d)), 0.6), (birds(d, int(d), (1400, 2600)), 0.3), (rub(d, (1500, 3500, 1800, 3200), 0.2, 0.2, 0.4) * (1 + 0.6 * smooth(d, 1.2)), 0.2)),
 13: lambda d: mix(d, (gale(d, (LU(250, 500), LU(500, 900), LU(300, 600), LU(500, 900)), U(0.4, 0.8), U(0.3, 0.6), U(0, 0.25)), 1)),
 14: lambda d: mix(d, (FL(bubbling(d, int(d * 14)), 60, LU(500, 1500)), 0.8), (FL(pink(d) * (1 + 0.4 * smooth(d, 2)), 30, LU(250, 600)), 0.8), (RV(throat([120, 190, 160, 230], "uoou", min(d, 3.5), 0.7, 0.1, 0.004, 0.95, a=0.6, r=0.9), 2.0, 0.8), 0.12)),
 15: lambda d: mix(d, (SC(lambda: RV(drops(0.2, 1, (LU(600, 1100), LU(1200, 2600))), 2.6, U(0.6, 1.2)), d, int(d * U(0.7, 1.6))), 1), (FL(pink(d), 40, 400) * (1 + 0.4 * smooth(d, 1)), U(0.1, 0.5))),
 16: lambda d: mix(d, (T([55, 55.4, 55], d, "saw", 0.004, 0.3, 0.3, 0.3) + 0.6 * T([82.5, 82.2, 82.6], d, "tri", 0.004, 0.2, 0.3, 0.3), 0.7), (band(pink(d), 100, 1200) * (1 + 0.5 * smooth(d, 0.8)), 0.3), (SC(lambda: RV(T([LU(900, 2400), LU(900, 2400)], 0.6, tau=0.2), 1.6, 0.8), d, int(d)), 0.12)),
 17: lambda d: mix(d, (machine(d), U(0.7, 1.1)), (motor(d, LU(40, 90), (LU(120, 240), LU(400, 800), LU(1200, 2400)), 1.6), U(0.3, 0.9)), (band(pink(d), 60, 4000), U(0.2, 0.7)), (sp(d, int(d * 0.4), lambda: N1(ENV(band(noise(len(axis(0.5))), 1500, 10000), [0, 1, 0.5, 0]))), 0.2)),
 18: lambda d: mix(d, (folk(d, int(4 * d), 0.5), 1), (sp(d, int(d * 1.6), lambda: beep(LU(1500, 1900), 0.07)), 0.14), (sp(d, int(d * 0.7), lambda: M(0.7, (0, ENV(rub(0.6, (600, 1500, 800), 0.1, 0.2, 0.2), [0.2, 1, 0.4])))), 0.1), (band(pink(d), 60, 1800), 0.12)),
 19: lambda d: mix(d, (rain(d, LU(500, 6000), LU(500, 2000), LU(4000, 12000)), 1), (band(pink(d), 100, LU(1500, 7000)), U(0.1, 1.2)), (drops(d, int(d * 12), (500, 1600)), U(0.05, 0.3))),
 20: lambda d: mix(d, (band(pink(d), 40, LU(600, 3000)), 0.35), (sp(d, int(d * 0.8), lambda: paper2(U(0.2, 0.45), LU(700, 4000))), U(0.2, 0.5)), (shoes(d, 6, "wood"), U(0.1, 0.35)), (sp(d, int(d * 0.5), lambda: rub(U(0.2, 0.6), (LU(600, 1500), LU(1500, 4000), 900))), 0.15)),
 21: lambda d: mix(d, (folk(d, int(9 * d), 0.4), 1), (np.stack([laughs(int(1.2 * d), (150, 320), (0.9, 1.2), d)[:, c] for c in (0, 1)], 1), U(0.2, 0.5)), (sp(d, int(d * 1.4), lambda: tin(LU(2400, 5200), 0.4, 0.09, 5, 0.4)), 0.16)),
 22: lambda d: mix(d, (birds(d, int(1.6 * d)), 0.35), (SC(lambda: hens() * 0.7, d, max(2, int(d / 5))), 0.4), (band(pink(d), 60, 1500), 0.12), (SC(lambda: goat() * 0.8, d, 1), 0.2)),
 23: lambda d: mix(d, (gale(d, (LU(200, 400), LU(400, 800), LU(250, 500), LU(400, 800)), U(0.4, 0.7), U(0.3, 0.7), U(0.1, 0.5)), 1), (N1(GR(d, LU(300, 3000), 3000, 13000, 0.0008)) * (1 + 0.6 * smooth(d, 1.5)), U(0.02, 0.25))),
 24: lambda d: mix(d, (FL(pink(d), 40, 500), 0.25), (sp(d, max(2, int(d * 0.35)), lambda: RV(slam(LU(60, 100), 0.8, 0.8)[: int(SR)], 2.4, 0.9)), 0.35), (np.stack([RV(shoes(d, 9, "stone")[:, c], 2.4, 0.9, 5 + c)[: int(d * SR)] for c in (0, 1)], 1), 0.35), (sp(d, int(d * 0.4), lambda: RV(drops(0.2, 1, (700, 1700)), 2.4, 1.0)), 0.12)),
}
BGLEN = {i: 14.0 for i in BG}
FTC = {i: (lambda i=i: loop(BG[i], BGLEN[i])) for i in BG}
FTC.update({
 25: lambda: steps2(5, 0.52, 2.9, "hard", (70, 110)),
 26: lambda: steps2(5, 0.52, 2.9, "wood", (80, 150)),
 27: lambda: steps2(5, 0.52, 2.9, "stone", (80, 140)),
 28: lambda: steps2(5, 0.55, 3.0, "sand", (60, 100)),
 29: lambda: steps2(12, 0.17, 2.4, "hard", (75, 130), 0.008),
 30: lambda: air(ENV(rub(0.9, (LU(1500, 4500), LU(2500, 7000), LU(1200, 3000)), 0.03, 0.25, U(0, 0.6)), [0.6, 1, 0.8, 0.2]), 0.3, 0.2, 0.003),
 31: lambda: air(M(0.9, (0, TH(LU(48, 100), 0.4, LU(1.2, 3), LU(0.04, 0.09), 1.5)), (0, smack(0.2, 150, LU(1500, 5000), LU(0.01, 0.04)), 0.8), (U(0.07, 0.13), TH(LU(60, 120), 0.3, 1.4, 0.04, 1.2), 0.5), (0.1, rub(0.18, (600, 1500, 500), 0.02, 0.1), 0.1)), 0.35, 0.3, 0.002),
 32: lambda: air(M(1.2, (0, TH(LU(55, 110), 0.5, 3, LU(0.05, 0.1), 2)), (0, smack(0.3, 200, LU(3000, 9000), LU(0.015, 0.05)), 1.2), (0.02, crumbs(0.8, (LU(600, 3000), 300, 30), 400, 6000, 0.002), 0.4), (0.12, KN(LU(150, 350), 0.2, 0.03, 0.8), 0.3)), 0.7, 0.35, 0.002),
 33: lambda: air(M(2.4, *[(sum(0.5 * 0.7**j for j in range(i)), M(0.3, (0, TH(F * U(0.97, 1.03), 0.25, k, tau, 0.6)), (0, smack(0.05, 300, hi, 0.006), sm), (0.002, KN(F * 3.1, 0.12, 0.02, 0.1), 0.35)), 0.78**i) for F, k, tau, hi, sm in [(LU(75, 170), LU(1.2, 5), LU(0.02, 0.06), LU(1500, 6000), U(0.3, 0.9))] for i in range(8)]), 0.5, 0.35, 0.002),
 39: lambda: air(M(3.2, (0, ENV(sum(fit(np.concatenate([np.zeros(int(t * SR)), M(0.14, (0, N1(band(noise(len(axis(0.13))), LU(900, 1600), 10000)) * np.exp(-axis(0.13) / 0.03) * U(0.5, 1)), (0, TH(LU(170, 210), 0.12, 1.4, 0.02, 0.3), 0.6))]), int(3.2 * SR)) for t in np.arange(0, 2.6, U(0.04, 0.065))), [0.2, 0.45, 0.8, 1, 0])), (2.62, M(0.5, (0, TH(70, 0.4, 2, 0.1, 1.2)), (0, smack(0.3, 700, 11000, 0.06)))), ), 0.5, 0.3, 0.001),
 40: lambda: air(M(1.4, (0, bells(LU(900, 1900), 1.2, U(0.25, 0.6), 0.3))), 0.8, 0.3),
 41: lambda: air(M(1.6, (0, M(0.12, (0, KN(LU(700, 1500), 0.06, 0.005, 1)), (0.05, KN(LU(400, 900), 0.06, 0.007, 1), 0.8)), 0.6), (0.16, creak(1.1), 0.9), (1.35, TH(90, 0.2, 1.5, 0.03, 0.8), 0.3)), U(0.3, 0.8), 0.3, 0.003),
 42: lambda: air(M(1.1, (0, TH(LU(60, 120), 0.4, 2.2, LU(0.03, 0.08), 1.8)), (0, smack(0.2, 200, LU(3000, 8000), LU(0.01, 0.04)), 1), (0.03, KN(LU(180, 420), 0.25, 0.03, 0.8), 0.7), (U(0.06, 0.12), KN(LU(500, 1200), 0.08, 0.008, 1), 0.4)), U(0.4, 1.0), 0.35, 0.002),
 45: lambda: air(M(1.8, (0, N1(ENV(fart(1.5, (LU(150, 380), LU(120, 300), LU(90, 200), LU(50, 110))), [1, 0.9, 0.6, 0.2])), 1), (0, N1(ENV(band(noise(len(axis(1.6))), LU(1000, 3000), 11000), [1, 0.8, 0.5, 0.1, 0])), U(0.1, 0.8))), 0.2, 0.15, 0.002),
 46: lambda: scream(U(0.5, 0.75), (480, 1300), pick("aA", "Aa", "ia", "ea")),
 47: lambda: laughs(int(U(9, 30)), (LU(110, 180), LU(260, 480)), (0.85, 1.25), 3.0),
 48: lambda: shout(pick("oo", "Oo", "ooO", "uo"), (LU(100, 170), LU(300, 520)), U(0.9, 1.4), int(U(16, 44)), U(0.05, 0.15), (0.85, 1.3), U(0.2, 0.6), U(0.3, 1.6), (0.9, U(1.1, 1.35), 0.95), a=0.05, r=0.4) if g_().uniform() < 0.6 else crowdsay((35, 35, 36, 35), int(U(12, 30)), 1.8, (LU(0.6, 0.85), LU(1.0, 1.3)), extra=0, sp=U(0.03, 0.12)),
 49: lambda: claps2(int(U(2, 6)), 2.6),
})


def whisper(d, n):
    "people who are told to be quiet: the voice is taken away and the breath of the words stays"
    o = np.zeros((int(d * SR), 2))
    for i in range(n):
        x = say(int(g_().integers(0, 29)), U(0.95, 1.15))
        y = 0
        for F in (500, 1000, 1700, 2600, 3600, 5200, 7400):
            e = np.abs(band(x, F * 0.8, min(F * 1.25, 11000)))
            e = lfilter([0.006], [1, -0.994], e)
            y = y + e * band(noise(len(x)), F * 0.8, F * 1.25) * (0.5 if F < 1200 else 1)
        t, p = int(U(0, max(0.1, d - 1.6)) * SR), U(-0.8, 0.8)
        y = N1(y)[: len(o) - t]
        o[t : t + len(y), 0] += y * (1 - max(0, p))
        o[t : t + len(y), 1] += y * (1 + min(0, p))
    return np.stack([RV(o[:, c], 1.2, 0.35, 5 + c)[: len(o)] for c in (0, 1)], 1)


BG.update({
 15: lambda d: mix(d, (SC(lambda: RV(M(0.5, (0, T([q, q * U(1.5, 2.2)], 0.07, tau=0.02, a=0.002)), (0.01, smack(0.05, 700, 5000, 0.004), 0.2)) if (q := LU(350, 900)) else 0, 3.0, U(0.9, 2.0)), d, int(d * U(0.8, 1.6))), 0.9), (band(pink(d), 30, 260) * (1 + 0.3 * smooth(d, 0.8)), U(0.2, 0.7)), (drops(d, int(d * U(2, 10)), (400, 1400)), U(0.05, 0.3)), (gale(d, (160, 260, 180, 240), 0.5, 0.3, 0.1), U(0, 0.3))),
 20: lambda d: mix(d, (band(pink(d), 40, LU(300, 1200)), 0.3), (whisper(d, int(d * U(0.4, 1.0))), U(0.3, 0.8)), (sp(d, int(d * 0.5), lambda: paper2(U(0.25, 0.45), LU(700, 2500))), U(0.06, 0.25)), (shoes(d, 6, "wood"), U(0.05, 0.25)), (sp(d, 2, lambda: KN(LU(140, 260), 0.2, 0.02, 0.4)), 0.08)),
 24: lambda d: mix(d, (np.stack([RV(folk(d, int(U(4, 12)), 0.2)[:, c], 3.0, 1.2, 5 + c)[: int(d * SR)] for c in (0, 1)], 1), U(0.2, 0.6)), (np.stack([RV(shoes(d, 10, "stone")[:, c], 2.4, 0.9, 5 + c)[: int(d * SR)] for c in (0, 1)], 1), U(0.2, 0.6)), (sp(d, 3, lambda: RV(slam(LU(60, 100), 0.8, 0.8)[: int(SR)], 2.4, 0.9)), U(0.15, 0.4)), (sp(d, 4, lambda: RV(RP(lambda: tin(LU(1800, 4200), 0.15, 0.03, 5, 0.4), 6, 0.07, 0.7, 0.015, 0.6), 2.0, 0.7)), 0.12), (FL(pink(d), 40, 400), 0.1)),
})
FAT.update({
 127: lambda: air(M(1.8, (0, ENV(N1(SW([LU(500, 1200), LU(1500, 3500), LU(400, 900)], 1.3, U(0.4, 1.0), 0.15, 0.6)), [0.1, 1, 0.7, 0.2, 0])), (0.15, throat([210, 160, 115], "aou", 1.1, 0.95, 3.5, 0.02, 0.9, a=0.15, r=0.6), U(0, 0.25))), 0.3, 0.2, 0.002),
 8: lambda: air(RP(lambda: N1(ENV(SW([LU(150, 400), LU(600, 1800), LU(200, 500)], 0.14, U(0.5, 1.1), 0.02, 0.05), [0.1, 1, 0.8, 0.1])) + U(0.1, 0.8) * fit(smack(0.05, 200, LU(1500, 5000), LU(0.004, 0.015)), len(axis(0.14))), int(U(10, 16)), U(0.1, 0.16), 2.0, 0.008, 0.35), 0.25, 0.15, 0.004),
})
FAT.update({
 61: lambda: air(M(2.5, (0, creak(1.05)), (1.2, creak(1.15), 0.9)), 0.5, 0.25, 0.003),
 127: lambda: ENV(SW((LU(400, 1100), LU(1500, 4000), LU(1200, 3000), LU(300, 800)), 1.5, U(0.35, 0.8), 0.12, 0.6), [0.15, 0.9, 1, 0.5, 0.1]) + U(0, 0.12) * fit(throat([210, 160, 115], "aou", 1.1, 0.95, 3.5, 0.02, 0.9, a=0.15, r=0.6), len(axis(1.5))),
 8: lambda: air(RP(lambda: N1(ENV(rub(0.12, (LU(300, 900), LU(1500, 5000), LU(500, 1500)), 0.012, 0.05, U(0.2, 1.4)), [0.3, 1, 0.5, 0.05])), int(U(9, 15)), U(0.1, 0.17), 2.0, 0.012, 0.45), 0.2, 0.12, 0.004),
})
BG[20] = lambda d: mix(d, (band(pink(d), 40, LU(300, 1200)), 0.4), (np.stack([RV(folk(d, int(U(5, 14)), 0.2, (0.9, 1.05))[:, c], 2.2, 0.9, 5 + c)[: int(d * SR)] for c in (0, 1)], 1), U(0.12, 0.35)), (whisper(d, int(d * 0.5)), U(0.1, 0.35)), (sp(d, int(d * 0.4), lambda: paper2(U(0.25, 0.45), LU(700, 2500))), U(0.05, 0.15)), (shoes(d, 6, "wood"), U(0.05, 0.2)))


def rocking():
    "a rocking chair: the same two creaks, one forward and one back"
    a, b, g = creak(U(0.28, 0.42)), creak(U(0.28, 0.42)), U(0.5, 0.62)
    return air(M(4 * g + 0.5, (0, a), (g, b, 0.85), (2 * g, a, 0.95), (3 * g, b, 0.8)), 0.5, 0.25, 0.003)


FAT[61] = rocking
