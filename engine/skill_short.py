"""One way of shooting, explained in less than a minute, for a tall screen.

Words:  skillshorts/skills.txt   one block for each film (see its first lines in skillshorts/README.md)
A film: the shot in real time with big words -> three points in slow motion, each with a line to the part of the body ->
the flight of the ball -> the usual mistake, played for real -> where it was seen -> a question.
Same interface as engine/shootout.py: Film(id, voice).frame(second), sounds(), caps, lines, len, n.
"""
import json, math, os
import numpy as np

from . import shots, skills as sk, spot, stadium, stickball as e
from .reel import skel
from .shootout import GX, GY, FPS, SPOT, Film as Long, seed
from .skills import BASE, MOVES, Actor, ease, flight, solve

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
pi = math.pi
LOW, HIGH, AIM = 30.0, 56.0, 34.5
JOINT = "pel nk hd shL shR hpL hpR elL elR haL haR knL knR anL anR toL toR".split()
# where the ball comes from: forward and left of the line to the goal (metres), height, seconds, top of the curve
COMES = dict(volley=(4, 11, 0.6, 1.15, 3.4), side_volley=(4, 12, 0.6, 1.2, 3.6), bicycle_kick=(-1, 13, 0.6, 1.25, 3.4), scissor=(2, 13, 0.6, 1.25, 3.4), scorpion=(-5, 12, 0.6, 1.2, 2.6), diving_header=(3, 13, 0.5, 1.1, 1.8),
             slide_finish=(-2.5, 13, 0.2, 1.0, 0.0), first_time=(2, 12, 0.2, 0.95, 0.0), half_volley=(7, 8, 2.0, 1.1, 1.6), header=(4, 14, 0.5, 1.25, 3.6), glance=(2, -19, 0.4, 1.35, 3.6))
ROLL = ("lob", "shot_power", "shot_placed", "shot_placed2", "shot_curled", "drive_long", "dipper", "trivela")
TURNED = dict(knuckle=-0.06, trivela=0.02, toe_poke=0.0, panenka=-0.2, lob=-0.1, shot_curled=-0.5, free_kick=-0.55, corner_kick=-0.55, header=-0.45, diving_header=-0.3, scorpion=-0.2, volley=-0.2, half_volley=-0.2, side_volley=-0.45, scissor=-0.35, rabona=-0.1, slide_finish=0.15,
              bicycle_kick=pi, backheel=pi, glance=-1.05)
GROUND = ("bicycle_kick", "scissor", "scorpion", "diving_header", "slide_finish")
K = lambda sh, so, sk_, tr, nu, **k: dict(shirt=sh, shorts=so, socks=sk_, trim=tr, number=nu, **k)
LOOKS = [  # kits of two invented teams, ground, light
    (K("#ff5a1f", "#16161e", "#ff5a1f", "#16161e", "#ffffff"), K("#e9f1f7", "#2a3f8f", "#e9f1f7", "#2a3f8f", "#2a3f8f"), 2010, "night"),
    (K("#12b5a5", "#ffffff", "#12b5a5", "#ffffff", "#ffffff"), K("#3a1f5c", "#3a1f5c", "#ffd400", "#ffd400", "#ffd400"), 2014, "day"),
    (K("#ffd400", "#1b1b26", "#ffd400", "#1b1b26", "#1b1b26"), K("#b3202e", "#ffffff", "#b3202e", "#ffffff", "#ffffff"), 2006, "night"),
    (K("#2f6bff", "#2f6bff", "#ffffff", "#ffffff", "#ffffff", shirt2="#1746c2", pattern="stripes"), K("#f4f4f0", "#1b1b26", "#1b1b26", "#1b1b26", "#1b1b26"), 1998, "day"),
    (K("#e0245e", "#ffffff", "#e0245e", "#ffffff", "#ffffff"), K("#1d3b2f", "#1d3b2f", "#c9f05c", "#c9f05c", "#c9f05c"), 2018, "night"),
    (K("#7ed957", "#14224f", "#7ed957", "#14224f", "#14224f"), K("#ffffff", "#d8202a", "#ffffff", "#d8202a", "#d8202a"), 2022, "night"),
]


def scripts():
    "skillshorts/skills.txt -> {id: dict(title, hook, V, lines, tags)}"
    out, c = {}, None
    for n, l in enumerate(open(f"{ROOT}/skillshorts/skills.txt", encoding="utf8"), 1):
        l = l.strip()
        if not l or l[0] == "#":
            continue
        if l[0] == "@":
            c = out[l[1:].strip()] = dict(lines=[], notes={}, tags=[], V={})
            continue
        k, t = (q.strip() for q in l.split(":", 1))
        q = [z.strip() for z in t.split("|")]
        if k == "T":
            c["title"] = t
        elif k == "H":
            c["hook"] = [z.strip() for z in t.split("/")]
        elif k == "K":
            c["tags"] = [z.strip() for z in t.split(",")]
        elif k == "V":
            for z in t.split():
                a, b = z.split("=")
                try:
                    c["V"][a] = float(b)
                except ValueError:
                    c["V"][a] = b
        else:
            assert k in "O123BMXQ", (n, k)
            c["lines"].append(dict(id=k.lower() if k not in "123" else "p" + k, text=q[0]))
            c["notes"][k] = q[1:]
    return out


def order():
    return list(scripts())


class Run:
    "the shot once, u = seconds, 0 = the ball is hit.  bad: what goes wrong"

    def __init__(s, V, bad=None, no=10):
        s.V, s.bad, s.no = V, bad, no
        mv = s.mv = V["move"]
        m = s.m = MOVES[mv]
        T = s.T = m.out[0]
        corner = V["scene"] == "corner"
        x, y = (52.1, 33.6) if corner else (SPOT[0], 0.0) if V["scene"] == "penalty" else (V["x"], V["y"])
        ty = V.get("ty", V["y"] if "y" in V and V["scene"] == "penalty" else 0.0)
        s.te, s.tz = V["te"], V["z"]
        s.ty = ty
        if corner:
            ty = s.ty = -2.6
        s.goal = np.array([GX, ty, s.tz])
        D = s.D = math.atan2(ty - y, GX - x) if not corner else -pi / 2 - 0.02
        off = TURNED.get(mv, -0.3)
        h = s.h = D + off
        s.side = "R"
        q = m.at(T, 0, 0, h)["ball"]
        s.B = np.array([x, y, q[2]])
        s.p0 = s.B[:2] - q[:2]
        s.fwd, s.left = np.array([math.cos(D), math.sin(D)]), np.array([-math.sin(D), math.cos(D)])
        s.hd = np.array([math.cos(h), math.sin(h)])
        s.miss = 0.0
        # ---- the man
        end = m.len - T
        z = m.at(m.len, *s.p0, h)
        pe = (z["x"], z["y"])
        after = end + (sk.UP + 0.12 if m.key(m.len)["up"] < 0.5 else 0.14)
        s.after = after
        hap, sad = V.get("joy", "arms_wide"), "hands_on_head"
        acts = [(-T, mv, dict(h=h)), (after, sad if bad else hap, dict(h=D if mv not in ("bicycle_kick", "backheel") else D))]
        s.pre = None
        if V.get("pre"):
            pm = MOVES[V["pre"]]
            z = pm.at(pm.len, 0, 0, h + pi)
            a = s.p0 - np.array([z["x"], z["y"]])
            s.pre = (-T - pm.len, pm, a)
            acts.insert(0, (-T - pm.len, V["pre"], dict(h=h + pi)))
            path = [(-T - pm.len - 1.5, *a), (-T - pm.len, *a), (-T, *s.p0)]
            s.lead = T + pm.len + 0.15
        elif V["scene"] in ("penalty", "freekick", "corner") or mv in ("toe_poke", "backheel"):
            path = [(-T - 4, *s.p0), (-T, *s.p0)]
            s.lead = T + 0.35
        else:
            back = 3.6 if mv not in GROUND + ("header", "glance", "bicycle_kick") else 2.4
            path = [(-T - 2.4, *(s.p0 - s.hd * back * 1.6)), (-T - 1.1, *(s.p0 - s.hd * back)), (-T, *s.p0)]
            s.lead = T + 0.8
        path += [(max(end, 0.05), *pe), (after + 14, *pe)]
        s.tk = Actor(0, no, path, acts, t0=path[0][0], t1=after + 14)
        if V["scene"] in ("penalty", "freekick", "corner") or mv in ("toe_poke", "backheel"):
            s.tk.h[s.tk.T < -T + 0.02] = h
        s.tk.h[s.tk.T > end] = D
        # ---- goalkeeper and the ball in the air
        s.keeper_and_flight()
        s.others()

    # ---------- the ball
    def keeper_and_flight(s):
        V, bad, te = s.V, s.bad, s.te
        x, y = s.B[:2]
        S = s.S = []
        fly = lambda t0, t1, a, b, high=0.0, curl=0.0, f=None: S.append((t0, t1, np.array(a, float), np.array(b, float), high, curl, f))
        mode = V.get("gk", "late")
        out = 0.7 if V["scene"] == "penalty" else 1.4 if GX - x > 14 else 1.0
        ky = max(-2.4, min(2.4, y * 0.2)) if V["scene"] != "corner" else 0.9
        gx = GX - out
        if mode == "near":
            gx, ky = GX - 0.7, math.copysign(2.9, y)
        face = math.atan2(y - ky, x - gx) if V["scene"] != "corner" else 2.2
        U0 = -7.0
        gk = lambda *acts, path=None: Actor(3, 1, path or [(U0, gx, ky), (12, gx, ky)], list(acts), t0=U0, t1=12)
        idle = lambda t: (U0, "gk_set", {"h": face, "for": t - 0.02 - U0})
        s.hit = s.net = s.held = None
        high, curl = V.get("high", 0.1), V.get("curl", 0.0)
        cz = None
        if bad == "caught":
            hi = V["move"] not in ("lob",) and s.tz > 1.2 or mode == "near" and False
            name, c = ("gk_catch_high", 0.48) if hi else ("gk_catch_low", 0.42)
            tc = te * (1.05 if V["move"] != "lob" else 1.3)
            s.kp = gk(idle(tc - c), (tc - c, name, dict(h=face)), (tc - c + MOVES[name].len, "hands_on_hips", dict(h=face)))
            m = MOVES[name]
            at = lambda t: m.at(t, gx, ky, face)["ball"]
            fly(0, tc, s.B, at(c), 0.35 if V["move"] != "lob" else 1.7, 0.0)
            s.held = (tc, lambda u: at(min(m.len, c + u - tc)) if u - tc < m.len - c else at(m.len))
            s.end = tc
            s.kp.h[:] = face
            return
        # what the goalkeeper does
        d = 1 if s.ty > ky else -1  # the side of the goal the ball goes to, seen along the y axis
        side = lambda ds: "R" if ds < 0 else "L"
        zz = "high" if s.tz > 1.7 else "mid" if s.tz > 0.9 else "low"
        if mode == "wrong":
            t = V.get("gkt", 0.0)
            dd = -d if abs(s.ty) > 0.8 else 1
            s.kp = gk(idle(t), (t, "dive_low_2", dict(side=side(dd), h=pi)), (t + 1.05 + sk.UP + 0.05, "hands_on_hips", dict(h=pi)))
        elif mode == "late":
            t = te - (0.24 if not bad else 0.3)
            s.kp = gk(idle(t), (t, f"dive_{zz}_{2 if not bad else 3}", dict(side=side(d), h=pi)), (t + 1.05 + sk.UP + 0.05, "hands_on_hips", dict(h=pi)))
        elif mode == "rush":
            s.kp = gk((0.95, "hands_on_head", dict(h=pi)), path=[(U0, gx, ky), (-0.9, gx, ky), (0.45, GX - 6.2, ky * 0.6 + y * 0.35), (12, GX - 6.6, ky * 0.6 + y * 0.35)])
        else:
            t = te + 0.45
            s.kp = gk(idle(t), (t, "hands_on_hips", dict(h=face)))
        s.kp.h[:] = face if mode in ("still", "near") else pi
        # where the ball goes
        G = s.goal
        path = V.get("path")
        s.end = te
        if bad in (None, "fake"):
            fly(0, te, s.B, G, high, curl, path)
            n = (GX + (1.75 if s.tz < 1.6 else 1.35), G[1] + (G[1] - s.B[1]) / max(3, GX - x) * 1.2 + (0 if V["scene"] != "corner" else 0), max(0.3, G[2] * 0.92))
            if V["scene"] == "corner":
                n = (GX + 1.6, G[1] - 0.8, 1.6)
            fly(te, te + 0.13, G, n), fly(te + 0.13, te + 0.62, n, (n[0] - 0.5, n[1] * 0.98, 0.2), 0.05), fly(te + 0.62, te + 1.1, (n[0] - 0.5, n[1] * 0.98, 0.2), (n[0] - 0.7, n[1] * 0.97, 0.2), 0.16)
            s.net, s.hit = te + 0.12, n
        elif bad == "over":
            p = (GX + 9, G[1] * 1.3, 8.2)
            fly(0, te * 1.7, s.B, p, 0.4), fly(te * 1.7, te * 1.7 + 0.9, p, (GX + 17, G[1] * 1.6, 9), 0.6)
        elif bad == "wide":
            sg = math.copysign(1, G[1])
            p = (GX + 4.5, sg * 8.2, 0.7)
            fly(0, te * 1.25, s.B, p, 0.15), fly(te * 1.25, te * 1.25 + 0.6, p, (GX + 4.0, sg * 8.8, 0.2), 0.1)
        elif bad == "wall":
            L = 9.0
            w = s.B[:2] + s.wdir() * L
            p = (*w, 1.95)
            t = 0.42
            fly(0, t, s.B, p, 0.1), fly(t, t + 1.0, p, (*(w - s.wdir() * 5 + s.left * 3), 0.2), 0.9)
            s.end = t
        elif bad == "lying":
            w = s.B[:2] + s.fwd * 9.75
            p = (*w, 0.35)
            t = 0.46
            fly(0, t, s.B, p, 0.0), fly(t, t + 0.9, p, (*(w - s.fwd * 4 - s.left * 2.6), 0.2), 0.25)
            s.end = t
        elif bad == "short":
            p, t = (49.0, 8.6, 2.45), 0.98
            fly(0, t, s.B, p, 1.0, -0.5), fly(t, t + 1.1, p, (38, 13, 0.2), 1.6)
            s.end = t
        elif bad == "legs":
            p = (gx - 0.35, ky, 0.55)
            fly(0, te, s.B, p, 0.1), fly(te, te + 1.0, p, (gx - 6.5, ky - 3.4, 0.2), 0.7)
        elif bad == "back":  # a header that goes where the cross came from
            fly(0, 0.8, s.B, (*(s.B[:2] + s.hd * 11), 0.2), 1.2), fly(0.8, 1.6, S[-1][3], (*(s.B[:2] + s.hd * 15), 0.2), 0.5)
            s.end = 0.3
        elif bad == "block":  # against the man in front of him
            p = (*(s.B[:2] + s.fwd * 1.9), 0.5)
            fly(0, 0.1, s.B, p), fly(0.1, 1.1, p, (*(s.B[:2] - s.fwd * 1.5 + s.left * 5), 0.2), 0.8)
            s.end = 0.15
        elif bad == "miss":  # it goes past him
            v = (s.B - s.before(-0.12)) / 0.12
            v = np.array([v[0], v[1], min(0, v[2])])
            sp = np.linalg.norm(v[:2])
            if sp < 0.5:
                fly(0, 2.0, s.B, s.B)
            else:
                t = max(0.18, min(0.6, (s.B[2] - 0.2) / max(2.5, -v[2] + 2)))
                p = np.array([s.B[0] + v[0] * t, s.B[1] + v[1] * t, 0.2])
                fly(0, t, s.B, p), fly(t, t + 0.6, p, p + np.array([v[0], v[1], 0]) * 0.45, 0.5 if s.B[2] > 0.6 else 0), fly(t + 0.6, t + 1.5, S[-1][3], S[-1][3] + np.array([v[0], v[1], 0]) * 0.4, 0.12 if s.B[2] > 0.6 else 0)
            s.miss = 0.24 if s.mv not in ("rabona", "backheel") else 0.0
            s.end = 0.5
        else:
            raise KeyError(bad)

    def wdir(s):
        a = math.atan2(0.0 + math.copysign(1.6, s.ty) - s.B[1], GX - s.B[0])
        return np.array([math.cos(a), math.sin(a)])

    def before(s, u):
        "the ball before it is hit"
        if s.pre:
            t0, m, a = s.pre
            if u < -s.T:
                b = m.at(max(0, u - t0), *a, s.h + pi)["ball"]
                return np.array([b[0], b[1], max(0.2, b[2])])
            b = m.at(m.len, *a, s.h + pi)["ball"]
            return b + (s.B - b) * ease((u + s.T) / s.T * 0.98)
        if s.mv in COMES:
            f, l, z, tin, hi = COMES[s.mv]
            a = np.array([*(s.B[:2] + s.fwd * f + s.left * l), z])
            if s.mv == "glance":
                a = np.array([*(s.B[:2] + s.hd * 19), z])
            if s.mv == "header":
                a = np.array([*(s.B[:2] + s.hd * 15), z])
            if s.mv == "half_volley":
                b = np.array([*(s.B[:2] - (s.B[:2] - a[:2]) * 0.05), 0.2])
                return flight(a, b, max(-0.3, (u + tin) / (tin - 0.09)), hi) if u < -0.09 else b + (s.B - b) * ((u + 0.09) / 0.09)
            k = (u + tin) / tin
            p = flight(a, s.B, max(-0.2, k), hi)
            p[2] = max(0.2, p[2])
            return p
        if s.mv in ROLL and s.V["scene"] == "open":
            k = min(1, max(0, (u + 1.3) / 1.3))
            return s.B - np.array([*(s.hd * 3.2 * (1 - k) ** 2), 0])
        return s.B.copy()

    def ball(s, u):
        if u <= 0:
            return s.before(u)
        if s.held and u >= s.held[0]:
            return s.held[1](u)
        for t0, t1, a, b, hi, cu, f in s.S:
            if u <= t1:
                k = (u - t0) / (t1 - t0)
                if f == "wobble":  # left, right, and down at the end
                    p = flight(a, b, k, hi)
                    w = 0.62 * math.sin(k * 3 * pi) * min(1, k * 2.5) * (1 - k ** 6)
                    p[:2] += s.left * w
                    p[2] += 0.5 * math.sin(k * pi) * k
                    return p
                if f == "dip":  # up, over the bar, and down
                    p = a + (b - a) * k
                    g = k ** 0.72
                    top = 4.7
                    p[2] = a[2] + (top - a[2]) * math.sin(min(1, k / 0.66) * pi / 2) if k < 0.66 else top - (top - b[2]) * ((k - 0.66) / 0.34) ** 1.7
                    return p
                return flight(a, b, k, hi, cu)
        return s.S[-1][3]

    def trail(s, u, whole=False, back=0.16):
        if u <= 0.02 or u > s.end + 0.12 or s.bad == "miss":
            return None
        return [s.ball(q) for q in np.linspace(0.0 if whole else max(0, u - back), u, 26 if whole else 10)]

    def shake(s, u):
        if s.net is None or u < s.net:
            return 0.0
        d = u - s.net
        return math.exp(-2.6 * d) * (0.35 + 0.65 * math.cos(11 * d))

    # ---------- the men
    def warp(s, u):
        T = s.T
        if s.bad == "fake":  # he stops with the leg in the air: not allowed
            return float(np.interp(u, [-T - 0.8, -1.0, -0.14, 0.0], [-T, -0.3, -0.25, 0.0])) if -T - 0.8 < u < 0 else u + 0.8 * (u < 0)
        if "warp" not in s.V or u >= -0.3:
            return u
        return float(np.interp(u, [-T - 0.8, -1.35, -0.72, -0.3], [-T, -0.8, -0.52, -0.3])) if u > -T - 0.8 else u + 0.8

    def man(s, u, emo=None):
        w = s.warp(u) + s.miss
        q = s.tk.at(min(max(w, s.tk.t0), s.tk.t1))
        p = dict(q["pose"])
        if s.bad in ("over", "wide", "caught", "wall") and s.mv not in GROUND + ("header", "glance"):  # the body gives it away
            b = math.exp(-((u - 0.05) / 0.3) ** 2)
            p["lean"] = p["lean"] - (0.42 if s.bad == "over" else 0.12) * b
        if emo is None:
            emo = "focus" if u < s.end + 0.1 else "sad" if s.bad else "joy"
        return dict(team=0, n=s.no, hair=s.no % 4, cap=False, name="", x=q["x"], y=q["y"], h=q["h"], look=q.get("look", q["h"]), pose=p, emo=emo, prop=None)

    def other(s, team, n, q, emo="focus"):
        return dict(team=team, n=n, hair=(n * 3 + team) % 4, cap=False, name="", x=q["x"], y=q["y"], h=q["h"], look=q.get("look", q["h"]), pose=q["pose"], emo=emo, prop=None)

    def keeper(s, u):
        q = s.kp.at(max(s.kp.t0, min(s.kp.t1, u)))
        return s.other(3, 1, q, "focus" if u < s.end + 0.1 else "joy" if s.bad else "sad")

    def others(s):
        V = s.V
        s.crew = []
        still = lambda x, y, h, name, n, team=1, **k: s.crew.append((Actor(team, n, [(-9, x, y), (14, x, y)], [(-9 + 0.01, name, {"h": h, "for": 22.5})] if name else [], t0=-9, t1=14), team, n, h))
        w = int(V.get("wall", 0))
        s.wall = []
        if w:
            d = s.wdir()
            q = s.B[:2] + d * 9.15
            v = np.array([-d[1], d[0]])
            h = math.atan2(-d[1], -d[0])
            for j in range(w):
                p = q + v * (j - (w - 1) / 2) * 0.72
                a = [(-0.16, "wall_jump", dict(h=h))] if V.get("jump") else []
                A = Actor(1, 2 + j, [(-9, *p), (14, *p)], a, t0=-9, t1=14)
                A.h[:] = h
                s.wall.append((A, 1, 2 + j))
        if s.bad == "lying":
            p = s.B[:2] + s.fwd * 9.95
            s.lying = p
        run = lambda a, b, n, team: s.crew.append((Actor(team, n, [(-3.5, *a), (1.5, *b), (14, *b)], [], t0=-3.5, t1=14), team, n, None))
        if V.get("man"):  # a defender close to him
            off = -s.hd * 1.9 + np.array([-s.hd[1], s.hd[0]]) * 1.5 if s.mv != "toe_poke" else s.fwd * 1.7 + s.left * 1.1
            a = s.p0 + off
            c = s.B[:2] + off * 1.15
            s.near = Actor(1, 5, [(-4, *(a - s.hd * 1.5)), (-0.2, *c), (14, *c)], [(1.2, "hands_on_hips", dict(h=s.D))], t0=-4, t1=14)
            if s.pre:  # he stands between him and the goal
                c = s.B[:2] + (s.fwd * 1.95 if s.bad == "block" else s.fwd * 0.3 + s.left * 1.6)
                b = s.pre[2] + s.fwd * 1.5 + s.left * 0.8
                s.near = Actor(1, 5, [(-4, *b), (-1.2, *b), (0.0, *c), (14, *c)], [(1.2, "hands_on_hips", dict(h=s.D + pi))], t0=-4, t1=14)
                s.near.h[:] = s.D + pi
            s.crew.append((s.near, 1, 5, None))
        if V["scene"] == "open":
            sg = 1 if s.B[1] <= 0 else -1
            x, y = s.B[:2]
            run((x - 4, y + sg * 7.5), (min(47.5, x + 2.5), y + sg * 6.5), 4, 1)
            run((x - 6, y + sg * 12.5), (min(46, x + 1.5), y + sg * 10.5), 8, 0)
            if x < 40:
                run((x + 5, y + sg * 4.6), (x + 6.5, y + sg * 4.0), 3, 1)
        if V["scene"] == "corner":
            for j, (a, b, t) in enumerate([(49.2, 8.2, 1), (47.4, 4.2, 0), (46.9, 3.3, 1), (46.5, -1.2, 0), (46.0, -2.1, 1), (44.0, 1.6, 0)]):
                name = "header" if s.bad == "short" and j == 0 else None
                A = Actor(t, 3 + j, [(-9, a, b), (14, a, b)], [(s.end - 0.52, "header", dict(h=1.4))] if name else [], t0=-9, t1=14)
                A.h[:] = 1.4
                s.crew.append((A, t, 3 + j, None))

    def crowd(s, u):
        L = [s.other(t, n, A.at(max(A.t0, min(A.t1, u)))) for A, t, n, *_ in s.crew + s.wall]
        if s.bad == "lying":
            m = MOVES["slide_tackle"]
            v = math.atan2(s.left[1], s.left[0])
            q = m.at(m.len, *(s.lying - s.left * 1.3), v)
            L.append(s.other(1, 11, q))
        return L


class Film:
    words_speed = 1.0

    def __init__(s, i, voice=None):
        T = scripts()
        s.id, s.t, s.k = i, T[i], list(T).index(i)
        V = s.V = s.t["V"]
        a, b, s.base, s.light = LOOKS[s.k % len(LOOKS)]
        if (s.k // len(LOOKS)) % 2:
            a, b = b, a
        s.kits = (a, b)
        no = (10, 7, 9, 11, 8)[s.k % 5]
        s.ok = Run(V, None, no)
        s.no = Run(V, s.t["notes"]["M"][1], no)
        s.lines = [dict(l) for l in s.t["lines"]]
        for l in s.lines:
            l.update((voice or {}).get(l["id"]) or dict(dur=len(l["text"].split()) / 2.9 + 0.25, words=None))
        s.setup()
        s.plan()

    caption_plan, shot = Long.caption_plan, Long.shot

    def setup(s):
        key = 910000 + s.k
        k = dict(stadium.Y[s.base])
        k.pop("mark", None)
        stadium.Y[key] = k
        f = dict(year=2020, ground=key, winner="Alpha", runner_up="Beta", kits=dict(winner=s.kits[0], runner_up=s.kits[1]), shirt_numbers=True, ball="modern", country="-", light=s.light)
        e.set_match(f)
        e.NAMES = ("", "")
        return f

    # ---------- the list of shots
    def plan(s, slack=0.0):
        L = {l["id"]: l for l in s.lines}
        N, ok, no = s.t["notes"], s.ok, s.no
        v, C = 0.0, []

        def cut(d, cam, run, u0, rate=1.0, **k):
            nonlocal v
            C.append(dict(a=v, b=v + d, cam=cam, run=run, u0=u0, rate=rate, **k))
            v += d

        def line(i, pre, post):
            L[i]["start"] = v + pre
            return pre + L[i]["dur"] + post + slack

        back = "crane" if abs(s.V.get("curl", 0)) >= 1.4 or s.V.get("path") == "wobble" else "behind"
        if s.V["scene"] == "corner":
            back = "crane"
        # the shot, at once
        d = line("o", 0.2, 0.25)
        lead = min(ok.lead, 1.05 if not ok.pre else ok.lead * 0.8)
        d1 = min(d - 0.9, lead + ok.te + 0.5)
        cut(d1, "behind" if s.V["scene"] != "corner" else "corner", ok, -lead, hook=1)
        cut(d - d1, "face", ok, -0.38, min(0.55, 0.75 / (d - d1)), hook=1)
        # three points
        for j in (1, 2, 3):
            text, pt, t = N[str(j)]
            d = line(f"p{j}", 0.15, 0.2)
            cut(d, "step", ok, 0, 0, key=float(t), pt=pt, note=[j, text], turn=(0.0, 0.5, -0.32)[j - 1] if pt not in ("wall", "gk") else 0)
        # the flight
        d = line("b", 0.15, 0.25)
        a = 0.56 * d
        cut(a, back if back == "crane" or ok.mv == "backheel" else "chase", ok, -0.12, (ok.te + 0.3) / a, fact=N["B"], whole=1)
        cut(d - a, "goal", ok, -0.1, min(0.8, (ok.te + 0.9) / (d - a)), fact=N["B"], since=a)
        # the mistake
        d = line("m", 0.15, 0.25)
        a = max(1.0, 0.42 * d)
        cut(a, "side", no, -0.4 if no.bad != "fake" else -1.35, 0.62 / a if no.bad != "fake" else 1.2 / a, fault=N["M"][0])
        cut(d - a, "behind" if s.V["scene"] != "corner" else "crane", no, -0.12 if no.bad != "miss" else -0.5, min(1.0, max(0.5, (no.end + 0.75) / (d - a))), fault=N["M"][0], since=a)
        # where it was seen
        d = line("x", 0.2, 0.3)
        a = min(d - 0.8, ok.lead * 0.75 + ok.te + 0.55)
        cut(a, "low" if s.V["scene"] != "corner" else "corner", ok, -ok.lead * 0.75, real=1)
        r = d - a
        if r > 3.4:
            cut(r * 0.55, "react", ok, ok.after - 0.1, 0.9)
            cut(r * 0.45, "fans", ok, ok.after + 1.5)
        else:
            cut(r, "react", ok, ok.after - 0.1, 0.9)
        # the question
        d = line("q", 0.15, 1.0)
        cut(d, "ask", ok, ok.after + 0.4, 1.0)
        if v < AIM and not slack:  # a short text: longer pauses
            return s.plan(min(0.55, (AIM - v) / 8))
        s.cuts, s.len = C, v
        s.n = int(v * FPS)
        s.starts = [q["a"] for q in C]
        s.caption_plan()

    # ---------- cameras
    def view(s, q, r, u, a, p):
        cam, V = q["cam"], s.V
        F, S = r.fwd, r.left
        B, G = r.B, np.array([GX, 0.0, 1.5])
        side = -1 if V["scene"] == "corner" or B[1] <= 3 else 1  # the free side of him
        side = -1
        if cam == "behind":
            L = GX - B[0]
            low = r.mv in GROUND
            back = 8.0 if L > 18 else 6.6 if L > 9 or low else 5.4
            f = min(2600, max(1050, (610 if L > 18 else 700) / 8.8 * (L + back)))
            sg = 1 if r.ty > 0.5 else -1  # he stands on the side the ball does not go to
            E = np.array([GX, 0.0]) - B[:2]
            E /= np.linalg.norm(E)
            o = B[:2] - E * back + np.array([-E[1], E[0]]) * sg * (190 if low else 300) * back / f
            f *= 1 + 0.05 * p
            t = ease(u / r.te) if u > 0 else 0
            up = 2.0 * ease((u - 0.15) / 0.8) if r.bad == "over" else 0
            z = 2.7 if L > 9 else 2.3
            mid = np.array([GX, r.ty * 0.3 * t])
            m = mid * 0.94 + B[:2] * 0.06
            return (*o, z), (*m, 1.75 + up * 0.7), f, 0
        if cam == "crane":
            if V["scene"] == "corner":
                return (45.5 + 0.8 * p, 40.6, 8.6), (50.6, 13.0, 0.4), 1500 + 130 * p, 0
            L = np.linalg.norm(G[:2] - B[:2])
            o = B[:2] - F * 6.0
            m = B[:2] + F * L * 0.5
            return (*o, 9.0 + 0.12 * L), (*m, 0.9), 1450 + 9 * L + 100 * p, 0
        if cam == "chase":
            b = r.ball(max(u, 0))
            w = ease(u / 0.35) if u > 0 else 0
            o = b[:2] - F * (3.4 + 0.8 * (1 - w)) - S * (1.35 - 0.75 * w)
            o[0] = min(o[0], GX - 2.6)
            m = np.array([*(b[:2] * 0.62 + G[:2] * 0.38), b[2] * 0.6 + 0.6])
            return (*o, max(0.7, b[2] * 0.72 + 0.75)), tuple(m), 1180, 0
        if cam == "goal":
            g = -1 if r.ty > 0 else 1
            if V["scene"] == "corner":
                return (GX + 2.2, -3.6, 1.7), (47.6, 12.0, 2.6), 1000, 0
            o = np.array([GX + 2.25, g * 0.9])
            dist = np.linalg.norm(B[:2] - o)
            z = 1.2 + 0.25 * min(6, r.ball(max(0, u))[2]) * (1 if r.bad is None else 0)
            return (*o, 1.75), (B[0], B[1] * 0.8 + 0.2 * r.ty, z), min(2300, max(960, 330 * dist / 2.6)), 0
        if cam in ("step", "side"):
            return s.close(q, r, u, p)
        if cam == "face":  # from the front, a little to the side
            z = r.man(-0.1)
            h = r.D if r.mv not in ("bicycle_kick", "backheel") else r.D
            o = np.array([z["x"], z["y"]]) + F * 5.2 + S * side * 2.2
            return (*o, 1.15), (z["x"], z["y"], 2.05), 1400 + 160 * p, 0
        if cam == "low":
            o = B[:2] - F * 5.0 + S * 2.6
            t = ease(u / 0.6) if u > 0 else 0
            m = B[:2] * (1 - 0.62 * t) + G[:2] * 0.62 * t + F * 3
            dist = math.hypot(GX - o[0], o[1])
            return (*o, 0.8), (*m, 1.5 + 0.25 * min(5, r.ball(max(0, u))[2]) * t), 1250 + (min(2300, 74 * dist) - 1250) * 0.8 * t, 0
        if cam == "corner":
            t = ease((u - 0.2) / 0.9) if u > 0 else 0
            o = np.array([48.9, 38.4])
            m = np.array([52.3, 33.6]) * (1 - t) + np.array([51.6, 3.0]) * t
            return (*o, 2.1), (*m, 1.9 + 1.4 * t), 1150 + 1000 * t, 0
        if cam in ("react", "ask"):
            z = r.man(u)
            d = 4.6 if cam == "react" else 5.4
            w = 0.35 - 0.5 * p if cam == "react" else -0.3 + 0.3 * p
            c, n = math.cos(r.D + w), math.sin(r.D + w)
            if V["scene"] == "corner":
                c, n = math.cos(-2.4 + w), math.sin(-2.4 + w)
            return (z["x"] + d * c, z["y"] + d * n, 1.35), (z["x"], z["y"], 1.62 if cam == "react" else 1.9), (1500 if cam == "react" else 1380) + 120 * p, 6
        if cam == "fans":
            return (36, 15 - 4 * p, 4.0), (76, 19 - 6 * p, 14.6), 2500, 0
        raise KeyError(cam)

    def close(s, q, r, u, p):
        F, S = r.fwd, r.left
        pt = q.get("pt")
        k = q.get("key", 0.0)
        z = r.man(k)
        if pt == "wall":
            A = [w[0].at(k) for w in r.wall]
            m = np.mean([(w["x"], w["y"]) for w in A], 0)
            o = m - r.wdir() * 5.6 - S * 2.6
            return (*o, 0.9), (*m, 1.2), 1250 + 150 * p, 0
        if pt == "gk":
            g = r.keeper(k)
            m = np.array([g["x"], g["y"]])
            o = m - F * 6.0 - S * 1.2
            return (*o, 1.5), (m[0], m[1] * 0.75, 1.35), 1300 + 150 * p, 0
        P = np.array([z["x"], z["y"]])
        if s.V["scene"] == "corner" or q["cam"] == "side":
            w = 0.0
        else:
            w = q.get("turn", 0)
        # to his right, turned by w towards the goal
        c, n = math.cos(w), math.sin(w)
        d = -S * c + F * n
        if r.mv in ("bicycle_kick", "backheel"):  # his back is to the goal: his right is the other side
            d = S * c + F * n * 0.6
        dist = 5.4
        mid = np.array([*P, max(1.0, min(1.75, 0.55 + 0.62 * z["pose"].get("z", 1.2)))])
        if q["cam"] == "side":
            b = r.ball(k)
            mid[:2] += (b[:2] - P) * 0.4
            return (*(mid[:2] + d * 5.8), 1.35), tuple(mid), 1500 + 80 * p, 0
        j = s.point(r, pt, k)
        t = ease(p / 0.45)
        m = mid + (j - mid) * 0.32 * t
        m[2] += 0.3
        return (*(P + d * dist), 1.3), tuple(m), 1500 + 380 * t + 60 * p, 0

    def point(s, r, pt, u):
        if pt == "ball":
            return np.array(r.ball(min(0, u)) if u <= 0 else r.ball(u))
        if pt == "wall":
            w = r.wall[len(r.wall) // 2][0].at(u)
            return np.array(skel(w["x"], w["y"], w["h"], w["pose"])[JOINT.index("toR")])
        m = r.keeper(u) if pt == "gk" else r.man(u)
        J = skel(m["x"], m["y"], m["h"], m["pose"])
        return np.array(J[JOINT.index("nk" if pt == "gk" else pt)], float)

    # ---------- one picture
    def moment(s, q, a):
        "seconds of the shot at this second of the cut"
        if q["cam"] == "step":  # runs up to the moment it is about and almost stops there
            d, k = q["b"] - q["a"], q["key"]
            lead, t = 0.42, 0.42 * d
            x = min(1.0, a / t)
            return k - lead * (1 - x) ** 1.7 + 0.012 * max(0, a - t)
        return q["u0"] + a * q["rate"]

    def frame(s, v):
        q = s.shot(v)
        r, a = q["run"], v - q["a"]
        p = a / (q["b"] - q["a"])
        u = s.moment(q, a)
        cam = q["cam"]
        c = s.view(q, r, u, a, p)
        hero = r.man(u)
        M, o = [hero, r.keeper(u)], {}
        ball, trail, net = r.ball(u), r.trail(u, bool(q.get("whole")) and cam == "crane", 0.05 if cam == "chase" else 0.16), r.shake(u)
        if cam in ("react", "ask"):
            hero = r.man(u, "joy")
            M, ball, trail, net = [hero], None, None, 0.0
        elif cam == "fans":
            M, ball, trail, net = [], None, None, 0.0
        else:
            M += r.crowd(u)
        late = u - r.end
        en = 0.35 if cam in ("step", "side") else 1.0 if late > 0 and r.bad is None else 0.55
        if cam in ("react", "ask", "fans"):
            en = 0.9
        # words on the picture
        o["cap"] = None
        for w in s.caps:
            if w["a"] - 0.05 <= v < w["b"]:
                o["cap"] = [w["w"], max((i for i, t in enumerate(w["t"]) if t <= v + 0.03), default=0)]
        if q.get("hook"):
            o["hook"], o["shade"], o["hookY"] = [s.t["hook"], v + 0.4], 1, 330 if len(s.t["hook"]) < 3 else 225
        if q.get("note"):
            j = s.point(r, q["pt"], u)
            o["step"] = [q["note"][0], q["note"][1], a, *(round(float(x), 3) for x in j)]
        if q.get("fact"):
            o["fact"] = [q["fact"][0], q["fact"][1] if len(q["fact"]) > 1 else "", a + q.get("since", 0), 0]
        if q.get("fault"):
            o["fact"] = [q["fault"], "THE MISTAKE", a + q.get("since", 0), 1]
        if cam in ("step", "chase", "side", "face") or q["rate"] < 0.7 and cam in ("crane", "goal"):
            o["rep"] = "SLOW MOTION" if cam != "face" else None
        if s.V["scene"] == "corner" and cam not in ("corner", "crane"):
            o["noflag"] = 1
        if cam == "ask":
            o["info"], o["infoY"], o["shade"] = [[["YOUR TURN", 130, 1], ["TELL ME IN THE COMMENTS", 84, 0]], a], 200, 1
        # nobody stands between the lens and him
        A, Z = np.array(c[0], float), np.array(c[1], float)
        D = Z - A
        L = np.linalg.norm(D)
        D /= L
        keep = []
        hz = (np.array([hero["x"], hero["y"], 1.0]) - A) @ D
        for m in M:
            w = np.array([m["x"], m["y"], 1.0]) - A
            z = w @ D
            off = np.linalg.norm(w - D * z)
            if m is not hero and (z < 1.6 or cam in ("step", "side", "face", "behind", "low") and q.get("pt") not in ("wall", "gk") and z < L * (0.95 if cam in ("step", "side", "face") else 0.5) and off < 0.12 * z + 0.6):
                continue
            if m is not hero and cam == "behind" and z < hz - 0.4:
                continue
            keep.append(m)
        return dict(cam=c, men=keep, ball=ball, trail=trail, net=net, hit=r.hit if net else None, energy=en, tm=v, o=dict(v={k: w for k, w in o.items() if w is not None}), kind=cam, stage=False, bench=False)

    # ---------- what is heard
    def sounds(s):
        E = []
        add = lambda t, n, g=1.0, pan=0.0, L=None: E.append((float(t), n, float(g), pan, L))
        T, G = [0.0], [0.45]
        add(0.0, "whoosh", 0.4), add(0.0, "slow_boom", 0.6)
        t = 0.0
        while t < s.len:
            add(t, "beat", 0.5, 0, min(s.len - t, 19.2))
            t += 19.2
        at = lambda q, u: q["a"] + (u - q["u0"]) / q["rate"]
        for q in s.cuts:
            r, d = q["run"], q["b"] - q["a"]
            if q["cam"] == "step":
                add(q["a"] - 0.12, "whoosh", 0.3), add(q["a"] + 0.36 * d, "tick", 0.55)
                T += [q["a"]]
                G += [0.3]
                if abs(q["key"]) < 0.02 and q["pt"] != "wall":
                    add(q["a"] + 0.42 * d, "slow_boom", 0.5)
                continue
            if q["cam"] in ("react", "ask", "fans"):
                continue
            t = at(q, 0)
            fast = q["rate"] > 0.75
            if q["a"] - 0.02 <= t < q["b"] and r.bad != "miss":
                add(t, "kick", 0.95 if fast else 0.6)
                if not fast:
                    add(t, "slow_boom", 0.5), add(t, "whoosh_low", 0.3)
            if r.net is not None and r.bad is None and q["a"] <= (t := at(q, r.net)) < q["b"]:
                add(t, "net", 0.8)
                if fast:
                    add(t, "crowd_roar", 0.75), add(t + 0.05, "crowd_cheer", 0.6), add(t + 0.1, "crowd_goal_shout", 0.4)
                    T += [t, t + 0.1, t + 2.5]
                    G += [0.45, 1.1, 0.5]
            if r.bad and q.get("since") and q["a"] <= (t := at(q, r.end)) < q["b"]:
                add(t, "crowd_ooh", 0.6)
                if r.bad == "fake":
                    add(t + 0.1, "whistle_short", 0.6), add(t + 0.45, "whistle_short", 0.6)
                if r.bad in ("wall", "lying", "short", "caught"):
                    add(t, "kick", 0.5)
            if q.get("fault") and not q.get("since"):
                add(q["a"], "wrong", 0.5)
        T.append(s.len)
        G.append(0.5)
        i = np.argsort(T, kind="stable")
        T, G = np.array(T)[i], np.array(G)[i]
        return sorted(E), (np.maximum.accumulate(T + np.arange(len(T)) * 1e-4), G)


def export(i, out, voice=None, at=None, part=None):
    "files for web/render.mjs, see engine/export.py"
    from . import export as x

    f = Film(i, voice)
    os.makedirs(out, exist_ok=True)
    p = f"{out}/world.json"
    if not os.path.exists(p):
        w, F = x.world(2020, f.setup())
        F.tofile(f"{out}/crowd.bin")
    else:
        w = json.load(open(p))
    w.update(names=["", ""], size=[1080, 1920], length=f.len, frames=f.n, chunk=x.CHUNK, title=f.t["title"])
    json.dump(w, open(f"{p}.{os.getpid()}", "w"), separators=(",", ":"))  # in one step: two processes may draw parts of one film
    os.replace(f"{p}.{os.getpid()}", p)
    if at is not None:
        json.dump([x.pack(f.frame(float(v))) for v in at], open(f"{out}/f_00000.json", "w"), separators=(",", ":"))
        return f
    for c in part if part is not None else range(math.ceil(f.n / x.CHUNK)):
        q = f"{out}/f_{c:05d}.json"
        json.dump([x.pack(f.frame(n / FPS)) for n in range(c * x.CHUNK, min(f.n, (c + 1) * x.CHUNK))], open(q + ".tmp", "w"), separators=(",", ":"))
        os.replace(q + ".tmp", q)
    return f
