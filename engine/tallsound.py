"""Voice and sound of the tall films (engine/shootout.py, engine/skill_short.py).

voice(lines, out)  reads every line, listens back to it (no word may be added, see scripts/voice.py) and keeps the moment of
                   every spoken word for the captions -> out/voice/*.wav and out/voice.json {line: {dur, words}}
mix(film, out)     every kick, net, post, whistle, crowd and music at its moment, voice on top -> out/sound.wav (-14 LUFS)
srt(film, path)    the captions as a subtitle file
"""
import difflib, glob, hashlib, json, os, re, subprocess, sys
import numpy as np, soundfile as sf

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path[:0] = [ROOT, f"{ROOT}/scripts"]
from engine.sound import SR, load, whistle, whoosh

LUFS, PEAK, STANDS = -14.0, 0.84, 0.8
CROWD = ("crowd_", "applause", "stand_drums")


def saying():
    return {**json.load(open(f"{ROOT}/data/voices.json", encoding="utf8")).get("say", {}), **json.load(open(f"{ROOT}/shootouts/say.json", encoding="utf8"))}


class Ear:
    def __init__(s):
        from faster_whisper import WhisperModel

        s.m = WhisperModel(os.environ.get("EAR", "small.en"), device="cpu", compute_type="int8", cpu_threads=2)

    def __call__(s, x, sr):
        import scipy.signal as sg

        g = np.gcd(sr, 16000)
        y = sg.resample_poly(x, 16000 // g, sr // g).astype(np.float32)
        W = []
        for q in s.m.transcribe(np.pad(y, (1600, 4800)), beam_size=1, condition_on_previous_text=False, word_timestamps=True)[0]:
            W += [(w.word.strip(), max(0.0, w.start - 0.1), max(0.0, w.end - 0.1)) for w in q.words]
        return " ".join(w[0] for w in W), W


def align(text, heard, dur):
    "a time for every written word, from the times of the words the listener heard"
    w = text.split()
    key = lambda q: re.sub(r"[^a-z0-9]", "", q.lower())
    a, b = [key(q) for q in w], [key(q[0]) for q in heard]
    z = np.cumsum([0] + [len(q) + 2.2 + (4 if q[-1] in ".?!" else 2 if q[-1] == "," else 0) for q in w])
    X, Y = [0.0], [0.0]  # letters -> seconds, fixed where a word was heard as written
    for op, i0, i1, j0, j1 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if op == "equal":
            for i, j in zip(range(i0, i1), range(j0, j1)):
                X.append(float(z[i]) + 1e-3), Y.append(float(heard[j][1]))
    X.append(float(z[-1]) + 1e-2), Y.append(dur)
    Y = np.maximum.accumulate(np.minimum(Y, dur))
    t = np.interp(z, X, Y)
    return [(round(float(t[i]), 3), round(float(max(t[i + 1], t[i] + 0.05)), 3)) for i in range(len(w))]


def voice(lines, out, last=(), speed=0.95, log=print):
    "lines: [dict(id, text)]; last: ids that are shouted loudest"
    from check_script import problems
    from voice import extra, lift

    cfg = json.load(open(f"{ROOT}/data/voices.json", encoding="utf8"))
    V, say = cfg["voices"]["main"], saying()
    os.makedirs(f"{out}/voice", exist_ok=True)
    p = f"{out}/voice.json"
    H = json.load(open(p)) if os.path.exists(p) else {}
    K = ear = None
    bad = []
    for l in lines:
        if q := problems(l["text"]):
            sys.exit(f"{l['id']}: {q}: {l['text']}")
    for l in lines:
        h = 2 if l["id"] in last else int(l["text"].rstrip().endswith("!"))
        spoken = l["text"]
        for a, b in say.items():
            spoken = re.sub(rf"\b{a}\b", b, spoken)
        sig = hashlib.md5(json.dumps([l["text"], spoken, V["voice"], speed, h]).encode()).hexdigest()[:12]
        f = f"{out}/voice/{l['id']}.wav"
        if H.get(l["id"], {}).get("sig") == sig and H[l["id"]]["ok"] and os.path.exists(f):
            continue
        if K is None:
            from kokoro_onnx import Kokoro

            d = os.path.expanduser("~/.cache/kokoro")
            K, ear = Kokoro(f"{d}/kokoro-v1.0.onnx", f"{d}/voices-v1.0.bin"), Ear()
        for n, k in enumerate((1.0, 0.95, 1.05, 0.9)):  # another speed is another reading
            x, sr = K.create(spoken, voice=V["voice"], lang=V["lang"], speed=V["speed"] * speed * k)
            i = np.where(np.abs(x) > 0.01)[0]
            x = lift(x[max(0, i[0] - sr // 50) : i[-1] + sr // 20], sr, h)
            heard, W = ear(x, sr)
            ex = extra(l["text"], heard)
            if ex:  # a foreign name that is said by its sound is heard as other words: that is not an added word
                ex = extra(spoken, heard)
            if not ex:
                break
        sf.write(f, x, sr)
        dur = len(x) / sr
        H[l["id"]] = dict(sig=sig, ok=not ex, dur=round(dur, 3), words=align(l["text"], W, dur), heard=heard, extra=ex, tries=n + 1)
        json.dump(H, open(p, "w"), indent=0, ensure_ascii=False)
        if ex:
            bad.append((l["id"], ex, heard))
            log("BAD", *bad[-1], flush=True)
    return H, bad


# ---------- sound
def heart():
    "one double beat of a heart"
    t = np.arange(int(0.62 * SR)) / SR
    b = lambda t0, f, a: np.where(t >= t0, a * np.sin(2 * np.pi * (f * (t - t0) - 22 * np.clip(t - t0, 0, 0.12) ** 2 * 8)) * np.exp(-np.clip(t - t0, 0, None) * 17), 0)
    x = b(0, 58, 1.0) + b(0.2, 52, 0.7)
    return (x * np.minimum(1, t / 0.004)).astype(np.float32)


def tick():
    "a small bell: look here"
    t = np.arange(int(0.5 * SR)) / SR
    x = np.sin(2 * np.pi * 1318.5 * t) * np.exp(-t * 11) + 0.5 * np.sin(2 * np.pi * 1975.5 * t) * np.exp(-t * 15) + 0.25 * np.sin(2 * np.pi * 3951 * t) * np.exp(-t * 26)
    return (0.6 * x * np.minimum(1, t / 0.002)).astype(np.float32)


def wrong():
    "two low notes going down: that was a mistake"
    t = np.arange(int(0.55 * SR)) / SR
    n = lambda t0, f: np.where(t >= t0, np.tanh(3 * np.sin(2 * np.pi * f * (t - t0))) * np.exp(-np.clip(t - t0, 0, None) * 9), 0)
    x = n(0, 196.0) + n(0.17, 138.6)
    return (0.3 * x * np.minimum(1, t / 0.003)).astype(np.float32)


def beat(bpm=100, bars=8):
    "eight bars of drums, bass and short chords, made here"
    r = np.random.default_rng(7)
    q = 60 / bpm
    N = int(bars * 4 * q * SR)
    o = np.zeros((N + SR, 2), np.float32)

    def put(x, t, g=1.0, pan=0.0):
        i = int(t * SR)
        o[i : i + len(x)] += (x * g)[: len(o) - i, None] * np.array([1 - max(0, pan), 1 + min(0, pan)], np.float32)

    T = lambda d: np.arange(int(d * SR)) / SR
    t = T(0.32)
    kick = np.sin(2 * np.pi * (48 * t + 70 * (1 - np.exp(-t * 32)) / 32)) * np.exp(-t * 10)
    t = T(0.2)
    hiss = r.normal(size=len(t))
    clap = np.convolve(hiss, [1, -0.6, -0.3], "same") * (np.exp(-t * 24) + 0.6 * np.exp(-((t - 0.018) * 300) ** 2)) * 0.32
    t = T(0.06)
    hat = np.diff(r.normal(size=len(t) + 1)) * np.exp(-t * 85) * 0.16
    pluck = lambda f, d: (lambda t: (np.sin(2 * np.pi * f * t) + 0.45 * np.sin(4 * np.pi * f * t) * np.exp(-t * 12) + 0.2 * np.sin(6 * np.pi * f * t) * np.exp(-t * 20)) * np.exp(-t * 7) * np.minimum(1, t / 0.004))(T(d))
    note = lambda n: 440 * 2 ** ((n - 69) / 12)
    chords = [(45, (57, 60, 64)), (41, (57, 60, 65)), (48, (55, 60, 64)), (43, (55, 59, 62))]
    for b in range(bars):
        root, ch = chords[(b // 1) % 4]
        t0 = b * 4 * q
        for k in (0, 1.5, 2.5) if b % 2 else (0, 2, 2.75):
            put(kick, t0 + k * q, 0.85)
        for k in (1, 3):
            put(clap, t0 + k * q, 0.8)
        for k in range(8):
            put(hat, t0 + (k / 2 + (0.08 if k % 2 else 0)) * q, 1.0 if k % 2 else 0.55, 0.3 if k % 2 else -0.3)
        for k in (0, 0.75, 1.5, 2.5, 3.25):
            put(pluck(note(root - 12 + (12 if k == 3.25 else 0)), 0.4), t0 + k * q, 0.5)
        for k in (0.5, 1.75, 3):
            for j, n in enumerate(ch):
                put(pluck(note(n + 12), 0.45), t0 + k * q, 0.13, (-0.4, 0, 0.4)[j])
    o[: SR] += o[N : N + SR]  # the tail goes round to the start
    o = o[:N]
    return (o / np.abs(o).max() * 0.6).astype(np.float32)


def lib():
    A = {}
    for f in glob.glob(f"{ROOT}/assets/audio/*"):
        x, sr = sf.read(f, dtype="float32")
        A[os.path.basename(f).split(".")[0]] = x if x.ndim == 2 else np.stack([x, x], 1)
    st = lambda x: np.stack([x, x], 1).astype(np.float32)
    A["whistle_short"], A["heart"], A["whoosh_low"] = st(whistle(0.28)), st(heart()), st(whoosh(1.2, 150, 900))
    A["tick"], A["wrong"], A["beat"] = st(tick()), st(wrong()), beat()
    return A


def polish(x):
    from engine.mix import polish as p

    return p(x)


def mix(film, out):
    A, (E, energy) = lib(), film.sounds()
    N = int(film.len * SR)
    t = np.arange(N) / SR
    zero = lambda: np.zeros((N, 2), np.float32)
    bed, mus, fx, vo, duck = zero(), zero(), zero(), np.zeros(N, np.float32), np.zeros(N, np.float32)
    x = A["crowd_bed"]
    T, G = energy
    bed += x[np.arange(N) % len(x)] * (0.36 * np.interp(t, T, G))[:, None].astype(np.float32)
    if getattr(film, "vuvuzela", False):
        x = A["crowd_vuvuzela"]
        bed += x[np.arange(N) % len(x)] * 0.1
    if getattr(film, "rain", False):
        x = A["rain"]
        mus += x[np.arange(N) % len(x)] * 0.22
    for s, k, g, pan, L in E:
        x = A[k]
        m = min(len(x), int(L * SR)) if L else len(x)
        j = int(round(s * SR))
        if j >= N or j + m <= 0:
            continue
        p, q = max(0, -j), min(m, N - j)
        y = x[p:q] * g
        if L and m < len(x):
            f = np.clip(np.minimum(np.arange(p, q) / (0.2 * SR), (m - np.arange(p, q)) / (0.8 * SR)), 0, 1)
            y = y * f[:, None].astype(np.float32)
        w = bed if k.startswith(CROWD) else mus if k.startswith(("music", "sting", "trumpet", "beat")) else fx
        w[max(0, j) : j + q] += y * np.array([1 - max(0, pan), 1 + min(0, pan)], np.float32)
    for l in film.lines:
        v = polish(load(f"{out}/voice/{l['id']}.wav"))
        j = int(l["start"] * SR)
        v = v[: max(0, N - j)]
        vo[j : j + len(v)] += v
        duck[max(0, j - int(0.05 * SR)) : j + len(v) + int(0.08 * SR)] = 1
    c = np.cumsum(np.insert(duck, 0, 0.0), dtype=np.float64)
    w = int(0.12 * SR)
    i = np.arange(N)
    du = ((c[np.minimum(N, i + w)] - c[np.maximum(0, i - w)]) / (2 * w)).astype(np.float32)
    bed *= 1.5
    mus *= 1.5
    k = SR // 20
    e = np.sqrt(np.add.reduceat(((bed + mus) ** 2).mean(1), np.arange(0, N, k)) / k + 1e-9)
    e = np.interp(i, np.arange(len(e)) * k + k / 2, np.convolve(np.pad(e, 4, "edge"), np.ones(9) / 9, "valid"))
    most = 1.3 * 0.16 * 10 ** (-9 / 20)  # the voice stays 9 dB above everything else
    g = np.minimum(1 - 0.42 * du, 1 - du + du * np.minimum(1, most / e)).astype(np.float32)
    bg = (bed * STANDS + mus) * g[:, None] + fx * 0.85 * (1 - 0.25 * du)[:, None]
    o = np.tanh((bg + 1.3 * vo[:, None]) * 1.05)
    o *= np.clip(np.minimum(t / 0.05, (film.len - t) / 0.35), 0, 1).astype(np.float32)[:, None]
    raw = f"{out}/raw.wav"
    sf.write(raw, o, SR, "FLOAT")
    lufs = lambda f: float([q for q in subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", f, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr.splitlines() if " I:" in q][-1].split()[1])
    gain = LUFS - lufs(raw)
    for _ in range(3):
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", raw, "-af", f"volume={gain:.2f}dB,alimiter=limit={PEAK}:attack=4:release=60:level=disabled", "-ar", str(SR), "-c:a", "pcm_s16le", f"{out}/sound.wav"], check=True)
        d = LUFS - lufs(f"{out}/sound.wav")
        if abs(d) < 0.3:
            break
        gain += d
    os.remove(raw)
    on = du > 0.95
    snr = 20 * np.log10(np.sqrt((1.3 * vo[on]) ** 2).mean() / np.sqrt((bg[on] ** 2).mean(1)).mean())
    return dict(lufs=round(lufs(f"{out}/sound.wav"), 1), voice_over_rest=round(float(snr), 1))


def stamp(t):
    ms = int(round(t * 1000))
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


def srt(film, path):
    n, L = 0, []
    for c in film.caps:
        n += 1
        L.append(f"{n}\n{stamp(c['a'])} --> {stamp(c['b'])}\n{' '.join(c['w'])}\n")
    open(path, "w", encoding="utf8").write("\n".join(L))
    return n
