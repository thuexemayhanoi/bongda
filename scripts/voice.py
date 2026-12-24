"""Read a script aloud with the voices in data/voices.json.  python3 scripts/voice.py demo/script.json out/voice

Models (~350 MB, once): kokoro-v1.0.onnx and voices-v1.0.bin from github.com/thewh1teagle/kokoro-onnx
(release model-files-v1.0) in ~/.cache/kokoro.
"""
import json, os, sys
import numpy as np, soundfile as sf
from kokoro_onnx import Kokoro

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from check_script import check

script, out = sys.argv[1], sys.argv[2]
if check(script):
    sys.exit("script rejected, nothing was recorded")
cfg = json.load(open(os.path.join(HERE, "..", "data", "voices.json"), encoding="utf8"))
d = os.path.expanduser("~/.cache/kokoro")
k = Kokoro(f"{d}/kokoro-v1.0.onnx", f"{d}/voices-v1.0.bin")
os.makedirs(out, exist_ok=True)


def say(name, text, voice, lang, speed):
    x, sr = k.create(text, voice=voice, lang=lang, speed=speed)
    i = np.where(np.abs(x) > 0.01)[0]
    x = x[max(0, i[0] - sr // 50) : i[-1] + sr // 20]
    sf.write(f"{out}/{name}.wav", x, sr)
    return len(x) / sr


for l in json.load(open(script, encoding="utf8"))["lines"]:
    v = cfg["voices"][l["voice"]]
    room = l["end"] - l["start"]
    t = say(l["id"], l["text"], v["voice"], v["lang"], v["speed"])
    if t > room:  # speak a little faster rather than run into the next line
        t = say(l["id"], l["text"], v["voice"], v["lang"], min(1.35, v["speed"] * t / room * 1.03))
    print(f"{l['id']} {t:5.2f}s of {room:.2f}s", "TOO LONG, shorten the line" if t > room + 0.05 else "ok")
for i, v in enumerate(cfg["crowd"]):
    say(f"crowd_goal_{i}", "Goal!", v, "en-gb" if v[0] == "b" else "en-us", 0.9)
    say(f"crowd_go_{i}", "Let's go! Let's go!", v, "en-gb" if v[0] == "b" else "en-us", 1.0)
