"""python3 film/voice.py <plan.json> <folder> [--guess]   reads the words aloud, listens back to them, and writes voice.wav and time.json
--guess makes time.json from the number of letters, without a voice: enough to look at the pictures.

One reading voice for everything (data/voices.json), as a storyteller does it: when somebody of the town speaks, the same voice goes higher or lower.
A speech recogniser hears every sentence. Words that are not in the script mean: record again. It also tells when each word is said, for the captions."""
import difflib, hashlib, json, os, re, subprocess, sys
import numpy as np, soundfile as sf
from scipy.signal import resample_poly

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "..")
sys.path.insert(0, os.path.join(ROOT, "scripts"))
from namegate import names  # noqa: E402
from voice import extra  # noqa: E402

SR, LOW, HIGH = 48000, 150.5, 174.0
# half tones up or down, and how fast: the storyteller plays everybody himself
CAST = dict(pip=(2.6, 1.0), til=(4.2, 1.04), nan=(3.4, 0.93), ger=(6.5, 1.04), gus=(1.2, 1.06), baz=(-1.4, 0.98), bog=(-2.8, 1.0), ref=(-1.0, 1.05))
KIDS, WOMEN = {2, 5, 33, 35, 100}, {1, 4, 31, 42, 46, 47}


def part(who):
    if not who:
        return 0.0, 1.0
    who, two = who.split(":")[0], ":" in who
    if two:  # a second one of the same kind sounds a little different
        up, tempo = part(who)
        return up + (2 if up < 2 else -2), tempo * 0.98
    if who in CAST:
        return CAST[who]
    n = int(re.sub(r"\D", "", who) or 0)
    h = int(hashlib.md5(who.encode()).hexdigest(), 16)
    return (5.0 if n in KIDS else 3.6 if n in WOMEN else (-3.4, -2.2, 1.6, 2.4, -1.2, 3.0)[h % 6]), (0.97, 1.0, 1.04)[h % 3]


def bend(x, sr, up, tempo, loud):
    if abs(up) < 0.05 and abs(tempo - 1) < 0.01 and not loud:
        return x
    f = f"rubberband=pitch={2 ** (up / 12):.4f}:tempo={tempo:.3f}"
    if loud:
        f += ",equalizer=f=2800:t=q:w=1:g=3,acompressor=threshold=0.1:ratio=2.5:attack=5:release=90"
    q = subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(sr), "-ac", "1", "-i", "-", "-af", f, "-f", "f32le", "-"], input=np.pad(x, sr // 5).astype(np.float32).tobytes(), capture_output=True, check=True)
    return cut(np.frombuffer(q.stdout, np.float32), sr)


def cut(x, sr):
    i = np.where(np.abs(x) > 0.012)[0]
    return x[max(0, i[0] - sr // 60) : i[-1] + sr // 16] if len(i) else x


bare = lambda w: re.sub(r"[^a-z0-9]", "", w.lower())


def align(text, heard, d):
    "the time of each written word, from the words that were heard"
    W = [w for w in text.split() if re.search(r"[A-Za-z0-9]", w)]
    a, b = [bare(w) for w in W], [bare(h[0]) for h in heard]
    T = [None] * len(W)
    for op, i0, i1, j0, j1 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if op == "equal":
            for k in range(i1 - i0):
                T[i0 + k] = heard[j0 + k][1:]
        elif op == "replace":
            t0, t1, n = heard[j0][1], heard[j1 - 1][2], i1 - i0
            for k in range(n):
                T[i0 + k] = (t0 + (t1 - t0) * k / n, t0 + (t1 - t0) * (k + 1) / n)
    size = [len(x) + 1.5 for x in a]
    i = 0
    while i < len(T):
        if T[i] is None:
            j = i
            while j < len(T) and T[j] is None:
                j += 1
            t0, t1 = T[i - 1][1] if i else 0.0, T[j][0] if j < len(T) else d
            if t1 - t0 < 0.08 * (j - i):
                t1 = t0 + 0.08 * (j - i)
            s = sum(size[i:j])
            for k in range(i, j):
                e = t0 + (t1 - t0) * size[k] / s
                T[k] = (t0, e)
                t0 = e
            i = j
        else:
            i += 1
    out, last = [], 0.0
    for w, (t0, t1) in zip(W, T):
        t0 = min(max(last, t0), d)
        t1 = min(max(t0 + 0.05, t1), d + 0.05)
        out.append([w, round(t0, 3), round(t1, 3)])
        last = t0 + 0.04
    return out


class Mouth:
    def __init__(s, cache):
        s.K, s.E, s.c = None, None, cache
        os.makedirs(cache, exist_ok=True)

    def ear(s, x, sr):
        if s.E is None:
            from faster_whisper import WhisperModel

            s.E = WhisperModel(os.environ.get("EAR", "small.en"), device="cpu", compute_type="int8", cpu_threads=os.cpu_count())
        y = np.pad(resample_poly(x, 2, 3), (1600, 6400)).astype(np.float32)
        R = [w for q in s.E.transcribe(y, beam_size=1, condition_on_previous_text=False, word_timestamps=True)[0] for w in q.words]
        return [(w.word.strip(), max(0, w.start - 0.1), max(0.05, w.end - 0.1)) for w in R]

    def __call__(s, text, who, speed):
        up, tempo = part(who)
        loud = text.rstrip().endswith("!")
        say = re.sub(r"\bVAR\b", "V.A.R.", text).replace("–", " to ")
        say = re.sub(r"\b([A-Z]{2,})\b", lambda m: m.group(0) if m.group(0) in ("ATM", "TV", "OK", "ID", "DJ") else m.group(0).capitalize(), say)
        key = hashlib.md5(json.dumps([say, who, round(speed, 3), up, tempo, loud, 4]).encode()).hexdigest()[:16]
        p = f"{s.c}/{key}"
        if os.path.exists(p + ".json"):
            return sf.read(p + ".wav", dtype="float32")[0], json.load(open(p + ".json"))
        if s.K is None:
            from kokoro_onnx import Kokoro

            d = os.path.expanduser("~/.cache/kokoro")
            s.K = Kokoro(f"{d}/kokoro-v1.0.onnx", f"{d}/voices-v1.0.bin")
            s.V = json.load(open(os.path.join(ROOT, "data", "voices.json"), encoding="utf8"))["voices"]["main"]
        best = None
        for k, f in enumerate((1.0, 0.95, 1.05, 0.9, 1.1)):
            x, sr = s.K.create(say, voice=s.V["voice"], lang=s.V["lang"], speed=speed * f)
            x = cut(x, sr)
            H = s.ear(x, sr)
            heard = " ".join(h[0] for h in H)
            ex = extra(say, heard)
            miss = 1 - difflib.SequenceMatcher(None, [bare(w) for w in say.split()], [bare(h[0]) for h in H]).ratio()
            if best is None or (bool(ex), miss) < best[0]:
                best = ((bool(ex), miss), x, H, heard, ex, k + 1)
            if not ex and miss < 0.35:
                break
        (_, miss), x, H, heard, ex, k = best
        n = len(x) / sr
        W = align(text, H, n)
        y = bend(x, sr, up + (0.7 if loud else 0), tempo * (1.02 if loud else 1), loud)
        r = len(y) / sr / n
        y = resample_poly(y, SR // sr, 1).astype(np.float32)
        y *= 0.12 / (np.sqrt((y[np.abs(y) > 0.01] ** 2).mean()) + 1e-6)
        m = dict(words=[[w, round(a * r, 3), round(b * r, 3)] for w, a, b in W], heard=heard, extra=ex, miss=round(miss, 2), tries=k)
        sf.write(p + ".wav", np.clip(y, -1, 1), SR, subtype="PCM_16")
        json.dump(m, open(p + ".json", "w"))
        return sf.read(p + ".wav", dtype="float32")[0], m


def guess(text, who, speed):
    W = [w for w in text.split() if re.search(r"[A-Za-z0-9]", w)]
    t, out = 0.0, []
    for w in W:
        d = 0.105 + 0.041 * len(bare(w)) + (0.22 if w[-1] in ".!?," else 0)
        out.append([w, round(t, 3), round(t + d, 3)])
        t += d
    return np.zeros(int(t * SR), np.float32), dict(words=out, heard="", extra=[])


def lay(plan, M, speed, air=0.0):  # air: seconds of extra quiet after every beat, half of it at every pause inside one
    t, track, B, bad = 0.25, [], [], []
    for b in plan["beats"]:
        t += next((i["s"] for i in b["items"] if i["kind"] == "lead"), 0)
        t0, words = t, []
        S = []
        for s in b["segs"]:
            x, m = M(s["text"], s["who"], speed)
            if m["extra"] or names(m["heard"]) and not names(s["text"]) and set(names(m["heard"])) - {"Echo"} and m["extra"]:
                bad.append((b["line"], s["text"], m["heard"]))
            track.append((t, x))
            words += [[w, round(t + a, 3), round(t + e, 3), s["who"]] for w, a, e in m["words"]]
            S.append([s["who"], round(t, 3), round(t + len(x) / SR, 3)])
            r = s.get("rest", 0.1 if s is not b["segs"][-1] else 0)
            t += len(x) / SR + r + (air / 2 if r >= 0.2 else 0)
        its = []
        for i in b["items"]:
            if i["kind"] == "lead":
                continue
            k = i["at"]
            its.append(dict(i, t=round(words[k - 1][2] + 0.03 + i["gap"] if k and (i.get("hold") or i.get("gap")) else words[k][1] - 0.04 if k < len(words) else words[-1][2] + 0.03, 3)))
        gap = 0.22 if b["segs"][-1]["text"].rstrip()[-1:] in ".!?" else 0.08
        gap += air
        B.append(dict(t0=round(t0, 3), t1=0, words=words, segs=S, items=its))
        t += gap
    for i, b in enumerate(B):
        b["t1"] = B[i + 1]["t0"] if i + 1 < len(B) else round(t, 3)
    B[0]["t0"] = 0
    return t, track, B, bad


def main():
    global LOW, HIGH
    plan, out = json.load(open(sys.argv[1])), sys.argv[2]
    if plan["head"]["id"][0] == "L":
        LOW, HIGH = 602.0, 900.0
        plan["head"].setdefault("speed", 0.93)
    os.makedirs(out, exist_ok=True)
    M = guess if "--guess" in sys.argv else Mouth(os.path.join(out, "say"))
    speed = float(plan["head"].get("speed", 0.96))
    for k in range(4):
        t, track, B, bad = lay(plan, M, speed)
        end = B[-1]["t0"] + 20 if plan.get("close") else t + 1.0  # the end card stands 20 seconds, the longest that YouTube allows
        if plan.get("close") and t > end - 2:
            sys.exit("the last words are longer than the end card")
        print(f"speed {speed:.3f}: {end:.1f} s, {len(bad)} doubtful", flush=True)
        if LOW <= end <= HIGH or M is guess:
            break
        if end < LOW and plan.get("close"):  # a long film that is a little short gets longer pauses, not a second recording
            room = len(plan["beats"]) - 1 + sum(q.get("rest", 0) >= 0.2 for b in plan["beats"][:-1] for q in b["segs"]) / 2
            air = (LOW + 2 - end) / room
            if air <= 0.55:
                t, track, B, bad = lay(plan, M, speed, air)
                end = B[-1]["t0"] + 20
                print(f"{air:.2f} s more quiet after every beat: {end:.1f} s", flush=True)
                break
        s2 = min(1.18, max(0.9, speed * end / (LOW + 3 if end < LOW else HIGH - 3)))
        if abs(s2 - speed) < 0.004:
            break
        speed = s2
    if bad:
        for b in bad:
            print("BAD line", *b)
        sys.exit("words that are not in the script")
    if end > HIGH + 1 and M is not guess:
        sys.exit(f"{end:.1f} s: too long, take words out")
    if end < LOW:
        if end < LOW - 4 and M is not guess:
            sys.exit(f"{end:.1f} s: too short, write more words")
        end = end if plan.get("close") else LOW
    n = int(end * SR)
    v = np.zeros(n, np.float32)
    for a, x in track:
        i = int(a * SR)
        v[i : i + len(x)] += x[: n - i]
    sf.write(f"{out}/voice.wav", np.clip(v, -1, 1), SR, subtype="PCM_16")
    B[-1]["t1"] = round(end, 3)
    e = np.sqrt(np.convolve(v**2, np.ones(1600) / 1600, "same"))[:: SR // 60]
    json.dump(dict(end=round(end, 3), speed=round(speed, 3), beats=B, loud=[round(float(min(1, q / 0.2)), 2) for q in e]), open(f"{out}/time.json", "w"))


if __name__ == "__main__":
    main()
