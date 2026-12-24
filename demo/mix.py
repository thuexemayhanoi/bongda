"""Mix the demo's soundtrack: python3 scripts/voice.py demo/script.json out/voice && python3 demo/mix.py -> out/mix.wav"""
import glob, json, os, subprocess, sys
import numpy as np, soundfile as sf

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, ROOT)
from engine.sound import *

T = 20
t = axis(T)
iv = lambda pts: np.interp(t, *zip(*pts))[:, None]
C = crowd_bed(T) * iv([(0, 0.10), (3.6, 0.13), (4.3, 0.2), (6.3, 0.17), (7.8, 0.24), (8.3, 0.16), (8.45, 0.1), (12.4, 0.12), (12.8, 0.05), (17, 0.06), (17.4, 0.12), (20, 0.12)])
C += crowd_roar(T) * iv([(0, 0), (3.95, 0), (4.35, 0.13), (5.2, 0.02), (7.4, 0.04), (7.9, 0.12), (8.36, 0.1), (8.6, 0.75), (9.8, 0.62), (11.2, 0.34), (12.4, 0.24), (12.75, 0.05), (15.6, 0.06), (16.1, 0.15), (17.1, 0.1), (17.9, 0.42), (19.3, 0.34), (20, 0.2)])
goal = [load(f) for f in sorted(glob.glob(f"{ROOT}/out/voice/crowd_goal_*.wav"))]
go = [load(f) for f in sorted(glob.glob(f"{ROOT}/out/voice/crowd_go_*.wav"))]
many_voices(C, goal, 8.42, 60, 0.10, 0.55, 3)
many_voices(C, goal, 17.7, 30, 0.35, 0.25, 8)
for a in (0.1, 2.15):
    many_voices(C, go, a, 40, 0.05, 0.22, int(a * 10) + 1)
for b0, b1, g in ((0, 7.6, 0.16), (9.4, 12.4, 0.3), (17.6, 20, 0.26)):
    for b in np.arange(b0, b1, 1.5):
        for o, k in ((0, 1), (0.5, 0.7), (0.75, 0.7), (1.0, 1)):
            put(C, drum(), b + o, g * k, -0.3)
F = np.zeros((len(t), 2))
put(F, kick(), 0.9, 0.8, -0.1), put(F, kick(), 6.3, 1.0), put(F, kick(1.1), 7.9, 1.3)
for q in np.arange(2.0, 3.7, 0.42):
    put(F, kick(1.3), q, 0.18)
for q in np.arange(3.8, 6.1, 0.4):
    put(F, kick(1.3), q, 0.42)
put(F, slide(), 3.98, 0.55), put(F, net(), 8.4, 0.55, 0.4)
for q in (12.35, 17.05):
    put(F, whoosh(), q, 0.8)
put(F, slow_boom(), 14.22, 0.95), put(F, whoosh(1.7, 150, 900), 14.3, 0.8, 0.2), put(F, net(), 15.7, 0.5, 0.4)
for q, d in ((16.95, 0.16), (17.18, 0.16), (17.41, 0.55)):
    put(F, whistle(d), q, 0.17, 0.2)
V, duck = np.zeros((len(t), 2)), np.zeros(len(t))
for l in json.load(open(f"{ROOT}/demo/script.json", encoding="utf8"))["lines"]:
    v = load(f"{ROOT}/out/voice/{l['id']}.wav")
    v = np.tanh(2.2 * v / np.abs(v).max()) + 0.35 * band(v / np.abs(v).max(), 2500, 5000)  # booth microphone: dense and present
    v *= 0.16 / np.sqrt((v[np.abs(v) > 0.05] ** 2).mean())
    put(V, v, l["start"])
    duck[int(l["start"] * SR) : int(l["start"] * SR) + len(v)] = 1
k = int(0.12 * SR)
duck = np.convolve(duck, np.ones(k) / k, "same")
bg = (C * 1.65 * (1 - 0.6 * duck)[:, None] + F * 0.8)
m = bg + V * 1.25
on = duck > 0.9
print("commentary over background: %.1f dB" % (20 * np.log10(np.sqrt((V[on] ** 2).mean()) * 1.25 / np.sqrt((bg[on] ** 2).mean()))))
m *= np.minimum(1, np.minimum(t / 0.08, (T - t) / 0.5))[:, None]
os.makedirs(f"{ROOT}/out", exist_ok=True)
sf.write(f"{ROOT}/out/raw.wav", norm(np.tanh(m * 1.1), 0.97), SR)
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", f"{ROOT}/out/raw.wav", "-af", "alimiter=limit=0.7:level=false,loudnorm=I=-14:TP=-1.2:LRA=9", "-ar", "48000", f"{ROOT}/out/mix.wav"], check=True)
