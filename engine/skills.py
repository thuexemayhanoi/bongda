"""Professional skills as motion.  The catalogue (names, groups, positions, sources) is data/skills.json.

A move is a list of body keys plus a list of ball keys. Feet are given as points on the grass, not as joint angles:
the legs are solved backwards from the foot (inverse kinematics), so a standing foot stays where it was put and a
kicking foot really reaches the ball. Everything is written for the right foot; side="L" mirrors it.

Units inside a move: body units, 1 = S metres (S = 1.38 in stickball.py). x forward, y to the player's left, z up from the grass.
  body keys   x y h      the pelvis on the ground plan, and the turn of the body
              up         height of the pelvis, 0.92 is a straight leg
              L R        ankle points, tl tr toe down (+) or up (-)
              HL HR      hand points seen from the body (forward, left, height), or the shoulder angles sL eL bL sR eR bR
              lean roll pitch hs hx look
  ball keys   (x, y, z) or c0, c1 ... = where contact number n puts it, or None = out of the picture
A value that is not written keeps the value of the key before.
"""
import math
import numpy as np
from scipy.interpolate import PchipInterpolator as PI

from . import stickball as e

S, LEG, ARM = e.S, 0.46, (0.29, 0.28)
RB = 0.2 / S  # ball radius
FLOOR = 0.06
BASE = dict(x=0, y=0, h=0, up=0.885, L=(0, 0.13, 0), R=(0, -0.13, 0), tl=0, tr=0, lean=0.1, roll=0, pitch=0, hs=0, hx=0, look=0, hop=0,
            HL=None, HR=None, sL=0.25, eL=0.7, bL=0.32, sR=0.15, eR=0.7, bR=0.32)
MOVES = {}


# ---------- solving limbs
def _side(y, l1, l2, k):
    "side angle a with l1 sin a + l2 sin(k a) = y"
    a = y / (l1 + k * l2)
    for _ in range(4):
        a -= (l1 * math.sin(a) + l2 * math.sin(k * a) - y) / max(0.05, l1 * math.cos(a) + k * l2 * math.cos(k * a))
        a = max(-1.4, min(1.4, a))
    return a


def _two(x, z, l1, l2):
    "two rods from the origin to (x, z): direction, opening at the first joint, opening at the far end, what is missing"
    r = math.hypot(x, z)
    d = min(max(r, abs(l1 - l2) + 0.02), l1 + l2 - 1e-4)
    f = lambda a, b: math.acos(max(-1, min(1, (a * a + d * d - b * b) / (2 * a * d))))
    return math.atan2(x, -z), f(l1, l2), f(l2, l1), r - d


def leg(v, sd):
    "v = ankle seen from the hip. Returns side, hip and knee angle, and how far the foot falls short"
    a = _side(sd * v[1], LEG, LEG, 0.5)
    f, p, q, miss = _two(v[0], v[2], LEG * math.cos(a), LEG * math.cos(a / 2))
    return a, f + p, p + q, max(0, miss)


def arm(v, sd):
    b = _side(sd * v[1], *ARM, 0.6)
    f, p, q, miss = _two(v[0], v[2], ARM[0] * math.cos(b), ARM[1] * math.cos(0.6 * b))
    return b, f - p, p + q, max(0, miss)


def _turn(pitch, roll):
    ca, sa, cb, sb = math.cos(pitch), math.sin(pitch), math.cos(roll), math.sin(roll)
    return np.array([[1, 0, 0], [0, cb, -sb], [0, sb, cb]]) @ np.array([[ca, 0, sa], [0, 1, 0], [-sa, 0, ca]])


def solve(k):
    "one key (all channels filled in) -> the pose for stickball.skel(), and the largest reach that was missing (metres)"
    p = {n: k[n] for n in ("lean", "roll", "pitch", "hs", "hx", "sL", "eL", "bL", "sR", "eR", "bR")}
    M = _turn(k["pitch"], k["roll"]).T
    ch, sh = math.cos(k["h"]), math.sin(k["h"])
    miss = 0
    for n, sd, tn in (("L", 1, "tl"), ("R", -1, "tr")):
        dx, dy = k[n][0] - k["x"], k[n][1] - k["y"]
        # toes pointing down lift the heel, they never go through the grass
        fz = max(k[n][2], 0.19 * math.sin(max(0, min(1.5, k[tn] + k["pitch"]))))
        v = M @ np.array([dx * ch + dy * sh, -dx * sh + dy * ch, fz - k["up"]]) - np.array([0, sd * 0.09, 0])
        a, hip, knee, m = leg(v, sd)
        p["a" + n], p["h" + n], p["k" + n] = a, hip, knee
        p["pt" + n] = hip - 0.9 * knee + k[tn]
        miss = max(miss, m)
    t = np.array([math.sin(k["lean"]), k["hs"] * 0.3, math.cos(k["lean"])]) * 0.56 * 0.95
    for n, sd in (("L", 1), ("R", -1)):
        if k["H" + n] is not None:
            v = M @ (np.array(k["H" + n]) - np.array([0, 0, k["up"]])) - t - np.array([0, sd * 0.19, 0])
            p["b" + n], p["s" + n], p["e" + n], m = arm(v, sd)
    p["z"] = k["up"] * S + FLOOR
    return p, miss * S


# ---------- a move
class Move:
    def __init__(s, name, keys, ball=(), touch=(), out=None, loop=False):
        """touch: (time, part[, dx, dy, dz]) with part R L toe, RH LH hand, HD head, C chest, KR KL thigh, HS both hands.
        out: (time, speed m/s, angle up, angle to the left) = the ball leaves for good, a curve in the air follows."""
        s.name, s.out, s.loop = name, out, loop
        full, cur = [], dict(BASE)
        for t, k in keys:
            cur = {**cur, **k}
            full.append((t, cur))
        s.T = np.array([t for t, _ in full], float)
        s.len = float(s.T[-1])
        s.ch = {}
        for n in BASE:
            v = [k[n] for _, k in full]
            if any(q is None for q in v):
                known = [q for q in v if q is not None]
                if not known:
                    s.ch[n] = None
                    continue
                last = known[0]
                v = [last := (q if q is not None else last) for q in v]
            s.ch[n] = PI(s.T, np.array(v, float)) if len(v) > 1 else (lambda t, q=np.array(v[0], float): q)
        s.touch = [(t[0], t[1], np.array(t[2:] or (0, 0, 0), float)) for t in touch]
        s.c = [s._contact(*t) for t in s.touch]
        s.B = []
        for t, b in ball:
            if isinstance(b, str):
                b = s.c[int(b[1:])]
            s.B.append((t, None if b is None else np.array(b, float)))
        q = [(t, b) for t, b in s.B if b is not None]
        s.bt = (q[0][0], q[-1][0]) if q else None
        s.bi = PI([t for t, _ in q], np.array([b for _, b in q])) if len(q) > 1 else None

    def key(s, t):
        t = t % s.len if s.loop else min(max(t, 0), s.len)
        return {n: None if f is None else (float(f(t)) if np.ndim(f(t)) == 0 else np.array(f(t))) for n, f in s.ch.items()}

    def _joints(s, t):
        k = s.key(t)
        p, miss = solve(k)
        J = e.skel(dict(x=k["x"] * S, y=k["y"] * S, h=k["h"], pose=p))
        return J, k, miss

    def _contact(s, t, part, off):
        "ball centre (body units) that touches this part of the body at this moment"
        J, k, _ = s._joints(t)
        f = np.array([math.cos(k["h"]), math.sin(k["h"]), 0])
        if part in "RL":
            a, b = J["an" + part], J["to" + part]
            v = b + e.nz(b - a) * 0.1 + f * 0.13
        elif part == "HS":
            v = (J["haL"] + J["haR"]) / 2 + f * 0.1
        elif part in ("LH", "RH"):
            v = J["ha" + part[0]] + f * 0.12
        elif part == "HD":
            v = J["hd"] + f * 0.42 + np.array([0, 0, 0.18])
        elif part == "C":
            v = J["nk"] * 0.75 + J["pel"] * 0.25 + f * 0.36
        elif part in ("KR", "KL"):
            v = J["kn" + part[1]] + np.array([0, 0, 0.32])
        v = v / S
        v[2] = max(0, v[2] - 0.2 / S)
        return v + off

    def ball(s, t):
        "ball in body units, z = 0 when it lies on the grass; None when the move has no ball"
        if s.out and t >= s.out[0]:
            t0, v, el, az = s.out
            d, b = t - t0, np.array(s.bi(t0)) if s.bi else s.B[0][1]
            u = np.array([math.cos(el) * math.cos(az), math.cos(el) * math.sin(az), math.sin(el)]) * v * d / S
            u[2] = max(-b[2], u[2] - 4.9 * d * d / S)
            return b + u
        if s.bi is None:
            return None
        if s.loop:
            t = t % s.len
        return np.maximum(np.array(s.bi(min(max(t, s.bt[0]), s.bt[1]))), [-1e9, -1e9, 0])

    def at(s, t, x=0.0, y=0.0, h=0.0, side="R"):
        """The player at time t of a move that began at (x, y) metres facing h.
        Returns dict(x, y, h, look, pose, ball) in pitch metres, ready for stickball.shot()."""
        k = s.key(t)
        p, miss = solve(k)
        b = s.ball(t)
        m = 1
        if side == "L":
            m = -1
            p = {(n[:-1] + {"L": "R", "R": "L"}[n[-1]] if n[-1] in "LR" else n): v for n, v in p.items()}
            p["roll"], p["hs"] = -p["roll"], -p["hs"]
        c, q = math.cos(h), math.sin(h)
        W = lambda a, b: (x + (a * c - m * b * q) * S, y + (a * q + m * b * c) * S)
        X, Y = W(k["x"], k["y"])
        if b is not None:
            b = np.array([*W(b[0], b[1]), 0.2 + b[2] * S])
        return dict(x=X, y=Y, h=h + m * k["h"], look=h + m * (k["h"] + k["look"]), pose=p, ball=b, miss=miss)

    def faults(s, n=60):
        "measured quality: how far feet fall short, how far standing feet slide, how far the ball is from the body part that plays it"
        T = np.linspace(0, s.len, n)
        J = [s._joints(t) for t in T]
        slide = 0
        for f in "LR":
            g = [(j["an" + f], j["to" + f]) for j, _, _ in J]
            z = np.array(s.ch[f](T))
            for i in range(1, n):
                if max(z[i - 1][2], z[i][2]) < 0.004 and np.abs(z[i][:2] - z[i - 1][:2]).max() < 1e-3:
                    slide = max(slide, float(np.linalg.norm(g[i][0][:2] - g[i - 1][0][:2])))
        gap = 0
        for (t, part, off), c in zip(s.touch, s.c):
            b = s.ball(t)
            if b is not None:
                gap = max(gap, float(np.linalg.norm(b - c)) * S)
        low = min(min(v[2] for v in j.values()) for j, _, _ in J)
        return dict(short=max(m for _, _, m in J), slide=slide, gap=gap, low=float(low))


def move(name, keys, ball=(), touch=(), out=None, loop=False):
    MOVES[name] = Move(name, keys, ball, touch, out, loop)


# ---------- passing and shooting: one kick, many settings
def kick(name, swing=0.24, reach=0.62, height=0.02, follow=(0.95, 0.35), lean=(0.12, 0.0, 0.05), power=14, up=0.06, az=0, across=0.0, plant=0.14, toe=0.1, steps=1,
         ball_from=None, hip=0.86, hop=0.0, turn=0.0, stop=None):
    """Plant the left foot beside the ball, swing the right one through it.
    swing height of the back foot · reach where the foot meets the ball, ahead of the standing foot's start · height of the ball
    follow (forward, height) of the foot afterwards · across the foot finishes over the left leg · steps of run-up · ball_from a moving ball"""
    d = 0.75 * (steps - 1)
    K = [(0, dict(lean=0.12))]
    t = 0.0
    lx = 0.0
    for i in range(steps - 1):  # run-up: right, left, right ...
        f = "R" if (steps - i) % 2 == 0 else "L"
        y = -0.12 if f == "R" else 0.12
        K += [(t + 0.12, {f: (lx + 0.2, y, 0.2), "x": lx + 0.2, "lean": 0.18, "t" + ("l" if f == "R" else "r"): 0}), (t + 0.26, {f: (lx + 0.75, y, 0), "x": lx + 0.55, "up": 0.82, "t" + f.lower(): 0, "t" + ("l" if f == "R" else "r"): 0.75})]
        t += 0.26
        lx += 0.75
    px = d + 0.52  # the standing foot
    cx = px - 0.52 + reach
    K += [
        (t + 0.12, dict(L=(px - 0.3, plant, 0.13), tl=0, R=(d + 0.0, -0.13, 0.0 if steps == 1 else 0.02), tr=0.5, x=d + 0.2, up=hip, sL=0.7, eL=0.5, bL=0.75, sR=-0.6, eR=0.5, bR=0.45, lean=lean[0])),
        (t + 0.24, dict(L=(px, plant, 0), R=(d - 0.12, -0.17, swing), tr=0.95, x=d + 0.34, sL=1.0, sR=-0.95, h=-0.18 - 0.6 * across)),
        (t + 0.33, dict(R=(d + 0.12, -0.18, swing * 0.7), tr=0.8, x=d + 0.44)),
        (t + 0.42, dict(R=(cx, -0.13 + 0.02 * across, height), tr=toe, x=d + 0.5, lean=lean[1], sL=0.1, sR=0.3, h=0.0, up=hip + hop * 0.4)),
        (t + 0.56, dict(R=(d + 0.5 + follow[0] * 0.62, -0.1 + across * 0.32, follow[1]), tr=0.25, x=d + 0.6, lean=lean[2], sL=-0.7, sR=0.95, bR=0.5, h=0.12 + turn, up=hip + hop)),
        (t + 0.8, dict(R=(d + 0.95, -0.13 + across * 0.12, 0), tr=0, L=(px, plant, 0), x=d + 0.72, lean=0.1, sL=0.1, sR=0.3, bL=0.35, bR=0.35, h=turn * 0.6, up=0.86)),
    ]
    tc = t + 0.42
    if stop:
        K = K[:-2] + [(t + 0.56, dict(R=(cx + 0.03, -0.13, height), tr=toe, x=d + 0.54, sL=-0.1, sR=0.4)), (t + 0.8, dict(R=(cx - 0.02, -0.13, 0), tr=0, x=d + 0.56, sL=0.2, sR=0.2))]
    b = [(0, "c0"), (tc, "c0")]
    if ball_from:
        b = [(0, ball_from), (tc * 0.55, tuple(np.array(ball_from) * 0.45 + np.array([cx + 0.3, -0.13, height]) * 0.55 + np.array([0, 0, 0.12 if height > 0.1 else 0]))), (tc, "c0")]
    move(name, K, b, [(tc, "R")], out=(tc, power, up, az))


kick("pass_short", swing=0.13, follow=(0.72, 0.12), power=11, up=0.0, toe=-0.05)
kick("pass_outside", swing=0.15, follow=(0.7, 0.18), power=11, up=0.02, az=-0.35, across=-0.25, toe=0.25)
kick("pass_through", swing=0.18, follow=(0.85, 0.2), power=15, up=0.0, toe=0.1)
kick("pass_long", swing=0.34, follow=(1.1, 0.62), lean=(0.05, -0.18, -0.1), power=22, up=0.55, steps=2)
kick("chip_pass", swing=0.16, follow=(0.62, 0.24), lean=(0.08, -0.12, -0.08), power=10, up=0.95, toe=-0.3)
kick("cross", swing=0.33, follow=(1.0, 0.6), across=0.9, power=20, up=0.42, az=0.75, steps=3, turn=0.6)
kick("shot_placed", swing=0.22, follow=(0.9, 0.3), across=0.45, power=18, up=0.1, az=0.12, steps=2, toe=0.0)
kick("shot_power", swing=0.42, follow=(1.15, 0.6), lean=(0.2, 0.18, 0.16), power=28, up=0.12, steps=3, toe=0.5, hop=0.03)
kick("shot_curled", swing=0.3, follow=(0.95, 0.62), across=1.0, lean=(0.0, -0.1, -0.05), power=20, up=0.32, az=-0.12, steps=3, toe=0.0)
kick("volley", swing=0.4, height=0.42, follow=(1.1, 0.66), lean=(0.0, -0.22, -0.2), power=24, up=0.05, ball_from=(2.6, -0.1, 1.5), toe=0.45, reach=0.74)
kick("half_volley", swing=0.3, height=0.1, follow=(1.05, 0.5), lean=(0.15, 0.1, 0.1), power=23, up=0.12, ball_from=(2.0, -0.1, 0.9), toe=0.45)
kick("free_kick", swing=0.38, follow=(0.95, 0.66), across=1.0, lean=(0.0, -0.12, -0.05), power=22, up=0.36, steps=5, toe=0.05)
kick("penalty", swing=0.28, follow=(0.95, 0.35), across=0.3, power=22, up=0.06, az=0.14, steps=4)
kick("panenka", swing=0.28, follow=(0.6, 0.2), lean=(0.1, -0.1, -0.1), power=9, up=0.75, steps=4, toe=-0.35)
kick("corner_kick", swing=0.36, follow=(1.0, 0.64), across=1.0, lean=(0.0, -0.12, -0.08), power=22, up=0.5, steps=4)
kick("goal_kick", swing=0.42, follow=(1.2, 0.68), lean=(0.05, -0.2, -0.14), power=27, up=0.62, steps=4, toe=0.35)

# ---------- receiving
W0 = dict(L=(0, 0.14, 0), R=(-0.05, -0.14, 0), up=0.86)
move("first_touch", [
    (0, W0), (0.3, dict(R=(0.12, -0.14, 0.06), tr=-0.2, x=0.0, bL=0.6, bR=0.6)), (0.5, dict(R=(0.3, -0.13, 0.09), tr=-0.25, up=0.85)),
    (0.68, dict(R=(0.1, -0.13, 0.06), x=0.02, up=0.83)), (0.95, dict(R=(0.1, -0.13, 0), tr=0, x=0.06, up=0.87, bL=0.35, bR=0.35)), (1.1, {})],
    [(0, (3.4, -0.12, 0)), (0.5, "c0"), (0.68, "c1"), (1.1, "c1")], [(0.5, "R"), (0.68, "R")])
move("half_turn", [
    (0, dict(look=0.0, **W0)), (0.25, dict(h=0.7, R=(0.16, -0.12, 0), up=0.84, look=-0.7)), (0.42, dict(h=1.35, L=(-0.18, 0.16, 0.1), look=-0.6, bL=0.6, bR=0.6)),
    (0.55, dict(h=1.75, L=(-0.2, 0.22, 0.05), x=-0.04, y=0.02, look=-0.2)), (0.75, dict(h=2.5, L=(-0.5, 0.2, 0), x=-0.3, y=0.06, up=0.82, look=0, R=(0.1, 0.0, 0.05))),
    (0.95, dict(h=3.0, R=(-0.55, 0.32, 0.14), x=-0.62, y=0.12)), (1.12, dict(h=3.14, R=(-1.0, 0.28, 0), x=-0.92, y=0.16, L=(-0.62, 0.06, 0.12))), (1.28, dict(L=(-1.35, 0.06, 0), x=-1.2))],
    [(0, (3.4, 0.3, 0)), (0.55, "c0"), (0.9, (-1.2, 0.3, 0)), (1.28, (-1.75, 0.22, 0))], [(0.55, "L")])
move("chest_control", [
    (0, dict(sL=0.4, bL=0.8, sR=0.4, bR=0.8, **W0)), (0.35, dict(lean=-0.3, up=0.84, x=0.02, bL=1.1, bR=1.1, eL=0.9, eR=0.9)), (0.5, dict(lean=-0.38, up=0.8)),
    (0.7, dict(lean=-0.05, up=0.86, x=0.05)), (0.95, dict(R=(0.24, -0.13, 0.1), tr=-0.1, lean=0.15, bL=0.6, bR=0.6)), (1.2, dict(R=(0.15, -0.13, 0), tr=0, x=0.1))],
    [(0, (2.6, 0, 2.2)), (0.45, "c0"), (0.58, "c1"), (0.95, "c2"), (1.2, "c2")], [(0.45, "C"), (0.58, "C", 0.04, 0, 0.06), (0.95, "R", 0, 0, -0.05)])
move("thigh_control", [
    (0, W0), (0.3, dict(R=(0.1, -0.13, 0.32), tr=0.5, up=0.87, bL=0.8, bR=0.7)), (0.45, dict(R=(0.12, -0.13, 0.42), tr=0.6, lean=-0.05)),
    (0.6, dict(R=(0.08, -0.13, 0.32))), (0.85, dict(R=(0.2, -0.13, 0.06), tr=0, lean=0.12)), (1.1, dict(R=(0.12, -0.13, 0), x=0.06, bL=0.35, bR=0.35))],
    [(0, (1.9, -0.1, 2.0)), (0.45, "c0"), (0.6, "c1"), (0.85, "c2"), (1.1, "c2")], [(0.45, "KR"), (0.6, "KR", 0.05, 0, 0.12), (0.85, "R", 0, 0, -0.03)])
move("juggling", [(0, dict(L=(0, 0.13, 0), R=(0.1, -0.13, 0.05), bL=0.6, bR=0.6, tr=-0.1)), (0.14, dict(R=(0.24, -0.12, 0.26), tr=-0.05)), (0.3, dict(R=(0.1, -0.13, 0.05))), (0.6, dict(R=(0.1, -0.13, 0.05)))],
    [(0, (0.52, -0.1, 0.62)), (0.14, "c0"), (0.37, (0.52, -0.1, 0.95)), (0.6, (0.52, -0.1, 0.62))], [(0.14, "R")], loop=True)
move("shield", [
    (0, dict(h=0, L=(0.05, 0.2, 0), R=(-0.1, -0.2, 0), up=0.8, lean=0.2, sL=-0.7, eL=0.5, bL=0.9, sR=0.2, bR=0.7, look=0.9)), (0.4, dict(x=0.03, up=0.77, lean=0.28, R=(-0.1, -0.2, 0), bL=1.05)),
    (0.6, dict(R=(0.18, -0.16, 0.06), tr=0.4)), (0.8, dict(R=(-0.06, -0.22, 0), tr=0, x=0.0, up=0.8, look=1.2)), (1.1, dict(up=0.78))],
    [(0, "c0"), (0.6, "c0"), (0.85, (0.62, -0.26, 0)), (1.1, (0.62, -0.26, 0))], [(0.6, "R", 0.0, 0, 0)])

# ---------- one against one
move("body_feint", [
    (0, dict(L=(0, 0.13, 0), R=(-0.3, -0.13, 0.05), up=0.84, lean=0.16)), (0.2, dict(R=(0.42, -0.42, 0), x=0.24, y=-0.08, h=-0.22, roll=0.16, up=0.77, sL=0.8, bL=0.8)),
    (0.38, dict(x=0.36, y=-0.18, roll=0.24, h=-0.32, up=0.73, L=(0.3, 0.1, 0.06))), (0.55, dict(L=(0.72, 0.2, 0.03), x=0.52, y=0.0, h=0.22, roll=-0.08, up=0.8, tl=0.2, sL=0.1)),
    (0.72, dict(L=(1.0, 0.5, 0), tl=0, x=0.85, y=0.28, h=0.5, roll=-0.06, R=(0.6, -0.2, 0.14), sR=0.8)), (0.92, dict(R=(1.5, 0.45, 0), x=1.3, y=0.5, roll=0, h=0.45, up=0.85, L=(1.1, 0.55, 0.12), sL=0.9, sR=-0.4)), (1.08, dict(L=(1.85, 0.75, 0), x=1.65, y=0.62, h=0.3))],
    [(0, (0.72, 0.02, 0)), (0.38, (0.98, 0.1, 0)), (0.55, "c0"), (0.85, (1.85, 0.72, 0)), (1.08, (2.3, 0.9, 0))], [(0.55, "L")])
move("step_over", [
    (0, dict(L=(0.1, 0.13, 0), R=(0, -0.13, 0), up=0.86, x=0.02)), (0.16, dict(R=(0.46, 0.12, 0.24), tr=0.2, x=0.14, bL=0.6, bR=0.7)), (0.29, dict(R=(0.78, -0.02, 0.32), x=0.28, y=0.0, roll=0.05, up=0.84)),
    (0.42, dict(R=(0.62, -0.42, 0), tr=0, x=0.36, y=-0.14, roll=0.2, h=-0.2, up=0.76, L=(0.1, 0.13, 0))), (0.5, dict(x=0.42, y=-0.13, L=(0.25, 0.14, 0.08))), (0.64, dict(L=(0.72, 0.16, 0.03), tl=0.2, x=0.55, y=0.02, roll=-0.06, h=0.2, up=0.82)),
    (0.8, dict(L=(1.1, 0.5, 0), tl=0, x=0.92, y=0.28, h=0.45, R=(0.75, -0.2, 0.15))), (0.98, dict(R=(1.55, 0.42, 0), x=1.35, y=0.48, h=0.4, roll=0, up=0.86, L=(1.2, 0.5, 0.12))), (1.12, dict(L=(1.9, 0.72, 0), x=1.7, y=0.58, h=0.25))],
    [(0, (0.66, 0.02, 0)), (0.42, (0.92, 0.04, 0)), (0.64, "c0"), (0.9, (1.95, 0.7, 0)), (1.12, (2.35, 0.86, 0))], [(0.64, "L")])
move("drag_back", [
    (0, dict(L=(0.12, 0.15, 0), R=(-0.2, -0.13, 0.04), up=0.85)), (0.2, dict(R=(0.42, -0.1, 0.27), tr=0.1, x=0.1, bL=0.7, bR=0.7, up=0.82)), (0.32, dict(R=(0.4, -0.1, 0.2), up=0.8)),
    (0.52, dict(R=(-0.1, -0.16, 0.2), x=0.02, h=-0.4, up=0.82)), (0.68, dict(R=(-0.28, -0.3, 0), tr=0, x=-0.06, y=-0.03, h=-1.3, L=(0.12, 0.15, 0))), (0.86, dict(L=(-0.3, 0.06, 0.12), h=-2.5, x=-0.28, y=-0.1)),
    (1.02, dict(L=(-0.72, -0.24, 0), h=-3.0, x=-0.6, y=-0.14, R=(-0.45, -0.1, 0.1))), (1.2, dict(R=(-1.2, 0.02, 0), h=-3.14, x=-0.98, y=-0.12))],
    [(0, (0.6, -0.1, 0)), (0.32, (0.6, -0.1, 0)), (0.52, (0.1, -0.16, 0)), (0.8, (-0.75, -0.16, 0)), (1.2, (-1.6, -0.12, 0))])
move("cruyff_turn", [
    (0, dict(L=(0, 0.14, 0), R=(-0.35, -0.13, 0.05), up=0.85)), (0.2, dict(L=(0.5, 0.2, 0), R=(-0.2, -0.2, 0.3), tr=0.8, x=0.3, h=-0.2, sL=1.0, bL=0.9, sR=-0.8, up=0.82)), (0.34, dict(x=0.42, R=(0.35, -0.2, 0.18), tr=0.2, up=0.8)),
    (0.46, dict(R=(0.72, -0.1, 0.06), tr=-0.1, x=0.46, h=0.25, up=0.77, sL=0.3, bL=1.0, bR=0.8)), (0.6, dict(R=(0.38, 0.0, 0.05), x=0.44, y=0.06, h=0.9)), (0.76, dict(R=(0.12, 0.02, 0.04), x=0.3, y=0.1, h=1.8, up=0.8, L=(0.5, 0.2, 0))),
    (0.92, dict(R=(-0.02, 0.32, 0), tr=0, h=2.6, x=0.14, y=0.18, L=(0.32, 0.14, 0.1))), (1.1, dict(L=(-0.42, 0.06, 0), h=3.1, x=-0.2, y=0.18, R=(-0.08, 0.3, 0.1))), (1.26, dict(R=(-0.85, 0.3, 0), h=3.14, x=-0.58, y=0.18, bL=0.4, bR=0.4))],
    [(0, (0.95, -0.12, 0)), (0.46, "c0"), (0.62, (0.62, 0.0, 0)), (0.85, (-0.25, 0.12, 0)), (1.26, (-1.35, 0.18, 0))], [(0.46, "R", 0.0, 0.02, 0)])
move("elastico", [
    (0, dict(L=(0.05, 0.14, 0), R=(-0.1, -0.14, 0.03), up=0.84)), (0.16, dict(R=(0.4, -0.14, 0.06), tr=0.3, x=0.12, bL=0.7, bR=0.8)), (0.3, dict(R=(0.52, -0.44, 0.1), tr=0.3, x=0.2, y=-0.08, roll=0.18, h=-0.22, up=0.78)),
    (0.36, dict(R=(0.58, -0.46, 0.1), tr=0.0)), (0.48, dict(R=(0.62, -0.04, 0.05), tr=-0.1, x=0.28, y=-0.02, roll=0.0, h=0.2, up=0.8)), (0.64, dict(R=(0.66, -0.12, 0), tr=0, x=0.42, y=0.06, roll=-0.08, h=0.45, L=(0.05, 0.14, 0))),
    (0.82, dict(L=(0.78, 0.42, 0.14), x=0.78, y=0.22)), (0.98, dict(L=(1.25, 0.6, 0), x=1.08, y=0.38, roll=0, R=(0.85, 0.0, 0.12))), (1.14, dict(R=(1.65, 0.48, 0), x=1.45, y=0.52, h=0.35, up=0.86))],
    [(0, (0.78, -0.12, 0)), (0.16, "c0"), (0.33, "c1"), (0.48, "c2"), (0.8, (1.55, 0.6, 0)), (1.14, (2.1, 0.8, 0))], [(0.16, "R"), (0.33, "R"), (0.48, "R")])
move("roulette", [
    (0, dict(L=(0, 0.14, 0), R=(-0.1, -0.14, 0.03), up=0.85, bL=0.6, bR=0.6)), (0.18, dict(R=(0.42, -0.06, 0.26), x=0.16, up=0.82)), (0.32, dict(R=(0.18, -0.08, 0.24), h=0.5, x=0.2, up=0.82)),
    (0.46, dict(R=(0.3, -0.25, 0), h=1.5, x=0.24, y=0.0, L=(0.02, 0.14, 0.06))), (0.62, dict(L=(0.42, 0.18, 0.26), h=2.7, x=0.36, y=-0.02, bL=0.8, bR=0.8)), (0.76, dict(L=(0.72, 0.14, 0.24), h=3.8, x=0.5, y=0.0, R=(0.3, -0.25, 0))),
    (0.92, dict(L=(0.9, 0.28, 0), h=5.0, x=0.74, y=0.06, R=(0.5, -0.12, 0.1))), (1.08, dict(R=(1.35, -0.06, 0), h=5.95, x=1.12, y=0.08, L=(1.0, 0.24, 0.1))), (1.24, dict(L=(1.75, 0.2, 0), h=6.283, x=1.5, y=0.07, bL=0.35, bR=0.35))],
    [(0, (0.62, -0.06, 0)), (0.18, (0.62, -0.06, 0)), (0.34, (0.3, -0.04, 0)), (0.6, (0.44, 0.16, 0)), (0.78, (0.85, 0.12, 0)), (1.0, (1.6, 0.06, 0)), (1.24, (2.05, 0.04, 0))])
move("rabona", [
    (0, dict(L=(0, 0.14, 0), R=(-0.35, -0.13, 0.04), up=0.85)), (0.2, dict(L=(0.48, -0.02, 0), R=(-0.05, -0.2, 0.3), tr=0.8, x=0.3, y=0.0, h=0.12, bL=1.0, bR=1.0, up=0.8)), (0.34, dict(R=(0.12, -0.02, 0.24), x=0.38, up=0.78, lean=-0.02)),
    (0.46, dict(R=(0.4, 0.26, 0.06), tr=0.2, x=0.4, y=-0.02, up=0.75, roll=0.12)), (0.6, dict(R=(0.62, 0.36, 0.2), x=0.44, up=0.79)), (0.85, dict(R=(0.72, -0.16, 0), tr=0, x=0.6, y=-0.02, roll=0, up=0.86, bL=0.4, bR=0.4, h=0, lean=0.1))],
    [(0, "c0"), (0.46, "c0")], [(0.46, "R")], out=(0.46, 17, 0.4, 0.35))
move("rainbow_flick", [
    (0, dict(L=(0.35, 0.05, 0), R=(-0.12, -0.12, 0), up=0.83, x=0.12)), (0.2, dict(R=(-0.02, -0.02, 0.06), L=(0.35, 0.05, 0), x=0.18, lean=0.25, up=0.8)), (0.34, dict(R=(0.1, -0.03, 0.2), L=(0.4, 0.05, 0.05), tl=0.6, x=0.26)),
    (0.46, dict(L=(0.1, 0.05, 0.42), tl=1.3, R=(0.42, -0.12, 0), x=0.36, up=0.86, lean=0.35, bL=0.8, bR=0.8)), (0.62, dict(L=(0.5, 0.12, 0.2), tl=0.5, x=0.62, R=(0.42, -0.12, 0))), (0.78, dict(L=(1.05, 0.12, 0), tl=0, x=0.95, lean=0.2, R=(0.7, -0.12, 0.14))), (0.94, dict(R=(1.6, -0.12, 0), x=1.4)), (1.1, dict(L=(2.0, 0.12, 0.05), x=1.75, bL=0.4, bR=0.4))],
    [(0, (0.14, 0.02, 0)), (0.3, (0.16, 0.02, 0.06)), (0.46, (-0.05, 0.04, 0.42)), (0.7, (0.7, 0.05, 1.75)), (0.9, (1.6, 0.05, 1.7)), (1.1, (2.4, 0.05, 0.9))])
move("change_of_pace", [
    (0, dict(L=(0.1, 0.13, 0), R=(-0.2, -0.13, 0.02), up=0.87, lean=0.02)), (0.3, dict(R=(0.35, -0.13, 0), x=0.22, lean=-0.04, up=0.85)), (0.48, dict(R=(0.35, -0.13, 0), L=(0.4, 0.12, 0.12), x=0.42, lean=0.35, up=0.8, sR=1.0, sL=-1.0)),
    (0.62, dict(L=(0.95, 0.11, 0.02), tl=0.3, x=0.78, lean=0.5, R=(0.42, -0.13, 0.05))), (0.68, dict(L=(1.05, 0.11, 0), tl=0, x=0.92)), (0.86, dict(R=(1.55, -0.1, 0.22), x=1.45, sR=-1.1, sL=1.1, L=(1.05, 0.11, 0.06), up=0.84)), (0.98, dict(R=(2.0, -0.1, 0), x=1.85, L=(1.4, 0.1, 0.3))), (1.18, dict(L=(2.9, 0.1, 0), x=2.65, R=(2.1, -0.1, 0.25), sR=1.1, sL=-1.1))],
    [(0, (0.55, 0.05, 0)), (0.4, (0.95, 0.07, 0)), (0.62, "c0"), (0.85, (2.4, 0.06, 0)), (1.18, (3.6, 0.04, 0))], [(0.62, "L")])

# ---------- in the air
JUMP = [(0, dict(L=(-0.55, 0.12, 0), R=(-0.2, -0.12, 0.12), x=-0.4, up=0.84, lean=0.15)), (0.16, dict(R=(0.12, -0.12, 0), x=-0.08, up=0.76, sL=-0.9, sR=-0.9, L=(-0.5, 0.12, 0.06)))]
move("header", JUMP + [
    (0.3, dict(L=(0.1, 0.12, 0.38), R=(0.12, -0.12, 0.1), tr=0.8, tl=0.6, x=0.08, up=1.0, sL=1.2, sR=1.1, bL=0.8, bR=0.8, lean=-0.15)), (0.42, dict(L=(-0.12, 0.13, 0.55), R=(-0.05, -0.13, 0.36), x=0.18, up=1.2, lean=-0.25)),
    (0.52, dict(L=(-0.05, 0.13, 0.58), R=(0.02, -0.13, 0.42), x=0.25, up=1.22, lean=0.32, sL=0.2, sR=0.2, hx=0.3)), (0.7, dict(L=(0.2, 0.14, 0.2), R=(0.25, -0.13, 0.16), up=1.02, x=0.33, lean=0.25)), (0.82, dict(L=(0.28, 0.16, 0), R=(0.38, -0.16, 0), tl=0, tr=0, up=0.8, x=0.36, hx=0)), (1.0, dict(up=0.87, x=0.38, lean=0.1, bL=0.35, bR=0.35))],
    [(0, (3.4, 0, 1.4)), (0.27, (1.9, 0, 2.05)), (0.52, "c0")], [(0.52, "HD")], out=(0.52, 15, -0.12, 0))
move("diving_header", [
    (0, dict(L=(0, 0.12, 0), R=(-0.4, -0.12, 0.1), up=0.84, lean=0.3)), (0.16, dict(R=(0.4, -0.12, 0), x=0.3, up=0.72, lean=0.6, sL=1.2, sR=1.2)), (0.32, dict(L=(0.1, 0.12, 0.42), R=(0.42, -0.12, 0.2), x=0.85, up=0.68, pitch=0.75, lean=0.4, tl=1.0, tr=1.0, sL=1.6, sR=1.6, bL=0.7, bR=0.7)),
    (0.44, dict(L=(0.42, 0.12, 0.54), R=(0.48, -0.12, 0.46), x=1.25, up=0.62, pitch=1.15, lean=0.2)), (0.62, dict(L=(0.95, 0.12, 0.42), R=(1.0, -0.12, 0.34), x=1.75, up=0.32, pitch=1.4, sL=2.4, sR=2.4)), (0.78, dict(L=(1.25, 0.14, 0.14), R=(1.25, -0.14, 0.1), x=2.05, up=0.15, pitch=1.5, lean=0.05)), (1.0, dict(x=2.2, L=(1.38, 0.14, 0.08), R=(1.38, -0.14, 0.06)))],
    [(0, (4.6, 0, 1.2)), (0.44, "c0")], [(0.44, "HD", 0.05, 0, -0.12)], out=(0.44, 14, -0.05, 0.15))
move("bicycle_kick", [
    (0, dict(h=0, L=(0.1, 0.13, 0), R=(-0.1, -0.13, 0), up=0.72, lean=0.2, sL=-0.9, sR=-0.9)), (0.2, dict(L=(0.35, 0.13, 0.72), R=(-0.02, -0.13, 0.12), x=-0.05, up=1.05, pitch=-0.5, sL=1.3, sR=1.3, bL=0.6, bR=0.6, lean=0.0, tl=0.2, tr=0.6)),
    (0.34, dict(L=(0.3, 0.13, 1.35), R=(0.1, -0.13, 0.7), x=-0.25, up=1.3, pitch=-1.2, sL=0.2, sR=0.2, bL=1.0, bR=1.0)), (0.46, dict(L=(0.1, 0.13, 1.05), R=(0.02, -0.1, 2.08), tr=-0.3, x=-0.35, up=1.35, pitch=-1.6, lean=0.15)),
    (0.6, dict(L=(0.15, 0.13, 0.9), R=(-0.25, -0.1, 1.85), x=-0.42, up=1.0, pitch=-1.75)), (0.8, dict(L=(0.12, 0.14, 0.3), R=(0.1, -0.14, 0.55), x=-0.5, up=0.2, pitch=-1.5, bL=1.2, bR=1.2)), (1.0, dict(L=(0.15, 0.14, 0.02), R=(0.2, -0.14, 0.05), up=0.13, pitch=-1.45))],
    [(0, (1.6, 0, 2.4)), (0.46, "c0")], [(0.46, "R")], out=(0.46, 20, -0.02, 3.14))

# ---------- defending
move("jockey", [
    (0, dict(L=(0.1, 0.3, 0), R=(-0.1, -0.22, 0), h=0.5, look=-0.45, up=0.74, lean=0.28, bL=0.8, bR=0.8, sL=0.3, sR=0.2)), (0.16, dict(R=(-0.35, -0.2, 0.05), x=-0.14, up=0.75)), (0.26, dict(R=(-0.5, -0.18, 0), x=-0.22)), (0.42, dict(L=(-0.2, 0.3, 0.05), x=-0.34, up=0.75)), (0.52, dict(L=(-0.32, 0.32, 0), x=-0.42, up=0.74)), (0.68, dict(R=(-0.78, -0.2, 0.05), x=-0.55)), (0.78, dict(R=(-0.92, -0.18, 0), x=-0.64)), (0.94, dict(L=(-0.62, 0.3, 0.05), x=-0.76)), (1.04, dict(L=(-0.74, 0.3, 0), x=-0.84))])
move("standing_tackle", [
    (0, dict(L=(0, 0.16, 0), R=(-0.15, -0.16, 0), up=0.78, lean=0.25, bL=0.7, bR=0.7)), (0.18, dict(L=(0.38, 0.2, 0), R=(0.1, -0.16, 0.08), tr=-0.2, x=0.26, up=0.74, lean=0.3)), (0.34, dict(R=(0.78, -0.08, 0.05), tr=-0.35, x=0.46, up=0.7, lean=0.2, sL=0.9, sR=-0.5)),
    (0.52, dict(R=(0.86, -0.1, 0.05), x=0.54, up=0.7)), (0.72, dict(R=(1.02, -0.14, 0), tr=0, x=0.74, up=0.78, L=(0.42, 0.18, 0.04))), (0.92, dict(L=(1.25, 0.14, 0), x=1.08, up=0.84, lean=0.15, bL=0.4, bR=0.4))],
    [(0, (1.35, -0.08, 0)), (0.34, "c0"), (0.52, "c0"), (0.92, (1.85, -0.05, 0))], [(0.34, "R")])
move("slide_tackle", [
    (0, dict(L=(0, 0.13, 0), R=(-0.4, -0.13, 0.08), up=0.83, lean=0.25)), (0.18, dict(L=(0.0, 0.13, 0), R=(0.35, -0.13, 0.06), x=0.3, up=0.62, lean=-0.15, sL=-0.9, sR=1.0, bL=0.6, bR=0.8)),
    (0.36, dict(L=(0.72, 0.2, 0.05), R=(1.5, -0.1, 0.05), tr=-0.5, x=0.8, up=0.24, lean=-0.75, sL=-1.2, eL=0.2, bL=0.45)), (0.52, dict(L=(1.3, 0.2, 0.04), R=(2.12, -0.1, 0.04), x=1.35, up=0.18, lean=-0.85)), (0.8, dict(L=(1.72, 0.2, 0.04), R=(2.52, -0.1, 0.04), x=1.74, up=0.17, lean=-0.8)), (1.0, dict(x=1.8, L=(1.78, 0.2, 0.03), R=(2.58, -0.1, 0.03), lean=-0.65))],
    [(0, (2.9, -0.1, 0)), (0.52, "c0"), (0.75, (4.1, -0.7, 0)), (1.0, (4.9, -1.05, 0))], [(0.52, "R")])
m = MOVES["slide_tackle"]
MOVES["slide_finish"] = Move("slide_finish", [(t, m.key(t)) for t in m.T], [(0, (3.3, 0.5, 0)), (0.52, "c0")], [(0.52, "R")], out=(0.52, 14, 0.08, 0.25))
move("interception", [
    (0, dict(L=(0, 0.16, 0), R=(-0.05, -0.16, 0), up=0.76, lean=0.28, look=0.3)), (0.18, dict(R=(0.2, -0.3, 0.1), x=0.12, y=-0.12, h=-0.35, look=0)), (0.36, dict(R=(0.62, -0.62, 0.05), tr=0.0, x=0.34, y=-0.36, up=0.7, bL=0.9, bR=0.7, L=(0.05, 0.05, 0))), (0.52, dict(R=(0.68, -0.66, 0), x=0.5, y=-0.48, L=(0.1, 0.0, 0.05))), (0.72, dict(L=(0.95, -0.55, 0), x=0.82, y=-0.6, h=-0.2, up=0.82)), (0.9, dict(R=(1.4, -0.8, 0), x=1.2, y=-0.7, bL=0.4, bR=0.4))],
    [(0, (2.0, 2.0, 0)), (0.36, "c0"), (0.6, (1.35, -0.72, 0)), (0.9, (1.85, -0.8, 0))], [(0.36, "R")])
move("block", [
    (0, dict(L=(0, 0.16, 0), R=(0, -0.16, 0), up=0.78, lean=0.2)), (0.16, dict(R=(0.4, -0.18, 0.06), x=0.18, up=0.68, sL=-0.6, sR=-0.6, bL=0.25, bR=0.25)), (0.3, dict(R=(0.78, -0.16, 0.14), tr=-0.5, x=0.32, up=0.55, lean=-0.1, roll=0.12, h=0.2)), (0.5, dict(R=(0.76, -0.16, 0.05), up=0.5)), (0.85, dict(R=(0.5, -0.18, 0), tr=0, x=0.26, up=0.78, roll=0, h=0, lean=0.15))],
    [(0, (4.6, -0.12, 0.1)), (0.3, "c0"), (0.55, (2.0, -1.1, 0.5)), (0.85, (2.7, -1.9, 0))], [(0.3, "R")])
kick("clearance", swing=0.42, height=0.12, follow=(1.15, 0.7), lean=(0.05, -0.2, -0.15), power=25, up=0.7, steps=2, toe=0.4, ball_from=(1.8, -0.1, 0.4))

# ---------- movement and signals between players
move("scan", [(0, dict(up=0.84, L=(0, 0.16, 0), R=(-0.1, -0.16, 0), look=0)), (0.2, dict(look=1.35, h=0.12)), (0.42, dict(look=1.35)), (0.62, dict(look=-1.35, h=-0.12)), (0.86, dict(look=-1.35)), (1.05, dict(look=0, h=0))])
move("point_and_call", [(0, dict(look=0.4)), (0.25, dict(sR=1.55, eR=0.05, bR=0.35, sL=0.3)), (0.7, dict(sR=1.5, bR=0.45)), (1.0, dict(sR=0.15, eR=0.7, bR=0.32, look=0))])
move("clap", [(0, dict(HL=(0.42, 0.16, 1.35), HR=(0.42, -0.16, 1.35))), (0.14, dict(HL=(0.44, 0.02, 1.38), HR=(0.44, -0.02, 1.38))), (0.28, dict(HL=(0.42, 0.16, 1.35), HR=(0.42, -0.16, 1.35)))], loop=True)
move("throw_in", [
    (0, dict(L=(0.12, 0.13, 0), R=(-0.12, -0.13, 0), HL=(0.2, 0.13, 1.72), HR=(0.2, -0.13, 1.72), up=0.86, lean=0.0)), (0.35, dict(HL=(-0.28, 0.13, 1.68), HR=(-0.28, -0.13, 1.68), lean=-0.28, up=0.82, x=-0.02)), (0.52, dict(HL=(0.12, 0.13, 1.86), HR=(0.12, -0.13, 1.86), lean=0.05, up=0.88, x=0.05)),
    (0.62, dict(HL=(0.42, 0.13, 1.7), HR=(0.42, -0.13, 1.7), lean=0.22)), (0.85, dict(HL=(0.62, 0.15, 1.2), HR=(0.62, -0.15, 1.2), lean=0.3, x=0.08, R=(-0.12, -0.13, 0))), (1.1, dict(HL=(0.3, 0.25, 0.95), HR=(0.3, -0.25, 0.95), lean=0.1, x=0.05))],
    [(0, "c0"), (0.35, "c1"), (0.52, "c2"), (0.6, "c3")], [(0, "HS"), (0.35, "HS", -0.06), (0.52, "HS"), (0.6, "HS")], out=(0.6, 13, 0.32, 0))

# ---------- goalkeeper
SET = dict(L=(0, 0.24, 0), R=(0, -0.24, 0), up=0.77, lean=0.34, HL=(0.34, 0.3, 1.0), HR=(0.34, -0.3, 1.0))
move("gk_set", [(0, SET), (0.25, dict(up=0.73)), (0.5, dict(up=0.77))], loop=True)
move("gk_catch_low", [
    (0, SET), (0.25, dict(R=(-0.08, -0.2, 0.0), up=0.62, lean=0.55, HL=(0.36, 0.08, 0.4), HR=(0.36, -0.08, 0.4))), (0.42, dict(up=0.5, lean=0.8, x=0.06, HL=(0.42, 0.07, 0.17), HR=(0.42, -0.07, 0.17), R=(-0.25, -0.18, 0.02), tr=0.8)),
    (0.65, dict(up=0.56, lean=0.55, HL=(0.3, 0.1, 0.7), HR=(0.3, -0.1, 0.7))), (0.95, dict(up=0.86, lean=0.12, R=(-0.1, -0.15, 0), tr=0, HL=(0.27, 0.1, 1.16), HR=(0.27, -0.1, 1.16)))],
    [(0, (5, 0, 0)), (0.42, "c0"), (0.65, "c1"), (0.95, "c2")], [(0.42, "HS"), (0.65, "HS"), (0.95, "HS")])
move("gk_catch_high", [
    (0, SET), (0.18, dict(up=0.68, L=(0.1, 0.18, 0), HL=(0.0, 0.3, 0.8), HR=(0.0, -0.3, 0.8))), (0.36, dict(up=1.02, x=0.18, R=(0.2, -0.13, 0.42), L=(0.12, 0.13, 0.12), tl=0.9, tr=0.5, HL=(0.24, 0.13, 1.9), HR=(0.24, -0.13, 1.9), lean=0.05)),
    (0.48, dict(up=1.14, x=0.26, R=(0.36, -0.13, 0.62), L=(0.2, 0.13, 0.24), HL=(0.26, 0.11, 2.14), HR=(0.26, -0.11, 2.14))), (0.68, dict(up=0.98, x=0.36, R=(0.42, -0.13, 0.2), L=(0.32, 0.13, 0.1), HL=(0.26, 0.1, 1.5), HR=(0.26, -0.1, 1.5))), (0.82, dict(up=0.8, x=0.4, R=(0.48, -0.16, 0), L=(0.34, 0.16, 0), tl=0, tr=0, HL=(0.25, 0.1, 1.12), HR=(0.25, -0.1, 1.12), lean=0.2)), (1.0, dict(up=0.87))],
    [(0, (4, 0, 1.4)), (0.26, (1.95, 0, 2.0)), (0.48, "c0"), (0.68, "c1"), (0.82, "c2"), (1.0, "c3")], [(0.48, "HS"), (0.68, "HS"), (0.82, "HS"), (1.0, "HS")])
move("gk_punch", [
    (0, SET), (0.18, dict(up=0.68, HL=(0.15, 0.12, 1.1), HR=(0.15, -0.12, 1.1), L=(0.1, 0.18, 0))), (0.36, dict(up=1.02, x=0.2, R=(0.2, -0.13, 0.42), L=(0.12, 0.13, 0.12), tl=0.9, tr=0.5, HL=(0.2, 0.06, 1.65), HR=(0.2, -0.06, 1.65))), (0.48, dict(up=1.12, x=0.3, R=(0.34, -0.13, 0.6), L=(0.2, 0.13, 0.26), HL=(0.46, 0.05, 2.0), HR=(0.46, -0.05, 2.0), lean=0.15)),
    (0.68, dict(up=0.98, x=0.42, R=(0.44, -0.13, 0.2), L=(0.34, 0.13, 0.1), HL=(0.5, 0.2, 1.6), HR=(0.5, -0.2, 1.6))), (0.84, dict(up=0.8, x=0.46, R=(0.52, -0.16, 0), L=(0.38, 0.16, 0), tl=0, tr=0, HL=(0.34, 0.3, 1.0), HR=(0.34, -0.3, 1.0))), (1.0, dict(up=0.8))],
    [(0, (4, 0.2, 1.5)), (0.27, (2.0, 0.1, 2.1)), (0.48, "c0")], [(0.48, "HS", 0.05)], out=(0.48, 14, 0.45, 0.3))


def dive(name, top, side=1):
    """To the goalkeeper's left. top = height of the hands: 0.35 low by the post, 1.75 under the bar."""
    hi = top > 0.9
    u = 0.98 if hi else 0.52
    z = lambda k: max(0.02, u + k)
    move(name, [
        (0, SET), (0.14, dict(L=(0.04, 0.5, 0), y=0.16, up=0.64, HL=(0.3, 0.45, 0.8), HR=(0.3, 0.0, 0.8))),
        (0.3, dict(y=0.68, up=u * 0.86, roll=-0.75 if hi else -1.0, lean=0.12, L=(0.0, 0.46, 0.04), R=(0.05, -0.05, z(-0.55) + 0.05), tl=0.9, HL=(0.14, 1.05, top * 0.8 + 0.1), HR=(0.18, 0.98, top * 0.85 + 0.2))),
        (0.46, dict(y=1.22, up=u, roll=-1.15 if hi else -1.38, L=(0.0, 0.46, z(-0.42)), R=(0.12, 0.5, z(-0.2) + 0.14), HL=(0.12, 1.02 if hi else 1.1, top), HR=(0.15, 0.98 if hi else 1.07, top + 0.12))),
        (0.66, dict(y=1.62, up=0.4 if hi else 0.2, roll=-1.45, L=(0.0, 0.82, 0.14), R=(0.14, 0.86, 0.34), HL=(0.12, 1.12, 0.3), HR=(0.15, 1.08, 0.42))),
        (0.84, dict(y=1.82, up=0.17, roll=-1.5, L=(0.02, 1.02, 0.04), R=(0.16, 1.1, 0.2), HL=(0.14, 1.12, 0.16), HR=(0.17, 1.08, 0.28))), (1.05, dict(y=1.86))],
        [(0, (6, 1.6, 0.1)), (0.46, "c0")], [(0.46, "HS", 0.04)], out=(0.46, 9, 0.2, 1.45))


dive("gk_dive_low", 0.24)
dive("gk_dive_high", 1.75)
move("gk_spread", [
    (0, SET), (0.2, dict(L=(0.35, 0.3, 0), R=(0.1, -0.25, 0.06), x=0.24, up=0.66)), (0.4, dict(R=(0.85, -0.55, 0.05), tr=-0.4, L=(0.35, 0.3, 0.02), x=0.52, up=0.44, lean=0.08, HL=(0.3, 0.8, 0.75), HR=(0.35, -0.75, 0.7))), (0.62, dict(R=(0.95, -0.6, 0.05), x=0.6, up=0.36, L=(0.28, 0.34, 0.03), tl=0.8, HL=(0.35, 0.78, 0.55), HR=(0.4, -0.72, 0.5))), (0.95, dict(up=0.38))],
    [(0, (3.4, -0.4, 0)), (0.4, "c0"), (0.62, (1.9, -1.3, 0)), (0.95, (2.6, -2.2, 0))], [(0.4, "R")])
move("gk_throw", [
    (0, dict(L=(0.05, 0.15, 0), R=(-0.1, -0.15, 0), HR=(0.2, -0.2, 1.1), HL=(0.24, 0.12, 1.1), up=0.86)), (0.3, dict(R=(-0.38, -0.18, 0), x=-0.18, h=-0.6, HR=(-0.38, -0.38, 1.1), HL=(0.5, 0.2, 1.35), lean=-0.1, up=0.82)), (0.46, dict(L=(0.38, 0.14, 0), x=0.0, HR=(-0.28, -0.34, 1.6), HL=(0.5, 0.25, 1.3), h=-0.3)),
    (0.58, dict(tr=0.7, x=0.1, up=0.8, HR=(0.16, -0.2, 1.84), h=0.1, lean=0.12, HL=(0.3, 0.3, 1.1))), (0.66, dict(tr=0.9, R=(-0.3, -0.17, 0.05), HR=(0.4, -0.12, 1.6), h=0.2, x=0.2, lean=0.25)), (0.85, dict(HR=(0.42, 0.1, 1.0), HL=(0.1, 0.35, 0.95), R=(0.2, -0.15, 0.1), tr=0.3, x=0.36)), (1.02, dict(R=(0.62, -0.15, 0), tr=0, x=0.5, h=0, lean=0.12))],
    [(0, "c0"), (0.3, "c1"), (0.46, "c2"), (0.62, "c3")], [(0, "RH"), (0.3, "RH", -0.08), (0.46, "RH", -0.08), (0.62, "RH")], out=(0.62, 17, 0.16, 0))
move("gk_roll", [
    (0, dict(HR=(0.25, -0.18, 1.05), HL=(0.25, 0.1, 1.05))), (0.28, dict(HR=(-0.4, -0.24, 0.85), HL=(0.35, 0.3, 1.0), L=(0.32, 0.15, 0), x=0.16, up=0.72, lean=0.45, R=(-0.12, -0.15, 0.0))), (0.5, dict(HR=(0.28, -0.2, 0.2), x=0.26, up=0.52, lean=0.85, R=(-0.2, -0.15, 0.02), tr=0.8)), (0.7, dict(HR=(0.6, -0.12, 0.75), up=0.62, lean=0.6)), (1.0, dict(HR=(0.25, -0.25, 0.9), up=0.86, lean=0.12, R=(0.25, -0.15, 0), tr=0, x=0.3))],
    [(0, "c0"), (0.28, "c1"), (0.5, "c2")], [(0, "RH"), (0.28, "RH"), (0.5, "RH")], out=(0.5, 9, 0, 0))
move("gk_punt", [
    (0, dict(HL=(0.36, 0.1, 1.05), HR=(0.36, -0.1, 1.05))), (0.24, dict(R=(0.35, -0.13, 0), x=0.22, up=0.85)), (0.42, dict(L=(0.92, 0.13, 0), R=(0.28, -0.16, 0.32), tr=0.9, x=0.62, HL=(0.5, 0.45, 1.25), HR=(0.45, -0.35, 1.0), lean=0.05)), (0.56, dict(R=(1.3, -0.1, 0.32), tr=0.45, x=0.86, lean=-0.15, up=0.88, HR=(-0.1, -0.5, 1.1))), (0.72, dict(R=(1.55, -0.02, 1.0), x=0.98, lean=-0.12, up=0.9)), (1.0, dict(R=(1.55, -0.13, 0), tr=0, x=1.22, up=0.85, lean=0.1, HL=(0.2, 0.3, 0.95), HR=(0.2, -0.3, 0.95)))],
    [(0, "c0"), (0.3, "c1"), (0.56, "c2")], [(0, "HS"), (0.3, "HS", 0.05, 0, -0.1), (0.56, "R")], out=(0.56, 26, 0.72, 0))


# ---------- fouls and falls.  Every fall ends on his feet again, so the run can go on
def quiet(name, src, **k):
    "the same body movement without a ball: a challenge that misses it"
    m = MOVES[src]
    MOVES[name] = Move(name, [(t, m.key(t)) for t in m.T])


quiet("late_tackle", "standing_tackle")
quiet("slide_foul", "slide_tackle")
STAND = dict(lean=0.1, pitch=0, roll=0, h=0, up=0.87, tl=0, tr=0, sL=0.2, sR=0.15, eL=0.6, eR=0.6, bL=0.32, bR=0.32, HL=None, HR=None, hs=0, hx=0)
move("trip_fall", [
    (0, dict(L=(0, 0.12, 0), R=(-0.45, -0.12, 0.15), up=0.84, lean=0.25)), (0.14, dict(R=(-0.12, -0.12, 0.2), x=0.24, lean=0.45, sL=0.9, sR=0.9, bL=0.6, bR=0.6)), (0.3, dict(L=(0.12, 0.12, 0.14), R=(0.12, -0.12, 0.26), tl=0.8, tr=0.8, x=0.62, up=0.7, lean=0.55, pitch=0.35, sL=1.5, sR=1.6)),
    (0.46, dict(L=(0.32, 0.13, 0.22), R=(0.34, -0.13, 0.3), x=1.02, up=0.46, pitch=0.95, lean=0.35, sL=1.9, sR=2.0)), (0.6, dict(L=(0.46, 0.14, 0.16), R=(0.48, -0.14, 0.24), x=1.3, up=0.25, pitch=1.36, lean=0.15, sL=2.4, sR=2.5)), (0.8, dict(L=(0.56, 0.14, 0.09), R=(0.56, -0.14, 0.09), x=1.44, up=0.17, pitch=1.5, lean=0.0)),
    (1.2, dict(sL=2.1, sR=2.2)), (1.55, dict(L=(0.7, 0.14, 0.09), R=(0.86, -0.15, 0.1), up=0.44, pitch=0.9, lean=0.2, sL=1.5, sR=1.5)), (1.9, dict(L=(0.88, 0.14, 0.07), R=(1.62, -0.16, 0), tr=0, up=0.54, x=1.4, pitch=0.25, lean=0.5, sL=0.7, sR=0.6)), (2.3, dict(L=(1.3, 0.14, 0), tl=0, x=1.5, up=0.8, pitch=0, lean=0.25)), (2.5, dict(x=1.52, **STAND))])
SHIN = dict(HL=(0.42, 0.02, 0.62), HR=(0.44, -0.12, 0.58))
move("fall_hurt", [
    (0, dict(L=(0, 0.12, 0), R=(-0.4, -0.12, 0.12), up=0.84, lean=0.2)), (0.16, dict(R=(0.4, -0.12, 0.12), L=(0.16, 0.12, 0.1), x=0.2, up=0.78, lean=-0.1, pitch=-0.3, sL=1.0, sR=1.2, bL=0.9, bR=0.9)), (0.36, dict(R=(0.95, -0.14, 0.32), L=(0.8, 0.13, 0.22), x=0.42, up=0.44, pitch=-0.95, sL=0.4, sR=0.4)),
    (0.56, dict(R=(1.2, -0.14, 0.2), L=(1.1, 0.14, 0.14), x=0.62, up=0.15, pitch=-1.4, sL=0.2, sR=0.2, bL=1.1, bR=1.1, lean=0)), (0.85, dict(R=(1.1, -0.12, 0.5), L=(1.2, 0.14, 0.05), x=0.66, pitch=-1.25, HL=(0.5, 0.0, 0.42), HR=(0.52, -0.16, 0.38))),
    (1.2, dict(roll=0.45, pitch=-1.15, R=(1.05, 0.0, 0.46), hx=0.3)), (1.6, dict(roll=-0.35, R=(1.08, -0.2, 0.5))), (2.0, dict(roll=0.35, R=(1.05, -0.02, 0.46))), (2.4, dict(roll=-0.05, pitch=-0.95, R=(1.12, -0.14, 0.3))), (2.8, dict(roll=0, pitch=-0.3, lean=0.35, R=(1.2, -0.14, 0.02), L=(1.24, 0.16, 0), hx=0.2, HL=(0.36, 0.06, 0.36), HR=(0.4, -0.12, 0.3))),
    (3.3, dict(pitch=-0.25)), (3.7, dict(L=(0.78, 0.16, 0), R=(0.98, -0.15, 0), up=0.4, x=0.66, pitch=0.0, lean=0.9, HL=(0.3, 0.32, 0.4), HR=(0.3, -0.32, 0.4))), (4.05, dict(R=(0.86, -0.15, 0), x=0.74, up=0.76, lean=0.4, HL=(0.2, 0.34, 0.72), HR=(0.2, -0.34, 0.72))), (4.35, {**STAND, "x": 0.76, "HL": (0.1, 0.34, 0.9), "HR": (0.1, -0.34, 0.9)})])
move("knocked_down", [
    (0, dict(L=(0, 0.14, 0), R=(-0.3, -0.13, 0.08), up=0.84, lean=0.15, HL=(0.2, 0.4, 0.95), HR=(0.15, -0.36, 0.95))), (0.15, dict(L=(0.12, 0.3, 0), R=(0.1, -0.1, 0.12), x=0.18, y=0.14, up=0.78, roll=-0.4, HL=(0.3, 0.62, 0.8), HR=(0.2, -0.1, 1.2))), (0.34, dict(L=(0.24, 0.42, 0.06), R=(0.3, 0.1, 0.26), x=0.34, y=0.55, up=0.45, roll=-1.05, HL=(0.3, 0.72, 0.3), HR=(0.4, 0.3, 0.75))),
    (0.52, dict(L=(0.36, 0.34, 0.07), R=(0.42, 0.24, 0.28), x=0.42, y=0.92, up=0.18, roll=-1.42, HL=(0.36, 0.7, 0.09), HR=(0.42, 0.42, 0.3))), (0.8, dict(L=(0.42, 0.36, 0.06), R=(0.5, 0.3, 0.22), y=1.0, up=0.17, roll=-1.46, lean=0.3, HR=(0.4, 0.62, 0.16))), (1.3, dict(lean=0.4)), (1.7, dict(L=(0.5, 0.62, 0.06), R=(0.58, 0.62, 0.07), up=0.4, roll=-0.7, lean=0.6, HL=(0.45, 0.5, 0.1), HR=(0.45, 0.05, 0.16))),
    (2.05, dict(L=(0.36, 1.14, 0), R=(0.52, 0.86, 0), up=0.66, roll=-0.1, lean=0.6, HL=(0.35, 0.3, 0.6), HR=(0.35, -0.3, 0.6))), (2.4, {**STAND, "x": 0.44, "y": 1.0, "HL": (0.06, 0.3, 0.84), "HR": (0.06, -0.3, 0.84)})])
move("push", [(0, dict(L=(0.1, 0.13, 0), R=(-0.2, -0.13, 0))), (0.18, dict(HL=(0.2, 0.16, 1.25), HR=(0.2, -0.16, 1.25), lean=0.0, up=0.84)), (0.34, dict(HL=(0.58, 0.14, 1.32), HR=(0.58, -0.14, 1.32), lean=0.32, x=0.1)), (0.6, dict(HL=(0.35, 0.25, 1.1), HR=(0.35, -0.25, 1.1), lean=0.15)), (0.85, dict(HL=(0.12, 0.32, 0.92), HR=(0.12, -0.32, 0.92), lean=0.08, up=0.87))])
move("shirt_pull", [(0, dict(L=(0.05, 0.14, 0), R=(-0.3, -0.13, 0.05), up=0.84)), (0.25, dict(R=(0.4, -0.14, 0), x=0.2, HR=(0.58, -0.05, 1.2), lean=0.25)), (0.5, dict(L=(0.6, 0.14, 0), x=0.42, HR=(0.5, -0.05, 1.18), lean=-0.05, up=0.8)), (0.75, dict(R=(0.62, -0.16, 0), x=0.5, HR=(0.42, -0.1, 1.15), lean=-0.12)), (1.0, dict(HR=(0.12, -0.3, 0.92), x=0.52, lean=0.1, up=0.86))])
move("handball", [(0, dict(L=(0, 0.16, 0), R=(-0.05, -0.16, 0), up=0.8)), (0.22, dict(HR=(0.2, -0.58, 1.3), HL=(0.05, 0.5, 1.0), roll=0.1)), (0.4, dict(HR=(0.24, -0.6, 1.34), up=0.78)), (0.8, dict(HR=(0.08, -0.5, 1.15), HL=(0.08, 0.5, 1.15), roll=0, up=0.86))], [(0, (3.6, -0.9, 0.7)), (0.34, "c0"), (0.8, (1.4, -1.9, 0))], [(0.34, "RH")])
move("wall_jump", [(0, dict(L=(0, 0.1, 0), R=(0, -0.1, 0), HL=(0.16, 0.03, 0.82), HR=(0.16, -0.03, 0.82), up=0.85)), (0.2, dict(up=0.72, lean=0.25)), (0.36, dict(up=1.0, L=(0, 0.1, 0.14), R=(0, -0.1, 0.14), tl=0.6, tr=0.6, lean=0.0, look=0.5)), (0.5, dict(up=1.14, L=(-0.06, 0.1, 0.28), R=(-0.06, -0.1, 0.28))), (0.68, dict(up=0.94, L=(0, 0.1, 0.08), R=(0, -0.1, 0.08), tl=0.3, tr=0.3)), (0.8, dict(up=0.76, L=(0, 0.1, 0), R=(0, -0.1, 0), tl=0, tr=0, lean=0.2)), (1.0, dict(up=0.86, lean=0.08, look=0))])
move("head_to_chest", [(0, dict(L=(0.1, 0.13, 0), R=(-0.15, -0.13, 0), lean=0.05)), (0.25, dict(lean=-0.1, up=0.84, HL=(0.05, 0.36, 0.9), HR=(0.05, -0.36, 0.9))), (0.42, dict(R=(0.45, -0.14, 0), x=0.3, lean=0.75, hx=0.5, up=0.76)), (0.7, dict(lean=0.3, hx=0.1, x=0.28)), (1.0, dict(lean=0.08, hx=0, up=0.87))])

# ---------- feelings
WIDE = dict(HL=(0.12, 0.62, 1.3), HR=(0.12, -0.62, 1.3))
DOWN = dict(HL=(0.06, 0.3, 0.84), HR=(0.06, -0.3, 0.84))
move("argue", [(0, DOWN), (0.25, dict(HL=(0.42, 0.36, 1.2), HR=(0.42, -0.36, 1.2), lean=0.2)), (0.5, dict(HL=(0.34, 0.5, 1.12), HR=(0.34, -0.5, 1.12))), (0.75, dict(HL=(0.46, 0.34, 1.25), HR=(0.46, -0.34, 1.25), lean=0.26)), (1.0, dict(HL=(0.34, 0.5, 1.1), HR=(0.34, -0.5, 1.1))), (1.3, dict(HL=(0.4, 0.4, 1.2), HR=(0.4, -0.4, 1.2))), (1.6, dict(lean=0.1, **DOWN))])
move("plead", [(0, DOWN), (0.3, dict(HL=(0.34, 0.03, 1.22), HR=(0.34, -0.03, 1.22), lean=0.15)), (0.55, dict(HL=(0.38, 0.03, 1.1), HR=(0.38, -0.03, 1.1), lean=0.22)), (0.8, dict(HL=(0.34, 0.03, 1.24), HR=(0.34, -0.03, 1.24))), (1.05, dict(HL=(0.38, 0.03, 1.1), HR=(0.38, -0.03, 1.1))), (1.4, dict(lean=0.1, **DOWN))])
move("arms_wide", [(0, DOWN), (0.3, dict(lean=-0.05, **WIDE)), (0.8, dict(HL=(0.1, 0.6, 1.42), HR=(0.1, -0.6, 1.42), lean=-0.12)), (1.4, dict(WIDE)), (1.7, dict(lean=0.1, **DOWN))])
move("fist_pump", [(0, DOWN), (0.22, dict(HR=(0.24, -0.25, 1.72), lean=-0.05, up=0.87)), (0.4, dict(HR=(0.3, -0.24, 1.2), lean=0.2, up=0.8)), (0.62, dict(HR=(0.24, -0.25, 1.74), lean=-0.05, up=0.87)), (0.8, dict(HR=(0.3, -0.24, 1.2), lean=0.2, up=0.8)), (1.1, dict(up=0.87, lean=0.1, **DOWN))])
move("jump_punch", [(0, dict(L=(0, 0.13, 0), R=(-0.3, -0.13, 0.05), up=0.84)), (0.16, dict(R=(0.24, -0.13, 0), x=0.12, up=0.7, lean=0.3, HR=(0.1, -0.3, 0.8), HL=(0.1, 0.3, 0.8))), (0.34, dict(L=(0.16, 0.13, 0.3), R=(0.3, -0.13, 0.1), tl=0.8, tr=0.7, x=0.32, up=1.05, lean=-0.05, HR=(0.12, -0.2, 2.1), HL=(0.12, 0.32, 1.2))), (0.48, dict(L=(0.2, 0.13, 0.52), R=(0.42, -0.13, 0.38), x=0.44, up=1.22, HR=(0.1, -0.18, 2.3))), (0.66, dict(L=(0.42, 0.14, 0.2), R=(0.56, -0.13, 0.14), x=0.56, up=1.0, HR=(0.14, -0.22, 1.95))), (0.8, dict(L=(0.5, 0.16, 0), R=(0.68, -0.15, 0), tl=0, tr=0, x=0.62, up=0.76, lean=0.25, HR=(0.2, -0.3, 1.2), HL=(0.15, 0.32, 1.0))), (1.05, dict(up=0.86, lean=0.1, **DOWN))])
move("knee_slide", [
    (0, dict(L=(0, 0.13, 0), R=(-0.4, -0.13, 0.12), up=0.84, lean=0.2)), (0.16, dict(R=(0.32, -0.16, 0.05), x=0.3, up=0.66, lean=0.05, sL=0.6, sR=0.6, bL=1.0, bR=1.0)), (0.32, dict(L=(0.2, 0.2, 0.08), R=(0.3, -0.2, 0.08), tl=1.4, tr=1.4, x=0.76, up=0.44, lean=-0.2, sL=0.3, sR=0.3, bL=1.7, bR=1.7)),
    (0.6, dict(L=(0.98, 0.24, 0.06), R=(1.0, -0.24, 0.06), x=1.5, up=0.42, lean=-0.34, bL=1.95, bR=1.95, hx=-0.1)), (1.1, dict(L=(1.78, 0.24, 0.06), R=(1.8, -0.24, 0.06), x=2.3)), (1.7, dict(L=(2.1, 0.24, 0.06), R=(2.12, -0.24, 0.06), x=2.62, bL=2.05, bR=2.05)), (2.3, dict(bL=1.85, bR=1.85, lean=-0.25)),
    (2.7, dict(R=(2.95, -0.18, 0), tr=0, x=2.66, up=0.5, lean=0.3, bL=0.8, bR=0.8, hx=0)), (3.05, dict(L=(2.62, 0.16, 0), tl=0, R=(2.95, -0.16, 0), x=2.8, up=0.8, lean=0.3)), (3.3, dict(x=2.8, **STAND))])
move("hug", [(0, DOWN), (0.3, dict(HL=(0.4, 0.42, 1.36), HR=(0.4, -0.42, 1.36), lean=0.05)), (0.55, dict(HL=(0.48, 0.1, 1.36), HR=(0.48, -0.12, 1.3), lean=0.2, hs=0.15)), (1.6, dict(hs=0.22)), (2.0, dict(HL=(0.3, 0.45, 1.2), HR=(0.3, -0.45, 1.2), lean=0.08, hs=0)), (2.3, dict(DOWN))])
move("lift_cup", [(0, dict(HL=(0.34, 0.12, 0.98), HR=(0.34, -0.12, 0.98), lean=0.1)), (0.5, dict(HL=(0.36, 0.12, 1.1), HR=(0.36, -0.12, 1.1), up=0.8, lean=0.2)), (0.85, dict(HL=(0.1, 0.14, 2.02), HR=(0.1, -0.14, 2.02), up=0.9, lean=-0.08, tl=0.25, tr=0.25)), (1.3, dict(HL=(0.1, 0.14, 1.94), HR=(0.1, -0.14, 1.94), up=0.87, tl=0, tr=0)), (1.7, dict(HL=(0.08, 0.14, 2.03), HR=(0.08, -0.14, 2.03), up=0.9, tl=0.25, tr=0.25)), (2.2, dict(HL=(0.1, 0.14, 1.94), HR=(0.1, -0.14, 1.94), up=0.87, tl=0, tr=0)), (3.0, dict(HL=(0.34, 0.12, 1.1), HR=(0.34, -0.12, 1.1), lean=0.1))])
HEAD_H = dict(HL=(0.06, 0.2, 1.66), HR=(0.06, -0.2, 1.66))
move("hands_on_head", [(0, DOWN), (0.35, dict(lean=-0.06, **HEAD_H)), (1.1, dict(lean=0.12, up=0.86, hx=0.15)), (1.8, dict(lean=0.02, hx=0)), (2.2, dict(lean=0.1, **DOWN))])
move("hands_on_hips", [(0, DOWN), (0.4, dict(HL=(0.06, 0.27, 0.98), HR=(0.06, -0.27, 0.98), lean=0.16, hx=0.25)), (1.4, dict(lean=0.2, hx=0.35)), (2.0, dict(hx=0.1)), (2.3, dict(hx=0, **DOWN))])
move("cry", [(0, DOWN), (0.4, dict(HL=(0.26, 0.07, 1.52), HR=(0.26, -0.07, 1.52), lean=0.28, hx=0.35, up=0.85)), *[(0.7 + 0.2 * i, dict(up=0.85 - 0.012 * (i % 2), lean=0.3 + 0.03 * (i % 2))) for i in range(7)], (2.3, dict(HL=(0.2, 0.14, 1.4), HR=(0.2, -0.14, 1.4))), (2.6, dict(hx=0, up=0.87, lean=0.1, **DOWN))])
move("sink_to_knees", [
    (0, dict(L=(0, 0.14, 0), R=(-0.05, -0.14, 0), **DOWN)), (0.35, dict(up=0.66, lean=0.2, x=0.1, L=(-0.05, 0.14, 0), R=(-0.12, -0.14, 0.03), tr=0.6)), (0.65, dict(L=(-0.28, 0.15, 0.06), R=(-0.3, -0.15, 0.06), tl=1.4, tr=1.4, up=0.44, x=0.12, lean=0.3)), (1.0, dict(up=0.4, x=0.02, lean=0.75, hx=0.4, HL=(0.36, 0.2, 0.4), HR=(0.36, -0.2, 0.4))), (2.6, dict(lean=0.82)),
    (3.0, dict(R=(0.3, -0.16, 0), tr=0, up=0.5, lean=0.55, x=0.08, hx=0.1)), (3.35, dict(L=(0.1, 0.15, 0), tl=0, R=(0.3, -0.15, 0), up=0.78, x=0.2, lean=0.3)), (3.6, {**STAND, "x": 0.2, **DOWN})])

# ---------- officials, captains and the bench
move("handshake", [(0, DOWN), (0.3, dict(HR=(0.52, -0.02, 1.1), lean=0.15)), (0.5, dict(HR=(0.52, -0.02, 1.16))), (0.7, dict(HR=(0.52, -0.02, 1.06))), (0.9, dict(HR=(0.52, -0.02, 1.14))), (1.2, dict(lean=0.1, **DOWN))])
move("coin_toss", [(0, DOWN), (0.3, dict(HR=(0.4, -0.12, 1.1), lean=0.14)), (0.45, dict(HR=(0.4, -0.12, 1.36))), (0.8, dict(HR=(0.4, -0.12, 1.12), look=0)), (1.4, dict(HR=(0.4, -0.12, 1.1))), (1.8, dict(DOWN))])
move("hold_board", [(0, dict(HL=(0.3, 0.2, 0.95), HR=(0.3, -0.2, 0.95))), (0.5, dict(HL=(0.12, 0.24, 1.92), HR=(0.12, -0.24, 1.92), lean=0.0)), (3.2, {}), (3.7, dict(HL=(0.3, 0.2, 0.95), HR=(0.3, -0.2, 0.95), lean=0.1))])
move("coach_shout", [(0, DOWN), (0.3, dict(HL=(0.26, 0.12, 1.5), HR=(0.26, -0.12, 1.5), lean=0.22)), (0.9, dict(lean=0.28)), (1.2, dict(HR=(0.56, -0.3, 1.3), HL=(0.1, 0.32, 0.95))), (1.6, dict(HR=(0.6, -0.1, 1.35))), (2.0, dict(lean=0.1, **DOWN))])
move("arms_folded", [(0, DOWN), (0.4, dict(HL=(0.24, -0.12, 1.12), HR=(0.26, 0.12, 1.06), lean=0.04)), (2.4, dict(lean=0.08)), (2.8, dict(DOWN))])


# ---------- running
def ease(k):
    k = min(1, max(0, k))
    return k * k * (3 - 2 * k)


CROUCH = solve({**BASE, "up": 0.55, "lean": 0.6, "L": (0.12, 0.15, 0), "R": (-0.2, -0.15, 0.06)})[0]


def dribble(q, close=0.75, burst=0.35):
    """Ball for a player who runs with it: q has x, y, h, ph (stride phase). One touch every other step."""
    d = close + burst * abs(math.sin(q["ph"] * 0.5 + 0.6))
    return np.array([q["x"] + d * math.cos(q["h"]), q["y"] + d * math.sin(q["h"]), 0.2])


def mix(a, b, w):
    a, b = {**e.D, **a}, {**e.D, **b}
    o = {}
    for k in set(a) | set(b):
        p, q = a.get(k, 0), b.get(k, 0)
        o[k] = (None if p is None and q is None else p if q is None else q if p is None else p + ((q - p + math.pi) % (2 * math.pi) - math.pi) * w)  # the short way round
    return o


UP = 0.9  # seconds to get up after a move that ends on the ground


class Actor:
    """One player for a whole passage of play.
    path   [(seconds, x, y), ...] where he runs, in pitch metres
    acts   [(seconds, move, {"side": "L", "h": heading}), ...] the skills on the way. He slows down into a move and runs on
           from where it ends, so leave time for it; faults() says when the path asks for too much"""

    def __init__(s, team, n, path, acts=(), t0=None, t1=None, dt=1 / 120):
        from scipy.interpolate import CubicSpline
        from scipy.ndimage import gaussian_filter1d as G

        s.team, s.n, s.dt = team, n, dt
        P = np.array(path, float)
        s.t0, s.t1 = P[0, 0] if t0 is None else t0, P[-1, 0] if t1 is None else t1
        T = s.T = np.arange(s.t0, s.t1 + dt, dt)
        plan = (lambda t, i: float(PI(P[:, 0], P[:, i])(np.clip(t, P[0, 0], P[-1, 0])))) if len(P) > 1 else (lambda t, i: P[0, i])
        x, y = np.zeros(len(T)), np.zeros(len(T))
        s.acts = []

        def run(a, b):
            "run from a to b, both (time, place, speed), by way of the points in between"
            K = [a[:2]] + [(q[0], q[1:]) for q in P if a[0] + 0.35 < q[0] < b[0] - 0.35] + [b[:2]]
            g = (T >= a[0]) & (T <= b[0])
            if b[0] - a[0] > dt and g.any():
                c = CubicSpline([q[0] for q in K], np.array([q[1] for q in K]), bc_type=((1, a[2]), (1, b[2])))(T[g])
                x[g], y[g] = c[:, 0], c[:, 1]

        still, now = np.zeros(2), (P[0, 0], P[0, 1:], np.zeros(2))
        x[T <= P[0, 0]], y[T <= P[0, 0]] = P[0, 1], P[0, 2]
        for t, name, *kw in sorted(acts, key=lambda a: a[0]):
            kw = dict(kw[0]) if kw else {}
            m, side = MOVES[name], kw.get("side", "R")
            assert t >= now[0] - 1e-9, f"{name} starts before the move ahead of it has ended"
            at = np.array([plan(t, 1), plan(t, 2)]) if t - now[0] > 0.35 else now[1]
            h = kw.get("h")
            if h is None:
                v = at - now[1] if np.hypot(*(at - now[1])) > 0.3 else P[-1, 1:] - at
                h = math.atan2(v[1], v[0]) if np.hypot(*v) > 0.02 else 0.0
            d = kw.get("for", m.len)
            w = lambda q: (lambda r: np.array([r["x"], r["y"]]))(m.at(q, *at, h, side))
            run(now, (t, w(0), (w(0.03) - w(0)) / 0.03))
            s.acts.append((t, t + d, m, *at, h, side))
            g = np.flatnonzero((T >= t) & (T <= t + d))
            for i in g:
                x[i], y[i] = w(T[i] - t)
            now = (t + d, w(d), (w(d) - w(d - 0.03)) / 0.03)
            if m.key(d)["up"] < 0.5:  # on the ground: he has to get up first
                g = (T > t + d) & (T <= t + d + UP)
                x[g], y[g] = w(d)
                now = (t + d + UP, w(d), still)
        if P[-1, 0] - now[0] > 0.35:
            run(now, (P[-1, 0], P[-1, 1:], still))
            now = (P[-1, 0], P[-1, 1:], still)
        x[T > now[0]], y[T > now[0]] = now[1]
        s.x, s.y = x, y
        vx, vy = np.gradient(x, dt), np.gradient(y, dt)
        s.v = G(np.hypot(vx, vy), 8)
        h = np.unwrap(np.arctan2(vy, vx))
        good = np.hypot(vx, vy) > 0.6
        s.h = G(np.interp(T, T[good], h[good]), 12) if good.any() else np.zeros(len(T))
        s.ph = np.cumsum(s.v * dt) / (0.62 * S) + n * 1.3

    def at(s, t, **kw):
        "a player for stickball.shot(); key 'ball' is his ball while a move plays it"
        g = lambda a: float(np.interp(t, s.T, a))
        q = dict(x=g(s.x), y=g(s.y), h=g(s.h), v=g(s.v), ph=g(s.ph))
        base = e.run(q["ph"], q["v"])
        if q["v"] < 0.8:
            p, _ = solve({**BASE, "up": 0.87 + 0.008 * math.sin(t * 3 + s.n)})
            base = mix(p, base, q["v"] / 0.8)
        o = dict(t=s.team, n=s.n, x=q["x"], y=q["y"], h=q["h"], ph=q["ph"], pose=base, emo="focus", ball=None)
        for a, b, m, x, y, h, side in s.acts:
            low = m.key(b - a)["up"] < 0.5
            if low and b < t < b + UP:
                r, k = m.at(b - a, x, y, h, side), (t - b) / UP
                o.update(x=r["x"], y=r["y"], h=r["h"], look=r["look"], pose=mix(r["pose"], CROUCH, ease(k / 0.55)) if k < 0.55 else mix(CROUCH, base, ease((k - 0.55) / 0.45)))
                if k > 0.55:
                    o["h"] = o["look"] = r["h"] + ((q["h"] - r["h"] + math.pi) % (2 * math.pi) - math.pi) * ease((k - 0.55) / 0.45)
            if a <= t <= b:
                r = m.at(t - a, x, y, h, side)
                w = min(1, (t - a) / 0.16, 1 if low else (b - t) / 0.18)
                w = ease(w)
                turn = (r["h"] - q["h"] + math.pi) % (2 * math.pi) - math.pi
                o.update(x=r["x"], y=r["y"], h=q["h"] + turn * w, look=q["h"] + turn * w + r["look"] - r["h"], pose=mix(base, r["pose"], w) if w < 1 else r["pose"], ball=r["ball"])
        return {**o, **kw}


    def faults(s):
        "speed: fastest run in m/s (a sprinter does 10); jump: fastest hand or foot in m/s while no move plays"
        jump, prev = 0.0, None
        for t in np.arange(s.t0, s.t1, 1 / 60):
            J = e.skel(s.at(t))
            J = np.array([J[n] for n in ("toL", "toR", "haL", "haR")])
            if prev is not None and not any(a + 0.2 < t < b - 0.2 for a, b, *_ in s.acts):
                jump = max(jump, float(np.linalg.norm(J - prev, axis=1).max() * 60))
            prev = J
        return dict(speed=float(s.v.max()), jump=jump)


def flight(a, b, k, high=0.0, curl=0.0):
    "ball between two points, k 0 to 1. high = top of the curve in metres, curl = bend sideways in metres"
    a, b = np.array(a, float), np.array(b, float)
    p = a + (b - a) * k
    u = e.nz(np.array([-(b - a)[1], (b - a)[0], 0]) + 1e-9)
    p = p + u * curl * 4 * k * (1 - k)
    p[2] += 4 * high * k * (1 - k)
    return p
