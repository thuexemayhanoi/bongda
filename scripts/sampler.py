"""All voices of data/voices.json one after the other on the same two lines, to choose from:  python3 scripts/sampler.py out/voices.mp3"""
import json, os, subprocess, sys
import numpy as np, soundfile as sf

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from voice import extra, Ear, lift
from kokoro_onnx import Kokoro

N = "one two three four five six seven eight nine ten eleven twelve".split()
LINES = [("He drops his shoulder, he is past one, and now he looks up.", 0), ("Gotze! Left foot! Germany lead the World Cup final!", 2)]
d = os.path.expanduser("~/.cache/kokoro")
K, ear, out = Kokoro(f"{d}/kokoro-v1.0.onnx", f"{d}/voices-v1.0.bin"), Ear(), []
for q in json.load(open(os.path.join(os.path.dirname(__file__), "..", "data", "voices.json"), encoding="utf8"))["library"]:
    P = []
    for t, h in [(f"Number {N[q['no'] - 1]}.", 0)] + LINES:
        x, sr = K.create(t, voice=q["voice"], lang=q["lang"], speed=1.0 if t.startswith("Number") else q["speed"])
        i = np.where(np.abs(x) > 0.01)[0]
        x = lift(x[max(0, i[0] - 400) : i[-1] + 900], sr, h)
        x = x * 0.11 * (1.25 if h == 2 else 1) / np.sqrt((x[np.abs(x) > 0.02] ** 2).mean())
        sf.write("/tmp/sample.wav", np.clip(x, -0.97, 0.97), sr)
        print(q["no"], h, ear("/tmp/sample.wav"), "| extra:", extra(t, ear("/tmp/sample.wav")))
        P += [np.clip(x, -0.97, 0.97), np.zeros(int(0.3 * sr))]
    out += P + [np.zeros(int(0.5 * sr))]
sf.write("/tmp/sampler.wav", np.concatenate(out), sr)
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", "/tmp/sampler.wav", "-ar", "48000", "-b:a", "160k", sys.argv[1]], check=True)
