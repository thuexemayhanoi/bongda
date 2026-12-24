"""Refuse a commentary script that says who is talking.  python3 scripts/check_script.py demo/script.json matches/*/script.json

Owner's rule: the voice reads the words of the script and nothing else. No name of a commentator, MC or host, no name of a
text-to-speech voice, no speaker label, no self-introduction, no stage direction. Player, team, coach, referee and stadium names are fine.
"""
import json, os, re, sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
LABEL = re.compile(r"^\s*[\[(*_#]*\s*(mc|host|narrator|commentator|presenter|announcer|speaker|voice|analyst|pundit|main|second|v ?\d)\b[^:]{0,20}[:\])*]", re.I)
NAME_LABEL = re.compile(r"^\s*[A-Z][\w.'-]+(\s[A-Z][\w.'-]+)?\s*:\s")
INTRO = re.compile(r"\b(my name is|i am your|i'm your|(your|tonight's|today's) (host|commentator|narrator|mc|presenter)|this is \w+( \w+)? (reporting|speaking|here)|(?i:i'm|i am) [A-Z]\w+|(joined|alongside me|with me) (by|is|today|tonight)|back to you|over to you|thank you,? [A-Z]\w+)")
WORD = re.compile(r"\bM\.?C\.?\b")
MACHINE = re.compile(r"\b(tts|text[- ]to[- ]speech|kokoro|vieneu|elevenlabs|voice[- ]?over|voice (one|two|\d)|speaker (one|two|\d)|narrators?|commentators?|presenters?|announcers?|ssml|[ab][fm]_[a-z]+)\b", re.I)
# names of text-to-speech voices that are also names of people
VOICES = "Adam Alice Alloy Aoede Bella Daniel Echo Emma Eric Fable Fenrir George Heart Isabella Jessica Kore Lewis Liam Lily Michael Nicole Nova Onyx Puck Santa Sarah Sky".split()
PEOPLE = {"George Reader", "George Raynor", "Michael Ballack", "Eric Garcia", "Santa Ursula"}  # real people and places in the matches that share one
VOICE_NAME = re.compile(r"\b(" + "|".join(VOICES) + r")\b(\s+[A-Z][\w'-]+)?")
MARKS = re.compile(r"[^\w\s.,!?'’\-:;\"%$&/]")  # brackets, stars, arrows, emoji: a voice may read them out
DIRECTION = re.compile(r"\b(pause|beat|laughs?|sighs?|shouts?|whispers?|excited|music|sfx)\s*[\])}>]", re.I)


def problems(text, people=PEOPLE):
    out = []
    if LABEL.search(text) or NAME_LABEL.search(text):
        out.append("speaker label")
    if INTRO.search(text) or INTRO.search(text[:1].lower() + text[1:]):
        out.append("introduces or addresses the commentator")
    if WORD.search(text):
        out.append("says MC")
    if MACHINE.search(text):
        out.append("talks about the voice")
    if any((m.group(1) + (m.group(2) or "")) not in people for m in VOICE_NAME.finditer(text)):
        out.append("name of a text-to-speech voice")
    if MARKS.search(text) or DIRECTION.search(text):
        out.append("a mark or a stage direction the voice could read out: " + "".join(sorted(set(MARKS.findall(text)))))
    return out


# Nothing before kick-off may give the match away: no score, no winner, no card, no goalscorer talk.
SPOILER = re.compile(r"\b\d+\s*[-–:]\s*\d+\b|\b(yellow|red) cards?\b|\bsent off\b|\bchampions of the world\b|\b(win|won|beat|lose|lost)s? (this|today|tonight|the match)\b|\bon penalties\b|\bextra time tonight\b", re.I)


def spoilers(d):
    if not d.get("periods"): return []
    kick = d["periods"][0]["start"]
    early = [("title", d["title"]), ("thumbnail", d.get("thumbnail_text", "")), ("description", d.get("description", ""))] + [(l["id"], l["text"]) for l in d["lines"] if l["start"] < kick]
    return [(i, t) for i, t in early if SPOILER.search(t)]


def check(path):
    bad, d = 0, json.load(open(path, encoding="utf8"))
    say = lambda *a: print(path, *a)
    for i, t in spoilers(d):
        say(f"[{i}] gives the result away before kick-off: {t}")
        bad += 1
    names = {v["voice"] for v in json.load(open(f"{ROOT}/data/voices.json", encoding="utf8"))["voices"].values()}
    for l in d["lines"]:
        for p in problems(l["text"]) + [f"caption: {q}" for q in problems(l.get("caption", ""))]:
            say(f"[{l['id']}] {p}: {l['text']}")
            bad += 1
        if l["voice"] not in ("main", "second") or names & set(map(str, l.values())):
            say(f"[{l['id']}] the script names a voice; it may only say main or second")
            bad += 1
    # the readable copies next to it: words only
    base = os.path.dirname(path)
    if os.path.exists(f"{base}/read.txt") and open(f"{base}/read.txt", encoding="utf8").read().splitlines() != [l["text"] for l in d["lines"]]:
        say("read.txt is not the words of the script")
        bad += 1
    if os.path.exists(f"{base}/script.md") and re.search(r"\bvoice \d|\*\*[12]\*\*", open(f"{base}/script.md", encoding="utf8").read(), re.I):
        say("script.md carries voice labels")
        bad += 1
    return bad


if __name__ == "__main__":
    n = sum(check(p) for p in sys.argv[1:])
    print("FAIL" if n else "PASS", n, "problem(s)")
    sys.exit(bool(n))
