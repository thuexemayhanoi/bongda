"""Read a script aloud and listen back to every line.

python3 scripts/voice.py matches/2014/script.json out/2014/voice [--no-listen]
python3 scripts/voice.py --listen matches/2014/script.json out/2014/voice     only listen, also to recordings made elsewhere

The voices are in data/voices.json. A reading voice sometimes adds words of its own (its name, a greeting, a label). So a speech
recogniser hears every recording; a line with words that are not in the script is recorded again, and if it still has them the
run fails and names the line. Lines that are already recorded are kept, so a stopped run goes on where it was.

Models (~350 MB, once): kokoro-v1.0.onnx and voices-v1.0.bin from github.com/thewh1teagle/kokoro-onnx (release model-files-v1.0)
in ~/.cache/kokoro. Listening: faster-whisper, model small.en (~480 MB, once); base.en wrote Jorginho as George and Eckel as Echo.
"say" in data/voices.json tells the voice how a foreign name sounds; script and subtitles keep the right spelling.
"""
import difflib, hashlib, json, os, re, subprocess, sys
import numpy as np, soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from check_script import INTRO, MACHINE, check
from namegate import names

ONES = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split()
TENS = "- - twenty thirty forty fifty sixty seventy eighty ninety".split()
NUM = set(ONES + TENS + "hundred thousand and first second third fourth fifth sixth seventh eighth ninth tenth nil a oh o".split())


def words(t):
    t = re.sub(r"(\d)[,.](\d)", r"\1\2", t.lower().replace("’", "'"))
    return [w for w in re.findall(r"[a-z]+|\d+", re.sub(r"'(s|re|ll|ve|d|m|t)\b", "", t))]


def respell(text, heard):
    "the listener's spelling of a real name put back into the script's, only where the sound is the same: Santa Maria is Santamaria, Heart is Hart, Adam sticks is Adams sticks"
    if re.search(r"\bHart\b", text):
        heard = re.sub(r"\b[Hh]eart\b", "Hart", heard)
    T = re.findall(r"[\w'-]+", text)
    L = ["".join(words(w)) for w in T]
    for n in set(names(heard)) - set(names(text)):
        k = "".join(words(n))
        hit = next((T[i:j] for i in range(len(T)) for j in range(i + 1, min(i + 4, len(T) + 1)) if "".join(L[i:j]) in (k, k + "s")), None)
        if hit:
            heard = heard.replace(n, " ".join(hit))
    return heard


def extra(text, heard):
    "words that were spoken but do not stand in the script: [] is good"
    heard = respell(text, heard)
    a, b = words(text), words(heard)
    if m := sorted(n for n in set(names(heard)) - set(names(text)) if "".join(words(n)) not in "".join(a)):  # Santamaria may come back as Santa Maria  # as strict as the gate at the end: Luis heard as Lewis is recorded again
        return m[:1]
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


# How much is happening: 2 the call of a goal, 1 a line that is shouted, 0 plain talk. (semitones, tempo)
HEAT = {0: None, 1: (0.7, 1.02), 2: (1.9, 1.05)}


def heat(l, goals):
    if any(l["start"] < g + 4.5 and l["end"] > g - 0.4 for g in goals) and "!" in l["text"]:
        return 2
    return int(l["text"].rstrip().endswith("!"))


def lift(x, sr, h):
    "raise a line the way a voice rises when it gets excited: higher, a little faster, brighter"
    if not HEAT[h]:
        return x
    up, tempo = HEAT[h]
    f = f"rubberband=pitch={2 ** (up / 12):.4f}:tempo={tempo}:formant=preserved,equalizer=f=2800:t=q:w=1:g={2 * h},acompressor=threshold=0.1:ratio=2.5:attack=5:release=90"
    x = np.pad(x, sr // 5)  # the stretcher blurs the edges: give it silence, cut that off again
    q = subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(sr), "-ac", "1", "-i", "-", "-af", f, "-f", "f32le", "-"], input=x.astype(np.float32).tobytes(), capture_output=True, check=True)
    y = np.frombuffer(q.stdout, np.float32)
    i = np.where(np.abs(y) > 0.01)[0]
    y = y[max(0, i[0] - sr // 50) : i[-1] + sr // 20]
    return y * min(1, 0.95 / (np.abs(y).max() + 1e-9))


class Ear:
    def __init__(s):
        from faster_whisper import WhisperModel

        s.m = WhisperModel(os.environ.get("EAR", "small.en"), device="cpu", compute_type="int8", cpu_threads=2)

    def __call__(s, path):
        import scipy.signal as sg

        x, sr = sf.read(path, dtype="float32")
        x = x if x.ndim == 1 else x.mean(1)
        g = np.gcd(sr, 16000)
        x = sg.resample_poly(x, 16000 // g, sr // g).astype(np.float32)
        return " ".join(q.text for q in s.m.transcribe(np.pad(x, (1600, 4800)), beam_size=1, condition_on_previous_text=False, without_timestamps=True)[0]).strip()


def sounds(text, say, phon):
    """Text as sounds.  A name written as /.../ in the list is the sound itself: it goes where the voice would have said the name its own way."""
    names = [q for q in sorted(say.items(), key=lambda q: -len(q[0])) if q[1][0] == "/"]
    ipa, left, hold = phon(text), text, []
    for a, b in names:
        n = len(re.findall(rf"\b{re.escape(a)}\b", left))
        if not n:
            continue
        left = re.sub(rf"\b{re.escape(a)}\b", "", left)
        raw = re.sub("[ˈˌ]", "", phon(a)).strip()
        body = "[ˈˌ]?" + "[ˈˌ]?".join("[iɪəɐɚ]" if c in "iɪəɐɚ" and j in (0, len(raw) - 1) else r"\s*" if c == " " else re.escape(c) for j, c in enumerate(raw))
        for edge in ((r"(?<![^\s,.!?;:'-])", r"(?=(?:[zsɹ]|[ɪᵻ]z)?(?:[\s,.!?;:'-]|$))"), ("", "")):
            hits = list(re.finditer(edge[0] + body + edge[1], ipa))[:n]
            if hits:
                break
        for m in reversed(hits):
            hold.append(b[1:-1])
            ipa = ipa[: m.start()] + f"\x01{len(hold) - 1}\x02" + ipa[m.end() :]  # kept apart, so that a shorter name is not looked for inside it
        if len(hits) < n:
            print("SAY", a, f"found {len(hits)} of {n} in", ipa, flush=True)
    return re.sub("\x01(\\d+)\x02", lambda m: hold[int(m[1])], ipa)


def settings(S):
    "voices and the reading of names for one script; club and Euro films (key 001-...) add the names of the shoot-out films and their own list"
    load = lambda f: json.load(open(os.path.join(HERE, "..", f), encoding="utf8"))
    cfg = load("data/voices.json")
    if re.match(r"\d{3}-", str(S.get("key", ""))):
        cfg["say"] = cfg.get("say", {}) | load("shootouts/say.json") | load("films/say.json")
    return cfg


def signature(l, v, h, say):
    "a line is recorded again when its words, its voice, its room or the reading of a name in it change"
    q = [l["text"], {k: v[k] for k in ("voice", "lang", "speed")}, round(l["end"] - l["start"], 2), HEAT[h]]
    if n := {a: b for a, b in say.items() if re.search(rf"\b{re.escape(a)}\b", l["text"])}:
        q.append(n)
    return hashlib.md5(json.dumps(q).encode()).hexdigest()[:12]


def main():
    argv = [a for a in sys.argv[1:] if a[0] != "-"]
    only, deaf = "--listen" in sys.argv, "--no-listen" in sys.argv
    script, out = argv
    if check(script):
        sys.exit("script rejected, nothing was recorded")
    S = json.load(open(script, encoding="utf8"))
    cfg = settings(S)
    print(len(cfg.get("say", {})), "names are read from the lists", flush=True)
    lines, goals = S["lines"], [e["t"] for e in S.get("events", []) if e["type"] == "goal"]
    os.makedirs(out, exist_ok=True)
    log = f"{out}/heard.json"
    H = json.load(open(log)) if os.path.exists(log) else {}
    K, ear = None, None if deaf else Ear()

    def say(name, text, voice, lang, speed, h=0):
        nonlocal K
        if K is None:
            from kokoro_onnx import Kokoro

            d = os.path.expanduser("~/.cache/kokoro")
            K = Kokoro(f"{d}/kokoro-v1.0.onnx", f"{d}/voices-v1.0.bin")
        for a, b in sorted(cfg.get("say", {}).items(), key=lambda q: -len(q[0])):
            if b[0] != "/":
                text = re.sub(rf"\b{a}\b", b, text)
        ipa = sounds(text, cfg.get("say", {}), lambda q: K.tokenizer.phonemize(q, lang))
        x, sr = K.create(ipa, voice=voice, speed=speed, is_phonemes=True)
        i = np.where(np.abs(x) > 0.01)[0]
        x = lift(x[max(0, i[0] - sr // 50) : i[-1] + sr // 20], sr, h)
        sf.write(f"{out}/{name}.wav", x, sr)
        return len(x) / sr

    bad = []
    for l, nx in zip(lines, lines[1:] + [None]):
        v, p = cfg["voices"][l["voice"]], f"{out}/{l['id']}.wav"
        room = l["end"] - l["start"]
        h = heat(l, goals)
        sig = signature(l, v, h, cfg.get("say", {}))
        q = H.get(l["id"], {})
        if q.get("ok") and q.get("sig") == sig and os.path.exists(p):
            continue
        if only and not os.path.exists(p):
            bad.append((l["id"], "no recording"))
            continue
        ex, text = [], ""
        for k, f in enumerate((1.0, 0.96, 1.04, 0.92)):  # another speed is another reading
            if not only:
                t = say(l["id"], l["text"], v["voice"], v["lang"], v["speed"] * f, h)
                sp, more = v["speed"] * f, t / room * 1.03
                while t > room and sp < 1.35:  # speak a little faster rather than run into the next line, then in small steps: pauses shrink less than words
                    sp, more = min(1.35, sp * more), 1.03
                    t = say(l["id"], l["text"], v["voice"], v["lang"], sp, h)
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
        H[l["id"]] = dict(sig=sig, ok=good, seconds=round(t, 2), heard=respell(l["text"], text), extra=ex, tries=k + 1)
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
