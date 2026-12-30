"""Every shot of a match as plain facts:  python3 scripts/match_record.py 003 uefa.champions 20190507 Liverpool

Reads the public minute-by-minute record of ESPN and keeps only the facts (minute, player, team, foot or head, place, how it ended,
who gave the pass) in films/record/NNN.json. No sentence of the source is kept: the words of our films are our own.
"""
import json, os, re, sys, urllib.request

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
RX = re.compile(r"^(?:Attempt (?P<o>saved|missed|blocked)\. )?(?P<p>[^()]+?) \((?P<t>[^()]+)\) (?P<how>.*?)(?P<rest>(?:from|is|misses|hits|with|to|following|Assisted|\.).*)?$")
PLACE = [("close", r"very close range|six yard box"), ("tight left", r"difficult angle on the left"), ("tight right", r"difficult angle on the right"), ("far", r"more than \d+ yards|long range"), ("outside", r"outside the box"),
         ("left", r"left side of the box"), ("right", r"right side of the box"), ("middle", r"centre of the box")]
WAY = [("cross", "with a cross"), ("through", "with a through ball"), ("corner", "corner"), ("set piece", "set piece"), ("break", "fast break"), ("head", "headed pass")]


def parse(minute, t):
    if t.startswith("Penalty") or not re.match(r"\d", minute):
        return None
    if not (t.startswith("Attempt ") or re.search(r"\) hits the ", t)):
        return None
    m = RX.match(t)
    a = re.search(r"Assisted by ([^.]+?)(?: with | following | after |\.|$)", t)
    q = re.match(r"(\d+)'(?:\+(\d+))?", minute)
    end = "bar" if re.search(r"hits the (cross)?bar", t) else "post" if "hits the" in t else {"saved": "low" if "bottom" in t else "high" if "top" in t else "mid", "blocked": "block"}.get(m["o"]) or ("over" if re.search(r"too high|high and wide", t) else "just" if re.search(r"is close|just a bit", t) else "wide")
    return dict(m=int(q[1]), add=int(q[2] or 0), p=m["p"], t=m["t"], by=a[1] if a else None, how="head" if "header" in t else "left" if "left foot" in t else "right", place=next((k for k, r in PLACE if re.search(r, t)), ""), end=end, way=next((k for k, r in WAY if re.search(r, t)), ""))


def convert(x):
    L = [parse(c["time"].get("displayValue", ""), c["text"]) for c in sorted(x["commentary"], key=lambda c: c["sequence"])]
    return [q for q in L if q]


if __name__ == "__main__":
    n, league, day, name = sys.argv[1:5]
    get = lambda u: json.load(urllib.request.urlopen(urllib.request.Request(f"https://site.api.espn.com/apis/site/v2/sports/soccer/{league}/{u}", headers={"User-Agent": "StickmanGoals fact check"}), timeout=60))
    e = next(e for e in get("scoreboard?dates=" + day)["events"] if name in e["name"])
    L = convert(get("summary?event=" + e["id"]))
    json.dump(L, open(f"{ROOT}/films/record/{n}.json", "w", encoding="utf8"), ensure_ascii=False, indent=0)
    print(n, e["name"], len(L), "shots")
