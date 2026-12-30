"""Play whole matches without drawing and measure them.  python3 qa/match_check.py [years] [-v]
Every limit is something a viewer would notice: a ball that jumps, a man who runs too fast, a goal by the wrong man, a line that does not fit."""
import json, os, sys
from multiprocessing import get_context
import numpy as np

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, ROOT)
from engine import films


def whole(year):
    return measure(year, True)


def picture(r):
    "the film of the match: cuts without holes, the ball in the picture, the right score, every sound that belongs to a moment"
    from engine import export, mix, reel

    bad, y = [], r.y
    Q = r.cuts
    hole = [round(a["b"], 2) for a, b in zip(Q, Q[1:]) if abs(a["b"] - b["a"]) > 0.02]
    if hole or Q[0]["a"] > 0.02 or Q[-1]["b"] < r.len - 0.05:
        bad.append(("holes between the shots", hole))
    short = [(round(q["a"], 1), q["cam"]) for q in Q if q["b"] - q["a"] < 0.35]
    if short:
        bad.append(("shots too short to see", short))
    seen = out = 0
    for q in Q:
        for u in (0.15, 0.5, 0.85):
            f = r.frame(q["a"] + (q["b"] - q["a"]) * u)
            p, g, foc, _ = f["cam"]
            if p[2] < 0.3:
                bad.append(("camera in the ground", round(q["a"], 1), q["cam"]))
            if not np.isfinite([v for m in export.pack(f)["m"] for v in m]).all():
                bad.append(("a man without a body", round(q["a"], 1)))
            if q["cam"] in reel.LIVE:  # somebody must be in it
                d = np.subtract(g, p) / np.linalg.norm(np.subtract(g, p))
                x = np.cross(d, (0, 0, 1))
                x /= np.linalg.norm(x)
                V = np.array([(m["x"], m["y"], 1.2) for m in f["men"]]).reshape(-1, 3) - np.array(p)
                w = V @ d
                if not ((w > 0.6) & (np.abs(V @ x) * foc < 930 * w) & (np.abs(V @ np.cross(x, d)) * foc < 560 * w)).any():
                    bad.append(("nobody in the picture", round(q["a"] + (q["b"] - q["a"]) * u, 1), q["cam"]))
            if q["cam"] in ("wide", "high", "follow", "track", "box") and f["ball"] is not None and abs(f["ball"][0]) < 53.5 and not q.get("src") and not q.get("react"):
                d = np.subtract(g, p) / np.linalg.norm(np.subtract(g, p))
                x = np.cross(d, (0, 0, 1))
                x /= np.linalg.norm(x)
                v = np.subtract(f["ball"], p)
                w = v @ d
                seen += 1
                out += w < 0.3 or abs(v @ x) / max(w, 0.1) * foc > 960 or abs(v @ np.cross(x, d)) / max(w, 0.1) * foc > 540
    if seen and out / seen > 0.04:
        bad.append(("the ball is outside the picture", f"{out} of {seen}"))
    f = r.frame(r.len - 1)["o"].get("end")
    S = r.d["result_after_match"]["score"]
    if not f or [f[0], f[1]] != [S[c] for c in r.m.code]:
        bad.append(("final score", f and f[:2], S))
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
    from namegate import screen_hits, text_hits

    bad += [("the name of a voice or a presenter", *q) for q in text_hits(y)[0] + screen_hits(r)[0]]
    E, _ = mix.plan(r)
    near = lambda t, n, a=0.5: any(k == n and abs(s - t) < a for s, k, *_ in E)
    for e in r.d["events"]:
        if e["type"] == "goal" and (r.d.get("info") or {}).get("attendance") != 0 and not (near(e["t"], "crowd_roar") and near(e["t"], "crowd_goal_shout")):
            bad.append(("a goal without a roar", e["t"]))
        if e["type"] == "card" and not near(e["t"], "whistle_long", 8):
            bad.append(("a card without a whistle", e["t"]))
    return bad, dict(shots=len(Q), ball_seen=f"{1 - out / max(1, seen):.0%}", sounds=len(E))


def measure(year, film=False):
    from engine import director as D, reel

    R = reel.Reel(year) if film else None
    m = R.m if film else D.Match(year)
    bad = []
    cut = np.array(sorted(m.cuts))
    near = lambda t, a=0.07: len(cut) and np.abs(cut - t).min() < a
    T = np.arange(m.per[0]["start"] + 0.5, m.per[-1]["end"], 1 / 30)
    B = [m.ball(t) for t in T]
    fast = []
    for i in range(1, len(T)):
        a, b = B[i - 1], B[i]
        if a is None or b is None or near(T[i], 0.12):
            continue
        v = float(np.linalg.norm(b - a)) * 30
        if v > 46:
            fast.append((round(float(T[i]), 2), round(v)))
    J = [f for i, f in enumerate(fast) if not i or f[0] - fast[i - 1][0] > 0.2]
    if J:
        bad.append(("ball jumps", J))
    P = m.xy[:22]
    v = np.hypot(*(np.diff(P, axis=1) / D.DT).transpose(2, 0, 1))
    run = []
    for k, n in zip(*np.nonzero(v > 11.0)):
        t = n * D.DT
        if not near(t, 0.25) and m.per[0]["start"] < t < m.per[-1]["end"]:
            run.append((round(t, 1), int(k), round(float(v[k, n]), 1)))
    if run:
        bad.append(("runs too fast", run))
    # goals: in the net at the right second, last touched by the right man
    for e in m.d["events"]:
        if e["type"] == "goal":
            b = m.ball(e["t"] + 0.05)
            k = m.find(e["player"], e["t"])
            s = m.code.index(e["team"])
            if b is None or abs(b[0]) < 52.5 or abs(b[1]) > 4.4 or b[2] > 3.05 or b[0] * m.way(s * 11, next(i for i, p in enumerate(m.per) if e["t"] <= p["end"] + 3)) < 0:
                bad.append(("goal not in the net", e["t"], None if b is None else b.round(1).tolist()))
            q = [a for a in m.acts[k] if a.t0 < e["t"] < a.t0 + 3.2] if k is not None else []
            if not any(a.name in D.KICKS | {"slide_finish"} for a in q):
                bad.append(("scorer does not play the last ball", e["t"], e["player"]))
    # the man under the card is the man who is booked (coaches and men on the bench of the World Cup films are not on the pitch)
    for c in m.mark:
        if c["kind"] == "card" and c["e"].get("player") and m.find(c["e"]["player"], c["t"], c["e"].get("team")) not in (None, c["k"]):
            bad.append(("the card goes to the wrong man", c["t"], c["e"]["player"], m.person(c["k"], c["t"])[0]))
    # lines that name a man: he plays the ball while they are heard
    miss = [(c["line"], c["skill"]) for c in m.missed]
    n = sum(1 for l in m.d["lines"] if l["basis"] == "simulated" and l.get("player") and l.get("skill"))
    more = {}
    if film:
        b, more = picture(R)
        bad += b
    return year, bad, dict(cues=n, played=sum(1 for q in m.mark if q["kind"] == "skill"), missed=len(miss), cuts=len(m.cuts), acts=sum(map(len, m.acts)), **more)


def safe(y):
    "a script that can not be played is a BAD line, not a worker that dies while the others wait for it"
    try:
        return whole(y)
    except SystemExit as e:
        return y, [("cannot be played", str(e))], {}


if __name__ == "__main__":
    ys = [films.parse(a) for a in sys.argv[1:] if a[0].isdigit()] or [f["year"] for f in json.load(open(f"{ROOT}/data/finals.json"))]
    with get_context("fork").Pool(2) as p:
        for y, bad, info in p.imap(safe, ys):
            print(y, "OK  " if not bad else "BAD ", info)
            for b in bad:
                print("    ", b[0], str(b[1:])[: 2000 if "-v" in sys.argv else 260])
