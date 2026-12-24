"""Full-screen cards: the ground and the two line-ups. Countries in alphabetical order, nothing about the result."""

import json, math, os
import numpy as np
from . import stickball as e
from . import stadium

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
load = lambda n: json.load(open(f"{ROOT}/data/{n}.json", encoding="utf8"))
FIN = {f["year"]: f for f in load("finals")}
STAD, LINE = load("stadiums"), load("lineups")
TITLE = lambda y: f"WORLD CUP {y}  " + ("DECIDING MATCH" if y == 1950 else "FINAL")


def fit(c, t, x, y, size, width, col, font="Anton", al=0):
    "text that shrinks until it fits the width"
    c.select_font_face(font, 0, 0 if font == "Anton" else 1)
    c.set_font_size(size)
    w = c.text_extents(t)[4]
    e.text(c, t, x, y, size * min(1, width / w), col, font=font, al=al, bold=font != "Anton")


def ground(year, out=None):
    "opening shot of the stadium from the air, with its name"
    f, s = FIN[year], STAD[str(year)]
    e.set_match(f)

    def over(c):
        c.rectangle(0, e.H - 178, e.W, 178)
        c.set_source_rgba(*e.INK, 0.86)
        c.fill()
        c.rectangle(0, e.H - 178, 16, 178)
        c.set_source_rgb(*e.YELLOW)
        c.fill()
        fit(c, s["name"].upper(), 64, e.H - 78, 88, 1120, e.WHITE)
        fit(c, f"{s['city']}, {s['country']}", 66, e.H - 26, 40, 1100, (0.82, 0.84, 0.88), "Barlow Condensed")
        fit(c, TITLE(year), e.W - 60, e.H - 96, 44, 620, e.YELLOW, "Barlow Condensed", 1)
        note = f"Opened {s['opened']}" + (f"   Capacity about {s['capacity']:,}" if s["capacity"] else "")
        fit(c, note, e.W - 60, e.H - 38, 36, 620, (0.82, 0.84, 0.88), "Barlow Condensed", 1)

    return e.STADIUM.wide(out, f["light"], over=over)


def teams(year, out=None):
    "both line-ups: country, shirt, eleven names, coach"
    import cv2

    f = FIN[year]
    names = e.set_match(f)
    s, c = e.surf()
    c.set_source_rgb(0.1, 0.3, 0.17)
    c.paint()
    for i in range(0, 12, 2):  # mown stripes
        c.rectangle(i * e.W / 12, 0, e.W / 12, e.H)
    c.set_source_rgb(0.12, 0.34, 0.19)
    c.fill()
    e.text(c, TITLE(year), e.W / 2, 66, 46, e.YELLOW, al=0.5)
    e.text(c, f"{STAD[str(year)]['name']}, {STAD[str(year)]['city']}", e.W / 2, 112, 34, e.WHITE, al=0.5)
    for k, (t, name) in enumerate(zip("AB", names)):
        q = next(v for v in LINE[str(year)] if v["team"] == name)
        x0, w = 60 + k * 915, 885
        K = e.TEAM[t]
        c.rectangle(x0, 146, w, 880)
        c.set_source_rgba(*e.INK, 0.8)
        c.fill()
        c.rectangle(x0, 274, 400, 752)
        c.set_source_rgb(0.9, 0.92, 0.88)
        c.fill()
        c.rectangle(x0, 146, w, 128)
        c.set_source_rgb(*K["sh"])
        c.fill()
        if K["pat"] != "solid":
            for i in range(0, 20, 2):
                c.rectangle(x0 + i * w / 20, 262, w / 20, 12)
            c.set_source_rgb(*K["sh2"])
            c.fill()
        fit(c, name.upper(), x0 + w / 2, 244, 92, w - 60, e.ink_on(K["sh"]), al=0.5)
        # the player: a camera placed so that the figure stands in the left part of the panel
        cam = e.Cam((0, -7.2, 1.5), (0, 0, 1.28), 1230)
        cx = x0 + 200
        c.save()
        c.rectangle(x0, 274, 400, 752)
        c.clip()
        c.translate(cx - e.W / 2, 92)
        p = dict(t=t, n=q["starters"][-1]["number"] or 9, x=0, y=0, h=-math.pi / 2 + (0.22 if k == 0 else -0.22), pose=e.run(1.0, 0), emo="focus")
        p["J"] = e.skel(p)
        e.shadows(c, cam, [p["J"]], "day")
        e.player(c, cam, p)
        c.restore()
        for i, m in enumerate(q["starters"]):
            y = 338 + i * 53
            if m["number"]:
                e.text(c, str(m["number"]), x0 + 478, y, 42, e.YELLOW, al=1)
            fit(c, m["name"] + (" (C)" if m.get("captain") else ""), x0 + 500 if m["number"] else x0 + 440, y, 44, 360 if m["number"] else 420, e.WHITE, "Barlow Condensed")
        fit(c, "Coach: " + q["coach"].split(" (")[0], x0 + 440, 990, 36, 420, (0.8, 0.83, 0.88), "Barlow Condensed")
    s.flush()
    img = e.arr(s).copy()
    if out:
        cv2.imwrite(out, img[..., :3], [1, 92])
    return img


def _side(L, year, ref=None):
    "positions from laws.py into players for stickball.shot(): everybody looks at the ball"
    from . import laws, skills

    pos, b = L
    out = []
    for i, (s, n, x, y) in enumerate(pos):
        gk = n == 1
        h = math.atan2(b[1] - y, b[0] - x) if (x, y) != tuple(b) else 0
        p = skills.solve({**skills.BASE, **skills.SET})[0] if gk else skills.solve({**skills.BASE, "up": 0.86 - 0.01 * (i % 3), "h": 0})[0]
        q = dict(t=("K" + s) if gk else s, n=n, x=x, y=y, h=h, pose=p, emo="focus")
        out.append(q)
    return out + ([ref] if ref else [])


def law(year, name, out=None):
    "explain one law with a picture, as it was in that year"
    from . import laws

    f, r = FIN[year], laws.LAWS[name]
    assert laws.applies(name, year), f"{name} did not apply in {year}"
    e.set_match(f)
    kind, _, signal = (r["scene"] or "kickoff").partition(":")
    marks, bl = [], None  # marks: lines on the grass, drawn over the picture
    if kind == "signal":
        flag = signal.startswith("flag")
        m = laws.SIGNALS[signal]
        ps = [laws.official(signal, laws.PEAK.get(signal, m.len / 2), 10, -34.8 if flag else 0, laws.VIEW.get(signal, math.pi / 2 if flag else -math.pi / 2 + 0.35))]
        cam = e.Cam((6.5, -26, 2.2), (9.2, -34.8, 1.55), 1500) if flag else e.Cam((8, -8.6, 2), (8.7, 0, 1.55), 1500)
    elif kind == "offside":
        old = name == "offside_level_old"
        line = 34.0
        L = [("B", 1, 50.5, 0.4), ("B", 5, line, -5), ("B", 4, 31.2, 4), ("B", 3, 30, 11), ("A", 9, line if name != "offside_two" else 38.2, 1.2), ("A", 10, 21, -3.4), ("A", 7, 24, 12), ("B", 6, 23, -0.5)]
        ps, bl = _side((L, (21.8, -3.4)), year), (21.8, -3.4, 0.2)
        off = laws.offside(L[4][2], [q[2] for q in L if q[0] == "B"], bl[0], year)
        marks = [((line, -34), (line, 34), (0.95, 0.2, 0.2) if off else e.YELLOW)]
        cam = e.Cam((line - 7, -36, 13), (line - 2, 1, 0.4), 1700)
    elif kind == "penalty":
        ps, bl = _side(laws.penalty(year), year), (*laws.penalty(year)[1], 0.2)
        cam = e.Cam((30, -31, 12), (42, 0.5, 0.3), 1450)
    elif kind == "wall":
        q = laws.wall((29, -7), 4, year)
        ps, bl = _side(q, year), (29, -7, 0.2)
        d = [w for w in q[0] if w[0] == "B" and 4 <= w[1] <= 7]
        mx, my = sum(w[2] for w in d) / 4, sum(w[3] for w in d) / 4
        marks = [((29, -7), (mx, my), e.YELLOW)]
        cam = e.Cam((25, -33, 11), (35, -3, 0.3), 1700)
    else:
        q = laws.kick_off()
        ps, bl = _side(q, year), (0, 0, 0.2)
        cam = e.Cam((-3, -62, 25), (0, 0, 0), 1500)

    def over(c):
        for a, b, col in marks:
            a, b = [np.array([*p, 0.02]) for p in (a, b)]
            u = (b - a) / np.linalg.norm(b - a)
            n = np.array([-u[1], u[0], 0]) * 0.09
            e.fill(c, cam.poly([a + n, b + n, b - n, a - n]), col, 0.72)
        c.rectangle(0, e.H - 212, e.W, 212)
        c.set_source_rgba(*e.INK, 0.88)
        c.fill()
        c.rectangle(0, e.H - 212, 16, 212)
        c.set_source_rgb(*e.YELLOW)
        c.fill()
        fit(c, f"THE LAWS  {year}", e.W - 60, e.H - 140, 44, 500, e.YELLOW, "Barlow Condensed", 1)
        fit(c, r["title"].upper(), 64, e.H - 112, 84, 1240, e.WHITE)
        fit(c, r["card"], 66, e.H - 40, 46, e.W - 130, (0.86, 0.88, 0.92), "Barlow Condensed")

    return e.shot(cam, ps, bl, out, mode=f["light"], energy=0.3, dof=2 if kind == "signal" else 0, over=over, flag=kind != "signal")
