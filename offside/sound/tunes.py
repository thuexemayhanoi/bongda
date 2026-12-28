"""FNH = 28 beds of music for the scenes (they loop), FND = one tune of its own for each of the 50 long films.
A tune is written as steps of a scale: "5 .5" = the fifth step for half a beat, "+" an octave up, "-" an octave down, "r" a rest."""
import numpy as np
from tools import *  # noqa: F403
from engine.sound import drum, put

MODE = dict(maj=(0, 2, 4, 5, 7, 9, 11), min=(0, 2, 3, 5, 7, 8, 10), dor=(0, 2, 3, 5, 7, 9, 10), mix=(0, 2, 4, 5, 7, 9, 10), har=(0, 2, 3, 5, 7, 8, 11), phr=(0, 1, 4, 5, 7, 8, 10), lyd=(0, 2, 4, 6, 7, 9, 11), blu=(0, 3, 5, 6, 7, 10, 11), hex=(0, 2, 4, 6, 8, 10, 12))
KEY = {k: i for i, k in enumerate("C C# D Eb E F F# G Ab A Bb B".split())}
lp = lambda x, hi: band(x, 40, hi)


def reed(f, d, v=1.0):
    return lp(T(f, d, "sq", 0.006, 5.5, 0.03, 0.05), min(9000, f * 7)) * v


def accord(f, d, v=1.0):
    return lp(sum(T(f * k, d, "saw", 0, 6, 0.04, 0.05) for k in (0.994, 1.0, 1.006)) / 3, 5200) * v


def organ(f, d, v=1.0):
    return sum(T(f * k, d, a=0.02, r=0.05) * g for k, g in ((0.5, 0.5), (1, 1), (2, 0.6), (3, 0.3), (4, 0.25), (6, 0.1))) / 2 * v


def pad(f, d, v=1.0):
    return AR(lp(sum(T(f * k, d, "saw", 0.003, 4) for k in (0.996, 1.003, 2.0)) / 3, 1500), min(0.5, d / 3), min(0.6, d / 3)) * v


def there(f, d, v=1.0):
    return T([f * 0.94, f, f, f], d, "sin", 0.014, 6, 0.05, 0.08) * v


def chip(f, d, v=1.0):
    return T(f, d, "sq", 0, 6, 0.002, 0.02, tau=max(0.12, d)) * 0.7 * v


def oohs(f, d, v=1.0):
    return sum(V(f * k, "u", d, 0.05, 1.0, 0, 0.012, 5, min(0.12, d / 3), min(0.15, d / 3)) for k in (0.995, 1.004)) / 2 * v


INS = dict(pluck=lambda f, d, v=1: PK(f, d * 1.4 + 0.1, 0.996, 0.5) * 1.3 * v, uke=lambda f, d, v=1: PK(f, min(0.6, d * 1.2 + 0.15), 0.99, 0.6) * 1.3 * v, pizz=lambda f, d, v=1: PK(f, 0.32, 0.982, 0.25) * 1.6 * v, banjo=lambda f, d, v=1: PK(f, 0.4, 0.992, 1.0) * 1.1 * v, harp=lambda f, d, v=1: PK(f, d + 1.0, 0.998, 0.3) * 1.2 * v,
           brass=lambda f, d, v=1: mus.brass(f, d, 0.9, 2) * 0.8 * v, tuba=lambda f, d, v=1: mus.brass(f, d * 0.8, 0.7, 1, 0.5) * 1.1 * v, strings=lambda f, d, v=1: mus.strings(f, d) * v, bass=lambda f, d, v=1: mus.bass(f, d) * 0.8 * v, glock=lambda f, d, v=1: BL(f * 2, 0.9, 0.25, "bar") * 0.6 * v, marimba=lambda f, d, v=1: BL(f, 0.4, 0.09, "wood") * 0.9 * v,
           glass=lambda f, d, v=1: BL(f, 1.4, 0.4, "glass") * 0.6 * v, bell=lambda f, d, v=1: BL(f, 1.8, 0.6, "bell") * 0.45 * v, reed=reed, acc=accord, organ=organ, pad=pad, there=there, chip=chip, ooh=oohs, whis=lambda f, d, v=1: T([f * 0.97, f, f], d, "sin", 0.008, 5.5, 0.03, 0.06) * 0.8 * v + 0.02 * NZ(d, 1500, 5000), saw=lambda f, d, v=1: lp(T(f, d, "saw", 0.004, 6, 0.005, 0.04), 3800) * 0.8 * v)
KIT = dict(K=lambda: drum(60, 0.32), S=lambda: mus.caixa(1.0) * 0.8, H=lambda: mus.ganza(0.8) * 0.7, C=lambda: mus.clap() * 0.7, T=lambda: mus.tom(0.9), W=lambda: KN(900, 0.1, 0.014) * 0.6, V=lambda: KN(620, 0.1, 0.016) * 0.6, B=lambda: NZ(0.16, 1500, 7000, 0.05, 0.02) * 0.5, U=lambda: mus.surdo(True, 0.9), A=lambda: mus.agogo(True, 0.4), Z=lambda: mus.crash(0.5, 1.6) * 0.6, I=lambda: BL(3100, 0.35, 0.07, "metal") * 0.3, J=lambda: RP(lambda: BL(5200, 0.12, 0.02, "metal"), 2, 0.03, 0.2) * 0.4, Q=lambda: TH(48, 0.5, 1.5, 0.12, 0.3), P=lambda: bubble_() * 0.8)
bubble_ = lambda: T([500, 1050], 0.09, tau=0.03)
hz = mus.hz


def note(step, root, mode):
    "'5+' -> midi number"
    o = step.count("+") - step.count("-")
    acc = step.count("#") - step.count("b")
    n = int(step.strip("+-#b")) - 1
    return root + 12 * (o + n // 7) + MODE[mode][n % 7] + acc


def parse(t):
    a = t.split()
    return [(a[i], float(a[i + 1])) for i in range(0, len(a), 2)]


def shift(m, k):
    "the same shape, k steps higher"
    o = []
    for s, d in m:
        if s != "r":
            v = int(s.strip("+-#b")) - 1 + 7 * (s.count("+") - s.count("-")) + k
            s = str(v % 7 + 1) + ("+" * (v // 7) if v >= 0 else "-" * (-(v // 7)))
        o.append((s, d))
    return o


def cut(m, beats, end):
    "the first beats of a tune, then a long last note"
    o, t = [], 0
    for s, d in m:
        if t + d > beats:
            break
        o.append((s, d))
        t += d
    return o + [(end, 2 * len(range(1)) + (beats + 2 - t - 2))] if t < beats + 2 else o


def play(bpm, key, mode, chords, lead, tune, comp="uke:up", low="bass:two", kit="", oct_=0, beats=4, second=None, bars=8, swing=0.0, wet=0.3, loop=True, air=None):
    q, root = 60 / bpm, 60 + KEY[key]
    root = root - 12 if KEY[key] > 6 else root
    total = bars * beats * q
    o = np.zeros((int((total + 3.5) * SR), 2))
    ch = chords.split()
    sw = lambda b: b + (swing if abs((b * 2) % 2 - 1) < 0.01 else 0)  # the second half of a beat comes late
    tri = lambda c: [note(str(int(c[0]) + k), root - 12, mode) for k in (0, 2, 4)] + ([note(str(int(c[0]) + 6), root - 12, mode)] if "7" in c[1:] else [])
    for b in range(bars):
        c, t0 = ch[b % len(ch)], b * beats
        N = tri(c)
        for part, g, p in ((comp, 0.2, 0.3), (second, 0.16, -0.4)):
            if not part:
                continue
            i, how = part.split(":")
            f = INS[i]
            P = dict(up=[(k + 0.5, 0.4) for k in range(beats)], on=[(k, 0.5) for k in range(beats)], hold=[(0, beats)], eight=[(k / 2, 0.45) for k in range(beats * 2)], waltz=[(k, 0.6) for k in range(1, beats)], arp=[(k / 2, 0.6, k) for k in range(beats * 2)], arp4=[(k / 4, 0.35, k) for k in range(beats * 4)], stab=[(0, 0.35), (1.5, 0.35), (2.5, 0.35)], off=[(1.5, 0.4), (3.5, 0.4)], roll=[(0, 0.4), (0.5, 0.3), (0.75, 0.3), (1.5, 0.4), (2, 0.4), (2.75, 0.3), (3, 0.4), (3.5, 0.3)])[how]
            for h in P:
                if h[0] >= beats:
                    continue
                if len(h) == 3:
                    M_ = N + [N[0] + 12, N[2] + 12, N[1] + 12, N[2]]
                    put(o, f(hz(M_[h[2] % 6] + 12), h[1] * q), (t0 + sw(h[0])) * q, g * 1.25, p)
                else:
                    for j, n in enumerate(N):
                        put(o, f(hz(n + 12), h[1] * q), (t0 + sw(h[0])) * q + (0.012 * j if i in ("uke", "banjo", "harp", "pluck") else 0), g, p)
        if low:
            i, how = low.split(":")
            r, fifth = N[0] - 12, N[2] - 12
            while r < 33:
                r, fifth = r + 12, fifth + 12
            P = dict(two=[(0, r, 0.9), (beats / 2, fifth, 0.9)], one=[(0, r, beats * 0.9)], walk=[(k, (r, N[1] - 12 if N[1] - 12 > 33 else N[1], fifth, r + 12)[k % 4], 0.8) for k in range(beats)], pulse=[(k / 2, r, 0.4) for k in range(beats * 2)], octs=[(k / 2, r + 12 * (k % 2), 0.4) for k in range(beats * 2)], reg=[(0, r, 0.7), (1.5, r, 0.4), (2.5, fifth, 0.7)], drone=[(0, root - 24, beats)], waltz=[(0, r, 0.9)])[how]
            for t, n, d in P:
                if t < beats:
                    put(o, INS[i](hz(n), d * q), (t0 + sw(t)) * q, 0.52, 0)
        for tr in kit.split():
            L, pt = tr.split("=")
            for k, x in enumerate(pt * (1 if len(pt) == beats * 4 else 1)):
                if x != ".":
                    put(o, KIT[L](), (t0 + sw(k * beats / len(pt))) * q, (0.55 if x == "X" else 0.32) * G.uniform(0.9, 1.05), dict(K=0, S=0.1, H=0.4, C=-0.2, T=-0.4, W=0.5, V=-0.5, A=-0.6, I=0.6, J=0.5, B=-0.3).get(L, 0))
    # the tune: A, A with another ending, B (higher), A
    m = parse(tune)
    L_ = sum(d for _, d in m)
    want, seq, k = bars * beats, [], 0
    while sum(d for x in seq for _, d in x) < want - 0.01:
        seq.append([m, m, shift(m, 2), m][k % 4] if L_ * 4 <= want + 0.01 else [m, shift(m, 1)][k % 2])
        k += 1
    t = 0
    for i, x in enumerate(seq):
        for j, (s, d) in enumerate(x):
            if t >= want:
                break
            if i == len(seq) - 1 and j == len(x) - 1:
                s = "1" + ("+" if "+" in s else "")
            if s != "r":
                for nm, g, up, pn in [(v.split("*")[0], 0.42 if v[-1] != "~" else 0.2, 12 * v.count("^"), pp) for v, pp in zip(lead.replace("~", "*~").split("&"), (-0.1, 0.25, -0.35))]:
                    f = hz(note(s, root, mode) + 12 * oct_ + up)
                    put(o, INS[nm.replace("^", "")](f, max(0.08, d * q * 0.95)), sw(t) * q, g, pn)
            t += d
    if air is not None:
        a = air(total + 3.5)
        a = a if a.ndim == 2 else np.stack([a, a], 1)
        n = min(len(a), len(o))
        o[:n] += a[:n]
    o = mus.hall(o, 0.9, wet)
    n = int(total * SR)
    if loop:  # what still rings after the last bar is laid under the first
        r = o[n:].copy()
        o = o[:n]
        o[: len(r)] += r[: len(o)]
    return o


BEDS = {
 1: dict(bpm=112, key="G", mode="maj", chords="1 6 4 5", lead="whis&glock~", tune="5 1 3 .5 5 .5 6 1 5 1 3 1 2 .5 3 .5 1 2", kit="K=X...x...X...x... H=..x...x...x...x. W=....X.......X..x", swing=0.12),
 2: dict(bpm=152, key="D", mode="maj", chords="1 1 4 5 1 6 4 5", lead="reed&glock~", tune="1 .5 2 .5 3 .5 5 .5 6 .5 5 .5 3 1 4 .5 3 .5 2 .5 1 .5 2 2", comp="banjo:eight", low="tuba:two", kit="K=X...X...X...X... S=..x...x...x...xx", swing=0),
 3: dict(bpm=92, key="A", mode="har", chords="1 1 4 5", lead="pizz&reed~", tune="1 .5 r .5 3 .5 r .5 2 .5 r .5 1 .5 7- .5 1 .5 r 1.5 5- 1 r 1", comp="pizz:off", low="pizz:walk", kit="W=..x.....X.x..... I=x.......x......."),
 4: dict(bpm=168, key="E", mode="min", chords="1 1 6 7 1 4 5 5", lead="brass&saw~", tune="1 .5 1 .5 3 .5 1 .5 4 .5 3 .5 1 1 5 .5 4 .5 3 .5 4 .5 1 2", comp="strings:eight", low="bass:octs", kit="K=X..x..X.X..x..X. S=....X.......X.xx H=x.x.x.x.x.x.x.x."),
 5: dict(bpm=126, key="C", mode="phr", chords="1 1 2 1", lead="strings", tune="1 2 2 1 1 1 5- 2 1 2", comp="strings:arp4", low="bass:pulse", kit="Q=X.......X....... W=x.x.x.x.x.x.x.x.", bars=8),
 6: dict(bpm=96, key="F", mode="lyd", chords="1 2 1 2 6 2 4 5", lead="glass&ooh~", tune="5 1 1+ 1 7 .5 5 .5 #4 1 3 1.5 5 .5 2 2".replace("#4", "4"), comp="harp:arp4", low="bass:one", kit="J=x.......x...x...", wet=0.6),
 7: dict(bpm=138, key="D", mode="min", chords="1 6 3 7 1 6 4 5", lead="brass&strings~", tune="5 1.5 1+ .5 7 1 5 1 6 1.5 5 .5 3 2", comp="strings:eight", low="bass:pulse", kit="K=X...X..xX...X.x. T=..x...x...x..xxx Z=X..............."),
 8: dict(bpm=84, key="Bb", mode="blu", chords="1 1 4 1 5 4 1 5", lead="brass", tune="5 1 5b 1 4 1 3 1 1 3 r 1".replace("5b", "4"), comp="pizz:on", low="tuba:two", kit="B=..x...x...x...x. W=............X...", swing=0.16),
 9: dict(bpm=124, key="C", mode="maj", chords="1 4 1 5 6 4 5 1", lead="brass&brass^~", tune="5 .5 5 .5 1+ 1 1+ .5 7 .5 1+ 1 2+ 1 3+ 1 2+ .5 1+ .5 5 1", comp="brass:stab", low="tuba:two", kit="K=X...X...X...X... S=x.xxx.x.x.xxxxxx Z=X..............."),
 10: dict(bpm=78, key="F", mode="maj", chords="1 3 4 5 6 4 2 5", lead="strings&harp~", tune="3 1 5 1 1+ 1.5 7 .5 6 1 5 1 3 2", comp="harp:arp", low="bass:one", wet=0.5),
 11: dict(bpm=66, key="D", mode="min", chords="1 6 4 5", lead="reed", tune="5 1.5 4 .5 3 1 1 1 2 1.5 3 .5 1 2", comp="strings:hold", low="bass:one", second="harp:arp", wet=0.5),
 12: dict(bpm=88, key="Eb", mode="maj", chords="1 6 2 5 3 6 4 5", lead="acc", tune="5 1 3 .5 5 .5 1+ 1 7 1 6 1 5 .5 6 .5 5 2", comp="pluck:arp", low="bass:two", kit="B=..x...x...x...x.", swing=0.14, wet=0.45),
 13: dict(bpm=104, key="F", mode="maj", chords="1 5 1 5 4 1 5 1", lead="tuba", tune="1 .5 r .5 5- .5 r .5 1 .5 3 .5 5 1 4 .5 r .5 2 .5 r .5 7- .5 2 .5 1 1", comp="reed:up", low="tuba:two", kit="W=x..x..x.x..x..x. K=X.......X.......", oct_=-1),
 14: dict(bpm=116, key="Bb", mode="maj", chords="1 1 5 5 5 5 1 1", lead="reed^&brass~", tune="5 .5 5 .25 5 .25 5 .5 3 .5 1+ 1 5 1 6 .5 6 .5 4+ .5 2+ .5 1+ 1 r 1".replace("4+", "1+"), comp="brass:up", low="tuba:two", kit="K=X...X...X...X... S=xxx.xxx.xxx.xxxx Z=X......."),
 15: dict(bpm=72, key="A", mode="dor", chords="1 4 1 4 6 5 1 1", lead="whis", tune="5 2 3 1 1 1 2 1.5 3 .5 1 2", comp="pluck:arp", low="bass:one", kit="B=....x.......x...", wet=0.6),
 16: dict(bpm=90, key="G", mode="lyd", chords="1 2 1 2 4 5 1 1", lead="reed&glock~", tune="1 .5 3 .5 5 1 6 .5 5 .5 3 1 2 .5 3 .5 5 1 1 2", comp="harp:arp", low="bass:one", wet=0.5, air=lambda d: 0.05 * mono(SC(lambda: T([3200, 4100], 0.12, "sin", 0.03, 28), d, 16))),
 17: dict(bpm=70, key="E", mode="lyd", chords="1 1 2 2", lead="there", tune="5 2 1+ 2 7 1.5 5 .5 4 2", comp="pad:hold", low="bass:drone", second="glass:arp", wet=0.8),
 18: dict(bpm=80, key="Ab", mode="maj", chords="1 6 4 5", lead="glass&ooh~", tune="3 1.5 5 .5 1+ 1 7 1 6 1.5 5 .5 3 2", comp="harp:arp", low="bass:one", kit="P=x..x....x.x.....", wet=0.8),
 19: dict(bpm=108, key="D", mode="dor", chords="1 7 1 5 3 7 4 1", lead="reed&pluck~", tune="1 1 5 .5 4 .5 3 .5 4 .5 5 1 4 .5 3 .5 2 .5 3 .5 1 2", comp="pluck:on", low="bass:drone", kit="U=X.....X.X....... J=..x...x...x...x."),
 20: dict(bpm=98, key="E", mode="phr", chords="1 1 2 1 4 2 1 1", lead="reed", tune="1 .5 2 .5 3 1 2 .5 1 .5 7- 1 1 .5 2 .5 3 .5 4 .5 2 2", comp="pluck:off", low="pluck:reg", kit="U=X..x..x.X..x.... J=x.x.x.x.x.x.x.x."),
 21: dict(bpm=110, key="C", mode="maj", chords="1 4 5 1 6 4 5 5", lead="marimba&glock~", tune="5 .5 6 .5 5 .5 3 1 1 .5 3 .5 5 .5 4 .5 2 .5 4 1 3 .5 2 .5 1 .5", comp="uke:roll", low="bass:reg", kit="K=X..x..x.X..x..x. A=..x...x...x.x... H=x.x.x.x.x.x.x.x."),
 22: dict(bpm=130, key="A", mode="min", chords="1 1 7 7 6 6 5 5", lead="chip", tune="1 .5 1+ .5 5 .5 1+ .5 3+ .5 1+ .5 7 .5 5 .5 1 .5 1+ .5 6 .5 1+ .5 7 2", comp="saw:off", low="saw:octs", kit="K=X...X...X...X... H=..X...X...X...X. S=....x.......x..."),
 23: dict(bpm=94, key="D", mode="har", chords="1 5 1 5 4 1 5 1", lead="organ&there~", tune="1 1 7- .5 1 .5 2 .5 1 .5 5- 1 6- 1 7- .5 1 .5 3 1 1 1", comp="pizz:up", low="tuba:two", kit="W=..x...x...x..xx. I=X..............."),
 24: dict(bpm=84, key="C", mode="min", chords="1 5 1 4 5 1 5 1", lead="brass&strings~", tune="1 1.5 1 .5 5 1 4 1 3 1.5 2 .5 1 2", comp="strings:on", low="tuba:two", kit="U=X...x...X...x... S=......xx......xx", oct_=-1),
 25: dict(bpm=120, key="F", mode="maj", chords="1 5 6 4", lead="glock&reed~", tune="1 .5 1 .5 5 .5 5 .5 6 .5 5 .5 3 1 4 .5 3 .5 2 .5 2 .5 1 2", comp="pizz:up", low="bass:two", kit="W=x.x.x.x.x.x.x.xx C=....x.......x..."),
 26: dict(bpm=128, key="G", mode="mix", chords="1 7 4 1", lead="acc&reed~", tune="5 .5 5 .5 6 .5 5 .5 3 .5 2 .5 1 1 2 .5 3 .5 4 .5 3 .5 1 2", comp="banjo:up", low="bass:walk", kit="K=X...x.x.X...x... J=x.x.x.x.x.x.x.x. C=....x.......x.x."),
 27: dict(bpm=140, key="E", mode="phr", chords="1 1 1 2", lead="saw", tune="1 1 1 1 1 1 2 1 1 1 1 1 3 1 2 1", comp="strings:arp4", low="bass:pulse", kit="W=X...X...X...X... Q=X.......X......."),
 28: dict(bpm=126, key="D", mode="maj", chords="1 4 1 5 6 4 5 1", lead="brass&glock~&whis~", tune="1 .5 3 .5 5 1 5 .5 6 .5 5 1 4 .5 6 .5 1+ 1 5 2", comp="uke:roll", low="tuba:two", kit="K=X..x..X.X..x..X. S=....X.......X.xx H=x.x.x.x.x.x.x.x. Z=X...............", swing=0.0),
}
# the fifty films: tune, sound of the lead and colour come from the story of each film
FILMS = {
 1: dict(bpm=118, key="G", mode="maj", chords="1 5 6 4", lead="whis&uke~", tune="1 .5 2 .5 3 1 5 .5 3 .5 2 1 1 .5 2 .5 5- 1 1 2", comp="uke:up", kit="K=X...x...X...x..."),
 2: dict(bpm=134, key="F", mode="maj", chords="1 1 5 5 4 4 5 1", lead="reed&tuba~", tune="3 .25 3 .25 3 .5 5 .5 3 .5 1 1 2 1 4 .25 4 .25 4 .5 6 .5 4 .5 2 2", comp="banjo:up", low="tuba:two", kit="W=x.xxx.x.x.xxx.x."),
 3: dict(bpm=76, key="A", mode="min", chords="1 4 6 5", lead="acc", tune="1 1 3 .5 2 .5 1 1 5- 1 6- 1 1 .5 7- .5 5- 2", comp="pluck:arp", low="bass:one", wet=0.5),
 4: dict(bpm=90, key="D", mode="dor", chords="1 4 1 5", lead="pizz&whis~", tune="1 .5 r .5 5 .5 r .5 4 .5 3 .5 1 1 2 .5 r .5 4 .5 3 .5 1 2", comp="pizz:off", low="bass:two", kit="B=x.x.x.x.x.x.x.x."),
 5: dict(bpm=122, key="Bb", mode="lyd", chords="1 2 1 2", lead="ooh&glock~", tune="5 .5 5 .5 3 .5 5 .5 7 1 6 1 4 .5 4 .5 2 .5 4 .5 5 2", comp="pizz:up", kit="K=X.......X....... W=....x..x....x..x"),
 6: dict(bpm=120, key="C", mode="maj", chords="1 4 5 1", lead="acc&glock~", tune="1 1 3 1 5 1 1+ 1 6 1 4 1 5 1 3 1 2 1 1 2", comp="acc:waltz", low="tuba:waltz", beats=3, kit="K=X..... W=..x.x."),
 7: dict(bpm=82, key="E", mode="min", chords="1 6 3 7", lead="there&harp~", tune="5 1 5+ 1.5 4+ .5 3+ 1 1+ 1.5 7 .5 5 2", comp="harp:arp", low="bass:one", wet=0.7),
 8: dict(bpm=104, key="C", mode="mix", chords="1 7 4 1", lead="pluck&whis~", tune="5- .5 1 .5 1 .5 2 .5 3 1 2 .5 1 .5 7-b .5 1 .5 2 .5 7-b .5 1 2".replace("7-b", "7-"), comp="banjo:roll", kit="K=X..x..x.X..x..x."),
 9: dict(bpm=96, key="G", mode="maj", chords="1 3 4 5", lead="harp&strings~", tune="3 1 2 .5 1 .5 5- 1 1 1 4 1 3 .5 2 .5 3 2", comp="pluck:arp", low="bass:one", wet=0.45),
 10: dict(bpm=132, key="D", mode="maj", chords="1 5 1 5", lead="strings^&pizz~", tune="5 .5 1+ .5 7 .5 1+ .5 2+ .5 1+ .5 5 1 6 .5 5 .5 4 .5 3 .5 2 2", comp="pizz:waltz", low="bass:two", kit="I=x...x...x...x..."),
 11: dict(bpm=100, key="F", mode="har", chords="1 5 1 4 5 5 1 1", lead="organ&bell~", tune="1 .5 3 .5 2 .5 7- .5 1 1 5- 1 6- .5 1 .5 7- .5 2 .5 1 2", comp="pizz:up", low="tuba:two", kit="W=x..x..x.x..x..x."),
 12: dict(bpm=112, key="D", mode="dor", chords="1 7 1 7", lead="brass&reed~", tune="1 1 5 1 4 .5 5 .5 7 1 6 .5 5 .5 4 .5 3 .5 1 2", comp="strings:on", low="tuba:two", kit="U=X...x.x.X...x..."),
 13: dict(bpm=68, key="B", mode="lyd", chords="1 1 2 2", lead="there&glass~", tune="1 1.5 5 .5 4 2 3 1.5 7 .5 6 2", comp="pad:hold", low="bass:drone", wet=0.9),
 14: dict(bpm=74, key="C", mode="min", chords="1 1 6 5", lead="tuba&brass~", tune="1 1 r .5 1 .5 3 1 1 1 5- 1 r .5 5- .5 1 2", comp="strings:on", low="tuba:one", kit="Q=X.......X.......", oct_=-1),
 15: dict(bpm=86, key="Ab", mode="lyd", chords="1 2 6 2", lead="glass&reed~", tune="5 .5 3 .5 5 .5 7 .5 6 2 4 .5 2 .5 4 .5 6 .5 5 2", comp="harp:arp4", low="bass:one", kit="P=x...x.....x.x...", wet=0.8),
 16: dict(bpm=128, key="E", mode="hex", chords="1 2 3 2", lead="glock&bell~", tune="1 .5 3 .5 5 .5 6 .5 5 .5 3 .5 2 1 2 .5 4 .5 6 .5 4 .5 3 2", comp="pizz:eight", low="bass:two", kit="J=x.xx..x.x.xx..x."),
 17: dict(bpm=92, key="D", mode="phr", chords="1 2 1 1", lead="reed&pluck~", tune="1 .75 2 .25 3 .5 2 .5 1 1 5 1 4 .75 3 .25 2 .5 3 .5 1 2", comp="pluck:off", low="pluck:reg", kit="U=X..x..x.X.x....."),
 18: dict(bpm=126, key="C", mode="min", chords="1 1 6 7", lead="chip&saw~", tune="1 .25 1 .25 1 .5 5 .5 3 .5 1 .5 r .5 7- 1 6- .25 6- .25 6- .5 3 .5 1 .5 7- 2", comp="chip:off", low="saw:octs", kit="K=X...X...X...X... H=..X...X...X...X."),
 19: dict(bpm=94, key="A", mode="maj", chords="1 5 4 5", lead="harp&whis~", tune="1+ 1 7 .5 5 .5 3 1 5 1 6 1 5 .5 4 .5 2 2", comp="harp:arp", low="bass:one", second="pad:hold", wet=0.7),
 20: dict(bpm=140, key="G", mode="maj", chords="1 5 1 4 1 5 1 1", lead="glock&pizz~", tune="5 .25 6 .25 5 .5 3 .5 1 .5 3 .25 4 .25 3 .5 2 1 4 .25 5 .25 4 .5 2 .5 7- .5 1 2", comp="pizz:up", low="pizz:two", kit="W=x.x.xxx.x.x.xxx.", oct_=1),
 21: dict(bpm=136, key="D", mode="mix", chords="1 7 4 1", lead="reed&whis~", tune="1 .5 5 .5 1 .5 6 .5 1 .5 7 .5 5 1 4 .5 3 .5 2 .5 3 .5 1 2", comp="uke:eight", kit="K=X.x...x.X.x...x."),
 22: dict(bpm=88, key="C", mode="maj", chords="1 6 4 5", lead="ooh&strings~", tune="1 1 2 .5 3 .5 5 1 3 1 6 1 5 .5 3 .5 2 2", comp="pluck:arp", low="bass:one", kit="U=X.......x.......", wet=0.6),
 23: dict(bpm=148, key="E", mode="maj", chords="1 4 5 4", lead="chip&glock~", tune="5 .25 1+ .25 3+ .5 1+ .5 5 .5 6 .5 1+ .5 5 1 4 .25 6 .25 1+ .5 6 .5 4 .5 5 2", comp="chip:up", low="chip:octs", kit="K=X...X...X...X... S=....x.......x..."),
 24: dict(bpm=106, key="Bb", mode="maj", chords="1 5 1 5", lead="brass&brass^~", tune="1 .75 1 .25 1 .5 3 .5 5 1 3 1 4 .75 4 .25 4 .5 2 .5 1 2", comp="brass:stab", low="tuba:two", kit="S=X.xxX.x.X.xxX.x. U=X.......X......."),
 25: dict(bpm=100, key="A", mode="min", chords="1 7 6 5", lead="saw&pizz~", tune="1 .5 r .5 1 .5 2 .5 3 1 r 1 2 .5 r .5 2 .5 1 .5 7- 2", comp="pizz:off", low="bass:pulse", kit="H=x.x.x.x.x.x.x.x. K=X.......X......."),
 26: dict(bpm=114, key="F", mode="lyd", chords="1 2 4 5", lead="whis&strings~", tune="3 .5 4 .5 5 .5 1+ .5 7 1 5 1 6 .5 4 .5 2 .5 4 .5 3 2", comp="harp:arp", kit="B=x.x.x.x.x.x.x.xx K=X.......X......."),
 27: dict(bpm=102, key="G", mode="maj", chords="1 1 4 4 5 5 1 1", lead="tuba&glock~", tune="1 .5 1 .5 2 .5 3 .5 4 .5 5 .5 6 .5 7 .5 1+ 1 5 1 1 2", comp="uke:up", low="bass:two", kit="K=X...X...X...X...", oct_=0),
 28: dict(bpm=124, key="C", mode="dor", chords="1 4 1 4", lead="saw&reed~", tune="5 .5 5 .5 r .5 5 .5 7 .5 5 .5 4 1 3 .5 3 .5 r .5 3 .5 4 2", comp="strings:stab", low="bass:walk", kit="K=X..x..X.X..x..X. C=....X.......X..."),
 29: dict(bpm=64, key="F", mode="maj", chords="1 3 6 4", lead="strings&harp~", tune="5- 1 1 1 3 1.5 2 .5 1 1 6- 1 5- 2", comp="harp:arp", low="bass:one", wet=0.6),
 30: dict(bpm=122, key="F#", mode="hex", chords="1 3 2 1", lead="there&chip~", tune="1 .5 4 .5 2 .5 5 .5 3 .5 6 .5 4 1 5 .5 3 .5 4 .5 2 .5 1 2", comp="pizz:eight", low="bass:reg", kit="W=x..x.x..x..x.x.."),
 31: dict(bpm=98, key="Eb", mode="maj", chords="1 5 1 5", lead="brass&tuba~", tune="1 .5 3 .5 5 .5 r .5 5 .5 r .5 4 1 2 .5 4 .5 6 .5 r .5 1 2", comp="pizz:up", low="tuba:two", kit="W=x.......x..x....", swing=0.15),
 32: dict(bpm=110, key="D", mode="maj", chords="5 4 5 1", lead="reed&brass~", tune="1+ .5 7 .5 6 .5 5 .5 4 .5 3 .5 2 1 3 .5 4 .5 5 .5 6 .5 1 2", comp="banjo:up", low="tuba:two", kit="S=x.x.xx..x.x.xx.."),
 33: dict(bpm=84, key="G", mode="dor", chords="1 4 7 1", lead="pluck&whis~", tune="1 1 5 .5 4 .5 3 .5 1 .5 2 1 4 1 3 .5 2 .5 7- .5 2 .5 1 1", comp="pluck:roll", low="bass:two", wet=0.45),
 34: dict(bpm=96, key="E", mode="blu", chords="1 1 4 1", lead="brass&banjo~", tune="1 .5 2 .5 3 .5 4 .5 3 .5 2 .5 1 1 6- .5 1 .5 2 .5 1 .5 6- 2", comp="banjo:up", low="bass:walk", kit="C=....X.......X... K=X.......X.x.....", swing=0.16),
 35: dict(bpm=142, key="A", mode="dor", chords="1 1 4 4", lead="brass&pizz~", tune="1 .5 r .5 3 .5 4 .5 r .5 5 .5 4 .5 3 .5 1 .5 r .5 7- .5 1 .5 r .5 3 .5 1 1", comp="brass:stab", low="bass:walk", kit="H=x..xx..xx..xx..x K=X.....x.X.....x."),
 36: dict(bpm=80, key="C", mode="har", chords="1 1 5 1", lead="pizz&strings~", tune="1 .5 r 1 7- .5 r 1 1 1 2 .5 r 1 1 .5 r .5 5- 2", comp="pizz:off", low="pizz:one", kit="W=x.......x......."),
 37: dict(bpm=78, key="G", mode="min", chords="1 4 5 1", lead="acc&tuba~", tune="5 1 4 .5 3 .5 2 1 3 1 4 1 3 .5 2 .5 1 2", comp="acc:up", low="tuba:two", kit="B=..x...x...x...x."),
 38: dict(bpm=126, key="C", mode="maj", chords="1 6 2 5", lead="acc&whis~", tune="3 .5 5 .5 5 .5 3 .5 1+ 1 5 1 4 .5 6 .5 6 .5 4 .5 5 2", comp="uke:up", low="tuba:two", kit="K=X...X...X...X... J=..x...x...x...x."),
 39: dict(bpm=116, key="Bb", mode="maj", chords="1 5 6 4", lead="strings&reed~", tune="5- .5 1 .5 5- .5 1 .5 3 1 1 1 5- .5 2 .5 5- .5 2 .5 4 1 2 1", comp="pluck:eight", low="bass:two", kit="W=x.x.x.x.x.x.x.x."),
 40: dict(bpm=92, key="Eb", mode="maj", chords="1 4 5 1", lead="harp&tuba~", tune="5 1 6 .5 5 .5 3 1 1 1 2 .5 3 .5 4 .5 2 .5 1 2", comp="pluck:arp", low="tuba:two", kit="B=x...x...x...x..."),
 41: dict(bpm=104, key="D", mode="mix", chords="1 7 1 4", lead="reed&harp~", tune="1 1 1 .5 2 .5 3 .5 2 .5 1 1 7- .5 1 .5 2 1 5 1 4 1", comp="pluck:on", low="bass:drone", kit="U=X..x..x.X..x..x."),
 42: dict(bpm=130, key="F", mode="maj", chords="1 2 5 1", lead="brass&glock~", tune="5 .5 5 .5 5 .5 6 .5 5 .5 3 .5 1 1 2 .5 2 .5 2 .5 3 .5 2 .5 7- .5 5- 1", comp="uke:roll", low="bass:walk", kit="K=X...X...X...X... C=....x.......x..."),
 43: dict(bpm=106, key="C", mode="mix", chords="1 7 1 7", lead="marimba&reed~", tune="1 .5 3 .5 5 .5 3 1 5 .5 6 .5 5 .5 7 .5 6 .5 5 .5 3 1 5 .5 1 1", comp="uke:roll", low="bass:reg", kit="U=X..x..x.X..x..x. A=..x..x....x..x.."),
 44: dict(bpm=120, key="G", mode="lyd", chords="1 2 1 5", lead="glock&pizz~", tune="1 .5 3 .5 2 .5 4 .5 3 .5 5 .5 1+ 1 7 .5 5 .5 6 .5 4 .5 5 2", comp="pizz:eight", low="bass:two", kit="W=x.x.x.xxx.x.x.xx"),
 45: dict(bpm=108, key="A", mode="maj", chords="1 4 1 5", lead="brass&acc~", tune="1 .5 1 .5 4 1 3 .5 4 .5 5 1 6 .5 6 .5 5 .5 3 .5 2 2", comp="acc:up", low="tuba:two", kit="S=xx.xxx.xxx.xxx.x K=X...X...X...X..."),
 46: dict(bpm=138, key="E", mode="maj", chords="1 5 4 5", lead="whis&banjo~", tune="3 .5 3 .5 5 .5 r .5 5 .5 r .5 6 1 4 .5 4 .5 6 .5 r .5 5 2", comp="banjo:roll", low="bass:walk", kit="C=x.x...x.x.x...x. K=X...X...X...X..."),
 47: dict(bpm=112, key="C", mode="maj", chords="1 6 4 5 1", lead="reed&strings~", tune="1 .5 2 .5 3 .5 4 .5 5 1 5- 1 6- .5 7- .5 1 .5 2 .5 3 2", comp="uke:up", low="bass:walk", kit="K=X...x...X...x... W=..x..x....x..x..", bars=10),
 48: dict(bpm=112, key="D", mode="min", chords="1 5 1 5", lead="brass&whis~", tune="1 .75 2 .25 3 .5 1 .5 5 1 5 1 1+ .75 7 .25 6 .5 5 .5 4 2", comp="brass:up", low="tuba:two", kit="S=X.x.X.xxX.x.X.xx"),
 49: dict(bpm=70, key="B", mode="maj", chords="1 5 6 4", lead="glass&strings~", tune="5 1.5 3 .5 6 2 5 1.5 1 .5 2 2", comp="harp:arp", low="bass:one", wet=0.8),
 50: dict(bpm=90, key="D", mode="lyd", chords="1 2 6 4", lead="bell&whis~", tune="1 .5 5 .5 1+ 1 7 .5 6 .5 5 1 4 .5 5 .5 6 1 3 2", comp="harp:arp", low="bass:one", second="strings:hold", wet=0.7),
}
FNH = {n: (lambda k=k: play(**{**dict(bars=16 if k["bpm"] > 100 else 8), **k})) for n, k in BEDS.items()}
FND = {n: (lambda k=k: play(**{**dict(bars=8), **k})) for n, k in FILMS.items()}
