"""Every sound is made here from noise and sine waves, nothing is sampled, so there is nothing to license.

python3 engine/sound.py export   writes assets/audio/*.flac
"""
import glob, os, sys
import numpy as np
from scipy.signal import butter, fftconvolve, sosfilt

SR = 48000
rng = np.random.default_rng(1)


def band(x, lo, hi, order=2):
    return sosfilt(butter(order, [lo, hi], "band", fs=SR, output="sos"), x)


def axis(d):
    return np.arange(int(d * SR)) / SR


def noise(d):
    return rng.normal(size=int(d * SR))


def wobble(d, step, amount):
    n = int(d / step) + 3
    return np.interp(axis(d), np.arange(n) * step, np.clip(1 + amount * rng.normal(size=n), 0.3, 2.2))


def crowd_bed(d):
    "steady murmur of a full ground, stereo"
    return np.stack([(lambda n: (band(n, 250, 900) + 0.55 * band(n, 900, 2200) + 0.2 * band(n, 2200, 4500)) * wobble(d, 0.12, 0.35))(noise(d)) for _ in (0, 1)], 1)


def crowd_roar(d):
    "open-throated roar, shape it with an envelope"
    return np.stack([(lambda n: (1.5 * band(n, 420, 820) + band(n, 950, 1500) + 0.5 * band(n, 2300, 3600)) * wobble(d, 0.07, 0.2))(noise(d)) for _ in (0, 1)], 1)


def drum(f=78, d=0.35):
    x = axis(d)
    return np.sin(2 * np.pi * (f * x + 3.6 * (1 - np.exp(-x * 30)))) * np.exp(-x * 11) + 0.25 * band(noise(d), 200, 900) * np.exp(-x * 40)


def kick(p=1.0):
    x = axis(0.16)
    return np.sin(2 * np.pi * (95 * p * x + 4 * (1 - np.exp(-x * 60)))) * np.exp(-x * 34) + 0.5 * band(noise(0.16), 700, 2600) * np.exp(-x * 120)


def net():
    x = axis(0.7)
    return band(noise(0.7), 1500, 6500) * np.exp(-x * 13)


def slide():
    x = axis(0.7)
    return band(noise(0.7), 700, 3200) * np.minimum(1, x * 8) * np.exp(-x * 9)


def whoosh(d=0.55, lo=500, hi=4000):
    return band(noise(d), lo, hi) * np.sin(np.pi * axis(d) / d) ** 2


def slow_boom():
    x = axis(1.6)
    return np.sin(2 * np.pi * (46 * x + 3 * (1 - np.exp(-x * 20)))) * np.exp(-x * 3.2)


def whistle(d=0.55):
    x = axis(d)
    e = np.minimum(1, np.minimum(x * 80, (d - x) * 40))
    p = 2 * np.pi * np.cumsum(2850 + 70 * np.sign(np.sin(2 * np.pi * 32 * x))) / SR
    return (np.sin(p) + 0.3 * np.sin(2 * p)) * e * (0.65 + 0.35 * np.sin(2 * np.pi * 32 * x))


def room(d, seed):
    r = np.random.default_rng(seed).normal(size=int(d * SR)) * np.exp(-axis(d) * 5 / d)
    return r / np.sqrt((r**2).sum())


def put(buf, x, at, gain=1.0, pan=0.0):
    i = int(at * SR)
    if i < 0:
        x, i = x[-i:], 0
    if i >= len(buf):
        return
    x = x[: len(buf) - i]
    buf[i : i + len(x), 0] += x * gain * (1 - max(0, pan))
    buf[i : i + len(x), 1] += x * gain * (1 + min(0, pan))


def many_voices(buf, voices, at, n, spread, gain, seed):
    "stack a few recorded shouts into a stand full of people"
    q = np.random.default_rng(seed)
    L = np.zeros_like(buf)
    for i in range(n):
        v = voices[q.integers(len(voices))]
        s = q.uniform(0.88, 1.14)
        v = np.interp(np.arange(0, len(v) - 1, s), np.arange(len(v)), v)
        put(L, v, at + abs(q.normal(0, spread)), q.uniform(0.3, 1), q.uniform(-0.8, 0.8))
    w = room(1.1, seed)
    buf += np.stack([L[:, c] * 0.5 + fftconvolve(L[:, c], w)[: len(L)] * 0.6 for c in (0, 1)], 1) * gain / np.sqrt(n)


def load(path):
    import soundfile as sf

    x, sr = sf.read(path)
    x = x if x.ndim == 1 else x.mean(1)
    return np.interp(np.arange(int(len(x) * SR / sr)) * sr / SR, np.arange(len(x)), x)


def norm(x, peak=0.8):
    return x / np.abs(x).max() * peak


if __name__ == "__main__" and sys.argv[1:] == ["export"]:
    import soundfile as sf

    root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
    out = os.path.join(root, "assets", "audio")
    os.makedirs(out, exist_ok=True)
    env = np.interp(axis(6), [0, 0.18, 1.6, 6], [0, 1, 0.85, 0])[:, None]
    A = dict(crowd_bed=crowd_bed(12), crowd_roar=crowd_roar(6) * env, drum=drum(), kick=kick(), net=net(), slide=slide(), whoosh=whoosh(), slow_boom=slow_boom(), whistle=whistle())
    for k, pat, n, sp in (("crowd_goal_shout", "crowd_goal_*.wav", 60, 0.1), ("crowd_chant", "crowd_go_*.wav", 40, 0.05)):
        fs = sorted(glob.glob(os.path.join(root, "out", "voice", pat)))
        if fs:
            b = np.zeros((int(3.2 * SR), 2))
            many_voices(b, [load(f) for f in fs], 0.05, n, sp, 1, 5)
            A[k] = b
    for k, x in A.items():
        x = norm(x)
        f = np.ones(len(x))
        n = min(len(x) // 4, SR // 50)
        f[-n:] = np.linspace(1, 0, n)
        sf.write(f"{out}/{k}.flac", x * (f if x.ndim == 1 else f[:, None]), SR)
        print(k, round(len(x) / SR, 2), "s")
