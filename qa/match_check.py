"""Play whole matches without drawing and measure them.  python3 qa/match_check.py [years] [-v]
Every limit is something a viewer would notice: a ball that jumps, a man who runs too fast, a goal by the wrong man, a line that does not fit."""
import json, os, sys
from multiprocessing import get_context
import numpy as np

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, ROOT)


def measure(year):
    from engine import director as D, laws

    m = D.Match(year)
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
    for k, n in zip(*np.nonzero(v > 10.5)):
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
    # lines that name a man: he plays the ball while they are heard
    miss = [(c["line"], c["skill"]) for c in m.missed]
    n = sum(1 for l in m.d["lines"] if l["basis"] == "simulated" and l.get("player") and l.get("skill"))
    return year, bad, dict(cues=n, played=sum(1 for q in m.mark if q["kind"] == "skill"), missed=len(miss), cuts=len(m.cuts), acts=sum(map(len, m.acts)))


if __name__ == "__main__":
    ys = [int(a) for a in sys.argv[1:] if a.isdigit()] or [f["year"] for f in json.load(open(f"{ROOT}/data/finals.json"))]
    with get_context("fork").Pool(2) as p:
        for y, bad, info in p.imap(measure, ys):
            print(y, "OK  " if not bad else "BAD ", info)
            for b in bad:
                print("    ", b[0], str(b[1:])[: 2000 if "-v" in sys.argv else 260])
