"""python3 offside/sound/make.py [FAT FTC FNH FND] [--check]   makes the sounds of the series in offside/sound/files as .ogg, and measures them."""
import json, os, sys
import numpy as np
import soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import better, effects, tools, tunes  # noqa: E402

SETS = dict(FAT=effects.FAT, FTC=effects.FTC, FNH=tunes.FNH, FND=tunes.FND)
# picks.json: which version of a sound is used and the seed that made it (chosen with the listener, see README)
PICKS = json.load(open(os.path.join(HERE, "picks.json")))
AGAIN = dict(FAT=dict(second=better.FAT_A, third=better.FAT_B, fourth=better.FAT), FTC=dict(second=better.FTC))
PEAK = dict(FAT=0.84, FTC=0.8, FNH=0.84, FND=0.84)


def one(g, n):
    p = PICKS.get(f"{g}-{n:03d}")
    tools.seed(p["seed"] if p else 1000 * list(SETS).index(g) + n)
    for m in (effects, tunes):
        m.G = tools.G
    x = np.asarray((AGAIN[g][p["v"]] if p else SETS[g])[n](), float)
    loop = g == "FNH" or g == "FND" or (g == "FTC" and n <= 24)
    if x.ndim == 1:
        x = tools.ST(x)
    if not loop:  # drop silence at both ends, soft edges
        e = np.abs(x).max(1)
        k = np.flatnonzero(e > e.max() * 0.004)
        x = x[max(0, k[0] - 200) : k[-1] + 1200]
        w = min(len(x) // 4, 900)
        x[-w:] *= np.linspace(1, 0, w)[:, None]
        x[:48] *= np.linspace(0, 1, 48)[:, None]
    x = x - x.mean(0)
    m = np.abs(x).max()
    if g in ("FNH", "FND") or loop:  # hold back single peaks so that the music is even
        r = np.sqrt((x**2).mean())
        x = np.tanh(x / (r * 6.5)) * (r * 6.5)
        m = np.abs(x).max()
    return x / m * PEAK[g], loop


def measure(x, loop):
    y = x.mean(1)
    L = tools.SR // 20
    e = np.sqrt((y[: len(y) // L * L].reshape(-1, L) ** 2).mean(1) + 1e-12)
    S = np.abs(np.fft.rfft(y * np.hanning(len(y)))) ** 2
    f = np.fft.rfftfreq(len(y), 1 / tools.SR)
    return dict(seconds=round(len(x) / tools.SR, 2), peak=round(float(np.abs(x).max()), 3), rms_db=round(float(20 * np.log10(np.sqrt((x**2).mean()) + 1e-9)), 1), silent=round(float((e < e.max() * 0.01).mean()), 2), centre_hz=int((S * f).sum() / S.sum()), seam=round(float(np.abs(x[0] - x[-1]).max()), 3) if loop else 0)


if __name__ == "__main__":
    want = [a for a in sys.argv[1:] if a in SETS] or list(SETS)
    out = os.path.join(HERE, "files")
    os.makedirs(out, exist_ok=True)
    rep = os.path.join(HERE, "measured.json")
    R = json.load(open(rep)) if os.path.exists(rep) else {}
    for g in want:
        for n in SETS[g]:
            i = f"{g}-{n:03d}"
            x, loop = one(g, n)
            sf.write(os.path.join(out, i + ".ogg"), x, tools.SR, format="OGG", subtype="VORBIS", compression_level=0.72 if g in ("FNH", "FND") else 0.65)
            R[i] = dict(measure(x, loop), loop=loop)
        print(g, len(SETS[g]), flush=True)
    json.dump(dict(sorted(R.items())), open(rep, "w"), indent=0)
