"""Checks on the films of films/*.txt (club and Euro matches).  python3 qa/films_check.py [numbers]"""
import collections, json, os, re, sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path[:0] = [ROOT, os.path.join(ROOT, "scripts")]
import check_script
from engine import films

ACTION = re.compile(r"\b(shots?|shoots?|saves?|saved|corner kick|fouls?|fouled|yellow|red card|booked|penalty|offside|scores?|scored)\b", re.I)
SAID = re.compile(r"\b(he|she|they) (says?|said|tells?|told|shouts?|shouted)\b", re.I)
EARLY = re.compile(r"first mistake|first goal|break the deadlock|still goalless", re.I)
NUM = "nil|one|two|three|four|five|six|seven|eight|nine"


def look(f):
    n, key = films.parse(f["n"]), f["key"]
    p, bad = f"{ROOT}/matches/{key}/script.json", []
    if not os.path.exists(p):
        return ["no script"], [], {}
    if check_script.check(p):
        bad.append("rules of the reading voice")
    d = json.load(open(p, encoding="utf8"))
    L, text = d["lines"], " ".join(l["text"] for l in d["lines"])
    goals = [e for e in d["events"] if e["type"] == "goal"]
    T = f["lineups"]
    sc = {t["code"]: sum(e["team"] == t["code"] for e in goals) for t in T}
    m = f["match"]
    if [sc[c] for c in m["codes"]] != m["score"] or d["result_after_match"]["score"] != sc: bad.append(f"score {sc} {m['score']}")
    for e in goals:
        if e["t"] - e["clock_t"] > 8: bad.append(f"goal {e['minute']} late {e['t'] - e['clock_t']:.1f}")
    if not 15 * 60 <= d["length_s"] <= 30 * 60: bad.append("length")
    if any(b["start"] < a["end"] for a, b in zip(L, L[1:])): bad.append("lines overlap")
    if d["teams"] != sorted(d["teams"], key=str.lower): bad.append("teams not in alphabetical order")
    for t in T:
        for q in t["starters"] + t["subs"]:
            if q["name"] not in text: bad.append(f"never named {q['name']}")
        if t["coach"].split(" (")[0].split()[-1] not in text: bad.append(f"coach {t['coach']}")
    if d["info"]["referee"].split(" (")[0].split()[-1] not in text: bad.append("referee")
    first = min([e["t"] for e in d["events"] if e["type"] in ("goal", "shoot-out kick")] or [1e9])
    seen = collections.Counter(l["text"] for l in L)
    bad += [f"said twice: {t}" for t, k in seen.items() if k > 1 and len(t.split()) > 5]
    for l in L:
        if l["basis"] == "simulated" and ACTION.search(l["text"]): bad.append(f"action in a simulated line: {l['text']}")
        if l["basis"] == "opinion" and SAID.search(l["text"]): bad.append(f"invented words: {l['text']}")
        if l["basis"] != "sourced" and l["start"] > first and EARLY.search(l["text"]): bad.append(f"too late for this line: {l['text']}")
    head = " ".join([d["title"], d["thumbnail_text"], d["description"]])
    if re.search(r"\b\d ?[-–] ?\d\b|\b(wins?|won|beats?|winners?|champions of|red cards?|thrash\w*|defeat\w*)\b", head.replace("Win by Two or Go Home", "").replace("WIN BY TWO", ""), re.I): bad.append(f"result given away? {d['title']}")
    if len(d["title"]) > 100: bad.append(f"title {len(d['title'])}")
    return bad, L, dict(minutes=round(d["length_s"] / 60, 1), lines=len(L), simulated=f"{sum(l['basis'] == 'simulated' for l in L) / len(L):.0%}", goals=len(goals), title=len(d["title"]))


def main(argv):
    F = [dict(v, n=int(k[:3]), key=k) for k, v in sorted(films.all().items())]
    use, fail = collections.defaultdict(set), 0
    for f in F:
        bad, L, info = look(f)
        for l in L:
            if len(l["text"].split()) > 4: use[l["text"]].add(f["n"])
        if argv and str(f["n"]) not in argv: continue
        fail += bool(bad)
        print("PASS" if not bad else "FAIL", f["key"], info, *[f"\n     {b}" for b in bad])
    top = sorted(use.items(), key=lambda q: -len(q[1]))[:3]
    if top and len(top[0][1]) > max(7, len(F) // 9):
        fail += 1
        print("FAIL a line in too many films", [(len(b), a) for a, b in top])
    print("RESULT", "PASS" if not fail else f"FAIL {fail}")
    return fail


if __name__ == "__main__":
    sys.exit(bool(main(sys.argv[1:])))
