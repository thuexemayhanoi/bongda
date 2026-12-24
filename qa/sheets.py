"""Draw every visual asset so it can be looked at and scored.  python3 qa/sheets.py [kits poses grounds crowd balls hud finals stadiums teams]"""
import json, math, os, sys
import numpy as np, cv2

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, ROOT)
from engine import cards, laws, skills, stickball as e
from engine.poses import POSES

OUT = os.path.join(ROOT, "qa", "sheets")
os.makedirs(OUT, exist_ok=True)
FIN = json.load(open(os.path.join(ROOT, "data", "finals.json"), encoding="utf8"))
pi = math.pi


use = e.set_match  # side A = first country in the alphabet


def P(t, n, x, y, h, pose=None, v=0, ph=1.0, emo="focus"):
    return dict(t=t, n=n, x=x, y=y, h=h, pose=pose if pose is not None else e.run(ph, v), emo=emo)


def lab(img, t, x, y, s=30, col=(255, 255, 255)):
    su = e.C.ImageSurface.create_for_data(img, e.C.FORMAT_ARGB32, img.shape[1], img.shape[0])
    c = e.C.Context(su)
    e.text(c, t, x, y, s, (0.05, 0.05, 0.08), al=0.5)
    su.finish()


def kits():
    W0, H0, cw, ch = e.W, e.H, 330, 330
    sheet = np.full((6 * ch, 8 * cw // 2 * 2, 4), 255, np.uint8)
    sheet[...] = (226, 236, 232, 255)
    for i, f in enumerate(FIN):
        use(f)
        s, c = e.surf()
        c.set_source_rgb(0.91, 0.925, 0.89)
        c.paint()
        cam = e.Cam((0, -7.2, 1.5), (0, 0, 1.28), 860)
        ps = [P("A", 10, -1.05, 0, -pi / 2 + 0.25, v=0), P("B", 9, 1.05, 0, -pi / 2 - 0.25, v=0)]
        for p in ps:
            p["J"] = e.skel(p)
        e.shadows(c, cam, [p["J"] for p in ps], "day")
        for p in ps:
            e.player(c, cam, p)
        im = e.arr(s)[330:850, 660:1260].copy()
        im = cv2.resize(im, (cw, int(520 * cw / 600)), interpolation=cv2.INTER_AREA)
        r, q = divmod(i, 4)
        r, q = divmod(i, 8 * cw // 2 * 2 // cw)
        y, x = r * ch, q * cw
        sheet[y : y + im.shape[0], x : x + cw] = im
        t = np.ascontiguousarray(sheet[y : y + ch, x : x + cw])
        lab(t, str(f["year"]), cw / 2, 30, 32)
        lab(t, " / ".join(sorted((f["winner"], f["runner_up"]))), cw / 2, ch - 14, 25)
        sheet[y : y + ch, x : x + cw] = t
    sheet = sheet[: 3 * ch]
    cv2.imwrite(f"{OUT}/kits.jpg", sheet[..., :3], [1, 92])


def poses():
    use(FIN[17])
    names = [("run", None)] + list(POSES.items())
    cw, ch = 384, 400
    sheet = np.zeros((3 * ch, 5 * cw, 4), np.uint8)
    for i, (n, po) in enumerate(names):
        s, c = e.surf()
        cam = e.Cam((0, -8.2, 2.2), (0, 0, 1.35), 1500)
        e.sky(c, cam, "day")
        e.pitch(c, cam, "day")
        img = e.arr(s)
        e.grass(img, cam)
        s.mark_dirty()
        t = "KA" if "keeper" in n else "R" if n.startswith("ref") else "A" if i % 2 else "B"
        h = -pi / 2 + 0.3 if n in ("knee_slide", "arms_up", "despair", "ref_whistle", "chest", "keeper_ready", "keeper_dive") else 0.15
        p = P(t, 1 + i, 0, 0, h, po, v=7, ph=1.2, emo="joy" if n in ("knee_slide", "arms_up") else "fear" if n == "despair" else "focus")
        p["J"] = e.skel(p)
        e.shadows(c, cam, [p["J"]], "day")
        e.player(c, cam, p)
        im = np.ascontiguousarray(cv2.resize(e.arr(s)[90:990, 528:1392], (cw, ch), interpolation=cv2.INTER_AREA))
        lab(im, n.replace("_", " "), cw / 2, ch - 16, 36)
        r, k = divmod(i, 5)
        sheet[r * ch : r * ch + ch, k * cw : k * cw + cw] = im
    cv2.imwrite(f"{OUT}/poses.jpg", sheet[..., :3], [1, 92])


def eleven(f, sh=0):
    "22 players in 4-3-3 shapes, a referee"
    F = [(-48, 0), (-34, -22), (-37, -7), (-37, 7), (-34, 22), (-20, -12), (-23, 1), (-20, 13), (-5, -20), (-3, 0), (-5, 20)]
    L = []
    r = np.random.default_rng(f["year"])
    for i, (x, y) in enumerate(F):
        for t, s in (("A", 1), ("B", -1)):
            n = i + 1
            X, Y = s * x + sh + r.normal(0, 1.5), s * y + r.normal(0, 1.5)
            if i == 0:
                X, Y = s * -50.5, 0
            L.append(P(("K" + t) if i == 0 else t, n, X, Y, (0 if s > 0 else pi) + r.normal(0, 0.5), POSES["keeper_ready"] if i == 0 else None, v=r.uniform(2, 7), ph=r.uniform(0, 6)))
    return L + [P("R", 0, sh + 4, -6, 0.4, v=5, ph=2)]


def grounds():
    f = FIN[8]
    use(f)
    e.shot(e.Cam((-12, -62, 18), (-24, 3, 0), 1900), eleven(f, -6), (-20, -4, 0.2), f"{OUT}/ground_day_left_goal.jpg", mode="day", energy=0.3, hud=(1, 0, "18:04"), cap="Corner cleared by Italy.")
    f = FIN[17]
    use(f)
    e.shot(e.Cam((12, -62, 18), (24, 3, 0), 1900), eleven(f, 6), (20, -4, 0.2), f"{OUT}/ground_night_right_goal.jpg", mode="night", energy=0.3, hud=(1, 1, "19:20"), cap="Berlin holds its breath.")
    f = FIN[14]
    use(f)
    e.shot(e.Cam((-3, 6, 1.6), (-46, -14, 4.5), 1150), [P("A", 11, -12, -1, pi + 0.35, v=7), P("B", 3, -17, -5.5, 0.5, v=4, ph=2.2), P("KB", 1, -51, -0.5, 0, POSES["keeper_ready"])], (-13.2, -1.4, 0.2), f"{OUT}/ground_reverse_angle.jpg", mode="day", energy=0.5, dof=2, hud=(0, 0, "74:31"))


def finals():
    "one frame per kind of clash, at broadcast distance and close up"
    for y, cam, dof in ((2018, e.Cam((26, -9, 1.5), (30, 2, 1.9), 1300), 2), (1930, e.Cam((26, -9, 1.5), (30, 2, 1.9), 1300), 2)):
        f = next(q for q in FIN if q["year"] == y)
        use(f)
        L = [P("A", 10, 28.2, 0, 0.1, v=8, ph=0.7), P("B", 6, 31.6, 1.6, pi, POSES["slide"], emo="fear"), P("B", 21, 36, 6, pi + 0.4, v=5, ph=2.4), P("A", 7, 27, 8, 0, v=6, ph=3)]
        e.shot(cam, L, (29.4, -0.3, 0.2), f"{OUT}/final_{y}.jpg", mode=f["light"], energy=0.5, dof=dof, hud=(0, 0, "12:40"))


def crowd():
    f = FIN[22]
    use(f)
    e.shot(e.Cam((12, 12, 2), (14, 40, 5.2), 1450), [P("B", 7, 13.5, 24, -pi / 2, POSES["knee_slide"], emo="joy"), P("B", 11, 16.5, 27, -pi / 2 - 0.3, POSES["arms_up"], emo="joy"), P("B", 5, 10.8, 27.5, -pi / 2 + 0.3, POSES["arms_up"], emo="joy")], None, f"{OUT}/crowd_goal.jpg", mode="day", energy=1, dof=0, hud=(0, 1, "106:00"), confetti="B", conf_t=1.2, big=("GOAL!!!", 1480, 300, 230, 1, -0.06), cap="Spain lead in extra time!")


def balls():
    s, c = e.surf()
    cam = e.Cam((0, -4.2, 0.9), (0, 0, 0.3), 2100)
    e.pitch(c, cam, "day")
    img = e.arr(s)
    e.grass(img, cam)
    s.mark_dirty()
    for i, b in enumerate(e.BALLS):
        e.BALL = b
        e.ball(c, cam, ((i - 1.5) * 0.85, 0, 0.2), spin=0.5)
    img = np.ascontiguousarray(e.arr(s).copy())
    for i, b in enumerate(e.BALLS):
        q, z = cam.P(((i - 1.5) * 0.85, 0, 0))
        lab(img, b, q[0], q[1] + 120, 54)
    cv2.imwrite(f"{OUT}/balls.jpg", img[230:900, :, :3], [1, 92])


def one(job):
    kind, y = job
    small = lambda im: cv2.resize(im[..., :3], (1280, 720), interpolation=cv2.INTER_AREA)
    im = small(getattr(cards, kind)(y))
    os.makedirs(f"{ROOT}/qa/{'stadiums' if kind == 'ground' else 'teams'}", exist_ok=True)
    cv2.imwrite(f"{ROOT}/qa/{'stadiums' if kind == 'ground' else 'teams'}/{y}.jpg", im, [1, 86])
    if kind == "teams":
        return [im]
    f = next(q for q in FIN if q["year"] == y)
    inside = small(e.shot(e.Cam((-10, -70, 26), (4, 12, 3), 1150), eleven(f), (2, 0, 0.2), None, mode=f["light"], energy=0.3, hud=(0, 0, "00:00")))
    return [im, inside]


def board(name, ims, cols=4, w=640):
    ims = [cv2.resize(i, (w, w * 9 // 16), interpolation=cv2.INTER_AREA) for i in ims]
    ims += [np.full_like(ims[0], 30)] * (-len(ims) % cols)
    cv2.imwrite(f"{OUT}/{name}.jpg", np.vstack([np.hstack(ims[i : i + cols]) for i in range(0, len(ims), cols)]), [1, 88])


def many(kind):
    from multiprocessing import Pool

    with Pool(min(4, os.cpu_count())) as p:
        return p.map(one, [(kind, f["year"]) for f in FIN], 1)


def stadiums():
    "qa/stadiums/<year>.jpg from the air, and two boards: from the air, and at kick-off"
    R = many("ground")
    board("stadiums_air", [r[0] for r in R])
    board("stadiums_inside", [r[1] for r in R])


def teams():
    "qa/teams/<year>.jpg: country names, shirts, line-ups"
    board("teams", [r[0] for r in many("teams")])


def strip(job):
    "one skill as eight pictures in a row, seen from the side the player faces to the right"
    name, n = job
    use(FIN[17])
    m = skills.MOVES[name]
    T = np.linspace(0, m.len * (1 - 1 / n if m.loop else 1), n)
    t = "KA" if name.startswith("gk") else "A" if len(name) % 2 else "B"
    xs = [m.at(q)["x"] for q in T]
    ys = [m.at(q)["y"] for q in T]
    cx, cy = (min(xs) + max(xs)) / 2 + 0.25, (min(ys) + max(ys)) / 2
    dive = "dive" in name and name != "diving_header"
    h0 = -pi / 2 if dive else 0.0  # a dive is seen from the front
    wide = max(xs) - min(xs) + max(ys) - min(ys)
    row = []
    for q in T:
        s, c = e.surf()
        a = m.at(q, h=h0)
        cam = e.Cam((cy if dive else cx, -9.5, 2.6), (cy if dive else cx, 0, 1.25), 1500 if wide < 2.4 else 1200)
        e.sky(c, cam, "day")
        e.pitch(c, cam, "day")
        img = e.arr(s)
        e.grass(img, cam)
        s.mark_dirty()
        p = {**P(t, 10 if t[0] != "K" else 1, a["x"], a["y"], a["h"], a["pose"]), "look": a["look"]}
        p["J"] = e.skel(p)
        b = a["ball"]
        e.shadows(c, cam, [p["J"]], "day")
        front = b is not None and (b - cam.p) @ cam.d < (p["J"]["pel"] - cam.p) @ cam.d
        if b is not None and not front:
            e.ball(c, cam, tuple(b), spin=q * 5)
        e.player(c, cam, p)
        if front:
            e.ball(c, cam, tuple(b), spin=q * 5)
        row.append(cv2.resize(e.arr(s)[90:990, 510:1410], (240, 240), interpolation=cv2.INTER_AREA))
    im = np.ascontiguousarray(np.hstack(row))
    lab(im, name.replace("_", " "), 125, 30, 30)
    return im


def moves():
    "every skill of engine/skills.py as a strip of pictures: qa/sheets/moves_1.jpg, moves_2.jpg ..."
    from multiprocessing import Pool

    N = list(skills.MOVES)
    with Pool(min(4, os.cpu_count())) as p:
        R = p.map(strip, [(n, 8) for n in N], 1)
    for i in range(0, len(R), 10):
        cv2.imwrite(f"{OUT}/moves_{i // 10 + 1}.jpg", np.vstack(R[i : i + 10])[..., :3], [1, 90])


def signal(name):
    use(FIN[21])
    flag = name.startswith("flag")
    m = laws.SIGNALS[name]
    s, c = e.surf()
    cam = e.Cam((-1.6, -8.2, 2.1), (0.2, 0, 1.6), 1500)
    e.sky(c, cam, "day")
    e.pitch(c, cam, "day")
    img = e.arr(s)
    e.grass(img, cam)
    s.mark_dirty()
    p = laws.official(name, laws.PEAK.get(name, m.len / 2), 0, 0, laws.VIEW.get(name, pi / 2 if flag else -pi / 2 + 0.55))
    p["J"] = e.skel(p)
    e.shadows(c, cam, [p["J"]], "day")
    e.player(c, cam, p)
    if p["prop"]:
        e.prop(c, cam, p["J"], p["prop"])
    im = np.ascontiguousarray(cv2.resize(e.arr(s)[30:1050, 520:1400], (331, 384), interpolation=cv2.INTER_AREA))
    lab(im, name.replace("_", " "), 165, 368, 30)
    return im


CARDS = [(1934, "no_arc"), (1938, "penalty_arc"), (1966, "offside_level_old"), (1966, "no_cards"), (1970, "cards_subs_1970"), (1994, "offside_level"), (2014, "spray"), (2018, "var"), (2022, "penalty_keeper_foot"), (2026, "kickoff_any"), (2026, "offside_two"), (2026, "backpass")]


def card(job):
    return cv2.resize(cards.law(*job)[..., :3], (960, 540), interpolation=cv2.INTER_AREA)


def rules():
    "qa/sheets/signals.jpg: every signal of the officials · qa/sheets/laws.jpg: law cards"
    from multiprocessing import Pool

    with Pool(min(4, os.cpu_count())) as p:
        R, Q = p.map(signal, list(laws.SIGNALS), 1), p.map(card, CARDS, 1)
    R += [np.full_like(R[0], 30)] * (-len(R) % 6)
    cv2.imwrite(f"{OUT}/signals.jpg", np.vstack([np.hstack(R[i : i + 6]) for i in range(0, len(R), 6)])[..., :3], [1, 90])
    board("laws", Q, 3)


for k in sys.argv[1:] or ["moves", "rules", "kits", "poses", "grounds", "finals", "crowd", "balls", "stadiums", "teams"]:
    globals()[k]()
    print("drawn", k)
