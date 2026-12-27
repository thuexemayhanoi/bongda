"""More moves for the penalty films: goalkeeper tricks, dives of any width, a slip, putting the ball on the spot."""
import math
from .skills import BASE, MOVES, SET, Move, kick, move, solve

big = dict(L=(0, 0.3, 0), R=(0, -0.3, 0), up=0.8, lean=0.12, bL=1.25, bR=1.25, sL=0.1, sR=0.1, eL=0.25, eR=0.25)
move("gk_big", [(0, big), (0.22, dict(up=0.72)), (0.44, dict(up=0.8)), (0.6, dict(up=0.8, bL=1.7, bR=1.7)), (0.9, dict(bL=1.25, bR=1.25))], loop=True)
move("gk_sway", [(0, SET), (0.35, dict(y=0.22, roll=-0.1, up=0.74)), (0.7, dict(y=0, roll=0, up=0.77)), (1.05, dict(y=-0.22, roll=0.1, up=0.74)), (1.4, dict(y=0, roll=0, up=0.77))], loop=True)
# legs of rubber: knees in, knees out, the hips go round
kn = lambda y, r, u, a, b: dict(y=y, roll=r, up=u, L=(0, a, 0), R=(0, -b, 0))
move("gk_wobble", [(0, dict(lean=0.05, bL=0.95, bR=0.95, eL=1.2, eR=1.2, sL=0.1, sR=0.1, **kn(0, 0, 0.8, 0.26, 0.26))), (0.16, kn(0.13, -0.2, 0.68, 0.34, 0.16)), (0.32, kn(0, 0.05, 0.76, 0.2, 0.2)), (0.48, kn(-0.13, 0.2, 0.68, 0.16, 0.34)), (0.64, kn(0, 0, 0.8, 0.26, 0.26))], loop=True)


def dive(name, top, far):
    "to the goalkeeper's left. top: height of the hands, far: 1 = full stretch, 0.3 = almost on the spot"
    hi = top > 0.9
    u = 0.98 if hi else 0.52
    z = lambda k: max(0.02, u + k)
    f = far
    move(name, [
        (0, SET), (0.14, dict(L=(0.04, 0.24 + 0.26 * f, 0), y=0.16 * f, up=0.64, HL=(0.3, 0.45, 0.8), HR=(0.3, 0.0, 0.8))),
        (0.3, dict(y=0.68 * f, up=u * 0.86, roll=(-0.75 if hi else -1.0) * (0.5 + 0.5 * f), lean=0.12, L=(0.0, 0.2 + 0.26 * f, 0.04), R=(0.05, -0.05, z(-0.55) + 0.05), tl=0.9, HL=(0.14, 1.05, top * 0.8 + 0.1), HR=(0.18, 0.98, top * 0.85 + 0.2))),
        (0.46, dict(y=1.22 * f, up=u, roll=(-1.15 if hi else -1.38) * (0.5 + 0.5 * f), L=(0.0, 0.46 * f, z(-0.42)), R=(0.12, 0.5 * f, z(-0.2) + 0.14), HL=(0.12, 1.02 if hi else 1.1, top), HR=(0.15, 0.98 if hi else 1.07, top + 0.12))),
        (0.66, dict(y=1.62 * f, up=0.4 if hi else 0.2, roll=-1.45, L=(0.0, 0.82 * f, 0.14), R=(0.14, 0.86 * f, 0.34), HL=(0.12, 1.12, 0.3), HR=(0.15, 1.08, 0.42))),
        (0.84, dict(y=1.82 * f, up=0.17, roll=-1.5, L=(0.02, 1.02 * f, 0.04), R=(0.16, 1.1 * f, 0.2), HL=(0.14, 1.12, 0.16), HR=(0.17, 1.08, 0.28))), (1.05, dict(y=1.86 * f))],
        [(0, (6, 1.6, 0.1)), (0.46, "c0")], [(0.46, "HS", 0.04)], out=(0.46, 9, 0.2, 1.45))


for n, top in (("low", 0.24), ("mid", 0.95), ("high", 1.62)):
    for i, far in enumerate((0.3, 0.7, 0.88, 1.0)):
        dive(f"dive_{n}_{i}", top, far)

move("place_ball", [
    (0, dict(L=(0.1, 0.16, 0), R=(-0.1, -0.16, 0), HR=(0.3, -0.12, 0.95), HL=(0.3, 0.12, 0.95))), (0.5, dict(up=0.5, lean=0.95, x=0.0, HR=(0.5, -0.1, 0.2), HL=(0.5, 0.1, 0.2), R=(-0.25, -0.16, 0.05), tr=0.7)),
    (0.95, dict(up=0.5, HR=(0.5, -0.12, 0.16), HL=(0.5, 0.12, 0.16))), (1.15, dict(up=0.6, lean=0.8, HR=(0.42, -0.25, 0.4), HL=(0.42, 0.25, 0.4))), (1.6, dict(up=0.87, lean=0.1, R=(-0.1, -0.16, 0), tr=0, HR=(0.1, -0.3, 0.75), HL=(0.1, 0.3, 0.75))), (2.0, {})],
    [(0, "c0"), (0.5, "c1"), (0.95, "c1"), (2.0, "c1")], [(0, "HS"), (0.5, "HS")])

# the standing foot goes away at the moment of the kick: he still hits it, and lands on his back
m = MOVES["penalty"]
T = [float(t) for t in m.T]
tc = m.out[0]
K = [(t, m.key(t)) for t in T if t < tc - 0.05]
c = m.key(tc)
L0 = c["L"]
slide = lambda dx, z=0.0: (float(L0[0] + dx), float(L0[1]), z)
K += [(tc - 0.03, {**m.key(tc - 0.03), "L": slide(0.12)}), (tc, {**c, "L": slide(0.26), "up": 0.76, "lean": -0.2, "roll": 0.12}),
      (tc + 0.16, {**c, "L": slide(0.62, 0.05), "R": (float(c["R"][0]) + 0.5, -0.1, 0.5), "up": 0.46, "lean": -0.25, "pitch": -0.75, "sL": -0.8, "sR": -0.8, "bL": 0.8, "bR": 0.8, "tl": 0.3, "x": float(c["x"]) + 0.12}),
      (tc + 0.34, {**c, "L": slide(0.78, 0.08), "R": (float(c["R"][0]) + 0.55, -0.16, 0.28), "up": 0.16, "lean": -0.1, "pitch": -1.35, "sL": -0.5, "sR": -0.5, "bL": 1.0, "bR": 1.0, "x": float(c["x"]) + 0.18}),
      (tc + 0.7, {**c, "L": slide(0.6, 0.03), "R": (float(c["R"][0]) + 0.35, -0.16, 0.05), "up": 0.17, "lean": 0.5, "pitch": -0.9, "sL": -0.7, "sR": -0.7, "bL": 0.5, "bR": 0.5, "tl": 0, "tr": 0, "x": float(c["x"]) + 0.2})]
MOVES["slip_kick"] = Move("slip_kick", K, [(0, "c0"), (tc, "c0")], [(tc, "R")], out=(tc, 20, 0.06, 0.1))

kick("penalty_long", swing=0.36, follow=(1.1, 0.5), across=0.25, power=26, up=0.1, az=0.1, steps=6, hop=0.02)
kick("penalty_short", swing=0.24, follow=(0.85, 0.28), across=0.35, power=20, up=0.06, az=0.14, steps=2)
LINKED = solve({**BASE, "bL": 1.38, "bR": 1.38, "eL": 0.25, "eR": 0.25, "sL": 0.05, "sR": 0.05, "up": 0.87})[0]
