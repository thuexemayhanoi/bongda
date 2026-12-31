"""The sound of a whole match:  python3 engine/mix.py 2014 out/2014 [from to]   ->  out/2014/sound.wav

Everything hangs on the script and on the simulated match: every touch of the ball, whistle, goal, save, card and change has its
sound at its moment; the stands breathe with the play and step back while the commentary speaks (out/2014/voice/*.wav, if there).
Works in ten second blocks, so a match of any length needs little memory.
"""
import glob, json, os, subprocess, sys
import numpy as np, soundfile as sf

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, ROOT)
from engine import reel, stickball
from engine.sound import SR, band, load, slow_boom, whistle, whoosh

LUFS, PEAK = -14.0, 0.84
STANDS = 0.8  # how loud the people in the stands are, against commentary, ball and music (owner, 25 Dec 2026: 20 % less than before)
CROWD = ("crowd_", "applause", "stand_drums", "samba", "trumpet_call", "air_horn", "rattle")


def air(d=23):
    "the open air of a ground without people: low wind that comes and goes, quiet, never quite silent; a loop"
    q, n, o = np.random.default_rng(2020), int(d * SR), []
    for _ in (0, 1):
        z = q.normal(size=n + 2 * SR)
        y = 1.0 * band(z, 70, 320) + 0.35 * band(z, 320, 1400)
        g = np.interp(np.arange(len(y)) / SR, np.arange(0, d + 5, 1.7), 0.75 + 0.5 * q.uniform(size=len(np.arange(0, d + 5, 1.7))))
        y, w = y * g, np.linspace(0, 1, 2 * SR)
        y[: 2 * SR] = y[: 2 * SR] * np.sqrt(w) + y[n:] * np.sqrt(1 - w)  # the end runs into the start
        o.append(y[:n])
    o = np.stack(o, 1)
    return (o * 0.01 / np.sqrt((o**2).mean())).astype(np.float32)


def lib():
    A = {}
    for f in glob.glob(f"{ROOT}/assets/audio/*"):
        x, sr = sf.read(f, dtype="float32")
        assert sr == SR, f
        A[os.path.basename(f).split(".")[0]] = x if x.ndim == 2 else np.stack([x, x], 1)
    st = lambda x: np.stack([x, x], 1).astype(np.float32)
    A["whistle_short"], A["whistle_long"] = st(whistle(0.28)), st(whistle(1.15))
    A["whoosh_low"] = st(whoosh(1.2, 150, 900))
    A["air"] = air()
    return A


def plan(r):
    "[(second, sound, gain, pan, length or None)] and the curves of the beds"
    m, d, y = r.m, r.d, r.y
    E, add = [], lambda t, n, g=1.0, pan=0.0, L=None: E.append((float(t), n, float(g), float(np.clip(pan, -0.8, 0.8)), L))
    rep = [(q["a"], q["b"]) for q in r.cuts if q.get("src")]
    live = lambda t: not any(a - 0.05 <= t < b for a, b in rep)
    pan = lambda t: 0.0 if (b := m.ball(t)) is None else float(b[0]) / 75
    wood = y < 1970
    pers = m.per + [p for p in d["periods"] if "shoot" in p["name"]]
    # ---- the ball
    last = -1
    for g, n in zip(m.seg, m.seg[1:] + [None]):
        if g["kind"] == "fly" and live(g["t0"]) and g["t0"] - last > 0.16:
            a, b = m.ball(g["t0"] + 0.01), m.ball(min(g["t1"], g["t0"] + 0.12) - 0.01)
            if a is None or b is None:
                continue
            v = np.linalg.norm(np.array(b) - a) / max(0.05, min(g["t1"], g["t0"] + 0.12) - g["t0"] - 0.02)
            if v > 4:
                add(g["t0"], "kick", np.clip(0.18 + v / 34, 0.2, 1.0) * (0.55 if a[2] > 1.1 else 1), pan(g["t0"]))
                last = g["t0"]
        if g["kind"] == "net" and live(g["t0"]):
            add(g["t0"], "net", 0.65, pan(g["t0"]))
        if g["kind"] == "hold" and g["t1"] - g["t0"] > 0.5:  # touches of a run with the ball
            for t in np.arange(g["t0"] + 0.45, g["t1"] - 0.2, 0.62):
                if live(t):
                    add(t, "kick", 0.13, pan(t))
    for A in m.acts:
        for a in A:
            if a.name in ("sliding_tackle", "slide_foul", "late_tackle", "slide_tackle", "knee_slide") and live(a.t0 + 0.2):
                add(a.t0 + 0.15, "slide", 0.4, pan(a.t0))
    # ---- whistles
    for i, p in enumerate(pers):
        add(p["start"] - 0.12, "whistle_short" if i else "whistle_long", 0.11, 0.05)
        if "shoot" in p["name"]:
            continue
        for k in range(3 if i == len(m.per) - 1 else 2):
            add(p["end"] + (0, 0.42, 0.84)[k], "whistle_long" if k == (2 if i == len(m.per) - 1 else 1) else "whistle_short", 0.12, 0.05)
    # ---- the moments
    big = []
    for k in m.mark:
        t, kd, out = k["t"], k["kind"], k.get("out")
        if kd == "goal" or kd == "pen" and out == "goal":
            f = 1.0 if kd == "goal" else 0.72
            add(t, "crowd_roar", 0.95 * f), add(t + 0.05, "crowd_cheer", 0.8 * f), add(t + 0.12, "crowd_goal_shout", 0.55 * f)
            if kd == "goal":
                add(t + 3.4, "crowd_roar", 0.5), add(t + 4.6, "applause", 0.4)
                big.append(t)
            if kd == "goal" and y >= 1986:
                add(t + 2.2, "air_horn", 0.16, 0.5)
        elif out in ("save", "wide", "over", "post", "cleared", "block"):
            late = 0.12
            if out == "post":
                add(t, "post_wood" if wood else "post", 0.75, pan(t))
            add(t + late, "crowd_ooh", {"post": 0.85, "save": 0.6, "wide": 0.6, "over": 0.6}.get(out, 0.4) * (1.15 if kd == "pen" else 1))
            if out == "save":
                add(t, "kick", 0.55, pan(t)), add(t + 1.1, "applause", 0.32)
        elif kd == "card":
            add(k["from_"] + 0.1, "whistle_long", 0.12), add(t + 0.2, "crowd_boo", 0.42)
            if k["card"] == "red_card":
                add(t + 0.1, "crowd_gasp", 0.8), add(t + 1.6, "crowd_boo", 0.4)
        elif kd in ("foul", "injury", "penalty", "free kick", "flag"):
            add(k.get("from_", t) + 0.1, "whistle_long", 0.11)
            if kd == "penalty":
                add(t + 0.2, "crowd_roar", 0.45)
            if kd in ("foul", "flag"):
                add(t + 0.3, "crowd_boo", 0.25)
        elif kd == "appeal":
            add(t + 0.2, "crowd_boo", 0.4)
    for e in d["events"]:
        if e["type"] == "substitution":
            add(e["t"] + 0.6, "applause", 0.3)
        if e["type"] == "pitch invasion":
            add(e["t"], "crowd_cheer", 0.4)
    # ---- replays: a whoosh in and out, the strike of the ball low and slow
    for q in r.cuts:
        if q.get("src"):
            s, rate = q["src"]
            add(q["a"] - 0.12, "whoosh", 0.32), add(q["b"] - 0.12, "whoosh", 0.32)
            for k in m.mark:
                if k["kind"] in ("shot", "goal", "pen") and k.get("shot") and s < k["shot"] < s + (q["b"] - q["a"]) * rate:
                    add(q["a"] + (k["shot"] - s) / rate, "slow_boom", 0.55), add(q["a"] + (k["shot"] - s) / rate + 0.05, "whoosh_low", 0.35)
    # ---- drums, songs, horns: in the quiet stretches, never over a goal
    kick, end = pers[0]["start"], pers[-1]["end"]
    rng = np.random.default_rng(y)
    busy = sorted(t for t, n, g, *_ in E if n.startswith("crowd_"))
    free = lambda t, L: not any(t - 1.5 < b < t + L + 0.5 for b in busy) and any(p["start"] < t < p["end"] - L for p in pers)
    brazil = "BRA" in m.code
    t = kick + 4
    while t < end - 12:
        kind = rng.choice(["drums", "drums", "chant", "call", "rest", "rest"] if y >= 1970 else ["chant", "claps", "rest", "rest", "rattle" if y == 1966 else "rest"])
        L = {"drums": 15.2, "chant": 9.6, "call": 4.4, "claps": 5, "rattle": 5, "rest": 11}[kind]
        side = rng.choice((-0.5, 0.5))
        if kind == "drums" and brazil:
            L = 17.14
        if kind != "rest" and free(t, L):
            if kind == "drums" and brazil:
                add(t, "samba", 0.3, side * 0.6, L)
            elif kind == "drums":
                for q in range(4):
                    add(t + q * 3.81, "stand_drums", 0.24, side)
            elif kind == "chant":
                for q in range(3):
                    add(t + q * 3.2, "crowd_chant", 0.22, side)
            elif kind == "call":
                add(t, "trumpet_call", 0.2, side)
            elif kind == "claps":
                add(t, "applause", 0.16, side)
            else:
                add(t, "rattle", 0.16, side), add(t + 2.1, "rattle", 0.13, -side)
        t += L + rng.uniform(3, 9)
    # ---- music: the opening, the walk, the break, the cup
    walk = next((q["a"] for q in r.cuts if q["cam"] in ("row", "coach_face")), 36.0)
    add(0, "music_intro", 0.6, 0, max(20.0, min(36.0, walk)))
    t = max(20.0, min(36.0, walk))
    while t < kick - 8:
        add(t, "music_walk", 0.3, 0, min(38.8, kick - 3 - t))
        t += 38.8
    for a in m.per[:-1]:
        add(a["end"] + 1.2, "sting_break", 0.4)
    cup = next((q["a"] for q in r.cuts if q["cam"] == "cup"), r.len - 30)
    add(end + 0.8, "crowd_roar", 0.8), add(end + 0.9, "crowd_cheer", 0.7), add(cup + 0.2, "crowd_cheer", 0.6), add(cup + 0.3, "applause", 0.4)
    add(max(cup, r.len - 36.2), "music_outro", 0.62)
    if r.len - 36.2 > cup + 2:
        add(cup, "music_walk", 0.36, 0, r.len - 36.2 - cup)
    # ---- how loud the stands are: with the ball near a goal, after a goal, in the breaks
    T = np.arange(0, r.len + 1, 0.25)
    en = np.full(len(T), 0.55)
    for i, t in enumerate(T):
        if any(p["start"] <= t <= p["end"] for p in pers):
            b = m.ball(t)
            en[i] = 0.62 + 0.55 * np.clip(((abs(b[0]) if b is not None else 0) - 22) / 24, 0, 1)
        elif t > end:
            en[i] = 0.8
    for g in big + [end]:
        en = np.maximum(en, 1.5 * np.exp(-np.clip(T - g, 0, None) / 9) * (T >= g))
    en = np.convolve(np.pad(en, 4, "edge"), np.ones(9) / 9, "valid")
    beds = [("crowd_bed", 0.36, T, en)]
    if y == 2010:
        beds.append(("crowd_vuvuzela", 0.16, T, 0.6 + 0.4 * en))
    stickball.set_match(m.f)
    if stickball.STADIUM.k.get("sky") == "rain":
        beds.append(("rain", 0.3, T, np.ones(len(T))))
    if (d.get("info") or {}).get("attendance") == 0:  # played behind closed doors: only the ball, the players and the referee
        E = [q for q in E if not q[1].startswith(CROWD)]
        beds = [q for q in beds if not q[0].startswith(CROWD)] + [("air", 0.34, T, np.ones(len(T)))]
    return sorted(E), beds


def polish(v):
    "commentary: even, present"
    v = v / (np.abs(v).max() + 1e-9)
    v = np.tanh(2.2 * v) + 0.35 * band(v, 2500, 5000)
    return (v * 0.16 / np.sqrt((v[np.abs(v) > 0.05] ** 2).mean())).astype(np.float32)


def mix(year, out, a=0.0, b=None, quiet=False):
    r = reel.Reel(year)
    A, (E, beds) = lib(), plan(r)
    b = min(b or r.len, r.len)
    V = []
    for l in r.d["lines"]:
        p = f"{out}/voice/{l['id']}.wav"
        if os.path.exists(p) and a - 12 < l["start"] < b:
            V.append((l["start"], polish(load(p))))
    raw, B = f"{out}/raw.wav", 10 * SR
    stat, N = [], int((b - a) * SR)
    with sf.SoundFile(raw, "w", SR, 2, "FLOAT") as h:
        for i in range(0, N, B):
            n = min(B, N - i)
            t0 = a + i / SR
            t = t0 + np.arange(n) / SR
            bed, mus, fx, vo, duck = np.zeros((n, 2), np.float32), np.zeros((n, 2), np.float32), np.zeros((n, 2), np.float32), np.zeros(n, np.float32), np.zeros(n + 2 * SR, np.float32)
            for k, g, T, e in beds:
                x = A[k]
                w = bed if k.startswith(CROWD) else mus
                w += x[(int(t0 * SR) + np.arange(n)) % len(x)] * (g * np.interp(t, T, e))[:, None].astype(np.float32)
            for s, k, g, pan, L in E:
                x = A[k]
                m = min(len(x), int(L * SR)) if L else len(x)
                j = int(round((s - t0) * SR))
                if j >= n or j + m <= 0:
                    continue
                p, q = max(0, -j), min(m, n - j)
                y = x[p:q] * g
                if L and m < len(x) or k in ("samba", "music_walk"):  # cut short: fade
                    f = np.clip(np.minimum(np.arange(p, q) / (0.3 * SR), (m - np.arange(p, q)) / (1.2 * SR)), 0, 1)
                    y = y * f[:, None].astype(np.float32)
                w = fx if k in ("kick", "net", "slide", "post", "post_wood", "slow_boom", "whoosh", "whoosh_low", "whistle_short", "whistle_long") else bed if k.startswith(CROWD) else mus
                w[max(0, j) : j + q] += y * np.array([1 - max(0, pan), 1 + min(0, pan)], np.float32)
            for s, v in V:
                j = int((s - t0) * SR)
                if j < n and j + len(v) > 0:
                    p, q = max(0, -j), min(len(v), n - j)
                    vo[max(0, j) : j + q] += v[p:q]
                u0, u1 = max(0, j + SR - int(0.05 * SR)), min(len(duck), j + SR + len(v) + int(0.1 * SR))
                if u0 < u1:
                    duck[u0:u1] = 1
            c = np.cumsum(np.insert(duck, 0, 0.0), dtype=np.float64)
            w = int(0.16 * SR)
            du = ((c[SR + w : SR + w + n] - c[SR - w : SR - w + n]) / (2 * w)).astype(np.float32)
            # under the voice the stands step back a little, and as far as it takes to stay 9 dB below it
            bed *= 1.5
            mus *= 1.5
            k = SR // 20
            e = np.sqrt(np.add.reduceat(((bed + mus) ** 2).mean(1), np.arange(0, n, k)) / k + 1e-9)
            e = np.convolve(np.pad(e, 4, "edge"), np.ones(9) / 9, "valid")
            e = np.interp(np.arange(n), np.arange(len(e)) * k + k / 2, e)
            most = 1.3 * 0.16 * 10 ** (-9 / 20)
            g = np.minimum(1 - 0.42 * du, 1 - du + du * np.minimum(1, most / e)).astype(np.float32)
            bg = (bed * STANDS + mus) * g[:, None] + fx * 0.85 * (1 - 0.25 * du)[:, None]
            o = bg + 1.3 * vo[:, None]
            f = np.clip(np.minimum((t - a) / 0.08, (b - t) / 0.8), 0, 1).astype(np.float32)
            h.write(np.tanh(o * 1.05) * f[:, None])
            on = du > 0.95
            if on.sum() > SR and np.abs(vo[on]).max() > 0.05:
                stat.append(20 * np.log10(np.sqrt((1.3 * vo[on]) ** 2).mean() / np.sqrt((bg[on] ** 2).mean(1)).mean()))
    m = lambda f: float([q for q in subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", f, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr.splitlines() if " I:" in q][-1].split()[1])
    gain, I = LUFS - m(raw), None
    for _ in range(3):  # the limiter takes a little back: ask again
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", raw, "-af", f"volume={gain}dB,alimiter=limit={PEAK}:level=false:attack=4:release=80", "-ar", str(SR), "-c:a", "pcm_s16le", f"{out}/sound.wav"], check=True)
        I = m(f"{out}/sound.wav")
        if abs(I - LUFS) < 0.3:
            break
        gain += LUFS - I
    os.remove(raw)
    q = dict(seconds=round(b - a, 1), sounds=len(E), voices=len(V), lufs=I, voice_over_stands_db=round(float(np.min(stat)), 1) if stat else None, median_db=round(float(np.median(stat)), 1) if stat else None)
    if not quiet:
        print(json.dumps(q))
    return q


if __name__ == "__main__":
    y, out = int(sys.argv[1]), sys.argv[2]
    os.makedirs(out, exist_ok=True)
    mix(y, out, *(float(v) for v in sys.argv[3:5]))
