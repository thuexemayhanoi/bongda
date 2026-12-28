"""python3 offside/sound/look.py <group> <out.jpg>   pictures of the sounds (time to the right, pitch upwards) and a search for doubles"""
import json, os, sys
import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw
from scipy.signal import spectrogram

HERE = os.path.dirname(os.path.abspath(__file__))
g, out = sys.argv[1:3]
names = {a["id"]: a["name"] for a in json.load(open(os.path.join(HERE, "..", "assets.json")))}
ids = sorted(f[:-4] for f in os.listdir(os.path.join(HERE, "files")) if f.startswith(g))
W, H, C = (118, 74, 15) if len(ids) > 60 else (180, 90, 10)
im = Image.new("RGB", (C * W, (len(ids) + C - 1) // C * (H + 12)), "white")
dr = ImageDraw.Draw(im)
edges = np.geomspace(50, 15000, H + 1)
F = {}
for k, i in enumerate(ids):
    x, sr = sf.read(os.path.join(HERE, "files", i + ".ogg"))
    y = x.mean(1)
    f, t, S = spectrogram(y, sr, nperseg=2048, noverlap=1024 if len(y) > 20000 else 1900)
    M = np.stack([S[(f >= a) & (f < b)].mean(0) if ((f >= a) & (f < b)).any() else S[np.argmin(abs(f - a))] for a, b in zip(edges, edges[1:])])
    L = np.clip((10 * np.log10(M + 1e-12) - 10 * np.log10(M.max() + 1e-12) + 60) / 60, 0, 1)
    L = np.stack([np.interp(np.linspace(0, L.shape[1] - 1, W - 4), np.arange(L.shape[1]), r) for r in L])
    F[i] = (L, len(y) / sr)
    X, Y = k % C * W, k // C * (H + 12)
    im.paste(Image.fromarray((255 - L[::-1] * 230).astype("uint8")), (X, Y))
    dr.text((X + 2, Y + H), f"{i[4:]} {len(y) / sr:.1f}s", fill="black")
im.save(out, quality=88)
V = {i: (v[0] - v[0].mean()) / (v[0].std() + 1e-9) for i, v in F.items()}
P = [(float((V[a] * V[b]).mean()), a, b) for n, a in enumerate(ids) for b in ids[n + 1 :] if abs(F[a][1] - F[b][1]) < 0.35 * max(F[a][1], F[b][1])]
for c, a, b in sorted(P, reverse=True)[:8]:
    print(round(c, 3), a, names.get(a), "|", b, names.get(b))
