"""Read a script aloud and listen back to every line.

python3 scripts/voice.py matches/2014/script.json out/2014/voice [--no-listen]
python3 scripts/voice.py --listen matches/2014/script.json out/2014/voice     only listen, also to recordings made elsewhere

The voices are in data/voices.json. A reading voice sometimes adds words of its own (its name, a greeting, a label). So a speech
recogniser hears every recording; a line with words that are not in the script is recorded again, and if it still has them the
run fails and names the line. Lines that are already recorded are kept, so a stopped run goes on where it was.

Models (~350 MB, once): kokoro-v1.0.onnx and voices-v1.0.bin from github.com/thewh1teagle/kokoro-onnx (release model-files-v1.0)
in ~/.cache/kokoro. Listening: faster-whisper, model base.en (~140 MB, once).
"""
import difflib, hashlib, json, os, re, sys
import numpy as np, soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from check_script import INTRO, MACHINE, PEOPLE, VOICE_NAME, check

ONES = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split()
TENS = "- - twenty thirty forty fifty sixty seventy eighty ninety".split()
NUM = set(ONES + TENS + "hundred thousand and first second third fourth fifth sixth seventh eighth ninth tenth nil a oh o".split())


def words(t):
    t = re.sub(r"(\d)[,.](\d)", r"\1\2", t.lower().replace("’", "'"))
    return [w for w in re.findall(r"[a-z]+|\d+", re.sub(r"'(s|re|ll|ve|d|m|t)\b", "", t))]


def extra(text, heard):
    "words that were spoken but do not stand in the script: [] is good"
    a, b = words(text), words(heard)
    for m in VOICE_NAME.finditer(heard):
        if m.group(1).lower() not in a:
            return [m.group(0)]
    if m := (MACHINE.search(heard) or INTRO.search(heard)):
        if not set(words(m.group(0))) <= set(a):
            return [m.group(0)]
    num = lambda L: all(w.isdigit() or w in NUM or len(w) < 3 for w in L)
    out, S = [], difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes()
    for op, i0, i1, j0, j1 in S:
        A, B = a[i0:i1], b[j0:j1]
        if op == "equal" or not B or num(B) or "".join(A) == "".join(B):
            continue
        edge = j0 == 0 or j1 == len(b)
        long = len("".join(B)) - len("".join(A))  # names are misheard, but not much longer than written
        if op == "insert" and (edge or len(B) > 1) or op == "replace" and (long > 9 or len(B) > len(A) + 2):
            out.append(" ".join(B))
    return out


class Ear:
    def __init__(s):
        from faster_whisper import WhisperModel

        s.m = WhisperModel(os.environ.get("EAR", "base.en"), device="cpu", compute_type="int8", cpu_threads=2)

    def __call__(s, path):
        import scipy.signal as sg

        x, sr = sf.read(path, dtype="float32")
        x = x if x.ndim == 1 else x.mean(1)
        g = np.gcd(sr, 16000)
        x = sg.resample_poly(x, 16000 // g, sr // g).astype(np.float32)
        return " ".join(q.text for q in s.m.transcribe(np.pad(x, (1600, 4800)), beam_size=1, condition_on_previous_text=False, without_timestamps=True)[0]).strip()


def main():
    argv = [a for a in sys.argv[1:] if a[0] != "-"]
    only, deaf = "--listen" in sys.argv, "--no-listen" in sys.argv
    script, out = argv
    if check(script):
        sys.exit("script rejected, nothing was recorded")
    cfg = json.load(open(os.path.join(HERE, "..", "data", "voices.json"), encoding="utf8"))
    lines = json.load(open(script, encoding="utf8"))["lines"]
    os.makedirs(out, exist_ok=True)
    log = f"{out}/heard.json"
    H = json.load(open(log)) if os.path.exists(log) else {}
    K, ear = None, None if deaf else Ear()

    def say(name, text, voice, lang, speed):
        nonlocal K
        if K is None:
            from kokoro_onnx import Kokoro

            d = os.path.expanduser("~/.cache/kokoro")
            K = Kokoro(f"{d}/kokoro-v1.0.onnx", f"{d}/voices-v1.0.bin")
        x, sr = K.create(text, voice=voice, lang=lang, speed=speed)
        i = np.where(np.abs(x) > 0.01)[0]
        x = x[max(0, i[0] - sr // 50) : i[-1] + sr // 20]
        sf.write(f"{out}/{name}.wav", x, sr)
        return len(x) / sr

    bad = []
    for l, nx in zip(lines, lines[1:] + [None]):
        v, p = cfg["voices"][l["voice"]], f"{out}/{l['id']}.wav"
        room = l["end"] - l["start"]
        sig = hashlib.md5(json.dumps([l["text"], {k: v[k] for k in ("voice", "lang", "speed")}, round(room, 2)]).encode()).hexdigest()[:12]
        q = H.get(l["id"], {})
        if q.get("ok") and q.get("sig") == sig and os.path.exists(p):
            continue
        if only and not os.path.exists(p):
            bad.append((l["id"], "no recording"))
            continue
        ex, text = [], ""
        for k, f in enumerate((1.0, 0.96, 1.04, 0.92)):  # another speed is another reading
            if not only:
                t = say(l["id"], l["text"], v["voice"], v["lang"], v["speed"] * f)
                if t > room:  # speak a little faster rather than run into the next line
                    t = say(l["id"], l["text"], v["voice"], v["lang"], min(1.35, v["speed"] * f * t / room * 1.03))
            else:
                t = sf.info(p).duration
            if ear is None:
                break
            text = ear(p)
            ex = extra(l["text"], text)
            if not ex or only:
                break
        most = max(room, nx["start"] - l["start"] - 0.12) if nx else room + 0.5  # it may use the breath before the next line
        good = not ex and t <= most + 0.05
        H[l["id"]] = dict(sig=sig, ok=good, seconds=round(t, 2), heard=text, extra=ex, tries=k + 1)
        json.dump(H, open(log, "w"), indent=0)
        if not good:
            bad.append((l["id"], f"extra words {ex}: heard {text!r}" if ex else f"{t:.2f} s, room for {most:.2f} s: shorten the line"))
            print("BAD", *bad[-1], flush=True)
    if not only:
        for i, v in enumerate(cfg["crowd"]):
            for n, w, sp in (("goal", "Goal!", 0.9), ("go", "Let's go! Let's go!", 1.0)):
                if not os.path.exists(f"{out}/crowd_{n}_{i}.wav"):
                    say(f"crowd_{n}_{i}", w, v, "en-gb" if v[0] == "b" else "en-us", sp)
    print(f"{len(lines)} lines, {len(lines) - len(bad)} good, {sum(q.get('tries', 1) > 1 for q in H.values())} recorded again" + (", NOT listened to" if deaf else ", every one listened to"))
    sys.exit(bool(bad))


if __name__ == "__main__":
    main()
