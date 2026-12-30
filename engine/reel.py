"""The reel: which camera shows what, for every second of a video, and what stands in front of it.

    r = Reel(2014)
    r.shots              the list of cuts
    r.frame(v)           the picture at video second v as plain data: camera, people (joints in metres), ball, words on screen

The renderers only draw this data: web/stage.js (three.js, the fast one) and paint() below (cairo, the reference look).
"""
import math, re
import numpy as np

from . import director, laws, skills as sk
from .director import GX, load
from .skills import BASE, MOVES, S, ease, solve

pi = math.pi
TEAMS = ["A", "B", "KA", "KB", "R", "CA", "CB"]  # C = the coach, in a suit
FACES = ["focus", "calm", "smile", "joy", "fear", "sad", "cry", "angry", "pain", "shout"]
PROPS = [None, "yellow", "red", "flag", "notebook", "screen", "cup", "board"]
JOINTS = ["pel", "nk", "hd", "shL", "shR", "hpL", "hpR", "elL", "elR", "haL", "haR", "knL", "knR", "anL", "anR", "toL", "toR"]
SIT = dict(lean=0.12, hL=1.45, kL=1.5, hR=1.45, kR=1.5, aL=0.12, aR=0.12, sL=0.5, eL=0.9, sR=0.5, eR=0.9, bL=0.2, bR=0.2, z=0.46 * S)
lerp = lambda a, b, k: np.array(a, float) + (np.array(b, float) - np.array(a, float)) * k


def skel(x, y, h, pose, _D=sk.e.D):
    "stickball.skel() in plain arithmetic: the same joints, eight times faster. Order: JOINTS"
    g = pose.get
    d = _D
    v = lambda k: g(k, d.get(k, 0)) or 0.0
    sin, cos = math.sin, math.cos
    lean, hs, hx = v("lean"), v("hs"), v("hx")
    t = (sin(lean), hs * 0.3, cos(lean))
    nk = (t[0] * 0.56, t[1] * 0.56, t[2] * 0.56)
    q = (t[0] + hx, t[1], t[2])
    n = 0.29 / math.sqrt(q[0] ** 2 + q[1] ** 2 + q[2] ** 2)
    out = [(0.0, 0.0, 0.0), nk, (nk[0] + q[0] * n, nk[1] + q[1] * n, nk[2] + q[2] * n)]
    sh, hp, el, ha, kn, an, to = [], [], [], [], [], [], []

    def seg(o, a, b, sd, L):
        c = cos(b)
        return (o[0] + sin(a) * c * L, o[1] + sd * sin(b) * L, o[2] - cos(a) * c * L)

    for k, sd in (("L", 1), ("R", -1)):
        s0 = (nk[0] * 0.95, nk[1] * 0.95 + sd * 0.19, nk[2] * 0.95)
        h0 = (0.0, sd * 0.09, 0.0)
        sa, ea, ba, ha_, ka, aa = v("s" + k), v("e" + k), v("b" + k), v("h" + k), v("k" + k), v("a" + k)
        e0 = seg(s0, sa, ba, sd, 0.29)
        k0 = seg(h0, ha_, aa, sd, 0.46)
        a0 = seg(k0, ha_ - ka, aa * 0.5, sd, 0.46)
        sh.append(s0), hp.append(h0), el.append(e0), ha.append(seg(e0, sa + ea, ba * 0.6, sd, 0.28)), kn.append(k0), an.append(a0)
        to.append(seg(a0, ha_ - ka * 0.9 + pi / 2 - (g("pt" + k) or 0.0), 0.0, sd, 0.19))
    out += sh + hp + el + ha + kn + an + to
    a, b = v("pitch"), v("roll")
    ca, sa, cb, sb, ch, shh = cos(a), sin(a), cos(b), sin(b), cos(h), sin(h)
    # Rz @ Rx @ Ry
    m = (
        (ch * ca - shh * sb * sa, -shh * cb, ch * sa + shh * sb * ca),
        (shh * ca + ch * sb * sa, ch * cb, shh * sa - ch * sb * ca),
        (-cb * sa, sb, cb * ca),
    )
    R = [(S * (m[0][0] * p[0] + m[0][1] * p[1] + m[0][2] * p[2]), S * (m[1][0] * p[0] + m[1][1] * p[1] + m[1][2] * p[2]), S * (m[2][0] * p[0] + m[2][1] * p[1] + m[2][2] * p[2])) for p in out]
    z = g("z")
    if z is None:
        z = 0.06 - min(p[2] for p in R) + (g("hop") or 0)
    return [(p[0] + x, p[1] + y, p[2] + z) for p in R]


def pages(t, most=130):
    "a long caption in pieces that fit on two lines each: whole sentences together, a long sentence cut at a comma"
    out = []
    for q in re.findall(r"[^.!?]+[.!?]+[\"']?|[^.!?]+$", t):
        q = q.strip()
        while len(q) > most:
            w = q.split()
            k = min(range(1, len(w)), key=lambda i: abs(len(" ".join(w[:i])) - min(len(q) / 2, most)) - (40 if w[i - 1][-1] in ",;:" else 0))
            out.append(" ".join(w[:k]))
            q = " ".join(w[k:])
        if q:
            out.append(q)
    P = []
    for q in out:
        if P and len(P[-1]) + 1 + len(q) <= most:
            P[-1] += " " + q
        else:
            P.append(q)
    return P


def page(t, k):
    "the piece that is spoken when the share k of the line is over"
    P = pages(t) if len(t) > 150 else [t]
    n = sum(map(len, P))
    x = 0
    for q in P:
        x += len(q) / n
        if k < x:
            return q
    return P[-1]


class Reel:
    def __init__(s, year):
        s.m = m = director.Match(year)
        s.y, s.d, s.len = year, m.d, m.len
        s.st = load("stadiums")[str(year)]
        s.n = int(round(s.len * 30))
        s.win = next(i for i in (0, 1) if m.teams[i]["team"] == m.f.get("party", m.f.get("through", m.f["winner"])))  # after two legs the side that goes through celebrates
        s.kick, s.over_ = m.per[0]["start"], (m.d["events"][-1]["t"] + 3.2 if getattr(m, "pens", None) else m.per[-1]["end"])
        s.hair = {}
        s.track()
        s.plan()

    # ---------- the ball on film
    def track(s):
        from scipy.ndimage import gaussian_filter1d as G

        t0, t1 = int((s.kick - 1) * 30), int(min(s.len, s.over_ + 8) * 30)
        s.b0 = t0
        B = np.full((t1 - t0, 3), np.nan)
        for i in range(t1 - t0):
            b = s.m.ball((t0 + i) / 30)
            if b is not None:
                B[i] = b
        ok = ~np.isnan(B[:, 0])
        idx = np.where(ok, np.arange(len(B)), 0)
        np.maximum.accumulate(idx, out=idx)
        B = B[idx]
        B[np.isnan(B)] = 0
        s.bq = np.empty((len(B), 2))
        cuts = [0] + sorted({min(max(int(math.ceil(c * 30)) - t0, 0), len(B)) for c in s.m.cuts}) + [len(B)]
        for a, b in zip(cuts, cuts[1:]):  # the camera never looks across a cut
            if b > a:
                s.bq[a:b] = G(B[a:b, :2], 20, axis=0, mode="nearest")

    def eye(s, t):
        i = min(max(t * 30 - s.b0, 0), len(s.bq) - 1.001)
        j = int(i)
        return s.bq[j] + (s.bq[j + 1] - s.bq[j]) * (i - j)

    # ---------- people
    def look_id(s, name):
        return s.hair.setdefault(name, sum(map(ord, name)) * 7 % 4)

    def face(s, k, t, v):
        for a, b, f in reversed(s.m.emo[k]):
            if a <= t < b:
                return f
        return "focus" if v > 2.2 else "calm"

    def man(s, k, t):
        "slot k at play time t"
        m = s.m
        x, y, h, v, ph = m.where(k, t)
        name, num, cap = ("", 0, False) if k == 22 else m.person(k, t)
        team = 4 if k == 22 else (k // 11) + (2 if k % 11 == 0 else 0)
        emo = s.face(k, t, v)
        base = None
        look, prop = h, None

        def run():
            p = sk.e.run(ph, v)
            if v < 0.8:
                q, _ = solve({**BASE, "up": 0.87 + 0.008 * math.sin(t * 3 + k)})
                p = sk.mix(q, p, v / 0.8)
            return p

        if v < 1.2 and k != 22:  # standing men watch the ball
            b = m.near[min(int(t / 0.1), m.n - 1)]
            d = (math.atan2(b[1] - y, b[0] - x) - h + pi) % (2 * pi) - pi
            look = h + max(-1.2, min(1.2, d)) * (1 - v / 1.2)
        pose, A = None, None
        for a in m.acts[k]:
            if a.t0 <= t < a.t1:
                A = a
                break
            if a.t0 > t:
                break
        if A:
            r = A.at(t)
            w = ease(min(1, (t - A.t0) / 0.16, (A.t1 - t) / 0.18))
            turn = (r["h"] - h + pi) % (2 * pi) - pi
            pose = r["pose"] if w >= 1 else sk.mix(run(), r["pose"], w)
            x, y, look, h = r["x"], r["y"], h + turn * w + r["look"] - r["h"], h + turn * w
            prop = laws.PROP.get(A.name)
        else:
            pose = run()
            if k % 11 == 0 and k != 22 and v < 1.5 and abs(m.near[min(int(t / 0.1), m.n - 1)][0] - x) < 34:
                q = MOVES["gk_set"].at(t % 0.5, 0, 0, 0)["pose"]
                pose = sk.mix(q, pose, v / 1.5)
            if emo == "joy" and v > 2:  # running with the arms up
                w = 0.18 * math.sin(t * 10 + k)
                pose = {**pose, "sL": 2.7 + w, "eL": 0.25, "sR": 2.6 - w, "eR": 0.35, "bL": 0.45, "bR": 0.45}
        return dict(team=team, n=num or 0, hair=s.look_id(name) if name else 1, cap=cap, name=name, x=x, y=y, h=h, look=look, pose=pose, emo=emo, prop=prop)

    def figure(s, team, x, y, h, move=None, t=0.0, emo="calm", n=0, name="", cap=False, prop=None, pose=None, look=None):
        "somebody who is not part of the play"
        if pose is None:
            if move:
                m = MOVES[move]
                r = m.at(t % m.len if m.loop else min(max(t, 0), m.len), 0, 0, h)
                pose, x, y, look = r["pose"], x + r["x"], y + r["y"], r["look"]
                h = r["h"]
            else:
                pose = solve({**BASE, "up": 0.87 + 0.006 * math.sin(t * 2.6 + x), "lean": 0.08})[0]
        return dict(team=team, n=n or 0, hair=s.look_id(name) if name else 1, cap=cap, name=name, x=x, y=y, h=h, look=h if look is None else look, pose=pose, emo=emo, prop=prop)

    def everyone(s, t):
        m = s.m
        L = [s.man(k, t) for k in range(23) if not (k in m.gone and t > m.gone[k] + 9)]
        for i, y in ((0, -35.2), (1, 35.2)):  # the assistants on their lines
            q = s.eye(t)
            x = max(2.0, min(50.0, abs(q[0]) + 4)) * (1 if i else -1) * (1 if True else 0)
            if (q[0] > 0) != (x > 0):
                x = math.copysign(8.0, x)
            fl = next((a for a in s.flags if a["t"] <= t < a["t"] + 2.2 and (a["x"] > 0) == (x > 0)), None)
            if fl:
                o = laws.official("flag_offside", t - fl["t"], x, y, pi / 2 if y < 0 else -pi / 2)
                L.append(dict(team=4, n=0, hair=1, cap=False, name="", x=o["x"], y=o["y"], h=o["h"], look=o["look"], pose=o["pose"], emo="calm", prop="flag"))
            else:
                L.append({**s.figure(4, x, y, pi / 2 if y < 0 else -pi / 2, t=t), "prop": "flag"})
        return L

    # ---------- the list of cuts
    def with_ball(s, k, t, r=8.0):
        "from when to when the ball is near slot k around t, at most 0.9 s before and 2.3 s after"
        near = lambda x: (b := s.m.ball(x)) is not None and math.hypot(b[0] - (p := s.m.where(k, x))[0], b[1] - p[1]) < r
        a = b = t
        while a > t - 0.9 and near(a - 0.1):
            a -= 0.1
        while b < t + 2.3 and near(b + 0.1):
            b += 0.1
        return a, b

    def plan(s):
        m = s.m
        s.shots = []
        s.flags = [dict(t=q["t"] + 0.3, x=m.where(q["k"], q["t"])[0]) for q in m.mark if q["kind"] == "flag"]
        T = np.full(s.n, -1, int)  # which shot owns each frame
        P = []  # wanted shots: (importance, from, to, dict)
        want = lambda imp, a, b, **k: P.append((imp, a, b, k))
        lines = s.d["lines"]
        fr = lambda t: int(round(t * 30))
        # inside the periods
        for p in m.per:
            want(0, p["start"] - 0.1, p["end"] + 0.1, cam="wide")
        last_close = 0
        for q in sorted(m.mark, key=lambda q: q["t"]):
            t, k, kind = q["t"], q["k"], q["kind"]
            if kind == "skill" and t - last_close > 7.5:
                a, b = s.with_ball(k, t)  # close to him only as long as the ball is there too
                if b - a > 1.5:
                    want(2, a, b, cam="track", k=k)
                    last_close = t
            elif kind == "shot":
                a, sh = q["from_"], q["shot"]
                w = 1 if m.ball(t)[0] > 0 else -1
                if q.get("kick"):  # a penalty and the rebound in one picture
                    sh = q["kick"] + 0.5
                    a = sh - 1.2
                if sh - a > 2.2:
                    want(4, a - 0.3, sh - 1.15, cam="follow")
                goal = q["out"] == "goal"
                want(5, max(a - 0.2, sh - 1.15), t + (1.5 if goal else 1.35), cam="box", w=w)
                if not goal:
                    want(5, t + 1.35, t + 3.4, cam="track", k=k, react=1)
                if q["out"] == "post" or q["type"] == "disallowed":
                    want(4, t + 3.6, t + 6.4, cam="net", w=w, src=(max(a, sh - 0.55), 0.42), label="REPLAY")
                last_close = t + 3
            elif kind == "goal":
                a, sh, end = q["from_"], q["shot"], q["free"]
                w = 1 if m.ball(t)[0] > 0 else -1
                want(6, t + 1.5, min(t + 6.0, end), cam="party", k=k, w=w)
                room = end + 0.6 - 2.6 - (t + 6.0)
                if room > 2.2:
                    A, B = max(a, sh - 1.0), t + 0.45
                    if room > 5.2:
                        want(6, t + 6.0, t + 6.0 + room / 2, cam="replay_side", k=k, w=w, src=(max(a, sh - room * 0.21), 0.42), label="REPLAY")
                        want(6, t + 6.0 + room / 2, t + 6.0 + room, cam="net", w=w, src=(max(a, sh - 0.7), 0.42), label="REPLAY")
                    else:
                        want(6, t + 6.0, t + 6.0 + room, cam="net", w=w, src=(A, max(0.3, (B - A) / room)), label="REPLAY")
                last_close = end
            elif kind == "card":
                a = q["from_"]
                want(5, a, min(a + 2.5, t - 0.6), cam="duel", k=k)
                want(6, t - 0.6, t + 2.8, cam="ref", k=k)
                last_close = t + 3
            elif kind == "screen":
                want(5, q["from_"], q["until"], cam="ref", k=k)
                last_close = q["until"]
            elif kind in ("foul", "injury", "collision", "appeal") and q.get("until"):
                want(5, q["from_"], q["from_"] + 2.6, cam="duel", k=k)
                want(5, q["from_"] + 2.6, q["until"], cam="ref", k=k)
                last_close = q["until"]
            elif kind in ("foul", "injury", "collision", "appeal"):
                want(5, q["from_"], q["from_"] + 2.4, cam="duel", k=k)
                want(5, q["from_"] + 2.4, t + 3.0, cam="ref", k=k)
                last_close = t + 3
            elif kind in ("penalty", "corner", "free kick"):
                e = q["end"]
                if q.get("gk") is not None and e - t > 7.5:  # the man, the goalkeeper, then the kick
                    want(4, t, t + 2.8, cam="face", k=k)
                    want(4, t + 2.8, t + 5.2, cam="face", k=q["gk"], front=1)
                    want(4, t + 5.2, e - 0.9, cam="behind", k=k)
                elif e - t > 5:
                    want(4, t, t + 2.6, cam="face", k=k)
                    want(4, t + 2.6, e - 0.9, cam="behind" if kind != "corner" else "crowdbox", k=k)
                else:
                    want(4, t, e - 0.9, cam="behind" if kind != "corner" else "crowdbox", k=k)
                last_close = e
            elif kind == "flag":
                want(5, t + 1.5, t + 3.4, cam="flag", k=k)
        for e in s.d["events"]:
            if e["type"] == "substitution":
                want(3, e["t"] + 0.2, e["t"] + 1.4 + 2.6 * len(e["changes"]), cam="bench", e=e, own=m.code.index(e["team"]))
        for l in lines:
            if l["basis"] != "simulated" and s.kick < l["start"] < s.over_:
                if l.get("law"):
                    want(3, l["start"], min(l["end"], l["start"] + 5.0), cam="card", png=f"law_{l['law']}")
                elif (s.st.get("word") or s.st["name"].split()[0]) in l["text"] or re.search(r"\b(crowd|supporters|noise|flags|horns|stand|terraces|roof)\b", l["text"]):
                    want(1, l["start"], min(l["end"], l["start"] + 4.0), cam="crowd")
                elif any(re.search(rf"\b{re.escape(t['coach'].split(' (')[0].split()[-1])}\b", l["text"]) for t in m.teams):
                    i = next(i for i, t in enumerate(m.teams) if re.search(rf"\b{re.escape(t['coach'].split(' (')[0].split()[-1])}\b", l["text"]))
                    want(1, l["start"], min(l["end"], l["start"] + 4.0), cam="coach", own=i)
        s.outside(want, lines)
        for q in getattr(m, "pens", []) or []:
            pass
        for q in m.mark:
            if q["kind"] == "pen":
                a, t = q["from_"], q["t"]
                if q["tc"] - a > 4.2:
                    want(6, a, q["tc"] - 2.6, cam="face", k=q["k"])
                    want(6, q["tc"] - 2.6, t + 1.0, cam="behind", k=q["k"])
                else:
                    want(6, a, t + 1.0, cam="behind", k=q["k"])
                want(6, t + 1.0, t + 3.05, cam="track", k=q["k"], react=1)
        for i, (imp, a, b, k) in enumerate(sorted(P, key=lambda q: q[0])):
            a, b = max(0, fr(a)), min(s.n, fr(b))
            if b - a >= 20:
                s.shots.append(dict(k))
                T[a:b] = len(s.shots) - 1
        # hard cuts of the play, then runs of the same shot
        hard = {fr(c + 0.049) for c in m.cuts}
        runs, a = [], 0
        for i in range(1, s.n + 1):
            if i == s.n or T[i] != T[i - 1] or (i in hard and not s.shots[T[i]].get("src") and s.shots[T[i]]["cam"] in LIVE):
                runs.append([a, i, T[a]])
                a = i
        # slivers join a neighbour, on the side where the play itself does not cut
        R = [r for r in runs]
        i = 0
        while i < len(R):
            a, b, k = R[i]
            wide = k >= 0 and s.shots[k]["cam"] == "wide"
            if b - a < (45 if wide else 20) and len(R) > 1:
                nxt = i + 1 < len(R) and b not in hard and not s.shots[R[i + 1][2]].get("src")
                prv = i > 0 and a not in hard and not s.shots[R[i - 1][2]].get("src")
                if prv:
                    R[i - 1][1] = b
                    R.pop(i)
                    continue
                if nxt:
                    R[i + 1][0] = a
                    R.pop(i)
                    continue
            i += 1
        i = 0
        while i < len(R):  # nothing shorter than a blink, whatever the play does
            if R[i][1] - R[i][0] < 12 and len(R) > 1:
                j = i + 1 if i + 1 < len(R) and (i == 0 or s.shots[R[i - 1][2]]["cam"] in LIVE) else i - 1
                R[j] = [min(R[i][0], R[j][0]), max(R[i][1], R[j][1]), R[j][2]]
                R.pop(i)
            else:
                i += 1
        keep = []
        for a, b, k in R:  # a long wide shot is broken by a closer one
            n = b - a
            if k >= 0 and s.shots[k]["cam"] == "wide" and n > 13 * 30:
                x, near = a, False
                while b - x > 0:
                    m_ = b if b - x < (12 if not near else 8.5) * 30 else x + (8 if not near else 5) * 30
                    keep.append([x, m_, k if not near else -2])
                    x, near = m_, not near
            else:
                keep.append([a, b, k])
        s.cuts = []
        for a, b, i in keep:
            q = dict(s.shots[i]) if i >= 0 else dict(cam="follow" if i == -2 else "crowd")
            q.update(a=a / 30, b=b / 30, i=i)
            s.cuts.append(q)
        # two wide shots with a hard cut between them would jump: the second one looks from somewhere else
        for p, q in zip(s.cuts, s.cuts[1:]):
            if q["cam"] == "wide" and p["cam"] in ("wide", "high"):
                q["cam"] = "high" if p["cam"] == "wide" else "wide"
        s.starts = [q["a"] for q in s.cuts]

    def outside(s, want, L):
        "before kick-off, between the periods and after the end"
        m = s.m
        pre = [l for l in L if l["start"] < s.kick - 0.2]
        meet = next((i for i, l in enumerate(pre) if l.get("shot") == "meet" or "meet the teams" in l["text"]), len(pre))  # films of films/*.txt say with "shot" what a line is about
        want(0, 0, s.kick, cam="walk")
        for i, l in enumerate(pre):
            a = l["start"] - 0.15 if i else 0
            b = pre[i + 1]["start"] - 0.15 if i + 1 < len(pre) else s.kick - 0.1
            t = l["text"]
            who = [k for _, k in sorted((x.start(), k) for k in range(22) for x in [re.search(rf"\b{re.escape(m.person(k, 0)[0])}\b", t)] if x)]
            if i < meet:
                if l.get("shot") == "ground" or t.startswith("Welcome") or t in s.st["say"][:1]:
                    want(2, a, b, cam="card", png="ground", zoom=0.05)
                elif i % 3 == 2:
                    want(1, a, b, cam="crowd")
                else:
                    want(1, a, b, cam="walk", part=i)
            elif l.get("shot") == "coach" or re.search(r"\bcoach(ed)?\b", t):
                want(2, a, b, cam="coach_face", own=l["own"] if "own" in l else next((j for j, q in enumerate(m.teams) if q["team"] in t), 0))
            elif who and re.match(r"In |Up |Ahead|And ", t):
                want(2, a, b, cam="row", who=who)
            elif l.get("shot") == "teams" or " are in " in t or "four " in t and "So that" in t or "So that is" in t:
                want(2, a, b, cam="card", png="teams")
            elif t.startswith("The referee"):
                want(2, a, b, cam="toss")
            elif i == len(pre) - 1:
                want(2, a, b, cam="ready")
        P = m.per + ([dict(start=s.d["events"][-1]["t"], end=s.over_)] if getattr(m, "pens", None) else [])
        for p, q in zip(m.per, m.per[1:]):
            c = (p["end"] + q["start"]) / 2
            want(1, p["end"], q["start"] + 0.2, cam="crowd")
            want(2, p["end"], min(p["end"] + 3.6, q["start"] - 0.6), cam="rest", at=p["end"] - 0.3)
        # after the last whistle
        t0 = s.over_
        post = [l for l in L if l["start"] >= t0 - 0.3]
        want(1, t0, s.len, cam="cup")
        want(2, t0, t0 + 3.2, cam="winners")
        want(2, t0 + 3.2, t0 + 6.4, cam="losers")
        if len(post) > 2:
            want(2, post[-2]["start"], s.len, cam="end")
        if getattr(m, "pens", None):
            want(1, m.per[-1]["end"], m.mark[-1]["t"], cam="rest", at=m.per[-1]["end"] - 0.3)

    # ---------- cameras: position, the point it looks at, focal length, blur of the background
    def camera(s, q, v, t):
        a, b = q["a"], q["b"]
        u = min(1, max(0, (v - a) / max(0.1, b - a)))
        e = ease(u)
        c = q["cam"]
        m = s.m
        spot = lambda k, w=0.35: np.mean([m.where(k, t + d)[:2] for d in np.linspace(-w, w, 7)], 0) if all(abs(t + d - x) > 0.06 for d in (-w, w) for x in ()) else np.array(m.where(k, t)[:2])

        def steady(k):
            "his place, smoothed inside this shot only"
            lo, hi = (a, b) if not q.get("src") else (t - 9, t + 9)
            near = [x for x in m.cuts if lo - 0.5 < x < hi + 0.5]
            A = max([lo if not q.get("src") else t - 1] + [x + 0.12 for x in near if x <= t + 0.05])
            B = min([hi if not q.get("src") else t + 1] + [x - 0.12 for x in near if x > t + 0.05])
            return np.mean([m.where(k, min(max(t + d, A), max(A, B)))[:2] for d in np.linspace(-0.45, 0.45, 9)], 0)

        if c in ("wide", "high", "ready"):
            p = s.eye(t)
            x, y = float(np.clip(p[0], -42, 42)), float(p[1])
            if c == "high":
                return (x * 0.7, -50, 27), (x * 0.96, y * 0.55 + 1, 0), 2050, 0
            return (x * 0.55, -62, 17), (x * 0.95, y * 0.5 + 1.5, 0), 2500, 0
        if c == "follow":
            p = s.eye(t)
            x = float(np.clip(p[0], -44, 44))
            # near our own touchline: from outside the pitch, higher and looking inwards, or there is only grass to see
            n = ease(float(np.clip((-9.0 - p[1]) / 12, 0, 1)))
            return (x * 0.86, p[1] - 27, 9.5 + 5.5 * n), (x * (1 - 0.06 * n), p[1] + 1 + 8 * n, 0.8), 1750 + 150 * n, 0
        if c in ("track", "face"):
            p = steady(q["k"])
            gap = 8.8 if c == "track" else 5.6
            if q.get("front"):  # a goalkeeper on his line: from the pitch, or the post hides him
                w = 1 if p[0] > 0 else -1
                return (p[0] - w * 6.2, p[1] - 2.2 + 0.6 * u, 1.75), (p[0], p[1] + 0.2, 1.55), 1500, 2.2
            if c == "face" and p[1] - gap < -37.6:  # by the near touchline: from inside the pitch
                w = -1 if p[0] > 0 else 1
                return (p[0] + w * 3.6, p[1] + gap, 1.75), (p[0], p[1], 1.7), 1350, 2.2
            y = max(-37.6, p[1] - gap)
            f = (1330 if c == "track" else 1500) * max(0.45, (p[1] - y) / gap)
            sx = 0.4 + 1.2 * u
            lead = 0.0 if c == "face" or q.get("react") else float(np.clip(0.42 * (s.eye(t)[0] - p[0]), -2.6, 2.6))  # room on the side of the ball
            return (p[0] + sx + 0.6 * lead, y, 1.75), (p[0] + 0.5 + lead, p[1] + 2, 1.35 if c == "track" else 1.75), f, 2.2
        if c == "box":
            w = q["w"]
            k = ease((t - (b - 2.6)) / 1.6)
            y0 = s.eye(a + 0.1 if not q.get("src") else t)[1]
            far = 1.0 if abs(y0) > 13 else 0.0
            p = lerp((40.6 - 3 * far, -12.4 - 7 * far, 1.5 + 2.2 * far), (42.0, -11.4 - 4 * far, 1.5 + 1.4 * far), e)
            x0 = float(np.clip(s.eye(t)[0] * w + 2.5, 36.5, 45.4)) if not far else 45.4  # with the ball first, then on to the goal
            g = lerp((x0, 0.1 - 1.5 * far, 1.9), (49.0, 0.8, 1.6), k)
            return (p[0] * w, p[1], p[2]), (g[0] * w, g[1], g[2]), 1120, 1.8
        if c == "crowdbox":
            w = 1 if m.where(q["k"], t)[0] > 0 else -1
            return (33 * w, -24 + 2 * u, 7.5), (45.5 * w, 0.5, 0.8), 1500, 0
        if c == "party":
            p = steady(q["k"])
            y = min(p[1] - 9.4, 20)
            return (p[0] - 1.2 * q["w"] + 1.4 * u * q["w"], y, 1.45), (p[0] + 0.2, p[1] + 1, 2.0), 1180 + 90 * u, 1.6
        if c == "net":
            w = q["w"]
            y = float(np.clip(s.eye(t)[1], -6, 6))
            return (56.8 * w, -3.3 + u, 1.8), (47.9 * w, lerp([y * 0.45], [0.4], e)[0], 1.35), 1100, 2.2
        if c == "replay_side":
            p = steady(q["k"])
            side = -1
            y = p[1] + side * 7.6
            return (p[0] + (3.4 - 1.6 * u) * q["w"], max(-37.6, y), 1.95), (p[0] + 0.7 * q["w"], p[1] + 0.6, 1.25), 1180, 2.4
        if c == "duel":
            p = steady(q["k"])
            return (p[0] + 1.5 - 2 * u, max(-37.6, p[1] - 9.6), 1.9), (p[0], p[1] + 1, 1.05), 1330, 2.0
        if c == "ref":
            r, p = steady(22), steady(q["k"])
            g = r * 0.62 + p * 0.38 if np.hypot(*(p - r)) < 6 else r
            return (g[0] + 0.8 - 1.0 * u, max(-37.6, g[1] - 7.0), 1.95), (g[0], g[1] + 1, 1.6), 1380, 2.4
        if c == "behind":
            x, y = m.where(q["k"], t)[:2]
            bl = m.ball(t)
            b0 = s.eye(b - 0.6) if bl is None else bl
            w = 1 if (b0[0] if bl is None else m.where(q["k"], a)[0]) > 0 else -1
            gx, gy = GX * w, 0.0
            o = np.array([m.where(q["k"], a + 0.2)[0], m.where(q["k"], a + 0.2)[1]])
            d = np.array([gx, gy]) - o
            d /= np.hypot(*d)
            o = np.array([gx, gy]) - d * max(17.0, np.hypot(*(np.array([gx, gy]) - o)) + 4.0)
            sd = np.array([-d[1], d[0]]) * (1.6 if d[1] > 0 else -1.6)
            return (o[0] + sd[0], o[1] + sd[1], 2.6 - 0.3 * u), (gx, gy, 1.2), 1500, 0
        if c == "flag":
            f = next((f for f in s.flags if abs(f["t"] - q["a"]) < 4), None)
            x = next((n["x"] for n in s.everyone(t) if n["prop"] == "flag" and f and (n["x"] > 0) == (f["x"] > 0)), 0)
            yy = 35.2 if x > 0 else -35.2
            return ((x - 2.4, 27.5, 1.9), (x, 35.2, 1.75), 1450, 2.2) if yy > 0 else ((x - 2.4, -27.5, 1.9), (x, -35.2, 1.75), 1450, 2.2)
        if c == "crowd":
            x = -14 + 30 * ((q["a"] * 0.37) % 1)
            return (x + 3 * u, 14, 5.5), (x + 6 + 3 * u, 62, 13 + 1.2 * u), 1500, 0
        if c in ("coach", "bench"):
            x = -6.5 if q["own"] == 0 else 6.5
            g = 27.2
            return (x + 0.9 - 1.2 * u, g, 1.75), (x + 0.2, 35.6, 1.5), 1230 if c == "bench" else 1420, 2.2
        if c == "coach_face":
            return (0.8 - 0.8 * u, -6.4, 1.75), (0, 0, 1.55), 1250, 2.0
        if c == "row":
            n = len(q["who"])
            return (0.9 - 1.8 * u, -7.4 - max(0, n - 4) * 1.5, 1.7), (0, 0, 1.25), 1180, 2.0
        if c == "toss":
            return (1.6 - 1.6 * u, -7.8, 1.9), (0, 0, 1.45), 1260, 2.0
        if c == "walk":
            x = -9 + 18 * u if q.get("part", 0) % 2 == 0 else 9 - 18 * u
            return (x, -11.5, 2.2 + 0.6 * u), (x * 0.86, 0, 1.45), 1180, 1.4
        if c == "rest":
            return (-4 + 5 * u, -40, 13), (2, 2, 0), 1500, 0
        if c == "winners":
            return (-3 + 2.4 * u, -10.5, 1.5), (0, 1.5, 1.7), 1120, 1.8
        if c == "losers":
            return (24.5 - 1.6 * u, -9.5, 1.5), (22, 1.5, 1.1), 1180, 1.8
        if c in ("cup", "end"):
            return (3.5 - 5 * u, -13.0 + 1.5 * u, 2.3), (0, 1.0, 2.5 if c == "cup" else 3.9), 1230, 1.5
        return (0, -62, 17), (0, 0, 0), 2300, 0

    # ---------- who stands in front of the camera
    def cast(s, q, v, t):
        c = q["cam"]
        m = s.m
        u = v - q["a"]
        if c == "card":
            return [], None
        if c == "crowd":
            return [], None
        if c in ("bench", "coach"):
            return s.bench(q, u), None
        if c == "coach_face":
            i = q["own"]
            name = m.teams[i]["coach"].split(" (")[0].split(" / ")[0]
            return [s.figure(5 + i, 0, 0, -pi / 2 + 0.12, "arms_folded", min(1.2, u), n=0, name=name)], None
        if c == "row":
            n = len(q["who"])
            out = []
            for j, k in enumerate(q["who"]):
                name, num, cap = m.person(k, 0)
                x = (j - (n - 1) / 2) * 1.95
                mv = [None, "arms_folded", None, "hands_on_hips", None][(k * 3 + j) % 5]
                out.append(s.figure((k // 11) + (2 if k % 11 == 0 else 0), x, 0.25 * (j % 2), -pi / 2 - x * 0.05, mv, min(1.1, 0.4 + u) if mv else v, n=num, name=name, cap=cap, emo="smile" if (k + j) % 3 == 0 else "calm"))
            return out, None
        if c == "toss":
            caps = [next((k for k in range(i * 11, i * 11 + 11) if m.person(k, 0)[2]), i * 11 + 10) for i in (0, 1)]
            L = [s.figure(4, 0, 0.9, -pi / 2, "coin_toss", u - 1.6)]
            for i, k in enumerate(caps):
                name, num, cap = m.person(k, 0)
                L.append(s.figure(k // 11 + (2 if k % 11 == 0 else 0), -0.75 if i == 0 else 0.75, 0, 0.0 if i == 0 else pi, "handshake", u - 0.1, n=num, name=name, cap=cap, emo="calm"))
            return L, None
        if c == "walk":
            L = []
            for k in range(22):
                name, num, cap = m.person(k, 0)
                i, j = divmod(k, 11)
                x = (-1.6 - 1.25 * j) if i == 0 else (1.6 + 1.25 * j)
                L.append(s.figure(i + (2 if j == 0 else 0), x, 0, -pi / 2, None, v + k, n=num, name=name, cap=cap))
            return L + [s.figure(4, 0, 0, -pi / 2, None, v)], None
        if c in ("winners", "losers", "cup", "end"):
            return s.after(q, u, v), None
        L = s.everyone(t)
        return L, s.m.ball(t)

    def bench(s, q, u):
        "the touchline: coach, the board, the two players of a change, the men on the bench"
        m, i = s.m, q["own"]
        x0 = -6.5 if i == 0 else 6.5
        t = q["a"]
        L = []
        sat = [p for p in m.teams[i]["subs"]][:3]
        for j in range(4):
            p = sat[j] if j < len(sat) else None
            L.append(s.figure(i, x0 - 2.6 + j * 1.15, 37.4, -pi / 2, pose=SIT, n=p["number"] if p else 0, name=p["name"] if p else f"sub{j}", emo="calm"))
        name = m.teams[i]["coach"].split(" (")[0].split(" / ")[0]
        if q["cam"] == "coach":
            L.append(s.figure(5 + i, x0 + 0.2, 34.6, -pi / 2 + 0.1, "coach_shout" if int(t) % 2 else "arms_folded", u, name=name, emo="shout" if int(t) % 2 else "calm"))
            return L
        L.append(s.figure(5 + i, x0 + 3.2, 35.4, -pi / 2 - 0.5, "arms_folded", min(1.0, u), name=name))
        C = q["e"]["changes"]
        j = min(len(C) - 1, int(max(0, u - 0.2) / 2.6))
        c = C[j]
        w = max(0, u - 2.6 * j)
        off = next((k for k in range(i * 11, i * 11 + 11) if any(p[1] == c["off"] for p in m.who[k])), i * 11 + 9)
        g = 2 if off % 11 == 0 else 0
        if s.y >= 1970:  # the numbers go up
            L.append({**s.figure(4, x0 + 0.2, 34.9, -pi / 2, "hold_board", min(1.2, w + 0.35)), "prop": "board"})
        L.append(s.figure(i + g, x0 - 1.7 - 0.15 * min(w, 1), 34.0, -0.1, "handshake", w - 0.4, n=c.get("off_number"), name=c["off"], emo="sad"))
        L.append(s.figure(i + g, x0 - 0.35 - 0.0 * w, 34.0, pi + 0.1, "handshake", w - 0.4, n=c.get("on_number"), name=c["on"], emo="calm"))
        return L

    def after(s, q, u, v):
        "the last whistle: joy, grief, and the cup"
        m, c = s.m, q["cam"]
        end = s.over_
        up = [k for k in m.up(end)]
        W = [k for k in up if k // 11 == s.win]
        O = [k for k in up if k // 11 != s.win]
        who = lambda k: m.person(k, end)
        tm = lambda k: k // 11 + (2 if k % 11 == 0 else 0)
        L = []
        if c == "winners":
            for j, k in enumerate(W[:9]):
                n, num, cap = who(k)
                a = j * 0.7 + 0.35
                r = 1.5 + 0.45 * (j % 3)
                mv = ["jump_punch", "fist_pump", "arms_wide", "hug", "jump_punch"][j % 5]
                L.append(s.figure(tm(k), math.cos(a) * r * 1.5, math.sin(a) * r * 0.8 + 1, -pi / 2 + 0.5 * math.cos(a), mv, (u + 0.13 * j) % (MOVES[mv].len + 0.15), n=num, name=n, cap=cap, emo="joy"))
        elif c == "losers":
            for j, k in enumerate(O[:5]):
                n, num, cap = who(k)
                mv = ["sink_to_knees", "cry", "hands_on_head", "sink_to_knees", "hands_on_hips"][j]
                L.append(s.figure(tm(k), 22 + (j - 2) * 2.3, 0.8 * (j % 2) + 0.2, -pi / 2 + 0.3 * (2 - j) * 0.4, mv, min(2.4, u + 0.5), n=num, name=n, cap=cap, emo="cry" if j % 2 else "sad"))
        else:  # the captain lifts the cup on a low stage
            cap = next((k for k in W if who(k)[2]), W[1])
            rest = [k for k in W if k != cap]
            t = v - end
            n, num, _ = who(cap)
            p = s.figure(tm(cap), 0, 0, -pi / 2, "lift_cup", 0.5 + (t % 2.6) if t % 5.2 < 2.6 else 0.85 + 0.45 * (0.5 + 0.5 * math.sin(t * 3)), n=num, name=n, cap=True, emo="joy")
            if m.f.get("cup", True):
                p["prop"] = "cup"
            else:  # no trophy tonight: he celebrates with the others
                p = s.figure(tm(cap), 0, 0, -pi / 2, "arms_wide", t % (MOVES["arms_wide"].len + 0.2), n=num, name=n, cap=True, emo="joy")
            L.append(p)
            for j, k in enumerate(rest[:10]):
                n, num, _ = who(k)
                x = (j // 2 + 1) * 1.25 * (1 if j % 2 else -1)
                mv = ["jump_punch", "fist_pump", "clap", "arms_wide", "jump_punch"][(j * 2 + 1) % 5]
                M = MOVES[mv]
                L.append(s.figure(tm(k), x, 0.35 + 0.5 * (j % 3), -pi / 2 - x * 0.05, mv, (t + 0.29 * j) % (M.len + (0.2 if not M.loop else 0)), n=num, name=n, emo="joy" if j % 3 else "shout"))
        return L

    # ---------- words on the picture
    def clock(s, t):
        for p in s.m.per:
            if p["start"] - 0.5 <= t <= p["end"] + 0.5:
                x, left = p["clock_from"] * 60, max(0, t - p["start"])
                for a, b, r in sorted(p.get("warp", [])):  # minutes that last longer than ten seconds of film
                    d = max(0, a * 60 - x) / 6
                    u = min(left, d)
                    x, left = x + u * 6, left - u
                    u = min(left, (b * 60 - x) * r / 60)
                    x, left = x + u * 60 / r, left - u
                x += left * 6
                return f"{int(x // 60):02d}:{int(x % 60):02d}"
        p = [p for p in s.m.per if p["end"] < t]
        return f"{p[-1]['clock_to'] if p else 0:02d}:00"

    def score(s, t):
        a = b = 0
        for e in s.d["events"]:
            if e["type"] == "goal" and e["t"] + 0.45 <= t:
                a, b = (e["score"][c] for c in s.m.code)
        return a, b

    def words(s, q, v):
        c = q["cam"]
        m = s.m
        o = dict(cap=next((page(l["caption"], (v - l["start"]) / max(l["end"] - l["start"], 0.1)) for l in s.d["lines"] if l["start"] - 0.05 <= v < l["end"] + 0.15), None))
        live = s.kick - 0.3 <= v <= s.over_ + 0.3 and c not in ("card",)
        if live and not q.get("label"):
            o["hud"] = [*s.score(v), s.clock(v)]
        if q.get("label"):
            o["label"] = q["label"]
        if q.get("png"):
            o["png"] = q["png"]
            o["zoom"] = 1 + q.get("zoom", 0.015) * (v - q["a"]) / max(0.1, q["b"] - q["a"])
            if c == "card":
                o["cap"] = o["cap"] if not q["png"].startswith("law") else None
        g = next((x for x in m.mark if x["kind"] == "goal" and x["t"] + 0.35 <= v < x["t"] + 6.0), None)
        if g:
            e = g["e"]
            if v < g["t"] + 3.8:
                o["big"] = ["GOAL!!!", round(v - g["t"] - 0.35, 3)]
            elif not e.get("own_goal"):
                o["strap"] = [e["player"], f"{e['minute']}'", g["own"], e.get("number") or 0]
            o["confetti"] = [g["own"], round(v - g["t"], 3)]
        k = next((x for x in m.mark if x["kind"] == "card" and x["t"] <= v < x["t"] + 2.8), None)
        if k and c == "ref":
            n = m.person(k["k"], v)
            o["strap"] = [n[0], {"yellow_card": "YELLOW CARD", "red_card": "SENT OFF", "book": "BOOKED"}.get(k["card"], "BOOKED"), k["k"] // 11, n[1] or 0]
        if c in ("track", "face") and "strap" not in o and "big" not in o and v - q["a"] < 3.2:
            n = m.person(q["k"], v)
            o["strap"] = [n[0], m.teams[q["k"] // 11]["team"], q["k"] // 11, n[1] or 0]
        if c == "bench":
            C = q["e"]["changes"]
            x = C[min(len(C) - 1, int(max(0, v - q["a"] - 0.2) / 2.6))]
            o["sub"] = [x["on"], x.get("on_number") or 0, x["off"], x.get("off_number") or 0, q["own"]]
        if c in ("coach", "coach_face"):
            o["strap"] = [m.teams[q["own"]]["coach"].split(" (")[0].split(" / ")[0], "COACH", q["own"], 0]
        if c in ("row", "toss"):
            o["names"] = 1
        if c == "toss":
            o["strap"] = [s.d["info"]["referee"].split(" (")[0], "REFEREE", 2, 0]
        if c == "rest":
            nm = q.get("at", 0)
            i = next((i for i, p in enumerate(m.per) if p["end"] >= nm), 0)
            kicks = m.film and getattr(m, "pens", None) and v > m.pens[0]["e"]["t"]  # between two kicks the row of kicks stays, and no board
            if not kicks:
                o["board"] = ["HALF-TIME" if i == 0 else "FULL TIME, 90 MINUTES" if i == 1 else "AFTER EXTRA TIME" if m.film and i == len(m.per) - 1 else "EXTRA TIME", *s.score(v)]
            o.pop("hud", None)
        if getattr(m, "pens", None) and v > m.per[-1]["end"] + 0.2 and (c not in ("rest",) or kicks):
            K = [[], []]
            for a in m.pens:
                if a["e"]["t"] + 0.6 <= v:
                    K[a["i"]].append(1 if a["e"]["scored"] else 0)
            if v < s.over_ + 1 or c in ("winners", "losers"):
                o["pens"] = K
                o.pop("hud", None)
        if c in ("winners", "cup", "end"):
            o["confetti"] = [s.win, round(v - s.over_, 3)]
        if c == "end":
            sc = s.score(1e9)
            P = [sum(1 for a in m.pens if a["i"] == i and a["e"]["scored"]) for i in (0, 1)] if getattr(m, "pens", None) else None
            G = [[], []]
            for e in s.d["events"]:
                if e["type"] == "goal":
                    G[m.code.index(e["team"])].append(f"{e['player']}{' (og)' if e.get('own_goal') else ' (pen)' if e.get('penalty') else ''} {e['minute']}'")
            o["end"] = [*sc, P, G, max(0, round(v - q["a"], 3))]
            o["cap"] = None
        return {k: x for k, x in o.items() if x is not None}

    # ---------- one picture
    def shot_at(s, v):
        import bisect

        return s.cuts[max(0, bisect.bisect_right(s.starts, v + 1e-4) - 1)]

    def frame(s, v):
        q = s.shot_at(v)
        t = v if not q.get("src") else q["src"][0] + (v - q["a"]) * q["src"][1]
        cam = s.camera(q, v, t)
        L, ball = s.cast(q, v, t)
        if q["cam"] in CLOSE:  # nobody walks through the picture right in front of the lens
            a, g = np.array(cam[0]), np.array(cam[1])
            d = g - a
            D = float(np.hypot(*d[:2]))
            mine = m_name(s, q, t)
            L = [p for p in L if p["name"] == mine and mine or ((p["x"] - a[0]) * d[0] + (p["y"] - a[1]) * d[1]) / D > (0.62 * D if D < 14 else 6.0)]
        trail, net = None, 0.0
        if ball is not None:
            i = next((g for g in s.m.seg if g["t0"] <= t <= g["t1"] and g["kind"] == "fly" and g.get("p") is not None), None)
            if i:
                trail = [s.m.ball(x) for x in np.linspace(max(i["t0"], t - 0.15), t, 10)]
            g = next((g for g in s.m.seg if g["kind"] == "net" and g["t0"] <= t <= g["t1"]), None)
            if g:
                d = t - g["t0"]
                net = math.exp(-2.6 * d) * (0.35 + 0.65 * math.cos(11 * d))
        en = {"party": 1.0, "winners": 1.0, "cup": 1.0, "end": 1.0, "net": 0.6, "box": 0.7, "crowd": 0.45}.get(q["cam"], 0.3)
        g = next((x for x in s.m.mark if x["kind"] == "goal" and x["t"] <= t < x["t"] + 9), None)
        if g:
            en = 1.0
        o = s.words(q, v)
        return dict(cam=cam, men=L, ball=ball, trail=trail, net=net, hit=s.hit(t) if net or g else None, energy=en, tm=t, o=o, kind=q["cam"], stage=q["cam"] in ("cup", "end"), bench=q["cam"] in ("bench", "coach"))

    def hit(s, t):
        q = next((x for x in s.m.mark if x["kind"] == "shot" and x["out"] == "goal" and x["t"] - 0.5 <= t < x["t"] + 4), None)
        return None if q is None else s.m.ball(q["t"])


LIVE = {"wide", "high", "follow", "track", "face", "box", "duel", "ref", "behind", "flag", "crowdbox", "party", "ready"}  # shots of the play itself
CLOSE = {"track", "face", "duel", "ref", "box", "party", "replay_side", "behind", "flag", "bench", "coach", "follow"}


def m_name(s, q, t):
    return s.m.person(q["k"], t)[0] if q.get("k") not in (None, 22) else ""


def paint(r, v, out=None):
    "the same picture with the cairo painter (engine/stickball.py): slower, the reference for the look"
    from . import stickball as e

    f = r.frame(v)
    P = [dict(t=TEAMS[min(p["team"], 4)], n=p["n"] or p["hair"], x=p["x"], y=p["y"], h=p["h"], look=p["look"], pose=p["pose"], emo=p["emo"], prop=p["prop"] if p["prop"] in ("yellow", "red", "flag", "notebook", "screen") else None) for p in f["men"]]
    e.TM, e.HA = f["tm"], f["net"]
    o = f["o"]
    return e.shot(e.Cam(f["cam"][0], f["cam"][1], f["cam"][2]), P, f["ball"], out, mode=r.m.f["light"], energy=f["energy"], dof=f["cam"][3], trail=f["trail"], hit=f["hit"], hud=o.get("hud"), cap=o.get("cap"), big=(o["big"][0], 1470, 270, 250, 1, -0.06) if o.get("big") else None)
