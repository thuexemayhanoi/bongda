"""Stick-figure football renderer: 3D world in metres, drawn with cairo at 1920x1080.

x runs goal to goal (-52.5..52.5), y touchline to touchline (-34..34, the main camera sits at y<0), z is up.
shot() draws one frame from a camera, a list of players, a ball position and the HUD texts.
"""

import math, numpy as np, cairocffi as C, cv2

W, H = 1920, 1080
INK = (0.07, 0.07, 0.11)
CREAM = (1, 0.95, 0.86)
WHITE = (1, 1, 1)
YELLOW = (1, 0.86, 0.2)


def rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i : i + 2], 16) / 255 for i in (0, 2, 4))


def lum(c):
    return 0.299 * c[0] + 0.587 * c[1] + 0.114 * c[2]


def ink_on(c):
    "readable text colour on a kit colour"
    return INK if lum(c) > 0.58 else WHITE


# A = home side of the scoreboard, B = away, KA / KB = goalkeepers, R = referee
TEAM = {}


def kit(d):
    """dict from data/finals.json -> drawing colours. pattern: solid | stripes | checks | hoops | band"""
    sh = rgb(d["shirt"])
    s2 = rgb(d.get("shirt2", "#ffffff"))
    return dict(
        sh=sh,
        sh2=s2,
        pat=d.get("pattern", "solid"),
        so=rgb(d["shorts"]),
        sk=rgb(d["socks"]),
        trim=rgb(d.get("trim", d["shirt"])),
        nu=rgb(d["number"]) if d.get("number") else ink_on(sh),
        show_no=d.get("numbers", True),
    )


def dist(a, b):
    "rough colour distance, 0..~3"
    return sum(abs(p - q) for p, q in zip(a, b))


# keeper and referee colours are picked so they never clash with either side
SPARE = ["#f2d21b", "#3fae5a", "#ff7ab0", "#9aa0ad", "#7a3fb0"]
ERA = 2026


def set_teams(a, b, ka=None, kb=None, ref=None, year=2026):
    global ERA
    ERA = year
    shirts = [rgb(a["shirt"]), rgb(b["shirt"]), (0.2, 0.55, 0.25)]  # the grass counts too

    def pick(options):
        h = max(options, key=lambda o: min(dist(rgb(o), s) for s in shirts))
        shirts.append(rgb(h))
        return h

    old = year < 1970  # plain keeper jerseys before colour television
    if ka is None:
        h = pick(["#9aa0ad", "#22222a", "#3fae5a", "#f2d21b"] if old else SPARE)
        ka = dict(shirt=h, shorts="#1f1f28", socks=h)
    if kb is None:
        h = pick(["#9aa0ad", "#22222a", "#3fae5a", "#f2d21b"] if old else SPARE)
        kb = dict(shirt=h, shorts="#1f1f28", socks=h)
    if ref is None:
        h = "#22222a" if year < 1994 else pick(["#22222a", "#f2d21b", "#ff7ab0"])
        ref = dict(shirt=h, shorts="#22222a", socks="#22222a", numbers=False)
    n = a.get("numbers", True)
    TEAM.clear()
    TEAM.update(A=kit(a), B=kit(b), KA=kit({"numbers": n, **ka}), KB=kit({"numbers": n, **kb}), R=kit(ref))


set_teams(
    dict(shirt="#fa6b12", shorts="#ffffff", socks="#fa6b12"),
    dict(shirt="#215cdb", shorts="#0f1f5c", socks="#215cdb"),
)
is_gk = lambda t: t[0] == "K"
S = 1.38
TM = 0.0
HA = 1.0
nz = lambda v: v / np.linalg.norm(v)


class Cam:
    def __init__(s, pos, look, f, roll=0):
        s.p = np.array(pos, float)
        s.d = nz(np.array(look, float) - s.p)
        s.r = nz(np.cross(s.d, [0, 0, 1]))
        s.u = np.cross(s.r, s.d)
        s.f = f
        c, n = math.cos(roll), math.sin(roll)
        s.r, s.u = s.r * c + s.u * n, s.u * c - s.r * n

    def P(s, X):
        q = np.asarray(X, float) - s.p
        z = q @ s.d
        zz = np.maximum(z, 0.05)
        return np.stack([W / 2 + q @ s.r / zz * s.f, H / 2 - q @ s.u / zz * s.f], -1), z

    def poly(s, pts, near=0.3):
        out = []
        n = len(pts)
        pts = [np.array(p, float) for p in pts]
        zs = [(p - s.p) @ s.d for p in pts]
        for i in range(n):
            a, b, za, zb = pts[i], pts[(i + 1) % n], zs[i], zs[(i + 1) % n]
            if za > near:
                out.append(a)
            if (za > near) != (zb > near):
                out.append(a + (b - a) * (near - za) / (zb - za))
        return s.P(np.array(out))[0] if len(out) > 2 else None


def fill(c, p, col, a=1):
    if p is None:
        return
    c.move_to(*p[0])
    [c.line_to(*q) for q in p[1:]]
    c.close_path()
    c.set_source_rgba(*col, a)
    c.fill()


def line(c, a, b, w, col, al=1):
    c.set_line_width(w)
    c.set_source_rgba(*col, al)
    c.move_to(*a)
    c.line_to(*b)
    c.stroke()


def surf():
    s = C.ImageSurface(C.FORMAT_ARGB32, W, H)
    c = C.Context(s)
    c.set_line_cap(1)
    c.set_line_join(1)
    return s, c


def arr(s):
    s.flush()
    return np.frombuffer(s.get_data(), np.uint8).reshape(H, W, 4)


def text(c, t, x, y, sz, col, font="Barlow Condensed", al=0, a=1, bold=True):
    c.select_font_face(font, 0, 1 if bold else 0)
    c.set_font_size(sz)
    e = c.text_extents(t)
    c.move_to(x - (e[4] * al), y)
    c.set_source_rgba(*col, a)
    c.show_text(t)
    return e[4]


# ---------- stadium
GX, GY, GH, GD = 52.5, 4.4, 3.0, 2.4
rng = np.random.default_rng(7)
SIDES = {  # local (along, depth, height) -> world; half length of the stand
    "far": (lambda a, d, z: (a, 41 + d, z), 70),
    "near": (lambda a, d, z: (-a, -41 - d, z), 70),
    "right": (lambda a, d, z: (60 + d, -a, z), 45),
    "left": (lambda a, d, z: (-60 - d, a, z), 45),
}
STADIUM = None  # see set_stadium


def stand(side):
    T, L = SIDES[side]
    F = []
    for r in range(30):
        for i in range(int(2 * L / 0.74)):
            if rng.random() < 0.05:
                continue
            u = -L + i * 0.74 + rng.normal(0, 0.07)
            x, y, z = T(u, r * 0.95, 1.7 + r * 0.62)
            away = (side == "left") or (side in ("far", "near") and x < -34)
            F.append((x, y, z, r, not away, rng.random(), rng.random(), rng.random()))
    return np.array(F)


FANS = {k: stand(k) for k in SIDES}


def sky(c, cam, mode):
    g = C.LinearGradient(0, 0, 0, H * 0.62)
    if STADIUM and STADIUM.k.get("sky") == "rain":
        g.add_color_stop_rgb(0, 0.46, 0.51, 0.57)
        g.add_color_stop_rgb(1, 0.76, 0.79, 0.81)
        c.set_source(g)
        c.paint()
        return
    st = (
        [(0, 0.05, 0.07, 0.2), (0.55, 0.2, 0.18, 0.42), (1, 0.86, 0.44, 0.35)]
        if mode == "night"
        else [(0, 0.2, 0.55, 0.9), (1, 0.8, 0.93, 1)]
    )
    for q in st:
        g.add_color_stop_rgb(*q)
    c.set_source(g)
    c.paint()


def crowd_cols(t):
    k = TEAM[t]
    m = k["sh"]
    w = k["sh2"] if k["pat"] != "solid" else k["so"]
    dk = tuple(v * 0.72 for v in m)
    lt = tuple(v + (1 - v) * 0.35 for v in m)
    return [m, lt, w if lum(w) > 0.12 else (0.9, 0.9, 0.92), dk]


def fans(c, cam, F, mode, energy, soft=False):
    "spectators; F rows: x, y, z, row, home side?, three random numbers"
    uv, z = cam.P(F[:, :3])
    s = cam.f / np.maximum(z, 0.1)
    ok = (z > 1) & (uv[:, 0] > -60) & (uv[:, 0] < W + 60) & (uv[:, 1] > -80) & (uv[:, 1] < H + 80)
    cols = crowd_cols("A")
    colb = crowd_cols("B")
    dim = 0.8 if mode == "night" else 1
    for r in np.unique(F[ok, 3])[::-1]:
        ii = np.nonzero(ok & (F[:, 3] == r))[0]
        if not len(ii):
            continue
        zz = s[ii].mean() * 1.15
        pal = {}
        for i in ii:
            pal.setdefault((int(F[i, 4]), int(F[i, 5] * 3.99)), []).append(i)
        hop = lambda i: zz * 0.32 * energy * max(0, math.sin(F[i, 6] * 6.28 + TM * (7 + 2 * F[i, 5])))
        c.set_line_width(max(1, zz * 0.42))
        for (h, k), L in pal.items():
            col = (cols if h else colb)[k]
            c.set_source_rgb(*[v * dim for v in col])
            for i in L:
                x, y = uv[i]
                y -= hop(i)
                c.move_to(x, y - zz * 0.28)
                c.line_to(x, y + zz * 0.45)
            c.stroke()
        # sleeves in a darker shade of the shirt colours
        c.set_line_width(max(0.8, zz * (0.13 if soft else 0.1)))
        c.set_source_rgb(*[v * dim * 0.62 for v in (cols if F[ii[0], 4] else colb)[0]])
        for i in ii:
            x, y = uv[i]
            y -= hop(i)
            up = F[i, 7] < 0.25 + 0.7 * energy
            for sd in (-1, 1):
                c.move_to(x + sd * zz * 0.18, y - zz * 0.28)
                if up:
                    c.line_to(x + sd * zz * (0.36 + 0.1 * F[i, 5]), y - zz * 0.62)
                    c.line_to(x + sd * zz * (0.25 + 0.25 * F[i, 6]), y - zz * 1.12)
                else:
                    c.line_to(x + sd * zz * 0.32, y + zz * 0.05)
                    c.line_to(x + sd * zz * 0.12, y + zz * 0.2)
        c.stroke()
        c.set_source_rgb(1 * dim, 0.93 * dim, 0.82 * dim)
        for i in ii:
            x, y = uv[i]
            y -= hop(i)
            c.new_sub_path()
            c.arc(x, y - zz * 0.66, zz * (0.21 if soft else 0.23), 0, 6.29)
        if zz > 14 and not soft:
            c.fill_preserve()
            c.set_source_rgb(*INK)
            c.set_line_width(zz * 0.055)
            c.stroke()
        else:
            c.fill()
        # caps and scarves in team colours on part of the crowd
        for h in (0, 1):
            L = [i for i in ii if F[i, 4] == h and F[i, 6] < 0.42]
            if not L:
                continue
            c.set_source_rgb(*[v * dim for v in (cols if h else colb)[int(F[L[0], 3]) % 2]])
            for i in L:
                x, y = uv[i]
                y -= hop(i)
                c.new_sub_path()
                c.arc(x, y - zz * 0.68, zz * 0.24, math.pi * 1.02, math.pi * 1.98)
                c.close_path()
            c.fill()
        if zz > 20 and not soft:  # faces
            c.set_source_rgb(*INK)
            for i in ii:
                x, y = uv[i]
                y -= hop(i)
                for sd in (-1, 1):
                    c.new_sub_path()
                    c.arc(x + sd * zz * 0.08, y - zz * 0.7, zz * 0.025, 0, 6.29)
            c.fill()
            for i in ii:
                x, y = uv[i]
                y -= hop(i)
                c.new_sub_path()
                c.arc(x, y - zz * 0.6, zz * (0.05 + 0.05 * energy), 0, 6.29 if energy > 0.5 else 3.14)
            c.fill()


def flags(c, cam, mode, FL):
    "waving flags: x, y, height of the pole foot, colour, phase"
    for x, y, z0, col, ph in FL:
        if np.linalg.norm(np.array([x, y, z0]) - cam.p) < 14:
            continue
        side = abs(x) < 58
        N = 12
        top = []
        bot = []
        for i in range(N + 1):
            k = i / N * 4.2
            w = 0.35 * math.sin(k * 1.7 + ph * 2 - TM * 6) * (i / N)
            a = (x + k, y, z0 + 4.4 + w) if side else (x, y - k, z0 + 4.4 + w)
            top.append(a)
            bot.append((a[0], a[1], a[2] - 2.5))
        p = cam.poly(top + bot[::-1])
        fill(c, p, [v * (0.88 if mode == "night" else 1) for v in col])
        q, z = cam.P([(x, y, z0), (x, y, z0 + 4.5)])
        if z.min() > 1:
            line(c, q[0], q[1], max(1.2, cam.f / z[0] * 0.09), INK)


def set_stadium(year=None, share=0.5):
    "the real ground of that year's match (engine/stadium.py); None = the plain ground of the demo"
    global STADIUM
    from . import stadium

    STADIUM = stadium.build(year, share) if year else None


def set_match(f):
    """Kits, country names, ball and ground of one entry of data/finals.json.
    Side A is the first country in the alphabet, never the winner, so no picture gives the result away."""
    global NAMES, BALL
    w = {f["winner"]: "winner", f["runner_up"]: "runner_up"}
    a, b = sorted(w)
    n = f["shirt_numbers"]
    set_teams({**f["kits"][w[a]], "numbers": n}, {**f["kits"][w[b]], "numbers": n}, year=f["year"])
    far = lambda h: min(dist(rgb(h), TEAM[k]["sh"]) for k in "AB")
    if hasattr(f["year"], "key") and min(dist(TEAM["R"]["sh"], TEAM[k]["sh"]) for k in "AB") < 0.45:  # films: a referee in black next to a team in dark blue
        h = max(["#22222a", "#f2d21b", "#ff7ab0", "#46c7d6", "#f07c1e"], key=lambda h: min(far(h), dist(rgb(h), (0.2, 0.55, 0.25)), *(dist(rgb(h), TEAM[k]["sh"]) + 0.3 for k in ("KA", "KB"))))
        TEAM["R"] = kit(dict(shirt=h, shorts="#22222a", socks="#22222a", numbers=False))
    NAMES = (a.upper(), b.upper())
    BALL = f["ball"]
    g, h = f.get("ground", f["year"]), f["home"] if "home" in f else f["country"]  # a name such as "anfield": a film of films/*.txt
    set_stadium(f["year"] if isinstance(g, str) else g, 0.5 if not h else 0.85 if a.endswith(h) else 0.15 if b.endswith(h) else 0.5)
    return a, b


def stands(c, cam, mode, energy, soft=False):
    if STADIUM:
        return STADIUM.inside(c, cam, mode, energy, soft)
    dk = (0.12, 0.12, 0.2) if mode == "night" else (0.45, 0.48, 0.56)
    sd = [k for k in SIDES if k != "near" or cam.p[1] > -40]
    sd.sort(key=lambda k: -abs((np.array(SIDES[k][0](0, 0, 0)) - cam.p) @ cam.d))
    for side in sd:
        T, L = SIDES[side]
        q = lambda a, b, z: T(a, b - 41, z)
        x0, x1 = -L - 2, L + 2
        fill(c, cam.poly([q(x0, 40.5, 0), q(x1, 40.5, 0), q(x1, 71, 22), q(x0, 71, 22)]), dk)
        if ERA >= 1970:  # open terraces before that
            fill(
                c,
                cam.poly([q(x0, 73, 34), q(x1, 73, 34), q(x1, 52, 31), q(x0, 52, 31)]),
                (0.07, 0.07, 0.12) if mode == "night" else (0.93, 0.94, 0.97),
            )
            fill(
                c,
                cam.poly([q(x0, 71, 20), q(x1, 71, 20), q(x1, 72, 34), q(x0, 72, 34)]),
                (0.09, 0.09, 0.16) if mode == "night" else (0.62, 0.66, 0.74),
            )
        fans(c, cam, FANS[side], mode, energy, soft)
    # flags
    ca, cb = TEAM["A"]["sh"], TEAM["B"]["sh"]
    FL = [
        (-6, 52, 9, ca, 0),
        (14, 47, 6, ca, 1),
        (30, 58, 13, WHITE, 2),
        (44, 48, 6, ca, 0.5),
        (-40, 52, 9, cb, 1.4),
        (-52, 47, 6, cb, 2),
        (66, 18, 6, ca, 0.3),
        (70, -6, 8, WHITE, 1.7),
        (66, -20, 6, ca, 2.4),
        (-66, 14, 6, cb, 0.6),
        (-70, -2, 8, cb, 1.2),
        (-66, -18, 6, WHITE, 2.2),
    ]
    if cam.p[1] > -40:
        FL += [(-10, -52, 9, ca, 0.2), (20, -47, 6, ca, 1.3), (-44, -50, 8, cb, 0.9)]
    flags(c, cam, mode, FL)
    if mode == "night" and ERA >= 1970:
        for x, lamp in [(x, 1) for x in range(-60, 72, 11)] + [(x, -1) for x in range(-60, 72, 11)]:
            if lamp < 0 and cam.p[1] < -40:
                continue
            q, z = cam.P((x, 52 * lamp, 30.6))
            if z > 1:
                R = cam.f / z * 3.6
                g = C.RadialGradient(*q, 0, *q, R)
                g.add_color_stop_rgba(0, 1, 0.98, 0.88, 0.95)
                g.add_color_stop_rgba(0.16, 1, 0.95, 0.8, 0.45)
                g.add_color_stop_rgba(1, 1, 0.9, 0.7, 0)
                c.set_source(g)
                c.arc(*q, R, 0, 6.29)
                c.fill()


ADS = [
    "STICKMAN GOALS",
    "FAIR PLAY",
    "THE BEAUTIFUL GAME",
    "90 MINUTES IN 15",
]  # own slogans only, never a real brand


def boards(c, cam):
    L = (
        [((x, 38.6, 0), (x + 9, 38.6, 0)) for x in range(-63, 55, 9)]
        + [((57, y, 0), (57, y - 9, 0)) for y in range(36, -28, -9)]
        + [((-57, y, 0), (-57, y + 9, 0)) for y in range(-36, 28, 9)]
    )
    if cam.p[1] > -38:
        L += [((x, -38.6, 0), (x - 9, -38.6, 0)) for x in range(63, -55, -9)]
    for i, (a, b) in enumerate(L):
        a = np.array(a, float)
        b = np.array(b, float)
        up = np.array([0, 0, 1.25])
        fill(
            c,
            cam.poly([a, b, b + up, a + up]),
            [(0.1, 0.1, 0.17), (0.86, 0.2, 0.16), (0.95, 0.95, 0.92), (0.1, 0.36, 0.3)][i % 4],
        )
        q, z = cam.P([a, b, a + up])
        if z.min() < 1:
            continue
        c.save()
        e0, e1 = (q[1] - q[0]) / 9, (q[2] - q[0]) / 1.25
        c.transform(C.Matrix(e0[0], e0[1], -e1[0], -e1[1], *q[0]))
        c.select_font_face("Anton", 0, 0)
        c.set_font_size(0.86)
        t = ADS[i % 4]
        w = c.text_extents(t)[4]
        c.set_source_rgb(*(INK if i % 4 == 2 else WHITE))
        c.move_to(4.5 - w / 2, -0.26)
        c.show_text(t)
        c.restore()


def pitch(c, cam, mode):
    g1, g2 = (
        ((0.15, 0.47, 0.2), (0.19, 0.55, 0.24))
        if mode == "night"
        else ((0.25, 0.62, 0.24), (0.32, 0.71, 0.29))
    )
    R = 80
    fill(
        c, cam.poly([(-60, -40.5, 0), (60, -40.5, 0), (60, 40.5, 0), (-60, 40.5, 0)]), [v * 0.86 for v in g1]
    )
    for i in range(20):
        x = -55 + i * 5.5
        fill(
            c,
            cam.poly([(x, -36.5, 0), (x + 5.5, -36.5, 0), (x + 5.5, 36.5, 0), (x, 36.5, 0)]),
            g1 if i % 2 else g2,
        )

    def ln(a, b, w=0.15):
        a = np.array([*a, 0.0])
        b = np.array([*b, 0.0])
        d = nz(b - a)
        n = np.array([-d[1], d[0], 0]) * w / 2
        k = 1  # a straight line stays straight in perspective, one quad is enough
        for j in range(k):
            p, q = a + (b - a) * j / k, a + (b - a) * (j + 1) / k
            fill(c, cam.poly([p + n, q + n, q - n, p - n]), (0.97, 1, 0.95), 0.93)

    def arc(cx, cy, r, a0, a1):
        T = np.linspace(a0, a1, 40)
        for s, t in zip(T, T[1:]):
            ln((cx + r * math.cos(s), cy + r * math.sin(s)), (cx + r * math.cos(t), cy + r * math.sin(t)))

    ln((-52.5, -34), (52.5, -34))
    ln((-52.5, 34), (52.5, 34))
    ln((0, -34), (0, 34))
    arc(0, 0, 9.15, 0, 6.2832)
    for s in (-1, 1):
        ln((52.5 * s, -34), (52.5 * s, 34))
        for y, d in ((20.16, 16.5), (9.16, 5.5)):
            ln((52.5 * s, -y), ((52.5 - d) * s, -y))
            ln((52.5 * s, y), ((52.5 - d) * s, y))
            ln(((52.5 - d) * s, -y), ((52.5 - d) * s, y))
        if ERA >= 1938:  # the arc came into the laws in 1937
            arc(41.5 * s, 0, 9.15, *((math.pi - 0.925, math.pi + 0.925) if s > 0 else (-0.925, 0.925)))
        fill(
            c,
            cam.poly(
                [(41.5 * s + 0.14 * math.cos(k * 0.785), 0.14 * math.sin(k * 0.785), 0) for k in range(8)]
            ),
            (0.97, 1, 0.95),
        )


def grass(img, cam, seed=3):
    "world-locked grain on the ground, below the boards"
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    d = (
        cam.d[:, None, None]
        + cam.r[:, None, None] * (xx - W / 2) / cam.f
        - cam.u[:, None, None] * (yy - H / 2) / cam.f
    )
    t = np.where(d[2] < -1e-4, -cam.p[2] / np.minimum(d[2], -1e-4), 0)
    X = cam.p[0] + d[0] * t
    Y = cam.p[1] + d[1] * t
    r = np.random.default_rng(seed)
    n = r.random((512, 512), np.float32)
    a = cv2.GaussianBlur(n, (0, 0), 1.1)
    b = cv2.GaussianBlur(n, (0, 0), 9)
    nm = lambda q: (q - q.mean()) / q.std()
    f = lambda q, k: cv2.remap(
        nm(q), ((X * k) % 511).astype(np.float32), ((Y * k) % 511).astype(np.float32), 1
    )
    m = (d[2] < -1e-4) & (abs(Y) < 38.6) & (abs(X) < 57) & (t < 200)
    fade = np.clip(1.4 - t / 70, 0, 1)
    k = 1 + m * (f(a, 22) * 0.05 * fade + f(b, 9) * 0.045)
    img[..., :3] = np.clip(img[..., :3] * k[..., None], 0, 255).astype(np.uint8)


def goal(c, cam, hit=None, front=False, end=1):
    if hit is not None and np.sign(hit[0]) != end:
        hit = None

    def disp(p):
        if hit is None:
            return p
        d = np.linalg.norm(p - np.array(hit))
        return p + np.array([1.1 * end, 0.1, 0.15]) * HA * math.exp(-((d / 1.0) ** 2))

    pr = lambda p: cam.P(disp(np.array(p, float)))

    def net(a, b, cc, nu, nv):
        a, b, cc = map(lambda v: np.array(v, float), (a, b, cc))
        G = [[pr(a + (b - a) * i / nu + (cc - a) * j / nv) for j in range(nv + 1)] for i in range(nu + 1)]
        if min(g[1] for r in G for g in r) < 0.4:
            return
        z = G[0][0][1]
        c.set_line_width(max(0.8, cam.f / z * 0.022))
        c.set_source_rgba(1, 1, 1, 0.62)
        for i in range(nu + 1):
            c.move_to(*G[i][0][0])
            [c.line_to(*G[i][j][0]) for j in range(1, nv + 1)]
        for j in range(nv + 1):
            c.move_to(*G[0][j][0])
            [c.line_to(*G[i][j][0]) for i in range(1, nu + 1)]
        c.stroke()

    x, b = GX * end, (GX + GD) * end
    ny = -GY if cam.p[1] < 0 else GY  # side of the goal nearer to the camera

    def post(p, q):
        (u, z1), (v, z2) = cam.P(p), cam.P(q)
        if min(z1, z2) < 0.4:
            return
        w = cam.f / z1 * 0.17
        line(c, u, v, w * 1.25, (0.25, 0.28, 0.35))
        line(c, u, v, w, (1, 1, 1))

    if not front:
        net((b, -GY, 0), (b, GY, 0), (b, -GY, GH * 0.8), 44, 13)
        net((x, -GY, GH), (x, GY, GH), (b, -GY, GH * 0.8), 44, 10)
        net((x, -ny, 0), (b, -ny, 0), (x, -ny, GH * 0.95), 11, 14)
        post((x, -ny, 0), (x, -ny, GH))
        post((x, -GY, GH), (x, GY, GH))
    else:
        net((x, ny, 0), (b, ny, 0), (x, ny, GH * 0.95), 11, 14)
        post((x, ny, 0), (x, ny, GH))
        post((x, -GY, GH), (x, GY, GH))


# ---------- stick footballer
D = dict(
    lean=0,
    hL=0.1,
    kL=0.15,
    hR=-0.1,
    kR=0.15,
    aL=0.08,
    aR=0.08,
    sL=0.1,
    eL=0.3,
    sR=-0.1,
    eR=0.3,
    bL=0.18,
    bR=0.18,
    pitch=0,
    roll=0,
    z=None,
    hx=0,
    hs=0,
)


def run(ph, v):
    A = min(1.0, 0.12 + v * 0.115)
    o = {}
    for k, p in (("L", ph), ("R", ph + math.pi)):
        s, co = math.sin(p), math.cos(p)
        o["h" + k] = A * s * 0.95 + 0.18 * min(1, v / 6)
        o["k" + k] = 0.18 + 1.75 * A * max(0, co) ** 1.2 + 0.2 * A
        o["s" + k] = -A * 1.05 * s
        o["e" + k] = 0.35 + min(1.25, v * 0.22)
    return {**D, **o, "lean": 0.05 + 0.035 * v, "bL": 0.12, "bR": 0.12}


def skel(pl):
    p = {**D, **pl.get("pose", {})}
    J = {}
    sg = lambda a, b, sd: np.array([math.sin(a) * math.cos(b), sd * math.sin(b), -math.cos(a) * math.cos(b)])
    t = np.array([math.sin(p["lean"]), p["hs"] * 0.3, math.cos(p["lean"])])
    J["pel"] = np.zeros(3)
    J["nk"] = t * 0.56
    J["hd"] = J["nk"] + nz(t + np.array([p["hx"], 0, 0])) * 0.29
    for k, sd in (("L", 1), ("R", -1)):
        J["sh" + k] = J["nk"] * 0.95 + np.array([0, sd * 0.19, 0])
        J["hp" + k] = np.array([0, sd * 0.09, 0])
        J["el" + k] = J["sh" + k] + sg(p["s" + k], p["b" + k], sd) * 0.29
        J["ha" + k] = J["el" + k] + sg(p["s" + k] + p["e" + k], p["b" + k] * 0.6, sd) * 0.28
        J["kn" + k] = J["hp" + k] + sg(p["h" + k], p["a" + k], sd) * 0.46
        J["an" + k] = J["kn" + k] + sg(p["h" + k] - p["k" + k], p["a" + k] * 0.5, sd) * 0.46
        q = p["h" + k] - p["k" + k] * 0.9 + math.pi / 2 - p.get("pt" + k, 0.0)
        J["to" + k] = J["an" + k] + sg(q, 0, sd) * 0.19
    a, b = p["pitch"], p["roll"]
    ca, sa, cb, sb = math.cos(a), math.sin(a), math.cos(b), math.sin(b)
    Ry = np.array([[ca, 0, sa], [0, 1, 0], [-sa, 0, ca]])
    Rx = np.array([[1, 0, 0], [0, cb, -sb], [0, sb, cb]])
    h = pl["h"]
    Rz = np.array([[math.cos(h), -math.sin(h), 0], [math.sin(h), math.cos(h), 0], [0, 0, 1]])
    M = Rz @ Rx @ Ry
    J = {k: M @ v * S for k, v in J.items()}
    z = p["z"] if p["z"] is not None else 0.06 - min(v[2] for v in J.values()) + p.get("hop", 0)
    o = np.array([pl["x"], pl["y"], z])
    return {k: v + o for k, v in J.items()}


# faces: how far the inner end of the eyebrow drops (frown) or rises (worry)
BROW = dict(focus=0.1, calm=0.0, smile=-0.04, joy=-0.02, fear=-0.14, sad=-0.16, cry=-0.16, angry=0.17, pain=0.12, shout=0.08)
LIMBS = [("nk", "pel")] + [
    (a + k, b + k)
    for k in "LR"
    for a, b in (("sh", "el"), ("el", "ha"), ("hp", "kn"), ("kn", "an"), ("an", "to"))
]


def shadows(c, cam, Js, mode):
    for dx, dy, al in ([(0.32, 0.42, 0.3), (-0.36, 0.3, 0.22)] if mode == "night" else [(0.75, 0.5, 0.42)]):
        s, k = surf()
        for J in Js:
            for a, b in LIMBS + [("nk", "hd")]:
                uv, z = cam.P([(J[q][0] + dx * J[q][2], J[q][1] + dy * J[q][2], 0.0) for q in (a, b)])
                if z.min() > 0.3:
                    line(k, uv[0], uv[1], cam.f / z.mean() * 0.13, (0, 0.08, 0.04))
            g = J["hd"]
            uv, z = cam.P((g[0] + dx * g[2], g[1] + dy * g[2], 0))
            if z > 0.3:
                k.save()
                k.translate(*uv)
                k.scale(1, 0.45)
                k.arc(0, 0, cam.f / z * 0.26, 0, 6.29)
                k.restore()
                k.fill()
        c.set_source_surface(s, 0, 0)
        c.paint_with_alpha(al)


_sm = {}


def surf_small(c):
    s, k = surf()
    return s, k


def boot(pl):
    if ERA < 1994 or pl["t"] == "R":
        return (0.16, 0.12, 0.12) if ERA >= 1970 or pl["t"] == "R" else (0.36, 0.22, 0.14)
    return [(0.98, 0.98, 0.98), (0.95, 0.2, 0.35), (0.35, 0.9, 0.55)][pl["n"] % 3]


def shirt_pattern(c, q, uv, m, T):
    "stripes / checks painted inside the shirt outline, following the body"
    P = np.array(q)
    x0, y0 = np.floor(P.min(0) - m * 0.2)
    x1, y1 = np.ceil(P.max(0) + m * 0.2)
    if x1 < 0 or y1 < 0 or x0 > W or y0 > H:
        return
    ax = uv["shR"] - uv["shL"]
    wd = np.linalg.norm(ax)
    up = nz(uv["pel"] - uv["nk"])
    full = m * 0.38
    k = min(1, max(0.35, wd / full))
    ex = ax / wd if wd > m * 0.05 else np.array([-up[1], up[0]])
    c.save()
    c.rectangle(x0, y0, x1 - x0, y1 - y0)
    c.clip()
    c.push_group()
    c.set_source_rgb(*T["sh2"])
    n = 3 if T["pat"] == "stripes" else 4
    cell = m * (0.125 if n == 3 else 0.13)
    o = uv["nk"]
    if T["pat"] in ("hoops", "band", "halves"):  # hoops around the body, or one broad band down the middle
        g = m * 0.125
        for h0, h1, t0, t1 in [(-4, 4, (j * 0.95 - 0.3) * g, ((j + 1) * 0.95 - 0.3) * g) for j in (0, 2, 4, 6)] if T["pat"] == "hoops" else [(0 if T["pat"] == "halves" else -0.85, 4 if T["pat"] == "halves" else 0.85, -m * 0.3, m)]:
            for r, (h, t) in enumerate(((h0, t0), (h1, t0), (h1, t1), (h0, t1))):
                (c.line_to if r else c.move_to)(*(o + ex * k * cell * h + up * t))
            c.close_path()
    for i in range(-n, n + 1) if T["pat"] in ("stripes", "checks") else ():
        for j in (range(-3, 10) if T["pat"] == "checks" else (0,)):
            if (i + j) % 2:
                continue
            a = o + ex * k * cell * (i - 0.5)
            b = o + ex * k * cell * (i + 0.5)
            t0, t1 = (j * cell, (j + 1) * cell) if T["pat"] == "checks" else (-m * 0.3, m * 1.0)
            for r, v in enumerate((a + up * t0, b + up * t0, b + up * t1, a + up * t1)):
                (c.line_to if r else c.move_to)(*v)
            c.close_path()
    c.fill()
    pat = c.pop_group()
    c.push_group()
    c.set_source_rgb(1, 1, 1)
    c.set_line_width(0.2 * m)
    c.move_to(*q[0])
    [c.line_to(*r) for r in q[1:]]
    c.close_path()
    c.stroke_preserve()
    c.fill()
    mask = c.pop_group()
    c.set_source(pat)
    c.mask(mask)
    c.restore()


def player(c, cam, pl):
    J = pl["J"]
    T = TEAM[pl["t"]]
    uv = {}
    sc = {}
    for k, v in J.items():
        q, z = cam.P(v)
        uv[k] = q
        sc[k] = cam.f / max(z, 0.3)
    if min(sc.values()) <= 0:
        return
    m = sc["pel"]
    o = m * 0.035
    dep = lambda k: (J[k] - cam.p) @ cam.d

    def seg(a, b, w, col, out=True, f0=0, f1=1):
        p, q = uv[a] + (uv[b] - uv[a]) * f0, uv[a] + (uv[b] - uv[a]) * f1
        if out:
            line(c, p, q, w * m + 2 * o, INK)
        line(c, p, q, w * m, col)

    def leg(k):
        seg("hp" + k, "kn" + k, 0.115, INK, False)
        seg("kn" + k, "an" + k, 0.105, INK, False)
        seg("kn" + k, "an" + k, 0.13, T["sk"], True, 0.42, 0.95)
        seg("an" + k, "to" + k, 0.15, boot(pl), True)
        seg("hp" + k, "kn" + k, 0.235, T["so"], True, 0.02, 0.5)

    def arm(k):
        seg("sh" + k, "el" + k, 0.1, INK, False)
        seg("el" + k, "ha" + k, 0.095, INK, False)
        c.arc(*uv["ha" + k], m * (0.125 if is_gk(pl["t"]) else 0.075), 0, 6.29)
        c.set_source_rgb(*(WHITE if is_gk(pl["t"]) else INK))
        c.fill_preserve()
        c.set_line_width(o)
        c.set_source_rgb(*INK)
        c.stroke()
        seg("sh" + k, "el" + k, 0.17, T["sh"], True, 0, 0.55)

    def torso():
        q = [
            uv["shL"],
            uv["shR"],
            uv["hpR"] + (uv["hpR"] - uv["pel"]) * 0.35,
            uv["hpL"] + (uv["hpL"] - uv["pel"]) * 0.35,
        ]
        for w, col in ((0.2 * m + 2 * o, INK), (0.2 * m, T["sh"])):
            c.move_to(*q[0])
            [c.line_to(*r) for r in q[1:]]
            c.close_path()
            c.set_line_width(w)
            c.set_source_rgb(*col)
            c.stroke_preserve()
            c.fill()
        if T["pat"] != "solid":
            shirt_pattern(c, q, uv, m, T)
        line(
            c, uv["shL"] * 0.62 + uv["shR"] * 0.38, uv["shL"] * 0.38 + uv["shR"] * 0.62, m * 0.1, T["trim"]
        )  # collar
        a, b = (uv["shL"], uv["shR"])
        if a[0] > b[0]:
            a, b = b, a
        wd = np.linalg.norm(b - a)
        fwd = np.array([math.cos(pl["h"]), math.sin(pl["h"]), 0])
        if T["show_no"] and m > 26 and wd > m * 0.2 and (ERA >= 1994 or fwd @ cam.d > 0.1):
            ex = (b - a) / wd
            dn = uv["pel"] - uv["nk"]
            L = np.linalg.norm(dn)
            dn = dn / L
            if ex[0] * dn[1] - ex[1] * dn[0] < 0:
                ex = -ex
                a = b
            c.save()
            o0 = uv["nk"] + dn * L * 0.68
            k = min(1, wd / (m * 0.42))
            c.transform(C.Matrix(ex[0] * k, ex[1] * k, dn[0], dn[1], *o0))
            c.select_font_face("Anton", 0, 0)
            c.set_font_size(m * 0.4)
            t = str(pl["n"])
            w = c.text_extents(t)[4]
            c.move_to(-w / 2, 0)
            if T["pat"] != "solid":
                c.text_path(t)
                c.set_line_width(m * 0.09)
                c.set_source_rgb(*(WHITE if lum(T["nu"]) < 0.5 else INK))
                c.stroke_preserve()
                c.set_source_rgb(*T["nu"])
                c.fill()
            else:
                c.set_source_rgb(*T["nu"])
                c.show_text(t)
            c.restore()

    def head():
        line(c, uv["nk"], uv["hd"], m * 0.1, INK)
        x, y = uv["hd"]
        R = m * 0.235
        c.arc(x, y, R, 0, 6.29)
        c.set_source_rgb(*CREAM)
        c.fill_preserve()
        c.set_line_width(m * 0.06)
        c.set_source_rgb(*INK)
        c.stroke()
        up = nz(uv["hd"] - uv["nk"] + 1e-6)
        rt = np.array([-up[1], up[0]])
        # facing: forward vector on screen
        f = np.array([math.cos(pl.get("look", pl["h"])), math.sin(pl.get("look", pl["h"])), 0])
        fr = float(f @ cam.r)
        toward = -float(f @ cam.d)
        sg = 1 if rt[0] >= 0 else -1
        rt = rt * sg
        st = pl["n"] % 4
        c.set_source_rgb(*INK)
        c.save()
        c.transform(C.Matrix(rt[0], rt[1], -up[0], -up[1], x, y))  # local: x right, y down
        back = toward < -0.62
        if back:
            c.arc(0, 0, R * 0.98, math.pi - 0.62, 2 * math.pi + 0.62)
            c.close_path()
            c.fill()
        elif st == 1:
            for i in range(5):
                a = -math.pi / 2 + (i - 2) * 0.24
                c.move_to(R * math.cos(a - 0.13), R * math.sin(a - 0.13))
                c.line_to(R * 1.55 * math.cos(a - fr * 0.1), R * 1.55 * math.sin(a - fr * 0.1))
                c.line_to(R * math.cos(a + 0.13), R * math.sin(a + 0.13))
            c.fill()
        elif st == 2:
            c.arc(0, 0, R * 1.02, math.pi * 1.13, math.pi * 1.87)
            c.close_path()
            c.fill()
        elif st == 3:
            c.arc(0, 0, R * 1.02, math.pi * 1.05, math.pi * 1.95)
            c.curve_to(R * 0.5, -R * 0.55, -R * 0.3, -R * 0.2, -R * 1.0, -R * 0.16)
            c.fill()
        if m > 45 and not back:
            cx = fr * R * 0.45
            e = pl.get("emo", "focus")
            for sd in (-1, 1):
                ex = cx + sd * R * 0.3
                c.arc(ex, 0, R * 0.085, 0, 6.29)
                c.fill()
                c.set_line_width(R * 0.1)
                br = BROW[e]
                if e == "pain" or e == "cry":  # eyes shut
                    c.set_source_rgb(*CREAM)
                    c.arc(ex, 0, R * 0.12, 0, 6.29)
                    c.fill()
                    c.set_source_rgb(*INK)
                    c.move_to(ex - R * 0.14, R * 0.02)
                    c.line_to(ex, R * (0.08 if e == "cry" else -0.05))
                    c.line_to(ex + R * 0.14, R * 0.02)
                    c.stroke()
                c.move_to(ex - sd * R * 0.17, -R * 0.24 + R * br)
                c.line_to(ex + sd * R * 0.17, -R * 0.3 - R * br * 0.6)
                c.stroke()
                if e == "cry":
                    c.set_source_rgb(0.3, 0.62, 0.95)
                    c.arc(ex + sd * R * 0.06, R * (0.24 + 0.22 * ((TM * 1.3 + sd * 0.25) % 1)), R * 0.075, 0, 6.29)
                    c.fill()
                    c.set_source_rgb(*INK)
            if e == "joy":
                c.arc(cx, R * 0.28, R * 0.34, 0, math.pi)
                c.close_path()
                c.fill()
            elif e == "fear":
                c.arc(cx, R * 0.48, R * 0.16, 0, 6.29)
                c.fill()
            elif e == "shout":
                c.save()
                c.translate(cx, R * 0.5)
                c.scale(1, 1.25)
                c.arc(0, 0, R * 0.22, 0, 6.29)
                c.restore()
                c.fill()
            elif e in ("sad", "cry"):
                c.set_line_width(R * 0.1)
                c.arc(cx, R * 0.66, R * 0.22, math.pi * 1.15, math.pi * 1.85)
                c.stroke()
            elif e in ("angry", "pain"):  # clenched teeth
                c.rectangle(cx - R * 0.25, R * 0.36, R * 0.5, R * 0.22)
                c.set_source_rgb(*WHITE)
                c.fill_preserve()
                c.set_source_rgb(*INK)
                c.set_line_width(R * 0.07)
                c.stroke()
                c.set_line_width(R * 0.045)
                for i in (-1, 0, 1):
                    c.move_to(cx + i * R * 0.125, R * 0.36)
                    c.line_to(cx + i * R * 0.125, R * 0.58)
                c.stroke()
            elif e == "smile":
                c.set_line_width(R * 0.1)
                c.arc(cx, R * 0.24, R * 0.26, math.pi * 0.15, math.pi * 0.85)
                c.stroke()
            else:
                c.set_line_width(R * 0.1)
                c.move_to(cx - R * 0.17, R * 0.47)
                c.line_to(cx + R * 0.17, R * 0.45)
                c.stroke()
        c.restore()

    dl = dep("shL") > dep("shR")
    a, b = ("L", "R") if dl else ("R", "L")
    arm(a)
    leg(a)
    leg(b)
    torso()
    head()
    arm(b)


def prop(c, cam, J, kind):
    "what an official holds in his right hand: yellow, red, notebook, flag"
    (e, h), z = cam.P([J["elR"], J["haR"]])
    m = cam.f / max(z[1], 0.3)
    c.save()
    if kind == "screen":  # the square a referee draws in the air when he goes to the video screen
        g = (J["haL"] + J["haR"]) / 2
        w = (J["haL"] - J["haR"]) / 2
        q = [cam.P([*(g + w * i)[:2], j])[0] for i, j in ((-1, 2.32), (1, 2.32), (1, 1.6), (-1, 1.6))]
        c.move_to(*q[0])
        for r in q[1:]:
            c.line_to(*r)
        c.close_path()
        c.set_source_rgba(*WHITE, 0.95)
        c.set_line_width(0.05 * m)
        c.set_dash([0.12 * m, 0.09 * m])
        c.stroke()
        c.restore()
        return
    c.translate(*h)
    if kind == "flag":
        d = nz(J["haR"] - J["elR"])
        (a, b), _ = cam.P([J["haR"] - d * 0.1, J["haR"] + d * 0.75])
        c.translate(*-h)
        line(c, a, b, 0.05 * m, INK)
        u = (b - a) / max(1e-6, np.linalg.norm(b - a))
        v = np.array([-u[1], u[0]])
        v = v if v[1] > 0 or abs(v[1]) < 0.2 else -v  # the cloth hangs down
        L = 0.42 * m
        w = 0.06 * m * math.sin(TM * 7)
        q = [b, b - u * L, b - u * L + v * L * 0.95 + u * w, b + v * L * 0.95 + u * w]
        fill(c, q, YELLOW)
        g = (q[0] + q[1] + q[2] + q[3]) / 4
        for x, y in ((0, 2), (2, 0)):
            fill(c, [q[x], (q[x] + q[x + 1]) / 2, g, (q[x] + q[(x - 1) % 4]) / 2], (0.86, 0.12, 0.14))
        c.set_line_width(0.022 * m)
        c.move_to(*q[0])
        for r in q[1:]:
            c.line_to(*r)
        c.close_path()
    else:
        k, l = (0.13, 0.19) if kind == "notebook" else (0.15, 0.23)
        up = kind == "notebook"
        c.rectangle(-k * m, -l * m * (1 if up else 1.75), 2 * k * m, 1.6 * l * m)
        c.set_source_rgb(*{"yellow": YELLOW, "red": (0.88, 0.1, 0.12), "notebook": WHITE}[kind])
        c.fill_preserve()
        c.set_line_width(0.035 * m)
    c.set_source_rgb(*INK)
    c.stroke()
    c.restore()


BALL = "classic"  # classic (white, dark panels) | leather (brown) | orange | modern
BALLS = dict(
    classic=((1, 1, 1), INK),
    leather=((0.66, 0.42, 0.22), (0.34, 0.19, 0.09)),
    orange=((0.95, 0.45, 0.12), (0.55, 0.2, 0.05)),
    modern=((1, 1, 1), (0.16, 0.45, 0.72)),
)


def ball(c, cam, p, spin=0.4, trail=None):
    base, ink2 = BALLS[BALL]
    if trail:
        n = len(trail)
        for i in range(n - 1):
            (a, za), (b, zb) = cam.P(trail[i]), cam.P(trail[i + 1])
            line(c, a, b, cam.f / za * 0.3 * (i + 1) / n, (1, 1, 0.9), 0.5 * (i + 1) / n)
    q, z = cam.P((p[0], p[1], 0))
    R = cam.f / z * 0.2
    c.save()
    c.translate(*q)
    c.scale(1, 0.35)
    c.arc(0, 0, R * 1.1, 0, 6.29)
    c.restore()
    c.set_source_rgba(0, 0.08, 0.04, 0.4)
    c.fill()
    q, z = cam.P(p)
    R = cam.f / z * 0.2
    c.arc(*q, R, 0, 6.29)
    c.set_source_rgb(*base)
    c.fill_preserve()
    c.save()
    c.clip()
    c.set_source_rgb(*ink2)
    if BALL in ("leather", "orange"):  # laced panels
        c.set_line_width(max(1, R * 0.1))
        for k in (-0.55, 0, 0.55):
            for sg in (0, math.pi / 2):
                a = spin + sg
                d = np.array([math.cos(a), math.sin(a)])
                n = np.array([-d[1], d[0]])
                u = q + n * k * R - d * R * (1 if sg == 0 else 0.3)
                v = q + n * k * R + d * R * (1 if sg == 0 else 0.3)
                c.move_to(*u)
                c.line_to(*v)
        c.stroke()
    else:
        for i in range(6):
            a = spin + (i - 1) * 2 * math.pi / 5
            r = 0 if i == 0 else R * 0.95
            for j in range(5):
                b = a + j * 2 * math.pi / 5
                (c.line_to if j else c.move_to)(
                    q[0] + r * math.cos(a) + R * 0.36 * math.cos(b),
                    q[1] + r * math.sin(a) + R * 0.36 * math.sin(b),
                )
            c.close_path()
        c.fill()
    c.restore()
    c.arc(*q, R, 0, 6.29)
    c.set_line_width(max(1.4, R * 0.13))
    c.set_source_rgb(*INK)
    c.stroke()


def corner(c, cam, x, y):
    q, z = cam.P([(x, y, 0), (x, y, 1.9), (x - 0.8, y, 1.65), (x, y, 1.35)])
    if z.min() < 0.5:
        return
    w = cam.f / z[0]
    line(c, q[0], q[1], w * 0.08, INK)
    line(c, q[0], q[1], w * 0.045, (1, 0.9, 0.3))
    fill(c, q[1:], (0.9, 0.2, 0.15))


NAMES = ("ORANGE", "BLUE")  # what the scoreboard shows, e.g. ('BRA','ITA')


def score(c, a, b, clock):
    x, y, h = 64, 54, 62

    def box(w, col):
        c.rectangle(x, y, w, h)
        c.set_source_rgb(*col)
        c.fill()

    def side(n, t):
        nonlocal x
        c.select_font_face("Barlow Condensed", 0, 1)
        c.set_font_size(42)
        w = max(120, c.text_extents(n)[4] + 44)
        col = TEAM[t]["sh"]
        box(w, col)
        if TEAM[t]["pat"] != "solid":  # small swatch so striped and checked teams stay recognisable
            for i in range(5):
                if i % 2 == 0:
                    c.rectangle(x + i * w / 5, y + h - 9, w / 5, 9)
            c.set_source_rgb(*TEAM[t]["sh2"])
            c.fill()
        text(c, n, x + w / 2, y + 44, 42, ink_on(col), al=0.5)
        x += w

    box(130, INK)
    text(c, clock, x + 65, y + 46, 44, YELLOW, al=0.5)
    x += 130
    side(NAMES[0], "A")
    box(136, INK)
    text(c, f"{a} - {b}", x + 68, y + 47, 48, WHITE, al=0.5)
    x += 136
    side(NAMES[1], "B")


def caption(c, t):
    c.select_font_face("Barlow Condensed", 0, 1)
    c.set_font_size(50)
    w = c.text_extents(t)[4]
    x = (W - w) / 2
    y = H - 78
    c.rectangle(x - 30, y - 54, w + 60, 76)
    c.set_source_rgba(0.05, 0.05, 0.09, 0.86)
    c.fill()
    c.rectangle(x - 30, y - 54, 9, 76)
    c.set_source_rgb(*YELLOW)
    c.fill()
    c.move_to(x, y)
    c.set_source_rgb(1, 1, 1)
    c.show_text(t)


def shot(
    cam,
    players,
    bl,
    out,
    mode="night",
    energy=0.3,
    dof=0,
    trail=None,
    hit=None,
    hud=None,
    cap=None,
    big=None,
    flag=True,
    confetti=False,
    conf_t=0,
    over=None,
):
    s, c = surf()
    sky(c, cam, mode)
    stands(c, cam, mode, energy, bool(dof))
    boards(c, cam)
    img = arr(s)
    if dof:
        img[:] = cv2.GaussianBlur(img, (0, 0), dof)
    c = C.Context(s)
    c.set_line_cap(1)
    c.set_line_join(1)
    s.mark_dirty()
    # ground covers everything under boards: redraw only pitch
    pitch(c, cam, mode)
    if True:
        boards(c, cam) if not dof else None
    img = arr(s)
    grass(img, cam)
    s.mark_dirty()
    if STADIUM:
        STADIUM.cast(c, cam)
    goal(c, cam, hit, end=1)
    goal(c, cam, hit, end=-1)
    for p in players:
        p["J"] = skel(p)
    shadows(c, cam, [p["J"] for p in players], mode)
    it = [((p["J"]["pel"] - cam.p) @ cam.d, "p", p) for p in players] + (
        [((np.array(bl) - cam.p) @ cam.d, "b", None)] if bl is not None else []
    )
    ny = -GY if cam.p[1] < 0 else GY
    for e in (1, -1):
        it.append(((np.array([GX * e, ny, 1]) - cam.p) @ cam.d, "g", e))
    if flag:
        it += [
            ((np.array([x, y, 1.0]) - cam.p) @ cam.d, "f", (x, y)) for x in (-52.5, 52.5) for y in (-34, 34)
        ]
    for d, k, p in sorted(
        [q for q in it if q[2] is not None or q[1] != "b" or bl is not None], key=lambda q: -q[0]
    ):
        if d < 0.6:
            continue
        if k == "p":
            player(c, cam, p)
            if p.get("prop"):
                prop(c, cam, p["J"], p["prop"])
        elif k == "b":
            ball(c, cam, bl, spin=TM * 9, trail=trail)
        elif k == "g":
            goal(c, cam, hit, True, p)
        else:
            corner(c, cam, *p)
    if confetti:
        r = np.random.default_rng(5)
        for i in range(190):
            x, y0, v, k, ph = (
                r.random() * W,
                r.random() * 1250 - 1100,
                300 + r.random() * 230,
                5 + r.random() * 9,
                r.random() * 6,
            )
            y = y0 + v * conf_t + 500
            x += 40 * math.sin(ph + conf_t * 3)
            if not -20 < y < H:
                continue
            c.save()
            c.translate(x, y)
            c.rotate(ph + conf_t * 2.5)
            c.rectangle(-k, -k * 0.4 * math.cos(ph + conf_t * 7), 2 * k, k * 0.8 * math.cos(ph + conf_t * 7))
            c.set_source_rgb(*[TEAM[confetti if confetti in TEAM else "A"]["sh"], WHITE, YELLOW][i % 3])  # confetti="B" for side B
            c.fill()
            c.restore()
    img = arr(s)
    b = cv2.GaussianBlur(cv2.resize(cv2.subtract(img, 205), (W // 4, H // 4)), (0, 0), 9)
    img[:] = cv2.add(img, cv2.resize(b, (W, H)) * (2 if mode == "night" else 0))
    s.mark_dirty()
    if STADIUM:
        STADIUM.rain(c)
    if hud:
        score(c, *hud)
    if big:
        t, x, y, sz, k, rot = big
        c.select_font_face("Anton", 1, 0)
        c.set_font_size(sz)
        e = c.text_extents(t)
        c.save()
        c.translate(x, y)
        c.rotate(rot)
        c.scale(k, k)
        c.move_to(-e[4] / 2, sz * 0.36)
        c.text_path(t)
        c.set_line_join(1)
        c.set_line_width(sz * 0.13)
        c.set_source_rgb(*INK)
        c.stroke_preserve()
        c.set_source_rgb(1, 0.86, 0.15)
        c.fill()
        c.restore()
    if cap:
        caption(c, cap)
    if over:
        over(c)
    s.flush()
    if out:
        cv2.imwrite(out, arr(s)[..., :3], [cv2.IMWRITE_JPEG_QUALITY, 93])
    return arr(s).copy()  # the picture must outlive its surface
