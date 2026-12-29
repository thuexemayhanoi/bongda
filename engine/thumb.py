"""Thumbnails: two players of the match, its own ground, a few big words. They never show the score, the winner or a card."""
import json, math, os, shutil, subprocess, sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, ROOT)
from engine import export, films, reel


def star(r, i):
    "the man named most often in the script, never because of a goal: goals are not counted"
    L = [q["name"] for q in r.m.squad(i)] if hasattr(r.m, "squad") else [q["name"] for q in r.lu[i]["starters"]]
    say = " ".join(l["text"] for l in r.d["lines"] if l["start"] < r.kick)
    cap = next((q["name"] for q in r.lu[i]["starters"] if q.get("captain")), None) if isinstance(r.y, films.Film) else None
    n = max(L[1:], key=lambda q: (say.count(q), q == cap, -L.index(q)))
    return next(q for q in r.lu[i]["starters"] if q["name"] == n)


def frames(r):
    r.lu = sorted(films.load("lineups")[str(r.y)], key=lambda t: t["team"])
    a, b = star(r, 0), star(r, 1)
    man = lambda team, q, *p, **k: r.figure(team, *p, n=q.get("number"), name=q["name"], cap=q.get("captain", False), **k)
    text = r.d["thumbnail_text"]
    base = dict(trail=None, net=0, hit=None, energy=1.0, tm=2.2, kind="thumb", stage=False, bench=False)
    big = dict(thumb=[text, r.y])
    F, run = [], reel.sk.e.run
    # jumping for the same ball, faces close
    F.append(dict(base, cam=((0, -5.0, 1.6), (0, 0, 1.76), 1560, 2.6), ball=(0.02, -0.1, 2.95), o=big,
                  men=[man(0, a, -0.98, 0, -0.55, emo="shout", move="header", t=0.5), man(1, b, 0.98, 0, math.pi + 0.55, emo="angry", move="header", t=0.5)]))
    # straight at the camera, the other one after him
    F.append(dict(base, cam=((0.1, -7.4, 1.35), (0.1, 0, 1.18), 2080, 2.6), ball=(-0.75, -1.35, 0.2), o=big,
                  men=[man(0, a, -0.85, -0.4, -1.35, emo="shout", pose=run(1.1, 7.5)), man(1, b, 1.15, 0.5, -1.85, emo="angry", pose=run(3.4, 7.0))]))
    # two backs, two numbers, the whole ground in front of them
    F.append(dict(base, cam=((0, -5.6, 1.6), (0, 0, 1.22), 1640, 2.6), ball=(0, 0.6, 0.2), o=big,
                  men=[man(0, a, -1.05, 0, math.pi / 2, emo="focus", move="hands_on_hips", t=0.8), man(1, b, 1.05, 0, math.pi / 2, emo="focus", move="hands_on_hips", t=0.8)]))
    if isinstance(r.y, films.Film):  # the strip with the two names is wide: heads stay under it
        for f, up, zoom in zip(F, (0.25, 0.17, 0.15), (0.96, 0.96, 0.96)):
            eye, to, size, z = f["cam"]
            f["cam"] = (eye, (*to[:2], to[2] + up), size * zoom, z)
    return F


def make(y, out):
    r = reel.Reel(y)
    d = f"{out}/thumb"
    export.assets(r, d)
    json.dump([export.pack({**f, "ball": f["ball"]}) for f in frames(r)], open(f"{d}/f_00000.json", "w"))
    subprocess.run(["node", f"{ROOT}/web/render.mjs", "all", d, f"{d}/pic"], check=True, env={**os.environ, "SCALE": str(1280 / 1920)})
    for i in range(3):
        shutil.move(f"{d}/pic/p_{i:03d}.jpg", f"{out}/thumb_{i + 1}.jpg")
    shutil.rmtree(d)
    print(f"{out}/thumb_1.jpg, thumb_2.jpg, thumb_3.jpg")
