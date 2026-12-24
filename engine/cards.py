"""Full-screen cards: the ground and the two line-ups. Countries in alphabetical order, nothing about the result."""

import json, math, os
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
