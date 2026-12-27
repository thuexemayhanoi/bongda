"""One famous penalty shoot-out as a tall film of about two and three quarter minutes.

Facts:   shootouts/matches.json   who shot, in which order, how it ended (with source); directions only where a source gives them
Words:   shootouts/scripts_*.txt  one own text for every match
The recorded voice sets the pace: Film(id, lines) builds the list of shots around the measured length of every line.
Film.frame(second) describes one picture in the form engine/export.py packs for web/stage.js.
"""
import json, math, os, re
import numpy as np

from . import skills as sk, spot, stadium, stickball as e
from .reel import skel  # noqa: F401  (export.pack uses it)
from .skills import MOVES, Actor, ease, flight, mix, solve, BASE

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
GX, GY, GH, SPOT = 52.5, 4.4, 3.0, np.array([41.5, 0.0])
FPS, pi = 30, math.pi
LOW, HIGH, AIM = 150.5, 174.5, 164.0  # seconds: shorter or longer films are refused, AIM is what the pauses are stretched to
RESULT = dict(goal=("GOAL!", "g"), post_in=("GOAL!", "g"), bar_in=("GOAL!", "g"), save=("SAVED!", "r"), tip_bar=("SAVED!", "r"), tip_post=("SAVED!", "r"), over=("OVER!", "r"), wide=("WIDE!", "r"), post=("POST!", "r"), bar=("BAR!", "r"))
KEEP = {  # both goalkeepers: name, number
    "wc1982-fra-frg": (("Jean-Luc Ettori", 22), ("Harald Schumacher", 1)), "wc1986-bra-fra": (("Carlos", 1), ("Joel Bats", 1)), "wc1990-irl-rou": (("Packie Bonner", 1), ("Silviu Lung", 1)),
    "wc1990-arg-yug": (("Sergio Goycochea", 12), ("Tomislav Ivkovic", 1)), "wc1990-arg-ita": (("Sergio Goycochea", 12), ("Walter Zenga", 1)), "wc1990-eng-frg": (("Peter Shilton", 1), ("Bodo Illgner", 1)),
    "wc1994-rou-swe": (("Florin Prunea", 1), ("Thomas Ravelli", 1)), "wc1998-arg-eng": (("Carlos Roa", 1), ("David Seaman", 1)), "wc1998-fra-ita": (("Fabien Barthez", 16), ("Gianluca Pagliuca", 12)),
    "wc2002-kor-esp": (("Lee Woon-jae", 1), ("Iker Casillas", 1)), "wc2006-eng-por": (("Paul Robinson", 1), ("Ricardo", 1)), "wc2010-gha-uru": (("Richard Kingson", 22), ("Fernando Muslera", 1)),
    "wc2014-bra-chi": (("Julio Cesar", 12), ("Claudio Bravo", 1)), "wc2014-crc-ned": (("Keylor Navas", 1), ("Tim Krul", 23)), "wc2018-col-eng": (("David Ospina", 1), ("Jordan Pickford", 1)),
    "wc2022-arg-ned": (("Emiliano Martinez", 23), ("Andries Noppert", 23)), "wc2026-ger-par": (("Manuel Neuer", 1), ("Orlando Gill", 12)), "c1-1984": (("Bruce Grobbelaar", 1), ("Franco Tancredi", 1)),
    "c1-1986": (("Urruti", 1), ("Helmuth Duckadam", 1)), "c1-2001": (("Oliver Kahn", 1), ("Santiago Canizares", 1)), "c1-2003": (("Gianluigi Buffon", 1), ("Dida", 12)), "c1-2005": (("Jerzy Dudek", 1), ("Dida", 1)),
    "c1-2008": (("Petr Cech", 1), ("Edwin van der Sar", 1)), "c1-2012": (("Manuel Neuer", 1), ("Petr Cech", 1)), "c1-2016": (("Jan Oblak", 13), ("Keylor Navas", 1)), "c1-2026": (("David Raya", 1), ("Matvey Safonov", 39)),
    "c2-1980": (("Pat Jennings", 1), ("Carlos Pereira", 1)), "c2-1984": (("Jacky Munaron", 1), ("Tony Parks", 1)), "c2-2014": (("Jan Oblak", 41), ("Beto", 13)), "c2-2022": (("Kevin Trapp", 1), ("Allan McGregor", 1))}
# who is seen in the first seconds: number of a kick, or a goalkeeper
OPEN = {"wc1982-fra-frg": 1, "wc1986-bra-fra": 5, "wc1990-arg-yug": 5, "wc1990-arg-ita": 8, "wc1990-eng-frg": 9, "wc1994-rou-swe": 1, "wc2002-kor-esp": 9, "wc2006-eng-por": 6, "wc2010-gha-uru": 2, "wc2014-bra-chi": "A", "wc2014-crc-ned": "B",
        "wc2022-arg-ned": 2, "wc2026-ger-par": 1, "c1-1984": "A", "c1-1986": "B", "c1-2001": "A", "c1-2003": "A", "c1-2005": 2, "c1-2008": 10, "c1-2016": 9, "c2-1980": 1, "c2-1984": "B", "c2-2014": "B", "c2-2022": 7}


def load(i=None):
    M = {m["id"]: m for m in json.load(open(f"{ROOT}/shootouts/matches.json", encoding="utf8"))}
    return M if i is None else M[i]


def scripts():
    "shootouts/scripts_*.txt -> {id: dict(title, hook, lines=[dict(id, text, part, kick)], ...)}"
    out, cur = {}, None
    import glob

    for p in [*sorted(glob.glob(f"{ROOT}/shootouts/scripts_*.txt")), f"{ROOT}/shootouts/more.txt"]:
        for n, l in enumerate(open(p, encoding="utf8"), 1):
            l = l.strip()
            if not l:
                continue
            if l[:2] == "S:" and p.endswith("more.txt"):  # background that is told between two kicks
                l = "M" + l[1:]
            if l[0] == "@":
                cur = out.setdefault(l[1:].strip(), dict(lines=[], hook=[], title="", note="", tags=[], N=dict.fromkeys("OSGMEQ", 0)))
                N = cur["N"]
                continue
            k, t = (q.strip() for q in l.split(":", 1))
            if k == "T":
                cur["title"] = t
            elif k == "H":
                cur["hook"] = [q.strip() for q in t.split("/")]
            elif k == "N":
                cur["note"] = t
            elif k == "K":
                cur["tags"] = [q.strip() for q in t.split(",")]
            elif k.isdigit():
                a, b = (q.strip() for q in t.split("|"))
                cur["lines"] += [dict(id=f"k{int(k):02d}a", text=a, part="pre", kick=int(k) - 1), dict(id=f"k{int(k):02d}b", text=b, part="call", kick=int(k) - 1)]
            elif k[0] == "+":
                cur["lines"].append(dict(id=f"k{int(k):02d}c", text=t, part="again", kick=int(k) - 1))
            else:
                assert k in N, (p, n, k)
                cur["lines"].append(dict(id=f"{k.lower()}{N[k]}", text=t, part=k, kick=None))
                N[k] += 1
    # in the order in which they are spoken
    rank = dict(O=0, S=1, G=2, M=2.5, E=4, Q=5)
    for q in out.values():
        q["lines"].sort(key=lambda l: (rank.get(l["part"], 3), l["kick"] or 0, l["id"]))
    return out


def seed(*a):
    return np.random.default_rng([sum(ord(c) * (i + 1) for i, c in enumerate(str(q))) for q in a])


def state(K, n):
    "before kick n: goals and kicks left of both sides, and what this kick means"
    g, u = [0, 0], [0, 0]
    for q in K[:n]:
        i = "AB".index(q["team"])
        g[i] += q["scored"]
        u[i] += 1
    i = "AB".index(K[n]["team"])
    o = 1 - i
    base = 5 if min(u) < 5 or u[i] < 5 else max(u[i] + 1, u[o])
    left = lambda j, plus=0: max(0, base - u[j] - plus)
    win = g[i] + 1 > g[o] + left(o)
    out = g[i] + left(i, 1) < g[o]
    return win, out, base > 5


class Kick:
    "everything that moves during one penalty. u = seconds, 0 = the foot meets the ball"

    def __init__(s, film, n, d):
        s.d, s.n, s.film = d, n, film
        r = s.r = seed(film.id, n)
        s.i = "AB".index(d["team"])
        s.fl = set(d["flags"])
        s.team, s.kteam = s.i, 3 - s.i  # kits: 0 1 the teams, 2 3 their goalkeepers
        if any(d["name"] == q[0] for q in film.keep):
            s.team = 2 + s.i
        s.k = film.keep[1 - s.i]
        s.side = "L" if "f" in s.fl else "R"
        s.mv = "slip_kick" if "slip" in s.fl else "panenka" if "chip" in s.fl else "penalty_long" if "lg" in s.fl else "penalty_short" if "sh" in s.fl else "penalty"
        s.T = MOVES[s.mv].out[0]
        aim = d["aim"].replace("?", "")
        s.sure = bool(aim)
        hi = "h" in aim
        z = aim[:1] if aim[:1] in "LCR" and aim[:1] else r.choice(["L", "R", "L", "R", "C"] if d["out"] == "goal" else ["L", "R"])
        sg = {"L": 1, "R": -1, "C": 0}[z]
        s.sg = sg or int(r.choice((-1, 1)))  # which half of the goal the pictures lean to
        out = d["out"]
        zed = r.uniform(2.05, 2.45) if hi else r.uniform(0.35, 1.15)
        y = sg * r.uniform(3.25, 3.75) if sg else r.uniform(-0.35, 0.35)
        if not sg and not hi:
            zed = r.uniform(1.0, 1.9)
        s.te = 1.12 if "chip" in s.fl else r.uniform(0.6, 0.72)
        if "sC" == out[0] + z and "leg" not in s.fl:
            y = 0.0
        # ---- the goalkeeper
        s.td = None
        saved = out in ("save", "tip_bar", "tip_post")
        look = 1 if "x" not in s.fl else -1
        if saved:
            ds = sg or int(r.choice((-1, 1)))
            if "leg" in s.fl:
                name, c = "gk_spread", 0.4
            else:
                h = "high" if out == "tip_bar" or hi else "low" if out == "tip_post" else r.choice(["low", "low", "mid"])
                j = 0 if not sg else 3 if out == "tip_post" else int(r.choice((1, 2)))
                name, c = f"dive_{h if sg else 'mid'}_{j}", 0.46
            s.dive = (name, ds, s.te - c)
        else:
            right = "r" in s.fl or ("x" not in s.fl and r.random() < 0.38 and out in ("goal", "post", "wide", "bar_in", "bar") and "chip" not in s.fl)
            ds = (sg or int(r.choice((-1, 1)))) * (1 if right else -1) if sg else int(r.choice((-1, 1)))
            name = f"dive_{'low' if zed > 0.9 or not right else 'mid'}_{2 if right else int(r.choice((2, 3)))}"
            s.dive = (name, ds, (0.08 if right else -0.04) + (0.05 if "chip" not in s.fl else 0.0))
        name, ds, td = s.dive
        fwd = 0.95 if "off" in s.fl else 0.35
        U0 = -7.0
        idle = "gk_wobble" if "wob" in s.fl else r.choice(["gk_big", "gk_sway", "gk_set"])
        A = [(U0, idle, dict(h=pi, **{"for": td - 0.02 - U0}))]
        sd = "R" if ds < 0 else "L"
        A.append((td, name, dict(side=sd, h=pi)))
        gx = GX - fwd
        after = td + MOVES[name].len + sk.UP + 0.05
        s.kp = Actor(s.kteam, s.k[1], [(U0, gx, 0.0), (after + 9, gx, 0.0)], A + [(after, "jump_punch" if saved else "hands_on_hips", dict(h=pi))], t0=U0, t1=after + 9)
        s.kp.h[:] = pi
        s.kball = None
        if saved:
            q = MOVES[name].at(td * 0 + (0.46 if "dive" in name else 0.4), gx, 0.0, pi, sd)
            s.kball = q["ball"]
        # ---- the ball
        b0 = np.array([*SPOT, 0.2])
        S = s.S = []  # (t0, t1, from, to, high, curl)
        fly = lambda t0, t1, a, b, high=0.0, curl=0.0: S.append((t0, t1, np.array(a, float), np.array(b, float), high, curl))
        te = s.te
        net = lambda t, a, y, z: (fly(t, t + 0.13, a, (GX + 1.75, y, z)), fly(t + 0.13, t + 0.62, (GX + 1.75, y, z), (GX + 1.25, y * 0.98, 0.2), 0.05), fly(t + 0.62, t + 1.1, (GX + 1.25, y * 0.98, 0.2), (GX + 1.05, y * 0.97, 0.2), 0.16))
        s.hit = s.net = None
        curl = r.uniform(-0.25, 0.25)
        if out == "goal":
            p = (GX, y, zed)
            fly(0, te, b0, p, 1.5 if "chip" in s.fl else 0.12, curl)
            net(te, p, y * 1.03, max(0.3, zed * 0.92))
            s.net, s.hit = te + 0.12, (GX + 1.75, y * 1.03, zed)
        elif out == "post_in":
            p = (GX - 0.05, s.sg * (GY - 0.05), r.uniform(0.7, 1.2) if not hi else 2.1)
            fly(0, te, b0, p, 0.1)
            if film.id == "wc1986-bra-fra":  # off the post, against the goalkeeper on the ground, over the line
                g = s.kp.at(te + 0.2)
                q = (GX - 0.5, g["y"] * 0.8, 0.55)
                fly(te, te + 0.24, p, q, 0.1), fly(te + 0.24, te + 0.75, q, (GX + 1.3, g["y"] * 0.4, 0.25), 0.12)
                s.net, s.hit = te + 0.75, (GX + 1.5, g["y"] * 0.4, 0.4)
            else:
                fly(te, te + 0.2, p, (GX + 1.6, s.sg * 1.5, 1.2), 0.05), fly(te + 0.2, te + 0.7, (GX + 1.6, s.sg * 1.5, 1.2), (GX + 1.2, s.sg * 1.2, 0.2), 0.05)
                s.net, s.hit = te + 0.2, (GX + 1.7, s.sg * 1.5, 1.2)
        elif out == "bar_in":
            p = (GX, y * 0.3, GH - 0.18)
            fly(0, te, b0, p, 0.15), fly(te, te + 0.2, p, (GX + 0.9, y * 0.35, 0.2)), fly(te + 0.2, te + 0.55, (GX + 0.9, y * 0.35, 0.2), (GX + 1.7, y * 0.4, 1.0), 0.2)
            s.net, s.hit = te + 0.5, (GX + 1.7, y * 0.4, 1.0)
        elif saved:
            q = s.kball
            fly(0, te, b0, q, 0.08, curl)
            if out == "tip_bar":
                p = (GX - 0.02, q[1] * 1.02, GH + 0.02)
                fly(te, te + 0.1, q, p), fly(te + 0.1, te + 1.0, p, (GX - 5.5, q[1] * 1.6, 0.2), 1.0)
                s.wood = te + 0.1
            elif out == "tip_post":
                p = (GX - 0.05, math.copysign(GY, q[1]), q[2])
                fly(te, te + 0.1, q, p), fly(te + 0.1, te + 1.1, p, (GX - 7, q[1] * 1.1, 0.2), 0.25)
                s.wood = te + 0.1
            else:
                w = -math.copysign(1, q[1]) if abs(q[1]) < 2 else math.copysign(1, q[1])
                fly(te, te + 0.95, q, (GX - r.uniform(5, 8), q[1] + w * r.uniform(3.5, 5.5), 0.2), r.uniform(0.5, 1.1)), fly(te + 0.95, te + 1.7, S[-1][3], S[-1][3] + np.array([-1.8, w * 1.2, 0]), 0.15)
        elif out == "over":
            p = (GX + 9, y * 1.5 if sg else 0.6 * s.sg, 7.6)
            fly(0, te * 1.75, b0, p, 0.1), fly(te * 1.75, te * 1.75 + 0.8, p, (GX + 16, p[1] * 1.3, 8.5), 0.5)
        elif out == "wide":
            p = (GX + 5, s.sg * 7.4, r.uniform(0.5, 1.3))
            fly(0, te * 1.35, b0, p, 0.1), fly(te * 1.35, te * 1.35 + 0.5, p, (GX + 3.9, s.sg * 7.9, 0.2), 0.1)
        elif out == "post":
            p = (GX - 0.08, s.sg * (GY + (0.05 if "slip" in s.fl else -0.02)), r.uniform(0.6, 1.3))
            fly(0, te, b0, p, 0.1)
            if "slip" in s.fl:
                fly(te, te + 0.7, p, (GX + 4.5, s.sg * 7.0, 0.3), 0.3)
            else:
                fly(te, te + 0.95, p, (GX - 7.5, -s.sg * 1.5, 0.2), 0.35), fly(te + 0.95, te + 1.8, (GX - 7.5, -s.sg * 1.5, 0.2), (GX - 11, -s.sg * 3.6, 0.2), 0.1)
            s.wood = te
        elif out == "bar":
            p = (GX - 0.05, y * 0.4 if sg else 0.4 * s.sg, GH - 0.02)
            fly(0, te, b0, p, 0.1), fly(te, te + 0.9, p, (GX - 6.5, p[1] * 1.5, 0.2), 1.1), fly(te + 0.9, te + 1.6, (GX - 6.5, p[1] * 1.5, 0.2), (GX - 9.5, p[1] * 1.8, 0.2), 0.4)
            s.wood = te
        s.wood = getattr(s, "wood", None)
        # ---- the man who shoots
        s.h = (-0.34 if s.side == "R" else 0.34) * (0.6 if "sh" in s.fl else 1)
        q = MOVES[s.mv].at(s.T, 0, 0, s.h, s.side)["ball"]
        s.p0 = SPOT - q[:2]
        good = d["scored"]
        win = film.last == n and good
        L = MOVES[s.mv].len
        hap = "arms_wide" if win else str(r.choice(["fist_pump", "fist_pump", "arms_wide", "clap", "jump_punch"]))
        sad = str(r.choice(["hands_on_head", "sink_to_knees", "hands_on_head", "cry"])) if "slip" not in s.fl else "cry"
        end = L - s.T
        X = [(-s.T, s.mv, dict(h=s.h, side=s.side))]
        t = end + (0.14 if "slip" not in s.fl else sk.UP + 0.15)
        name = hap if good else sad
        X.append((t, name, dict(h=0.0) if not MOVES[name].loop else {"h": 0.0, "for": 1.3}))
        s.good, s.win = good, win
        path = [(-9.0, *s.p0), (t + 12, *s.p0)]
        s.tk = Actor(s.team, d["number"], path, X, t0=-9.0, t1=t + 12)
        mask = s.tk.T < -s.T + 0.02
        s.tk.h[mask] = s.h
        s.tk.h[s.tk.T > end] = 0.15
        # ---- and before that: the walk, the ball on the spot
        w0 = SPOT - np.array([0.55 * sk.S * 0.9 - 0.1, 0.0])
        s.wk = Actor(s.team, d["number"], [(0.0, 21.0, r.uniform(-3, 3)), (9.0, *w0), (13.0, *w0)], [(9.2, "place_ball", dict(h=0.0))], t0=0.0, t1=13.0)
        s.hair = film.look(d["name"])
        s.slow = {}

    def warp(s, u):
        "a stutter in the run: the feet slow down for a moment, the ball is met at 0 all the same"
        if "st" not in s.fl or u >= -0.32:
            return u
        T = s.T
        return float(np.interp(u, [-T - 0.75, -1.3, -0.72, -0.32], [-T, -0.78, -0.55, -0.32])) if u > -T - 0.75 else u + 0.75

    def ball(s, u):
        if u <= 0:
            return np.array([*SPOT, 0.2])
        for t0, t1, a, b, hi, cu in s.S:
            if u <= t1:
                return flight(a, b, (u - t0) / (t1 - t0), hi, cu)
        return s.S[-1][3]

    def trail(s, u):
        if u <= 0.02 or u > (s.S[0][1] + 0.12):
            return None
        return [s.ball(x) for x in np.linspace(max(0, u - 0.16), u, 10)]

    def man(s, u, emo=None):
        q = s.tk.at(s.warp(u))
        if emo is None:
            emo = "focus" if u < s.te + 0.1 else ("joy" if s.good else "sad" if u < s.te + 0.9 else "cry")
        return s.film.person(s.team, s.d["number"], s.d["name"], q, emo)

    def keeper(s, u, emo=None):
        q = s.kp.at(u)
        if emo is None:
            emo = "focus" if u < s.te + 0.1 else ("sad" if s.good else "joy")
        return s.film.person(s.kteam, s.k[1], s.k[0], q, emo)

    def walker(s, t, emo="focus"):
        q = s.wk.at(t)
        b = q["ball"]
        return s.film.person(s.team, s.d["number"], s.d["name"], q, emo), (np.array([*SPOT, 0.2]) if b is None and t > 9 else b)

    def shake(s, u):
        if s.net is None or u < s.net:
            return 0.0
        d = u - s.net
        return math.exp(-2.6 * d) * (0.35 + 0.65 * math.cos(11 * d))


BEFORE = ["face", "place", "walk", "gkface", "feet", "face2", "place2", "walk2", "over"]
DURING = ["behind", "net", "low", "crane", "behind2", "side", "post"]


class Film:
    def __init__(s, i, voice=None):
        s.id, s.m = i, load(i)
        s.t = scripts()[i]
        s.keep = KEEP[i]
        K = s.m["kicks"]
        s.last = len(K) - 1
        s.hairs = {}
        s.setup()
        s.K = [Kick(s, n, d) for n, d in enumerate(K)]
        s.winner = 0 if s.m["shoot"][0] > s.m["shoot"][1] else 1
        s.lines = [dict(l) for l in s.t["lines"]]
        for l in s.lines:
            l.update((voice or {}).get(l["id"]) or dict(dur=len(l["text"].split()) / 2.75 + 0.25, words=None))
        s.plan()
        s.crowds()

    # ---------- kits and ground
    def entry(s):
        "this match in the form of one entry of data/finals.json, for the painter of the ground"
        m = s.m
        key = 900000 + sorted(load()).index(s.id)
        g = dict(m["ground"])
        k = dict(stadium.Y[g.pop("base")])
        tall = g.pop("tall", False)
        for a, v in g.items():
            if v is None:
                k.pop(a, None)
            else:
                k[a] = tuple(v) if isinstance(v, list) else v
        if tall:
            k["tiers"] = [(0, 1, 20, 0.5), (20, 13, 18, 0.7), (38, 28, 16, 0.85)]
        k.pop("mark", None)
        if g.get("water") is False:
            k.pop("water", None)
        stadium.Y[key] = k
        W, L = ("winner", "runner_up")
        return dict(year=m["year"], ground=key, winner=m["teams"][0], runner_up=m["teams"][1], kits={W: m["kits"][0], L: m["kits"][1]}, shirt_numbers=True, ball="modern" if m["year"] >= 2000 else "classic", country="-", light=m["light"])

    def setup(s):
        f = s.entry()
        a, b = sorted((f["winner"], f["runner_up"]))
        assert [a, b] == s.m["teams"], (a, b, s.m["teams"])
        e.set_match(f)
        e.NAMES = tuple(s.m["hud"])
        return f

    def look(s, name):
        return s.hairs.setdefault(name, sum(map(ord, name)) * 7 % 4)

    def person(s, team, n, name, q, emo, prop=None):
        return dict(team=team, n=n, hair=s.look(name) if name else (n * 3 + team) % 4, cap=False, name=name, x=q["x"], y=q["y"], h=q["h"], look=q.get("look", q["h"]), pose=q["pose"], emo=emo, prop=prop)

    # ---------- everybody else
    def crowds(s):
        r = seed(s.id, "men")
        s.mates = []
        used = [{k["number"] for k in s.m["kicks"] if k["team"] == t} for t in "AB"]
        for i in (0, 1):
            nums = [n for n in range(2, 23) if n not in used[i]]
            for j in range(9):
                s.mates.append(dict(team=i, n=nums[j % len(nums)], x=r.uniform(-0.25, 0.25), y=(-1.6 - j * 0.82) if i == 0 else (1.6 + j * 0.82), ph=r.uniform(0, 9), a=str(r.choice(["jump_punch", "fist_pump", "clap", "arms_wide"])), b=str(r.choice(["hands_on_head", "hands_on_hips", "hands_on_head", "arms_folded"])), d=r.uniform(0.05, 0.6)))

    def line_up(s, t, mood=None, since=0.0):
        "both teams on the halfway line. mood: which side is happy"
        L = []
        for q in s.mates:
            p, x, y, h, emo = None, q["x"], q["y"], 0.0, "focus"
            if mood is not None and since > q["d"]:
                good = q["team"] == mood
                a = MOVES[q["a"] if good else q["b"]]
                k = since - q["d"]
                z = a.at(k % a.len if a.loop else min(k, a.len), x, y, 0.0)
                w = ease(k / 0.25)
                p, x, y, h = mix(spot.LINKED, z["pose"], w), z["x"], z["y"], z["h"]
                emo = "joy" if good else "sad"
            else:
                p = {**spot.LINKED, "roll": 0.03 * math.sin(t * 1.3 + q["team"]), "z": spot.LINKED["z"] + 0.012 * math.sin(t * 2.2 + q["ph"])}
                emo = ("focus", "fear", "calm", "focus")[q["n"] % 4]
            L.append(dict(team=q["team"], n=q["n"], hair=q["n"] % 4, cap=False, name="", x=x, y=y, h=h, look=h, pose=p, emo=emo, prop=None))
        return L

    def referee(s, t, x=GX - 12.6, y=8.6, h=None):
        p = solve({**BASE, "up": 0.87 + 0.006 * math.sin(t * 2.4), "bL": 0.25, "bR": 0.25})[0]
        h = math.atan2(-y, SPOT[0] - x) if h is None else h
        return dict(team=4, n=0, hair=1, cap=False, name="", x=x, y=y, h=h, look=h, pose=p, emo="calm", prop=None)

    # ---------- the list of shots
    def plan(s):
        L = {l["id"]: l for l in s.lines}
        by = lambda p: [l for l in s.lines if l["part"] == p]
        r = seed(s.id, "cut")
        n = len(s.K)
        order = list(r.permutation(len(BEFORE)))
        during = list(r.permutation(len(DURING)))

        def lay(extra, wait, again):
            "extra: seconds more before every kick; wait: seconds more after it; again: kicks that are shown twice"
            v, cuts = 0.0, []
            cut = lambda d, cam, **k: cuts.append(dict(a=v, b=v + d, cam=cam, **k)) or v + d
            sp = lambda l, t: l.update(start=t)
            # the first seconds: the man, the place, the words
            o = by("O")[0]
            sp(o, 0.25)
            total = 0.25 + o["dur"] + 0.45
            who = OPEN.get(s.id, n)
            if isinstance(who, str):
                g = s.K[next(q.n for q in s.K if q.k == s.keep["AB".index(who)] and (not q.fl or "wob" in q.fl or "off" in q.fl or "leg" in q.fl) or q.n == n - 1 and False) if any(q.k == s.keep["AB".index(who)] and (not q.fl or "wob" in q.fl or "off" in q.fl or "leg" in q.fl) for q in s.K) else next(q.n for q in s.K if q.k == s.keep["AB".index(who)])].n
                wob = next((q.n for q in s.K if q.k == s.keep["AB".index(who)] and "wob" in q.fl), g)
                v = cut(total * 0.5, "gkface", kick=wob, u0=-5.5, hook=1)
                v = cut(total * 0.5, "behind", kick=wob, u0=-5.5 + total * 0.5, hook=1)
            else:
                v = cut(total * 0.42, "face", kick=who - 1, u0=-s.K[who - 1].T - total, hook=1)
                v = cut(total * 0.58, "behind", kick=who - 1, u0=-s.K[who - 1].T - total * 0.58 - 0.1, hook=1)
            for j, l in enumerate(by("S")):
                sp(l, v + 0.2)
                d = 0.2 + l["dur"] + 0.3
                cam = ("ground", "teamA", "teamB", "ref", "fans")[j % 5]
                v = cut(d, cam, info=j == 0)
            for l in by("G"):
                sp(l, v + 0.15)
                d = 0.15 + l["dur"] + 0.3
                ka, kb = (next(q.n for q in s.K if q.k == s.keep[i]) for i in (0, 1))
                # the picture changes when the second one is named
                at = [10**6 if (z := l["text"].find(s.keep[i][0].split()[-1])) < 0 else z for i in (0, 1)]
                first = int(at[1] < at[0])
                pr = (ka, kb) if first == 0 else (kb, ka)
                z = at[1 - first] if at[1 - first] < 10**6 else len(l["text"]) * 0.55
                W = l.get("words")
                n_w = max(0, len(l["text"][: int(z)].split()) - (len(s.keep[1 - first][0].split()) - 1 if at[1 - first] < 10**6 else 0))
                cut1 = (0.15 + (W[min(n_w, len(W) - 1)][0] if W else l["dur"] * z / len(l["text"])) - 0.12) / d
                cut1 = min(0.8, max(0.18, cut1))
                v = cut(d * cut1, "gkface", kick=pr[0], u0=-6.5, gk=1)
                v = cut(d * (1 - cut1), "gkface", kick=pr[1], u0=-6.5, gk=1)
            half = max(4, min(len(s.K) - 3, (len(s.K) + 1) // 2))
            for k in s.K:
                if k.n == half:
                    for l in by("M"):
                        sp(l, v + 0.25)
                        d = 0.25 + l["dur"] + 0.35
                        if d > 4.4:
                            v = cut(d * 0.5, "fans", now=k.n)
                            v = cut(d * 0.5, "teamB" if k.n % 2 else "teamA", now=k.n)
                        else:
                            v = cut(d, "fans", now=k.n)
                a, b = L[f"k{k.n + 1:02d}a"], L[f"k{k.n + 1:02d}b"]
                t0 = v
                sp(a, t0 + 0.12)
                run = k.T + (0.75 if "st" in k.fl else 0.0)
                big = k.n == s.last
                tc = max(t0 + 0.12 + a["dur"] + 0.18 + extra * (1.35 if big else 1), t0 + 1.0 + run)
                slow = 0.36 if big else 1.0  # the last kick flies slowly
                te = tc + k.te / slow
                during_cam = DURING[during[k.n % len(DURING)]]
                if "x" in k.fl and during_cam == "side":
                    during_cam = "behind"
                if k.d["out"] in ("post", "tip_post", "post_in"):
                    during_cam = "behind" if k.n % 2 else "post"
                if k.d["out"] in ("over", "bar", "bar_in", "tip_bar"):
                    during_cam = "low" if k.n % 2 else "behind"
                if "slip" in k.fl:
                    during_cam = "side"
                if big:
                    during_cam = "behind2" if k.d["out"] in ("goal", "save") else during_cam
                lead = min(run + 0.35, tc - t0 - 0.9)
                x0 = tc - lead
                pre = BEFORE[order[k.n % len(BEFORE)]]
                if "wob" in k.fl:
                    pre = "gkface"
                span = x0 - t0
                if span > 4.6:  # two pictures before a long line
                    p2 = BEFORE[order[(k.n + 4) % len(BEFORE)]] if pre != "gkface" else "face"
                    p2 = "gkface" if pre.startswith(("face", "walk")) else "face"
                    v = cut(span * 0.52, pre, kick=k.n, u0=-(tc - t0), strap=t0)
                    v = cut(span * 0.48, p2, kick=k.n, u0=-(tc - v), strap=t0)
                else:
                    v = cut(span, pre, kick=k.n, u0=-(tc - t0), strap=t0)
                v = cut(tc - v, during_cam, kick=k.n, u0=-lead, strap=t0)
                hold = 0.62
                if big:
                    v = cut(te - tc, during_cam, kick=k.n, u0=0.0, rate=slow, strap=t0, tense=1)
                    v = cut(hold, during_cam, kick=k.n, u0=k.te, te=te)
                else:
                    v = cut(te + hold - tc, during_cam, kick=k.n, u0=0.0, te=te, strap=t0)
                k.tc, k.te_v = tc, te
                sp(b, te + 0.16)
                stop = max(te + 0.16 + b["dur"] + 0.22, te + 1.55) + wait
                if big:
                    stop = max(te + 0.16 + b["dur"] + 0.1, te + 2.4)
                rest = stop - v
                if rest > 2.3 and not big:
                    v = cut(rest * 0.5, "react", kick=k.n, u0=v - tc, te=te)
                    v = cut(rest * 0.5, "mates" if k.n % 2 else "gkreact", kick=k.n, u0=v - tc, te=te, since=v - te)
                else:
                    cam = "gkreact" if big and not k.good else "react" if k.n % 3 or big else "gkreact" if not k.good else "mates"
                    v = cut(rest, cam, kick=k.n, u0=v - tc, te=te, since=v - te)
                c = L.get(f"k{k.n + 1:02d}c")
                if k.n in again or c:
                    d = max(2.75, c["dur"] + 0.45) if c else 2.75
                    if c:
                        sp(c, v + 0.15)
                    view = "side" if "slip" in k.fl else "close" if k.n % 2 else "behind2" if during_cam not in ("behind", "behind2") else "post"
                    rate = 0.42 if d < 3.4 else 0.36
                    first = min(d, (k.te + 1.0 + 0.32) / rate)
                    v = cut(first, "replay", kick=k.n, u0=-0.32, rate=rate, te=te, view=view)
                    if d - first > 0.05:
                        v = cut(d - first, "react" if (d - first) > 0.8 else "replay", kick=k.n, u0=(v - tc) if (d - first) > 0.8 else -0.32 + first * rate, **(dict(rate=rate, view=view) if d - first <= 0.8 else {}), te=te, calm=1)
            E, q = by("E"), by("Q")[0]
            for j, l in enumerate(E):
                sp(l, v + 0.2)
                d = 0.2 + l["dur"] + 0.3
                if j == 0:
                    v = cut(d, "party", since=0.0)
                elif j % 2:
                    v = cut(d, "sorry", since=0.0)
                else:
                    v = cut(d, "party2", since=4.0)
            sp(q, v + 0.2)
            v = cut(0.2 + q["dur"] + 1.5, "end")
            return v, cuts

        rank = sorted((k.n for k in s.K if k.n != s.last), key=lambda i: (s.K[i].good, -i))
        best = None
        rank = [i for i in rank if f"k{i + 1:02d}c" not in L]
        for again in range(0, 1 + min(6, len(rank))):  # show misses again as long as there is time
            T, C = lay(0.0, 0.0, set(rank[:again]))
            if best is None or T <= AIM:
                best = (T, set(rank[:again]))
        T0, again = best
        room = max(0.0, AIM - T0)
        x = min(2.3, room / (len(s.K) + 0.35) * 0.65)
        w = min(1.0, room / len(s.K) * 0.35)
        s.len, s.cuts = lay(x, w, again)
        s.short = T0
        s.n = int(s.len * FPS)
        s.starts = [q["a"] for q in s.cuts]
        s.caption_plan()

    def caption_plan(s):
        "groups of words of at most 24 letters, every word with its time"
        s.caps = []
        for l in s.lines:
            w = l["text"].split()
            W = l.get("words")
            if not W or len(W) != len(w):
                z = np.cumsum([0] + [len(q) + 2.2 + (4 if q[-1] in ".?!" else 2 if q[-1] == "," else 0) for q in w])
                W = [(l["dur"] * z[i] / z[-1], l["dur"] * z[i + 1] / z[-1]) for i in range(len(w))]
            i = 0
            while i < len(w):
                j = i + 1
                while j < len(w) and len(" ".join(w[i : j + 1])) <= 25 and w[j - 1][-1] not in ".?!":
                    j += 1
                if j < len(w) and len(w) - j == 1 and len(" ".join(w[i:])) <= 31 and w[j - 1][-1] not in ".?!":
                    j = len(w)
                s.caps.append(dict(a=l["start"] + W[i][0], b=l["start"] + W[j - 1][1] + 0.12, w=w[i:j], t=[l["start"] + q[0] for q in W[i:j]], line=l["id"]))
                i = j
        s.caps.sort(key=lambda q: q["a"])
        for a, b in zip(s.caps, s.caps[1:]):
            a["b"] = min(max(a["b"], min(b["a"], a["b"] + 0.35)), b["a"])

    # ---------- one picture
    def shot(s, v):
        import bisect

        return s.cuts[max(0, bisect.bisect_right(s.starts, v + 1e-4) - 1)]

    def marks(s, v):
        A = [[], []]
        for k in s.K:
            if v >= k.te_v + 0.45:
                A[k.i].append(int(k.good))
        return A

    def view(s, cam, k, u, p, q):
        "place of the camera, what it looks at, lens (pixels), blur"
        g = k.sg if k else 1
        f = 1.0
        if cam in ("behind", "behind2"):
            sd = 1.55 if k.side == "R" else -1.55
            z = 3.0 if cam == "behind" else 2.1
            push = ease((u + 2.5) / 3.5)
            t = ease(u / k.te) if u > 0 else 0
            c = (31.6 + 1.6 * push, sd * (1.0 if cam == "behind" else 1.3), z)
            up = 1.9 * ease((u - 0.1) / 0.8) if k.d["out"] in ("over",) else 0
            return c, (GX, k.ball(min(max(u, 0), k.te))[1] * 0.3 * t, 1.55 + up), 1690 + 170 * push, 0
        if cam == "crane":
            push = ease((u + 2.5) / 3.6)
            return (32.5 + 1.5 * push, 0.0, 12.5 - 3.5 * push), (48.6, 0.0, 0.2), 1750, 0
        if cam == "net":
            return (GX + 2.3, -g * 0.85, 1.75), (44.0, 0.5 * g, 1.3 + (1.2 * ease(u / 0.6) if k.d["out"] == "over" else 0)), 1080 + 60 * ease((u + 2) / 3), 0
        if cam == "low":  # behind the run-up, at grass height; the lens closes in while the ball flies
            t = ease(u / 0.55) if u > 0 else 0
            sd = -1 if k.side == "R" else 1
            hi = min(6.0, k.ball(max(u, 0))[2]) if k.d["out"] in ("over", "bar", "tip_bar", "bar_in") else 1.3
            return (30.6, sd * 1.9, 0.75), (44 + 8.5 * t, 0.3 * g * t, 1.75 + (hi - 1.3) * 0.5 * t), 1330 + 760 * t, 0
        if cam == "close":
            t = ease(u / 0.5) if u > 0 else 0
            b = k.ball(max(u, 0))
            hi = min(6.0, b[2]) if k.d["out"] in ("over", "bar", "tip_bar", "bar_in", "bar") else 1.3
            return (38.3, -g * 2.7, 0.62), (47 + 5.5 * t, 0.55 * g * t, 1.35 + (hi - 1.3) * 0.55 * t), 1180 + 260 * t, 0
        if cam == "side":
            sd = -1 if k.side == "R" else 1
            t = ease((u - 0.05) / 0.45) if u > 0 else 0
            if "slip" in k.fl:
                t = ease((u - 0.12) / 0.5) * 0.62
            a, b = np.array([40.6, 0.0, 1.25]), np.array([GX - 0.6, k.ball(min(max(u, 0), k.te))[1] * 0.45, 1.35])
            c = a + (b - a) * t
            return (43.6, sd * 8.6, 1.5), tuple(c), 1420 + 330 * t, 0
        if cam == "post":
            return (46.6, g * 7.6, 0.95), (GX - 0.2, g * 1.5, 1.45), 1500, 0
        raise KeyError(cam)

    def frame(s, v):
        q = s.shot(v)
        cam, a = q["cam"], v - q["a"]
        p = a / (q["b"] - q["a"])
        k = s.K[q["kick"]] if q.get("kick") is not None else None
        rate = q.get("rate", 1.0)
        u = q.get("u0", 0.0) + a * rate
        M, ball, trail, net, hit, en, stage = [], None, None, 0.0, None, 0.42, False
        o = {}
        tm = v
        late = v - q["te"] if q.get("te") else None
        if late is not None and late > 0:
            en = 1.0 if late < 3 else 0.7
        if q.get("tense"):
            en = 0.6
        ref = lambda: M.append(s.referee(v))
        if cam in ("behind", "behind2", "crane", "net", "low", "side", "post") or cam == "replay":
            c = s.view(q.get("view", cam), k, u, p, q)
            M += [k.man(u), k.keeper(u)]
            ball, trail, net = k.ball(u), k.trail(u), k.shake(u)
            hit = k.hit if net else None
            back = c[1][0] < c[0][0]
            if back:
                M += s.line_up(v)
                M.append(s.referee(v, y=-9.5 * math.copysign(1, c[0][1] or 1)))
            elif q.get("view", cam) in ("crane", "behind", "low"):
                ref()
        elif cam in ("face", "face2", "over"):
            z = k.man(min(u, -k.T - 0.05), "focus" if k.n % 3 else "fear")
            x, y = z["x"], z["y"]
            sd = 1 if k.n % 2 else -1
            M = [z]
            if cam == "over":  # over the shoulder of the man, the goalkeeper small in front of him
                c = ((x - 2.6, y + sd * 0.95, 2.35), (GX, -sd * 0.35, 1.45), 1500 + 120 * p, 0)
                M.append(k.keeper(max(-6.9, u)))
                ball = k.ball(-1)
            else:
                d = 3.5 if cam == "face" else 4.6
                hk = bool(q.get("hook"))
                c = ((x + d, y + sd * (0.9 if cam == "face" else 1.7), 2.0 if cam == "face" else 1.2), (x, y, 2.62 if hk else 1.98 if cam == "face" else 1.6), (1500 if hk else 1900 if cam == "face" else 1550) + 330 * p, 7)
                M += s.line_up(v)
        elif cam in ("place", "place2"):
            t = 9.0 + min(3.6, a + 0.1)
            z, ball = k.walker(t)
            sd = 1 if cam == "place" else -1
            c = ((44.6, sd * 2.4, 0.75), (40.9, 0.0, 1.05), 1330 + 120 * p, 0) if cam == "place" else ((38.2, sd * 3.6, 1.6), (41.0, 0.1, 0.95), 1280 + 160 * p, 0)
            M = [z]
            if cam == "place":
                M += s.line_up(v)
            else:
                M.append(k.keeper(-5.0 + a * 0.5 if a < 8 else -1.5))
        elif cam in ("walk", "walk2"):
            t = 2.2 + a
            z, ball = k.walker(t)
            ball = None
            sd = 1 if cam == "walk" else -1
            c = ((z["x"] + 5.4, z["y"] + sd * 1.3, 1.55), (z["x"], z["y"], 1.45), 1500 + 80 * p, 0) if cam == "walk" else ((z["x"] - 4.6, z["y"] + sd * 1.4, 2.1), (z["x"] + 6, z["y"] - sd * 0.5, 1.5), 1350, 0)
            M = [z]
            if cam == "walk":
                M += s.line_up(v)
            else:
                M.append(k.keeper(max(-6.9, -6.5 + a)))
        elif cam == "gkface":
            z = k.keeper(min(-0.45, max(-6.9, u if u < -0.5 else -0.5)) if not q.get("gk") else -6.6 + a, "focus" if not q.get("gk") else "calm")
            sd = 1 if k.n % 2 else -1
            M = [z]
            wide = "wob" in k.fl
            c = ((z["x"] - (5.6 if wide else 4.5), sd * (0.8 + 0.9 * p), 1.75), (GX - 0.3, 0.0, 1.5 if wide else 1.72), (1400 if wide else 1500) + 220 * p, 0)
        elif cam == "feet":
            z = k.man(min(u, -k.T - 0.03))
            sd = 1 if k.n % 2 else -1
            ball = k.ball(-1)
            M = [z]
            c = ((43.9, sd * 1.5, 0.42 + 0.1 * p), (40.2, z["y"] * 0.45, 0.95), 1500 + 250 * p, 0)
            M += s.line_up(v)
        elif cam == "react":
            z = k.man(u)
            sd = 1 if k.n % 2 else -1
            low = z["pose"].get("z", 1.2)
            M = [z]
            dd = 4.7 if k.good else 4.2
            c = ((z["x"] + dd, z["y"] + sd * 1.6, 1.5), (z["x"], z["y"], 0.75 + 0.62 * low), 1450 + 170 * p, 0)
            if k.win:
                M += s.rush(v - q["te"], (z["x"], z["y"]))
            else:
                M += s.line_up(v, k.i if k.good else 1 - k.i, (late or 0))
        elif cam == "gkreact":
            z = k.keeper(u)
            sd = 1 if k.n % 2 else -1
            M = [z]
            low = z["pose"].get("z", 1.2)
            c = ((z["x"] - 5.4, z["y"] * 0.7 + sd * 1.2, 1.35), (z["x"], z["y"], 0.65 + 0.62 * low), 1430 + 170 * p, 0)
            ball = k.ball(u) if k.good else None
            if k.n == s.last and not k.good:
                M += s.rush(v - q["te"] + 0.6, (z["x"] - 1.0, z["y"]))
            net = k.shake(u)
            hit = k.hit if net else None
        elif cam == "mates":
            mood = k.i if k.good else 1 - k.i
            M = s.line_up(v, mood, (late or 0))
            y = -4.6 if mood == 0 else 4.6
            c = ((9.2, y + 1.2 * (p - 0.5), 1.75), (0, y, 1.5), 1330 + 90 * p, 0)
        elif cam == "ground":
            M = s.line_up(v) + [s.referee(v, 4.0, 0.0, 0.0)]
            z = ease(p)
            c = ((-46 + 14 * z, -58 + 16 * z, 40 - 9 * z), (16 + 6 * z, 4, 2), 1020 + 120 * z, 0)
        elif cam == "fans":
            M = []
            c = ((36, 15 - 4 * p, 4.0), (76, 19 - 6 * p, 14.6), 2500, 0)
            en = 0.75
        elif cam == "ref":
            M = [s.referee(v, 6.0, 0.0, 0.0)] + s.line_up(v)
            c = ((10.6, 1.5 - 1.2 * p, 1.35), (6.0, 0.0, 1.5), 1450 + 160 * p, 0)
        elif cam in ("teamA", "teamB"):
            y = -1.5 - 6.6 * p if cam == "teamA" else 8.1 - 6.6 * p
            c = ((6.6, y - 0.6, 1.8), (0, y, 1.55), 1420, 0)
            M = s.line_up(v)
        elif cam in ("party", "party2"):
            t = q["since"] + a
            M = s.party(t + 2.2)
            w = 0.3 * a + (0 if cam == "party" else 0.5)
            c = ((36.5 + 8.2 * math.cos(w * 0.5 - 0.4), 7.8 * math.sin(w * 0.5 - 0.4), 2.1 if cam == "party" else 1.1), (36.5, 0, 1.75), 1420 + 120 * p, 0)
            en = 1.0
            o["confetti"] = [s.winner, a + (0.6 if cam == "party" else 6.5)] if s.m["final"] else None
        elif cam == "sorry":
            t = a + 1.0
            M = s.sad(t)
            c = ((8.4 - 1.2 * p, -1.0, 1.35), (0, 0, 1.0), 1320 + 100 * p, 0)
            en = 0.35
        elif cam == "end":
            M = s.party(6 + a)
            c = ((49 - 1.0 * p, -1.6, 2.2), (36.5, 0, 3.9), 1500, 0)
            en = 0.9
        else:
            raise KeyError(cam)
        o.update(s.words(v, q, k, a, late))
        # nobody stands right in front of the lens
        A, G = np.array(c[0], float), np.array(c[1], float)
        D = (G - A) / np.linalg.norm(G - A)
        keepers = M[:2] if k else M[:1]
        M = [m for m in M if (z := (np.array([m["x"], m["y"], 1.0]) - A) @ D) > 1.6 or any(m is q_ for q_ in keepers) and z > 0.8]
        return dict(cam=c, men=M, ball=ball, trail=trail, net=net, hit=hit, energy=en, tm=tm, o=dict(v={a: b for a, b in o.items() if b is not None}), kind=cam, stage=stage, bench=False)

    def sounds(s):
        "what is heard and when: [(second, sound, gain, pan, length)] and how loud the stands are"
        E = []
        add = lambda t, n, g=1.0, pan=0.0, L=None: E.append((float(t), n, float(g), pan, L))
        end = next(q["a"] for q in s.cuts if q["cam"] == "party")
        first = s.K[0]
        go = next(q["a"] for q in s.cuts if q.get("kick") == 0 and not q.get("hook") and not q.get("gk"))
        add(0.0, "slow_boom", 0.7), add(0.05, "whoosh", 0.35)
        add(0.0, "music_walk", 0.42, 0, go + 1.0)
        for q in s.cuts:
            if q["cam"] == "ground":
                add(q["a"] - 0.15, "whoosh", 0.35), add(q["a"], "slow_boom", 0.45)
            if q["cam"] == "replay" and q.get("u0") == -0.32:
                add(q["a"] - 0.15, "whoosh", 0.3), add(q["a"] + 0.32 / q["rate"], "slow_boom", 0.55), add(q["a"] + 0.32 / q["rate"], "whoosh_low", 0.3)
        T, G = [0.0], [0.5]
        for k in s.K:
            a = next(l["start"] for l in s.lines if l["id"] == f"k{k.n + 1:02d}a")
            win, out, sudden = state(s.m["kicks"], k.n)
            hot = win or out or sudden
            t = k.tc - 0.55
            while t > max(a, k.tc - (5.5 if hot else 2.4)):  # the heart, faster before the kicks that decide
                add(t, "heart", 0.62 if hot else 0.34)
                t -= 0.72 if hot else 0.95
            add(k.tc - (k.T + 0.55), "whistle_short", 0.1, 0.1)
            add(k.tc, "kick", 0.95)
            te, o = k.te_v, k.d["out"]
            sl = (te - k.tc) / k.te
            if k.n == s.last:
                add(k.tc, "slow_boom", 0.6), add(k.tc, "whoosh_low", 0.4)
            if k.net is not None:
                add(k.tc + k.te * sl + (k.net - k.te), "net", 0.8)
            if k.wood is not None or o in ("post_in", "bar_in"):
                add(te + ((k.wood or k.te) - k.te), "post", 0.95)
            home = 0.9
            if k.good:
                f = 1.0 if k.win else 0.62
                add(te + 0.05, "crowd_roar", 0.9 * f), add(te + 0.08, "crowd_cheer", 0.75 * f), add(te + 0.15, "crowd_goal_shout", 0.5 * f)
            else:
                add(te + 0.08, "crowd_ooh", 0.8 * home), add(te + 0.5, "crowd_roar", 0.45)
                if o in ("save", "tip_bar", "tip_post"):
                    add(te, "kick", 0.55), add(te + 1.1, "applause", 0.3)
            T += [a, k.tc - 0.4, te + 0.1, te + 1.6]
            G += [0.62, 0.42 if hot else 0.55, 1.25, 0.8]
        add(end - 0.2, "crowd_roar", 0.9), add(end, "crowd_cheer", 0.7), add(end + 3.2, "applause", 0.4), add(end + 0.4, "music_outro", 0.5, 0, s.len - end - 0.4)
        T += [end, end + 5, s.len]
        G += [1.3, 0.9, 0.7]
        T = np.maximum.accumulate(np.array(T) + np.arange(len(T)) * 1e-4)
        s.vuvuzela, s.rain = s.m["year"] == 2010, s.m["ground"].get("sky") == "rain"
        return sorted(E), (T, np.array(G))

    def rush(s, t, at):
        "the winners come running from the halfway line"
        if not hasattr(s, "_rush"):
            r = seed(s.id, "rush")
            s._rush = []
            for j in range(9):
                w = 2 * pi * j / 9 + r.uniform(-0.2, 0.2)
                R = r.uniform(1.2, 2.2)
                t0, t1 = r.uniform(0.1, 0.5), r.uniform(2.6, 3.5)
                p = (at[0] - 1.0 + R * math.cos(w), at[1] + R * math.sin(w))
                acts = [(t1 + 0.4 + i * 1.35, str(r.choice(["jump_punch", "fist_pump", "jump_punch"])), dict(h=w + pi)) for i in range(9)]
                s._rush.append((Actor(s.winner, 2 + j, [(0, 14.0 + r.uniform(-3, 2), (j - 4) * 1.7), (t0, 14.5, (j - 4) * 1.7), (t1, *p), (18, *p)], acts, t0=0, t1=18), j))
        q = max(0.0, min(17.9, t))
        nums = [m["n"] for m in s.mates if m["team"] == s.winner]
        L = []
        for A, j in s._rush:
            z = A.at(q)
            if q < 3.4:  # arms up while they run
                w = 0.2 * math.sin(q * 9 + j)
                z["pose"] = mix(z["pose"], {**z["pose"], "sL": 2.7 + w, "eL": 0.25, "sR": 2.6 - w, "eR": 0.35, "bL": 0.45, "bR": 0.45}, 0.9)
            L.append(s.person(s.winner, nums[j % len(nums)], "", z, "joy"))
        return L

    def party(s, t):
        k = s.K[s.last]
        hero = k.d if k.good else None
        at = (36.5, 0.0)
        s._at = at
        if not hasattr(s, "_party"):
            r = seed(s.id, "party")
            s._party = []
            for j in range(9):
                w = pi - 1.75 + 3.5 * j / 8 + r.uniform(-0.06, 0.06)
                R = r.uniform(2.5, 3.3) if 0 < j < 8 else 2.9
                t0 = 0.1 + r.uniform(0, 0.5)
                acts = [(t0 + i * 1.4, str(r.choice(["jump_punch", "fist_pump", "jump_punch"])), dict(h=w + pi)) for i in range(14)]
                s._party.append(Actor(s.winner, j, [(0, at[0] + R * math.cos(w), at[1] + R * math.sin(w)), (24, at[0] + R * math.cos(w), at[1] + R * math.sin(w))], acts, t0=0, t1=24))
                s._party[-1].h[:] = w + pi
        q = min(23.5, t)
        nums = [m["n"] for m in s.mates if m["team"] == s.winner]
        L = []
        lift = s.m["final"]
        m = MOVES["lift_cup" if lift else "arms_wide"]
        z = m.at((q * 0.8) % m.len if lift else abs((q * 0.8) % (2 * m.len) - m.len), at[0], at[1], 0.0)
        if hero:
            L.append(s.person(s.winner if k.team < 2 else k.team, hero["number"], hero["name"], z, "joy", "cup" if lift else None))
        else:
            g = s.keep[s.winner]
            L.append(s.person(2 + s.winner, g[1], g[0], z, "joy", "cup" if lift else None))
        L += [s.person(s.winner, nums[j % len(nums)], "", A.at(q), "joy") for j, A in enumerate(s._party)]
        return L

    def sad(s, t):
        L = []
        lose = 1 - s.winner
        names = ["sink_to_knees", "hands_on_head", "cry", "hands_on_hips", "sink_to_knees", "hands_on_head"]
        nums = [m["n"] for m in s.mates if m["team"] == lose]
        for j, nm in enumerate(names):
            m = MOVES[nm]
            z = m.at(min(t + 0.3 * j, m.len * (0.55 if nm == "sink_to_knees" else 0.6)), (0.3, -0.8, 0.9, -1.4, -1.8, 0.2)[j], (-2.6, -1.3, 0.1, 1.5, 2.9, 4.3)[j], 0.2 * (j - 2))
            L.append(s.person(lose, nums[j % len(nums)], "", z, "cry" if j % 2 else "sad"))
        return L

    def words(s, v, q, k, a, late):
        o = {}
        for c in s.caps:
            if c["a"] - 0.05 <= v < c["b"]:
                now = max((i for i, t in enumerate(c["t"]) if t <= v + 0.03), default=0)
                o["cap"] = [c["w"], now]
        m = s.m
        if q.get("hook"):
            o["hook"] = [s.t["hook"], v + 0.35]
            o["hookY"] = 330 if len(s.t["hook"]) < 3 else 240
            o["shade"] = 1
        elif q["cam"] == "ground":
            d = s.t["note"].split(", ")
            sc = m["score"].replace("–", "-")
            o["info"] = [[[m["comp"].split(" · ")[0], 92, 1], [(m["comp"].split(" · ") + [""])[1], 72, 0]] if " · " in m["comp"] else [[m["comp"], 92, 1]], a]
            o["info"][0] += [[f"{m['hud'][0]} {sc} {m['hud'][1]}", 88, 0], ["AFTER EXTRA TIME", 54, 1]]
            o["infoY"] = 180
            o["shade"] = 1
        elif q.get("now") is not None:
            o["hud"] = [*s.marks(v), -1]
            o["comp"] = m["comp"]
        elif q["cam"] in ("teamA", "teamB", "ref", "fans", "sorry", "party", "party2"):
            pass
        elif q["cam"] == "end":
            o["end"] = [*m["shoot"], ["YOUR TURN:", "TELL ME BELOW"], a]
            o["endTitle"] = m["comp"].split(" · ")[0]
        elif q.get("gk"):
            o["strap"] = [k.k[0], k.k[1], k.kteam, m["hud"][k.kteam - 2], 0, a]
        elif k:
            A = s.marks(v)
            o["hud"] = [*A, k.i if v < k.te_v + 0.45 else -1]
            o["n"] = max(5, sum(z["team"] == "A" for z in m["kicks"][: k.n + 1]), sum(z["team"] == "B" for z in m["kicks"][: k.n + 1]))
            o["comp"] = m["comp"]
            if q.get("strap") is not None and not (late is not None and late > 0):
                win, out, sudden = state(m["kicks"], k.n)
                tag, hot = ("SCORE TO WIN", 1) if win else ("MISS AND IT IS OVER", 2) if out else ("SUDDEN DEATH", 2) if sudden else (f"KICK {k.n + 1}", 0)
                o["strap"] = [k.d["name"], k.d["number"], k.team, tag, hot, v - q["strap"]]
            if late is not None and 0.02 < late < 1.55 and q["cam"] != "replay":
                t, col = RESULT[k.d["out"]]
                o["big"] = [t, late - 0.02, col]
            if q["cam"] == "replay":
                o["rep"] = "REPLAY"
        return o


def export(i, out, voice=None, at=None, part=None):
    "files for web/render.mjs, see engine/export.py"
    from . import export as x

    f = Film(i, voice)
    os.makedirs(out, exist_ok=True)

    def dump(w):  # in one step: two processes may draw parts of one film
        q = f"{out}/world.{os.getpid()}"
        json.dump(w, open(q, "w"), separators=(",", ":"))
        os.replace(q, f"{out}/world.json")

    if not os.path.exists(f"{out}/world.json"):
        w, F = x.world(f.m["year"], f.setup())
        F.tofile(f"{out}/crowd.bin")
        w.update(names=list(f.m["hud"]), size=[1080, 1920], length=f.len, frames=f.n, chunk=x.CHUNK, title=f.t["title"])
        dump(w)
    else:
        w = json.load(open(f"{out}/world.json"))
        w.update(length=f.len, frames=f.n)
        dump(w)
    if at is not None:
        json.dump([x.pack(f.frame(float(v))) for v in at], open(f"{out}/f_00000.json", "w"), separators=(",", ":"))
        return f
    for c in part if part is not None else range(math.ceil(f.n / x.CHUNK)):
        p = f"{out}/f_{c:05d}.json"
        x_n = range(c * x.CHUNK, min(f.n, (c + 1) * x.CHUNK))
        json.dump([x.pack(f.frame(n / FPS)) for n in x_n], open(p + ".tmp", "w"), separators=(",", ":"))
        os.replace(p + ".tmp", p)
    return f
