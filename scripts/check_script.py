"""Refuse a commentary script that says who the commentator is.  python3 scripts/check_script.py demo/script.json ...

Owner's rule: the voice reads the script only. No commentator / MC / host name, no speaker label, no self-introduction.
Player, team and stadium names are fine.
"""
import json, re, sys

LABEL = re.compile(r"^\s*[\[(]?\s*(mc|host|narrator|commentator|presenter|announcer|speaker|voice|analyst|pundit|main|second)\b[^:]{0,20}[:\])]", re.I)
NAME_LABEL = re.compile(r"^\s*[A-Z][\w.'-]+(\s[A-Z][\w.'-]+)?\s*:\s")
INTRO = re.compile(r"\b(my name is|i am your|i'm your|(your|tonight's|today's) (host|commentator|narrator|mc|presenter)|this is \w+( \w+)? (reporting|speaking|here)|(?i:i'm|i am) [A-Z]\w+|(joined|alongside me|with me) (by|is|today|tonight)|back to you|over to you|thank you,? [A-Z]\w+)")
WORD = re.compile(r"\bM\.?C\.?\b")


def problems(text):
    out = []
    if LABEL.search(text) or NAME_LABEL.search(text):
        out.append("speaker label")
    if INTRO.search(text) or INTRO.search(text[:1].lower() + text[1:]):
        out.append("introduces or addresses the commentator")
    if WORD.search(text):
        out.append("says MC")
    return out


# Nothing before kick-off may give the match away: no score, no winner, no card, no goalscorer talk.
SPOILER = re.compile(r"\b\d+\s*[-–:]\s*\d+\b|\b(yellow|red) cards?\b|\bsent off\b|\bchampions of the world\b|\b(win|won|beat|lose|lost)s? (this|today|tonight|the match)\b|\bon penalties\b|\bextra time tonight\b", re.I)


def spoilers(d):
    if not d.get("periods"): return []
    kick = d["periods"][0]["start"]
    early = [("title", d["title"]), ("thumbnail", d.get("thumbnail_text", "")), ("description", d.get("description", ""))] + [(l["id"], l["text"]) for l in d["lines"] if l["start"] < kick]
    return [(i, t) for i, t in early if SPOILER.search(t)]


def check(path):
    bad = 0
    for i, t in spoilers(json.load(open(path, encoding="utf8"))):
        print(f"{path} [{i}] gives the result away before kick-off: {t}")
        bad += 1
    for l in json.load(open(path, encoding="utf8"))["lines"]:
        for p in problems(l["text"]) + [f"caption: {q}" for q in problems(l.get("caption", ""))]:
            print(f"{path} [{l['id']}] {p}: {l['text']}")
            bad += 1
    return bad


if __name__ == "__main__":
    n = sum(check(p) for p in sys.argv[1:])
    print("FAIL" if n else "PASS", n, "problem(s)")
    sys.exit(bool(n))
