"""The laws of the game, for the pictures: what applied in which final, the signals of the officials, and positions that are legal.
The facts and their sources are in data/laws.json. Lengths in metres, same axes as the pitch."""
import json, math, os
import numpy as np

from . import skills as k

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
LAWS = {r["id"]: r for r in json.load(open(f"{ROOT}/data/laws.json", encoding="utf8"))}
GOAL, SPOT, TEN, BOX, BOX_W = 52.5, 11.0, 9.15, 16.5, 20.16
applies = lambda law, year: LAWS[law]["from"] <= year <= LAWS[law]["to"]


def subs_allowed(year, extra=False):
    return 0 if year < 1970 else 2 if year < 1994 else 3 if year < 2018 else 3 + extra if year < 2022 else 5 + extra


# ---------- signals. prop: yellow | red | flag | notebook in the right hand, or the screen he draws in the air
SIGNALS, PROP = {}, {}


def sig(name, keys, prop=None):
    SIGNALS[name] = k.Move(name, keys)
    PROP[name] = prop


def hold(name, prop=None, t=0.3, stay=1.1, **pose):
    "from standing into the signal, stay, and back"
    home = dict(HL=(0.12, 0.3, 0.92), HR=(0.12, -0.3, 0.92))
    sig(name, [(0, home), (t, pose), (t + stay, pose), (2 * t + stay, {**home, "lean": 0.1, "h": 0})], prop)


UP = (0.03, -0.24, 1.96)
hold("advantage", HL=(0.52, 0.2, 1.26), HR=(0.52, -0.2, 1.26))
hold("play_on", HL=(0.42, 0.42, 1.16), HR=(0.42, -0.42, 1.16))
hold("direct_free_kick", HR=(0.61, -0.22, 1.55))
hold("indirect_free_kick", HR=UP, stay=1.8)
hold("penalty", HR=(0.56, -0.22, 1.1), lean=0.18)
hold("corner", HR=(0.49, -0.24, 1.8))
hold("goal_kick", HR=(0.6, -0.22, 1.27))
hold("goal", HR=(0.62, -0.2, 1.48), HL=(0.1, 0.3, 0.95))
hold("yellow_card", "yellow", HR=UP, stay=1.4)
hold("red_card", "red", HR=UP, stay=1.6)
hold("book", "notebook", HL=(0.3, 0.05, 1.12), HR=(0.27, -0.1, 1.14), lean=0.2, stay=1.6)  # before the cards: he writes the name down
sig("var_screen", [(0, dict(HL=(0.42, 0.04, 1.62), HR=(0.42, -0.04, 1.62))), (0.35, dict(HL=(0.34, 0.46, 1.66), HR=(0.34, -0.46, 1.66))), (0.65, dict(HL=(0.34, 0.46, 1.12), HR=(0.34, -0.46, 1.12))), (1.0, dict(HL=(0.42, 0.04, 1.22), HR=(0.42, -0.04, 1.22))), (1.3, dict(HL=(0.2, 0.28, 1.0), HR=(0.2, -0.28, 1.0)))], "screen")
sig("countdown", [(q * 0.5, dict(HR=(0.05 + 0.16 * (q % 2), -0.24, 1.94 - 0.07 * (q % 2)))) for q in range(11)])
sig("full_time", [(0, dict(HR=(0.2, -0.03, 1.5), HL=(0.12, 0.3, 0.92))), (0.8, {}), (1.1, dict(HL=(0.62, 0.2, 1.43), HR=(0.62, -0.2, 1.43))), (1.9, {})])
# assistants: the arm and the flag make one straight line
hold("flag_offside", "flag", HR=UP, stay=1.0)
hold("flag_far", "flag", HR=(0.54, -0.22, 1.72))
hold("flag_middle", "flag", HR=(0.63, -0.22, 1.42))
hold("flag_near", "flag", HR=(0.54, -0.22, 1.1))
hold("flag_corner", "flag", HR=(0.42, -0.24, 0.98))
hold("flag_goal_kick", "flag", HR=(0.63, -0.22, 1.38))
hold("flag_throw_in", "flag", HR=(0.06, -0.62, 1.7))
hold("flag_substitution", "flag", HL=(0.06, 0.2, 1.9), HR=(0.06, -0.2, 1.9))

VIEW = {n: 0.3 for n in "advantage play_on direct_free_kick penalty corner goal_kick goal full_time flag_far flag_middle flag_near flag_corner flag_goal_kick countdown".split()}  # best angle to see it: from the side
PEAK = dict(var_screen=0.6, countdown=0.6, full_time=1.5)
EVENT = dict(goal="goal", yellow="yellow_card", red="red_card", caution="book", substitution="flag_substitution", penalty="penalty")


def official(signal, t, x, y, h, **kw):
    "a player dict for stickball.shot(): the referee or an assistant giving a signal at time t"
    a = SIGNALS[signal].at(t, x, y, h)
    return dict(t="R", n=0, x=a["x"], y=a["y"], h=a["h"], look=a["look"], pose=a["pose"], emo="focus", prop=PROP[signal], **kw)


# ---------- legal positions. A setup is a list of (side, number, x, y); side A attacks towards +x
SHAPE = [(-51, 0), (-34, -22), (-36, -7), (-36, 7), (-34, 22), (-20, -12), (-22, 1), (-20, 13), (-5, -20), (-3, -2), (-5, 20)]


def kick_off(side="A"):
    "both teams in their own half, the side without the ball outside the circle"
    L = []
    for i, (x, y) in enumerate(SHAPE):
        for s, m in (("A", 1), ("B", -1)):
            q = (x, y)
            if i == 9:
                q = (-0.75, -0.3) if s == side else (-10.4, 0)
            elif i == 6 and s != side:
                q = (-24, 0)
            L.append((s, i + 1, m * q[0], m * q[1]))
    return L, (0, 0)


def wall(ball, n=4, year=2026):
    "free kick for A at `ball`: the wall on the line to the near post, 9.15 m away; attackers a metre clear of it"
    bx, by = ball
    post = np.array([GOAL, 3.66 * (1 if by > 0 else -1)])
    d = post - np.array(ball)
    d /= np.linalg.norm(d)
    q = np.array([-d[1], d[0]])
    L = [("B", 1, GOAL - 0.6, -np.sign(by) * 1.6)]
    for i in range(n):
        o = (i - (n - 1) / 2) * 0.72
        r = math.sqrt((TEN + 0.05) ** 2 + 0) if o == 0 else TEN + 0.05
        p = np.array(ball) + d * r + q * o
        L.append(("B", 4 + i, *p))
    side = -np.sign(by) if by else 1
    a = np.array(ball) + d * (TEN + 0.4) + q * side * ((n - 1) / 2 * 0.72 + 1.6) * np.sign(q[1] or 1)
    L += [("A", 10, bx - 2.6, by - 1.4), ("A", 9, *a), ("A", 11, GOAL - 13, side * 9), ("B", 3, GOAL - 12, side * 8.2), ("B", 2, GOAL - 12.4, side * 3.5)]
    return L, tuple(ball)


def penalty(year=2026):
    "A takes a penalty: ball on the spot, keeper on his line, everybody else outside the area, behind the ball and ten yards away"
    L = [("A", 9, GOAL - SPOT - 3.4, -1.0), ("B", 1, GOAL, 0)]
    e = GOAL - BOX - 0.7
    for i, (s, y) in enumerate([("A", -12), ("B", -10.6), ("A", -8), ("B", -6.6), ("B", 6.8), ("A", 8.2), ("B", 11), ("A", 12.4)]):
        L.append((s, 2 + i if s == "B" else 3 + i, e - (0 if abs(y) > 7 else 0.6), y))
    return L, (GOAL - SPOT, 0)


# ---------- checks: what is wrong with these positions? An empty list means legal
def offside(x, others, ball_x, year, own_half_ok=True):
    """Is an attacker at x (running towards +x) in an offside position? others = x of all opponents, keeper included.
    Until the World Cup of 1990 level with the second last opponent counted as offside. Level = within 0.25 m."""
    if x <= 0 or x <= ball_x:
        return False
    second = sorted(others)[-2]
    return x > second + 0.25 if year > 1990 else x >= second - 0.25


def faults(kind, L, ball, year=2026, side="A"):
    P, bad = [(s, n, np.array([x, y])) for s, n, x, y in L], []
    b = np.array(ball, float)
    far = lambda q: float(np.linalg.norm(q - b))
    if kind == "kick_off":
        bad += [f"{s}{n} in the other half" for s, n, q in P if (q[0] if s == "A" else -q[0]) > 0.01]
        bad += [f"{s}{n} inside the circle" for s, n, q in P if s != side and far(q) < TEN]
        if tuple(ball) != (0, 0):
            bad.append("ball not on the centre mark")
    elif kind == "free_kick":
        bad += [f"{s}{n} nearer than 9.15 m" for s, n, q in P if s != side and far(q) < TEN and not (q[0] >= GOAL and abs(q[1]) < 3.66)]
        W = [q for s, n, q in P if s != side and TEN <= far(q) < TEN + 0.6]
        if year >= 2022 and len(W) >= 3:
            bad += [f"{s}{n} less than 1 m from the wall" for s, n, q in P if s == side and min(np.linalg.norm(q - w) for w in W) < 1]
    elif kind == "penalty":
        if abs(b[0] - (GOAL - SPOT)) > 0.01 or abs(b[1]) > 0.01:
            bad.append("ball not on the spot")
        gk = [q for s, n, q in P if s != side and n == 1][0]
        if abs(gk[0] - GOAL) > 0.05 or abs(gk[1]) > 3.66:
            bad.append("keeper off his line")
        rest = [(s, n, q) for s, n, q in P if not (s != side and n == 1)]
        near = [(s, n, q) for s, n, q in rest if (q[0] > GOAL - BOX and abs(q[1]) < BOX_W) or far(q) < TEN or q[0] > b[0]]
        if [s for s, _, _ in near] != [side]:
            bad.append("only the taker may be in the area or within 9.15 m: " + ", ".join(f"{s}{n}" for s, n, _ in near))
    return bad
