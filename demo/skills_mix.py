"""Soundtrack of the skills demo: python3 scripts/voice.py demo/skills_script.json out/skvoice && python3 demo/skills_mix.py -> out/skmix.wav"""
import glob, json, os, subprocess, sys
import numpy as np, soundfile as sf

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, ROOT)
from engine.sound import *

VO = f"{ROOT}/out/skvoice"
T = 20
t = axis(T)
iv = lambda pts: np.interp(t, *zip(*pts))[:, None]
C = crowd_bed(T) * iv([(0, 0.10), (3.4, 0.13), (5.0, 0.2), (6.8, 0.22), (8.6, 0.2), (9.7, 0.26), (10.2, 0.16), (10.35, 0.1), (13.0, 0.12), (13.4, 0.05), (17.6, 0.06), (18.0, 0.12), (20, 0.12)])
C += crowd_roar(T) * iv([(0, 0), (4.95, 0), (5.35, 0.12), (6.1, 0.03), (6.75, 0.04), (7.15, 0.2), (8.0, 0.05), (8.8, 0.08), (9.1, 0.16), (9.85, 0.2), (10.2, 0.14), (10.42, 0.75), (11.6, 0.6), (12.6, 0.34), (13.1, 0.2), (13.45, 0.05), (14.6, 0.06), (15.0, 0.13), (15.7, 0.05), (17.1, 0.07), (17.6, 0.15), (18.2, 0.4), (19.3, 0.34), (20, 0.2)])
goal = [load(f) for f in sorted(glob.glob(f"{VO}/crowd_goal_*.wav"))]
go = [load(f) for f in sorted(glob.glob(f"{VO}/crowd_go_*.wav"))]
many_voices(C, goal, 10.28, 60, 0.10, 0.55, 3)
many_voices(C, goal, 18.1, 30, 0.35, 0.22, 8)
many_voices(C, go, 2.1, 40, 0.05, 0.2, 22)
for b0, b1, g in ((0, 9.4, 0.15), (11.2, 13.1, 0.3), (18.0, 20, 0.26)):
    for b in np.arange(b0, b1, 1.5):
        for o, k in ((0, 1), (0.5, 0.7), (0.75, 0.7), (1.0, 1)):
            put(C, drum(), b + o, g * k, -0.3)
F = np.zeros((len(t), 2))
put(F, kick(1.2), 0.9, 0.35, -0.1), put(F, kick(), 2.37, 0.85), put(F, kick(1.2), 3.6, 0.35)
for q in (4.0, 5.04, 5.75, 6.36, 6.53, 6.68, 7.6, 7.95):  # touches of the step-over, the elastico and the run
    put(F, kick(1.35), q, 0.4)
put(F, slide(), 6.5, 0.55, 0.2), put(F, kick(), 8.81, 1.0), put(F, whoosh(0.5, 400, 2500), 8.85, 0.3)
put(F, kick(0.8), 9.85, 1.1), put(F, net(), 10.25, 0.6, 0.4)
for q in (13.0, 17.55):
    put(F, whoosh(), q, 0.8)
# slow motion: play time p is seen at v0 + (p - p0) / 0.42
s1, s2 = (lambda p: 13.3 + (p - 6.18) / 0.42), (lambda p: 15.65 + (p - 9.44) / 0.42)
put(F, slow_boom(), s1(6.53), 0.45), put(F, slow_boom(), s1(6.68), 0.5), put(F, slide(), s1(6.6), 0.3, 0.3)
put(F, slow_boom(), s2(9.85), 0.95), put(F, whoosh(1.2, 150, 900), s2(9.87), 0.6), put(F, net(), s2(10.25), 0.5)
for q, d in ((17.2, 0.14), (17.4, 0.14), (17.6, 0.45)):
    put(F, whistle(d), q, 0.13, 0.2)
V, duck = np.zeros((len(t), 2)), np.zeros(len(t))
for l in json.load(open(f"{ROOT}/demo/skills_script.json", encoding="utf8"))["lines"]:
    v = load(f"{VO}/{l['id']}.wav")
    v = np.tanh(2.2 * v / np.abs(v).max()) + 0.35 * band(v / np.abs(v).max(), 2500, 5000)
    v *= 0.16 / np.sqrt((v[np.abs(v) > 0.05] ** 2).mean())
    put(V, v, l["start"])
    duck[int(l["start"] * SR) : int(l["start"] * SR) + len(v)] = 1
k = int(0.12 * SR)
duck = np.convolve(duck, np.ones(k) / k, "same")
bg = C * 1.65 * (1 - 0.6 * duck)[:, None] + F * 0.8
m = bg + V * 1.25
on = duck > 0.9
print("commentary over background: %.1f dB" % (20 * np.log10(np.sqrt((V[on] ** 2).mean()) * 1.25 / np.sqrt((bg[on] ** 2).mean()))))
m *= np.minimum(1, np.minimum(t / 0.08, (T - t) / 0.5))[:, None]
sf.write(f"{ROOT}/out/skraw.wav", norm(np.tanh(m * 1.1), 0.97), SR)
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", f"{ROOT}/out/skraw.wav", "-af", "alimiter=limit=0.7:level=false,loudnorm=I=-14:TP=-1.2:LRA=9", "-ar", "48000", f"{ROOT}/out/skmix.wav"], check=True)
