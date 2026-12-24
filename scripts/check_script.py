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


def check(path):
    bad = 0
    for l in json.load(open(path, encoding="utf8"))["lines"]:
        for p in problems(l["text"]) + [f"caption: {q}" for q in problems(l.get("caption", ""))]:
            print(f"{path} [{l['id']}] {p}: {l['text']}")
            bad += 1
    return bad


if __name__ == "__main__":
    n = sum(check(p) for p in sys.argv[1:])
    print("FAIL" if n else "PASS", n, "problem(s)")
    sys.exit(bool(n))
