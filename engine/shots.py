"""The shots that only the technique films need (engine/skill_short.py). Written like the moves in engine/skills.py."""
from .skills import JUMP, kick, move

kick("knuckle", swing=0.42, height=0.03, lean=(0.16, 0.12, 0.1), power=27, up=0.12, steps=4, toe=0.4, hop=0.02, stop=True)
kick("trivela", swing=0.36, follow=(0.95, 0.55), across=-0.45, lean=(0.08, -0.06, -0.08), power=24, up=0.16, az=-0.12, steps=3, toe=0.55)
kick("toe_poke", swing=0.1, follow=(0.62, 0.14), lean=(0.2, 0.16, 0.12), power=18, up=0.04, toe=-0.2)
kick("lob", swing=0.17, follow=(0.6, 0.24), lean=(0.1, -0.16, -0.14), power=11, up=0.8, steps=2, toe=-0.35)
kick("dipper", swing=0.4, follow=(0.72, 0.86), lean=(0.05, -0.16, -0.2), power=24, up=0.4, steps=4, toe=0.3)
kick("drive_long", swing=0.48, follow=(1.3, 0.66), lean=(0.22, 0.2, 0.2), power=30, up=0.14, steps=4, toe=0.5, hop=0.14)
kick("first_time", swing=0.18, follow=(0.78, 0.2), lean=(0.12, 0.08, 0.06), across=0.5, power=17, up=0.05, toe=0.0)
kick("shot_placed2", swing=0.24, follow=(0.85, 0.24), across=0.45, lean=(0.14, 0.08, 0.08), power=18, up=0.02, steps=2, toe=0.0)

# leaning away from a ball at hip height, the leg comes round like a door
move("side_volley", [
    (0, dict(L=(0.0, 0.13, 0), R=(-0.2, -0.14, 0.02), up=0.86, sL=0.5, sR=0.4, bL=0.7, bR=0.7)), (0.2, dict(L=(0.1, 0.2, 0), R=(-0.42, -0.42, 0.34), tr=0.8, x=0.0, y=0.02, up=0.83, h=-0.35, roll=-0.28, sL=0.6, sR=-0.4, bL=1.3, bR=1.0)),
    (0.34, dict(R=(-0.02, -0.72, 0.62), tr=0.6, y=0.08, roll=-0.62, up=0.84, h=-0.1, bL=1.4, bR=0.9)), (0.42, dict(R=(0.44, -0.5, 0.68), tr=0.5, y=0.1, roll=-0.72, h=0.2, up=0.84)), (0.56, dict(R=(0.72, 0.12, 0.6), h=0.65, roll=-0.5, y=0.1)),
    (0.76, dict(R=(0.5, 0.05, 0.16), tr=0.1, h=0.55, roll=-0.12, y=0.08, up=0.82, bL=0.7, bR=0.7)), (0.95, dict(R=(0.42, -0.1, 0), tr=0, h=0.3, roll=0, y=0.06, x=0.16, up=0.86, bL=0.35, bR=0.35))],
    [(0, (2.6, -0.4, 1.7)), (0.42, "c0")], [(0.42, "R")], out=(0.42, 24, 0.02, 0.0))

# lying in the air on the left side: the first leg goes up, the legs pass each other, the second one hits the ball
move("scissor", [
    (0, dict(L=(0.05, 0.13, 0), R=(-0.12, -0.13, 0), up=0.72, lean=0.2, sL=-0.7, sR=-0.7)), (0.18, dict(L=(0.42, 0.0, 0.62), R=(-0.05, -0.16, 0.08), tr=0.7, x=0.05, up=1.0, roll=-0.4, sL=1.2, sR=1.2, bL=1.0, bR=1.0, lean=0.05)),
    (0.32, dict(L=(0.62, -0.12, 1.12), R=(-0.34, -0.3, 0.72), tl=0.5, tr=0.9, x=0.08, y=0.14, up=1.16, roll=-1.0, bL=1.2, bR=0.8, sL=0.4, sR=0.6)), (0.46, dict(L=(-0.12, 0.0, 0.78), R=(0.66, -0.34, 1.3), tr=0.45, x=0.1, y=0.22, up=1.14, roll=-1.22, h=0.05)),
    (0.6, dict(L=(-0.3, 0.05, 0.58), R=(0.74, -0.02, 1.1), y=0.28, up=0.88, roll=-1.32, h=0.25)), (0.8, dict(L=(0.35, 0.0, 0.16), R=(0.62, 0.0, 0.42), tl=0, tr=0.2, y=0.34, up=0.24, roll=-1.45, bL=0.05, sL=1.5, bR=0.5)), (1.0, dict(L=(0.5, 0.0, 0.05), R=(0.6, -0.02, 0.2), up=0.17, roll=-1.5))],
    [(0, (2.6, -0.3, 2.1)), (0.46, "c0")], [(0.46, "R")], out=(0.46, 22, -0.02, 0.0))

# falling forward, the heel comes over the back
move("scorpion", [
    (0, dict(L=(0.05, 0.13, 0), R=(-0.2, -0.13, 0.02), up=0.82, lean=0.3)), (0.16, dict(L=(0.12, 0.13, 0), R=(-0.42, -0.13, 0.3), tr=0.9, x=0.2, up=0.76, lean=0.55, sL=1.1, sR=1.1, bL=0.8, bR=0.8)),
    (0.3, dict(L=(0.02, 0.13, 0.12), R=(-0.4, -0.12, 0.98), tl=0.7, tr=0.6, x=0.42, up=0.78, pitch=0.7, lean=0.3, sL=1.5, sR=1.5, bL=1.0, bR=1.0)), (0.42, dict(L=(-0.28, 0.13, 0.42), R=(0.02, -0.08, 1.36), tr=0.2, x=0.55, up=0.76, pitch=1.1, lean=0.1)),
    (0.56, dict(L=(-0.3, 0.13, 0.62), R=(0.2, -0.08, 1.16), x=0.68, up=0.56, pitch=1.3, sL=2.0, sR=2.0)), (0.76, dict(L=(-0.1, 0.14, 0.26), R=(-0.05, -0.12, 0.52), x=0.8, up=0.18, pitch=1.48, sL=2.3, sR=2.3)), (1.0, dict(x=0.86, L=(0.02, 0.14, 0.08), R=(0.0, -0.14, 0.1), up=0.16, pitch=1.5))],
    [(0, (-1.6, 0.4, 2.2)), (0.42, "c0")], [(0.42, "R", -0.3, 0.0, 0.16)], out=(0.42, 13, 0.25, 0.0))

# back to the goal: over the ball and back with the heel
move("backheel", [
    (0, dict(L=(0.12, 0.15, 0), R=(-0.2, -0.13, 0), up=0.85, lean=0.12)), (0.18, dict(R=(0.4, -0.15, 0.2), tr=-0.2, x=0.12, lean=0.0, up=0.84, bL=0.7, bR=0.6, sR=-0.4, sL=0.5)), (0.28, dict(R=(0.46, -0.15, 0.1), tr=-0.15)),
    (0.38, dict(R=(0.16, -0.15, 0.04), tr=0.0, lean=0.18)), (0.5, dict(R=(-0.42, -0.15, 0.32), tr=0.5, x=0.1, lean=0.42, up=0.83, sR=0.9, sL=-0.3)), (0.72, dict(R=(-0.24, -0.14, 0.08), tr=0.4, lean=0.2, up=0.85)), (0.9, dict(R=(0.05, -0.15, 0), tr=0, x=0.08, lean=0.1, up=0.86, bL=0.35, bR=0.35, sR=0.2, sL=0.2))],
    [(0, "c0"), (0.38, "c0")], [(0.38, "R", -0.56, 0, 0)], out=(0.38, 13, 0.03, 3.14))

# a turn of the head, no blow
move("glance", JUMP + [
    (0.3, dict(L=(0.1, 0.12, 0.3), R=(0.12, -0.12, 0.08), tr=0.8, tl=0.6, x=0.08, up=0.98, sL=1.0, sR=0.9, bL=0.7, bR=0.7, lean=0.0, look=-0.3)), (0.42, dict(L=(-0.12, 0.13, 0.44), R=(-0.05, -0.13, 0.28), x=0.2, up=1.12, lean=0.05, look=-0.2)),
    (0.52, dict(L=(-0.05, 0.13, 0.46), R=(0.02, -0.13, 0.32), x=0.28, up=1.13, lean=0.22, hs=0.25, hx=0.15, look=0.25, sL=0.5, sR=0.5)), (0.66, dict(look=1.0, hs=0.35, up=1.04, L=(0.2, 0.14, 0.24), R=(0.25, -0.13, 0.2), x=0.36)), (0.82, dict(L=(0.3, 0.16, 0), R=(0.4, -0.16, 0), tl=0, tr=0, up=0.8, x=0.4, hx=0, hs=0.1, look=0.8)), (1.0, dict(up=0.87, x=0.42, lean=0.1, hs=0, look=0.6, bL=0.35, bR=0.35))],
    [(0, (3.4, 0, 1.4)), (0.52, "c0")], [(0.52, "HD", -0.06, 0.05, 0.04)], out=(0.52, 16, -0.05, 1.0))
