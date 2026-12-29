"""Measured checks that must pass before any video is made.  python3 qa/check.py [--fast] [--speech]"""
import collections, glob, json, os, re, sys
import numpy as np

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path[:0] = [ROOT, os.path.join(ROOT, "scripts"), os.path.join(ROOT, "qa")]
from engine import stickball as e
import check_script

FIN = json.load(open(f"{ROOT}/data/finals.json", encoding="utf8"))
bad = []


def ok(name, cond, note=""):
    print(("PASS " if cond else "FAIL ") + name + (f"  {note}" if note else ""))
    if not cond:
        bad.append(name)


# match facts
ok("23 finals, 1930 to 2026", len(FIN) == 23 and FIN[0]["year"] == 1930 and FIN[-1]["year"] == 2026)
for f in FIN:
    got = [sum(g["team"] == f[s] for g in f["goals"]) for s in ("winner", "runner_up")]
    if got != f["score"]:
        ok(f"{f['year']} goals add up", False, f"{got} vs {f['score']}")
ok("goals add up to every score", not bad, f"{sum(len(f['goals']) for f in FIN)} goals")
ok("winner leads, or won on penalties", all(f["score"][0] > f["score"][1] or f.get("penalties", [0, 0])[0] > f.get("penalties", [0, 0])[1] for f in FIN))
ok("goals after 90 only with extra time", all(f["extra_time"] or max([g["minute"] for g in f["goals"]] or [0]) <= 90 for f in FIN))

# kits: the two teams, keepers and referee must be told apart (shirt, shorts and pattern together)
low = []
for f in FIN:
    a, b = e.set_match(f)
    if [a, b] != sorted((f["winner"], f["runner_up"])) or list(e.NAMES) != [a.upper(), b.upper()]:
        ok(f"{f['year']} country names", False, str(e.NAMES))
    mix = lambda k: tuple((a + b) / 2 for a, b in zip(k["sh"], k["sh2"])) if k["pat"] != "solid" else k["sh"]
    T = e.TEAM
    d = e.dist(mix(T["A"]), mix(T["B"])) + 0.5 * e.dist(T["A"]["so"], T["B"]["so"])
    g = min(e.dist(T[k]["sh"], T[t]["sh"]) for k in ("KA", "KB") for t in "AB")
    if d < 0.7:
        low.append((f["year"], round(d, 2)))
    if g < 0.6:
        ok(f"{f['year']} keeper stands out", False, round(g, 2))
ok("both teams told apart", not low, f"weak: {low}" if low else "")
ok("keepers stand out from outfield players", not any("keeper" in b for b in bad))
n = sum(f["kit_status"] == "sourced" for f in FIN)
ok("country names on the scoreboard, in alphabetical order", not any("country names" in b for b in bad))
ok("every kit is sourced for that match or the country's traditional kit", all(f["kit_status"] in ("sourced", "traditional") for f in FIN), f"{n} sourced, {23 - n} traditional")

# stadiums: facts with a source, a drawing of its own, lines in the script
from engine import stadium

ST = json.load(open(f"{ROOT}/data/stadiums.json", encoding="utf8"))
weak = [f["year"] for f in FIN if not (q := ST.get(str(f["year"]))) or not q["source"].startswith("https://") or not q["opened"] or len(q["say"]) < 2 or f["year"] not in stadium.Y or e.STADIUM is None]
ok("23 stadiums with a source, a drawing and lines", not weak and len(ST) == sum(isinstance(k, int) for k in stadium.Y) == 23, str(weak) if weak else "")

# scripts never say who the commentator is
ok("scripts carry no commentator name", not sum(check_script.check(p) for p in glob.glob(f"{ROOT}/demo/*script.json") + glob.glob(f"{ROOT}/matches/*/script.json")))
trap = ["Commentator: Goal!", "MC: welcome!", "Hello, I'm John and this is the final.", "Peter Smith: What a goal!", "My name is Alex.", "Thank you, David. Back to you.", "George: Goal!", "Goal! Michael, what a strike.", "Voice 1: He scores.", "**1** He scores.", "[excited] He scores!", "He scores! (pause)", "This is a Kokoro voice.", "bm_george He scores.", "Hải Đăng: He scores.", "What a goal, says Hai Dang.", "Fenrir calls it a goal."]
fine = ["Goal! Pele rises and heads it in!", "Maradona finds Burruchaga: he is through!", "Eighty-eight minutes gone.", "This is the final everyone waited for.", "The referee is George Reader, from England.", "They call this place the Colossus of Santa Ursula."]
ok("the checker catches names and passes players", all(check_script.problems(x) for x in trap) and not any(check_script.problems(x) for x in fine), str([x for x in trap if not check_script.problems(x)] + [x for x in fine if check_script.problems(x)]))

# what the ear of scripts/voice.py calls an extra word
from voice import extra

heard = [("Straight at Pagliuca.", "George. Straight at Pagliuca.", 1), ("Straight at Pagliuca.", "Straight at Pagliuca. I'm Michael.", 1), ("Fair weather today.", "Hello everyone. Fair weather today.", 1), ("In goal, number one, Romero.", "In goal, number one, Romero. Back to you, David.", 1),
    ("Straight at Pagliuca.", "Straight at Pally Luca.", 0), ("The attendance is seventy-four thousand, seven hundred and thirty-eight.", "The attendance is 74,738.", 0), ("Gotze! Left foot!", "Gerte, left foot.", 0), ("The referee is George Reader.", "The referee is George Reader.", 0)]
ok("listening back: added words are caught, misheard names and figures are not", all(bool(extra(a, b)) == bool(w) for a, b, w in heard), str([b for a, b, w in heard if bool(extra(a, b)) != bool(w)]))

# scripts agree with the match data
LU = json.load(open(f"{ROOT}/data/lineups.json"))
weak = []
for f in FIN:
    p = f"{ROOT}/matches/{f['year']}/script.json"
    if not os.path.exists(p):
        continue
    d = json.load(open(p, encoding="utf8")); L = d["lines"]; g = [x for x in d["events"] if x["type"] == "goal"]; y = f["year"]
    sc = {c: sum(x["team"] == c for x in g) for c in f["codes"]}
    if [sc[c] for c in f["codes"]] != f["score"] or d["result_after_match"]["score"] != sc: weak.append((y, "score"))
    if sorted(int(x["minute"].split("+")[0]) for x in g) != sorted(x["minute"] for x in f["goals"]): weak.append((y, "goal minutes"))
    if any(x["t"] - x["clock_t"] > 8 for x in g): weak.append((y, "goal late"))
    if not 15 * 60 <= d["length_s"] <= 30 * 60: weak.append((y, "length"))
    if any(b["start"] < a["end"] for a, b in zip(L, L[1:])): weak.append((y, "lines overlap"))
    text = " ".join(l["text"] for l in L)
    for t in LU[str(y)]:
        for q in t["starters"] + t["subs"]:
            if q["name"] not in text: weak.append((y, "never named", q["name"]))
        who = t["coach"].split(" (")[0].split(" / ")[0]
        if (who.split()[-1] if who == "George Raynor" else who) not in text: weak.append((y, "coach"))  # George is a reading voice: the script says Raynor, the card shows the full name
    if d["info"]["referee"].split(" (")[0] not in text: weak.append((y, "referee"))
ok("scripts match the scores, minutes, players, coaches and referees; 15 to 30 minutes long", not weak, str(weak) if weak else "")

# the lines themselves
ACTION = re.compile(r"\b(shots?|shoots?|saves?|saved|corner kick|fouls?|fouled|yellow|red card|booked|penalty|offside|scores?|scored)\b", re.I)
SAID = re.compile(r"\b(he|she|they) (says?|said|tells?|told|shouts?|shouted)\b", re.I)
EARLY = re.compile(r"first mistake|first goal|break the deadlock|still goalless", re.I)
weak, use, total = [], collections.defaultdict(set), collections.Counter()
for f in FIN:
    y = f["year"]; d = json.load(open(f"{ROOT}/matches/{y}/script.json", encoding="utf8")); L = d["lines"]
    first = min(x["t"] for x in d["events"] if x["type"] in ("goal", "shoot-out kick")) if f["goals"] else 1e9
    kick, seen = d["periods"][0]["start"], collections.Counter(l["text"] for l in L)
    text = " ".join(l["text"] for l in L)
    if not all(s in text for s in ST[str(y)]["say"]): weak.append((y, "stadium line missing"))
    for t, k in seen.items():
        if k > 1 and len(t.split()) > 5: weak.append((y, "said twice", t))
        use[t].add(y)
    for l in L:
        total[l["basis"]] += 1
        if l["basis"] == "simulated" and ACTION.search(l["text"]): weak.append((y, "action in a simulated line", l["text"]))
        if l["basis"] != "sourced" and SAID.search(l["text"]): weak.append((y, "invented words", l["text"]))
        if l["basis"] != "sourced" and l["start"] > first and EARLY.search(l["text"]): weak.append((y, "too late for this line", l["text"]))
ok("lines fit the moment, nothing invented, stadium lines spoken", not weak, str(weak[:8]) if weak else "")
top = max(use.items(), key=lambda q: len(q[1]))
ok("no line is shared by more than 7 videos", len(top[1]) <= 7, f"most: {len(top[1])} x {top[0]!r}")
share = total["simulated"] / sum(total.values())
ok("simulated passing stays under 45% of the lines", share < 0.45, f"{share:.0%} of {sum(total.values())}")

# skills: the motion is measured, the catalogue and the scripts agree with it
from multiprocessing import get_context

from engine import laws, skills

F = {n: m.faults() for n, m in skills.MOVES.items()}
weak = [(n, k, round(v[k], 3)) for n, v in F.items() for k, top in dict(short=0.05, slide=0.02, gap=0.06).items() if v[k] > top] + [(n, "in the grass", round(v["low"], 3)) for n, v in F.items() if v["low"] < -0.035]
ok(f"{len(F)} skills move cleanly: feet reach the ground, standing feet do not slide, the ball is where the body plays it", not weak, str(weak) if weak else f"worst slide {max(v['slide'] for v in F.values()) * 100:.1f} cm, worst ball gap {max(v['gap'] for v in F.values()) * 100:.1f} cm")


def run_in(n):
    end = max(6.5, 1.6 + skills.MOVES[n].len + 3.0)  # somebody who lies on the ground needs his time first
    return n, skills.Actor(0, 9, [(0, 0, 0), (1.6, 7, 0), (end, 20, 3)], [(1.6, n)]).faults()


with get_context("fork").Pool(min(4, os.cpu_count())) as pool:
    J = dict(pool.map(run_in, list(F)))
weak = [(n, {k: round(x) for k, x in v.items()}) for n, v in J.items() if v["speed"] > 10 or v["jump"] > 30]
A = skills.Actor(0, 9, [(0, 0, 0), (1.5, 8, 0), (4.6, 18, 2), (7.6, 30, 4)], [(1.5, "first_touch"), (4.2, "step_over"), (6.9, "shot_power")]).faults()
far = skills.Actor(0, 9, [(0, 0, 0), (1.5, 8, 0), (3, 26, 0)], [(1.4, "first_touch")]).faults()
ok("a player runs into and out of every skill without a jump, and an impossible run is caught", not weak and A["speed"] < 10 and A["jump"] < 30 and far["speed"] > 12, str(weak[:6]) if weak else f"fastest hand or foot {max(v['jump'] for v in J.values()):.0f} m/s")
CAT = json.load(open(f"{ROOT}/data/skills.json", encoding="utf8"))
SK = {q["id"]: q for q in CAT["skills"]}
ok("skill catalogue matches the engine, 7 positions", set(SK) == set(skills.MOVES) and len(CAT["positions"]) == 7 and all(set(p["skills"]) <= set(SK) for p in CAT["positions"]) and all(q["source"] for q in SK.values() if q.get("signature")))
D = {f["year"]: json.load(open(f"{ROOT}/matches/{f['year']}/script.json", encoding="utf8")) for f in FIN}
weak, cued = [], 0
for y, d in D.items():
    for g in [x for x in d["events"] if x["type"] == "goal"]:
        for k in g.get("skill") or ["missing"]:
            if k not in SK or SK[k].get("from", 0) > y or (SK[k].get("signature") and "chipped penalty" not in g["technique"]): weak.append((y, g["player"], k))
        if ("left-foot" in g["technique"]) != (g.get("foot") == "L"): weak.append((y, g["player"], "wrong foot"))
    for l in d["lines"]:
        k = l.get("skill"); cued += bool(k)
        if k and (k not in SK or SK[k].get("signature") or l["basis"] != "simulated"): weak.append((y, l["text"], k))
        if l.get("player") and l["player"] not in l["text"]: weak.append((y, l["text"], l["player"]))
ok("every goal has its skill; no famous trick is given to a real player without a record", not weak, str(weak[:6]) if weak else f"{cued} lines with a skill")

# laws: right for the year, sourced, spoken, and the positions the engine offers are legal
weak = [r["id"] for r in laws.LAWS.values() if not r["source"].startswith("http") or not 1930 <= r["from"] <= r["to"] <= 2026 or any(a < r["from"] or b > r["to"] for a, b, _, _ in r["say"])]
for y, d in D.items():
    said = [l for l in d["lines"] if l.get("law")]
    if len(said) < 3: weak.append((y, "fewer than three laws"))
    weak += [(y, l["law"]) for l in said if not laws.applies(l["law"], y) or not any(a <= y <= b and t == l["text"] for a, b, _, t in laws.LAWS[l["law"]]["say"])]
    for x in d["events"]:
        if x.get("signal") and x["signal"] not in laws.SIGNALS: weak.append((y, x["signal"]))
        if y < 1970 and x.get("signal") in ("yellow_card", "red_card", "flag_substitution"): weak.append((y, "too early", x["signal"]))
    for t in LU[str(y)]:  # one more for the goalkeeper in 1994, one more for a concussion in 2022
        if len(t["subs"]) > laws.subs_allowed(y, next(f for f in FIN if f["year"] == y)["extra_time"]) + (y == 1994) + (y == 2022): weak.append((y, t["team"], len(t["subs"]), "substitutes"))
ok(f"{len(laws.LAWS)} laws with a source, spoken only in the years they applied; cards and substitutes fit the year", not weak, str(weak[:6]) if weak else "")
k0, w0, p0 = laws.kick_off(), laws.wall((29, -7), 4), laws.penalty()
legal = not (laws.faults("kick_off", *k0) + laws.faults("free_kick", *w0) + laws.faults("penalty", *p0))
move1 = lambda L, i, x: [(s, n, x if j == i else a, b) for j, (s, n, a, b) in enumerate(L)]
caught = laws.faults("kick_off", move1(k0[0], 4, 5), k0[1]) and laws.faults("free_kick", move1(w0[0], 2, 31), w0[1]) and laws.faults("penalty", move1(p0[0], 3, 40), p0[1]) and laws.faults("penalty", move1(p0[0], 1, 50), p0[1])
ok("kick-off, wall and penalty positions are legal, and wrong ones are caught", legal and bool(caught))
B = [51, 34, 30]
ok("offside: level is off until 1990 and on from 1994, own half and behind the ball are on", laws.offside(34, B, 20, 1966) and not laws.offside(34, B, 20, 2018) and laws.offside(36, B, 20, 2018) and not laws.offside(36, B, 37, 2018) and not laws.offside(-1, [51, -5], -20, 2018))

# sounds
import soundfile as sf

LOOPS = ("crowd_bed", "crowd_vuvuzela", "samba", "rain", "music_walk")
NEED = set("crowd_bed crowd_roar crowd_goal_shout crowd_chant crowd_cheer crowd_ooh crowd_boo crowd_gasp applause stand_drums trumpet_call air_horn rattle samba crowd_vuvuzela rain kick net slide post post_wood whistle whoosh slow_boom drum music_intro music_walk music_outro sting_break".split())
weak, have = [], set()
for p in sorted(glob.glob(f"{ROOT}/assets/audio/*.*")):
    n = os.path.basename(p).split(".")[0]
    x, sr = sf.read(p)
    x = x if x.ndim == 2 else x[:, None]
    have.add(n)
    if sr != 48000 or not 0.3 <= np.abs(x).max() <= 0.99 or np.isnan(x).any(): weak.append((n, "level"))
    if n not in LOOPS and np.abs(x[-20:]).max() > 0.05: weak.append((n, "ends with a click"))
    if n in LOOPS and np.abs(x[0] - x[-1]).max() > 0.35: weak.append((n, "the loop clicks"))
ok(f"{len(have)} sounds, instruments and pieces of music: 48 kHz, no clipping, clean ends and loops", not weak and NEED <= have, str(weak + sorted(NEED - have)) if weak or NEED - have else "")

# whole matches, played without drawing: about five minutes
if "--fast" not in sys.argv:
    from match_check import whole

    weak, tot = [], collections.Counter()
    with get_context("fork").Pool(min(4, os.cpu_count())) as pool:
        for y, b, q in pool.imap(whole, [f["year"] for f in FIN]):
            weak += [(y, *x) for x in b]
            tot.update(shots=q["shots"], sounds=q["sounds"], cues=q["cues"], missed=q["missed"])
    ok("23 matches play from the script: every goal in the net at its second by its scorer, nobody faster than 11 m/s, the ball stays in the picture, every goal and card has its sound", not weak, str(weak[:6]) if weak else f"{tot['shots']} shots, {tot['sounds']} sounds, {1 - tot['missed'] / tot['cues']:.0%} of the named players on the ball when they are named")

if "--speech" in sys.argv:  # needs faster-whisper and out/voice
    from faster_whisper import WhisperModel

    m = WhisperModel("small.en", device="cpu", compute_type="int8")
    w = lambda s: re.findall(r"[a-z']+", s.lower())
    for l in json.load(open(f"{ROOT}/demo/script.json", encoding="utf8"))["lines"]:
        x, sr = sf.read(f"{ROOT}/out/voice/{l['id']}.wav")
        x = np.interp(np.arange(int(len(x) * 16000 / sr)) * sr / 16000, np.arange(len(x)), x).astype(np.float32)
        t = " ".join(s.text for s in m.transcribe(x)[0])
        print("INFO heard", l["id"], "|", l["text"], "|", t)

print("RESULT", "FAIL " + str(bad) if bad else "PASS")
sys.exit(bool(bad))
