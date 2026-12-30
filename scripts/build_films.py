"""Scripts of the club and Euro films:  python3 scripts/build_films.py [001 002 ...]

films/NNN.txt (format: films/README.md) -> films/films.json (match record for the engine) and matches/<key>/script.json, script.md, read.txt.
Built on build_scripts.py, so clock, voices, rules and checks are those of the World Cup finals. What is different here: the words
for clubs, two-legged ties with an aggregate score, chances taken from the minute-by-minute record (films/record/NNN.json), own endings.
"""
import collections, datetime, glob, json, os, random, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path[:0] = [HERE, ROOT]
import build_scripts as B, match_extra as X, phrases as P, phrases_b as Q, cues, namegate, check_script
from build_scripts import num, nil, cap, ordinal, year_words, asc
from engine.films import Film

GROUNDS = json.load(open(f"{ROOT}/data/grounds.json", encoding="utf8"))
for k in ("START", "MID", "END", "REM"):  # new wordings first, the old ones stay in the pot
    setattr(P, k, getattr(Q, k) + getattr(P, k))
P.FIX["back"] = P.FIX["back"] + Q.P_BACK
for k, v in Q.CTX.items():
    P.CTX[k] = v + P.CTX.get(k, [])


def tokens(n): return asc(n).lower().replace("-", " ").replace("'", " ").split()
def whom(name, pool):
    "the short name of the line-up that belongs to a full name of the record"
    t = tokens(name); u = {p: tokens(p) for p in pool}
    for f in (lambda p: u[p] == t, lambda p: u[p] == t[-len(u[p]):], lambda p: set(u[p]) <= set(t), lambda p: u[p][-1] in t, lambda p: u[p][0] == t[0]):
        h = [p for p in pool if f(p)]
        if len(h) == 1: return h[0]
    return None


# ---------- one text file
NOREF = "The referee"  # "ref ?": the sources do not name him

def read(path):
    "films/NNN.txt -> dict"
    d = dict(teams=[], pre=[], bg=[], ht=[], ft=[], end=[], last=[], ev=[], cards=[], pens=[], skip=[], change=[], alias={}); cur = None
    for i, l in enumerate(open(path, encoding="utf8").read().split("\n"), 1):
        l = l.rstrip()
        if not l or l.startswith("#"): continue
        k, _, v = l.partition(" "); v = v.strip()
        bad = lambda why: sys.exit(f"{path}:{i}: {why}: {l}")
        if k == "team":
            a, form, coach, kit = [q.strip() for q in v.split("|")]; m = re.match(r"(.+) ([A-Z0-9]{3})$", a); c = kit.split()
            kt = dict(shirt=c[0], shorts=c[1], socks=c[2]); kt.update(q.split("=") for q in c[3:]); d["teams"].append(dict(team=m[1], code=m[2], formation=form, coach=coach, kit=kt, starters=[], subs=[]))
        elif k in ("xi", "sub"):
            for q in v.split(";"):
                q = q.strip(); m = re.match(r"(\d+|-) (.+?)(\*)?(?: > ([\d+]+) (.+))?$", q)
                if not m: bad("player")
                p = dict(name=m[2], number=None if m[1] == "-" else int(m[1]))
                if m[3]: p["captain"] = True
                if k == "sub": p.update({"on": m[4], "for": m[5]})
                d["teams"][-1]["starters" if k == "xi" else "subs"].append(p)
        elif k == "card":
            a, _, why = v.partition("|"); m = re.match(r"([\d+]+~?) ([A-Z0-9]{3}) (.+?) (yellow story|red story|second yellow, red|yellow|red|story|caution)$", a.strip())
            if not m: bad("card")
            col = m[4]; st = "story" in col; d["cards"].append((m[1], m[2], m[3], (col.replace(" story", "") if col != "story" else "yellow"), "story" if st else why.strip() or None))
        elif k == "pen":
            a, _, why = v.partition("|"); m = re.match(r"([A-Z0-9]{3}) (.+) (\d+) (in|over|save|wide|post|bar)$", a.strip())
            if not m: bad("pen")
            d["pens"].append((m[1], m[2], int(m[3]), m[4] == "in", m[4], why.strip()))
        elif k.startswith("@"):  # @45+1 goal Drogba (Mata) p | og
            m = re.match(r"@(\d+)(?:\+(\d+))?~?$", k); w = re.match(r"(goal|penalty missed|penalty|save|chance|woodwork|clearance|disallowed|appeal|injury|collision|story|free kick|yellow|red|block|pitch invasion)\b ?(.*)$", v)
            if not m or not w: bad("event")
            cur = dict(m=int(m[1]), add=int(m[2] or 0), kind=w[1], who=w[2], est=k.endswith("~"), lead=None, body=[], how="", tech=None, say=None); d["ev"].append(cur)
        elif k == "L": cur["lead"] = v
        elif k in ("M", "S"):
            (cur["body"] if cur is not None else d["_" + sec]).append((k.lower(), v)) if cur is not None else d[sec].append((k.lower(), v))
        elif k == "H": cur["how"] = v
        elif k == "V": cur["who_"] = v
        elif k == "T": cur["tech"], cur["say"] = [q.strip() for q in v.split("|")]
        elif k == ":": cur, sec = None, v
        elif k.startswith("~"): d["bg"].append((int(k[1:]) if len(k) > 1 else None, v[0].lower(), v[2:]))
        elif k == "skip": d["skip"] += [q.strip() for q in v.split(";")]
        elif k == "change": d["change"].append([q.strip() for q in v.split("=>")])
        elif k == "alias": a, b = v.split("="); d["alias"][a.strip()] = b.strip()
        else: d[k] = v
    return d


# ---------- chances of the record that nobody has written by hand
LOC = {"close": "from close in", "tight left": "from a tight angle on the left", "tight right": "from a tight angle on the right", "far": "from a long way out", "outside": "from outside the box",
       "left": "on the left side of the box", "right": "on the right side of the box", "middle": "in the middle of the box", "": "from where he stands"}


def chances(rec, d, both, pick):
    """events for the shots in films/record/NNN.json that the text file does not tell itself (same man within a minute, or a line `skip 12 Name`)"""
    out = []; told = [(e["m"] + e["add"], " ".join([e["lead"] or "", e["who"]] + [t for _, t in e["body"]])) for e in d["ev"]]
    skip = {tuple(q.split(" ", 1)) for q in d["skip"]}
    for r in rec:
        mi, add, home = r["m"], r["add"], d["alias"].get(r["t"], r["t"]); n = str(mi) + (f"+{add}" if add else "")
        side = next((i for i, q in enumerate(both) if whom(home, [q["team"]])), None)
        if side is None: raise SystemExit(f"{d['key']}: team? {r['t']}")
        names = [p["name"] for p in both[side]["starters"] + both[side]["subs"]]; w = lambda q: whom(d["alias"].get(q, q), names)
        p, a = w(r["p"]), w(r["by"]) if r["by"] else None
        if p is None: raise SystemExit(f"{d['key']}: who is {r['p']} in {names}")
        if any(abs(mi + add - x) <= 1 and re.search(rf"\b{re.escape(p)}\b", q) for x, q in told) or (n, p) in skip or (n, "all") in skip: continue
        way, end = r["way"], r["end"]; far = r["place"] in ("far", "outside")
        k = "head_corner" if r["how"] == "head" and way in ("corner", "set piece") else "head_from" if r["how"] == "head" and a else "head" if r["how"] == "head" else "through" if way == "through" and a else "set" if way in ("corner", "set piece") else ("far" if far else "near") + ("_from" if a else "")
        kind = "woodwork" if end in ("bar", "post") else "save" if end in ("low", "high", "mid") else "block" if end == "block" else "chance"; foot = r["how"] + " foot"
        z = dict(p=p, a=a or "", loc=LOC[r["place"]], foot=foot, cap_foot=cap(foot), gk=both[1 - side]["starters"][0]["name"], T=both[side]["team"], O=both[1 - side]["team"])
        out.append(dict(m=mi, add=add, kind=kind, who="", est=False, lead=pick(Q.LEAD[k], z), body=[("m", pick(Q.RES[end], z))], how="", tech=None, say=None, auto=kind, shot=dict(player=p, **({"helper": a} if a and a != p else {}), foot="L" if r["how"] == "left" else "R", head=r["how"] == "head",
                        dist={"close": 5.5, "far": 28, "outside": 20, "tight left": 8, "tight right": 8}.get(r["place"], 11), **({"flank": "right" if "right" in r["place"] else "left"} if "right" in r["place"] or "left" in r["place"] else {}))))
    return out


SHOTS = ("save", "chance", "woodwork", "clearance", "disallowed", "block", "free kick", "penalty missed")
NUMBER = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10, "twelve": 12, "twenty": 20, "twenty-five": 25, "thirty": 30, "thirty-five": 34, "forty": 34}


def _all(v):
    return [v] if isinstance(v, str) else [t for q in (v.values() if isinstance(v, dict) else v) for t in _all(q)] if isinstance(v, (dict, list, tuple, set)) else []


CROWDY = r"(?i)\bnois|\bfans?\b|\bsing(ing)?\b|\bsung\b|\bstrangers\b|behind (the|that) goal|\bseats?\b|\bstands\b(?! (up|off|still|in|there|on|him))|\bcrowd\b(?! of)|\bthe whole ground\b|\bwhistl(ing|es) from\b|\b(home|away) end\b|\bscarf|\bflags?\b|\bthousand|in here|\bloud"
NOISY = []

class Match(B.Match):
    def __init__(s, y, d):
        s.f = d; s.heard = set()
        super().__init__(y)
        s.stad = d["the"] if "the" in d else s.stad
        s.ref = d["ref"].partition(" (")[0].split()[-1] if d["ref"] != NOREF else NOREF; s.final = "final" in d["comp"].lower() and "semi" not in d["comp"].lower() and "quarter" not in d["comp"].lower()
        s.agg = [int(q) for q in d["agg"].split("-")] if d.get("agg") else None; s.night = d["light"] == "night"
        s.bias = [float(q) for q in d["bias"].split("-")] if d.get("bias") else s.agg  # what one side needs on top of the score of the day
        s.warp = [(int(p), int(a), int(b), float(r)) for p, a, b, r in (q.split() for q in d.get("slow", "").split(";") if q.strip())]

    def fill(s, until, first, t0):
        "nobody plays on between the whistle for a penalty and the kick, or while the referee looks at the screen"
        k = next((e for e in reversed(s.events) if e["type"] in ("goal", "penalty", "penalty missed") or e.get("act") == "screen"), None)
        if not k or k["type"] in ("goal", "penalty missed"): super().fill(until, first, t0)

    def shot(s, e, y):
        "who shoots, who gives him the ball, who is in the way, with what and from where: the picture never guesses it from the words"
        lead, own = e["lead"] or "", next((t for v, t in e["body"] if v == "m"), ""); o = e.get("shot")
        if not o:
            assert e.get("who_"), (y, e["m"], e["kind"], "line V: who shoots (who gives it) < who is in the way")
            v, _, act = e["who_"].partition("|"); act = act.split(); m = re.fullmatch(r"([^(<]+?)(?: \((.+?)\))?(?: < (.+))?", v.strip()); o = dict(player=m[1], **({"helper": m[2]} if m[2] else {}), **({"by": m[3]} if m[3] else {}))
            p = re.escape(m[1]); seg = re.split(rf"\b{p}\b", lead)[-1] if lead else own
            o["head"] = bool(re.search(r"\bhead(s|er)?\b", seg) and not re.search(r"shoots|foot", seg) or re.search(rf"(head of {p}|\b{p}'s head)\b", lead) or re.search(r"\bHe heads it (wide|over)", own))
            o["foot"] = "L" if re.search(r"left foot|with (the|his) left\b|left-foot", seg, re.I) or re.search(r"with his left\b", own) else "R"
            t = lead or own; n = [(q, NUMBER[q[1]]) for q in re.finditer(rf"\b({'|'.join(NUMBER)}) (?:metres?|yards?)\b", t) if not re.search(r"\bruns $", t[:q.start()])]
            o["dist"] = min(34, max(3, n[-1][1])) if n else 19 if re.search(r"outside|(edge|corner) of the (box|area)|on the edge|long way out|far out|distance|thirty|from range", t) else 5.5 if re.search(r"close in|empty|open goal|far post|back post|shoelace|knees", t) else None
            f = re.search(r"\b(?:on|from|down) (?:the |his )?(left|right)(?: side)?\b(?! foot)", lead)
            if f and not o["head"] and not re.search(r"cross", lead): o["flank"] = f[1]
            if "head" in act or "bicycle" in act: o["head"] = "head" in act
            if act: o["act"] = " ".join(act)
        n = {q: c for c, q in s.num}
        for q in ("player", "helper", "by"): assert q not in o or o[q] in n, (y, e["m"], o)
        assert n.get(o.get("helper"), n[o["player"]]) == n[o["player"]] != n.get(o.get("by")), (y, e["m"], o)
        return {**{q: v for q, v in o.items() if v is not None}, "team": n[o["player"]], "words": [lead, own]}

    def eff(s, c): return s.score[c] + (s.bias[[t["code"] for t in s.t].index(c)] if s.bias else 0)

    def say(s, v, text, basis, at=None, gap=.35, **k):
        return super().say(v, text, basis, at, gap, **k)

    def pick(s, bank, sl, minute):
        ok = [t for t in bank if not (not s.final and re.search(r"\bfinal\b", t) or s.night and re.search(r"afternoon|\bsun\b", t) or not s.night and re.search(r"evening|\btonight\b|\bnights?\b|under the lights|\bstars\b", t) or re.search(r"World Cup|country|this summer", t))]
        if s.bias:
            d = abs(s.eff(s.t[0]["code"]) - s.eff(s.t[1]["code"]))
            ok = [t for t in ok if not ("fresh" in t.partition("|")[0] and re.search(r"&|\{[LB]\}", t) or "second one" in t or "need two" in t and not 1 < d <= 2 or "do not need to panic" in t)]
        return super().pick(ok, sl, minute)

    def choose(s, bank, k):
        "the least used wording of a bank that has every word it needs"
        bank = [q for q in bank if s.night or not re.search(r"\btonight\b|\bnights?\b", q)] or bank
        out = lambda t: re.sub(r"\s+([,.!?])", r"\1", t.format(**k)).replace("  ", " ")
        t = min(s.rng.sample(bank, len(bank)), key=lambda q: ("{" not in q and len(q.split()) > 4 and B.USED[q] >= 6, len(out(q).split()) > 4 and out(q) in s.heard, B.USED[q])); B.USED[t] += 1; s.heard.add(out(t))
        return out(t)

    def tot(s):
        a, c = [t["code"] for t in s.t]; return s.score[a] + s.agg[0], s.score[c] + s.agg[1]

    def on_agg(s):
        x, z = s.tot(); a, c = [t["team"] for t in s.t]
        return s.choose(["On aggregate, {n}.", "Over the two legs, {n}.", "And on aggregate it is {n}."], dict(n=f"{num(x) if x else 'nil'} each" if x == z else f"{a if x > z else c} {num(max(x, z))}, {c if x > z else a} {nil(min(x, z))}"))

    def goal(s, b, q, clock, later):
        n0 = len(s.lines); g = b["goal"]
        super().goal(b, q, clock, later)
        if s.agg:  # the recap says the score of the night; the other score matters more
            nxt = next((c for c in q if c["pri"] == 1), None); t = s.on_agg()
            if not nxt or s.now + s.length([("m", t, "")]) + s.length(nxt["lead"]) + .4 < clock(nxt["m"]): s.say("m", t, "sourced")

    def opening(s):
        y, m, d = s.y, s.m, s.f; a, b = s.t; dt = datetime.date.fromisoformat(m["date"]); g = GROUNDS[m["ground"]]
        s.block([(v, t, "sourced") for v, t in d["pre"][:2]]); dm = f"{dt:%A}, the {ordinal(dt.day)} of {dt:%B}, {year_words(int(y))}"
        s.say("m", s.choose(Q.HELLO, dict(stad=s.stad, stad_=cap(s.stad), city=m["city"], date=dm, date_=cap(dm))), "sourced", shot="ground")
        s.say("m", d["ground_line"], "sourced", shot="ground")
        k = CLOCK(d["time"]) if d["time"] != "?" else ""; att = int(d["att"]) if d.get("att") else 0
        s.say("m", ((f"Kick-off is at {k}, local time." if k else "") + (f" The attendance is {num(att)}." if att else " The stands are empty tonight." if d.get("att") == "0" else "")).strip(), "sourced")
        if d.get("weather"): s.say("s", d["weather"], "sourced")
        s.block([(v, t, "sourced") for v, t in d["pre"][2:]])
        s.say("m", s.choose(Q.MEET, dict(a=a["team"], b=b["team"])), "sourced", shot="meet")
        for i, t in enumerate(s.t):
            c = t["code"]; form = [int(n) for n in t["formation"].split("-")]; xi = t["starters"]; at = 1
            s.say("m", s.choose(Q.TEAM1 if not i else Q.TEAM2, dict(t=t["team"], c=t["coach"])), "sourced", shot="coach", own=i)
            one = lambda p: (f"{num(p['number'])}, " if p["number"] else "") + ("the captain, " if p.get("captain") and p["number"] else "") + p["name"] + (", the captain" if p.get("captain") and not p["number"] else "")
            s.say("m", f"In goal, {'number ' if xi[0]['number'] else ''}{one(xi[0])}.", "sourced")
            lab = ["In defence", "In midfield", "Up front"] if len(form) == 3 else ["In defence", "In midfield", "Ahead of them", "And up front"]
            for l, n in zip(lab, form):
                ps = xi[at:at + n]; at += n
                s.say("m", f"{l}, " + ". ".join(cap(one(p)) if j else one(p) for j, p in enumerate(ps)) + ".", "sourced")
            s.say("s", s.choose(Q.SHAPE, dict(t=t["team"], n=" ".join(num(q) for q in form))), "sourced", shot="teams")
        for t in s.t:
            kt = t["kit"]; two = f"{d.get('colour_' + t['code']) or ''}"
            pt = kt.get("pattern"); c1, c2 = B.colour(kt["shirt"]), B.colour(kt.get("shirt2", "#ffffff"))
            s.say("m", [f"{t['team']} are in ", f"{t['team']} play in ", f"{t['team']} have come out in ", f"{t['team']} are the ones in ", f"For {t['team']} it is ", f"You will know {t['team']} by the "][(int(d["n"]) if str(d.get("n", "")).isdigit() else sum(map(ord, d["key"]))) % 6] + (two or (f"{c1} and {c2} {pt}" if pt in ("stripes", "hoops") else f"{c1}" if kt["shirt"] == kt["shorts"] else f"{c1} shirts and {B.colour(kt['shorts'])} shorts")) + ".", "sourced", shot="teams")
        nm, _, na = d["ref"].partition(" ("); s.say("m", f"The referee is {nm}, from {na.rstrip(')')}." if na else "The referee looks at both of the goalkeepers.", "sourced"); s.say("m", s.fixed("kick"), "sourced"); s.now += .6

    def blocks(s):
        out = []; y = s.y; d = s.f; bas = lambda t: [(v, x, "sourced" if v == "m" else "opinion") for v, x in t]; gi = 0
        rec = f"{ROOT}/films/record/{y.key[:3]}.json"; rec = json.load(open(rec, encoding="utf8")) if os.path.exists(rec) else []
        s.goals = []
        for e in sorted(d["ev"] + chances(rec, d, s.t, s.choose), key=lambda e: (e["m"], e["add"], {"penalty": 0, "goal": 1}.get(e["kind"], 2))):
            mi, add, kind = e["m"], e["add"], e["kind"]; lead = e["lead"]
            k = dict(m=mi + add * 1.0, per=mi, pri=2, lead=[("m", lead, "sourced")] if lead else [], body=bas(e["body"]), event=dict(type=kind, minute=f"{mi}+{add}" if add else str(mi), **({"minute_estimated": True} if e["est"] else {})))
            if kind in ("penalty", "penalty missed"): k["pri"] = 1
            if kind in SHOTS: k["event"].update(s.shot(e, y))
            elif e.get("who_") == "screen": k["event"]["act"] = "screen"; k["pri"] = 1  # the referee stops the game and goes to look
            elif e.get("who_"):  # V who was fouled < who did it | how
                a, _, act = e["who_"].partition("|"); a, _, by = [q.strip() for q in a.partition("<")]; n = {q: c for c, q in s.num}; assert a in n and (not by or n.get(by, n[a]) != n[a]), (y, mi, e["who_"])
                k["event"].update(hurt=a, hurt_team=n[a], **({"by": by} if by else {}), act=act.strip())
            else: assert e.get("auto") or kind not in ("penalty", "appeal", "injury", "collision"), (y, mi, kind, "line V: who was fouled, by whom")
            if e.get("auto") and s.rng.random() < .42:
                t = s.choose_remark(e["auto"])
                if t: k["body"].append(("s", t, "opinion"))
            if kind == "goal":
                m = re.match(r"([A-Z0-9]{3}) (.+?)(?: \((.+?)\))?(?: (p|og))?$", e["who"]); assert m and e["tech"], (y, mi, e["who"])
                f, own = m[1], m[4] == "og"; by = f if not own else next(c for c in s.name if c != f); assert (by, m[2]) in s.num, (y, m[2])
                k.update(pri=1, goal={"for": f, "by": by, "player": m[2], "own": own, "i": gi, "when": s.when(mi, add)})
                sk, foot = cues.goal(e["tech"]); k["event"].update(skill=sk, foot=foot, team=f, player=m[2], number=s.num[by, m[2]], technique=e["tech"], how=e["how"], penalty=m[4] == "p", own_goal=own, assist=m[3])
                X.TECH.setdefault(y, []).append((e["tech"], e["say"])); s.goals.append(dict(minute=mi, added=add, team=s.name[f], player=m[2], assist=m[3], own_goal=own, penalty=m[4] == "p")); gi += 1
            out.append(k)
        facts = [(v, t) for at, v, t in d["bg"] if at is None]
        for at, v, t in d["bg"]:
            if at is not None: out.append(dict(m=at, per=at, pri=2, lead=[], body=[(v, t, "sourced")], event=dict(type="background", minute=str(at))))
        s.place(out, s.laws(int(d.get("laws", 2))), facts)
        for mi, c, p, col, why in s.cards:
            about = mi.endswith("~"); mi = mi.rstrip("~"); base, _, ad = mi.partition("+"); base = int(base); assert (c, p) in s.num or why == "coach", (y, p); ev = dict(type="card", minute=mi, team=c, player=p, number=s.num.get((c, p)), card=col, **({"minute_estimated": True} if about else {}))
            if why == "story":
                h = [k for k in out if k["per"] == base and k["event"]["type"] in ("yellow", "red") and "player" not in k["event"]]; assert h, (y, mi, p); h[0]["event"].update(ev); continue
            txt = s.choose(Q.YELLOW if col == "yellow" else Q.OLDBOOK, dict(p=p, T=s.name[c]))
            out.append(dict(m=base + int(ad or 0) + .02, per=base, pri=2, lead=[], body=[("m", txt, "sourced")] + ([("s", why, "sourced")] if why else []), event=ev))
        for t in s.t:
            G = collections.OrderedDict()
            for p in t["subs"]: G.setdefault(str(p["on"]), []).append(p)
            for mi, ps in G.items():
                base, _, ad = mi.partition("+"); base = int(base)
                how = {46: "at half-time", 91: "at the start of extra time", 106: "at the break"}.get(base, "")
                txt = s.choose(Q.SUB1 if len(ps) == 1 else Q.SUB2, dict(t=t["team"], how=" " + how if how else "")) + " " + " ".join(s.choose(Q.SUBS, dict(on=p["name"], off=p["for"])) for p in ps)
                out.append(dict(m=base + int(ad or 0) + .03, per=base, pri=2, lead=[], body=[("m", txt, "sourced")], event=dict(type="substitution", minute=mi, team=t["code"], changes=[dict(on=p["name"], on_number=p["number"], off=p["for"], off_number=s.num.get((t["code"], p["for"]))) for p in ps])))
        return out

    def choose_remark(s, kind):
        L = [t for t in Q.AFTER[kind] if t not in s.used and B.USED[t] < 6 and (s.night or "tonight" not in t)]
        if not L: return None
        t = min(s.rng.sample(L, len(L)), key=lambda q: B.USED[q]); B.USED[t] += 1; s.used.add(t); return t

    def laws(s, want=2):
        gen = [(v, t, r["id"]) for r in B.LAWS for a, b, v, t in r["say"] if a != b and a <= s.y <= b and "World Cup" not in t and B.USED[t] < 8]
        s.rng.shuffle(gen); gen.sort(key=lambda g: B.USED[g[1]]); o = gen[:want]
        for g in o: B.USED[g[1]] += 1
        return o

    def build(s):
        loud = NOISY if s.f.get("att") == "0" else []  # nobody in the stands: no line about noise and people
        for t in loud: B.USED[t] += 1000
        try: return s.whole()
        finally:
            for t in loud: B.USED[t] -= 1000

    def whole(s):
        d = s.f; s.leaves = [(int(q.split()[0]), q.split()[1], q.split(None, 2)[2]) for q in d.get("leave", "").split(";") if q.strip()]  # hurt, and no change left
        gold = max((e["m"] for e in d["ev"] if e["kind"] == "goal"), default=0) if d.get("golden") else 0  # 1996 and 2000: the first goal of extra time ended the match
        if gold: s.hi = gold - 3
        s.opening(); bl = s.blocks(); per = lambda lo, hi: [b for b in bl if lo <= b["per"] <= hi]
        def last(lo, hi, base): return max(hi + base, int(max([b["m"] for b in per(lo, hi)] + [0])) + 1)
        base = 0 if s.y < 1974 else 1 if s.y < 1994 else 2; bas = lambda L: [(v, t, "opinion" if v == "s" else "sourced") for v, t in L]
        s.play("first half", 0, last(0, 45, base), per(0, 45))
        s.say("m", s.fixed("half", tally=s.tally()), "sourced"); s.agg and s.say("m", s.on_agg(), "sourced"); s.block(bas(d["ht"])); s.now += 1.2
        s.say("m", s.fixed("back"), "sourced"); s.play("second half", 45, last(46, 90, base), per(46, 90)); et = s.m["extra_time"]
        if et:
            s.say("m", f"The whistle goes. Ninety minutes are up. {s.tally()}.", "sourced"); s.block(bas(d["ft"])); s.now += 1
            if gold: s.play("extra time, first half", 90, gold + 1, per(91, 105))
            else: s.play("extra time, first half", 90, last(91, 105, 0), per(91, 105)); s.say("m", s.choose(Q.TURN, dict(n=s.tally())), "sourced")
            if not gold: s.play("extra time, second half", 105, last(106, 120, 0), per(106, 120))
        else: s.say("m", s.fixed("end"), "sourced"); s.block(bas(d["ft"]))
        if d["pens"]: s.shootout()
        elif gold: s.say("m", "And that is the end! The next goal ends it, that is the rule. There is no kick-off any more!", "sourced")
        elif et: s.say("m", s.fixed("end"), "sourced")
        s.block(bas(d["end"])); s.summary(); return s.export()

    def shootout(s):
        d = s.f; a, c = [t["code"] for t in s.t]; s.now += .5; t0 = s.now; sc = collections.Counter(); taken = collections.Counter(); K = d["pens"]
        s.say("m", f"One hundred and twenty minutes, and nothing to separate them. {s.tally()}. It is penalties.", "sourced"); s.say("s", s.choose(Q.PENS, {}), "opinion")
        gk = {t["code"]: s.pitch(i, 120)["gk"] for i, t in enumerate(s.t)}; walk = s.rng.sample(Q.WALK, len(Q.WALK)); good = sorted(s.rng.sample(Q.GOOD, len(Q.GOOD)), key=lambda t: B.USED[t]); g = 0; over = iter(["Over the bar! He has put it over!", "Over! It is still rising!", "Too high! It is over the bar!", "Over! Into the crowd!"])
        for i, (code, p, n, ok, out, why) in enumerate(K):
            taken[code] += 1; opp = next(k for k in s.name if k != code); s.now += .8; dead = i == len(K) - 1
            s.say("m", f"{s.name[code]}{' first' if i == 0 else ''}. " + (walk[i % len(walk)] if i else "{p} has the first one.").format(p=p, n=num(n)), "sourced", gap=1.6); sc[code] += ok
            if ok: res = f"He scores! {s.name[code]} have won it!" if dead else good[g % len(good)]; g += 1; B.USED[res] += 1
            else: res = {"save": "Saved! {k} saves it!", "over": next(over) if out == "over" else "", "wide": "Wide! It is wide!", "post": "Off the post! It is off the post!", "bar": "Against the bar! No goal!"}[out].format(k=gk[opp]) + (f" {s.name[opp]} have won it!" if dead else "")
            st, _ = s.say("m", res, "sourced"); s.events.append(dict(t=round(st, 2), type="shoot-out kick", skill=["penalty"], team=code, player=p, number=n, scored=bool(ok), detail=dict(save="saved", over="over the bar", wide="wide", post="off the post", bar="off the crossbar").get(out, "scored"), tally={a: sc[a], c: sc[c]}))
            if why: s.say("s", why, "opinion")
            if not dead: s.say("m", f"{s.name[a]} {nil(sc[a])}, {s.name[c]} {nil(sc[c])}." if sc[a] != sc[c] else (f"{cap(num(sc[a]))} each." if sc[a] else "Still nobody has scored."), "sourced")
        s.pens = dict(sc); s.periods.append(dict(name="shoot-out", start=round(t0, 2), end=round(s.now, 2)))

    def summary(s):
        s.now += .8; ev = sorted((e for e in s.events if e["type"] == "goal"), key=lambda e: e["clock_t"])
        for t in s.t:
            g = [e for e in ev if e["team"] == t["code"]]; by = collections.OrderedDict()
            for e in g: by.setdefault(e["player"] + (", own goal" if e["own_goal"] else ""), []).append(int(e["minute"].split("+")[0]))
            if g: s.say("m", f"{'Goals' if len(g) > 1 else 'The goal'} for {t['team']}. " + ". ".join(f"{p}, {', '.join(num(q) for q in L[:-1]) + ' and ' if len(L) > 1 else ''}{num(L[-1])}" for p, L in by.items()) + ".", "sourced")
        cols = [c for _, _, _, c, _ in s.cards]; yel, red = sum("yellow" in c for c in cols), sum("red" in c for c in cols)
        if s.y >= 1970 and cols: s.say("m", s.choose(Q.BOOK, dict(n=f"{num(yel)} yellow card{'s' * (yel != 1)}" + (f" and {num(red)} red" if red else ""))), "sourced")
        s.block([(v, t, "sourced") for v, t in s.f.get("last", [])])
        s.say("s", s.choose(Q.NOTE, {}), "sourced"); s.say("m", s.choose(Q.OUT, {}), "opinion"); s.now += 3

    def export(s):
        d, m = s.f, s.m; a, c = s.t; s.events.sort(key=lambda e: e["t"]); g = GROUNDS[m["ground"]]; title = d["title"]
        desc = (f"{a['team']} against {c['team']}, {asc(m['venue'])}, {m['city']}, {datetime.date.fromisoformat(m['date']):%d %B %Y}. The whole match, minute by minute, re-enacted by stick figures.\n"
                "Goals, chances, bookings and substitutions follow the match record. The passing in between is simulated. No broadcast footage or commentary is used. Voices are AI-generated. "
                "Unofficial fan animation, not connected with any club, league or federation.")
        return dict(title=title, thumbnail_text=d["thumb"], description=desc, fictional=False, year=s.y, key=s.y.key, length_s=round(s.now, 1), teams=[a["team"], c["team"]],
            info=dict(date=m["date"], kick_off=d["time"], venue=m["venue"], stadium={k: v for k, v in g.items()}, city=m["city"], country=g["country"], attendance=int(d["att"]) if d.get("att") else None, referee=d["ref"], conditions=d.get("weather", ""), caution=d.get("caution", ""), coaches={t["code"]: t["coach"] for t in s.t}, sources=d.get("sources", "")),
            result_after_match=dict(score=s.score, penalties=getattr(s, "pens", None), winner=m["winner"]), periods=s.periods, events=s.events, lines=s.lines,
            **({"leaves": [dict(t=round(next(e["t"] for e in s.events if e["type"] == "injury" and int(str(e["minute"]).split("+")[0]) == mi) + 9, 2), team=c, player=p) for mi, c, p in s.leaves]} if s.leaves else {}))


ONES = {0: "", 15: "quarter past ", 30: "half past ", 45: "quarter to "}
# more words for the fixed moments: a hundred films need more than twenty-three did
for _k, _v in dict(
    kick=["The whistle. There it goes. Hold on to your hats.", "One touch, two touches, and the match is alive.", "He puts the whistle to his lips, he lets us wait for a second, and off we go.", "Somebody has to start. There. They have started.", "The ball is rolling. Nothing else matters for the next ninety minutes.", "Hands out of your pockets. It begins.", "The circle is clear, the referee nods, and here is the first pass.", "That was the whistle. Now nobody can talk his way out of it.", "The last handshakes, the last deep breaths, and there it goes.", "Clocks on zero. Boots on the grass. Go.", "Sit down, please, those in front. It has started.", "And now it is quiet for one second. And now it is not."],
    end=["Three blasts. That was it.", "The referee has both arms up. It is finished!", "He looks at his watch once more, and he ends it!", "There it is, the last whistle of the match!", "Finished! Nobody kicks another ball today!", "And now he blows! It is over!", "The ball is in the air, and the whistle comes! Over!", "He points to the middle. That was all!", "Done! The clock has nothing left!", "One long whistle, and they stop running!", "That was the last kick. The referee ends it!", "He has blown! He has blown! It is over!"],
    back=["The break is over. They come up the steps again.", "New half, same people. Here we go.", "The tea is finished, and the ball is back in the middle.", "Second half. Forget the first one.", "They are all back, and nobody has changed his mind.", "The whistle again. Part two."],
    half=["He sends them in. {tally}.", "The first half is in the book. {tally}.", "Time for a cup of tea. {tally}.", "And in they go, some faster than others. {tally}.", "That is it for the first half. {tally}.", "The whistle, and everybody breathes out. {tally}."]).items():
    B.P.FIX[_k] = B.P.FIX[_k] + _v


def CLOCK(t):
    h, m = map(int, t.split(":")); part = "in the evening" if h >= 18 else "in the afternoon" if h >= 12 else "in the morning"; k = h + (m == 45)
    w = num((k - 1) % 12 + 1); return f"{ONES[m]}{w} {part}" if m in ONES else f"{num(m)} minutes past {num((h - 1) % 12 + 1)} {part}"


def record(d):
    "what the engine needs to know about the match"
    if d["ref"].strip() == "?": d["ref"] = NOREF
    T = sorted(d["teams"], key=lambda t: t["team"]); w = d["winner"]; l = next(t["team"] for t in T if t["team"] != w); y = Film(d["key"], int(d["date"][:4])); g = GROUNDS[d["ground"]]; goals = []
    kits = {("winner" if t["team"] == w else "runner_up"): t["kit"] for t in T}
    m = dict(year=int(y), key=d["key"], comp=d["comp"], date=d["date"], winner=w, runner_up=l, codes=[t["code"] for t in sorted(T, key=lambda t: t["team"] != w)], extra_time=bool(d["pens"]) or any(e["m"] > 90 for e in d["ev"]), venue=g["name"], city=g["city"], country=g["country"],
             home=None if d.get("home", "-") == "-" else d["home"], ground=d["ground"], light=d["light"], ball=d.get("ball", "modern"), shirt_numbers=d.get("numbers", "yes") == "yes", cup=d.get("cup", "yes") == "yes", kits=kits, kit_status=d.get("kits", "traditional"))
    if d.get("agg"): m["agg"] = [int(q) for q in d["agg"].split("-")]
    if d.get("through"): m["through"] = d["through"]
    for q in ("party", "note"):  # who celebrates when it is not the winner of the match; one line under the final score
        if d.get(q): m[q] = d[q]
    if d.get("banner"): m["banner"] = d["banner"]  # what stands on the wall at the end, instead of CHAMPIONS
    return y, m, T


def main(only):
    files = sorted(glob.glob(f"{ROOT}/films/[0-9][0-9][0-9].txt")); out = {}; bad = 0
    for y in sorted(B.FIN): B.Match(y).build()  # counts how often every wording has been heard already
    for p in files:
        d = read(p); y, m, T = record(d); X.CARDS[y] = d["cards"]; B.FIN[y] = {**m, "goals": []}; B.LINEUPS[y] = T; B.R.BASIC[y] = (d["time"], 0, d["ref"], "", "", "", "", "", ""); B.MOOD[y] = d.get("mood", "").split(); X.TECH[y] = []
        for t in T: B.ADJ[t["team"]] = t["team"]
        if d.get("mark"): X.MARK[y] = dict(q.strip().split(" by ")[::-1] for q in d["mark"].split(";"))
        had = B.USED.copy(); mt = Match(y, d); s = mt.build()
        old_ = f"{ROOT}/matches/{y.key}/script.json"
        if d.get("done") and os.path.exists(old_):  # a finished film: count the sentences it really has, not those that would be chosen today
            for q in [q for q in B.USED if "{" not in q]: B.USED[q] = had[q]
            for l in json.load(open(old_, encoding="utf8"))["lines"]: B.USED[l["text"]] += 1
        for old, new in d["change"]:  # one sentence of this film said another way, and nothing else moves
            L = [l for l in s["lines"] if l["text"] == old]
            if len(L) != 1 or len(new) > len(old): print("CHANGE", y.key, len(L), old); bad += 1
            for l in L: l.update({q: new for q in ("text", "caption") if q in l})
        m["goals"] = mt.goals; m["score"] = [mt.score[c] for c in m["codes"]]
        g = GROUNDS[d["ground"]]; out[y.key] = dict(match=m, lineups=T, stadiums={**{k: g.get(k) for k in ("name", "city", "country", "opened", "capacity", "running_track", "roof", "source")}, "say": [d["ground_line"]], "word": re.sub(r"^the | Stadium$| Arena$", "", mt.stad)})
        k = y.key; os.makedirs(f"{ROOT}/matches/{k}", exist_ok=True)
        want = d.get("score")
        a, c = [t["code"] for t in T]; got = f"{mt.score[a]}-{mt.score[c]}"
        if want != got: print("SCORE", k, want, got); bad += 1
        if only and k[:3] not in only: continue
        if d.get("done") and os.path.exists(f"{ROOT}/matches/{k}/script.json"): continue  # this film is made: its words never change again
        json.dump(s, open(f"{ROOT}/matches/{k}/script.json", "w", encoding="utf8"), ensure_ascii=False, indent=1); open(f"{ROOT}/matches/{k}/script.md", "w", encoding="utf8").write(B.markdown(s)); open(f"{ROOT}/matches/{k}/read.txt", "w", encoding="utf8").write("\n".join(l["text"] for l in s["lines"]) + "\n")
        L = s["lines"]; talk = sum(l["end"] - l["start"] for l in L); sim = sum(l["basis"] == "simulated" for l in L)
        real = sum(e["type"] not in ("law", "background") for e in s["events"]); P_ = [(l["text"], q) for l in L for q in check_script.problems(l["text"])]
        P_ += [("title", q) for q in namegate.names(d["title"] + ". " + d["thumb"])] + [(l["text"], q) for l in L for q in namegate.names(l["text"])]; bad += len(P_)
        kick = s["periods"][0]["start"]; early = [l["text"] for l in L if l["end"] < kick and re.search(d.get("never", "$^"), l["text"])]
        print(k, f"{s['length_s'] / 60:.1f} min, {len(L)} lines, {sum(len(l['text'].split()) for l in L)} words, talk {talk / s['length_s']:.0%}, simulated {sim / len(L):.0%}, {real} real events, longest gap {max(b['start'] - a['end'] for a, b in zip(L, L[1:])):.0f}s, title {len(d['title'])}", *([f"late {mt.late}"] if mt.late else []), *P_, *early, sep="\n   " if P_ or early else " ")
    json.dump(out, open(f"{ROOT}/films/films.json", "w", encoding="utf8"), ensure_ascii=False, indent=1)
    return bad


NOISY += sorted({t for M in (P, Q, B) for v in list(vars(M).values()) for t in _all(v) if len(t) < 400 and re.search(CROWDY, t)})

if __name__ == "__main__":
    sys.exit(1 if main({f"{int(a[:3]):03}" for a in sys.argv[1:]}) else 0)
