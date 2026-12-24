"""Instruments, songs of the stands and the music of the channel. Everything is computed here: no samples, no licences.

python3 engine/music.py export   writes assets/audio/*.ogg (loops, music) and *.flac (short sounds)
"""
import os, sys
import numpy as np
from scipy.signal import fftconvolve, lfilter

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from engine.sound import SR, axis, band, crowd_bed, crowd_roar, drum, norm, put, room

R = np.random.default_rng(11)
nz = lambda d: R.normal(size=int(d * SR))
hz = lambda n: 440 * 2 ** ((n - 69) / 12)
NOTE = {c: i for c, i in zip("C C# D D# E F F# G G# A A# B".split(), range(12))}
midi = lambda s: NOTE[s[:-1]] + 12 * (int(s[-1]) + 1)


def adsr(d, a=0.02, r=0.08, s=1.0, dec=0.1):
    x = axis(d)
    return np.minimum(1, x / a) * (s + (1 - s) * np.exp(-x / dec)) * np.clip((d - x) / r, 0, 1)


# ---------- wind and strings
def brass(f, d, v=1.0, n=3, bright=1.0):
    "a small brass section on one note"
    x, o = axis(d), 0
    for i in range(n):
        q = f * (1 + R.normal(0, 0.0022)) * (1 + 0.0035 * np.sin(2 * np.pi * (5.2 + R.uniform(-0.4, 0.4)) * x + R.uniform(0, 6)) * np.clip((x - 0.25) * 3, 0, 1) - 0.03 * np.exp(-x * 45))
        p = 2 * np.pi * np.cumsum(q) / SR + R.uniform(0, 6)
        for k in range(1, 15):
            if f * k < 11000:
                o = o + np.sin(k * p) * (1 / k**0.9) * np.exp(-((k - 2.5) ** 2) / (34 * bright * v)) * np.minimum(1, x / (0.012 + 0.006 * k)) * (0.75 + 0.25 * np.exp(-x * 3) if k < 5 else 0.45 + 0.55 * np.exp(-x * 5))
    return o * adsr(d, 0.012, min(0.12, d / 3)) * v / n


def strings(f, d, v=1.0):
    x, o = axis(d), 0
    for i in range(5):
        p = 2 * np.pi * f * (1 + R.normal(0, 0.003)) * x + 0.03 * np.sin(2 * np.pi * R.uniform(4.6, 5.8) * x)
        for k in range(1, 11):
            if f * k < 9000:
                o = o + np.sin(k * p + R.uniform(0, 6)) / k**1.25
    return o * adsr(d, min(0.25, d / 3), min(0.3, d / 3)) * v / 5


def bass(f, d, v=1.0):
    x = axis(d)
    return (np.sin(2 * np.pi * f * x) + 0.45 * np.sin(4 * np.pi * f * x) + 0.2 * np.sin(6 * np.pi * f * x)) * adsr(d, 0.008, 0.06, 0.55, 0.18) * v


# ---------- drums
def skin(f, d, drop=2.5, damp=8.0, tone=0.2, lo=200, hi=1500):
    x = axis(d)
    return np.sin(2 * np.pi * (f * x + drop * (1 - np.exp(-x * 32)))) * np.exp(-x * damp) + 0.4 * np.sin(2 * np.pi * f * 1.59 * x) * np.exp(-x * damp * 1.8) + tone * band(nz(d), lo, hi) * np.exp(-x * 42)


surdo = lambda low=True, v=1.0: v * skin(58 if low else 74, 0.75, 1.6, 5.5 if low else 7.0, 0.25, 150, 900)
timpani = lambda f=73, v=1.0: v * skin(f, 1.6, 0.8, 2.6, 0.2)
tom = lambda v=1.0: v * skin(110, 0.4, 2.2, 12, 0.3)
repinique = lambda v=1.0: v * skin(265, 0.18, 1.2, 26, 0.7, 600, 3800)


def caixa(v=1.0, d=0.13):
    x = axis(d)
    return v * (0.35 * np.sin(2 * np.pi * 195 * x) * np.exp(-x * 45) + band(nz(d), 1400, 7800) * np.exp(-x * 38))


def tamborim(v=1.0):
    x = axis(0.09)
    return v * ((np.sin(2 * np.pi * 760 * x) + 0.6 * np.sin(2 * np.pi * 1210 * x)) * np.exp(-x * 70) + 0.5 * band(nz(0.09), 1800, 6500) * np.exp(-x * 140))


def agogo(hi=True, v=1.0):
    x, f = axis(0.3), 905 if hi else 655
    return v * sum(a * np.sin(2 * np.pi * f * m * x) * np.exp(-x * q) for m, a, q in ((1, 1, 14), (2.71, 0.5, 20), (4.12, 0.25, 32)))


def ganza(v=1.0):
    x = axis(0.07)
    return v * band(nz(0.07), 5200, 11500) * np.sin(np.pi * x / 0.07) ** 1.5


def clap(v=1.0, d=0.2):
    x, o = axis(d), 0
    for i in range(7):
        t = np.maximum(0, x - abs(R.normal(0, 0.009)))
        o = o + band(nz(d), 850 + 90 * i, 3600) * np.exp(-t * 75) * (t > 0)
    return o * v / 4


def crash(v=1.0, d=2.2):
    x = axis(d)
    return v * (band(nz(d), 3200, 14000) * np.exp(-x * 2.6) + 0.5 * band(nz(d), 6000, 15000) * np.exp(-x * 9))


# ---------- things people bring to the ground
def vuvuzela(f, d, v=1.0):
    x = axis(d)
    p = 2 * np.pi * np.cumsum(f * (1 + 0.004 * np.interp(x, np.arange(0, d + 0.2, 0.1), R.normal(size=len(np.arange(0, d + 0.2, 0.1)))) - 0.05 * np.exp(-x * 14))) / SR
    A = (0.75, 1, 0.95, 0.75, 0.6, 0.45, 0.33, 0.22, 0.15, 0.1)
    return v * sum(a * np.sin((k + 1) * p + k) for k, a in enumerate(A)) * adsr(d, 0.06, 0.12)


def vuvuzelas(d, n=170):
    "the drone of a whole stand, loops"
    o = np.zeros((int(d * SR), 2))
    for i in range(n):
        v = vuvuzela(233 * 2 ** (R.normal(0, 0.38) / 12), R.uniform(0.9, 2.6), R.uniform(0.2, 1) ** 2)
        a, g = int(R.uniform(0, d) * SR), R.uniform(0.15, 0.85)
        i = (np.arange(len(v)) + a) % len(o)  # round the end of the loop
        o[i, 0] += v * g
        o[i, 1] += v * (1 - g)
    return hall(o, 1.0, 0.5, loop=True)


def air_horn(d=0.8):
    x = axis(d)
    return sum((2 * ((f * x * (1 + 0.012 * np.exp(-x * 20))) % 1) - 1) for f in (466, 587, 469)) / 3 * adsr(d, 0.02, 0.05)


def rattle(d=1.6):
    "wooden football rattle"
    x = axis(d)
    c = np.zeros(len(x))
    t = 0.0
    while t < d - 0.03:
        c[int(t * SR)] = R.uniform(0.6, 1)
        t += 1 / (24 + 14 * np.sin(np.pi * t / d)) * R.uniform(0.92, 1.08)
    y = axis(0.05)
    ir = (np.sin(2 * np.pi * 1350 * y) + 0.7 * np.sin(2 * np.pi * 2240 * y) + 0.3 * R.normal(size=len(y))) * np.exp(-y * 130)
    return fftconvolve(c, ir)[: len(x)]


# ---------- voices of the crowd: glottal pulses through two or three formants
def choir(d, formants, f0=(95, 240), n=46, bend=0.0, late=0.15, breath=0.12, at=0.12, rel=0.5):
    o = np.zeros((int(d * SR), 2))
    for i in range(n):
        s = abs(R.normal(0, late))
        L = max(0.4, d - s - abs(R.normal(0, 0.12)))
        x = axis(L)
        f = np.exp(R.uniform(np.log(f0[0]), np.log(f0[1]))) * (1 + bend * (x / L) ** 0.8) * (1 + 0.012 * np.sin(2 * np.pi * R.uniform(4, 6.5) * x + R.uniform(0, 6)))
        p = np.cumsum(f) / SR + R.uniform()
        g = np.diff(np.maximum(0, np.sin(np.pi * (p % 1) ** 0.8)) ** 2, prepend=0) * 12 + breath * R.normal(size=len(x))
        k = R.uniform(0.92, 1.12)
        y = 0
        for F, B, a in formants:
            w, r = 2 * np.pi * F * k / SR, np.exp(-np.pi * B / SR)
            y = y + a * lfilter([1 - r], [1, -2 * r * np.cos(w), r * r], g)
        y *= np.minimum(1, x / at) * np.clip((L - x) / rel, 0, 1) * R.uniform(0.4, 1)
        put(o, y / (np.abs(y).max() + 1e-9), s, 1 / np.sqrt(n), R.uniform(-0.85, 0.85))
    return hall(o, 1.4, 0.8)


def hall(o, d=1.2, wet=0.5, loop=False, seed=3):
    o = np.stack([o, o], 1) if o.ndim == 1 else o
    q = np.concatenate([o, o]) if loop else o
    w = np.stack([fftconvolve(q[:, c], band(room(d, seed + c), 180, 6500))[: len(q)] for c in (0, 1)], 1)[-len(o) :]
    return o + wet * w * (np.abs(o).max() / (np.abs(w).max() + 1e-9))


ooh = lambda: choir(2.2, [(330, 70, 1), (820, 110, 0.55), (2500, 200, 0.06)], bend=-0.22, late=0.07, at=0.07, rel=1.3) + 0.12 * tail(crowd_roar(2.2), 2.2, 0.1, 0.5)
boo = lambda: choir(3.4, [(290, 60, 1), (640, 90, 0.5), (2300, 200, 0.04)], f0=(80, 170), bend=-0.05, late=0.3, at=0.25, rel=1.0)
cheer = lambda: choir(4.2, [(760, 120, 1), (1250, 140, 0.7), (2650, 220, 0.2)], f0=(150, 380), bend=-0.12, late=0.2, breath=0.3, at=0.08, rel=2.4, n=60) + 0.6 * tail(crowd_roar(4.2), 4.2, 0.15, 1.6)


def tail(x, d, a, hold):
    return x * np.interp(axis(d), [0, a, hold, d], [0, 1, 0.8, 0])[:, None]


def gasp():
    x = axis(0.7)
    return np.stack([band(nz(0.7), 900, 5200) * np.minimum(1, x / 0.16) ** 2 * np.exp(-np.maximum(0, x - 0.2) * 9) for _ in (0, 1)], 1)


def applause(d=5.0, dens=520):
    e = np.interp(axis(d), [0, 0.5, d * 0.55, d], [0, 1, 0.8, 0])
    o = []
    for c in (0, 1):
        y = 0
        for i in range(5):
            m = (R.uniform(size=len(e)) < dens / 5 * e / SR) * R.uniform(0.3, 1, len(e))
            t = axis(0.03)
            y = y + fftconvolve(m, band(nz(0.03), 700 + 260 * i, 2900 + 500 * i) * np.exp(-t * (150 + 30 * i)))[: len(e)]
        o.append(y)
    return hall(np.stack(o, 1), 0.8, 0.35)


def post(wood=False):
    "ball against the frame of the goal"
    x = axis(1.0)
    M = ((178, 1, 26), (431, 0.7, 34), (905, 0.35, 50)) if wood else ((312, 1, 9), (846, 0.8, 11), (1633, 0.55, 15), (2610, 0.25, 24))
    return sum(a * np.sin(2 * np.pi * f * x) * np.exp(-x * q) for f, a, q in M) + 0.6 * band(nz(1.0), 300, 2400) * np.exp(-x * 90)


def rain(d=12.0):
    o = []
    for c in (0, 1):
        n = nz(d)
        w = np.linspace(0, 1, SR)  # loop: the end runs into the start
        y = 0.6 * band(n, 1800, 9000) + 0.35 * band(n, 350, 1500)
        z = nz(1.0)
        y[-SR:] = y[-SR:] * np.sqrt(1 - w) + y[:SR][::1] * 0 + np.sqrt(w) * (0.6 * band(z, 1800, 9000) + 0.35 * band(z, 350, 1500))
        m = (R.uniform(size=len(y)) < 260 / SR) * R.uniform(0.2, 1, len(y)) ** 2
        t = axis(0.012)
        o.append(y * 0.5 + 6 * fftconvolve(m, np.sin(2 * np.pi * 2900 * t) * np.exp(-t * 420))[: len(y)])
    return np.stack(o, 1)


def roll(L, bar, n, swing=0.0):
    "place hits of a pattern: L = [(pattern, sound function, gain, pan)], 16 steps to a bar"
    o = np.zeros((int(bar * n * SR), 2))
    for b in range(n):
        for P, f, g, pan in L:
            for i, c in enumerate(P):
                if c != ".":
                    put(o, f(c), b * bar + (i + (swing if i % 2 else 0)) * bar / 16 + R.normal(0, 0.0025) * (i + b > 0), g * R.uniform(0.88, 1.05), pan)
    return o


def samba(n=8, bpm=112):
    "a supporters' batucada, loops"
    v = lambda c: 1.0 if c in "XH" else 0.55 if c == "x" else 0.8
    L = [("L.......H.......", lambda c: surdo(c == "H", 1.0), 1.0, 0), ("......l.....l.l.", lambda c: surdo(False, 0.45), 1.0, 0.1),
         ("XxxXxxXxxXxxXxXx", lambda c: caixa(v(c)), 0.32, -0.35), ("X.X.XX.X.X.X.XX.", lambda c: tamborim(v(c)), 0.34, 0.45),
         ("H.H.LL.H.H.L.LL.", lambda c: agogo(c == "H"), 0.13, -0.55), ("xXxxXxxXxxXxxXxx", lambda c: ganza(v(c)), 0.3, 0.6), ("..xX..x...xX..xx", lambda c: repinique(v(c)), 0.24, 0.2)]
    return hall(roll(L, 240 / bpm, n, 0.12), 0.7, 0.25, loop=True)


def stand_drums(n=2, bpm=126):
    "drums and hands from one end of the ground"
    L = [("X..x..X.X...X...", lambda c: drum(82) * (1 if c == "X" else 0.6), 0.9, -0.1), ("....x.....x.x...", lambda c: clap(), 0.8, 0.2), ("..............xx", lambda c: tom(0.6), 0.7, 0.3)]
    return hall(roll(L, 240 / bpm, n), 1.0, 0.45)


def trumpet_call():
    "a trumpet in the stand, and the people answer with their hands"
    o, t = np.zeros((int(4.4 * SR), 2)), 0.05
    for n, d in (("A4", 0.18), ("A4", 0.18), ("D5", 0.36), ("C#5", 0.18), ("D5", 0.18), ("E5", 0.72)):
        put(o, brass(hz(midi(n)), d * 0.94, 0.9, 1, 1.2), t, 0.9, -0.25)
        t += d
    for q in (0.1, 0.3, 0.5, 0.86, 1.22):
        put(o, clap(), t + q, 0.8, 0.1)
    return hall(o, 1.3, 0.6)


# ---------- the theme of the channel
TUNE = "D4 1 F#4 .5 A4 1.5 B4 1 | A4 2 E4 1 F#4 1 | B4 1.5 A4 .5 F#4 1 D5 1 | B4 3 - 1 | D5 1.5 C#5 .5 A4 2 | E5 1.5 D5 .5 C#5 1 A4 1 | B4 1 D5 1 E5 1 F#5 1 | E5 2 D5 2"
CHORDS = ["D3 A3 D4 F#4", "A2 A3 C#4 E4", "B2 B3 D4 F#4", "G2 B3 D4 G4", "D3 A3 D4 F#4", "A2 A3 C#4 E4", "G2 B3 D4 G4", "A2 A3 C#4 E4"]


def theme(parts, bpm=118, end=True):
    """parts: one string per eight bars, letters switch layers on: d drums, b bass, s strings, m melody, h melody an octave up,
    c brass chords, r a roll and a crash into the part"""
    q = 60 / bpm
    n = len(parts) * 32 + (6 if end else 0)
    o = np.zeros((int((n * q + 0.4) * SR), 2))
    for i, P in enumerate(parts):
        t0 = i * 32 * q
        for b in range(8):
            t, C = t0 + b * 4 * q, [hz(midi(k)) for k in CHORDS[b].split()]
            if "s" in P:
                for j, f in enumerate(C[1:]):
                    put(o, strings(f, 4 * q * 1.02), t, 0.17, (-0.5, 0, 0.5)[j])
            if "b" in P:
                for k, d in ((0, 1.4), (1.5, 0.45), (2, 0.9), (3, 0.45), (3.5, 0.45)):
                    put(o, bass(C[0] / (1 if C[0] < 100 else 2), d * q), t + k * q, 0.5)
            if "c" in P:
                for k, d in ((0, 0.8), (1.5, 0.4), (2.5, 0.4)) if b % 2 == 0 else ((0, 1.6), (3, 0.8)):
                    for j, f in enumerate(C[1:]):
                        put(o, brass(f, d * q, 0.7, 2, 0.8), t + k * q, 0.16, (-0.4, 0.1, 0.4)[j])
            if "d" in P:
                for k in (0, 1.5, 2, 3.5):
                    put(o, drum(62, 0.4), t + k * q, 0.55 if k in (0, 2) else 0.3)
                for k in (1, 3):
                    put(o, clap(), t + k * q, 0.42, 0.1)
                for k in np.arange(0, 4, 0.5):
                    put(o, ganza(0.7 if k % 1 else 0.4), t + k * q, 0.25, 0.4)
                if b == 7:
                    for k in np.arange(2, 4, 0.25):
                        put(o, tom(0.4 + 0.15 * k), t + k * q, 0.5, -0.3 + 0.2 * (k - 2))
        if "r" in P:
            put(o, crash(), t0, 0.25)
            put(o, timpani(73), t0, 0.6)
        if "m" in P or "h" in P:
            for b, B in enumerate(TUNE.split("|")):
                t = t0 + b * 4 * q
                B = B.split()
                for a, d in zip(B[::2], B[1::2]):
                    if a != "-":
                        f = hz(midi(a))
                        put(o, brass(f, float(d) * q * 0.96, 0.9), t, 0.34, -0.08)
                        if "h" in P:
                            put(o, brass(f * 2 if f < 500 else f, float(d) * q * 0.9, 0.55, 2, 0.7), t, 0.16, 0.3)
                    t += float(d) * q
    if end:
        t = len(parts) * 32 * q
        for j, a in enumerate(("D2", "D3", "A3", "D4", "F#4", "A4", "D5")):
            put(o, brass(hz(midi(a)), 3.2 * q, 0.9, 2), t, 0.17, (j % 3 - 1) * 0.35)
        put(o, crash(), t, 0.35)
        for k in np.arange(0, 1, 0.125):
            put(o, timpani(73, 0.5 + 0.5 * k), t - 1 * q + k * q, 0.35)
        put(o, timpani(73), t, 0.8)
    return hall(o, 1.6, 0.35)


def make():
    "name: (sound, peak)"
    return dict(
        # loops
        crowd_vuvuzela=(vuvuzelas(12), 0.6), samba=(samba(), 0.75), rain=(rain(), 0.4),
        # the stands
        crowd_ooh=(ooh(), 0.8), crowd_boo=(boo(), 0.7), crowd_cheer=(cheer(), 0.85), crowd_gasp=(gasp(), 0.5), applause=(applause(), 0.7),
        stand_drums=(stand_drums(), 0.7), trumpet_call=(trumpet_call(), 0.7), air_horn=(hall(air_horn(), 1.2, 0.6), 0.6), rattle=(hall(rattle(), 0.8, 0.4), 0.6),
        # the frame of the goal
        post=(post(), 0.8), post_wood=(post(True), 0.8),
        # music
        music_intro=(theme(["dbsr", "dbsmcr"]), 0.8), music_walk=(theme(["bs", "dbs"], 100, end=False), 0.7), music_outro=(theme(["dbsmcr", "dbsmhcr"]), 0.85),
        sting_break=(theme([""])[-int(3.62 * SR) :], 0.7),
    )


if __name__ == "__main__" and sys.argv[1:] == ["export"]:
    import soundfile as sf

    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "audio")
    for k, (x, peak) in make().items():
        x = norm(x, peak)
        loop = k in ("crowd_vuvuzela", "samba", "rain", "music_walk")
        if not loop:
            f = np.ones(len(x))
            n = min(len(x) // 4, SR // 20)
            f[-n:] = np.linspace(1, 0, n)
            x = x * (f if x.ndim == 1 else f[:, None])
        long = len(x) > 3 * SR
        p = f"{out}/{k}." + ("ogg" if long else "flac")
        if long:  # write in pieces: libsndfile overflows its stack on one big ogg write
            with sf.SoundFile(p, "w", SR, 1 if x.ndim == 1 else 2, format="OGG", subtype="VORBIS") as h:
                for i in range(0, len(x), SR):
                    h.write(x[i : i + SR])
        else:
            sf.write(p, x, SR)
        print(k, round(len(x) / SR, 2), "s", os.path.getsize(p) // 1000, "kB")
