"""No name of a presenter or of a reading voice, anywhere a viewer can hear or read it.  Owner's rule, for every match, for good.

python3 scripts/namegate.py                  the 23 matches: script, title, thumbnail, description, readable copies, words on screen
python3 scripts/namegate.py 2014 out/2014    the same for one match, and what was made of it: every recording, the subtitles

make.py calls it before the voice is recorded and before a film is put together. A hit stops the work: change the script, never the gate.
Names come from data/voices.json (every voice there) and from the lists below. The idea is that of klib/namegate.py in cotuong-clip.
"""
import glob, json, os, re, sys, unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
# ready-made voices of the tools used in the owner's channels
KOKORO = "Adam Alice Alloy Aoede Bella Daniel Echo Emma Eric Fable Fenrir George Heart Isabella Jessica Kore Lewis Liam Lily Michael Nicole Nova Onyx Puck River Santa Sarah Sky".split()
VIENEU = ["Adam bựa", "Trúc Ly", "Thiện Minh", "Anh Khôi", "Mai Anh", "Hải Đăng", "Minh Quân", "Thùy Dung", "Thiền Tâm Đức", "Ngọc Huyền", "Quang Sơn", "Ngọc Trân", "Minh Đức", "Phạm Tuyên", "Thái Sơn", "Xuân Vĩnh",
          "Thanh Bình", "Ngọc Linh", "Đoan Trang", "Thục Đoan", "Minh Triết", "Mỹ Duyên", "Quỳnh Anh", "Đức Trí", "Kim Thanh", "Quốc Tuấn", "Mạnh Dũng"]
# real people and places of the matches that share a name with a voice
PEOPLE = {"George Reader", "George Raynor", "Michael Ballack", "Eric Garcia", "Santa Ursula", "River Plate",
          # the penalty shoot-outs
          "Eric Dier", "Liam Brady", "Michael Owen", "Michael Umana", "Michael Carrick", "Michael Ballack", "Daniel Timofte", "Daniel Solsona",
          # films/*.txt: coaches, referees and players of the club and Euro films
          "George Graham", "George Best", "Michael Hughes", "George Heslop", "George Burley", "Michael Oliver", "Daniel Siebert"}


# real double surnames of players, one of whose halves is also a voice
SURNAME = re.compile(r"\bCharlie George\b", re.I)  # the player of Arsenal in 1971: only with his first name
DOUBLE = re.compile(r"\bLewis[- ]Skelly\b", re.I)  # with a space: the way the listener writes the same man


def plain(s):
    s = unicodedata.normalize("NFD", str(s).replace("đ", "d").replace("Đ", "D"))
    return "".join(c for c in s if unicodedata.category(c) != "Mn")


def _library():
    p = f"{ROOT}/data/voices.json"
    d = json.load(open(p, encoding="utf8")) if os.path.exists(p) else {}
    L = [v["voice"] for v in d.get("voices", {}).values()] + [q["voice"] for q in d.get("library", [])] + d.get("crowd", [])
    return {v.split("_")[-1].capitalize() for v in L}


ONE = sorted(set(KOKORO) | _library())
TWO = [plain(n) for n in VIENEU]
NAME = re.compile(r"\b(" + "|".join(ONE) + r")\b(\s+[A-Z][\w'-]+)?")
CAPS = re.compile(r"\b(" + "|".join(ONE).upper() + r")\b(\s+[A-Z][\w'-]+)?")
# two words, with or without accents, written together or misheard by one space
PAIR = re.compile(r"\b(" + "|".join(r"[\s-]?".join(map(re.escape, n.split())) for n in TWO) + r")\b", re.I)
CODE = re.compile(r"\b[ab][fm]_[a-z]+\b")


def names(text):
    "the names of voices in a text, real people of the matches excepted"
    t = SURNAME.sub("", DOUBLE.sub("", plain(text)))
    ok = PEOPLE | {p.upper() for p in PEOPLE}
    out = [m.group(0) for R in (NAME, CAPS) for m in R.finditer(t) if m.group(1) + (m.group(2) or "") not in ok]
    return out + PAIR.findall(t) + CODE.findall(t)


def strings(x, where=""):
    "every text in a piece of data that is not internal"
    if isinstance(x, dict):
        for k, v in x.items():
            if k not in ("voice", "voices", "cam", "kind", "id", "source", "sources"):
                yield from strings(v, f"{where}.{k}")
    elif isinstance(x, (list, tuple)):
        for i, v in enumerate(x):
            yield from strings(v, f"{where}[{i}]")
    elif isinstance(x, str):
        yield where, x


def text_hits(year):
    b = f"{ROOT}/matches/{year}"
    d = json.load(open(f"{b}/script.json", encoding="utf8"))
    L = list(strings(d, "script"))
    for f in ("read.txt", "script.md"):
        L += [(f"{f}:{i}", t) for i, t in enumerate(open(f"{b}/{f}", encoding="utf8").read().splitlines(), 1)]
    return [(w, h, t[:90]) for w, t in L for h in [names(t)] if h], len(L)


def screen_hits(r):
    "the words on the picture in the middle and near both ends of every shot"
    out, n = [], 0
    for q in r.cuts:
        for u in (0.1, 0.5, 0.9):
            f = r.frame(q["a"] + (q["b"] - q["a"]) * u)
            for w, t in [*strings(f["o"], "screen"), *[("tag", m["name"]) for m in f["men"] if m.get("name")]]:
                n += 1
                if h := names(t):
                    out.append((f"{q['a']:.1f} s {w}", h, t[:90]))
    return out, n


def made_hits(year, out):
    "recordings and subtitles: every line must have been listened to, in the voice that is chosen now"
    from voice import heat, settings, signature

    d = json.load(open(f"{ROOT}/matches/{year}/script.json", encoding="utf8"))
    cfg = settings(d)
    goals = [e["t"] for e in d.get("events", []) if e["type"] == "goal"]
    p, bad = f"{out}/voice/heard.json", []
    H = json.load(open(p, encoding="utf8")) if os.path.exists(p) else {}
    for l in d["lines"]:
        q = H.get(l["id"], {})
        if not q.get("ok") or not q.get("heard"):
            bad.append((l["id"], ["not listened to"], l["text"][:60]))
        elif q["sig"] != signature(l, cfg["voices"][l["voice"]], heat(l, goals), cfg.get("say", {})):
            bad.append((l["id"], ["an old recording"], l["text"][:60]))
        elif set(names(q["heard"])) - set(names(l["text"])):
            bad.append((l["id"], names(q["heard"]), q["heard"][:90]))
    n = len(d["lines"])
    if os.path.exists(f"{out}/captions.srt"):
        for t in open(f"{out}/captions.srt", encoding="utf8").read().splitlines():
            n += 1
            if names(t):
                bad.append(("captions.srt", names(t), t))
    return bad, n


def gate(year, out=None, r=None):
    bad, n = text_hits(year)
    if r is not None:
        b, k = screen_hits(r)
        bad, n = bad + b, n + k
    if out:
        b, k = made_hits(year, out)
        bad, n = bad + b, n + k
    for w, h, t in bad[:12]:
        print(f"NAME {year} {w}: {h} in {t!r}")
    print(f"names {year}: {'FAIL ' + str(len(bad)) if bad else 'PASS'}, {n} texts" + (", recordings and subtitles too" if out else ""), flush=True)
    return not bad


if __name__ == "__main__":
    sys.path[:0] = [ROOT, HERE]
    from engine import films, reel

    if len(sys.argv) > 1:
        y = films.parse(sys.argv[1])
        sys.exit(not gate(y, sys.argv[2] if len(sys.argv) > 2 else None, reel.Reel(y)))
    ys = sorted(int(os.path.basename(p)) for p in glob.glob(f"{ROOT}/matches/[12]*") if os.path.basename(p).isdigit())
    sys.exit(not all([gate(y) for y in ys]))
