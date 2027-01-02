"""Explainer films (longplan/scripts/NN.txt): a spoken text, and for every sentence a picture.  The language is described in longplan/README.md.

Film(no, voice)  reads the script, puts every line, mark and picture on the clock (the recorded voice sets the pace)
  .frame(v)      one picture in the form engine/export.py packs for web/stage.js; boards and words are drawn by web/explain.js
  .sounds()      what is heard under the voice, for engine/tallsound.py
export(f, out)   files for web/render.mjs: one folder for each ground (w_1966/), pieces of at most 20 seconds
"""
import glob, hashlib, json, math, os, re
import numpy as np

from . import laws, reel, skills as sk, spot, stickball as e  # noqa: F401  (spot adds moves)
from .skills import BASE, MOVES, Actor, dribble, ease, flight, solve

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
FPS, pi = 30, math.pi
GX, GY = 52.5, 4.4
W, H = 1920, 1080
K0 = 230.0  # boards: pixels for a metre of a man
rng = lambda *a: np.random.default_rng([sum(ord(c) * (i + 1) for i, c in enumerate(str(q))) for q in a])

# ---------- shirts. name: shirt, shorts, socks, number, [pattern, second colour]
_K = """URU 8fc4ea 17171d 17171d 17171d|ARG 8fc4ea 17171d ffffff 17171d stripes ffffff|ITA 2457b8 ffffff 2457b8 ffffff|TCH d3202e ffffff 1d3f8f ffffff|HUN 8e1b2b ffffff 1f7a44 ffffff|BRA ffd91f 1d4fa8 ffffff 1e8a4a
FRG ffffff 17171d ffffff 17171d|GER ffffff 17171d ffffff 17171d|SWE ffd91f 1d4fa8 ffd91f 1d4fa8|ENG ffffff 1b2350 ffffff d3202e|ENR d3202e ffffff d3202e ffffff|NED f26a1b ffffff f26a1b 17171d|FRA 1f3f94 ffffff d3202e ffffff|ESP d3202e 16224f 16224f ffd91f|CRO d3202e ffffff ffffff 1d3b8c checks ffffff
GHA ffffff ffffff ffffff 17171d|POR b3202c 1f7a44 1f7a44 ffd91f|AUT ffffff 17171d ffffff 17171d|BEL d3202e 17171d 17171d ffd91f|USA ffffff 1f3f94 ffffff 1f3f94|NOR d3202e ffffff 1d3b8c ffffff|JPN 2146b8 ffffff 2146b8 ffffff|CHN d3202e d3202e d3202e ffd91f|MEX 1b7a45 ffffff d3202e ffffff|SUI d3202e ffffff d3202e ffffff
KOR d3202e 1d3b8c d3202e ffffff|CHI d3202e 1d4fa8 ffffff ffffff|POL ffffff d3202e ffffff d3202e|TUR d3202e ffffff d3202e ffffff|BUL ffffff 1f8a4a d3202e 1f8a4a|ROU ffd91f 1d4fa8 d3202e d3202e|YUG 1d4fa8 ffffff d3202e ffffff|USSR d3202e ffffff d3202e ffffff|DEN d3202e ffffff d3202e ffffff|CZE d3202e ffffff 1d3f8f ffffff|COL ffd91f 1d3b8c d3202e 1d3b8c
CMR 1b7a45 d3202e ffd91f ffd91f|RSA ffd91f 1b7a45 ffd91f 1b7a45|QAT 7a1f3a ffffff 7a1f3a ffffff|CAN d3202e d3202e d3202e ffffff|SCO 1b2350 ffffff d3202e ffffff|WAL d3202e ffffff d3202e ffffff|IRL 1f8a4a ffffff 1f8a4a ffffff|NIR 1f8a4a ffffff 1f8a4a ffffff|NGA 1f8a4a ffffff 1f8a4a ffffff|AUS ffd91f 1b7a45 ffd91f 1b7a45|CRC d3202e 1d4fa8 ffffff ffffff|PAR d3202e 1d4fa8 1d4fa8 ffffff stripes ffffff
CEL ffffff ffffff ffffff 1f8a4a hoops 1f8a4a|INT 1f58c0 17171d 17171d ffffff stripes 17171d|LIV c8102e c8102e c8102e ffffff|BAR a5183e 1d3b8c 1d3b8c ffd91f stripes 1d3b8c|RMA ffffff ffffff ffffff 2b2b6b|MUN d3202e ffffff 17171d ffffff|MUW ffffff ffffff ffffff d3202e|BVB ffe11f 17171d ffe11f 17171d|BAY d3202e d3202e d3202e ffffff|ATM d3202e 1d3b8c d3202e 1d3b8c stripes ffffff|MIL c8202e ffffff 17171d ffffff stripes 17171d|JUV ffffff 17171d 17171d 17171d stripes 17171d
CHE 1d4fc0 1d4fc0 ffffff ffffff|ARS d3202e ffffff d3202e ffffff|MCI 8fc4ea ffffff 8fc4ea 1b2350|TOT ffffff 1b2350 ffffff 1b2350|GLA ffffff 17171d ffffff 1f8a4a|AJA ffffff ffffff ffffff 17171d band d3202e|PSG 1b2350 1b2350 1b2350 ffffff|POT 1d4fc0 ffffff 1d4fc0 ffffff stripes ffffff|MON ffffff ffffff ffffff d3202e|VAL ffffff 17171d ffffff 17171d|LEV d3202e 17171d d3202e ffffff|DEP 1d6fd6 1d6fd6 ffffff ffffff stripes ffffff
ARB 1d3b8c 17171d ffffff ffffff|ARN 16224f 17171d 16224f ffffff|GHR d3202e d3202e d3202e ffffff|FRW f6f7f9 f6f7f9 f6f7f9 1f3f94|RED e5383b ffffff e5383b ffffff|BLU 2b6fd6 ffffff 2b6fd6 ffffff|WHT ffffff 1b2350 ffffff 1b2350|BLK 23242f 23242f 23242f ffffff|YEL ffd91f 1b2350 ffd91f 1b2350|ORA f26a1b ffffff f26a1b ffffff|GRN 2fa84f ffffff 2fa84f ffffff|GRY a9adb9 23242f 23242f 17171d|PUR 7a3fb0 ffffff 7a3fb0 ffffff|OLD f4ecd8 3a2f28 3a2f28 3a2f28|OLR a33a35 f4ecd8 3a2f28 f4ecd8|OLB 3b5278 f4ecd8 3a2f28 f4ecd8
GKG 3fae5a 1f1f28 3fae5a 17171d|GKY f2d21b 1f1f28 f2d21b 17171d|GKB 22222a 22222a 22222a ffffff|GKN 9aa0ad 1f1f28 1f1f28 17171d|GKP ff7ab0 1f1f28 ff7ab0 17171d|SUIT 2b2f45 2b2f45 17171d ffffff|SUB 6b4a35 4a3325 17171d ffffff|SUG 7d8494 5c6272 17171d 17171d|COAT 23242f 3a3c4b 17171d ffffff|SUR 7c2430 2b2f45 17171d ffffff|REF 22222a 22222a 22222a ffffff|RFY f2d21b 22222a 22222a 17171d"""
KITS = {}
for q in _K.replace("\n", "|").split("|"):
    n, *v = q.split()
    c = [[int(z[i : i + 2], 16) / 255 for i in (0, 2, 4)] for z in v[:4]]
    c2 = [int(v[5][i : i + 2], 16) / 255 for i in (0, 2, 4)] if len(v) > 5 else [1, 1, 1]
    KITS[n] = dict(sh=c[0], so=c[1], sk=c[2], nu=c[3], sh2=c2, trim=c[3], pat=v[4] if len(v) > 4 else "solid", show_no=True, crowd=[c[0]] * 4)
for n in KITS:
    if n[:2] == "GK":
        KITS[n]["gk"] = 1
    if n in ("SUIT", "SUB", "SUG", "COAT", "SUR"):
        KITS[n].update(suit=1, pat="suit", sh2=[1, 1, 1], show_no=False)
    if n[:2] == "RF" or n == "REF":
        KITS[n].update(ref=1, show_no=False)
NAMES = dict(URU="Uruguay", ARG="Argentina", ITA="Italy", TCH="Czechoslovakia", HUN="Hungary", BRA="Brazil", FRG="West Germany", GER="Germany", SWE="Sweden", ENG="England", ENR="England", NED="Netherlands", FRA="France", ESP="Spain", CRO="Croatia", GHA="Ghana", GHR="Ghana", FRW="France", ARB="Argentina", ARN="Argentina", POR="Portugal", AUT="Austria", BEL="Belgium", USA="United States", NOR="Norway", JPN="Japan",
             CHN="China", MEX="Mexico", SUI="Switzerland", KOR="South Korea", CHI="Chile", CEL="Celtic", INT="Inter", LIV="Liverpool", BAR="Barcelona", RMA="Real Madrid", MUN="Man United", MUW="Man United", BVB="Dortmund", BAY="Bayern", ATM="Atletico", MIL="AC Milan", JUV="Juventus", CHE="Chelsea", ARS="Arsenal", GLA="Gladbach", AJA="Ajax", USSR="Soviet Union", YUG="Yugoslavia",
             RSA="South Africa", QAT="Qatar", CAN="Canada", MCI="Man City", TOT="Tottenham", PSG="Paris", POT="Porto", MON="Monaco", VAL="Valencia", LEV="Leverkusen", ROU="Romania", POL="Poland", TUR="Turkey", DEN="Denmark", CHL="Chile")
# lon, lat of the places on the maps
PLACE = {k: tuple(map(float, v.split())) for k, v in (q.split(":") for q in """Motherwell:-3.99 55.79|Novi Sad:19.84 45.25|Prague:14.42 50.08|Nuremberg:11.08 49.45|Bellshill:-4.03 55.82|Bridgetown:-59.6 13.1|Accra:-0.19 5.6|Milford:-6.69 54.33|Seville:-5.98 37.39|Naples:14.27 40.85|Gothenburg:11.97 57.7|Rotterdam:4.48 51.92|Lens:2.83 50.43|Daejeon:127.4 36.35|Geneva:6.14 46.2|St Petersburg:30.3 59.95|Salerno:14.77 40.68|Stuttgart:9.18 48.78|Marseille:5.37 43.3|Genoa:8.93 44.41|Brussels:4.35 50.85|Bari:16.87 41.12|Bordeaux:-0.58 44.84|Nantes:-1.55 47.22|Recife:-34.9 -8.05|Brasilia:-47.9 -15.8|Sao Paulo:-46.6 -23.55|Montevideo:-56.2 -34.9|Rome:12.5 41.9|Paris:2.35 48.85|Rio:-43.2 -22.9|Bern:7.45 46.95|Solna:18 59.4|Santiago:-70.65 -33.45|London:-0.13 51.5|Mexico City:-99.1 19.4|Munich:11.6 48.1|Buenos Aires:-58.4 -34.6|Madrid:-3.7 40.4|Los Angeles:-118.2 34|Yokohama:139.6 35.4|Seoul:127 37.5|Berlin:13.4 52.5|Johannesburg:28 -26.2|Moscow:37.6 55.75|Lusail:51.5 25.4|New York:-74 40.7
Glasgow:-4.25 55.86|Lisbon:-9.14 38.72|Liverpool:-2.98 53.4|Gladbach:6.43 51.2|Milltown:-6.63 54.47|Belfast:-5.93 54.6|Dublin:-6.26 53.35|Sheffield:-1.47 53.38|Cambridge:0.12 52.2|Barcelona:2.17 41.39|Valencia:-0.38 39.47|Milan:9.19 45.46|Dortmund:7.47 51.5|Amsterdam:4.9 52.37|Vienna:16.37 48.2|Budapest:19.04 47.5|Zurich:8.54 47.37|Zagreb:16 45.8|Istanbul:29 41|Kyiv:30.5 50.45|Hamburg:10 53.55|Gelsenkirchen:7.1 51.5|Porto:-8.6 41.15
Toronto:-79.4 43.65|Miami:-80.2 25.8|Casablanca:-7.6 33.6|Riyadh:46.7 24.7|Asuncion:-57.6 -25.3|Bogota:-74.1 4.7|Cape Town:18.4 -33.9|Nizhny:44 56.3|Saltcoats:-4.79 55.63|Ardrossan:-4.81 55.64|Atlanta:-84.4 33.75|Sapporo:141.35 43.06|Saint-Etienne:4.39 45.44|Rancagua:-70.74 -34.17|Cordoba:-64.2 -31.4|Rosario:-60.65 -32.95|Turin:7.68 45.07|Hanover:9.73 52.37|Pasadena:-118.1 34.15|Guangzhou:113.3 23.1|Shanghai:121.5 31.2|Sydney:151.2 -33.9|Vancouver:-123.1 49.3|Lyon:4.83 45.76|Frankfurt:8.68 50.1|Stockholm:18.07 59.33|Trencin:18.04 48.9|Trabzon:39.7 41|Saint-Ouen:2.33 48.9|Cardiff:-3.18 51.48|Manchester:-2.24 53.48|Athens:23.7 38""".replace("\n", "|").split("|"))}
REGION = dict(world=(-135, -52, 158, 68), europe=(-14, 35, 42, 62), west=(-12, 36, 24, 56), uk=(-12, 49.6, 6, 59.2), ireland=(-11, 51, -2, 56), scotland=(-9.2, 54.6, 0.2, 57.8), iberia=(-12, 35.5, 6, 44.5), samerica=(-95, -56, -20, 13), americas=(-135, -55, -10, 55), atlantic=(-80, -42, 30, 58), asia=(60, -12, 150, 55), low=(-2, 46.5, 20, 55.5))
FINE = {"europe", "west", "uk", "ireland", "scotland", "iberia", "low"}
FORM = {"1-1-8": [(1, 0, 0), (2, 13, 0), (3, 26, 0), (4, 44, -26), (5, 46, -18), (6, 47, -10), (7, 49, -3), (8, 49, 4), (9, 47, 11), (10, 46, 19), (11, 44, 27)],
        "3-4-3": [(1, 0, 0), (4, 14, -14), (5, 12, 0), (3, 14, 14), (2, 28, -25), (6, 26, -7), (8, 26, 7), (11, 28, 25), (7, 46, -19), (9, 50, 0), (10, 46, 19)],
        "4-3-3": [(1, 0, 0), (2, 16, -24), (5, 14, -8), (4, 14, 8), (3, 16, 24), (6, 27, 0), (8, 33, -12), (10, 33, 12), (7, 47, -23), (9, 50, 0), (11, 47, 23)], "4-4-2": [(1, 0, 0), (2, 16, -24), (5, 14, -8), (4, 14, 8), (3, 16, 24), (7, 33, -24), (6, 30, -8), (8, 30, 8), (11, 33, 24), (9, 47, -7), (10, 47, 7)],
        "2-3-5": [(1, 0, 0), (2, 13, -11), (3, 13, 11), (4, 28, -20), (5, 27, 0), (6, 28, 20), (7, 49, -27), (8, 46, -13), (9, 50, 0), (10, 46, 13), (11, 49, 27)], "WM": [(1, 0, 0), (2, 13, -19), (5, 12, 0), (3, 13, 19), (4, 24, -9), (6, 24, 9), (8, 37, -10), (10, 37, 10), (7, 49, -26), (9, 51, 0), (11, 49, 26)],
        "4-2-4": [(1, 0, 0), (2, 15, -24), (5, 13, -8), (4, 13, 8), (3, 15, 24), (6, 28, -8), (8, 30, 9), (7, 47, -25), (9, 49, -8), (10, 46, 8), (11, 47, 25)], "3-5-2": [(1, 0, 0), (2, 14, -15), (5, 12, 0), (3, 14, 15), (7, 31, -28), (6, 26, -9), (8, 32, 0), (4, 26, 9), (11, 31, 28), (9, 47, -7), (10, 47, 7)],
        "4-2-3-1": [(1, 0, 0), (2, 16, -24), (5, 13, -8), (4, 13, 8), (3, 16, 24), (6, 26, -7), (8, 26, 7), (7, 39, -22), (10, 38, 0), (11, 39, 22), (9, 50, 0)], "1-4-3-2": [(1, 0, 0), (6, 8, 0), (2, 17, -23), (5, 17, -8), (4, 17, 8), (3, 17, 23), (7, 31, -18), (8, 29, 0), (10, 33, 16), (9, 46, -8), (11, 46, 10)]}
STAY = dict(arms_folded=1.1, hands_on_hips=1.2, hands_on_head=1.05, sink_to_knees=2.0, hold_board=1.0, hug=1.3, lift_cup=None, point_and_call=0.6, head_to_chest=None)  # held at this second of the move
SIG = {"yellow": "yellow_card", "red": "red_card", "whistle": "full_time", "book": "book", "var": "var_screen", "flag": "flag_offside", "point": "penalty", "playon": "play_on", "free": "direct_free_kick", "goalsig": "goal"}

SIGNS = set(re.findall(r"^  (\w+)\(p, x, y, z", open(f"{ROOT}/web/explain.js", encoding="utf8").read(), re.M))
TOK = re.compile(r'(?:(\d+):)?(?:([A-Za-z][\w.#:@,*\-]*)=)?(?:"([^"]*)"|(\S+))')


class T:  # one word of a picture line: mark, key, text or value
    def __init__(s, m, k, q, v):
        s.m, s.k, s.q, s.v = int(m) if m else None, k, q, v if q is None else q

    def __repr__(s):
        return f"{s.m}:{s.k}={s.q if s.q is not None else s.v}"


def tokens(t):
    return [T(*m.groups()) for m in TOK.finditer(t)]


def read(no):
    "longplan/scripts/NN.txt -> head, lines [dict(id, text, marks, shots, gap, hold, ch)]"
    p = f"{ROOT}/longplan/scripts/{int(no):02d}.txt"
    top, body = open(p, encoding="utf8").read().split("\n---\n", 1)
    h = {}
    for l in top.splitlines():
        if l.strip() and l[0] != "#":
            k, v = l.split(":", 1)
            h[k.strip()] = v.strip()
    L, shots, ch, gap, mus = [], [], None, 0.0, None
    for i, l in enumerate(body.splitlines()):
        l = l.strip()
        if not l or l[0] == "#":
            continue
        if l.startswith("=="):
            ch = l.strip("= ")
            gap = 0.9
        elif l[0] == "!":
            mus = l[1:].split()
        elif l[0] == "~":
            L[-1]["hold"] += float(l[1:])
        elif l[0] == "[":
            for a, b in re.findall(r"\[(?:\+(\d+) )?(.*?)\](?=\s*(?:\[|$))", l):
                shots.append((int(a) if a else None, b))
        else:
            words, marks, n = [], {}, 0
            for w in re.split(r"(\{\d+\})", l):
                if re.fullmatch(r"\{\d+\}", w):
                    marks[int(w[1:-1])] = len(" ".join(words).split())
                else:
                    words.append(w.strip())
            t = " ".join(" ".join(words).split())
            t = re.sub(r" ([,.!?])", r"\1", t)
            L.append(dict(id=f"n{len(L):03d}", text=t, marks=marks, shots=shots, gap=gap, hold=0.0, ch=ch, mus=mus, src=i))
            shots, ch, gap, mus = [], None, 0.0, None
    assert not shots, f"{no}: a picture without a line at the end"
    return h, L


# ---------- people
def figure(kit, n, move, t, x, y, h, emo="calm", prop=None, name="", ph=0.0):
    look = None
    if move in SIG:
        m, prop = laws.SIGNALS[SIG[move]], laws.PROP[SIG[move]]
        r = m.at(min(t, 1.25) if move in ("yellow", "red", "flag") else t % (m.len + 0.8), 0, 0, h)
    elif move in ("run", "jog", "walk"):
        v = {"run": 6.5, "jog": 3.4, "walk": 1.5}[move]
        return dict(team=kit, n=n, hair=(n + len(name)) % 4, cap=False, name=name, x=x, y=y, h=h, look=h, pose=e.run(t * v / (0.62 * sk.S) + ph, v), emo=emo, prop=prop)
    elif move == "sit":
        return dict(team=kit, n=n, hair=(n + len(name)) % 4, cap=False, name=name, x=x, y=y, h=h, look=h, pose={**reel.SIT, "lean": 0.1 + 0.02 * math.sin(t * 2 + ph)}, emo=emo, prop=prop)
    elif move:
        m = MOVES[move]
        st = STAY.get(move, 0)
        if st:
            q = min(t, st) + 0.03 * math.sin(t * 2.2 + ph)
        elif m.loop:
            q = (t + ph) % m.len
        else:
            q = max(0, (t + ph * 0.15) % (m.len + 0.5))
        r = m.at(min(q, m.len), 0, 0, h)
    else:
        p = solve({**BASE, "up": 0.87 + 0.008 * math.sin(t * 2.6 + ph), "lean": 0.08, "hx": 0.02 * math.sin(t * 1.3 + ph)})[0]
        r = dict(x=0, y=0, h=h, look=h + 0.12 * math.sin(t * 0.7 + ph), pose=p)
    return dict(team=kit, n=n, hair=(n + len(name)) % 4, cap=False, name=name, x=x + r["x"], y=y + r["y"], h=r["h"], look=r["look"], pose=r["pose"], emo=emo, prop=prop)


def who(t):
    "RED#9:clap:joy:cup@700,300*1.2 -> dict"
    a, _, at = t.partition("@")
    p = a.split(":")
    k, _, n = p[0].partition("#")
    size = 1.0
    if "*" in at:
        at, size = at.split("*")
    size = float(size)
    at = [float(q) for q in at.split(",")] if at else None
    if at and size > 1.1 and 900 < (at[1] if len(at) > 1 else 0) < 1100:  # big men keep their head in the picture
        at[1] = 110 + 870 * size
    return dict(kit=k, n=int(n or 0), move=(p[1] if len(p) > 1 else "") or None, emo=(p[2] if len(p) > 2 else "") or "calm", prop=p[3] if len(p) > 3 else None, at=at, size=size)


# ---------- pictures
class Scene:
    """One picture line of the script. It lasts until the next one; every further spoken line is a new turn (another camera)."""

    bg = None

    def __init__(s, film, text, line):
        s.f, s.text = film, text
        k, _, rest = text.partition(" ")
        s.kind = k
        a, _, b = rest.partition(" | ")
        s.tok, s.over = tokens(a), tokens(b)
        s.key = film.ground
        s.turns, s.marks, s.t0, s.t1 = [], {}, 0.0, 0.0
        s.no = len(film.scenes)
        keep = []
        for t in s.tok:
            if t.q is None and t.k is None and t.v[0] == "@" and t.m is None:
                s.key = t.v[1:]
            else:
                keep.append(t)
        s.tok = keep
        s.opt = {t.k: t.v for t in s.tok if t.k and t.m is None}
        s.setup()

    def setup(s):
        pass

    def clock(s):
        "after every time is known"

    def w(s, t, d=0.0):
        "second (from the start of the picture) of a word"
        return d if t.m is None else s.marks[t.m] - s.t0

    def spread(s, L, first=0.25, last=None):
        "times of items: their marks, or evenly over the line"
        D = (last or s.len) - 0.9
        n = len(L)
        return [round(s.w(t, first + D * i / max(1, n)), 3) for i, t in enumerate(L)]

    @property
    def len(s):
        return s.t1 - s.t0

    def stamps(s):
        o = {}
        L = s.over
        for i, t in enumerate(L):
            k = (t.k or "s").split(".")
            if k[0] not in ("y", "s", "b"):
                continue
            a = s.w(t, 0.15)
            n = next((s.w(q, 0.15) for q in L[i + 1 :] if (q.k or "s").split(".")[0] == k[0]), s.len + 9)
            if k[0] == "b":
                n = min(n, a + 1.9)
            o.setdefault(k[0].upper(), []).append([t.v, round(a, 3), round(n, 3)] + ([dict(r="red", g="green", y="yellow", b="blue").get(k[1], k[1]) if k[0] == "s" else k[1]] if len(k) > 1 else []))
        return o

    def spec(s):
        return s.stamps()

    def frame(s, u):
        raise NotImplementedError

    def turn(s, v):
        return max(0, sum(t <= v + 1e-6 for t in s.turns) - 1)

    def sounds(s):
        return []

    energy = 0.3
    loud = 0.35  # crowd


def blank(u, o=None, men=(), ball=None):
    return dict(cam=((-30.0, 0.0, 1.48), (0.0, 0.0, 1.48), K0 * 30, 0), men=list(men), ball=ball, trail=None, net=0.0, hit=None, energy=0.3, tm=u, o=o or {}, stage=False, bench=False)


class Board(Scene):
    loud = 0.0
    DEF = dict(big="navy", list="navy", vs="blue", time="paper", bars="navy", table="navy", map="sea", law="chalk", poll="violet", grid="navy", sign="teal", cmp="navy", men="sky", end="navy", tac="tac")

    def setup(s):
        s.key = s.f.ground
        s.bg = s.opt.get("bg", s.DEF[s.kind])
        s.txt = [t for t in s.tok if t.q is not None and t.k is None]
        s.men = [(who(t.v if t.q is None else t.k), t) for t in s.tok if (t.q is None and t.k is None and re.match(r"[A-Z]{3,4}(#\d+)?(:|@|$)", t.v)) or (t.k and re.match(r"[A-Z]{3,4}(#\d+)?(:|@|$)", t.k))]
        s.y0 = float(s.opt.get("floor", 905))
        for q, _ in s.men:
            q["k"] = s.f.kit(q["kit"])
        if s.kind == "vs":
            a, b = [q for q, _ in s.men][:2]
            a["at"], b["at"] = a["at"] or [520, 868], b["at"] or [1400, 868]
            for q, mv in ((a, None), (b, None)):
                q["size"] = q["size"] if q["size"] != 1 else 1.12
        elif s.men:
            n = len(s.men)
            if s.kind == "men":
                for q, _ in s.men:
                    q["size"] *= 1.02 if any(z.get("move") == "lift_cup" for z, _ in s.men) else 1.25 if n < 6 else 1.08  # the cup must fit under the top edge
            g = min(300, 1560 / n)
            for i, (q, _) in enumerate(s.men):
                if not q["at"]:
                    q["at"] = [960 + (i - (n - 1) / 2) * g, s.y0]
                elif len(q["at"]) == 1:
                    q["at"].append(s.y0)

    def spec(s):
        o = dict(k=s.kind, bg=s.bg, **s.stamps())
        X, op = s.txt, s.opt
        k = s.kind
        v = [t.v for t in X]
        for a in ("z", "y", "x", "w", "pz", "tw", "max", "left", "by", "dec", "cols"):
            if a in op:
                o[a] = float(op[a])
        if "unit" in op:
            o["unit"] = op["unit"].replace("_", " ")
        if k == "big":
            o.update(L=v, at=[round(s.w(t, 0.12 + 0.5 * i), 3) for i, t in enumerate(X)], count="count" in op)
        elif k == "list":
            o.update(title=v[0], L=v[1:], at=s.spread(X[1:]), men=bool(s.men))
            if "marks" in op:
                o["mark"] = op["marks"].split(",")
        elif k == "vs":
            (a, _), (b, _) = s.men[:2]
            nm = op.get("names", "").split("/") if "names" in op else [NAMES.get(a["kit"], a["kit"]), NAMES.get(b["kit"], b["kit"])]
            o.update(a=dict(k=a["k"], n=nm[0].replace("_", " ")), b=dict(k=b["k"], n=nm[1].replace("_", " ")), note=v[0] if v else None, at=[s.w(X[0], 0.5)] if X else [])
            for t in s.tok:
                if t.k == "score":
                    o.update(sc=t.v, sct=round(s.w(t, 0.3), 3))
                if t.k == "sub":
                    o.update(sub=t.v, subt=round(s.w(t, 0.6), 3))
        elif k == "time":
            I = [(t.k or "", t.v, t) for t in s.tok if t.k not in ("bg", "title")]
            o.update(title=op.get("title"), I=[[t.k if t.k else t.v.split("|")[0], t.v if t.k else t.v.split("|")[1]] for t in X] if X else [[a, b] for a, b, _ in I], at=s.spread(X if X else [t for *_, t in I]))
        elif k == "bars":
            o.update(title=v[0], B=[], at=s.spread(X[1:]))
            for t in X[1:]:
                p = t.v.split("|")
                o["B"].append([p[0], float(p[1].replace(",", "")), p[2] if len(p) > 2 and p[2] else None, p[3] if len(p) > 3 else None])
        elif k == "table":
            o.update(title=v[0], H=v[1].split("|"), R=[q.split("|") for q in v[2:]], at=s.spread(X[2:]))
            if "ws" in op:
                o["ws"] = [float(q) for q in op["ws"].split(",")]
        elif k == "map":
            r = s.tok[0].v
            o.update(reg=list(REGION[r]), fine=int(r in FINE), title=v[0] if v else None, hi=[], pins=[], links=[])
            L = [t for t in s.tok[1:] if t.k in ("hi", "pin", "link", "circ") or (t.k or "").split(".")[0] in ("hi", "pin", "link")]
            at = s.spread(L)
            for t, a in zip(L, at):
                kk, _, c = t.k.partition(".")
                if kk == "hi":
                    o["hi"] += [[n.replace("_", " "), a, c or "yellow"] for n in t.v.split("/")]
                elif kk == "pin":
                    p = t.v.split("|")
                    o["pins"].append([*PLACE[p[0]], p[1] if len(p) > 1 else p[0], a, p[2] if len(p) > 2 else "r", c or "red"])
                elif kk == "link":
                    a_, b_ = t.v.split("/")
                    o["links"].append([*PLACE[a_], *PLACE[b_], a, c or None])
                else:
                    p = t.v.split("|")
                    o["circ"] = [*PLACE[p[0]], float(p[1]), a, p[2] if len(p) > 2 else ""]
        elif k == "law":
            o.update(no=v[0], yr=v[1], L=v[2:], at=s.spread(X[2:], 0.35), men=bool(s.men))
        elif k == "poll":
            o.update(q=v[0], O=v[1:], at=s.spread(X[1:], 0.7))
        elif k == "sign":
            assert s.tok[0].v in SIGNS, s.tok[0].v
            o.update(g=s.tok[0].v, t=v[0] if v else None, at=[round(s.w(X[0], 0.45), 3)] if X else [])
            for a in ("red", "both", "fast", "old", "silver"):
                if a in op:
                    o[a] = float(op[a]) if a == "fast" else 1
            for a in ("off", "on", "n", "t2", "yr"):
                if a in op:
                    o[dict(t2="t", yr="yy").get(a, a)] = op[a].replace("_", " ") if a != "on" else int(op[a])
            if "text" in op:
                o["t"] = o["t"]
        elif k == "cmp":
            S = [t.v.split("|") for t in X]
            assert all(len(p) < 3 or not p[2] or p[2] in SIGNS for p in S), S
            o.update(S=[[p[0], p[1], p[2] if len(p) > 2 and p[2] else None, dict(q.split("=") if "=" in q else (q, 1) for q in p[3].split(",")) if len(p) > 3 else {}] for p in S], at=s.spread(X, 0.1))
        elif k == "end":
            o.update(t=v[0])
        elif k == "grid":
            r = s.f.sim(op["sim"])
            o.update(title=v[0], gs=r["S"], gc=r["C"], at=[round(s.w(X[0], 0.5), 3)], dur=float(op.get("dur", max(3, s.len * 0.75))))
        elif k == "tac":
            o.update(title=v[0] if v else None)
        tg = []
        for q, t in s.men:
            if t.q is not None and t.k:
                tg.append([q["at"][0], q["at"][1] + 62, t.v, round(s.w(t, 0.3), 3)])
        if tg:
            o["tags"] = tg
        return o

    def people(s, u):
        M = []
        for i, (q, t) in enumerate(s.men):
            a = s.w(t, 0.0)
            if u < a:
                continue
            x, y = q["at"]
            D = 30.0 / q["size"]  # nearer = bigger
            px = K0 * 30 / D
            M.append(figure(q["k"], q["n"], q["move"], u - a * 0.9, D - 30, (960 - x) / px, pi - (0.25 if x < 960 else -0.25) * (s.kind == "vs"), q["emo"], q["prop"] if q["prop"] else None, ph=i * 0.9))
            M[-1]["_dz"] = (540 - y) / px + 1.48  # feet on this line of the picture
        return M

    def frame(s, u):
        M = s.people(u)
        for m in M:
            dz = m.pop("_dz")
            p = dict(m["pose"])
            if p.get("z") is None:
                J = reel.skel(0, 0, 0, {**p, "z": 0.0})
                p["z"] = 0.06 - min(j[2] for j in J)
            m["pose"] = {**p, "z": p["z"] + dz}
            m["_floor"] = dz
        return blank(u, dict(x=[s.no, round(u, 3)]), M)

    def sounds(s):
        E = [(0.0, "whoosh", 0.16)]
        o = s.sp
        seen = set()
        for a in o.get("at", []) + [q[3] for q in o.get("pins", [])] + [q[4] for q in o.get("links", [])] + ([o["sct"]] if "sct" in o else []):
            if a > 0.2 and round(a, 1) not in seen:
                seen.add(round(a, 1))
                E.append((a, "pop", 0.34))
        if s.kind == "grid":
            E += [(o["at"][0] + o["dur"] * i / 40, "blip", 0.10) for i in range(40)]
        return E


class Clip(Scene):
    "a passage of a match of this channel: clip 1966 goal3 | pen2 | card1 | t=640 | walk | row | coach0 | crowd | toss | cup | winners | losers | ready"
    energy, loud = 0.5, 0.9

    def setup(s):
        s.key = s.tok[0].v
        s.what = s.tok[1].v if len(s.tok) > 1 and not s.tok[1].k else "t" if "t" in s.opt else "goal1"
        s.slow = float(s.opt.get("slow", 1))

    def clock(s):
        r = s.r = s.f.reel(s.key)
        m = re.fullmatch(r"(goal|pen|card|red|yellow)(\d+)", s.what)
        s.q = None
        cam = s.opt.get("cam")
        if m or "t" in s.opt:
            if m:
                L = [k for k in r.m.mark if k["kind"] == m[1] or k.get("card") == m[1] + "_card"]
                k = L[int(m[2]) - 1]
                s.goal = k["t"]
                pre = float(s.opt.get("pre", 3.2 if m[1] == "goal" else 2.4))
                s.v0 = k["t"] - pre
                if s.opt.get("rep"):  # start with the slow replay
                    c = next((q for q in r.cuts if q.get("src") and k["t"] < q["a"] < k["t"] + 14), None)
                    if c:
                        s.v0, s.goal = c["a"] + 0.02, None
            else:
                s.v0, s.goal = float(s.opt["t"]), None
            if cam:
                s.q = dict(next((q for q in r.cuts if q["cam"] == cam), r.shot_at(s.v0)), cam=cam)
                s.q.pop("src", None)
        else:
            n = {"coach0": "coach_face", "coach1": "coach_face"}.get(s.what, s.what)
            L = [q for q in r.cuts if q["cam"] == n]
            assert L or n in ("cup", "winners", "losers", "crowd"), (s.key, s.what, sorted({q["cam"] for q in r.cuts}))
            i = int(s.opt.get("no", 1)) - 1
            q = dict(L[min(i, len(L) - 1)]) if L else dict(cam=n)
            if s.what[-1] in "01" and n == "coach_face":
                q["own"] = int(s.what[-1])
            if n == "row" and "who" in s.opt:
                q["who"] = [int(z) for z in s.opt["who"].split(",")]
            s.q = q
            s.v0 = r.over_ + {"winners": 0.4, "losers": 3.4, "cup": 7}.get(n, 7) if n in ("winners", "losers", "cup") else q.get("a", 20) + 0.05
            s.goal = None

    def frame(s, u):
        v = s.v0 + u * s.slow
        r = s.r
        o = {}
        if s.q:
            i = s.turn(s.t0 + u)
            a = s.turns[i] - s.t0 if s.turns else 0
            D = (s.turns[i + 1] - s.t0 if i + 1 < len(s.turns) else s.len) - a
            q = {**s.q, "a": s.v0 + a * s.slow, "b": s.v0 + (a + D) * s.slow, "part": i + s.no}
            cam = r.camera(q, v, v)
            L, ball = r.cast(q, v, v)
            f = dict(cam=cam, men=L, ball=ball, trail=None, net=0.0, hit=None, energy={"cup": 1.0, "winners": 1.0, "crowd": 0.7}.get(q["cam"], 0.4), tm=v, stage=q["cam"] in ("cup", "end"), bench=False)
            if q["cam"] == "row":
                o["names"] = 1
            if q["cam"] in ("winners", "cup"):
                o["confetti"] = [r.win, u + 2]
            hide = [p for p in L]
            f["men"] = hide
        else:
            f = r.frame(min(v, r.len - 0.1))
            o = {k: z for k, z in f["o"].items() if k in ("hud", "strap", "pens", "confetti", "names", "tags", "big")}
            if s.opt.get("hud") == "0":
                o.pop("hud", None)
            if s.sp.get("B") or s.opt.get("plain"):
                o.pop("big", None)
            if s.sp.get("Y") and "hud" in o:
                o.pop("hud")
            if s.sp.get("S"):
                o.pop("strap", None)
        f["o"] = {**o, "x": [s.no, round(u, 3)]}
        return f

    def sounds(s):
        E = [(0.0, "whoosh", 0.2)]
        if s.q:
            return E
        for g in s.r.m.seg:
            if g["kind"] == "fly":
                a = (g["t0"] - s.v0) / s.slow
                if 0 <= a < s.len and not s.r.shot_at(g["t0"]).get("src"):
                    E.append((a, "kick", 0.4))
        if s.goal and 0 < (a := (s.goal - s.v0) / s.slow) < s.len:
            E += [(a, "net", 0.5), (a + 0.02, "crowd_roar", 0.85), (a + 0.08, "crowd_cheer", 0.7)]
        return E


class Track:
    "somebody whose places are known for every moment (a simulation)"

    def __init__(s, team, n, T_, x, y):
        from scipy.ndimage import gaussian_filter1d as G

        s.team, s.n, s.T = team, n, np.asarray(T_, float)
        dt = s.T[1] - s.T[0]
        g = max(1.0, 0.25 / dt)
        s.x, s.y = G(np.asarray(x, float), g), G(np.asarray(y, float), g)
        vx, vy = np.gradient(s.x, dt), np.gradient(s.y, dt)
        s.v = G(np.hypot(vx, vy), g)
        h = np.unwrap(np.arctan2(vy, vx))
        ok = np.hypot(vx, vy) > 0.5
        s.h = G(np.interp(s.T, s.T[ok], h[ok]), g * 1.5) if ok.any() else np.zeros(len(s.T))
        s.ph = np.cumsum(s.v * dt) / (0.62 * sk.S) + n * 1.3

    def at(s, t):
        g = lambda a: float(np.interp(t, s.T, a))
        v = g(s.v)
        p = e.run(g(s.ph), v)
        if v < 0.8:
            p = sk.mix(solve({**BASE, "up": 0.87 + 0.008 * math.sin(t * 3 + s.n)})[0], p, v / 0.8)
        return dict(x=g(s.x), y=g(s.y), h=g(s.h), look=g(s.h), pose=p, ball=None, ph=g(s.ph))


def near(a, b, k):
    return a + ((b - a + pi) % (2 * pi) - pi) * k


class Tac(Scene):
    """Players on the grass who do what the line says: on the pitch (view 3d) or as discs on a board (view 2d)."""

    energy, loud = 0.35, 0.5
    CAMS = ["side", "high", "close"]

    def setup(s):
        s.two = s.opt.get("view", "3d" if s.kind == "play" else "2d") == "2d"
        if s.two:
            s.bg, s.key, s.loud = "tac", s.f.ground, 0.0
        s.cams = s.opt.get("cam", ",".join(s.CAMS)).split(",")
        s.home, s.team, s.lab, s.form = {}, {}, {}, set()
        s.ev = []
        for t in s.tok:
            v = t.v
            if t.k in ("A", "B"):
                k, _, r = v.partition("/")
                g = re.fullmatch(r"([\dWM-]+)?(?:@(-?[\d.]+))?(?:x([\d.]+))?", r)
                s.team[t.k] = s.f.kit(k)
                if r and g[1]:
                    sg = 1 if t.k == "A" else -1
                    for n, x, y in FORM[g[1]]:
                        X = -50 + x * float(g[3] or 1) * 1.0 + (float(g[2] or 0) if n != 1 else 0)
                        if n != 1:  # a side that is pushed back stays on the grass, its lines close together
                            X = max(X, -45.5 + (x - 13) * 0.36)
                        s.home[f"{t.k}{n}"] = np.array([sg * X, sg * y * 1.0])
                        s.form.add(f"{t.k}{n}")
            elif t.k is None and (g := re.fullmatch(r"([ABR]\d*)@(-?[\d.]+),(-?[\d.]+)", v)) and t.m is None:
                s.home[g[1]] = np.array([float(g[2]), float(g[3])])
                s.form.discard(g[1])
            else:
                s.ev.append(t)
        s.team.setdefault("A", s.f.kit("RED")), s.team.setdefault("B", s.f.kit("BLU"))
        for t in [t for t in s.ev if t.k == "off"]:  # off=A10/B3: these men are not there (sent off)
            s.ev.remove(t)
            for n in t.v.split("/"):
                s.home.pop(n, None)
                s.form.discard(n)
        s.gk = [s.f.kit(s.opt.get("ka", "GKG")), s.f.kit(s.opt.get("kb", "GKY"))]
        s.rk = s.f.kit("REF")
        for n in s.home:
            s.lab[n] = None
        s.emo = {t.k[4:]: t for t in s.tok if t.k and t.k.startswith("emo.")}

    def kitof(s, n):
        return s.rk if n[0] == "R" else s.gk["AB".index(n[0])] if n[1:] == "1" else s.team[n[0]]

    def spec(s):
        if not s.two:
            o = s.stamps()
            return {**o, "by": 830} if s.note and "B" in o and "S" not in o else {**o, "by": 190} if "B" in o else o
        t = next((t.v for t in s.tok if t.q is not None and t.k is None), s.opt.get("title"))
        return dict(k="tac", bg="tac", title=t, **s.stamps())

    # ---- time that stands still
    def tp(s, u):
        return u - sum(max(0.0, min(u, b) - a) for a, b in s.ice)

    def clock(s):
        D = s.len
        fr = sorted((s.w(t), t.v) for t in s.ev if t.k is None and t.v in ("freeze", "go"))
        s.ice = []
        for i, (a, n) in enumerate(fr):
            if n == "freeze":
                s.ice.append((a, next((b for b, q in fr[i + 1 :] if q == "go"), D + 9)))
        at = lambda t, d=0.35: s.tp(s.w(t, d))
        P = s.P = {n: [(-1.0, *p)] for n, p in s.home.items()}  # where everybody is meant to be: [(t, x, y)], straight lines between
        pos = s.pos = lambda n, t: np.array([np.interp(t, [q[0] for q in P[n]], [q[i] for q in P[n]]) for i in (1, 2)])
        runs, passes, acts, follow = [], [], {n: [] for n in P}, {}
        s.prim, s.note, s.line, s.rings, s.chain, s.flag = [], [], [], [], [], None
        hold = None
        for t in s.ev:
            v, k = t.v, (t.k or "").split(".")
            if not t.k and v in ("freeze", "go"):
                continue
            if k[0] == "ball":
                hold = v
            elif k[0] == "follow":
                follow[k[1]] = (v, at(t, 0))
            elif k[0] == "line":
                s.line.append((v, s.w(t), t))
            elif k[0] in ("zone", "arrow", "way"):
                s.prim.append((k, v, s.w(t, 0.2)))
            elif k[0] == "ring":
                s.rings += [(q, s.w(t, 0.1), k[1] if len(k) > 1 else "yellow") for q in v.split(",")]
            elif k[0] == "link":
                s.chain.append((v.split(","), s.w(t, 0.1), k[1] if len(k) > 1 else "white"))
            elif k[0] in ("n", "t"):
                s.note.append((k[1], t.v, s.w(t, 0.2), k[2] if len(k) > 2 else None, k[0] == "n"))
            elif k[0] == "" and v not in ("freeze", "go"):
                if g := re.fullmatch(r"([ABR]\d*)((?:>-?[\d.]+,-?[\d.]+)+)(?:\*([\d.]+))?", v):
                    runs.append((at(t), g[1], [tuple(map(float, q.split(","))) for q in g[2][1:].split(">")], float(g[3] or 6.5)))
                elif g := re.fullmatch(r"([AB]\d+)([-^])([AB]\d+|-?[\d.]+,-?[\d.]+)(?:\*([\d.]+))?", v):
                    passes.append([at(t), g[1], g[2], g[3], float(g[4] or 0)])
                elif g := re.fullmatch(r"([AB]\d+)!(goal|save|over|post|wide)([LRC]?)(h?)", v):
                    passes.append([at(t), g[1], "!", (g[2], g[3] or "L", g[4]), 0])
                elif g := re.fullmatch(r"([ABR]\d*)!(\w+)(?:,(-?[\d.]+))?(?:,([LR]))?", v):
                    acts[g[1]].append((at(t), g[2], float(g[3]) if g[3] else None, g[4]))
                elif v == "flag":
                    s.flag = s.w(t)
                elif v == "drift0":
                    s.form = set()
                elif not t.k and v not in ("2d", "3d"):
                    raise ValueError(f"{s.f.no}: what is {v!r} in [{s.text}]")
            elif k[0] not in ("A", "B", "cam", "view", "at", "ka", "kb", "emo", "bg", "trail", "title", "hud", "noball", "slow", "off", "zoom"):
                raise ValueError(f"{s.f.no}: what is {t!r} in [{s.text}]")
        for t0, n, pts, sp in sorted(runs, key=lambda r: r[0]):
            a, t = pos(n, t0), t0
            P[n] = [q for q in P[n] if q[0] < t0] + [(t0, *a)]
            for p in pts:
                t += max(0.25, float(np.hypot(*(np.array(p) - a))) / sp)
                P[n].append((t, *p))
                a = np.array(p)
            s.form.discard(n)
        for n, (m, t0) in follow.items():
            g = 1 if n[0] == "B" else -1
            K = np.arange(max(0, t0), D + 1.5, 0.25)
            P[n] = [(-1.0, *s.home[n])] + ([(t0, *s.home[n])] if t0 > 0 else []) + [(t + 0.3, *(pos(m, t - 0.25) + np.array([1.5 * g, 0.5 * (1 if pos(m, t)[1] < 0 else -1)]))) for t in K]
            s.form.discard(n)
        # ---- the ball: who has it, and its flights
        s.B = []  # (t0, t1, "h", who) or (t0, t1, "f", from, to, high)
        t_free, cur, now = -1.0, hold if hold and hold[0] in "AB" else None, None if not hold or hold[0] in "AB" else np.array([*map(float, hold.split(",")), 0.2])
        s.shot = None
        foot = {}
        s.kicks = []
        for q in sorted(passes, key=lambda q: q[0]):
            t, a, how, b, sp = q
            t = max(t, t_free + 0.3)
            mv = {"-": "pass_short", "^": "pass_long", "!": "shot_placed"}[how]
            tc = MOVES[mv].out[0]
            pa = pos(a, t)
            if how == "!":
                sg = 1 if a[0] == "A" else -1
                out, z, hi = b
                y = {"L": 3.3, "R": -3.3, "C": 0.3}[z] * sg
                tgt = np.array([GX * sg, y if out != "post" else 4.35 * np.sign(y), 2.2 if hi else 0.7])
                if out == "over":
                    tgt = np.array([GX * sg + 6 * sg, y * 0.8, 6.0])
                if out == "wide":
                    tgt = np.array([GX * sg + 3 * sg, 7.2 * np.sign(y), 0.9])
                v = 24.0
            elif b[0] in "AB" and b[1:].isdigit():
                v = sp or (15.0 if how == "-" else 19.0)
                tr = t + tc + 0.6
                for _ in range(4):
                    tr = t + tc + max(0.32, float(np.hypot(*(pos(b, tr) - pa))) / v)
                tgt = np.array([*pos(b, tr), 0.2])
            else:
                v = sp or (14.0 if how == "-" else 18.0)
                tgt = np.array([*map(float, b.split(",")), 0.2])
            h = math.atan2(tgt[1] - pa[1], tgt[0] - pa[0])
            acts[a].append((t, mv, h, None))
            t1 = t + tc + max(0.3, float(np.hypot(*(tgt[:2] - pa))) / v)
            s.B.append([t + tc, t1, "f", a, b if how != "!" else None, tgt, 0.0 if how == "-" else 0.16 * float(np.hypot(*(tgt[:2] - pa))) if how == "^" else 0.15])
            s.kicks.append(t + tc)
            t_free = t1
            if how == "!":
                s.shot = (a, *b, t + tc, t1, tgt, sg)
        # ---- everybody else moves a little with the ball
        def plan(t):
            o = s.home.get(cur) if cur else now[:2] if now is not None else np.zeros(2)
            for q in s.B:
                if t >= q[0]:
                    o = q[5][:2]
            if cur and not any(t >= q[0] for q in s.B):
                o = pos(cur, t)
            return np.array(o[:2], float)

        K = np.arange(0, D + 1.6, 0.5)
        if s.form and (cur or now is not None):
            b0 = plan(0)
            c = np.array([plan(t) for t in K])
            c = np.array([c[max(0, i - 2) : i + 1].mean(0) for i in range(len(K))])
            for n in s.form:
                if n[1:] == "1":
                    continue
                r = rng(s.no, n)
                w1, w2, ph = r.uniform(0.16, 0.26), r.uniform(0.18, 0.3), r.uniform(0, 6)
                P[n] = [(-1.0, *s.home[n])] + [(t, *(s.home[n] + np.array([w1, w2]) * (q - b0) + 0.45 * np.array([math.sin(t * 0.9 + ph), math.cos(t * 0.7 + ph)]))) for t, q in zip(K, c)]
        # ---- the goalkeeper
        if s.shot:
            a, out, z, hi, tk, ta, tgt, sg = s.shot
            g = ("B" if a[0] == "A" else "A") + "1"
            if g in P:
                x0 = pos(g, tk)
                name, side = ("gk_dive_high" if hi else "gk_dive_low"), ("L" if (tgt[1] - x0[1]) * (-sg) < 0 else "R")
                hg = pi if sg > 0 else 0.0
                # gk_dive goes to his left; side L mirrors it
                left = (tgt[1] > x0[1]) == (sg < 0)
                side = "R" if left else "L"
                acts[g].append((ta - 0.44 if out == "save" else ta - 0.3, name, hg, side))
                if out == "save":
                    q = MOVES[name].at(0.46, *x0, hg, side)["ball"]
                    s.B[-1][5] = np.array(q)
        # ---- actors
        s.A = {}
        for n in P:
            A = []
            te = -9
            for t, mv, h, sd in sorted(acts[n], key=lambda q: q[0]):
                t = max(t, te + 0.02)
                if mv in SIG:
                    A_ = None
                    s.sig = getattr(s, "sig", {})
                    s.sig[n] = (t, mv, h)
                    continue
                k = dict(side=sd or "R")
                if h is not None:
                    k["h"] = h if abs(h) <= 2 * pi + 0.01 and mv in ("pass_short", "pass_long", "shot_placed", "gk_dive_low", "gk_dive_high") else math.radians(h)
                A.append((t, mv, k))
                te = t + MOVES[mv].len + (sk.UP if MOVES[mv].key(MOVES[mv].len)["up"] < 0.5 else 0)
            p = sorted({round(q[0], 3): q for q in P[n]}.values())
            s.A[n] = Actor(0, int(n[1:] or 0), p if len(p) > 1 else [(-1.0, *p[0][1:]), (D + 1.5, *p[0][1:])], A, t0=-1.0, t1=D + 2)
            s.A[n].busy = [(a, b) for a, b, *_ in s.A[n].acts]
        s.cur0, s.now0 = cur, now
        for q in s.B:
            a = s.A[q[3]].at(q[0])
            q.append(np.array(a["ball"]) if a["ball"] is not None else np.array([a["x"], a["y"], 0.2]))
            if q[4] and q[4][0] in "AB" and q[4][1:].isdigit():
                r = s.A[q[4]].at(q[1])
                h = math.atan2(q[6 + 1][1] - r["y"], q[7][0] - r["x"]) if math.hypot(*np.subtract(s.pos(q[4], q[1]), s.pos(q[4], q[1] - 0.3))) < 0.6 else r["h"]
                q[5] = np.array([r["x"] + 0.62 * math.cos(h), r["y"] + 0.62 * math.sin(h), 0.2])

    def ball(s, t):
        "place of the ball at time t of the play, who has it"
        last = None
        for q in s.B:
            if t < q[0]:
                break
            last = q
        nxt = next((q for q in s.B if q[0] > t), None)
        if last is None:
            if s.cur0:
                return s.feet(s.cur0, t, nxt), s.cur0
            return (s.now0, None)
        t0, t1, _, a, b, tgt, high, src = last
        if t <= t1:
            return flight(src, tgt, (t - t0) / max(0.05, t1 - t0), high, 0), None
        if s.shot and last is s.B[-1] and b is None:
            out, sg = s.shot[1], s.shot[7]
            d = t - t1
            if out == "goal":
                return flight(tgt, (GX * sg + 1.5 * sg, tgt[1] * 1.0, 0.2), min(1, d / 0.45), 0.1), None
            if out == "save":
                w = np.sign(tgt[1]) or 1
                return flight(tgt, (tgt[0] - 7 * sg, tgt[1] + 5 * w, 0.2), min(1, d / 1.0), 0.8), None
            if out == "post":
                return flight(tgt, (tgt[0] - 9 * sg, -tgt[1] * 0.5, 0.2), min(1, d / 1.0), 0.3), None
            return flight(tgt, np.array(tgt) + np.array([7 * sg, tgt[1] * 0.2, 1]), min(1, d / 0.8)), None
        if b and b[0] in "AB" and b[1:].isdigit():
            p = s.feet(b, t, nxt)
            k = ease((t - t1) / 0.35)
            return np.array(tgt) * (1 - k) + np.array(p) * k, b
        return np.array(tgt), None

    def feet(s, n, t, nxt=None):
        a = s.A[n].at(t)
        if a["ball"] is not None:
            return a["ball"]
        v = float(np.interp(t, s.A[n].T, s.A[n].v))
        if v > 1.0:
            p = dribble(a)
        else:
            h = s.facing(n, a, t, None)
            p = np.array([a["x"] + 0.62 * math.cos(h), a["y"] + 0.62 * math.sin(h), 0.2])
        if nxt is not None and nxt[3] == n and nxt[0] - t < 0.42:  # on to the place where the foot will meet it
            q = s.A[n].at(nxt[0])["ball"]
            if q is not None:
                k = ease(1 - (nxt[0] - t) / 0.42)
                p = np.array(p) * (1 - k) + np.array(q) * k
        return p

    def facing(s, n, a, t, b):
        "a standing player looks at the ball; the one who has it looks at the goal"
        if n[0] == "R" or b is None:
            return a["h"] if b is not None or n[0] == "R" else (0.0 if n[0] == "A" else pi)
        return math.atan2(b[1] - a["y"], b[0] - a["x"])

    def linex(s, v, t):
        "the offside line of side v: the last but one of its players, or the ball"
        sg = 1 if v[0] == "B" else -1
        X = sorted((s.A[n].at(t)["x"] * sg for n in s.A if n[0] == v[0]), reverse=True)
        k = int(v[1:]) if v[1:] else 2
        x = X[k - 1] if len(X) >= k else 0.0
        b, _ = s.ball(t)
        if b is not None and v[1:] != "9":
            x = max(x, float(b[0]) * sg)
        return max(x, 0.0) * sg

    def men(s, t, u):
        b, own = s.ball(t) if (s.cur0 or s.now0 is not None or s.B) else (None, None)
        M = []
        for n, A in s.A.items():
            a = A.at(t)
            v = float(np.interp(t, A.T, A.v))
            if n in getattr(s, "sig", {}):
                t0, mv, h = s.sig[n]
                if t >= t0:
                    M.append({**figure(s.kitof(n), int(n[1:] or 0), mv, t - t0, a["x"], a["y"], math.radians(h) if h is not None else -pi / 2, "angry" if mv == "red" else "calm"), "_n": n})
                    continue
            h, look = a["h"], a.get("look", a["h"])
            bz = min((1 if p <= t <= q else 0) for p, q in A.busy) if A.busy and any(p <= t <= q for p, q in A.busy) else 0
            if b is not None and not bz:
                f = s.facing(n, a, t, b) if n != own else (0.0 if n[0] == "A" else pi)
                w = ease(1 - v / 1.2)
                near_act = min([abs(t - p) for p, q in A.busy] + [abs(t - q) for p, q in A.busy] + [9])
                w *= ease(near_act / 0.4)
                h = near(h, f, w)
                look = near(h, math.atan2(b[1] - a["y"], b[0] - a["x"]), 0.5) if n != own else h
            emo = "focus"
            if n in s.emo and u >= s.w(s.emo[n]):
                emo = s.emo[n].v
            elif s.shot and t > s.shot[5] + 0.2:
                good = (s.shot[1] == "goal") == (n[0] == s.shot[0][0])
                emo = "joy" if good else "sad"
            M.append(dict(team=s.kitof(n), n=int(n[1:] or 0), hair=(int(n[1:] or 0) * 3 + ord(n[0])) % 4, cap=False, name="", x=a["x"], y=a["y"], h=h, look=look, pose=a["pose"], emo=emo, prop=None, _n=n))
        if s.flag is not None:
            x = s.linex("B", t)
            k = u - s.flag
            M.append({**figure(s.rk, 0, "flag" if k > 0 else None, max(0, k), x, 35.6, -pi / 2, "calm", "flag"), "_n": "F"})
        return M, b

    def marks_on(s, t, u, M, b):
        G, N = [], []
        at = {m["_n"]: (m["x"], m["y"]) for m in M}
        for k, v, a in s.prim:
            if u < a:
                continue
            g = ease((u - a) / 0.35)
            c = k[1] if len(k) > 1 else "yellow"
            if k[0] == "zone":
                x0, y0, x1, y1 = map(float, v.split(","))
                G.append(dict(k="z", p=[(x0, y0), (x1, y0), (x1, y1), (x0, y1)], c=c, o=round(g, 2)))
            else:
                q = v.split(">")
                p = [at[z] if z in at else tuple(map(float, z.split(","))) for z in q]
                e_ = np.array(p[0]) + (np.array(p[1]) - np.array(p[0])) * g
                G.append(dict(k="a", p=[tuple(p[0]), tuple(map(float, e_))], c=c, w=8 if k[0] == "way" else 11))
        for L, a, c in s.chain:
            if u >= a:
                G.append(dict(k="l", p=[at[n] for n in L if n in at], c=c, w=7, o=round(ease((u - a) / 0.3), 2)))
        for v, a, tk in s.line:
            if u >= a:
                x = s.linex(v, t)
                c = (tk.k.split(".") + ["yellow"])[1]
                w = 34 * ease((u - a) / 0.35)
                G.append(dict(k="l", p=[(x, -w), (x, w)], c=c, w=9))
        for n, a, c in s.rings:
            if u >= a and n in at:
                r = 1.25 * ease((u - a) / 0.25) * (1 + 0.06 * math.sin(u * 6)) * (2.0 if s.two else 1)
                G.append(dict(k="r", p=[(at[n][0] + r * math.cos(i * pi / 10), at[n][1] + r * math.sin(i * pi / 10)) for i in range(20)], c=c, w=8))
        for n, t_, a, c, big in s.note:
            if u >= a:
                if n in at:
                    x, y, z = *at[n], 2.9 if not s.two else 0
                    if s.two:
                        y += 2.2
                else:
                    x, y = map(float, n.replace("m", "-").replace("_", ",").replace("x", "").split(",")) if "_" in n else s.ball(t)[0][:2]
                    z = 0.6 if not s.two else 0
                N.append([round(float(x), 2), round(float(y), 2), z, t_, c, round(u - a, 2), int(big)])
        return G, N

    def camera(s, u, t):
        i = s.turn(s.t0 + u)
        a = (s.turns[i] - s.t0) if s.turns else 0
        D = ((s.turns[i + 1] - s.t0) if i + 1 < len(s.turns) else s.len) - a
        k = ease((u - a) / max(0.5, D))
        c = s.cams[i % len(s.cams)]
        if "at" in s.opt:
            f = np.array([float(q) for q in s.opt["at"].split(",")])
        else:
            f = np.mean([s.focus(t + d) for d in np.linspace(-0.9, 0.9, 13)], 0)
        x, y = float(np.clip(f[0], -46, 46)), float(f[1])
        z = float(s.opt.get("zoom", 1))
        fit = lambda d, lo, hi, w=8: float(np.clip(0.78 * 1920 * d / (wd + w), lo, hi))
        if c in ("side", "wide", "high", "line"):  # the picture is as close as the ball and the men with a name allow
            if "at" not in s.opt:
                Q = np.mean([s.box(u + d) for d in np.linspace(-1.1, 1.1, 12)], 0)
                x, y, wd = float(np.clip((Q[0] + Q[1]) / 2, -45, 45)), float((Q[2] + Q[3]) / 2), float(Q[1] - Q[0])
            else:
                wd = 18
        if c == "side":
            return (x * 0.84, -50, 13), (x * 0.98, y * 0.75 + 0.6, 0.8), fit(50 + y, 2150, 3500) * z, 0
        if c == "wide":
            return (x * 0.5, -62, 19), (x * 0.94, y * 0.5 + 1.5, 0), fit(62 + y, 2000, 2700, 16) * z, 0
        if c == "high":
            return (x * 0.9 + 3 - 6 * k, y - 27, 21), (x * 0.98, y + 1.0, 0), fit(34, 1500, 2300) * z, 0
        if c == "top":
            return (x, y - 20, 46), (x, y + 1, 0), 1500 * z, 0
        if c == "close":
            return (x + 2.5 - 5 * k, max(-37.0, y - 13.5), 3.4), (x + 0.5, y + 0.8, 1.15), 1350 * z, 0
        if c == "low":
            return (x + 1.8 - 3 * k, max(-37.0, y - 8.6), 1.7), (x + 0.3, y + 0.8, 1.25), 1350 * z, 1.6
        if c == "line":
            lx = s.linex(s.line[0][0] if s.line else "B", t)
            yy = np.mean([s.pos(n, t)[1] for n in {q[0] for q in s.note if q[0] in s.P} or {"A9"} & set(s.P)] or [2])
            return (lx - 0.25, yy - 24 + 2.5 * k, 4.6), (lx, yy, 1.1), 1500 * z, 0
        if c == "behind":
            return (x - 17 + 2 * k, y * 0.75 - 3, 6.2), (x + 12, y * 0.4, 0.6), 1250 * z, 0
        if c == "goal":
            sg = 1 if x > 0 else -1
            return (59.5 * sg, -5 + 3 * k, 5.6), (40 * sg, y * 0.3, 0.4), 1250 * z, 0
        if c == "box":
            sg = 1 if x > 0 else -1
            return (33 * sg, -22 + 3 * k, 6.5), (46 * sg, 0.8, 0.9), 1800 * z, 0
        raise ValueError(c)

    def box(s, u):  # x0, x1, y0, y1 of what matters now
        t = s.tp(min(max(u, 0.0), s.len))
        P = [s.focus(t)] + [s.pos(q[0], t) for q in s.note + s.rings + [(n, a, 0) for L, a, _ in s.chain for n in L] + [(v, a, 0) for v, a, _ in s.line] if q[0] in s.P and q[0][1:] != "1" and u >= (q[2] if len(q) > 3 else q[1]) - 0.3]
        P = np.array(P, float)
        return [P[:, 0].min(), P[:, 0].max(), P[:, 1].min(), P[:, 1].max()]

    def focus(s, t):
        t = min(max(t, 0), s.tp(s.len))
        if s.cur0 or s.now0 is not None or s.B:
            b, _ = s.ball(t)
            return np.array(b[:2], float)
        L = [s.pos(n, t) for n in s.A if n[1:] != "1"]
        return np.mean(L, 0) if L else np.zeros(2)

    def frame(s, u):
        t = s.tp(u)
        M, b = s.men(t, u)
        G, N = s.marks_on(t, u, M, b)
        rd = lambda g: {**g, "p": [[round(float(c), 2) for c in q] for q in g["p"]]}
        G = [rd(g) for g in G]
        o = dict(x=[s.no, round(u, 3)])
        if s.two:
            o.update(g=G, n=N, d=[[m["team"], m["n"], round(m["x"], 2), round(m["y"], 2), 1] for m in M if m["_n"] != "F"])
            if b is not None:
                _, own = s.ball(t)
                b = np.array(b, float)
                if own:  # beside his disc, not on his number
                    m = next(q for q in M if q["_n"] == own)
                    sg = 1 if own[0] == "A" else -1
                    b[:2] = m["x"] + 2.3 * sg, m["y"] - 1.2
                o["b"] = [round(float(v), 2) for v in b]
            return blank(u, o)
        o.update(g=G, n=N)
        tr, net, hit = None, 0.0, None
        f = next((q for q in s.B if q[0] < t <= q[1] + 0.05), None)
        if f and not any(a <= u < b_ for a, b_ in s.ice):
            tr = [s.ball(z)[0] for z in np.linspace(max(f[0], t - 0.16), t, 8)]
        if s.shot and s.shot[1] == "goal" and t > s.shot[5] + 0.06:
            d = t - s.shot[5] - 0.06
            net = math.exp(-2.6 * d) * (0.35 + 0.65 * math.cos(11 * d))
            hit = np.array([GX * s.shot[7] + 1.6 * s.shot[7], s.shot[6][1], s.shot[6][2]])
        en = 1.0 if s.shot and s.shot[1] == "goal" and t > s.shot[5] else s.energy
        return dict(cam=s.camera(u, t), men=M, ball=b, trail=tr, net=net, hit=hit, energy=en, tm=u, o=o, stage=False, bench=False)

    def sounds(s):
        E = [(0.0, "whoosh", 0.16)]
        back = lambda t: t + sum(b - a for a, b in s.ice if a <= t)  # good enough: nothing is kicked while the play stands still
        for t in s.kicks:
            if back(t) < s.len:
                E.append((back(t), "kick", 0.5))
        if s.shot and back(s.shot[5]) < s.len:
            a = back(s.shot[5])
            E += [(a, "net", 0.6), (a, "crowd_roar", 0.8), (a + 0.05, "crowd_cheer", 0.6)] if s.shot[1] == "goal" else [(a + 0.1, "crowd_ooh", 0.7)] + ([(a, "post", 0.7)] if s.shot[1] == "post" else [(a, "kick", 0.5)] if s.shot[1] == "save" else [])
        if s.flag is not None:
            E.append((s.flag + 0.1, "whistle_short", 0.12))
        for a, _ in s.ice:
            E.append((a, "freeze", 0.4))
        for *_, a, c, big in s.note:
            if a > 0.25:
                E.append((a, "pop", 0.3))
        for _, a, _ in s.line:
            E.append((a + 0.02, "tick", 0.2))
        for k in getattr(s, "sig", {}).values():
            E.append((back(k[0]), "whistle_short", 0.12))
        return E


class Stand(Scene):
    "people on the grass in front of the camera: stand @1966 ENR#9:arms_wide:joy@-1,0,-90=\"Hurst\" REF:red@1,0 cam=front"
    energy, loud = 0.4, 0.55

    def setup(s):
        s.L = []
        for t in s.tok:
            v = t.k if t.q is not None and t.k else t.v if t.k is None else None
            if v and re.match(r"[A-Z]{3,4}(#\d+)?(:|@|$)", v):
                q = who(v)
                q["tok"], q["name"] = t, t.v if t.q is not None and t.k else ""
                q["k"] = s.f.kit(q["kit"])
                s.L.append(q)
        n = len(s.L)
        for i, q in enumerate(s.L):
            if not q["at"]:
                q["at"] = [(i - (n - 1) / 2) * 1.9, 0.25 * (i % 2)]
            if len(q["at"]) < 3:
                q["at"] = [*q["at"][:2], -90 - q["at"][0] * 3]
        s.cams = s.opt.get("cam", "front,left,right").split(",")
        s.bl = [float(v) for v in s.opt["ball"].split(",")] if "ball" in s.opt else None
        s.c = [float(v) for v in s.opt.get("at", "0,0").split(",")]

    def frame(s, u):
        M = []
        for i, q in enumerate(s.L):
            a = s.w(q["tok"], 0.0)
            x, y, h = q["at"]
            M.append(figure(q["k"], q["n"], q["move"] if u >= a else None, u - a + 0.12 * i if u >= a else u, x + s.c[0], y + s.c[1], math.radians(h), q["emo"] if u >= a else "calm", q["prop"], q["name"], ph=i * 0.9))
        i = s.turn(s.t0 + u)
        a = (s.turns[i] - s.t0) if s.turns else 0
        D = ((s.turns[i + 1] - s.t0) if i + 1 < len(s.turns) else s.len) - a
        k = (u - a) / max(0.5, D)
        xs = [q["at"][0] for q in s.L] or [0]
        ys = [q["at"][1] for q in s.L] or [0]
        cx, cy, wd = (min(xs) + max(xs)) / 2 + s.c[0], (min(ys) + max(ys)) / 2 + s.c[1], max(xs) - min(xs)
        d = (5.4 + 0.95 * wd) / float(s.opt.get("zoom", 1))
        c = s.cams[i % len(s.cams)]
        z = float(s.opt.get("z", 1.35))
        if c == "front":
            cam = ((cx + 0.8 - 1.6 * k, cy - d, 1.7), (cx, cy, z), 1240 + 90 * k, 2.0)
        elif c in ("left", "right"):
            g = -1 if c == "left" else 1
            cam = ((cx + g * d * 0.62, cy - d * 0.8, 1.9 + 0.5 * k), (cx, cy, z), 1260, 2.0)
        elif c == "low":
            cam = ((cx + 1.2 - 1.0 * k, cy - d * 0.92, 0.7), (cx, cy, z + 0.25), 1260, 2.0)
        elif c == "high":
            cam = ((cx + 2 - 4 * k, cy - d * 1.5, 6.2), (cx, cy, 0.9), 1250, 0.8)
        elif c == "wide":
            cam = ((cx + 3 - 5 * k, cy - d * 2.3, 4.5), (cx, cy + 1, 1.4), 1300, 0)
        o = dict(x=[s.no, round(u, 3)])
        if any(q["name"] for q in s.L):
            o["n"] = [[round(m["x"], 2), round(m["y"], 2), 2.95, m["name"], None, round(u - s.w(q["tok"], 0.25), 2), 0] for m, q in zip(M, s.L) if m["name"] and u >= s.w(q["tok"], 0.25)]
        return dict(cam=cam, men=M, ball=np.array([*s.bl, 0.2][:3]) if s.bl else None, trail=None, net=0.0, hit=None, energy=float(s.opt.get("crowd", s.energy)), tm=u, o=o, stage=False, bench=False)

    def sounds(s):
        E = [(0.0, "whoosh", 0.16)]
        for q in s.L:
            a = s.w(q["tok"], 0.3)
            if q["move"] in ("red", "yellow"):
                E += [(a, "whistle_short", 0.14), (a + 0.3, "crowd_boo" if q["move"] == "red" else "crowd_ooh", 0.5)]
            elif q["move"] == "whistle":
                E.append((a, "whistle_long", 0.14))
            elif q["move"] in ("jump_punch", "lift_cup"):
                E.append((a, "crowd_cheer", 0.5))
        return E


class Pen(Scene):
    """A penalty: pen RED BLU goal aim=L (invented), or pen wc1998-arg-eng 5 (a real kick of shootouts/matches.json). kick = second in which the foot meets the ball."""
    energy, loud = 0.55, 0.8

    def setup(s):
        from . import shootout as S

        a = s.tok[0].v
        s.real = a[0].islower()
        if s.real:
            s.key = "p-" + a
            s.sf = s.f.shoot(a)
            s.K = s.sf.K[int(s.tok[1].v) - 1]
            s.map = None
        else:
            s.kits = [s.f.kit(a), s.f.kit(s.tok[1].v), s.f.kit("GKG"), s.f.kit("GKY")]

            class Fake:
                id, last, keep = f"x{s.no}", 99, ((("", 1)), (("", 1)))
                look = staticmethod(lambda n: sum(map(ord, n)) * 7 % 4)

                def person(q, team, n, name, z, emo, prop=None):
                    return dict(team=s.kits[team], n=n, hair=(n * 3 + team) % 4, cap=False, name="", x=z["x"], y=z["y"], h=z["h"], look=z.get("look", z["h"]), pose=z["pose"], emo=emo, prop=prop)

            out = s.tok[2].v
            s.K = S.Kick(Fake(), s.no, dict(team="A", name="n", number=int(s.opt.get("no", 9)), out=out, aim=s.opt.get("aim", "L"), scored=out in ("goal", "post_in", "bar_in"), flags=s.opt.get("flags", "").split(",") if "flags" in s.opt else []))
        s.cams = s.opt.get("cam", "behind,net,side").split(",")

    def when(s, i):
        "second of the picture in which the ball is met, in turn i"
        t = next((t for t in s.tok if t.k == "kick"), None)
        if i == 0:
            return s.marks[int(t.v)] - s.t0 if t else min(2.6, s.len * 0.45)
        return s.turns[i] - s.t0 + 1.5

    def frame(s, u):
        i = s.turn(s.t0 + u)
        r = 1.0 if i == 0 else 0.5
        k = (u - s.when(i)) * r
        k = max(-6.5, min(k, 6.0))
        c = s.cams[i % len(s.cams)]
        sg = s.K.sg
        p = ease((u - (s.turns[i] - s.t0 if s.turns else 0)) / 4)
        cam = dict(behind=((31.0 + 1.5 * p, -1.9 * sg, 2.6), (GX, 0.2 * sg, 1.25), 1500, 0), net=((56.6, -2.4 * sg, 1.9), (42.5, 0.3 * sg, 1.35), 1130, 0), side=((45.2, -12.5, 1.9), (47.6, 0, 1.25), 1180, 0), high=((33, -15, 9), (47, 0.3, 0.6), 1500, 0), low=((36.6, 2.5 * sg, 0.55), (GX, 0, 1.3), 1250, 0), face=((45.2, 1.2 * sg, 1.7), (40.5, 0, 1.6), 1500, 2.2), keeper=((47.6, 1.1 * sg, 1.5), (GX, 0, 1.45), 1380, 1.5))[c]
        M = [s.K.man(k)] + ([s.K.keeper(k)] if c != "face" else [])
        if c == "keeper":
            M = M[1:]
        net = s.K.shake(k)
        o = dict(x=[s.no, round(u, 3)])
        return dict(cam=cam, men=M, ball=s.K.ball(k), trail=s.K.trail(k), net=net, hit=s.K.hit if net else None, energy=1.0 if k > s.K.te and s.K.good else 0.55, tm=u, o=o, stage=False, bench=False)

    def sounds(s):
        E = []
        for i in range(max(1, len(s.turns))):
            r = 1.0 if i == 0 else 0.5
            a = s.when(i)
            end = (s.turns[i + 1] - s.t0) if i + 1 < len(s.turns) else s.len
            if a < end:
                E.append((a, "kick", 0.8) if i == 0 else (a, "slow_boom", 0.4))
                b = a + s.K.te / r
                if b < end:
                    E += [(b, "net", 0.6), (b + 0.05, "crowd_roar", 0.8 if i == 0 else 0.3)] if s.K.good else [(b, "post" if s.K.wood else "kick", 0.5), (b + 0.1, "crowd_ooh", 0.7 if i == 0 else 0.3)]
        return E


class Sim(Scene):
    "a passage of a simulated match (longplan/sim.py): sim offside A 3"
    energy, loud = 0.4, 0.6

    def setup(s):
        s.cams = s.opt.get("cam", "wide,high,side").split(",")
        s.rest = [t.v for t in s.tok if t.k is None and t.q is None]
        s.two = s.opt.get("view") == "2d"
        if s.two:
            s.bg, s.key, s.loud = "tac", s.f.ground, 0.0
        ks = s.opt.get("kits", "RED/BLU").split("/")
        s.kits = [s.f.kit(ks[0]), s.f.kit(ks[1]), s.f.kit("GKG"), s.f.kit("GKY")]

    def clock(s):
        d = s.f.passage(*s.rest)
        s.d = d
        s.tr = [Track(s.kits[(0 if i < 11 else 1) + (2 if i % 11 == 0 else 0)], i % 11 + 1, d["t"], d["x"][:, i], d["y"][:, i]) for i in range(22)]
        s.t00 = float(s.opt.get("from", 0))

    def spec(s):
        o = s.stamps()
        return dict(k="tac", bg="tac", title=(s.opt.get("title") or "").replace("_", " ") or None, **o) if s.two else {**o, "by": 190} if "B" in o else o

    def box(s, u):
        b = s.focus(s.t00 + min(max(u, 0), s.len) * float(s.opt.get("rate", 1)))
        w = float(s.opt.get("width", 11))
        return [b[0] - w, b[0] + w, b[1] * 0.7, b[1] * 0.7]

    linex = lambda s, v, t: float(np.interp(t, s.d["t"], s.d["line"]))

    def frame(s, u):
        t = min(s.t00 + u * float(s.opt.get("rate", 1)), s.d["t"][-1] - 0.05)
        b = np.array([np.interp(t, s.d["t"], s.d["b"][:, i]) for i in range(3)])
        M = []
        for a in s.tr:
            q = a.at(t)
            v = float(np.interp(t, a.T, a.v))
            h = near(q["h"], math.atan2(b[1] - q["y"], b[0] - q["x"]), ease(1 - v / 1.2))
            M.append(dict(team=a.team, n=a.n, hair=a.n % 4, cap=False, name="", x=q["x"], y=q["y"], h=h, look=h, pose=q["pose"], emo="focus", prop=None))
        s.B, s.line = [], [("B",)]
        G = []
        if s.two:
            o = dict(x=[s.no, round(u, 3)], g=G, n=[], d=[[m["team"], m["n"], round(m["x"], 2), round(m["y"], 2), 1] for m in M], b=[round(float(v), 2) for v in b])
            return blank(u, o)
        net = hit = None
        for g, q in s.d["goals"]:
            if 0 < t - g < 3:
                w = t - g
                net = math.exp(-2.6 * w) * (0.35 + 0.65 * math.cos(11 * w))
                sg = 1 if q == 0 else -1
                hit = np.array([(GX + 1.6) * sg, 0.4, 0.9])
                b = np.array([(GX + 1.5) * sg, 0.4, 0.2])
        cam = Tac.camera(s, u, t)
        if "line" in s.opt and s.d.get("line") is not None:
            x = round(s.linex("B", t), 2)
            G.append(dict(k="l", p=[[x, -34], [x, 34]], c=s.opt["line"], w=8))
        return dict(cam=cam, men=M, ball=b, trail=None, net=net or 0.0, hit=hit, energy=1.0 if net else 0.4, tm=u, o=dict(x=[s.no, round(u, 3)], g=G), stage=False, bench=False)

    def focus(s, t):
        return np.array([np.interp(t, s.d["t"], s.d["b"][:, i]) for i in range(2)])

    def sounds(s):
        r = float(s.opt.get("rate", 1))
        return [(0.0, "whoosh", 0.16)] + [((t - s.t00) / r, "kick", 0.35) for t in s.d["kicks"] if 0 < (t - s.t00) / r < s.len and not s.two] + [q for g, _ in s.d["goals"] if 0 < (g - s.t00) / r < s.len and not s.two for q in (((g - s.t00) / r, "net", 0.5), ((g - s.t00) / r + 0.03, "crowd_roar", 0.7))]


KINDS = {**{k: Board for k in Board.DEF if k != "tac"}, "clip": Clip, "tac": Tac, "play": Tac, "stand": Stand, "pen": Pen, "sim": Sim}


LONG = None  # the shirts of the film in which everybody has long hair


class Film:
    def __init__(s, no, voice=None, draft=False):
        s.no = int(no)
        s.h, s.lines = read(no)
        s.ground = s.h.get("ground", "1966")
        s.kits, s.scenes, s._reel, s._shoot, s._sim = [], [], {}, {}, {}
        global LONG
        LONG = s.kits if s.h.get("hair") == "long" else None
        for l in s.lines:
            l.update((voice or {}).get(l["id"]) or dict(dur=len(l["text"].split()) / 2.95 + 0.1, words=None))
        s.time()

    def kit(s, n):
        assert n in KITS, f"{s.no}: no shirt {n}"
        if n not in s.kits:
            s.kits.append(n)
        return 7 + s.kits.index(n)

    def reel(s, key):
        if key not in s._reel:
            s._reel[key] = kept(key)
        return s._reel[key]

    def shoot(s, i):
        from . import shootout as S

        if i not in s._shoot:
            s._shoot[i] = S.Film(i)
        return s._shoot[i]

    def sim(s, name):
        import importlib, sys

        sys.path[:0] = [f"{ROOT}/longplan"] if f"{ROOT}/longplan" not in sys.path else []
        return importlib.import_module("sim").grid(name)

    def passage(s, *a):
        import importlib, sys

        sys.path[:0] = [f"{ROOT}/longplan"] if f"{ROOT}/longplan" not in sys.path else []
        return importlib.import_module("sim").passage(*a)

    def time(s):
        t = 0.3
        s.chapters, s.cuts, s.caps = [], [], []
        cur = None
        for l in s.lines:
            t += l["gap"]
            l["start"] = t
            w = l["text"].split()
            W_ = l.get("words")
            at = [t + q[0] for q in W_] if W_ else list(t + np.linspace(0, l["dur"], len(w), endpoint=False))
            l["at"] = at + [t + l["dur"]]
            end = t + l["dur"]
            if l["ch"] is not None:
                s.chapters.append((0.0 if not s.chapters else t, l["ch"]))
            for k, (m, d) in enumerate(l["shots"]):
                a = 0.0 if not s.scenes else l["start"] - 0.14 if m is None else l["at"][l["marks"][m]] - 0.1
                sc = KINDS[d.split(" ")[0]](s, d, l)
                if s.scenes:
                    s.scenes[-1].t1 = a
                sc.t0 = a
                sc.turns = [a]
                s.scenes.append(sc)
                for q, i in l["marks"].items():
                    sc.marks.setdefault(q, l["at"][i])
                cur = sc
            if not l["shots"]:
                cur.turns.append(l["start"] - 0.14)
                for q, i in l["marks"].items():
                    cur.marks[q] = l["at"][i]
            g = 0.5 if l["text"][-1] in "?" else 0.36
            s.caption(l)
            t = end + g + l["hold"]
        s.len = t + 0.9
        s.scenes[-1].t1 = s.len
        s.n = int(round(s.len * FPS))
        for c in s.scenes:
            try:
                c.clock()
                c.sp = c.spec()
            except Exception as x:
                raise RuntimeError(f"film {s.no}, [{c.kind} {c.text[:150]}]: {type(x).__name__} {x}") from x
        for i, (a, n) in enumerate(s.chapters):
            if i:
                c = next(q for q in s.scenes if q.t0 <= a + 0.2 < q.t1)
                c.sp.setdefault("C", []).append([f"{i}  {n.upper()}", round(max(0.1, a - c.t0), 2), round(max(0.1, a - c.t0) + 3.4, 2)])
        s.start = [c.t0 for c in s.scenes]
        s.T0 = np.array(s.start)

    def caption(s, l):
        "the words in pieces of at most two lines of 42 letters"
        w, at = l["text"].split(), l["at"]
        i = 0
        while i < len(w):
            best, n, q = i + 1, 0, i
            while q < len(w) and n + len(w[q]) + 1 <= 84:
                n += len(w[q]) + 1
                q += 1
                if q == len(w) or w[q - 1][-1] in ".?!" or (w[q - 1][-1] in ",;:" and n > 30):
                    best = q
            if best == i + 1 or (best - i < 4 and q - best > 3):
                best = q
            if 0 < len(w) - best < 3 and n < 84:
                best = q
            b = at[best] if best < len(w) else at[-1]
            s.caps.append(dict(a=at[i], b=max(b - 0.02, at[i] + 0.3), w=w[i:best]))
            i = best

    def scene(s, v):
        return s.scenes[max(0, int(np.searchsorted(s.T0, v + 1e-4, "right")) - 1)]

    def frame(s, v):
        c = s.scene(v)
        f = c.frame(v - c.t0)
        return f

    def sounds(s):
        E, T_, G = [], [], []
        for c in s.scenes:
            for q in c.sounds():
                a, n, g = q[:3]
                if n == "whoosh" and c is s.scenes[0]:
                    continue
                E.append((c.t0 + a, n, g, 0.0, None))
            T_ += [c.t0, c.t0 + 0.35, max(c.t0 + 0.36, c.t1 - 0.05)]
            G += [G[-1] if G else 0.53 * c.loud, 0.53 * c.loud, 0.53 * c.loud]
        # music: one bed for a stretch of the film, named by lines "! name gain"
        mus = [(0.0, s.h.get("music", "curious").split())] + [(l["start"] - 0.5 if i else 0.0, l["mus"]) for i, l in enumerate(s.lines) if l["mus"]]
        mus = [m for i, m in enumerate(mus) if i + 1 == len(mus) or mus[i + 1][0] > m[0] + 0.01]
        for i, (a, m) in enumerate(mus):
            b = mus[i + 1][0] if i + 1 < len(mus) else s.len
            if m[0] != "none":
                E.append((a, "beat:" + m[0], 0.6 * (float(m[1]) if len(m) > 1 else 1.0), 0.0, b - a + 0.6))
        i = np.argsort(T_, kind="stable")
        T_, G = np.array(T_)[i], np.array(G)[i]
        return sorted(E), (np.maximum.accumulate(T_ + np.arange(len(T_)) * 1e-4), G)


def kept(key):  # a played match, kept in out/reels when cloudpickle is there (8 seconds each otherwise)
    try:
        import cloudpickle as cp
    except ImportError:
        return reel.Reel(ground(key))
    import hashlib

    h = hashlib.md5(b"".join(open(q, "rb").read() for q in sorted(glob.glob(f"{ROOT}/engine/*.py")) if os.path.basename(q) not in ("explain.py", "tunes.py", "tallsound.py"))).hexdigest()[:8]
    p = f"{ROOT}/out/reels/{key}_{h}.pkl"
    if not os.path.exists(p):
        os.makedirs(os.path.dirname(p), exist_ok=True)
        r = reel.Reel(ground(key))
        open(p + ".new", "wb").write(cp.dumps(r))
        os.replace(p + ".new", p)
        return r
    return cp.loads(open(p, "rb").read())


def ground(key):
    from . import films

    return films.parse(key[1:]) if key[0] == "f" else int(key)


# ---------- files for the renderer
def pieces(f):
    "[(ground, first picture, last picture + 1)]: neighbours on the same ground together, at most 600 pictures"
    P = []
    for c in f.scenes:
        a, b = int(round(c.t0 * FPS)), min(f.n, int(round(c.t1 * FPS)))
        if b <= a:
            continue
        k = P[-1][0] if c.bg and P else c.key  # a board needs no ground of its own
        if c.bg and P and P[-1][2] - P[-1][1] >= 600:
            k = P[-1][0]
        if P and P[-1][0] == k and b - P[-1][1] <= 600:
            P[-1][2] = b
        else:
            for x in range(a, b, 600):
                P.append([k, x, min(b, x + 600)])
    P[-1][2] = f.n
    return P


def world(f, key, out):
    from . import export as x

    os.makedirs(out, exist_ok=True)
    p = f"{out}/world.json"
    if key.startswith("p-"):
        sf = f.shoot(key[2:])
        w, F = x.world(sf.m["year"], sf.setup())
        w["names"] = list(sf.m["hud"])
    else:
        w, F = x.world(ground(key))
    F.tofile(f"{out}/crowd.bin")
    w["kits"] = w["kits"][:7] + [KITS[n] for n in f.kits]
    w.update(specs=[c.sp for c in f.scenes], length=f.len, frames=f.n, chunk=100000, title=f.h["title"])
    if any(c.kind == "map" for c in f.scenes):
        w["land"] = json.load(open(f"{ROOT}/data/land.json"))
    json.dump(w, open(f"{p}.{os.getpid()}", "w"), separators=(",", ":"))
    os.replace(f"{p}.{os.getpid()}", p)


def pack(fr):
    from . import export as x

    fl = [m.pop("_floor", None) for m in fr["men"]]
    if LONG:  # "hair: long" in the head of a script
        for m in fr["men"]:
            if 0 <= m["team"] - 7 < len(LONG) and LONG[m["team"] - 7] not in ("SUIT", "SUB", "SUG", "COAT"):
                m["hair"] = m["hair"] % 4 + 4
    d = x.pack(fr)
    return d


def export(f, out, mine=None, at=None):
    "mine: numbers of the pieces to write; at: only the pictures of these seconds, as pieces 90000 ... -> [(folder, piece)]"
    P = pieces(f)
    done, L = set(), []
    if at is not None:
        G = {}
        for v in at:
            k = next(k for k, a, b in P if a <= int(v * FPS) < b or b == f.n)
            G.setdefault(k, []).append(v)
        for k, V in G.items():
            d = f"{out}/s_{k}"
            world(f, k, d)
            json.dump([pack(f.frame(v)) for v in V], open(f"{d}/f_00000.json", "w"), separators=(",", ":"))
            L.append((d, V))
        return L
    for i in mine if mine is not None else range(len(P)):
        k, a, b = P[i]
        d = f"{out}/w_{k}"
        if k not in done:
            world(f, k, d)
            done.add(k)
        json.dump([pack(f.frame(n / FPS)) for n in range(a, b)], open(f"{d}/f_{i:05d}.json", "w"), separators=(",", ":"))
        L.append((d, i))
    return L
