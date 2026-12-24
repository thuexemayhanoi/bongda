"""20 second skills demo, fictional teams, built on engine/skills.py.
python3 demo/skills_film.py check | still 4.9 6.6 ... | seg 0..7

One move from midfield to goal: half-turn, step-over, elastico, rabona cross, diving header.
RUN holds the players (path + skills), ballp() the ball, SH the camera cuts.
"""
import json, math, os, subprocess, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
from engine import laws, stickball as eng
from engine.poses import POSES
from engine.skills import MOVES, Actor, dribble, ease, flight, mix
from engine.stickball import Cam, H, INK, TEAM, W, WHITE, YELLOW, nz, shot, skel, text

eng.NAMES = ("ORANGE", "BLUE")
pi = math.pi
ss = lambda x, a=0.0, b=1.0: ease((x - a) / (b - a))
lerp = lambda a, b, k: np.array(a, float) + (np.array(b, float) - np.array(a, float)) * k

# ---------- the move.  seconds of play
T_TURN, T_PASS, T_TAKE, T_STEP, T_ELAS, T_RAB, T_HEAD = 0.35, 1.95, 3.6, 4.4, 6.2, 8.35, 9.41
C_PASS, C_RAB, C_HEAD, T_NET = T_PASS + 0.42, T_RAB + 0.46, T_HEAD + 0.44, 10.25
END = 11.2
RUN = [
    Actor("A", 6, [(-0.5, 4.6, 3.6), (0.35, 4, 4), (1.95, 7, 2.4), (4, 14, 0), (8, 30, -3), (END, 35, -3)], [(T_TURN, "half_turn", dict(h=pi - 0.5)), (T_PASS, "pass_through", dict(h=-0.82))], t0=-0.5),
    Actor("A", 7, [(-0.5, 7, -22), (1.5, 12.5, -21.5), (3.6, 24, -19.6), (4.4, 28.6, -19.6), (6.2, 35.6, -20), (7.85, 41, -19.6), (8.35, 43.2, -17), (END, 47, -12)], [(T_STEP, "step_over", dict(side="L", h=0)), (T_ELAS, "elastico", dict(side="L", h=0)), (T_RAB, "rabona", dict(h=0.8))], t0=-0.5),
    Actor("A", 9, [(-0.5, 20, 6), (3, 28, 5), (6, 35, 4), (8, 39.4, 1.2), (9.41, 45, -1.1)], [(T_HEAD, "diving_header", dict(h=0.08))], t0=-0.5, t1=END),
    Actor("A", 10, [(-0.5, 14, 11), (3, 23, 10), (6, 33, 9), (9, 42, 7), (END, 45, 6)], t0=-0.5),
    Actor("A", 11, [(-0.5, 16, 24), (3, 27, 23), (6, 38, 18), (9, 46, 10), (END, 48, 8)], t0=-0.5),
    Actor("A", 2, [(-0.5, -6, -20), (4, 6, -20), (8, 20, -19), (END, 26, -18)], t0=-0.5),
    Actor("B", 8, [(-0.5, 13, 8), (0.9, 8.6, 6.4), (1.3, 7.6, 5.6), (4, 14, 3), (8, 28, 1), (END, 33, 0)], [(1.3, "standing_tackle", dict(h=-2.5))], t0=-0.5),
    Actor("B", 3, [(-0.5, 30, -13), (2.5, 34, -16.5), (3.5, 33.6, -18.4), (4.0, 32.6, -19), (7.5, 33, -15.6), (9, 36.5, -13), (END, 40, -11)], [(3.95, "jockey", dict(h=pi, **{"for": 0.78})), (4.8, "standing_tackle", dict(h=2.45))], t0=-0.5),
    Actor("B", 4, [(-0.5, 31, -4), (3.5, 40, -9), (5.4, 43.2, -16.8), (6.22, 40.7, -18.8)], [(6.22, "slide_tackle", dict(h=pi - 0.03))], t0=-0.5, t1=END),
    Actor("B", 5, [(-0.5, 29, 3), (3, 35, 3), (6, 40, 4), (9, 43.6, 4.4), (10.2, 45.6, 3.4), (END, 46, 3.2)], t0=-0.5),
    Actor("B", 2, [(-0.5, 24, 20), (3, 33, 19), (6, 42, 15), (9, 47, 8.6), (END, 48, 7)], t0=-0.5),
    Actor("B", 6, [(-0.5, 12, 0), (3, 22, 1), (6, 32, 2), (9, 40, 4), (END, 42, 4)], t0=-0.5),
    Actor("KB", 1, [(-0.5, 51.2, -0.4)], [(-0.5, "gk_set", dict(h=pi + 0.12, **{"for": 10.42})), (9.92, "gk_dive_low", dict(side="L", h=pi))], t0=-0.5, t1=END),
    Actor("A", 4, [(-0.5, -5.2, 8.6), (3, -2, 6), (END, 14, 2)], t0=-0.5),
    Actor("R", 0, [(-0.5, 3, 17), (3, 11, 14), (6, 22, 10), (9, 32, 8), (END, 36, 7)], t0=-0.5),
]
A6, A7, A9 = RUN[0], RUN[1], RUN[2]
next(a for a in RUN if a.team == "KB").h[:] = pi  # he stands still, so his path gives no direction
played = lambda a, t: a.at(t)["ball"]
BP, BR = played(A6, C_PASS - 1e-3), played(A7, C_RAB - 1e-3)
BH = played(A9, C_HEAD)
NET = np.array([54.2, 2.7, 0.75])


def carry(a, t):
    "ball of a player who runs with it, joined to the skills on the way"
    b = dribble(a.at(t))
    for q0, q1, *_ in a.acts:
        if q0 <= t <= q1:
            return played(a, t)
        if q0 - 0.3 < t < q0:
            return lerp(b, played(a, q0), ss(t, q0 - 0.3, q0))
        if q1 < t < q1 + 0.3:
            e, v = played(a, q1), (played(a, q1) - played(a, q1 - 0.05)) / 0.05
            return lerp(e + v * (t - q1), b, ss(t, q1, q1 + 0.3))
    return b


def ballp(t):
    a0, a1 = A6.acts[0][:2]
    if t < a0:
        b, v = played(A6, a0), (played(A6, a0 + 0.05) - played(A6, a0)) / 0.05
        return b + v * (t - a0)
    if t < a1:
        return played(A6, t)
    if t < T_PASS:
        return lerp(played(A6, a1), BP, (t - a1) / (T_PASS - a1))
    if t < C_PASS:
        return BP
    if t < T_TAKE:
        k = (t - C_PASS) / (T_TAKE - C_PASS)
        return flight(BP, carry(A7, T_TAKE), k * (1.22 - 0.22 * k), 0.0, 0.5)
    if t < C_RAB:
        return carry(A7, t)
    if t < C_HEAD:
        return flight(BR, BH, (t - C_RAB) / (C_HEAD - C_RAB), 2.3, -0.8)
    if t < T_NET:
        return flight(BH, NET, (t - C_HEAD) / (T_NET - C_HEAD), 0.12)
    d = t - T_NET
    z, y = NET[2] - 4.9 * d * d, NET[1] + 0.25 * min(d, 1)
    if z < 0.2:
        q = d - math.sqrt((NET[2] - 0.2) / 4.9)
        z = 0.2 + max(0, 1.2 * q - 4.9 * q * q)
    return np.array([NET[0] - 0.35 * ss(d, 0.05, 0.5), y, z])


def state(t):
    P = []
    for a in RUN:
        p = a.at(t)
        if a.team in ("B", "KB") and t > C_HEAD:
            p["emo"] = "fear"
        if a is RUN[7] and t > 4.9 or a is RUN[8] and t > 6.6:
            p["emo"] = "fear"
        if a.team == "B" and a.n not in (4,) and t > T_NET:
            p["pose"] = mix(p["pose"], POSES["despair"], ss(t, T_NET + 0.1 + 0.05 * a.n, T_NET + 0.5 + 0.05 * a.n))
        if a.team == "A" and t > T_NET:
            p["emo"] = "joy"
            if a is not A9:
                w = 0.18 * math.sin(t * 10 + a.n)
                p["pose"] = mix(p["pose"], {**p["pose"], "sL": 2.7 + w, "eL": 0.25, "sR": 2.6 - w, "eR": 0.35, "bL": 0.4, "bR": 0.4}, ss(t, T_NET + 0.1, T_NET + 0.35))
        P.append(p)
    return P


def party(t):
    "after the goal: the scorer slides on his knees to the corner, the others arrive. t from 0"
    P = []
    x = 41.5 + 4.6 * (1 - math.exp(-1.5 * t))
    w = 0.18 * math.sin(t * 9)
    P.append(dict(t="A", n=9, x=x, y=26.2 + 0.5 * (x - 41.5), h=-pi / 2 + 0.35, emo="joy", pose={**POSES["knee_slide"], "bL": 1.95 + w, "bR": 1.95 - w}))
    for i, (n, x1, y1) in enumerate([(7, 43.5, 30.6), (6, 48.6, 30.2), (10, 50.6, 31.4), (11, 41.2, 31.8)]):
        k = 1 - math.exp(-2.4 * t)
        q = [x1 - 7 * (1 - k), y1 - 1.5 * (1 - k)]
        v = 7 * 2.4 * math.exp(-2.4 * t)
        hop = ss(t, 0.7, 1.2)
        j = abs(math.sin(t * 6.2 + n * 1.1))
        b = 1 - ss(j, 0, 0.35)
        w = 0.18 * math.sin(t * 10 + n)
        up = {"sL": 2.75 + w, "eL": 0.2, "sR": 2.65 - w, "eR": 0.3, "bL": 0.4, "bR": 0.4}
        run = {**eng.run(7 * k * 1.17 + n, min(8, v)), **up}
        P.append(dict(t="A", n=n, x=q[0], y=q[1], h=(-pi / 2 + (46 - x1) * 0.06) * hop, emo="joy", pose=mix(run, {"hL": 0.12 + 0.45 * b, "kL": 0.2 + 0.9 * b, "hR": 0.02 + 0.45 * b, "kR": 0.25 + 0.9 * b, "lean": 0.05 + 0.15 * b, **up, "hop": 0.5 * j}, hop)))
    return P


# ---------- cameras
SH = [(0, 3.3), (3.3, 7.6), (7.6, 9.12), (9.12, 11.0), (11.0, 13.3), (13.3, 15.65), (15.65, 17.85), (17.85, 20)]
CAPS = [(l["start"], l["end"], l["caption"]) for l in json.load(open(os.path.join(HERE, "skills_script.json"), encoding="utf8"))["lines"]]
WIPES = (13.3, 17.85)
avg = lambda f, t, w=0.4: np.mean([f(t + d) for d in np.linspace(-w, w, 9)], 0)
spot = lambda a: (lambda t: np.array([float(np.interp(t, a.T, a.x)), float(np.interp(t, a.T, a.y))]))


def tag(c, t):
    c.select_font_face("Barlow Condensed", 0, 1)
    c.set_font_size(44)
    w = c.text_extents(t)[4] + 60
    c.rectangle(W - 64 - w, 54, w, 62)
    c.set_source_rgb(*YELLOW)
    c.fill()
    text(c, t, W - 64 - w / 2, 100, 44, INK, al=0.5)


def wipe(c, k):
    if not 0 < k < 1:
        return
    x = -900 + k * (W + 1800)
    for o, w, col in ((-260, 170, INK), (0, 520, TEAM["A"]["sh"]), (400, 150, YELLOW)):
        c.move_to(x + o - w / 2 - 180, H), c.line_to(x + o + w / 2 - 180, H), c.line_to(x + o + w / 2 + 180, 0), c.line_to(x + o - w / 2 + 180, 0)
        c.close_path(), c.set_source_rgb(*col), c.fill()


def card(c, k):
    y = 250 - 60 * (1 - k)
    c.push_group()
    for r, col in (((420, y, 1080, 250), (0.05, 0.05, 0.09)), ((420, y, 540, 14), TEAM["A"]["sh"]), ((960, y, 540, 14), TEAM["B"]["sh"])):
        c.rectangle(*r), c.set_source_rgba(*col, 0.94), c.fill()
    text(c, "FULL TIME", 960, y + 66, 44, YELLOW, al=0.5), text(c, "ORANGE", 620, y + 184, 82, WHITE, al=0.5), text(c, "BLUE", 1300, y + 184, 82, WHITE, al=0.5)
    text(c, "1 - 0", 960, y + 200, 118, WHITE, font="Anton", al=0.5, bold=False)
    c.pop_group_to_source(), c.paint_with_alpha(k)


def replay_time(v):
    "play time shown at video time v, or None outside the replays"
    if SH[5][0] <= v < SH[5][1]:
        return 6.18 + (v - SH[5][0]) * 0.42
    if SH[6][0] <= v < SH[6][1]:
        return 9.44 + (v - SH[6][0]) * 0.42


def frame(v, out=None):
    i = max(j for j, (a, b) in enumerate(SH) if v >= a - 1e-9)
    a, b = SH[i]
    u = (v - a) / (b - a)
    st = replay_time(v) or v
    eng.TM = st
    kw = dict(cap=next((x[2] for x in CAPS if x[0] <= v < x[1]), None), energy=0.3)
    hud = lambda n: kw.update(hud=(n, 0, f"{89 + int(v * 6 // 60)}:{int(v * 6 % 60):02d}"))
    net = lambda t: math.exp(-2.6 * (t - T_NET)) * (0.35 + 0.65 * math.cos(11 * (t - T_NET))) if t >= T_NET else 0
    eng.HA, tr, label, P, bl = 0, None, None, None, None
    if i == 0:
        q = avg(lambda t: ballp(max(-0.4, t))[:2], v, 0.5)
        k = ss(v, 2.1, 3.3)
        cam = Cam(lerp((7, -27, 7.5), (12, -44, 12), k), (*lerp((q[0] + 0.6, q[1], 0.8), (q[0] + 3, q[1] + 3, 0), k),), 2500 - 400 * k)
        hud(0)
    elif i == 1:
        q = avg(spot(A7), v, 0.45)
        cam = Cam((q[0] + 0.4 + 1.6 * u, q[1] - 8.8, 1.5), (q[0] + 1.5, q[1] + 2, 1.35), 1330)
        kw.update(dof=2.2, energy=0.45 + 0.2 * u), hud(0)
    elif i == 2:
        q = avg(spot(A7), v, 0.35)
        cam = Cam((q[0] + 5.4 - 0.6 * u, q[1] - 6.0, 2.05), (q[0] + 0.7, q[1] + 0.5, 1.3), 1330)
        kw.update(dof=2.2, energy=0.6), hud(0)
    elif i == 3:
        k = ss(v, 9.5, 10.25)
        cam = Cam(lerp((42.2, -10.6, 1.2), (43.4, -9.8, 1.3), ss(u)), lerp((45.2, 0.2, 1.9), (49.2, 1.0, 1.5), k), 1180)
        kw.update(dof=2.0, energy=0.6 + 0.4 * ss(v, T_NET, T_NET + 0.25)), hud(int(v > 10.6))
        eng.HA = net(v)
        if v > T_NET:
            e = math.exp(-4 * (v - T_NET)) * 0.015
            cam = Cam(cam.p, cam.p + cam.d + cam.r * e * math.sin(v * 61) + cam.u * e * math.sin(v * 47), cam.f)
    elif i == 4:
        k = v - a
        P = party(k)
        cam = Cam(lerp((43.6, 16.8, 1.3), (45.6, 17.4, 1.2), ss(u)), lerp((44.6, 27, 2.2), (46, 27.5, 2.25), ss(u)), 1240 + 110 * u)
        pop = 1 + 0.6 * math.exp(-9 * k) * math.cos(16 * k)
        kw.update(hud=(1, 0, "90:06"), dof=1.6, energy=1, confetti=True, conf_t=k, big=("GOAL!!!", 1470, 270, 250, max(0.05, min(1, k / 0.12)) * pop, -0.06 + 0.02 * math.sin(k * 8)))
    elif i == 5:
        q = spot(A7)(6.7)
        cam = Cam((q[0] + 5.6 - 0.8 * u, q[1] - 4.6 - 0.8 * u, 1.95), (q[0] + 0.5, q[1] + 0.8, 1.15), 1120)
        kw.update(dof=2.6, energy=0.4)
        label = "REPLAY: ELASTICO"
    elif i == 6:
        k = ss(st, 9.7, 10.2)
        cam = Cam(lerp((56.8, -3.3, 1.75), (56.6, -2.3, 1.7), ss(u)), lerp((47.8, -0.6, 1.45), (48.8, 1.0, 1.25), k), 1130)  # from behind the net
        kw.update(dof=2.6, energy=0.4 + 0.6 * ss(st, T_NET, T_NET + 0.15))
        eng.HA = net(st)
        label = "REPLAY: DIVING HEADER"
    else:
        P = party(2.6 + v - a)
        cam = Cam((41.5 - 1.5 * u, 11.5 - 2.5 * u, 2.6 + 1.2 * u), (45.8, 29, 3.3), 1450)
        kw.update(energy=1, confetti=True, conf_t=(v - a) * 0.8 + 0.3)
    if P is None:
        P, bl = state(st), ballp(st)
        if (C_HEAD < st < T_NET + 0.02) or (C_RAB < st < C_HEAD and i != 6):
            tr = [ballp(x) for x in np.linspace(max(C_RAB, st - 0.14), st, 12)]

    def over(c):
        if label:
            tag(c, label)
        if i == 7:
            card(c, ss(v, a + 0.25, a + 0.65))
        for w in WIPES:
            wipe(c, (v - w + 0.3) / 0.6)

    return shot(cam, P, bl, out, hit=NET if i in (3, 6) else None, trail=tr, over=over, **kw)


def check():
    bad = []
    for a in RUN:
        f = a.faults()
        print(a.team, a.n, {k: round(q, 1) for k, q in f.items()})
        if f["speed"] > 10 or f["jump"] > 30:
            bad.append((a.team, a.n))
    B = np.array([ballp(t) for t in np.arange(0, END, 1 / 120)])
    v = np.linalg.norm(np.diff(B, axis=0), axis=1) * 120
    print("ball: fastest %.1f m/s at %.2f s" % (v.max(), v.argmax() / 120), "lowest %.2f" % B[:, 2].min())
    for t in np.arange(0, END, 1 / 30):  # nobody stands inside somebody else
        P = [(a.team, a.n, *spot(a)(t)) for a in RUN]
        for m in range(len(P)):
            for n in range(m):
                if math.hypot(P[m][2] - P[n][2], P[m][3] - P[n][3]) < 0.55:
                    bad.append((round(t, 2), P[m][:2], P[n][:2]))
    others = [float(spot(a)(C_RAB)[0]) for a in RUN if a.team in ("B", "KB")]
    off = laws.offside(float(spot(A9)(C_RAB)[0]), others, float(BR[0]), 2026)
    print("offside at the cross:", off, "| header at", BH.round(2), "| rabona at", BR.round(2))
    print("CHECK", bad[:12] or "PASS")


if __name__ == "__main__":
    os.makedirs("out", exist_ok=True)
    if sys.argv[1] == "check":
        check()
    elif sys.argv[1] == "still":
        for x in sys.argv[2:]:
            frame(float(x), f"out/sk_{float(x):05.2f}.jpg")
    else:
        i = int(sys.argv[2])
        a, b = SH[i]
        n0, n1 = round(a * 30), round(b * 30)
        o = f"out/skseg{i}.tmp.mp4"
        p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr0", "-s", "1920x1080", "-r", "30", "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-crf", "17", "-preset", "veryfast", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-video_track_timescale", "30000", o], stdin=subprocess.PIPE)
        for f in range(n0, n1):
            p.stdin.write(frame(f / 30).tobytes())
        p.stdin.close()
        assert p.wait() == 0
        os.rename(o, f"out/skseg{i}.mp4")
        print("seg", i, n1 - n0)
