"""The director: turns matches/<year>/script.json into a whole match.  Nothing is drawn here.

    m = Match(2014)      plays the match once, always the same way for the same script
    m.acts, m.xy         who does what and where, for every player
    m.ball(t)            the ball, always joined to the foot, head or hand that plays it

How it works
  1. Every recorded event becomes a chain of skills with places and times, read from the script ("header from a right-wing cross").
  2. Every simulated line that names a player and a skill becomes a cue: he has the ball, or wins it, when the voice says so.
  3. In between, two teams keep their shape around the ball and pass it about (step()), with real running speeds.
Metres and seconds. Side 0 is team A (first country in the alphabet). Side 0 attacks +x in the first half, then they change ends.
"""
import json, math, os, random, re
import numpy as np

from . import laws, skills as sk
from .films import Film, load
from .skills import MOVES, S, ease

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
DT, GX, GY, GH = 0.1, 52.5, 4.4, 3.0  # the goal as it is drawn (stickball.py)
KICKS = {n for n, m in MOVES.items() if m.out and m.touch and m.touch[0][1] == "R"} | {"header", "throw_in", "gk_throw", "gk_roll", "gk_punt", "diving_header", "slide_finish"}
TOUCH = {"first_touch", "half_turn", "chest_control", "thigh_control"}
CARRY = {"body_feint", "drag_back", "change_of_pace", "shield", "step_over", "cruyff_turn"}
WIN = {"standing_tackle", "interception", "slide_tackle", "block"}
OFF = {"scan", "point_and_call", "jockey"}
HANDS = {"gk_throw", "gk_roll", "gk_punt"}
SHAPE = {(1970, "ITA"): "4-3-3", (1982, "ITA"): "5-3-2", (1982, "FRG"): "4-3-3", (1986, "FRG"): "4-4-2", (1990, "ARG"): "4-4-2", (2002, "GER"): "3-5-2", (1950, "BRA"): "2-3-5", (1954, "FRG"): "3-2-5", (1954, "HUN"): "3-2-5"}
SPREAD = {1: [0], 2: [-8, 8], 3: [-17, 0, 17], 4: [-25, -8, 8, 25], 5: [-28, -14, 0, 14, 28]}


def contact(name):
    "seconds from the start of a move until the ball is played"
    m = MOVES[name]
    return m.out[0] if m.out else m.touch[0][0] if m.touch else 0.4


class Act:
    "one move of one player, fixed to the pitch"
    __slots__ = "k t0 t1 m x y h side dx dy tc emo name".split()

    def __init__(s, k, t0, name, x, y, h, side="R", dur=None, dx=0.0, dy=0.0, emo=None):
        s.k, s.t0, s.name, s.m, s.x, s.y, s.h, s.side, s.dx, s.dy, s.emo = k, t0, name, MOVES[name] if name in MOVES else laws.SIGNALS[name], x, y, h, side, dx, dy, emo
        s.t1 = t0 + (dur or s.m.len)
        s.tc = max(0.2, min(contact(name), 0.6)) if name in MOVES else 0.3

    def off(s, t):
        return 1 - ease((t - s.t0) / s.tc)

    def root(s, t):
        r = s.m.at(t - s.t0, s.x, s.y, s.h, s.side)
        w = s.off(t)
        return np.array([r["x"] + s.dx * w, r["y"] + s.dy * w])

    def at(s, t):
        r = s.m.at(t - s.t0, s.x, s.y, s.h, s.side)
        w = s.off(t)
        r["x"] += s.dx * w
        r["y"] += s.dy * w
        return r

    def ball(s, t):
        b = s.m.at(t - s.t0, s.x, s.y, s.h, s.side)["ball"]
        return None if b is None else b


class Match:
    def __init__(s, year):
        s.y = year
        s.film = isinstance(year, Film)
        s.d = json.load(open(f"{ROOT}/matches/{year}/script.json", encoding="utf8"))
        s.r = random.Random(year)
        s.f = next(f for f in load("finals") if f["year"] == year)
        s.teams = sorted(load("lineups")[str(year)], key=lambda t: t["team"])
        s.code = [t["code"] for t in s.teams]
        s.len = s.d["length_s"]
        s.n = int(s.len / DT) + 20
        s.xy = np.full((23, s.n, 2), np.nan)  # 0-10 side A, 11-21 side B, 22 referee
        s.acts = [[] for _ in range(23)]
        s.emo = [[] for _ in range(23)]  # (from, to, face)
        s.seg = []  # the life of the ball
        s.cuts = []  # moments when players may be put somewhere else: the picture must cut here
        s.mark = []  # things worth a close-up: dict(t, kind, ...)
        s.who = [[(0.0, p["name"], p["number"], bool(p.get("captain")))] for t in s.teams for p in t["starters"]]
        s.gone = {}  # sent off: slot -> time
        s.form = [s.slots(i) for i in (0, 1)]
        s.missed = []
        s.names()
        s.per = [p for p in s.d["periods"] if "shoot" not in p["name"]]
        s.pos = np.zeros((23, 2))
        s.vel = np.zeros((23, 2))
        for i, p in enumerate(s.per):
            s.play(i, p)
        s.shootout()
        s.fillgaps()
        if isinstance(year, Film):
            s.calm()

    # ---------- people
    def names(s):
        "changes and sendings-off"
        for e in s.d["events"]:
            if e["type"] == "substitution":
                b = 11 * s.code.index(e["team"])
                for c in e["changes"]:
                    k = next((k for k in range(b, b + 11) if s.who[k][-1][1] == c["off"]), None)
                    if k is not None and b in s.gone and k != b:  # the goalkeeper was sent off: the new one stands in goal, an outfield man goes
                        s.who[b].append((s.gone.pop(b) + 2, c["on"], c.get("on_number"), False))
                        s.gone[k] = e["t"] + 1.5
                    elif k is not None:
                        s.who[k].append((e["t"] + 1.5, c["on"], c.get("on_number"), False))
            elif e.get("signal") == "red_card" and e.get("player"):
                k = s.find(e["player"], e["t"], e.get("team"))
                if k is not None:
                    s.gone[k] = e["t"] + 6
        for q in s.d.get("leaves", []):  # hurt, with no change left: ten men
            k = s.find(q["player"], q["t"], q["team"])
            if k is not None:
                s.gone[k] = q["t"]

    def person(s, k, t):
        "name, number, captain of a slot at time t"
        return next(q[1:] for q in reversed(s.who[k]) if q[0] <= t or q is s.who[k][0])

    def find(s, name, t, team=None):
        for k in range(22):
            if s.person(k, t)[0] == name and (team is None or s.code[k // 11] == team) and not (k in s.gone and t > s.gone[k]):
                return k

    def slots(s, i):
        "place of each of the eleven: line 0..1 from defence to attack, metres to the right"
        t = s.teams[i]
        d = [int(n) for n in re.match(r"[\d-]+", SHAPE.get((s.y, t["code"]), t["formation"] if re.match(r"\d-", t["formation"]) else "4-4-2"))[0].split("-")]
        L = [(-1, 0.0)]
        for j, n in enumerate(d):
            L += [(j / (len(d) - 1), -w) for w in (SPREAD.get(n) or list(np.linspace(-28, 28, n)))]
        return (L + [(0.5, 0.0)] * 11)[:11]

    def way(s, k, i=None):
        "the direction slot k (or side k) attacks in this period"
        i = s.pi if i is None else i
        return (1 if k // 11 == 0 else -1) * (1 if i % 2 == 0 else -1)

    def up(s, t):
        return [k for k in range(22) if not (k in s.gone and t > s.gone[k])]

    # ---------- the ball
    def add(s, kind, t0, t1, **k):
        s.seg.append(dict(kind=kind, t0=t0, t1=t1, te=t1, **k))

    def feet(s, k, t):
        "ball of a player who runs with it, joined to his skills"
        q = s.where(k, t)
        d = 0.75 + 0.35 * abs(math.sin(q[4] * 0.5 + 0.6))
        return np.array([q[0] + d * math.cos(q[2]), q[1] + d * math.sin(q[2]), 0.2])

    def carry(s, k, t):
        b = None
        for a in s.acts[k]:
            if a.t0 - 0.3 < t < a.t1 + 0.3 and a.m.bi is not None and a.name not in KEEP:
                if any(a.t1 - 0.01 <= c <= t or t < c <= a.t0 for c in s.cuts):
                    continue  # the picture has cut in between: nothing to join
                if a.t0 <= t <= a.t1:
                    return a.ball(t)
                b = s.feet(k, t) if b is None else b
                if t < a.t0:
                    p = a.ball(a.t0)
                    b = b + (p - b) * ease((t - a.t0 + 0.3) / 0.3)
                else:
                    e, v = a.ball(a.t1), (a.ball(a.t1) - a.ball(a.t1 - 0.05)) / 0.05
                    p = e + v * (t - a.t1)
                    b = p + (b - p) * ease((t - a.t1) / 0.3)
        return s.feet(k, t) if b is None else b

    def end(s, i, last):
        "where segment i starts (last=False) or ends"
        g = s.seg[i]
        t = g["t1"] if last else g["t0"]
        if g["kind"] == "hold":
            return s.carry(g["k"], t if not last else t - 1e-3)
        if g["kind"] in ("dead", "fly") and g.get("p") is not None:
            return np.array(g["p"], float)
        if g["kind"] == "act":
            return g["a"].ball(t if not last else t - 1e-3)
        n = s.seg[i + 1] if last and i + 1 < len(s.seg) else s.seg[i - 1] if not last and i else None
        if n is None or n["kind"] in ("fly", "none", "net"):  # two flights in a row: where the play was
            j = min(int(t / DT), s.n - 1)
            return np.array([*s.near[j], 0.2])
        return s.end(i + 1, False) if last else s.end(i - 1, True)

    def ball(s, t):
        "ball centre in metres at time t, or None when nobody plays"
        import bisect

        if not hasattr(s, "_t0"):
            s.seg.sort(key=lambda g: g["t0"])
            for a, b in zip(s.seg, s.seg[1:]):
                a["t1"] = min(a["t1"], b["t0"])
            s.seg = [g for g in s.seg if g["t1"] > g["t0"]]
            s._t0 = [g["t0"] for g in s.seg]
        i = bisect.bisect_right(s._t0, t) - 1
        if i < 0:
            return None
        g = s.seg[i]
        if t > g["t1"] + 1e-6:
            return None if g["kind"] == "none" else s.end(i, True)
        k = g["kind"]
        if k == "hold":
            return s.carry(g["k"], t)
        if k == "act":
            return g["a"].ball(t)
        if k == "dead":
            return np.array(g["p"], float)
        if k == "fly":
            if "ab" not in g:
                early = g.get("q") is not None and (g["t1"] < g["te"] - 0.03 or i + 1 < len(s.seg) and s.seg[i + 1]["kind"] in ("dead", "none") or any(-0.06 < q - g["t1"] < 0.12 for q in s.cuts))  # broken off at a cut: it was on its way to q
                g["ab"] = (s.end(i - 1, True) if i else s.end(i, True), np.array(g["p"], float) if g.get("p") is not None else np.array([*g["q"], 0.2]) if early else s.end(i, True))
                g["tb"] = g["te"] if early or g.get("p") is not None else g["t1"]
            u = (t - g["t0"]) / (g["tb"] - g["t0"])
            if not g.get("high"):
                u = u * (1.18 - 0.18 * u)
            b = sk.flight(*g["ab"], u, g.get("high", 0.0), g.get("curl", 0.0))
            b[2] = max(0.2, b[2])
            return b
        if k == "net":
            a = s.end(i - 1, True)
            d = t - g["t0"]
            z = a[2] - 4.9 * d * d
            w = np.sign(a[0])
            if z < 0.2:
                q = d - math.sqrt(max(0, (a[2] - 0.2) / 4.9))
                z = 0.2 + max(0, 1.2 * q - 4.9 * q * q)
            return np.array([a[0] - w * 0.35 * ease((d - 0.05) / 0.45), a[1] + 0.25 * min(d, 1), z])
        return None

    def calm(s):
        "a ball that has to cross ten metres in a blink leaves the last man a little earlier"
        s.ball(0)
        for i, g in enumerate(s.seg):
            if g["kind"] != "fly" or not i or any(g["t0"] - 0.6 < c < g["t1"] for c in s.cuts):
                continue
            h, far = s.seg[i - 1], float(np.linalg.norm(s.end(i, True) - s.end(i - 1, True)))
            t = max(h["t0"] + 0.1, g["t1"] - far / 30)
            if far / (g["t1"] - g["t0"]) > 40 and h["kind"] == "hold" and t < g["t0"]:
                h["t1"] = g["t0"] = s._t0[i] = t
            g.pop("ab", None)

    # ---------- where everybody is
    def finish(s, k):
        "smooth running data of one player for the pictures"
        from scipy.ndimage import gaussian_filter1d as G

        P = s.xy[k]
        v = np.gradient(P, DT, axis=0)
        cut = np.hypot(*v.T) > 13  # a jump at a cut is not a run
        v[cut] = 0
        sp = G(np.hypot(*v.T), 1.0)
        h = np.arctan2(v[:, 1], v[:, 0])
        good = np.hypot(*v.T) > 0.5
        look = s.face[k]
        h = np.where(good, h, look)
        w = np.clip((np.hypot(*v.T) - 0.5) / 1.5, 0, 1)
        c = G(np.cos(h) * w + np.cos(look) * (1 - w), 1.6), G(np.sin(h) * w + np.sin(look) * (1 - w), 1.6)
        s.run_v[k], s.run_h[k] = sp, np.unwrap(np.arctan2(c[1], c[0]))
        s.run_ph[k] = np.cumsum(sp * DT) / (0.62 * S) + k * 1.3

    def fillgaps(s):
        "nobody disappears between the periods: hold the last place"
        n = s.n
        for k in range(23):
            for a in (0, 1):
                c = s.xy[k, :, a]
                ok = ~np.isnan(c)
                if ok.any():
                    i = np.where(ok, np.arange(n), 0)
                    np.maximum.accumulate(i, out=i)
                    c[:] = c[i]
                    c[np.isnan(c)] = c[ok][0]
        T = np.arange(n) * DT
        s.run_v, s.run_h, s.run_ph, s.face = np.zeros((23, n)), np.zeros((23, n)), np.zeros((23, n)), np.zeros((23, n))
        B = np.array([(g["t0"], *g["b"]) for g in s.trace]) if s.trace else np.zeros((1, 3))
        bx, by = np.interp(T, B[:, 0], B[:, 1]), np.interp(T, B[:, 0], B[:, 2])
        s.near = np.stack([bx, by], 1)
        for k in range(23):
            s.face[k] = np.arctan2(by - s.xy[k, :, 1], bx - s.xy[k, :, 0])
            s.acts[k].sort(key=lambda a: a.t0)
            for a, b in zip(s.acts[k], s.acts[k][1:]):
                a.t1 = min(a.t1, b.t0)
            s.acts[k] = [a for a in s.acts[k] if a.t1 - a.t0 > 0.15]
            s.finish(k)
        s.T = T

    def where(s, k, t):
        "x, y, heading, speed, stride of slot k"
        i = min(max(t / DT, 0), s.n - 2)
        j = int(i)
        u = i - j
        a, b = s.xy[k, j], s.xy[k, j + 1]
        if abs(a[0] - b[0]) + abs(a[1] - b[1]) > 1.6:  # across a cut
            u = round(u)
        elif 0 < j < s.n - 2:  # smooth between the steps
            p, q = s.xy[k, j - 1], s.xy[k, j + 2]
            if np.abs(p - a).sum() < 1.6 and np.abs(q - b).sum() < 1.6:
                u2, u3 = u * u, u * u * u
                m0, m1 = (b - p) / 2, (q - a) / 2
                P = (2 * u3 - 3 * u2 + 1) * a + (u3 - 2 * u2 + u) * m0 + (3 * u2 - 2 * u3) * b + (u3 - u2) * m1
                return P[0], P[1], s.run_h[k, j] * (1 - u) + s.run_h[k, j + 1] * u, s.run_v[k, j] * (1 - u) + s.run_v[k, j + 1] * u, s.run_ph[k, j] * (1 - u) + s.run_ph[k, j + 1] * u
        return a[0] * (1 - u) + b[0] * u, a[1] * (1 - u) + b[1] * u, s.run_h[k, j] * (1 - u) + s.run_h[k, j + 1] * u, s.run_v[k, j] * (1 - u) + s.run_v[k, j + 1] * u, s.run_ph[k, j] * (1 - u) + s.run_ph[k, j + 1] * u

    # ---------- reading the script
    def text(s, t, a=4.5, b=6.5):
        return [l for l in s.d["lines"] if t - a < l["start"] < t + b and l["basis"] == "sourced"]

    def told(s, e):
        "who attacks and how, from the words around a chance: side, scorer, helper, keeper, words"
        L = s.text(e["t"])
        words = " ".join(l["text"] for l in L)
        at = sorted({(m.start(), k) for k in range(22) for m in [re.search(rf"\b{re.escape(s.person(k, e['t'])[0])}\b", words)] if m})
        ks = [k for _, k in at]
        field = [k for k in ks if k % 11]
        gk = [k for k in ks if not k % 11]
        side = 1 - gk[0] // 11 if gk else field[0] // 11 if field else None
        if side is None:
            m = re.search("|".join(t["team"] for t in s.teams), words)
            side = [t["team"] for t in s.teams].index(m[0]) if m else s.r.randrange(2)
        mine = [k for k in field if k // 11 == side]
        head = re.search(r"\bhead(s|er|ed)?\b", words, re.I)
        who = mine[-1] if mine else None
        helper = mine[-2] if len(mine) > 1 else None
        if re.search(r"\bcross(es)?\b|corner|free kick", words) and len(mine) > 1:
            who, helper = mine[-1], mine[0]
        return side, who, helper, words, bool(head)

    def spot(s, side, x, y):
        "team coordinates (attack to +x, y to the left) -> pitch"
        w = s.way(side * 11)
        return np.array([x * w, y * w])

    def mate(s, side, t, line, no=()):
        "an outfield player of this side, line 0 defence .. 1 attack"
        b = side * 11
        c = [k for k in range(b + 1, b + 11) if k in s.up(t) and k not in no]
        return min(c, key=lambda k: (abs(s.form[side][k - b][0] - line), s.r.random()))

    def chain_for(s, e, w0):
        """Steps of an attack that ends at e['t']: [dict(k, skill, p, foot)], how the ball gets there, and the outcome.
        p is in team coordinates. The last step is the shot; step 0 may be a dead ball."""
        t, kind = e["t"], e["type"]
        if kind == "goal":
            code = e["team"]
            side = s.code.index(code)
            text = f"{e['technique']}. {e['how']}"
            who = s.find(e["player"], t)
            own = e["own_goal"]
            if who is None:
                who = s.mate(side, t, 1)
            hlp = None
            for q in re.findall(r"[A-Z][\w-]+(?: [A-Z][\w-]+)?", e["how"]):
                k = s.find(q, t) if s.find(q, t) is not None else s.find(q.split()[-1], t)
                if k is not None and k != who and k // 11 == side and k % 11:
                    hlp = k
                    break
            if s.film and e.get("assist") and not own:
                hlp = s.find(e["assist"], t, code) if s.find(e["assist"], t, code) is not None else hlp
            skill = list(e["skill"])
            foot = e["foot"]
            head = "header" in skill
        else:
            if s.film and e.get("words"):  # the film says who shoots and who gives him the ball
                side, text, head = s.code.index(e["team"]), e["words"][0] or e["words"][1], e["head"]
                who, hlp = s.find(e["player"], t, e["team"]), s.find(e["helper"], t, e["team"]) if e.get("helper") else None
                if who is None:
                    raise SystemExit(f"{e['player']} is not on the pitch at {t:.0f} s")
            else:
                side, who, hlp, text, head = s.told(e)
            who = s.mate(side, t, 1) if who is None else who
            own, foot = False, "L" if re.search(r"left[- ]foot", text) else "R"
            foot = e.get("foot", foot)
            skill = ["header"] if head else ["volley"] if "volley" in text else ["shot_curled"] if re.search(r"bends|curl", text) else ["shot_placed"] if re.search(r"point blank|close|tap|all alone|through", text) else ["shot_power"]
            if re.search(r"\bbicycle|overhead", text) or "bicycle" in e.get("act", ""):
                skill = ["bicycle_kick"]
        low = text.lower()
        if e.get("words"):
            low = re.sub(r"corner of the|(to|round) (the|his) corner", "", low)
        rt = -1 if e.get("flank") == "right" else 1 if e.get("flank") == "left" else -1 if re.search(r"(from|on|down|to) (the |his )?right|right-wing|right side", low) else 1 if re.search(r"(from|on|down) (the )?left(?!-foot)|left side", low) else s.r.choice((-1, 1))
        dist = 25 if re.search(r"25 ?m|long[- ]range|distance|thirty|twenty-five", low) else 19 if re.search(r"outside the box|edge of|from range", low) else 5.5 if re.search(r"close|tap-in|taps in|poke|bundled|point blank|open goal|empty net|rebound|six-yard|scramble", low) else 10.5
        if "round the keeper" in low:
            dist = 5
        dist = e.get("dist", dist)
        if head and dist > 9:
            dist = 6.5
        sy = 0.0 if head else rt * (7 if re.search(r"right side|on the right|left side|tight|from the left|from the right", low) and not own else 3) * (0.55 if dist < 8 else 1)
        if "near post" in low:
            sy = rt * 3.2
        if "far post" in low or "far-post" in low:
            sy = -rt * 4.0
        shot = (GX - dist, sy)
        hlp = s.mate(side, t, 0.7, (who,)) if hlp is None else hlp
        C, dead = [], None
        if e.get("penalty") or kind in ("penalty missed",):
            C = [dict(k=who, skill=skill[0] if kind == "goal" else "penalty", p=(GX - 11 - 3.2, -0.4), ball=(GX - 11, 0), foot=foot if s.film else "R")]
            dead = "penalty"
        elif s.film and "rebound" in low and re.search(r"penalty|spot kick", low):  # the kick is saved, the ball comes back to him
            C = [dict(k=who, skill="penalty", p=(GX - 11 - 3.2, -0.4), ball=(GX - 11, 0), foot="R"), dict(k=who, skill=skill[-1], p=(GX - 6.2, 1.8), foot=foot, parry=True)]
            dead = "penalty"
        elif e.get("words") and re.search(rf"{re.escape(e['player'].lower())} (heads|shoots).*{re.escape(e['player'].lower())} again", low):  # saved, and he has it again
            C = [dict(k=hlp if hlp is not None else s.mate(side, t, 0.7, (who,)), skill="cross", p=(GX - 9, rt * 24), foot="R" if rt < 0 else "L"), dict(k=who, skill="header", p=(GX - 7, -rt * 1.5), high=2.4), dict(k=who, skill="shot_power", p=(GX - 4.2, -rt * 0.6), foot=foot, parry=True)]
        elif e.get("helper") and re.search(r"parries|pushes it out", low):  # the first shot is saved, another man hits the second
            C = [dict(k=hlp, skill="shot_power", p=(GX - 15, rt * 5)), dict(k=who, skill="shot_power", p=(GX - max(dist, 5), sy * 0.5), foot=foot, parry=True)]
        elif "corner" in low and (head or kind != "goal" or "volley" in low):
            if e.get("helper") and re.search(rf"{re.escape(e['helper'].lower())} wins it", low):  # he won it, he did not take it
                hlp = s.mate(side, t, 0.7, (who, hlp))
            C = [dict(k=hlp, skill="corner_kick", p=(GX - 0.9, rt * 32.2), ball=(GX - 0.35, rt * 33.6), foot="R" if rt < 0 else "L"), dict(k=who, skill=skill[-1], p=(GX - max(dist, 5), sy), foot=foot, high=3.0)]
            dead = "corner"
        elif re.search(r"free[- ]kick", low) and (head or kind == "goal" and "after a" not in low and "knocked" not in low or bool(e.get("helper"))):
            C = [dict(k=hlp, skill="free_kick", p=(GX - 20, rt * 21), ball=(GX - 17.5, rt * 21), foot="R" if rt < 0 else "L"), dict(k=who, skill=skill[-1], p=shot, foot=foot, high=3.0)]
            dead = "free kick"
        elif kind == "free kick" or re.search(r"\bfree kick\b", low) and kind != "goal" and not e.get("helper", not e.get("words")):
            C = [dict(k=who, skill="free_kick", p=(GX - 27, rt * 6), ball=(GX - 24, rt * 6), foot="R")]
            dead = "free kick"
        elif head:
            C = [dict(k=hlp, skill="cross", p=(GX - 9, rt * 24), foot="R" if rt < 0 else "L"), dict(k=who, skill="header", p=shot, high=2.4)]
        elif re.search(r"cut-?back|cuts it back|crosses|cross\b", low):
            C = [dict(k=hlp, skill="change_of_pace", p=(GX - 18, rt * 21)), dict(k=hlp, skill="pass_through", p=(GX - 6, rt * 17), foot="R" if rt < 0 else "L")]
            C += [dict(k=who, skill=q, p=(shot[0], sy * 0.5), foot=foot, high=1.6 if "chest" in q else 0) for q in skill]
        elif skill[0] == "standing_tackle":
            C = [dict(k=who, skill="slide_finish", p=(GX - 5.5, 1.5), foot="R")]
        elif re.search(r"solo|run from midfield|dribble|breakaway|runs clear|runs from deep|on the break", low):
            C = [dict(k=hlp, skill="pass_through", p=(4, -rt * 4)), dict(k=who, skill="change_of_pace", p=(GX - 26, sy * 1.2)), dict(k=who, skill=skill[-1], p=(GX - max(dist, 11), sy), foot=foot)]
        elif re.search(r"rebound|spill|drops a high|blocked|second ball|deflected|scramble", low):
            m2 = hlp
            C = [dict(k=m2, skill="shot_power", p=(GX - 19, rt * 5)), dict(k=who, skill=skill[-1], p=(GX - 6.5, sy * 0.8), foot=foot, parry=True)]
        elif skill[0] == "interception" or re.search(r"steal|careless", low):
            C = [dict(k=who, skill="change_of_pace", p=(GX - 20, sy)), dict(k=who, skill="shot_placed", p=(GX - 8, sy), foot=foot)]
        elif len(skill) > 1:
            C = [dict(k=hlp, skill="pass_through", p=(GX - 27, -rt * 6))] + [dict(k=who, skill=q, p=(shot[0] + (-4 if j < len(skill) - 1 else 0), sy), foot=foot, high=1.6 if q == "chest_control" else 0) for j, q in enumerate(skill)]
        else:
            q = "pass_long" if re.search(r"long pass|over the top|long ball", low) else "pass_through"
            C = [dict(k=hlp, skill=q, p=(shot[0] - (24 if q == "pass_long" else 13), -rt * 5)), dict(k=who, skill=skill[-1], p=shot, foot=foot, high=4.0 if q == "pass_long" else 0)]
        for c in C:
            if c["k"] in s.gone and t > s.gone[c["k"]]:
                c["k"] = s.mate(side, t, 0.8, (who,))
        if e.get("words"):  # what becomes of the shot stands in the second line
            low = " ".join(e["words"]).lower()
        out = dict(goal="goal", save="save", woodwork="post", clearance="cleared", disallowed="goal", block="block").get(kind)
        if out is None:
            out = "over" if re.search(r"\bover\b|\bhigh\b", low) else "save" if re.search(r"\bsave|stops|gets there|catches|smothers", low) else "wide"
        if kind == "penalty missed" and not s.film:
            out = "wide"
        elif kind == "penalty missed" and re.search(r"\b(the|onto the|hits the) (bar|post)\b", low):
            out = "post"
        return side, C, dead, out, low, rt

    # ---------- timing a chain backwards from the moment the ball reaches the goal
    def timed(s, e, C, dead, out):
        sh = C[-1]
        w = s.way(C[0]["k"] // 11 * 11)
        p = np.array(sh.get("ball") or sh["p"])
        d = math.hypot(GX - p[0], p[1])
        v = dict(header=13, diving_header=14, shot_power=25, free_kick=19, panenka=10, penalty=20, slide_finish=13).get(sh["skill"], 18)
        fl = max(0.32, d / v)
        t = e["t"] - fl  # the shot leaves the foot
        for i in range(len(C) - 1, -1, -1):
            c = C[i]
            c["tc"] = t
            c["t0"] = t - contact(c["skill"])
            if i:
                b = C[i - 1]
                if dead == "penalty":
                    t = c["tc"] - 1.9
                elif b["k"] == c["k"] and c.get("parry"):
                    t = c["tc"] - 1.5
                elif b["k"] == c["k"]:
                    t = c["t0"] - (0.45 if b["skill"] in TOUCH else 0.6) - (MOVES[b["skill"]].len - contact(b["skill"]) if b["skill"] in CARRY | TOUCH else 0)
                    if b["skill"] in TOUCH and c["skill"] in ("volley", "half_volley"):
                        t = c["t0"] - 0.25
                else:
                    q = np.array(b.get("ball") or b["p"])
                    dd = float(np.linalg.norm(np.array(c["p"]) - q))
                    sp = 9.5 if c.get("high") else 16 if not c.get("parry") else 20
                    arrive = c["t0"] if MOVES[c["skill"]].bi is not None and c["skill"] in TOUCH else c["tc"] if c["skill"] in ("header", "volley", "half_volley", "slide_finish", "diving_header") or i == len(C) - 1 and len(C) > 1 and C[i - 1]["k"] != c["k"] and c["skill"] in KICKS else c["t0"] - 0.1
                    t = arrive - max(0.55, dd / sp) - ((0.95 if s.film else 0.35) if c.get("parry") else 0)
        return fl

    # ---------- one period
    def play(s, i, p):
        s.pi = i
        s.trace = getattr(s, "trace", [])
        t0, t1 = p["start"], p["end"]
        ev = [e for e in s.d["events"] if t0 - 1 <= e["t"] <= t1 + 3 and e["type"] != "shoot-out kick"]
        X = []  # timed business: dict(t = start, free = when normal play can go on, do = function)
        last = t0
        for e in ev:
            k = e["type"]
            if k in ("goal", "chance", "save", "woodwork", "clearance", "disallowed", "block", "free kick", "penalty missed"):
                side, C, dead, out, low, rt = s.chain_for(e, last)
                fl = s.timed(e, C, dead, out)
                room = C[0]["t0"] - last
                while len(C) > 1 and dead != "penalty" and room < (2.6 if not dead else 4.5):  # no time for the whole build-up: start later in it
                    dead = None
                    C.pop(0)
                    room = C[0]["t0"] - last
                lead = {"penalty": 7.5, "corner": 5.5, "free kick": 5.5}.get(dead, 0)
                lead = min(lead, max(3.0, room - 0.5)) if dead else min(1.4, max(0.2, room - 0.2))
                free = e["t"] + dict(goal=12.0, save=2.6, post=2.4, cleared=1.6, block=2.0).get(out, 6.0)
                if k == "disallowed":
                    free = e["t"] + 7.0
                X.append(dict(t=C[0]["t0"] - lead, free=free, e=e, C=C, dead=dead, out=out, low=low, rt=rt, fl=fl, side=side, kind="attack"))
                last = free
            elif k in ("card", "injury", "collision", "appeal", "penalty") or k in ("yellow", "red") or e.get("act") == "screen":
                pre = 4.2 if k == "card" or k in ("yellow", "red") else 0.3 if e.get("act") in ("screen", "point") else 2.2 if e.get("by") and k != "collision" else 1.2
                a = max(last + 0.3, e["t"] - pre)
                X.append(dict(t=a, free=e["t"] + (5.0 if k != "injury" else 7.0), e=e, kind="foul"))
                last = X[-1]["free"]
        if s.film:
            s.wait_for_kick(X)
        # the next event always wins: cut the tail of the one before
        for a, b in zip(X, X[1:]):
            if a.get("hold"):
                continue
            a["free"] = min(a["free"], b["t"] - (0.2 if b["kind"] == "foul" else 2.2))
        cues = []
        for l in s.d["lines"]:
            if l["basis"] == "simulated" and l.get("player") and l.get("skill") and t0 < l["start"] < t1 - 1:
                t = l["start"] + 0.55
                if any(x["t"] - 1.6 < t < x["free"] + 0.8 for x in X):
                    continue
                k = s.find(l["player"], t, l.get("team"))
                if k is not None:
                    q = l["skill"]
                    if (q in HANDS or q.startswith("gk_")) != (k % 11 == 0):
                        q = "pass_short" if q in HANDS or k % 11 == 0 else "first_touch"
                    cues.append(dict(t=t, k=k, skill=q, line=l["id"]))
        s.cues, s.X, s.ci, s.xi = cues, X, 0, 0
        s.assign, s.wait, s.setup = {}, {}, None
        n0, n1 = max(0, int(t0 / DT) - 5), min(int(math.ceil((t1 + 0.2) / DT)), s.n)
        s.now = n0 * DT
        s.kickoff(t0 + 0.4, i % 2, first=True)
        for n in range(n0, n1):
            s.step(n, n * DT, t1)
        s.stop(t1)

    def stop(s, t):
        for g in s.seg:
            if g["t1"] > t:
                g["t1"] = t
        s.add("none", t, t + 1e4)
        s.cuts.append(t + 0.05)

    # ---------- states of play
    def hold(s, k, t):
        s.mode, s.k, s.since, s.plan = "hold", k, t, None
        s.rest = s.r.uniform(0.7, 2.1)
        s.add("hold", t, t + 1e4, k=k)

    def chop(s, t):
        "the picture cuts here: whatever anybody was doing ends"
        s.cuts.append(t)
        for A in s.acts:
            if A and A[-1].t1 > t:
                A[-1].t1 = t

    def forget(s, t):
        "a kick that was planned for later is not taken any more: something else happens now"
        while len(s.seg) > 1 and s.seg[-1]["t0"] > t:
            s.seg.pop()

    def leave(s, tc):
        s.seg[-1]["t1"] = min(s.seg[-1]["t1"], tc)

    def kickoff(s, t, side, first=False, place=True):
        "both teams in their halves, the ball on the centre mark, kick at t"
        w = s.way(side * 11)
        L, _ = laws.kick_off("A")
        s.setup = {}
        if place:
            s.chop(s.now)
        for i in (0, 1):
            mine = i == side
            P = [(x, y) for q, n, x, y in L if q == ("A" if mine else "B")]
            P = [(x * w, y * w) for x, y in P]
            f = s.form[i]
            ks = [i * 11] + sorted((k for k in range(i * 11 + 1, i * 11 + 11)), key=lambda k: f[k - i * 11][0])
            order = [0, 1, 2, 3, 4, 5, 6, 7, 8, 10, 9] if len(P) == 11 else range(11)
            for k, j in zip(ks, order):
                s.setup[k] = np.array(P[j])
                if place:
                    s.pos[k] = P[j]
                    s.vel[k] = 0
        s.setup[22] = np.array([-3.5 * w, 9.5])
        if place:
            s.pos[22] = s.setup[22]
        taker = min(range(side * 11, side * 11 + 11), key=lambda k: np.hypot(*s.setup[k]))
        c = contact("pass_short")
        h = math.atan2(-6 * 1.0, -w * 12)
        s.setup[taker] = s.for_ball("pass_short", (0, 0), h, "R")
        if place:
            s.pos[taker] = s.setup[taker]
        s.dead(s.now, t + c, (0, 0, 0.2), taker, "pass_short", h)

    def for_ball(s, name, ball, h, side):
        "where to stand so that the move plays the ball at this place"
        q = MOVES[name].at(contact(name) - 1e-3, 0, 0, h, side)["ball"]
        return np.array([ball[0] - q[0], ball[1] - q[1]])

    def dead(s, t, tk, p, k, skill, h, foot="R"):
        "the ball rests at p until k plays it at tk"
        s.mode, s.k, s.tk, s.skill, s.h, s.foot, s.bp = "dead", k, tk, skill, h, foot, np.array(p[:2], float)
        s.leave(t) if s.seg else None
        s.add("dead", t, tk, p=p)

    def pass_to(s, k, to, t, skill=None, arrive=None):
        "start a passing move now; the ball leaves at the contact and reaches `to`"
        a, b = s.pos[k], s.pos[to]
        d = float(np.linalg.norm(b - a))
        if skill is None:
            skill = "pass_short" if d < 17 else "pass_through" if d < 27 else "pass_long"
            if k % 11 == 0 and s.hands:
                skill = "gk_roll" if d < 22 else "gk_throw" if d < 34 else "gk_punt"
        c = contact(skill)
        high = {"pass_long": 0.16, "chip_pass": 0.2, "clearance": 0.17, "gk_punt": 0.2, "goal_kick": 0.18, "cross": 0.13, "gk_throw": 0.09, "header": 0.06, "throw_in": 0.09, "free_kick": 0.12, "corner_kick": 0.12}.get(skill, 0) * d
        v = 17 if not high else 15 if skill != "header" else 11
        lead = min(1.0, 0.4 + d / v) * 0.6
        q = b + s.vel[to] * lead + np.array([s.way(to) * s.r.uniform(0, 2.0), 0])
        q = np.clip(q, (-50, -32.5), (50, 32.5))
        ta = t + c + max(0.45, float(np.linalg.norm(q - a)) / v)
        if arrive:
            ta = min(max(ta, arrive), t + c + d / 6 + 1.6) if arrive > ta else max(arrive, t + c + d / 27)
        h = math.atan2(*(q - a)[::-1])
        az = MOVES[skill].out[3] if MOVES[skill].out else 0
        foot = "R" if s.r.random() < 0.72 else "L"
        s.do(k, t, skill, h - (az if foot == "R" else -az), foot)
        s.leave(t + c)
        s.add("fly", t + c, ta, high=high, curl=s.r.uniform(-0.03, 0.03) * d, q=q)
        s.mode, s.to, s.ta, s.fr, s.tf = "fly", to, ta, a.copy(), t + c
        s.assign[to] = (q, ta)
        s.hands = False
        return ta

    def do(s, k, t, name, h=None, side="R", p=None, dur=None, emo=None):
        "slot k plays a move from t. p: where it has to start (his way there is blended in)"
        A = s.acts[k]
        if A and A[-1].t1 > t:
            A[-1].t1 = t
        here = s.pos[k].copy()
        if h is None:
            v = s.vel[k]
            h = math.atan2(v[1], v[0]) if np.hypot(*v) > 0.6 else math.atan2(*(s.b - here)[::-1])
        p = here if p is None else np.array(p, float)
        a = Act(k, t, name, 0, 0, h, side, dur, emo=emo)
        r = a.m.at(0, 0, 0, h, side)
        a.x, a.y = p[0] - r["x"], p[1] - r["y"]
        gap = here - p
        L = float(np.linalg.norm(gap))
        if L > 3.2:
            gap *= 3.2 / L
        a.dx, a.dy = gap
        A.append(a)
        return a

    def feel(s, k, a, b, face):
        s.emo[k].append((a, b, face))

    # ---------- one tenth of a second
    def step(s, n, t, t1):
        s.now = t
        s.mode_step(t, t1)
        s.move(t)
        s.xy[:, n] = s.pos
        s.trace.append(dict(t0=t, b=s.b.copy()))

    def best(s, k, t):
        "a team-mate worth passing to"
        side, w = k // 11, s.way(k)
        opp = np.array([s.pos[q] for q in s.up(t) if q // 11 != side])
        out, top = None, -1e9
        for q in s.up(t):
            if q // 11 != side or q == k or (q % 11 == 0 and s.pos[k][0] * w > -20):
                continue
            d = s.pos[q] - s.pos[k]
            L = float(np.hypot(*d))
            if L < 6 or L > 38:
                continue
            free = float(np.hypot(*(opp - s.pos[q]).T).min())
            line = s.pos[k] + d * np.linspace(0.25, 0.9, 5)[:, None]
            block = min(float(np.hypot(*(opp - m).T).min()) for m in line)
            v = 0.09 * d[0] * w * (1 if s.pos[k][0] * w < 28 else -0.6) + 0.35 * min(free, 7) + 0.8 * min(block, 2.2) - 0.05 * abs(L - 15) + s.r.uniform(0, 1.7) - (3 if q % 11 == 0 else 0)
            if s.pos[q][0] * w > 38:
                v -= 3
            if v > top:
                out, top = q, v
        return out if out is not None else s.mate(side, t, 0.5, (k,))

    def mode_step(s, t, t1):
        # recorded business first
        if s.xi < len(s.X) and t >= s.X[s.xi]["t"]:
            x = s.X[s.xi]
            s.xi += 1
            s.busy = x["free"]
            (s.attack if x["kind"] == "attack" else s.foul)(x, t)
            return
        if s.mode == "script":
            while s.todo and t >= s.todo[0][0] - 1e-6:
                s.todo.pop(0)[1](t)
            return
        if s.mode == "dead":
            c = contact(s.skill)
            if t >= s.tk - c - DT / 2:
                k = s.k
                s.do(k, s.tk - c, s.skill, s.h, s.foot, s.for_ball(s.skill, s.bp, s.h, s.foot))
                to = s.aim if getattr(s, "aim", None) is not None else s.best(k, t)
                s.aim = None
                a = s.bp
                d = float(np.linalg.norm(s.pos[to] - a))
                v, high = (17, 0) if s.skill in ("pass_short", "pass_through") else (15, 0.16 * d)
                q = np.clip(s.pos[to] + s.vel[to] * 0.4, (-50, -32.5), (50, 32.5))
                ta = s.tk + max(0.5, float(np.linalg.norm(q - a)) / v)
                s.add("fly", s.tk, ta, high=high, q=q)
                s.mode, s.to, s.ta, s.fr, s.tf, s.setup = "fly", to, ta, a.copy(), s.tk, None
                s.assign[to] = (q, ta)
                s.hands = False
            return
        nx = s.X[s.xi] if s.xi < len(s.X) else None
        while s.ci < len(s.cues) and s.cues[s.ci]["t"] < t - 0.35:
            if not s.cues[s.ci].get("ok"):
                s.missed.append(s.cues[s.ci])
            s.ci += 1
        c = s.cues[s.ci] if s.ci < len(s.cues) else None
        if c and c["skill"] in OFF:  # no ball needed
            if t >= c["t"] - 0.4 and not s.busy_act(c["k"], t):
                s.do(c["k"], t, c["skill"])
                c["ok"] = True
                s.mark.append(dict(t=c["t"], kind="skill", k=c["k"], line=c["line"]))
                s.ci += 1
            c = s.cues[s.ci + 1] if c.get("ok") is None and s.ci + 1 < len(s.cues) and s.cues[s.ci + 1]["skill"] not in OFF else (s.cues[s.ci] if s.ci < len(s.cues) and s.cues[s.ci]["skill"] not in OFF else None)
        if c and c["t"] - t < 0.75 and s.mode in ("hold", "fly") and not (nx and nx["t"] - t < 1.8):
            q = c["k"]
            if c["skill"] in WIN:
                fits = s.mode == "hold" and s.k // 11 != q // 11 and np.hypot(*(s.pos[q] - s.b)) < 5.5 or s.mode == "fly" and s.to == q
            else:
                fits = s.mode == "hold" and s.k == q or s.mode == "fly" and s.to == q and s.ta < c["t"] + 0.5
            if not fits and not s.busy_act(q, t):  # the voice is about to name him: cut to him
                p = s.pos[q].copy()
                s.leave(t)
                s.settle(t, p, q)
                s.pos[q] = p
                if c["skill"] in WIN:
                    z = min((o for o in s.up(t) if o // 11 != q // 11 and o % 11), key=lambda o: np.hypot(*(s.pos[o] - p)))
                    s.pos[z] = p + np.array([s.way(q) * 3.2, 0.6])
                    s.vel[z] = np.array([-s.way(q) * 2.0, 0])
                    s.hold(z, t)
                else:
                    s.vel[q] = np.array([s.way(q) * 2.5, 0])
                    s.hold(q, t)
                return
        if s.mode == "fly":
            if t >= s.ta:
                if c and c.get("sent") and c["k"] == s.to and c["skill"] in TOUCH:
                    s.leave(s.ta)
                    s.hold(s.to, s.ta)
                    s.do(s.to, s.ta, c["skill"], c["h"])
                    s.done(c)
                    s.since = s.ta + MOVES[c["skill"]].len
                else:
                    s.leave(s.ta)
                    s.hold(s.to, s.ta)
            return
        if s.mode != "hold":
            return
        k = s.k
        if s.busy_act(k, t) or s.acts[k] and s.acts[k][-1].m.bi is not None and t < s.acts[k][-1].t1 + 0.35 and s.acts[k][-1].name not in KICKS:
            return
        # the attack that is coming needs its first man on the ball
        if nx and nx["kind"] == "attack" and not nx["dead"] and nx["t"] - t < 7:
            first = nx["C"][0]["k"]
            if k == first:
                return
            d = float(np.linalg.norm(s.pos[first] - s.pos[k]))
            if nx["t"] - t < 0.42 + d / 15 + 0.9 or (nx["t"] - t < 4 and t - s.since > 0.7):
                s.pass_to(k, first, t)
            elif t - s.since > s.rest and (not c or c["t"] > t + 3):
                q = s.best(k, t)
                s.pass_to(k, q, t)
            if not c or c["t"] > nx["t"] - 2:
                return
        if c and c["t"] - t < 6.5:
            q, name, left = c["k"], c["skill"], c["t"] - t
            if name in WIN:
                if k // 11 != q // 11:
                    far = float(np.linalg.norm(s.pos[q] - s.b))
                    if far > 6.5 and left > 1.5 and t - s.since > 0.45 and k % 11:
                        z = min((o for o in s.up(t) if o // 11 == k // 11 and o != k and o % 11), key=lambda o: np.hypot(*(s.pos[o] - s.pos[q])))
                        if np.hypot(*(s.pos[z] - s.pos[q])) < far - 3:
                            s.pass_to(k, z, t)
                            return
                    if left < 0.9 and far > 5.5:  # too far for a tackle: he reads the pass instead
                        s.pass_to(k, q, t)
                        s.done(c)
                        return
                    ahead = s.b + s.vel[k] * min(left, 0.6)
                    d = ahead - s.pos[q]
                    h = math.atan2(d[1], d[0]) if np.hypot(*d) > 0.8 else math.atan2(0, -s.way(k))
                    stand = s.for_ball(name, ahead, h, "R")
                    s.assign[q] = (stand, max(t + 0.2, c["t"] - contact(name)))
                    if left <= contact(name) + 0.02:
                        gap = stand - s.pos[q]
                        L = float(np.hypot(*gap))
                        a = s.do(q, t, name, h, "R", s.pos[q] + gap * min(1, 1.5 / max(L, 1e-6)))
                        tc = t + contact(name)
                        s.leave(tc - 0.13)  # the last stretch from one boot to the other
                        s.add("fly", tc - 0.13, tc)
                        s.hold(q, tc)
                        s.since = tc
                        s.done(c)
                    return
                if left < 2.4:  # his own side has it: they lose it to him
                    z = min((o for o in s.up(t) if o // 11 != q // 11 and o % 11), key=lambda o: np.hypot(*(s.pos[o] - s.pos[k])) + 0.4 * np.hypot(*(s.pos[o] - s.pos[q])))
                    if t - s.since > 0.35:
                        s.pass_to(k, z, t)
                    return
            elif q == k:
                if name in TOUCH:
                    if left > 3.0 and t - s.since > 0.5:
                        s.pass_to(k, s.best(k, t), t)
                    elif left <= 0.05:
                        s.do(k, t, "shield" if name != "half_turn" else "drag_back")
                        s.done(c)
                    return
                if left <= 0.05 + (contact(name) if name in KICKS else 0) * 0.0:
                    if name in KICKS or name == "clearance":
                        nxt = s.cues[s.ci + 1] if s.ci + 1 < len(s.cues) else None
                        to = nxt["k"] if nxt and nxt["t"] - t < 4 and nxt["k"] // 11 == k // 11 and nxt["k"] != k and nxt["skill"] not in WIN | OFF else s.best(k, t)
                        s.pass_to(k, to, t, name if name != "throw_in" else "pass_short")
                    else:
                        s.do(k, t, name)
                        s.since = t + MOVES[name].len - 0.5 if name in MOVES else t
                    s.done(c)
                return
            else:
                d = float(np.linalg.norm(s.pos[q] - s.pos[k]))
                aim = c["t"] if name in TOUCH else c["t"] - 0.45
                need = 0.42 + d / 16
                if t + need >= aim - 0.12 or (left < 2.6 and t - s.since > 0.9):
                    s.pass_to(k, q, t, arrive=aim)
                    c["sent"] = True
                    c["h"] = math.atan2(*(s.pos[k] - s.assign[q][0])[::-1])
                    return
        if t - s.since > s.rest and t1 - t > 0.6:
            r = s.r.random()
            if r < 0.12 and s.pos[k][0] * s.way(k) > -25:
                s.do(k, t, s.r.choice(["body_feint", "change_of_pace", "drag_back", "shield"]))
                s.since = t + 0.9
            elif r < 0.2 and not (c and c["t"] - t < 5):  # the other side cuts it out
                z = min((o for o in s.up(t) if o // 11 != k // 11 and o % 11), key=lambda o: np.hypot(*(s.pos[o] - s.pos[k])) if np.hypot(*(s.pos[o] - s.pos[k])) > 5 else 99)
                s.pass_to(k, z, t)
            else:
                s.pass_to(k, s.best(k, t), t)

    def done(s, c):
        c["ok"] = True
        c["at"] = s.now
        s.mark.append(dict(t=c["t"], kind="skill", k=c["k"], line=c["line"]))
        s.ci += 1

    def busy_act(s, k, t):
        return bool(s.acts[k]) and s.acts[k][-1].t1 > t + 0.02

    # ---------- running
    def shape(s, t, ball, owner):
        "where all 22 want to stand for this place of the ball"
        up, att = s.up(t), owner // 11
        T = np.zeros((23, 2))
        bx, by = ball
        for i in (0, 1):
            w = s.way(i * 11)
            f = bx * w
            b = i * 11
            if i == att:
                x0, x1, yk = f * 0.5 - 20, 42 if f > 25 else min(f * 0.55 + 21, 43), 0.95
            else:
                x0, x1, yk = min(max(f * 0.55 - 23, -39), 4), min(max(f * 0.6 + 1, -22), 22), 0.7
            for j in range(11):
                k = b + j
                L, y = s.form[i][j]
                if j == 0:
                    T[k] = np.array([-50.8 + min(9, max(0, (f + 40) * 0.12)), by * w * 0.05]) * w
                    continue
                wob = np.array([math.sin(t * 0.31 + k * 2.1) * 2.2, math.cos(t * 0.27 + k * 1.3) * 1.8])
                q = np.array([x0 + (x1 - x0) * L, y * yk + by * w * 0.28]) + wob
                T[k] = np.clip(q, (-50, -32.5), (50, 32.5)) * w
        for i in (0, 1):  # attackers wait for the last man but one
            w = s.way(i * 11)
            line = sorted((s.pos[k][0] * w for k in up if k // 11 != i), reverse=True)
            lim = max(line[1] if len(line) > 1 else 50, bx * w, 0) - 0.7
            for k in range(i * 11 + 1, i * 11 + 11):
                if k != owner and T[k][0] * w > lim:
                    T[k][0] = lim * w
        T[22] = np.array([bx, by]) + np.array([-8.0 * s.way(owner), 8.5 if by < 6 else -8.5])
        return T

    def settle(s, t, ball, owner):
        "at a cut: both teams already stand where this place of the ball puts them"
        s.chop(t)
        for _ in range(3):
            T = s.shape(t, ball, owner)
            for k in s.up(t) + [22]:
                s.pos[k] = T[k]
        s.vel[:] = 0
        s.assign = {}

    def move(s, t):
        up = s.up(t)
        # the ball, near enough for running
        if s.mode == "hold":
            v = s.vel[s.k]
            L = np.hypot(*v)
            s.b = s.pos[s.k] + (v / L if L > 0.4 else np.array([s.way(s.k), 0])) * 0.9
        elif s.mode == "fly":
            u = min(1, max(0, (t - s.tf) / max(0.05, s.ta - s.tf)))
            s.b = s.fr + (s.assign.get(s.to, (s.pos[s.to], 0))[0] - s.fr) * u
        elif s.mode == "dead":
            s.b = s.bp.copy()
        else:
            s.b = s.sb(t)
        owner = s.k if s.mode in ("hold", "dead") else s.to if s.mode == "fly" else s.own
        att = owner // 11
        T = s.shape(t, s.b, owner)
        bx, by = s.b
        vmax = np.full(23, 5.2)
        # the defending side closes the ball down
        if s.mode in ("hold", "fly"):
            D = sorted((k for k in up if k // 11 != att and k % 11), key=lambda k: np.hypot(*(s.pos[k] - s.b)))
            for r, k in enumerate(D[:2]):
                w = s.way(k)
                goal = np.array([-GX * w, 0]) - s.b
                goal /= max(1, np.hypot(*goal))
                T[k] = s.b + goal * (1.9 if r == 0 else 6.0) + (np.array([0, 2.5 * np.sign(s.pos[k][1] - by)]) if r else 0)
                vmax[k] = 7.4 if r == 0 else 6.2
        if s.mode == "hold":
            k, w = s.k, s.way(s.k)
            near = min((np.hypot(*(s.pos[q] - s.pos[k])) for q in up if q // 11 != k // 11), default=9)
            f = s.pos[k][0] * w
            T[k] = s.pos[k] + np.array([w * (5 if f < 33 else -1.5), (-1.2 if s.pos[k][1] > 0 else 1.2) * (1 if abs(s.pos[k][1]) > 27 or f > 30 else 0.2)])
            if k % 11 == 0:
                T[k] = s.pos[k] + np.array([w * 1.0, 0])
            vmax[k] = 4.6 if near > 4 else 3.4
        if s.setup is not None:
            for k, q in s.setup.items():
                T[k] = q
                vmax[k] = 6.2
        for k in list(s.assign):
            q, ta = s.assign[k]
            if t > ta + 0.2:
                del s.assign[k]
                continue
            left = max(0.15, ta - t)
            d = np.hypot(*(q - s.pos[k]))
            if left < max(3.4, d / 5.2):
                T[k] = q
                vmax[k] = min(8.6, max(2.0, d / left * 1.05 if left > 0.3 else 8.0))
        # referee: near the play, not in it
        if 22 not in s.assign and (s.setup is None or 22 not in s.setup):
            vmax[22] = 6.0
        for k in s.gone:
            if t > s.gone[k]:
                T[k], vmax[k] = np.array([-3.0, -44.0]), 3.0
        want = T - s.pos
        L = np.hypot(*want.T)[:, None]
        V = want / np.maximum(L, 1e-6) * np.minimum(L * 1.6, vmax[:, None])
        # room between people
        for i in range(23):
            d = s.pos - s.pos[i]
            q = np.hypot(*d.T)
            near = (q < 1.7) & (q > 1e-6)
            if near.any() and i not in s.assign:
                V[i] -= (d[near] / q[near][:, None] * (1.7 - q[near])[:, None]).sum(0) * 2.2
        dv = V - s.vel
        L = np.hypot(*dv.T)[:, None]
        s.vel += dv / np.maximum(L, 1e-6) * np.minimum(L, 7.5 * DT * 1.4)
        for k in range(23):
            A = s.acts[k][-1] if s.acts[k] else None
            if A and A.t0 <= t < A.t1:
                p = A.root(t)
                q = A.root(min(A.t1, t + DT))
                s.vel[k] = (q - p) / DT
                s.pos[k] = p
                if A.t1 - t <= DT:
                    s.pos[k] = A.root(A.t1)
            else:
                s.pos[k] = s.pos[k] + s.vel[k] * DT
        s.pos[:22] = np.clip(s.pos[:22], (-56, -36.5), (56, 36.5)) if not s.gone else s.pos[:22]

    # ---------- a recorded attack
    def script(s, t, own, path):
        "players follow s.todo; path(t) is roughly where the ball is"
        s.mode, s.own, s.sb, s.todo, s.setup = "script", own, path, [], None

    def attack(s, x, t):
        C, e, side = x["C"], x["e"], x["side"]
        w = s.way(side * 11)
        G = lambda p: np.array([p[0] * w, p[1] * w])
        gk = (1 - side) * 11
        own = bool(e.get("own_goal"))
        shooter = C[-1]["k"]
        if s.film:
            s.forget(t)
            if x["dead"]:
                s.assign = {}
        s.leave(t)
        mates = [k for k in s.up(t) if k // 11 == side and k % 11]
        foes = [k for k in s.up(t) if k // 11 != side and k % 11]
        in_chain = {c["k"] for c in C}
        if x["dead"]:
            s.chop(t)
            c = C[0]
            P = {}
            ball = G(c["ball"])
            if x["dead"] == "penalty":
                L, _ = laws.penalty(s.y)
                A = [G((a, b)) for q, n, a, b in L[2:] if q == "A"]
                B = [G((a, b)) for q, n, a, b in L[2:] if q == "B"]
                A += [G((GX - 24, 6)), G((GX - 27, -8)), G((GX - 34, 2)), G((GX - 40, 12)), G((GX - 44, -10)), G((GX - 40, -2))]
                B += [G((GX - 25, -3)), G((GX - 29, 9)), G((GX - 33, -9)), G((GX - 38, 5)), G((GX - 42, -4)), G((GX - 45, 6))]
                P[22] = G((GX - 14, -13))
            elif x["dead"] == "corner":
                yy = x["rt"]
                A = [G(q) for q in ((GX - 9, 3), (GX - 11, -4), (GX - 8, -1), (GX - 13, 1), (GX - 6, 5 * yy), (GX - 20, 4), (GX - 23, -9), (GX - 45, 6), (GX - 48, -8))]
                B = [G(q) for q in ((GX - 7.6, 3), (GX - 9.6, -4), (GX - 6.6, -1), (GX - 11.6, 1), (GX - 4.6, 5 * yy), (GX - 1, 3.6 * yy), (GX - 5, -3), (GX - 17, 5), (GX - 21, -6), (GX - 30, 0))]
                P[22] = G((GX - 17, -yy * 10))
            else:
                b = np.array(c["ball"])
                L, _ = laws.wall(tuple(b), 4, s.y)
                B = [G((a, q)) for z, n, a, q in L if z == "B" and n != 1] + [G(q) for q in ((GX - 9, 2), (GX - 10, -4), (GX - 14, 6), (GX - 26, 0), (GX - 22, -8))]
                A = [G(q) for q in ((GX - 12, 0), (GX - 13, 5), (GX - 13, -5), (GX - 15, 9), (GX - 24, -12), (GX - 38, 3), (GX - 42, -9), (GX - 44, 10), (GX - 30, 14))]
                P[22] = G((b[0] - 6, b[1] * 0.5))
            P[gk] = G((GX - 0.15 if x["dead"] == "penalty" else GX - 1.2, 0))
            P[side * 11] = G((-GX + 12, 0))
            foot = c["foot"]
            goal_h = math.atan2(*(G((GX, 0)) - ball)[::-1]) if len(C) == 1 or x["dead"] == "penalty" else math.atan2(*(G(C[1]["p"]) - ball)[::-1])
            az = MOVES[c["skill"]].out[3]
            c["h"] = goal_h - (az if foot == "R" else -az)
            P[c["k"]] = s.for_ball(c["skill"], ball, c["h"], foot)
            for ks, Q in ((mates, A), (foes, B)):
                Q = list(Q)
                for k in sorted(ks, key=lambda k: -s.form[k // 11][k % 11][0]):
                    if k in P or not Q:
                        continue
                    if k in in_chain and len(C) > 1:
                        P[k] = G(C[-1]["p"]) + G((-3.5, 1.5))
                        continue
                    P[k] = Q.pop(0)
            for k, q in P.items():  # the picture has just cut, so they are nearly there
                s.pos[k] = q + np.array([s.r.uniform(-2.5, 2.5), s.r.uniform(-2.5, 2.5)]) * (0.25 if k == gk else 1)
                s.vel[k] = 0
            first = C[0]["t0"]
            s.add("dead", t, C[0]["tc"], p=(*ball, 0.2))
            s.script(t, c["k"], lambda q: ball)
            s.setup = P
            s.mark.append(dict(t=t, kind=x["dead"], k=c["k"], end=C[0]["tc"], **({"gk": gk} if s.film else {})))
            if x["dead"] == "penalty":
                s.mark.append(dict(t=t, kind="keeper", k=gk))
        else:
            c = C[0]
            p = G(c["p"])
            left = c["t0"] - t
            if not (s.mode == "hold" and s.k == c["k"] and np.hypot(*(s.pos[c["k"]] - p)) < 1.5 + 5.5 * left):
                s.settle(t, p, c["k"])
                for q in C:  # everyone in this attack is already on his way
                    if q["k"] != c["k"] or q is c:
                        a = min(15.0, max(0.5, (q["t0"] - t) * 4.6))
                        s.pos[q["k"]] = G(q["p"]) - np.array([w * a, 0]) * (1 if q is c else 0.8)
                        s.vel[q["k"]] = np.array([w * 3.5, 0])
            s.add("hold", t, C[0]["tc"], k=c["k"])
            P0 = p
            s.script(t, c["k"], lambda q: P0)
        # the acts and the flights between them
        pts = [G(c["ball"]) if c.get("ball") else G(c["p"]) for c in C]
        times = [c["tc"] for c in C]
        target, high, curl = s.target(x, C, w)
        pts2, times2 = pts + [target[:2]], times + [e["t"]]
        s.sb = lambda q: np.array([np.interp(q, times2, [p[i] for p in pts2]) for i in (0, 1)])
        for i, c in enumerate(C):
            nxt = C[i + 1] if i + 1 < len(C) else None
            p = pts[i]
            q = pts[i + 1] if nxt else target[:2]
            if i or not x["dead"]:
                s.assign[c["k"]] = (p if c["k"] not in s.assign else s.assign[c["k"]][0], c["t0"]) if c["k"] not in s.assign else s.assign[c["k"]]
            s.todo.append((c["t0"], lambda t, c=c, i=i, p=p, q=q, nxt=nxt: s.chain_step(x, C, i, p, q, t)))
        s.todo.append((times[-1] + 0.02, lambda t: s.keeper(x, C, gk, target, t)))
        s.todo.append((e["t"], lambda t: s.outcome(x, side, shooter, gk, target, t)))
        if e.get("by") and s.find(e["by"], t) in foes:  # the man who stops it is already on his way
            m = s.find(e["by"], t)
            s.assign[m] = (target[:2] - np.array([w * 0.5, 0]), e["t"] - 0.15)
            if s.cuts and abs(s.cuts[-1] - t) < 0.02:
                s.pos[m] = target[:2] - np.array([w * 2.0, 2.5 * (1 if pts[-1][1] > target[1] else -1)])
        # one defender goes with the scorer
        if foes and len(C) > 1 and not (s.film and x["dead"] == "penalty"):  # at a penalty everybody waits outside the box
            m = min((k for k in foes if k != s.find(e.get("by"), t)), key=lambda k: np.hypot(*(s.pos[k] - pts[-1])))
            s.assign[m] = (pts[-1] + G((1.8, 1.4 * (1 if pts[-1][1] * w < 0 else -1))) * np.array([1, 1]), C[-1]["t0"])
        # the ball after the shot
        s.shot = dict(t=times[-1], target=target, high=high, curl=curl)
        s.mark.append(dict(t=e["t"], kind="shot", k=shooter, out=x["out"], from_=C[0]["t0"], shot=times[-1], first=C[0]["k"], type=e["type"], e=e, **({"kick": times[0]} if x["dead"] == "penalty" and len(C) > 1 else {})))

    def target(s, x, C, w):
        "where the last ball ends: (x, y, z), arc, bend"
        out, low, c = x["out"], x["low"], C[-1]
        sy = (c.get("ball") or c["p"])[1]
        side = -1 if sy > 0 else 1  # across the keeper
        if "near post" in low and "corner" not in low or "near-post shot" in low:
            side = -side
        if re.search(r"down the middle|middle", low):
            side = 0
        z = 2.3 if re.search(r"high|top|roof|bar\b", low) else 0.5 if re.search(r"\blow\b|poke|slid|tap|rolled|placed", low) else s.r.uniform(0.6, 1.9)
        hd = c["skill"] in ("header", "diving_header")
        T = {
            "goal": (GX + 1.6, side * s.r.uniform(2.9, 3.6), z),
            "save": (GX - 1.0, side * 2.2, 1.0),
            "post": (GX, GY * (side or 1), 1.3) if not re.search(r"\bbar\b|crossbar", low) else (GX, side * 1.5, GH),
            "cleared": (GX - 1.0, side * 1.2, 0.4),
            "block": (GX - 5.0, side * 0.8, 0.5),
            "wide": (GX + 3.5, (side or 1) * s.r.uniform(6.0, 7.5), s.r.uniform(0.4, 1.8)),
            "over": (GX + 5.0, side * 2.0, s.r.uniform(4.6, 5.8)),
        }[out]
        high = 0.5 if hd and "looping" not in low else 1.4 if "looping" in low else dict(panenka=1.3, free_kick=1.6, shot_curled=0.8).get(c["skill"], 0.15)
        return np.array([T[0] * w, T[1] * w, T[2]]), high, dict(shot_curled=1.2, free_kick=1.4).get(c["skill"], 0.2) * (1 if sy * w > 0 else -1)

    def chain_step(s, x, C, i, p, q, t):
        c = C[i]
        k, name = c["k"], c["skill"]
        nxt = C[i + 1] if i + 1 < len(C) else None
        foot = c.get("foot", "R")
        m = MOVES[name]
        az = m.out[3] if m.out else 0
        hd = math.atan2(*(np.array(q) - np.array(p))[::-1])
        h = c.get("h", hd - (az if foot == "R" else -az))
        if name in TOUCH and i:
            h = math.atan2(*(s.sb(C[i - 1]["tc"]) - np.array(p))[::-1])
        if name in ("bicycle_kick",):
            h = hd + math.pi
        start = c["t0"]
        if c.get("ball"):
            a = s.do(k, start, name, h, foot, s.for_ball(name, p, h, foot))
        else:
            r0, r1 = m.at(0, 0, 0, h, foot), m.at(contact(name), 0, 0, h, foot)
            goal = np.array(p) - 0.0 * np.array([r1["x"] - r0["x"], r1["y"] - r0["y"]])
            here = s.pos[k]
            d = goal - here
            L = float(np.hypot(*d))
            a = s.do(k, start, name, h, foot, here + d * min(1, 2.2 / max(L, 1e-6)))
        s.setup = None if i == 0 and len(C) > 1 else s.setup
        s.own = k
        if s.assign.get(k) and (not nxt or nxt["k"] != k):
            s.assign.pop(k, None)
        tc = c["tc"]
        last = nxt is None
        s.leave(tc) if s.seg[-1]["kind"] in ("dead", "hold") and s.seg[-1]["t0"] < tc else None
        if last:
            s.add("fly", tc, x["e"]["t"], p=tuple(s.shot["target"]), high=s.shot["high"], curl=s.shot["curl"])
        elif nxt["k"] == k and name in TOUCH and nxt["skill"] in ("volley", "half_volley"):  # up off the chest, down onto the boot
            s.add("hold", start, start + 0.55, k=k)
            s.add("fly", start + 0.55, nxt["tc"], high=0.35)
            s.assign[k] = (np.array(q), nxt["t0"])
        elif nxt["k"] == k and not nxt.get("parry"):
            s.add("hold", tc if name not in TOUCH else start, nxt["tc"], k=k)
            s.assign[k] = (np.array([*(np.array(q))]), nxt["t0"])
        else:
            arrive = nxt["t0"] if nxt["skill"] in TOUCH else nxt["tc"]
            hi = nxt.get("high") or {"pass_long": 4.0, "cross": 2.6}.get(name, 0)
            if nxt.get("parry"):  # saved, but not held
                w = s.way(k)
                gk = (1 - k // 11) * 11
                tm = tc + 0.62
                b = np.array([(GX - 1.4) * w, s.r.choice((-1, 1)) * 1.6])
                s.add("fly", tc, tm, p=(*b, 0.9), high=0.2)
                s.add("fly", tm, arrive, high=0.5)
                sd = "R" if (b[1] - s.pos[gk][1]) * w < 0 else "L"
                dive = lambda q: s.do(gk, tm - 0.46, "gk_dive_low", math.pi if w > 0 else 0.0, sd)
                if s.film:  # he waits on his line until the ball is struck
                    s.todo.append((tm - 0.46, dive))
                    s.todo.sort(key=lambda q: q[0])
                else:
                    dive(t)
            else:
                s.add("fly", tc, arrive, high=hi, curl=0.6 if hi else 0.0)
            s.add("hold", arrive, nxt["tc"], k=nxt["k"]) if nxt["skill"] in TOUCH else None
            s.assign[nxt["k"]] = (np.array(q), nxt["t0"])

    def keeper(s, x, C, gk, target, t):
        "the goalkeeper goes for it"
        e, out, low = x["e"], x["out"], x["low"]
        w = -s.way(gk)
        ta = e["t"]
        dy = target[1] - s.pos[gk][1]
        right_way = out in ("save",) or "right way" in low or "fingertips" in low or "hand to it" in low or s.r.random() < 0.7
        if x["dead"] == "penalty" and re.search(r"wrong way|other way|as \w+ dives", low):
            right_way = False
        if s.film and out == "save":
            pass  # whatever he was doing, he gets there
        elif "empty net" in low or "open goal" in low or out in ("cleared",) or s.busy_act(gk, t):
            return
        face = math.pi if w > 0 else 0.0
        sign = np.sign(dy) or 1
        if not right_way:
            sign = -sign
        sd = "R" if sign * w < 0 else "L"  # a dive goes to the keeper's left
        if out == "save":
            held = bool(re.search(r"catch|comfortabl|gathers|easy|straight at|smothers|has it", low))
            x["held"] = held
            name = "gk_catch_low" if held else "gk_dive_high" if re.search(r"over the bar|top|high|full stretch", low) else "gk_dive_low"

            def go(q):
                a = s.do(gk, q, name, face, sd)
                c = a.t0 + contact(name)
                s.seg[-1].update(p=tuple(a.ball(c)), t1=c, te=c)  # the ball ends in his hands
                x["save"] = a

            s.todo.append((max(t + 0.02, ta - contact(name)), go))
            s.todo.sort(key=lambda q: q[0])
            return
        name = "gk_dive_high" if target[2] > 1.2 else "gk_dive_low"
        late = 0.16 if out == "goal" else 0.05
        s.todo.append((t + late, lambda q: s.do(gk, q, name, face, sd)))
        s.todo.sort(key=lambda q: q[0])

    def outcome(s, x, side, shooter, gk, target, t):
        e, out, w = x["e"], x["out"], s.way(side * 11)
        foes = [k for k in s.up(t) if k // 11 != side and k % 11]
        mates = [k for k in s.up(t) if k // 11 == side and k % 11]
        free = x["free"]
        real = e["type"] == "goal"
        s.setup = None
        if out == "goal":
            s.add("net", e["t"], e["t"] + 8)
            net = target[:2].copy()
            s.sb = lambda q: net
            s.goal_time = e["t"]
            if e.get("own_goal"):
                k = s.find(e["player"], t) or shooter
                s.feel(k, t, t + 9, "sad")
                hero = s.mate(side, t, 1, (k,))
            else:
                hero = shooter
            corner = np.array([(GX - 7) * w, 26.0 if s.pos[hero][1] >= 0 or True else -26.0])
            if real:
                party = s.r.choice(["knee_slide", "jump_punch", "arms_wide", "fist_pump", "knee_slide"])
                run = max(1.6, float(np.hypot(*(corner - s.pos[hero]))) / 7.4)
                run = min(run, 3.6)
                s.assign = {hero: (corner, t + 0.5 + run)}
                s.todo = [(t + 0.5 + run, lambda q: s.do(hero, q, party))]
                for j, k in enumerate(sorted((k for k in mates if k != hero), key=lambda k: np.hypot(*(s.pos[k] - corner)))[:5]):
                    a = j * 1.05 + 0.3
                    s.assign[k] = (corner + np.array([math.cos(a) * 2.6 + w * 1.5, math.sin(a) * 1.8 + 1.0]), t + 1.6 + run + 0.25 * j)
                    s.todo.append((t + 1.8 + run + 0.25 * j, lambda q, k=k: s.do(k, q, s.r.choice(["jump_punch", "fist_pump", "hug", "arms_wide"]))))
                for k in mates:
                    s.feel(k, t, free + 2, "joy")
                s.feel(hero, t, t + 2.4, "shout")
                for j, k in enumerate(foes + [gk]):
                    s.feel(k, t, free + 2, "sad" if j % 3 else "angry")
                for j, k in enumerate(foes[:4]):
                    s.todo.append((t + 0.7 + 0.2 * j, lambda q, k=k, j=j: s.do(k, q, ["hands_on_head", "hands_on_hips", "sink_to_knees", "hands_on_head"][j])))
                s.todo.append((t + 0.4, lambda q: s.do(22, q, "goal", math.atan2(0 - s.pos[22][1], 0 - s.pos[22][0]))))
                s.mark.append(dict(t=t, kind="goal", k=hero, corner=corner, e=e, from_=x["C"][0]["t0"], shot=s.shot["t"], free=free, own=side))
                if free - t > 7.5:
                    loser = 1 - side
                    tk = free + 0.6
                    s.todo.append((t + 7.0, lambda q: s.after_goal(q, tk, loser)))
                else:
                    s.todo.append((free, lambda q: s.after_goal(q, q + 1.6, 1 - side)))
            else:  # the flag is up
                s.feel(hero, t, t + 1.6, "joy")
                s.feel(hero, t + 1.6, free, "sad")
                s.todo = [(t + 0.5, lambda q: s.do(hero, q, "arms_wide")), (t + 2.6, lambda q: s.do(hero, q, "hands_on_head"))]
                s.mark.append(dict(t=t, kind="flag", k=hero, side=side))
                s.todo.append((free, lambda q: s.restart(q, np.array([(GX - 9) * w, 3.0]), 1 - side)))
        elif out == "save":
            a = x.get("save")
            s.feel(shooter, t, t + 4, "sad")
            if a is None or x.get("held"):
                if a is None:
                    s.leave(t)
                    a = s.do(gk, t - 0.05, "gk_catch_low", math.pi if w > 0 else 0.0)
                tr = max(t + 1.8, min(free, t + 2.8))
                a.t1 = tr
                s.add("act", s.seg[-1]["t1"], tr, a=a)

                def release(q):
                    s.hold(gk, q)
                    s.hands = True
                    s.pass_to(gk, s.best(gk, q), q)

                s.todo = [(tr, release)]
            else:
                z = min(foes, key=lambda k: np.hypot(*(s.pos[k] - s.pos[gk])))
                ta = t + 1.3
                q = s.pos[gk] + np.array([-w * 9, 9 * (1 if s.pos[gk][1] >= 0 else -1)])
                s.assign[z] = (q, ta)
                s.add("fly", s.seg[-1]["t1"], ta, high=1.2)
                s.sb = lambda u: q
                s.todo = [(ta, lambda u: s.hold(z, ta))]
        elif out in ("post", "cleared", "block"):
            z = min(foes, key=lambda k: np.hypot(*(s.pos[k] - target[:2])))
            z = s.find(e["by"], t) if out != "post" and e.get("by") and s.find(e["by"], t) in foes else z
            s.feel(shooter, t, t + 4, "sad")
            if out == "post":
                q = np.array([(GX - 13) * w, -np.sign(target[1] or 1) * 5])
                ta = t + 1.0
                s.assign[z] = (q, ta)
                s.add("fly", t, ta, high=0.8)
                s.sb = lambda u: q
                s.todo = [(ta, lambda u: (s.hold(z, ta), s.pass_to(z, s.best(z, u), u + 0.05, "clearance")))]
            else:
                far = s.mate(1 - side, t, 1, (z,))
                name = "clearance" if out == "cleared" else "block"
                a = s.do(z, t - 0.02, name, math.atan2(0, -w), "R")
                b = a.ball(a.t0 + contact(name)) if out == "block" else None
                s.leave(a.t0 + contact(name))
                if out == "block":
                    s.seg[-1].update(p=tuple(b), t1=a.t0 + contact(name), te=a.t0 + contact(name))
                far = min((k for k in foes if k != z), key=lambda k: abs(np.hypot(*(s.pos[k] - s.pos[z])) - 27))
                ta = a.t0 + contact(name) + max(1.0, float(np.hypot(*(s.pos[far] - s.pos[z]))) / 19)
                s.add("fly", a.t0 + contact(name), ta, high=3.0)
                q = s.pos[far].copy()
                s.assign[far] = (q, ta)
                s.sb = lambda u: q
                s.todo = [(ta, lambda u: s.hold(far, ta))]
        if out in ("save", "post", "cleared", "block"):
            s.todo.append((t + 0.8, lambda q: None if s.busy_act(shooter, q) else s.do(shooter, q, "hands_on_head")))
            s.todo.sort(key=lambda q: q[0])
        if out in ("wide", "over"):  # a goal kick
            s.feel(shooter, t - 0.2, t + 5, "sad")
            end = target.copy()
            s.add("fly", t, t + 0.9, p=(end[0] + 5 * w, end[1] * 1.15, 0.2), high=0.6 if out == "wide" else 1.5)
            q = np.array([end[0] + 3 * w, end[1]])
            s.sb = lambda u: q
            s.todo = [(t + 0.9, lambda u: None if s.busy_act(shooter, u) else s.do(shooter, u, s.r.choice(["hands_on_head", "hands_on_hips", "sink_to_knees"]))), (max(t + 2.4, min(free - 1.6, t + 5.0)), lambda u: s.restart(u, np.array([(GX - 5.3) * w, 5.0 * np.sign(end[1] or 1)]), 1 - side, gk=True))]

    def after_goal(s, t, tk, side):
        s.now = t
        s.assign, s.todo = {}, []
        s.kickoff(tk, side)

    def restart(s, t, p, side, gk=False, at=None):
        "a free kick or a goal kick for this side; the picture cuts"
        s.now = t
        s.assign, s.todo, s.setup = {}, [], None
        w = s.way(side * 11)
        s.chop(t)
        tk = at or t + 2.2
        k = side * 11 if gk else min((q for q in s.up(t) if q // 11 == side and q % 11), key=lambda q: np.hypot(*(s.pos[q] - p)))
        name = "goal_kick" if gk else "pass_through"
        h = math.atan2(s.r.uniform(-14, 14) - p[1], w * 30)
        s.pos[k] = s.for_ball(name, p, h, "R") + np.array([-w * 0.4, 0])
        s.setup = {k: s.for_ball(name, p, h, "R")}
        for q in s.up(t):  # nobody of the other side near the ball
            if q // 11 != side and q % 11 and np.hypot(*(s.pos[q] - p)) < 10:
                d = s.pos[q] - p
                s.pos[q] = p + d / max(0.1, np.hypot(*d)) * 11 + np.array([w * 3, 0])
        s.aim = s.mate(side, t, 0.5 if gk else 0.3, (k,))
        s.dead(t, tk, (*p, 0.2), k, name, h)

    # ---------- fouls, cards, knocks
    def wait_for_kick(s, X):
        """After a penalty is given nobody plays on: the talk lasts until the ball is on the spot, and a card shown in between belongs to it."""
        i = 0
        while i < len(X):
            x, e = X[i], X[i]["e"]
            if e["type"] == "penalty" or e.get("act") == "screen":
                while i + 1 < len(X) and X[i + 1]["e"]["type"] == "card":
                    x["card"] = X.pop(i + 1)["e"]
                n = X[i + 1] if i + 1 < len(X) else None
                if n and n.get("dead") == "penalty":
                    kick, lo = n["C"][0]["t0"], e["t"] + (8.5 if "screen" in e.get("act", "") else 5.0)
                    if x.get("card"):
                        lo = max(lo, x["card"]["t"] + 3.2)
                    n["t"] = x["free"] = max(x["t"] + 2.5, min(max(lo, kick - 12), kick - 3.2))
                    x["hold"] = True
                elif n and n["e"]["type"] == "penalty":
                    x["free"], x["hold"] = n["t"], True
            i += 1

    def stoppage(s, x, t):
        """A foul, an appeal or a knock of which the film says who was in it (line V in films/*.txt), or the referee going to the screen."""
        e = x["e"]
        k0, te, act, free = e["type"], e["t"], set(e.get("act", "").split()), x["free"]
        hurt = s.find(e["hurt"], t, e.get("hurt_team")) if e.get("hurt") else None
        bad = s.find(e["by"], t) if e.get("by") else None
        box = k0 in ("penalty", "appeal")
        side = s.own // 11 if hurt is None else hurt // 11
        w = s.way(side * 11)
        todo = []
        turn = lambda k, o: math.atan2(*(s.pos[o] - s.pos[k])[::-1])
        s.forget(t)
        if hurt is None or "point" in act:  # nothing happens to anybody: the game has been stopped
            p = np.clip(s.b[:2], (-40, -24), (40, 24)) if hurt is None else s.spot(side, GX - 15, 3.0)
            s.settle(t, p, side * 11 + 5 if hurt is None else hurt)
            s.leave(t)
            s.setup = None
            s.add("dead", t, free, p=(*p, 0.2))
            s.script(t, side * 11, lambda q: p)
            ref = p + np.array([-w * 2.5, 2.0])
            s.pos[22] = ref - np.array([w * 1.5, 0])
            if hurt is None:
                todo += [(t + 0.9, lambda q: s.do(22, q, "var_screen", -math.pi / 2)), (t + 3.4, lambda q: s.assign.__setitem__(22, (np.array([p[0] * 0.5, -31.0]), q + 6.0)))]
                s.mark.append(dict(t=te, kind="screen", k=22, from_=t, until=min(t + 5.5, free)))
            else:
                todo.append((te + 0.2, lambda q: s.do(22, q, "penalty", math.atan2(0, w))))
                s.mark.append(dict(t=te, kind="foul", k=22, from_=t - 2.4, until=min(te + 5.0, free)))
        else:
            hand = "hand" in act
            p = s.spot(side, GX - (13.5 if hand else 9), s.r.uniform(-6, 6)) if box else s.pos[hurt].copy()
            if box:
                s.settle(t, p, hurt)
            else:
                s.chop(t)
            s.leave(t)
            s.setup = None
            s.pos[:22, 0] = np.clip(s.pos[:22, 0], -51, 51)
            tf = t + 0.35
            if hand:
                tc = contact("shot_placed")
                tf = t + 0.05 + tc
                s.pos[bad] = p + np.array([w * 5.6, 0.4])
                h = math.atan2(*(s.pos[bad] - p)[::-1]) - MOVES["shot_placed"].out[3]
                at = s.for_ball("shot_placed", p, h, "R")
                s.pos[hurt] = at
                arm = np.array([*(p + np.array([w * 5.0, 0.4])), 0.35 if "slide" in act else 1.25])
                out = p + np.array([w * 3.0, 9.0])
                s.add("dead", t, tf, p=(*p, 0.2))
                s.add("fly", tf, tf + 0.34, p=tuple(arm))
                s.add("fly", tf + 0.34, tf + 1.5, p=(*out, 0.2), high=0.7)
                s.script(t, hurt, lambda q: p if q < tf + 0.6 else out)
                todo += [(t + 0.05, lambda q: s.do(hurt, q, "shot_placed", h, "R", at)), (tf - 0.05, lambda q: s.do(bad, q, "slide_tackle" if "slide" in act else "handball", turn(bad, hurt))), (tf + 1.2, lambda q: s.do(hurt, q, "plead", turn(hurt, 22)))]
                s.feel(hurt, tf + 0.4, tf + 5, "shout")
            else:
                s.pos[hurt] = p
                s.vel[hurt] = np.array([w * (4.0 if bad is not None else 1.5), 0])
                out = p + np.array([w * 5.5, -3.0])
                s.add("hold", t, tf + 0.3, k=hurt)
                s.add("fly", tf + 0.3, tf + 1.3, p=(*out, 0.2))
                s.script(t, hurt, lambda q: p if q < tf + 0.6 else out)
                if bad is not None:
                    s.pos[bad] = p + np.array([w * 2.6, 1.0])
                    s.vel[bad] = np.array([-w * 3.0, -0.6])
                    name = "slide_foul" if "slide" in act else "shirt_pull" if "hold" in act else "late_tackle"
                    todo.append((t + 0.05, lambda q: s.do(bad, q, name, turn(bad, hurt))))
                    s.feel(bad, t, t + 1.5, "angry")
                fall = "trip_fall" if box else "fall_hurt"
                todo.append((tf + 0.12, lambda q: s.do(hurt, q, fall, math.atan2(0, w))))
                s.feel(hurt, tf, tf + (3.5 if box else 6), "pain")
            spot = p + np.array([w * 2.0, 0])
            ref = spot + np.array([-w * 1.0, 3.2])
            s.pos[22] = spot + np.array([-w * 6.0, 8.0])
            s.assign[22] = (ref, max(t + 2.4, te - 0.6))
            mates = lambda i, no: sorted((q for q in s.up(t) if q // 11 == i and q % 11 and q not in no), key=lambda q: np.hypot(*(s.pos[q] - spot)))[:2]
            if k0 == "penalty":
                tp = te + (4.6 if "screen" in act else 3.0 if "wait" in act else 0.3)
                if "screen" in act:
                    todo += [(te - 0.9, lambda q: s.do(22, q, "play_on", turn(22, hurt))), (te + 1.0, lambda q: s.do(22, q, "var_screen", -math.pi / 2))]
                todo.append((tp, lambda q: s.do(22, q, "penalty", math.atan2(0, w))))
                angry = [bad] + mates(1 - side, (bad,))
            else:
                tp = te + 0.6
                if k0 == "appeal":
                    todo.append((tp, lambda q: s.do(22, q, "direct_free_kick" if "other" in act else "play_on", math.atan2(0, -w) if "other" in act else turn(22, hurt))))
                angry = mates(side, (hurt,))
            for j, q in enumerate(angry):
                s.assign[q] = (ref + np.array([w * (1.8 + 0.9 * j), 1.8 - 2.0 * j]), tp + 0.9)
                if box:
                    todo.append((tp + 1.2 + 0.25 * j, lambda u, q=q, j=j: s.do(q, u, "plead" if j == 1 else "argue", turn(q, 22))))
                    s.feel(q, tp + 0.5, tp + 4.5, "shout")
            s.mark.append(dict(t=te, kind="foul" if k0 == "penalty" else k0, k=hurt, bad=bad, from_=t, until=max(te + 3.0, min(tp + 4.0, free))))
        if c := x.get("card"):
            who = s.find(c["player"], t, c.get("team"))
            if who is None:
                who = s.find(c["player"], c["t"], c.get("team"))
            sg = c.get("signal") or "yellow_card"
            if who is not None:
                s.assign[who] = (s.assign.get(22, (s.pos[22], 0))[0] + np.array([w * 2.2, -0.4]), c["t"] - 0.7)
                todo += [(c["t"] - 0.1, lambda q: s.do(22, q, sg, turn(22, who))), (c["t"] - 0.2, lambda q: s.do(who, q, "argue", turn(who, 22)))]
                s.mark.append(dict(t=c["t"], kind="card", k=who, card=sg, from_=c["t"] - 0.6, e=c))
        if not x.get("hold"):
            other = k0 == "appeal"
            b = np.clip(s.sb(t + 9), (-44, -31), (44, 31))
            todo.append((max(free, te + 2.0) - 1.4, lambda q: s.restart(q, b, 1 - side if other else side, at=q + 1.4 + contact("pass_through"))))
        s.todo = sorted(todo, key=lambda q: q[0])

    def foul(s, x, t):
        e = x["e"]
        if e.get("hurt") or e.get("act") == "screen":
            return s.stoppage(x, t)
        k0 = e["type"]
        card = k0 in ("card", "yellow", "red")
        words = " ".join(l["text"] for l in s.text(e["t"], 2.5, 5.5))
        bad = s.find(e["player"], t, e.get("team")) if e.get("player") else None
        if bad is None and e.get("player"):  # he has only just come on
            bad = s.find(e["player"], e["t"], e.get("team"))
        named = [k for _, k in sorted((words.find(s.person(k, t)[0]), k) for k in range(22) if s.person(k, t)[0] in words)]
        if bad is None and not card:
            hurt = next((k for k in named if k % 11), None)
            if hurt is None:
                hurt = s.k if s.mode == "hold" and s.k % 11 else s.mate(s.r.randrange(2), t, 1)
            bad = next((k for k in named if k // 11 != hurt // 11), None)
        else:
            hurt = None
            if bad is None:
                bad = s.mate(s.r.randrange(2), t, 0)
        if hurt is None:
            hurt = s.k if s.mode == "hold" and s.k // 11 != bad // 11 and s.k % 11 else min((q for q in s.up(t) if q // 11 != bad // 11 and q % 11), key=lambda q: np.hypot(*(s.pos[q] - s.pos[bad])))
        if bad is None:
            bad = min((q for q in s.up(t) if q // 11 != hurt // 11 and q % 11), key=lambda q: np.hypot(*(s.pos[q] - s.pos[hurt])))
        s.chop(t)
        w = s.way(hurt)
        p = s.pos[hurt].copy()
        if k0 in ("penalty", "appeal"):
            p = s.spot(hurt // 11, GX - 9, s.r.uniform(-7, 7))
            s.pos[hurt] = p
            for q in s.up(t):  # bring the play along
                if q % 11 and q != hurt:
                    s.pos[q][0] += np.clip(p[0] - s.b[0], -30, 30) * 0.6
        s.pos[:22, 0] = np.clip(s.pos[:22, 0], -51, 51)
        s.pos[bad] = p + np.array([w * 2.6, 1.0])
        s.vel[hurt] = np.array([w * 4.0, 0])
        s.vel[bad] = np.array([-w * 3.0, -0.6])
        s.leave(t)
        s.setup = None
        tf = t + 0.35
        s.add("hold", t, tf + 0.3, k=hurt)
        out = p + np.array([w * 5.5, -3.0])
        s.add("fly", tf + 0.3, tf + 1.3, p=(*out, 0.2))
        s.script(t, hurt, lambda q: p if q < tf + 0.6 else out)
        spot = p + np.array([w * 2.0, 0])
        slide = bool(re.search(r"slid|tackle|lunge|scythe|hack|studs", words)) or s.r.random() < 0.4
        act = "head_to_chest" if s.y == 2006 and "Zidane" in (e.get("player") or "") and "red" in (e.get("card") or "") else "shirt_pull" if re.search(r"shirt|holds|pull", words) else "handball" if re.search(r"hand(s|ball)?\b", words) and card else "slide_foul" if slide else "late_tackle"
        fall = "fall_hurt" if k0 in ("injury", "collision") or s.r.random() < 0.45 else "knocked_down" if act == "head_to_chest" else "trip_fall"
        s.todo = [(t + 0.05, lambda q: s.do(bad, q, act, math.atan2(*(s.pos[hurt] - s.pos[bad])[::-1]))), (tf + 0.12, lambda q: s.do(hurt, q, fall, math.atan2(0, w) if act != "head_to_chest" else math.atan2(0, -w)))]
        s.feel(bad, t, t + 1.5, "angry")
        s.feel(hurt, tf, tf + 6, "pain")
        ref = spot + np.array([-w * 1.0, 3.2])
        s.pos[22] = spot + np.array([-w * 6.0, 8.0])
        s.assign[22] = (ref, max(t + 2.4, e["t"] - 0.6))
        te = max(e["t"], t + 1.8)
        if card:
            sg = e.get("signal") or ("book" if s.y < 1970 else "yellow_card")
            s.assign[bad] = (ref + np.array([w * 2.4, -0.4]), te - 0.5)
            s.todo += [(te - 0.1, lambda q: s.do(22, q, sg, math.atan2(*(s.pos[bad] - s.pos[22])[::-1]))), (te - 0.2, lambda q: s.do(bad, q, "argue", math.atan2(*(s.pos[22] - s.pos[bad])[::-1])))]
            s.feel(bad, te - 0.4, te + 4.5, "shout" if sg != "red_card" else "sad")
            s.mark.append(dict(t=te, kind="card", k=bad, card=sg, from_=t, e=e))
        elif k0 == "penalty":
            s.todo.append((te + 0.3, lambda q: s.do(22, q, "penalty", math.atan2(0, w))))
            s.mark.append(dict(t=te, kind="foul", k=hurt, bad=bad, from_=t))
        else:
            friends = [q for q in s.up(t) if q // 11 == hurt // 11 and q % 11 and q != hurt]
            friends.sort(key=lambda q: np.hypot(*(s.pos[q] - spot)))
            for j, q in enumerate(friends[:2]):
                s.assign[q] = (ref + np.array([w * (1.6 + j), 1.6 - 2.6 * j]), te + 1.0)
                if k0 == "appeal":
                    s.todo.append((te + 1.1 + 0.2 * j, lambda u, q=q: s.do(q, u, "argue" if j else "plead", math.atan2(*(s.pos[22] - s.pos[q])[::-1]))))
                    s.feel(q, te, te + 4, "shout")
            if k0 == "appeal":
                s.todo.append((te + 0.6, lambda q: s.do(22, q, "play_on", math.atan2(*(s.pos[hurt] - s.pos[22])[::-1]))))
            s.mark.append(dict(t=te, kind=k0, k=hurt, bad=bad, from_=t))
        s.todo.sort(key=lambda q: q[0])
        free = max(x["free"], te + 2.0)
        side = hurt // 11 if k0 not in ("appeal",) else 1 - hurt // 11
        b = np.clip(out, (-44, -31), (44, 31))
        s.todo.append((free - 1.4, lambda q: s.restart(q, b, side, at=q + 1.4 + contact("pass_through"))))

    # ---------- the shoot-out
    def shootout(s):
        E = [e for e in s.d["events"] if e["type"] == "shoot-out kick"]
        if not E:
            return
        s.pi = 0
        order = [s.code.index(e["team"]) for e in E]
        t0 = s.per[-1]["end"] + 0.2
        s.cuts.append(t0)
        w = 1  # one goal for all
        n1 = int(min(s.len, E[-1]["t"] + 12) / DT)
        s.seg = [g for g in s.seg if not (g["kind"] == "none" and g["t0"] >= t0 - 1)]
        spots = {}
        for k in range(22):
            i, j = divmod(k, 11)
            spots[k] = np.array([-1.0 + 0.4 * i, (-13 if i == 0 else 3) + j * 1.05])
        gkw = {0: np.array([GX - 5.0, 15.0]), 1: np.array([GX - 5.0, 17.0])}
        s.assign, s.setup, s.hands, s.k = {}, None, False, 0
        for k in range(23):
            s.pos[k] = spots.get(k, np.array([GX - 13, -11]))
        s.vel[:] = 0
        A = []
        for e, i in zip(E, order):
            k = s.find(e["player"], e["t"], e["team"])
            if k is None:
                k = s.mate(i, e["t"], 1)
            d = e["detail"].lower()
            out = "goal" if e["scored"] else "over" if "over" in d else "post" if "bar" in d or "post" in d else "wide" if "wide" in d else "save"
            tc = e["t"] - 0.5
            A.append(dict(e=e, i=i, k=k, out=out, tc=tc, d=d, gk=(1 - i) * 11))
        n0 = int(t0 / DT)
        cur = 0
        prev_end = t0
        plan = []
        for a in A:
            start = max(prev_end, a["tc"] - 6.5)
            plan.append((start, a))
            prev_end = a["e"]["t"] + 3.0
        pend = []
        for n in range(max(0, n0), min(n1, s.n)):
            t = n * DT
            s.now = t
            while plan and t >= plan[0][0]:
                a = plan.pop(0)[1]
                side = s.r.choice((-1, 1))
                hgt = s.r.uniform(0.4, 1.7)
                y = side * s.r.uniform(2.8, 3.6) if "middle" not in a["d"] else 0.1
                tg = {"goal": (GX + 1.6, y, hgt), "over": (GX + 6, y * 0.5, 5.4), "wide": (GX + 4, side * 6.2, 0.8), "post": (GX, side * 1.2, GH) if "bar" in a["d"] else (GX, side * GY, 1.2), "save": (GX - 0.4, side * 2.3, 0.8)}[a["out"]]
                h = math.atan2(tg[1], 11.0) - MOVES["penalty"].out[3]
                s.chop(t)
                for k in range(22):  # everybody else waits on the halfway line, those who have shot as well
                    s.pos[k] = spots[k]
                g, o = a["gk"], 11 - a["gk"]
                s.pos[g], s.pos[o] = np.array([GX - 0.1, 0.0]), gkw[o // 11]
                p0 = s.for_ball("penalty", (GX - 11, 0), h, "R")
                s.pos[a["k"]] = p0 + np.array([-min(7.0, max(0.5, (a["tc"] - t - 1.2) * 1.6)), 1.5])
                s.vel[:] = 0
                s.assign = {a["k"]: (p0, a["tc"] - contact("penalty") - 0.25)}
                e, tc, te = a["e"], a["tc"], a["e"]["t"]
                s.add("dead", t, tc, p=(GX - 11, 0, 0.2))
                if a["out"] == "save":
                    dv = side
                else:
                    dv = -side if s.r.random() < 0.6 or "wrong" in a["d"] or "middle" in a["d"] else side
                sd = "R" if dv < 0 else "L"
                nm = "gk_dive_low"
                td = te - 0.46 if a["out"] == "save" else tc + 0.1

                def kick(a=a, p0=p0, h=h):
                    s.do(a["k"], a["tc"] - contact("penalty"), "penalty", h, "R", p0)

                def dive(a=a, g=g, sd=sd, td=td, te=te, tc=tc, tg=tg):
                    q = s.do(g, td, nm, math.pi, sd)
                    if a["out"] == "save":
                        c = q.t0 + contact(nm)
                        s.add("fly", tc, c, p=tuple(q.ball(c)), high=0.15)
                        s.add("fly", c, c + 1.0, p=(GX - 7, dv * 7.5, 0.2), high=0.8)
                    else:
                        s.add("fly", tc, te, p=tg, high=0.15)
                        if a["out"] == "goal":
                            s.add("net", te, te + 5)
                        elif a["out"] == "post":
                            s.add("fly", te, te + 1.0, p=(GX - 9, -side * 4, 0.2), high=0.6)
                        else:
                            s.add("fly", te, te + 0.7, p=(tg[0] + 4, tg[1] * 1.2, max(0.2, tg[2] - 1.5)), high=0.4)

                def react(a=a, g=g, te=te):
                    good = a["e"]["scored"]
                    s.do(a["k"], te + 0.35, s.r.choice(["fist_pump", "jump_punch", "arms_wide"]) if good else s.r.choice(["hands_on_head", "sink_to_knees", "cry"]))
                    s.feel(a["k"], te, te + 4, "joy" if good else "cry")
                    for q in range(22):
                        s.feel(q, te + 0.2, te + 3.2, ("joy" if good else "sad") if q // 11 == a["i"] else ("sad" if good else "joy"))

                pend += [(tc - contact("penalty"), kick), (td, dive), (te + 0.35, react)]
                s.mark.append(dict(t=te, kind="pen", k=a["k"], gk=g, from_=t, out=a["out"], e=e, tc=tc))
            pend.sort(key=lambda q: q[0])
            while pend and t >= pend[0][0] - 1e-6:
                pend.pop(0)[1]()
            for k in range(23):
                a = s.acts[k][-1] if s.acts[k] else None
                if a and a.t0 <= t < a.t1:
                    s.pos[k] = a.root(t)
                    s.vel[k] = 0
                elif k in s.assign:
                    q, ta = s.assign[k]
                    d = q - s.pos[k]
                    L = float(np.hypot(*d))
                    s.pos[k] = s.pos[k] + d * min(1, max(0, min(1.6 * DT / max(L, 1e-6), 1))) if t < ta else q
            s.xy[:, n] = s.pos
            s.trace.append(dict(t0=t, b=np.array([GX - 11, 0.0])))
        s.pens = A


KEEP = {"gk_dive_low", "gk_dive_high", "gk_catch_low", "gk_catch_high", "gk_spread", "gk_punch", "handball", "block"}  # their ball belongs to a save, not to a dribble
Match.hands = False
Match.busy = 0.0
Match.own = 0
Match.b = np.zeros(2)
Match.aim = None
