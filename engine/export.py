"""Everything the three.js stage needs, as plain files:  python3 engine/export.py 2014 out/2014 [from to]
Only some pictures, for approval (web/render.mjs all):    python3 engine/export.py 2014 out/look --at 12.5 80 1300

  world.json      kits, ground, stands, boards, words: one per match
  crowd.bin       the spectators, float32 rows: x y z row side r1 r2 r3
  cards/*.png     full-screen cards painted by engine/cards.py
  f_00000.json    300 pictures (10 seconds) of a reel, joints in millimetres
"""
import json, math, os, sys
import numpy as np

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, ROOT)
from engine import cards, laws, reel, stadium, stickball as e

CHUNK = 300  # pictures per file


class Flat:
    "a stand-in for stickball.Cam: keeps the points in space instead of projecting them"
    f = 1000.0

    def __init__(s, p=(0.0, 0.0, 9.0)):
        s.p, s.d, s.r, s.u = np.array(p, float), np.array([0.0, 1.0, 0.0]), np.array([1.0, 0, 0]), np.array([0, 0, 1.0])

    def P(s, X):
        q = np.asarray(X, float)
        return q, np.full(q.shape[:-1], 1.0) if q.ndim > 1 else 1.0

    def poly(s, pts, near=0.3):
        return [np.array(p, float) for p in pts]


class Quiet:
    "swallows direct cairo calls"

    def __getattr__(s, n):
        return lambda *a, **k: 0


def world(year, f=None):
    """The ground as coloured polygons. Runs the painter of engine/stadium.py from the middle of the pitch with a camera
    that does not project, so there is one description of every ground, not two."""
    f = f or next(q for q in reel.load("finals") if q["year"] == year)
    e.set_match(f)
    st, mode, cam, c = e.STADIUM, f["light"], Flat(), Quiet()
    out, fans, lamps, bag = {}, [], [], []
    keep = e.fill, e.line, e.fans, st.lamp
    col = lambda q: [round(min(1, max(0, float(v))), 4) for v in q]

    def fill(c, p, k, a=1):
        if p is not None and len(p) > 2:
            bag.append([[round(float(v), 3) for q in p for v in q], col(k) + [round(a, 3)]])

    def line(c, a, b, w, k, al=1):
        a, b = np.array(a, float), np.array(b, float)
        w = w / 1000 if w > 20 else 0.14
        d = b - a
        L = np.linalg.norm(d)
        if L < 1e-6 or len(a) < 3:
            return
        n = np.cross(d / L, (a + b) / 2 - cam.p)
        n = n / max(1e-6, np.linalg.norm(n)) * w / 2
        fill(c, [a + n, b + n, b - n, a - n], k, al)

    e.fill, e.line = fill, line
    e.fans = lambda c, cam, F, *a: fans.append(F)
    st.lamp = lambda c, q, R, a=1: lamps.append([round(float(v), 2) for v in q] + [round(R / 1000, 2) if R > 50 else R])

    def take(name, fn):
        bag.clear()
        fn()
        out[name] = list(bag)

    try:
        def far():
            st.horizon(c, cam, mode)
            for q in st.k.get("mark", []):
                d = np.array([q[1], q[2], 0.0]) - cam.p
                cam.d = d / np.linalg.norm(d)
                st.thing(c, cam, (*q, 0, 0), mode)

        take("far", far)
        take("ground", lambda: st.ground(c, cam, mode))
        P = []
        for g in st.seg:
            bag.clear()
            n = sum(map(len, fans))
            st.panel(c, cam, g, mode, False, 0.3, False)
            P.append(dict(c=[round(float(v), 2) for v in g["c"]], o=[round(float(v), 4) for v in g["o"]], q=list(bag), a=n, n=sum(map(len, fans)) - n))
        out["panels"] = P
        take("pitch", lambda: (e.pitch(c, cam, mode), st.cast(c, cam)))
    finally:
        e.fill, e.line, e.fans = keep[:3]
        del st.lamp
    if mode == "night" and not st.k.get("roof"):
        lamps += [[x, 80, 45, 6] for x in (-90, 90)]
    T = {k: {**{n: v for n, v in e.TEAM[k].items()}, "crowd": e.crowd_cols(k)} for k in ("A", "B", "KA", "KB", "R")}
    dark = dict(sh=(0.13, 0.14, 0.2), sh2=(1, 1, 1), pat="suit", so=(0.13, 0.14, 0.2), sk=(0.1, 0.1, 0.14), nu=(1, 1, 1), show_no=False)
    for i in "AB":
        T["C" + i] = {**dark, "trim": T[i]["sh"] if e.lum(T[i]["sh"]) < 0.93 else (0.75, 0.1, 0.15)}
    out.update(year=year, mode=mode, rain=st.k.get("sky") == "rain", ball=[*e.BALLS[e.BALL], e.BALL], names=list(e.NAMES), kits=[T[k] for k in reel.TEAMS], lamps=lamps,
               flags=[[*map(float, q[:3]), col(q[3]), float(q[4])] for q in st.flagpoles()], ads=e.ADS, faces=reel.FACES, props=reel.PROPS, **{k: f[k] for k in ("agg", "through", "note") if f.get(k)},
               **({"banner": f["banner"]} if f.get("banner") else {"banner": next((b for a, b in (("SEMI", "TO THE FINAL"), ("QUARTER", "TO THE SEMI-FINAL"), ("LAST 16", "TO THE QUARTER-FINAL")) if a in f["comp"]), "THROUGH")} if f.get("through") else {}))
    return out, np.concatenate(fans).astype(np.float32) if fans else np.zeros((0, 8), np.float32)


def pack(f):
    "one picture as short lists of whole numbers"
    mm = lambda v: int(round(float(v) * 1000))
    M = []
    for p in f["men"]:
        J = reel.skel(p["x"], p["y"], p["h"], p["pose"])
        row = [p["team"], p["n"], p["hair"], int(bool(p["cap"])), reel.FACES.index(p["emo"]), reel.PROPS.index(p["prop"]), mm(p["h"]), mm(p["look"])]
        for q in J:
            row += [mm(q[0]), mm(q[1]), mm(q[2])]
        M.append(row)
    c = f["cam"]
    d = dict(c=[round(float(v), 4) for v in (*c[0], *c[1], c[2], c[3])], m=M, e=round(f["energy"], 2), t=round(f["tm"], 3))
    if f["ball"] is not None:
        d["b"] = [mm(v) for v in f["ball"]]
    if f["trail"]:
        d["r"] = [mm(v) for q in f["trail"] for v in q]
    if f["net"]:
        d["n"] = round(f["net"], 3)
    if f["hit"] is not None:
        d["h"] = [mm(v) for v in f["hit"]]
    if f["stage"]:
        d["g"] = 1
    if f["bench"]:
        d["g"] = 2
    o = dict(f["o"])
    if o.pop("names", None):
        o["tags"] = [[mm(p["x"]), mm(p["y"]), p["name"], p["n"], p["team"]] for p in f["men"] if p["name"]]
    d["o"] = o
    return d


def chunk(r, i, path):
    n0, n1 = i * CHUNK, min(r.n, (i + 1) * CHUNK)
    json.dump([pack(r.frame(n / 30)) for n in range(n0, n1)], open(path + ".tmp", "w"), separators=(",", ":"))
    os.replace(path + ".tmp", path)


def assets(r, out):
    "world, crowd and cards of one match"
    os.makedirs(f"{out}/cards", exist_ok=True)
    if not os.path.exists(f"{out}/world.json"):
        w, F = world(r.y)
        if (r.d.get("info") or {}).get("attendance") == 0:  # played behind closed doors
            F, w["flags"] = F[:0], []
            for q in w["panels"]:
                q["n"] = q["a"] = 0
        F.tofile(f"{out}/crowd.bin")
        w.update(length=r.len, frames=r.n, chunk=CHUNK, title=r.d["title"])
        json.dump(w, open(f"{out}/world.json", "w"), separators=(",", ":"))
    for n in sorted({q["png"] for q in r.cuts if q.get("png")}):
        p = f"{out}/cards/{n}.png"
        if not os.path.exists(p):
            img = cards.ground(r.y) if n == "ground" else cards.teams(r.y) if n == "teams" else cards.law(r.y, n[4:])
            import cv2

            cv2.imwrite(p, img[..., :3])


if __name__ == "__main__":
    y, out = int(sys.argv[1]), sys.argv[2]
    r = reel.Reel(y)
    assets(r, out)
    if sys.argv[3:4] == ["--at"]:
        json.dump([pack(r.frame(float(v))) for v in sys.argv[4:]], open(f"{out}/f_00000.json", "w"), separators=(",", ":"))
        sys.exit()
    a, b = (int(v) for v in sys.argv[3:5]) if len(sys.argv) > 4 else (0, math.ceil(r.n / CHUNK))
    for i in range(a, b):
        p = f"{out}/f_{i:05d}.json"
        if not os.path.exists(p):
            chunk(r, i, p)
    print("match", y, r.n, "pictures,", math.ceil(r.n / CHUNK), "chunks")
