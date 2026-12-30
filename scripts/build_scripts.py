"""Build the full English commentary script of every final:  python3 scripts/build_scripts.py [year ...]

Writes matches/<year>/script.json (for the voice and the renderer), matches/<year>/script.md (to read) and matches/README.md.
Clock: one match minute lasts ten seconds of video. Every line carries a basis:
  sourced    a recorded fact (goal, chance, card, change, line-up, venue)
  opinion    the second voice talking about it
  simulated  linking play between recorded moments (ordinary passes and tackles only)
Rules: nothing about the result, the score or the cards is said before it happens; no commentator is ever named.
"""
import collections, datetime, itertools, json, os, random, re, sys, unicodedata
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, HERE)
import finals_research as R, stories_a, stories_b, match_extra as X, phrases as P, cues, namegate

FIN = json.load(open(f"{ROOT}/data/finals.json", encoding="utf8")); FIN = {m["year"]: m for m in (FIN if isinstance(FIN, list) else FIN["matches"])}
LINEUPS = {int(k): v for k, v in json.load(open(f"{ROOT}/data/lineups.json")).items()}
S = {**stories_a.S, **stories_b.S}
ROAD = json.load(open(f"{ROOT}/data/road.json", encoding="utf8"))
STADIUM = {int(k): v for k, v in json.load(open(f"{ROOT}/data/stadiums.json", encoding="utf8")).items()}
LAWS = json.load(open(f"{ROOT}/data/laws.json", encoding="utf8"))
SAME = 4  # a line without a name in it is used in this many videos at most
USED = collections.Counter()

ONES = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split()
def least(*a):
    "the wording that fewer videos have used so far"
    t = min(a, key=lambda q: USED[q]); USED[t] += 1; return t
TENS = "_ _ twenty thirty forty fifty sixty seventy eighty ninety".split()
def num(n):
    if n < 20: return ONES[n]
    if n < 100: return TENS[n // 10] + ("" if n % 10 == 0 else "-" + ONES[n % 10])
    if n < 1000: return ONES[n // 100] + " hundred" + ("" if n % 100 == 0 else " and " + num(n % 100))
    return num(n // 1000) + " thousand" + ("" if n % 1000 == 0 else (", " if n % 1000 > 99 else " and ") + num(n % 1000))
def ordinal(n):
    w = num(n); irr = dict(one="first", two="second", three="third", five="fifth", eight="eighth", nine="ninth", twelve="twelfth")
    head, sep, last = w.replace(" ", "~").rpartition("-") if "-" in w else (w.rpartition(" ")[0], " " if " " in w else "", w.rpartition(" ")[2])
    last = irr.get(last, last[:-1] + "ieth" if last.endswith("y") else last + "th")
    return (head + sep + last).replace("~", " ")
def year_words(y):
    if y == 2000: return "two thousand"
    if 2000 < y < 2010: return "two thousand and " + num(y - 2000)
    return num(y // 100) + " " + num(y % 100)
def asc(s): return unicodedata.normalize("NFKD", s.replace("ø", "o").replace("đ", "d")).encode("ascii", "ignore").decode()
def cap(s): return s[:1].upper() + s[1:]
def nil(n): return "nil" if n == 0 else num(n)
def dur(t, v): return (0.24 + .0568 * len(t) if v == "main" else .0572 * len(t) + .055 * sum(t.count(c) for c in ".!?,"))

SHAPE = {(1970, "ITA"): "4-3-3", (1982, "ITA"): "5-3-2", (1982, "FRG"): "4-3-3", (1986, "FRG"): "4-4-2", (1990, "ARG"): "4-4-2", (2002, "GER"): "3-5-2",
         (1950, "BRA"): "2-3-5", (1954, "FRG"): "3-2-5", (1954, "HUN"): "3-2-5"}
ASSUMED = set(SHAPE) - {(1950, "BRA"), (1954, "FRG"), (1954, "HUN")}
KICK = {1962: "half past two in the afternoon", 1930: "the afternoon", 1934: "the afternoon", 1938: "the afternoon", 1950: "the afternoon", 1954: "the afternoon",
        1958: "the afternoon", 1974: "the afternoon", 1978: "the afternoon"}
CLOCK = {"12:00": "twelve noon", "12:30": "half past twelve", "15:00": "three in the afternoon", "16:00": "four in the afternoon", "18:00": "six in the evening",
         "20:00": "eight in the evening", "20:30": "half past eight in the evening", "21:00": "nine in the evening"}
WEATHER = {1930: "It is daylight, it is winter in this part of the world, and the place is packed.", 1934: "Daylight, no floodlights, and not an empty step anywhere.",
 1938: "A clear summer afternoon light, and a full house.", 1950: "Daylight, a dry pitch, and more people than you have ever seen in one place.",
 1954: "You can see the water on the grass from up here.", 1958: "Daylight, and the grass looks as if it might still be a little wet.",
 1962: "The sky is clear and the sun is strong, and low.", 1966: "Grey clouds, a few showers, about twenty degrees.", 1970: "Bright sun, midday heat, and thin air.",
 1974: "Daylight, a big open stadium, and a running track around the pitch.", 1978: "Daylight, and the air is full of paper.", 1982: "A warm evening, and the floodlights will take over before the end.",
 1986: "The sun is right overhead, so nobody has a shadow.", 1990: "The floodlights are on, and the noise is already fierce.", 1994: "Bright sun, no roof, and nowhere to hide from it.",
 1998: "It is still light now, and it will be dark by the second half.", 2002: "Floodlights, very humid, and a little rain in the air.", 2006: "Still daylight, and the floodlights are warming up.",
 2010: "It is winter here. Fourteen degrees, under the floodlights, and you cannot hear yourself for the horns.", 2014: "Fair weather, about twenty-three degrees.",
 2018: "Partly cloudy now, but there is thunder around.", 2022: "Twenty-two degrees, under the lights, just about perfect.", 2026: "Twenty-seven degrees, fair skies, a proper summer afternoon."}
MOOD = {1954: ["rain"], 1962: ["sun"], 1970: ["heat", "altitude"], 1978: ["paper"], 1986: ["heat", "altitude"], 1994: ["heat"], 1982: ["night"], 1990: ["night"], 1998: ["night"],
        2002: ["night"], 2010: ["night"], 2022: ["night"]}
SKIP_SUB = {(1970, "Rivera")}
# stoppage minutes of stories whose minute alone is not enough
ADD = {(2014, 45, "woodwork"): 1, (2014, 120, "free kick"): 2, (2022, 120, "save"): 3, (2022, 90, "save"): 4, (2026, 90, "red"): 3, (1998, 90, "woodwork"): 1, (1998, 90, "goal"): 3,
       (1998, 45, "goal"): 1, (2002, 45, "save"): 1, (2026, 120, "chance"): 1}
COLOUR = [("white", 0xffffff), ("sky blue", 0x8fc4ea), ("black", 0x17171d), ("blue", 0x2457b8), ("blue", 0x1d4fa8), ("blue", 0x1f3f94), ("navy", 0x16224f), ("red", 0xd3202e),
          ("dark red", 0x8e1b2b), ("yellow", 0xffd91f), ("orange", 0xf26a1b), ("green", 0x1f8a55), ("green", 0x1f7a44), ("grey", 0x8a8d94), ("blue", 0x1d3f8f), ("blue", 0x1d3b8c)]
def colour(h):
    a = int(h[1:], 16); d = lambda c: sum(((a >> s & 255) - (c >> s & 255)) ** 2 for s in (0, 8, 16))
    return min(COLOUR, key=lambda c: d(c[1]))[0]


ADJ = {"Argentina": "Argentine", "Uruguay": "Uruguayan", "Czechoslovakia": "Czechoslovak", "Italy": "Italian", "Hungary": "Hungarian", "Brazil": "Brazilian", "West Germany": "German", "Germany": "German",
       "Sweden": "Swedish", "England": "English", "Netherlands": "Dutch", "France": "French", "Spain": "Spanish", "Croatia": "Croatian"}
def the(t):
    """'Netherlands are' -> 'the Netherlands are', but leave a bare score ('Netherlands one') alone."""
    return re.sub(r"(?<![Tt]he )\bNetherlands\b(?! (?:nil|one|two|three|four)\b)", "the Netherlands", t)


class Match:
    def __init__(s, y):
        s.y, s.m, s.rng = y, FIN[y], random.Random(y)
        s.t = sorted(LINEUPS[y], key=lambda t: t["team"]); s.name = {t["code"]: t["team"] for t in s.t}; s.code = {v: k for k, v in s.name.items()}
        s.lines, s.events, s.periods, s.used = [], [], [], set()
        s.score = {t["code"]: 0 for t in s.t}; s.num = {(t["code"], p["name"]): p["number"] for t in s.t for p in t["starters"] + t["subs"]}
        s.cards = X.CARDS.get(y, []); s.now = 1.0; s.country = "West Germany" if y == 1974 else s.m["country"]; v = asc(s.m["venue"].split(",")[0]); s.stad = ("" if v in ("Soccer City", "Wembley", "MetLife Stadium") else "the ") + v; s.ref = R.BASIC[y][2].partition(" (")[0].split()[-1]; s.phase = ""; s.poss = s.rng.randrange(2); s.late = []

    # --- writing lines
    def say(s, v, text, basis, at=None, gap=.35, **k):
        text = re.sub(r"([.!?] )the Netherlands", r"\1The Netherlands", cap(the(text.strip()))); st = max(s.now, at or 0); en = st + dur(text, {"m": "main", "s": "second"}[v])
        if basis == "simulated": k = {**cues.line(text, {n: c for c, n in s.num}), **k}
        s.lines.append(dict(id=f"l{len(s.lines) + 1:03}", voice={"m": "main", "s": "second"}[v], start=round(st, 2), end=round(en, 2), text=text, caption=text, basis=basis, **k)); s.now = en + gap
        return st, en
    def block(s, items, gap=.35, **k):
        for v, t, b in items: s.say(v, t, b, gap=gap, **k)
    @staticmethod
    def length(items, gap=.35): return sum(dur(the(t), {"m": "main", "s": "second"}[v]) + gap for v, t, _ in items)

    # --- who is on the pitch
    def pitch(s, i, minute):
        t = s.t[i]; c = t["code"]; form = SHAPE.get((s.y, c), t["formation"]); d = [int(n) for n in re.match(r"[\d-]+", form)[0].split("-")]
        xi = [p["name"] for p in t["starters"]]
        for p in t["subs"]:
            if float(str(p["on"]).split("+")[0]) <= minute and p["for"] in xi: xi[xi.index(p["for"])] = p["name"]
        off = {p for mi, cc, p, col, _ in s.cards if cc == c and "red" in col and int(mi.split("+")[0]) <= minute} | {p for mi, cc, p in getattr(s, "leaves", []) if cc == c and mi <= minute}
        f0 = 1 + d[0]; f1 = 11 - d[-1] - (d[-2] if len(d) > 3 else 0)
        g = lambda a, b: [p for p in xi[a:b] if p not in off]
        mid = g(f0, f1) or g(f0, 11); return dict(gk=xi[0], D=g(1, f0), M=mid if len(mid) > 1 else mid + g(1, f0)[-1:], F=g(f1, 11) if len(g(f1, 11)) > 1 else g(f1, 11) + mid[-1:])
    def slots(s, minute):
        a, b = s.pitch(s.poss, minute), s.pitch(1 - s.poss, minute); r = s.rng
        d, d2 = r.sample(a["D"], 2) if len(a["D"]) > 1 else a["D"] * 2; m, m2 = r.sample(a["M"], 2); f, f2 = r.sample(a["F"], 2)
        od = r.choice(b["D"]); mk = X.MARK.get(s.y, {})
        for star in (f, f2):
            if mk.get(star) in b["D"] + b["M"]: od = mk[star]
        O = s.t[1 - s.poss]["team"]; return dict(T=s.t[s.poss]["team"], O=O, OA=ADJ[O], gk=a["gk"], d=d, d2=d2, m=m, m2=m2, f=f, f2=f2, od=od, om=r.choice([p for p in b["M"] if p != od] or b["M"]), of=r.choice(b["F"]), ref=s.ref, stad=cap(s.stad), coT=s.coach(s.poss), coO=s.coach(1 - s.poss), **{"n" + k: (f", number {num(n)}," if (n := s.num.get((s.t[s.poss]["code"], v))) else ",") for k, v in dict(d=d, d2=d2, m=m, f=f, f2=f2).items()})
    def coach(s, i): return s.t[i]["coach"].split(" (")[0].split(" / ")[0]
    def eff(s, c): return s.score[c]  # the score that matters: films of two-legged ties add the first match
    warp = ()  # (period 1 to 4, from minute, to minute, seconds of film for a minute instead of 10)

    def sec(s, per, first, m):
        "seconds of film from the start of a period to minute m"
        return (m - first) * 10 + sum((min(m, b) - max(a, first)) * (r - 10) for p, a, b, r in s.warp if p == per and m > a)

    def cond(s, tag, sl, minute):
        """Does the state of the match allow this line? The tags are explained in phrases.py."""
        a, b = s.t[s.poss]["code"], s.t[1 - s.poss]["code"]; x, z = s.eff(a), s.eff(b); goals = [e for e in s.events if e["type"] == "goal"]
        done = {e["player"] for e in goals if not e["own_goal"]}; on = {p["name"] for t in s.t for p in t["starters"]}
        return {"nil": not goals, "level": x == z, "lead": x != z, "one": 0 < abs(x - z) <= 1, "two+": abs(x - z) > 1, "fresh": bool(goals) and s.now - goals[-1]["t"] < 80,
                "early": minute <= 30, "on": minute > 20, "mid": 20 < minute <= 70, "late": minute > 70, "open": minute < 60 or (x >= z and minute < 90),
                "T_ok": x >= z, "O_ok": z >= x, "T_up": x > z, "O_up": z > x, "T_dn": x < z, "O_dn": z < x, "T_clean": not s.score[b], "O_clean": not s.score[a],
                "f_dry": sl["f"] not in done, "f2_dry": sl["f2"] not in done, "f_scored": sl["f"] in done, "f2_scored": sl["f2"] in done, "f_long": sl["f"] in on and minute >= 25,
                "break": s.phase == "first" and minute < 45, "leather": s.m["ball"] == "leather", "nosub": s.y < 1970, "busy": len(s.cards) >= 5, "not50": s.y != 1950, "pens": s.y >= 1982}[tag]
    def pick(s, bank, sl, minute):
        """The least used line that fits this moment of the match and has not been heard in this video."""
        o = []
        for t in bank:
            c, _, body = t.rpartition("| "); lim = 99 if "{" in body else SAME
            if t not in s.used and USED[t] < lim and all(s.cond(k, sl, minute) for k in c.split("&") if c): o.append((t, body))
        if not o: return None
        lo = min(USED[t] for t, _ in o); t, body = s.rng.choice([q for q in o if USED[q[0]] <= lo + 1]); s.used.add(t); USED[t] += 1
        return body.format(**sl)
    def fixed(s, key, **k):
        bank = P.FIX_OLD[key] if key in P.FIX_OLD and s.y < 1970 else P.FIX[key]; t = min(bank, key=lambda x: USED[x]); USED[t] += 1; return t.format(**k)

    def linking(s, minute, room):
        """One spell of ordinary play that fits in `room` seconds, or nothing."""
        sl = s.slots(max(1, minute)); r = s.rng; a, b = s.t[0]["code"], s.t[1]["code"]; lead = s.eff(a) - s.eff(b)
        sl["L"], sl["B"] = (s.name[a], s.name[b]) if lead > 0 else (s.name[b], s.name[a]); sl["LA"] = ADJ[sl["L"]]
        kinds = [["S", "M", "E", "R"], ["S", "E", "R"], ["M", "E", "R"], ["R"], ["S", "M", "E"], ["R", "S", "E"], ["R"]]; r.shuffle(kinds)
        for ks in kinds:
            if room < {4: 13, 3: 9.5, 1: 5}[len(ks)]: continue
            out = []
            for k in ks:
                if k == "R":
                    ctx = "extra" if s.phase == "extra" else "level_late" if not lead and minute > 70 else "level_early" if not lead and minute > 12 else "lead_late" if lead and minute > 70 else "lead_early" if lead else None
                    ex = (P.CTX[ctx] if ctx else []) + [t for k2 in MOOD.get(s.y, []) for t in P.CTX[k2]]
                    t = (r.random() < .35 and s.pick(ex, sl, minute)) or s.pick(P.REM, sl, minute); out.append(("s", t, "opinion"))
                else: out.append(("m", s.pick({"S": P.START, "M": P.MID, "E": P.END}[k], sl, minute), "simulated"))
                if out[-1][1] is None: out.pop()
            if out and s.length(out, .3) + .3 <= room:
                if "E" in ks: s.poss = 1 - s.poss
                return out
        return None

    # --- one period of play
    def play(s, label, first, last, blocks):
        s.phase = label.split()[0]; t0 = s.now + .6; s.now = t0 + .2; per = len(s.periods) + 1; clock = lambda m: t0 + s.sec(per, first, m); end = clock(last)
        s.periods.append(dict(name=label, start=round(t0, 2), end=round(end, 2), clock_from=first, clock_to=last, **({"warp": w} if (w := [q[1:] for q in s.warp if q[0] == per]) else {})))
        q = sorted(blocks, key=lambda b: (b["m"], b["pri"])); later = []
        while q or later:
            nxt = next((b for b in q if b["pri"] == 1), None); goal_at = clock(nxt["m"]) - s.length(nxt["lead"]) - .3 if nxt else end + 60
            # overdue small items first, if they fit before the next goal
            b = None
            for c in later:
                if s.now + s.length(c["lead"] + c["body"]) < goal_at - .3: b = c; later.remove(c); break
            if b is None:
                if not q:
                    if later: b = later.pop(0)
                    else: break
                else:
                    b = q.pop(0)
                    if b["pri"] != 1:
                        st = max(s.now, clock(b["m"]) - s.length(b["lead"]) - .3)
                        if st + s.length(b["lead"] + b["body"]) > goal_at: later.append(b); continue
            want = clock(b["m"]) - s.length(b["lead"]) - .3
            s.fill(want, first, t0)
            s.now = max(s.now, want, t0 + .2)
            s.block(b["lead"]); ev = b.get("event"); hit = max(clock(b["m"]), s.now - .2)
            if ev:
                sig = cues.signal(ev, s.y); s.events.append(dict(t=round(hit, 2), clock_t=round(clock(b["m"]), 2), **ev, **({"signal": sig} if sig else {})))
                if hit - clock(b["m"]) > 4: s.late.append((ev["type"], ev["minute"], round(hit - clock(b["m"]), 1)))
            if b["pri"] == 1: s.now = max(s.now, clock(b["m"]) + .1)
            if b.get("goal"): s.goal(b, q, clock, later)
            else: s.block(b["body"], **({"law": ev["law"]} if ev and "law" in ev else {}))
            s.now += s.rng.uniform(.6, 1.6)
        s.fill(end - .5, first, t0); s.now = max(s.now, end)
        s.periods[-1]["end"] = round(s.now, 2)

    def fill(s, until, first, t0):
        while True:
            pause = s.rng.uniform(1.0, 2.8); room = until - s.now - pause
            if room < 5: return
            o = s.linking(next((m for m in range(first, first + 70) if t0 + s.sec(len(s.periods), first, m + 1) > s.now), first) if s.warp else first + (s.now - t0) / 10, room)
            if not o: return
            s.now += pause; s.block(o, .3)

    def goal(s, b, q, clock, later):
        g = b["goal"]; s.score[g["for"]] += 1
        nxt = next((c for c in q if c["pri"] == 1), None); limit = clock(nxt["m"]) - s.length(nxt["lead"]) - .4 if nxt else 1e9
        a, c = [t["code"] for t in s.t]; who = g["player"]; n = s.num.get((g["by"], who))
        x, z = s.score[a], s.score[c]
        tally = f"{s.name[a]} {nil(x)}, {s.name[c]} {nil(z)}." if x != z else f"It is {num(x)} each."
        s.events[-1]["score"] = {a: x, c: z}
        recap = ("m", f"{who}, {'number ' + num(n) + ', ' if n else ''}in the {g['when']}. {tally}" if not g["own"] else f"An own goal by {who}, number {num(n)}, in the {g['when']}. {tally}", "sourced")
        tech = ("s", X.TECH[s.y][g["i"]][1], "opinion")
        for it in b["body"][:1]: s.block([it])
        for it in b["body"][1:] + [recap, tech]:
            if s.now + s.length([it]) <= limit: s.block([it])
            elif it is tech: later.append(dict(m=b["m"], pri=3, lead=[], body=[("s", f"Can we go back to the goal from {who} for a second? " + it[1], "opinion")]))

    # --- before the match
    def opening(s):
        y, m = s.y, s.m; a, b = s.t; r = R.BASIC[y]; d = datetime.date.fromisoformat(m["date"])
        s.block([(v, t, "sourced") for v, t in X.REPLACE_PRE.get(y, S[y]["pre"])[:2]])
        s.say("m", f"Welcome to {m['city']}, {s.country}, and to {s.stad}. It is {d:%A}, the {ordinal(d.day)} of {d:%B}, {year_words(y)}.".replace("the the", "the"), "sourced")
        s.say("m", STADIUM[y]["say"][0], "sourced")
        k = CLOCK.get(r[0]); s.say("m", (f"Kick-off is at {k}, local time. " if k else f"Kick-off is at {KICK[y]}, local time. " if y == 1962 else "We kick off in the afternoon. ") + f"The official attendance is {num(r[1])}.", "sourced")
        s.say("s", WEATHER[y], "sourced"); s.block([(v, t, "sourced") for v, t in X.REPLACE_PRE.get(y, S[y]["pre"])[2:] + [l for e in X.EXTRA[y] if e[0] == 0 for l in e[3]]])
        s.say("m", f"{a['team']} against {b['team']}. Let us meet the teams.", "sourced")
        for i, t in enumerate(s.t):
            c = t["code"]; d_ = [int(n) for n in re.match(r"[\d-]+", SHAPE.get((y, c), t["formation"]))[0].split("-")]
            coach = t["coach"].split(" (")[0].replace(" / ", " and "); s.say("m", f"{t['team']} first. The coach is {coach}." if not i and " and " not in coach else f"{t['team']}{' first' if not i else ''}, coached by {coach}.", "sourced")
            if i == 0 and not t["starters"][0]["number"]: s.say("s", "And there are no numbers on the shirts yet, so you will have to know your players.", "sourced")
            one = lambda p: f"{num(p['number'])}, {'the captain, ' if p.get('captain') else ''}{p['name']}" if p["number"] else p["name"] + (", the captain," if p.get("captain") else "")
            xi = t["starters"]; s.say("m", f"In goal, {'number ' if xi[0]['number'] else ''}{one(xi[0]).rstrip(',')}.", "sourced"); at = 1
            lab = ["In defence", "In midfield", "Up front"] if len(d_) == 3 else ["In defence", "In midfield", "Ahead of them", "And up front"]
            for l, n in zip(lab, d_):
                ps = xi[at:at + n]; at += n
                s.say("m", f"{l}, " + (". ".join(cap(one(p)) if j else one(p) for j, p in enumerate(ps)) if ps[0]["number"] else ", ".join(one(p).rstrip(",") for p in ps[:-1]) + (", and " if n > 1 and ps[-2].get("captain") else " and " if n > 1 else "") + one(ps[-1]).rstrip(",")) + ".", "sourced")
            if (y, c) not in ASSUMED and re.fullmatch(r"[\d-]+", t["formation"]): s.say("s", f"So that is a {' '.join(num(int(n)) for n in t['formation'].split('-'))} for {t['team']}.", "sourced")
        if m["kit_status"] in ("sourced", "traditional"):
            for t in s.t:
                kt = m["kits"]["winner" if t["team"] == m["winner"] else "runner_up"]
                sh = (f"{colour(kt['shirt'])} and {colour(kt['shirt2'])} {'checks' if kt['pattern'] == 'checks' else 'stripes'}" if kt.get("pattern") in ("stripes", "checks") else colour(kt["shirt"]) + " shirts")
                s.say("m", f"{t['team']} are in {sh}.", "sourced")
        nm, _, na = r[2].partition(" ("); s.say("m", f"The referee is {nm}, from {na.rstrip(')')}.", "sourced"); s.say("m", s.fixed("kick"), "sourced"); s.now += .6

    def when(s, mi, add): return f"{ordinal(mi)} minute" + (" plus stoppage time" if add else "")

    def blocks(s):
        out = []; y = s.y; gi = 0; b = lambda t: [(v, x, "sourced" if v == "m" else "opinion") for v, x in t]
        for mi, kind, lead, lines in S[y]["ev"] + [e for e in X.EXTRA[y] if e[0]]:
            add = ADD.get((y, mi, kind), 0); k = dict(m=mi + add * 1.0, per=mi, pri=2, lead=[("m", lead, "sourced")] if lead else [], body=b(lines), event=dict(type=kind, minute=f"{mi}+{add}" if add else str(mi), **({"minute_estimated": True} if (y, mi) in X.APPROX else {})))
            if kind == "penalty": k["pri"] = 1
            if kind == "goal":
                g = s.m["goals"][gi]; assert g["minute"] == mi, (y, g, mi)
                own = bool(g.get("own_goal")); f = s.code[g["team"]]; by = f if not own else next(c for c in s.name if c != f)
                key = lambda n: asc(n).lower().split(); full = key(g["player"])
                pool = [n for (c, n) in s.num if c == by]; hit = [n for n in pool if key(n) == full] or [n for n in pool if key(n)[-1] in full] or [n for n in pool if key(n)[0] == full[0]]
                assert len(hit) == 1, (y, g["player"], hit)
                k.update(pri=1, goal={"for": f, "by": by, "player": hit[0], "own": own, "i": gi, "when": s.when(mi, add)})
                sk, foot = cues.goal(X.TECH[y][gi][0]); k["event"].update(skill=sk, foot=foot, team=f, player=hit[0], number=s.num[by, hit[0]], technique=X.TECH[y][gi][0], how=R.HOW[y][gi][1], penalty=bool(g.get("penalty")), own_goal=own, assist=g.get("assist")); gi += 1
            out.append(k)
        for mi, lines in X.FACTS.get(y, []): out.append(dict(m=mi, per=mi, pri=2, lead=[], body=[(v, t, "sourced") for v, t in lines], event=dict(type="background", minute=str(mi))))
        assert gi == len(s.m["goals"]), y
        s.place(out, s.laws(), s.road())
        first = True
        for mi, c, p, col, why in s.cards:
            base, _, ad = mi.partition("+"); base = int(base); ev = dict(type="card", minute=mi, team=c, player=p, number=s.num.get((c, p)), card=col)
            if why == "story":  # already told by hand: complete that event instead of adding another
                h = [k for k in out if k["per"] == base and k["event"]["type"] in ("yellow", "red") and "player" not in k["event"]]; assert h, (y, mi, p); h[0]["event"].update(ev); continue
            n = s.num.get((c, p)); T = s.name[c]; no = f"number {num(n)}, " if n else ""
            if col == "caution": txt = f"{p}, {no}has his name taken. There are no cards in {year_words(y)}, only the referee's notebook."
            else: txt = s.rng.choice([f"Yellow card for {p}, {no}{T}.", f"{p} goes into the book. Yellow card, {no}{T}.", f"The referee reaches for his pocket. It is yellow, for {p}, {no}{T}."])
            out.append(dict(m=base + int(ad or 0) + .02, per=base, pri=2, lead=[], body=[("m", txt, "sourced")] + ([("s", why, "sourced")] if why else []), event=ev))
        for t in s.t:
            groups = collections.OrderedDict()
            for p in t["subs"]:
                if (y, p["name"]) in SKIP_SUB: out.append(dict(m=84, per=84, pri=2, lead=[], body=[], event=dict(type="substitution", minute="84", team=t["code"], changes=[dict(on=p["name"], on_number=p["number"], off=p["for"])]))); continue
                groups.setdefault(str(p["on"]), []).append(p)
            for mi, ps in groups.items():
                base, _, ad = mi.partition("+"); base = int(base); parts = []
                for j, p in enumerate(ps):
                    n = p["number"]; parts.append(f"{'Number ' + num(n) + ', ' if n else ''}{p['name']}, comes on for {p['for']}" if n else f"{p['name']} comes on for {p['for']}")
                how = {46: "at half-time", 91: "at the start of extra time", 106: "at the break"}.get(base, "")
                txt = f"{'A change' if len(ps) == 1 else 'Changes'} for {t['team']}{' ' + how if how else ''}. " + ". ".join(map(cap, parts)) + "."
                out.append(dict(m=base + int(ad or 0) + .03, per=base, pri=2, lead=[], body=[("m", txt, "sourced")],
                                event=dict(type="substitution", minute=mi, team=t["code"], changes=[dict(on=p["name"], on_number=p["number"], off=p["for"], off_number=s.num.get((t["code"], p["for"]))) for p in ps])))
        return out

    def road(s):
        """Recorded facts for the quiet spells: how both teams got here and when they met before (data/road.json)."""
        y, r = s.y, s.rng; R_ = ROAD[str(y)]; told = " ".join(t for v, t in X.REPLACE_PRE.get(y, S[y]["pre"]) + [l for _, ls in X.FACTS.get(y, []) for l in ls] + [l for e in S[y]["ev"] + X.EXTRA[y] for l in e[3]] + S[y]["ht"])
        sc = lambda a, b: f"{nil(max(a, b))} {nil(min(a, b))}" if a != b else ("nil nil" if not a else f"{num(a)} each"); new = lambda m: m["opp"] not in told; out = []
        by = lambda a, b: f"by {num(max(a, b))} goal{'s' * (max(a, b) > 1)} to {nil(min(a, b))}"; semi = y not in (1950, 1974, 1978); quarter = semi and y not in (1930, 1982); one = lambda *a: r.choice(a)
        for t in [q["team"] for q in s.t]:
            g = [dict(m, opp=re.sub(r"^(United States|Republic of Ireland)$", r"the \1", m["opp"])) for m in R_["road"][t]]; f, l = g[0], g[-1]; mine = []
            semi_told = any("semi-final" in q and (t in q or "Both" in q) for q in re.split(r"[.!?]", told))
            if new(f):
                k = by(f["us"], f["them"])
                mine.append(one(f"{t} opened this tournament with a win over {f['opp']}, {k}.", f"First match of this World Cup for {t}, they beat {f['opp']} {k}.", f"It began well for {t}. {cap(f['opp'])}, beaten {k}.") if f["us"] > f["them"] else
                            one(f"{t} lost their first match here, to {f['opp']}, {k}. And look where they are now.", f"It is easy to forget that {f['opp']} beat {t} in the first match, {k}.") if f["us"] < f["them"] else
                            one(f"{t} started this tournament with a draw, {sc(f['us'], f['them'])}, against {f['opp']}.", f"Only a draw for {t} in their first match, {sc(f['us'], f['them'])}, with {f['opp']}."))
            if new(l) and l is not f and not semi_told:
                k = by(l["us"], l["them"]); w = "the semi-final" if semi else "their last match"
                mine.append(one(f"{t} beat {l['opp']} in {w}, {k}.", f"To get here, {t} had to go past {l['opp']}. They did it {k}.", f"{cap(l['opp'])} were the last team to try to stop {t}. They lost {k}.") if l["us"] > l["them"] else
                            f"{t} needed penalties to beat {l['opp']} in the semi-final. It was {sc(l['us'], l['them'])} after extra time." if semi else f"{t} drew their last match, {sc(l['us'], l['them'])}, with {l['opp']}.")
            if quarter and "quarter-final" not in told and new(g[-2]) and g[-2]["us"] > g[-2]["them"] and g[-2]["opp"] != l["opp"]: mine.append(f"In the quarter-final it was {g[-2]['opp']}, and {t} won it {by(g[-2]['us'], g[-2]['them'])}.")
            u, z = sum(m["us"] for m in g), sum(m["them"] for m in g); n = len(g); lost = [m for m in g if m["us"] < m["them"]]
            if "let in" not in told: mine.append(one(f"{cap(num(u))} goals in {num(n)} matches for {t} before today.", f"{t} have scored {num(u)} on the way here, and let in {num(z)}.", f"Before today {t} had played {num(n)} matches here, with {num(u)} goals for and {num(z)} against."))
            if all(m["us"] > m["them"] for m in g): mine.append(f"{t} have won every match they have played at this World Cup.")
            elif not lost: mine.append(f"Nobody has beaten {t} at this tournament yet.")
            elif len(lost) == 1 and new(lost[0]) and lost[0] is not f: mine.append(f"The only team to beat {t} on the way here was {lost[0]['opp']}, {by(lost[0]['us'], lost[0]['them'])}.")
            both_ok = all(m["us"] >= m["them"] for q in R_["road"].values() for m in q)
            if both_ok:
                mine = [q for q in mine if not q.startswith(("Nobody has beaten", f"{t} have won every"))]
                if t == s.t[0]["team"]: mine.insert(0, least("Neither of these two has lost a match at this tournament. After today, that changes for one of them.", "Two teams, and not one defeat between them at this World Cup.") if y != 1950 else "Two teams, and not one defeat between them at this World Cup.")
            r.shuffle(mine); out.append(mine[:5 if s.m["extra_time"] else 4])
        met = [m for m in R_["met"] if m["year"] != y]; both = []; a, b = [q["team"] for q in s.t]; ga, gb = a.replace("West ", ""), b.replace("West ", "")
        same = [m for m in R_["road"][a] if m["opp"] == b]; said = re.search(r"\bmet\b|rematch", told)
        if same and not said: both.append(f"They have met once already at this World Cup, and it finished {sc(same[0]['us'], same[0]['them'])}.")
        elif met and not same and not said:
            m = met[-1]; p, q = m["score"][ga], m["score"][gb]; W = "West " if 1950 <= m["year"] <= 1990 else ""; nm = lambda n: W + n if n == "Germany" else n
            both.append(f"The last time these two met at a World Cup was in {year_words(m['year'])}. " + (f"{nm(ga if p > q else gb)} won it {by(p, q)}." if p != q else f"It finished {sc(p, q)}."))
        elif not met and not same and y > 1930 and not said: both.append(one("These two have never met at a World Cup before today.", f"First meeting at a World Cup for {a} and {b}.", f"{a} and {b} have waited until now to meet at a World Cup."))
        old = [q for q in FIN.values() if q["year"] < y]
        for t in (a, b):
            k = [q["year"] for q in old if t.replace("West ", "") in (q["winner"].replace("West ", ""), q["runner_up"].replace("West ", ""))]; w = [q["year"] for q in old if q["winner"].replace("West ", "") == t.replace("West ", "")]
            if w and not re.search(r"world titles|World Cups|holders|won it|won this", told): both.append(f"{t} have won this trophy {'once before, in' if len(w) == 1 else ('twice' if len(w) == 2 else num(len(w)) + ' times') + ' before, most recently in'} {year_words(w[-1])}.")
            elif k and not w and y - k[-1] > 4 and "lost" not in told: both.append(f"{t} have been this close before, in {year_words(k[-1])}, and it got away from them.")
        q = [x for p in itertools.zip_longest(both, STADIUM[y]["say"][1:], *out) for x in p if x]
        return [(("s", "m")[i % 2], x) for i, x in enumerate(q)]
    def laws(s, want=3):
        """What the laws said in that year (data/laws.json): first the lines written for this final, then general ones, the least used first."""
        own, gen = [], []
        for r in LAWS:
            for a, b, v, t in r["say"]:
                if a <= s.y <= b: (own if a == b else gen).append((v, t, r["id"]))
        gen = [g for g in gen if USED[g[1]] < SAME]; s.rng.shuffle(gen); gen.sort(key=lambda g: USED[g[1]])
        o = own + gen[:max(0, want - len(own))]
        for g in o: USED[g[1]] += 1
        return o

    def place(s, out, laws, facts):
        """Spread the laws and the facts over the quiet minutes, away from everything that is on record."""
        n = len(laws) + len(facts); at = {round((i + .5) * n / len(laws)) for i in range(len(laws))} if laws else set(); L, F = list(laws), list(facts)
        facts = [L.pop(0) if L and (i in at or not F) else F.pop(0) if F else L.pop(0) for i in range(n)]
        busy = [k["m"] for k in out]; hi = getattr(s, "hi", 0) or (112 if s.m["extra_time"] else 86); free = [m for m in range(5, hi) if m not in (44, 45, 46, 47, 89, 90, 91, 104, 105, 106) and all(abs(m - b) >= 1.6 for b in busy)]
        for i, (v, x, *law) in enumerate(facts):
            want = 5 + (hi - 6) * (i + .5) / len(facts)
            if not free: break
            m = min(free, key=lambda q: abs(q - want)); free = [q for q in free if abs(q - m) >= 3]
            out.append(dict(m=m, per=m, pri=2, lead=[], body=[(v, x, "sourced")], event=dict(type="law", law=law[0], minute=str(m)) if law else dict(type="background", minute=str(m))))

    def tally(s):
        a, c = [t["code"] for t in s.t]; x, z = s.score[a], s.score[c]
        return f"{s.name[a]} {nil(x)}, {s.name[c]} {nil(z)}" if x != z or not x else f"{s.name[a]} {num(x)}, {s.name[c]} {num(z)}"

    def build(s):
        y = s.y; st = S[y]; s.opening(); bl = s.blocks()
        def period(lo, hi): return [b for b in bl if lo <= b["per"] <= hi]
        def length(lo, hi, base):
            top = max([b["m"] for b in period(lo, hi)] + [0]); return max(hi + base, int(top) + 1)
        base = 0 if y < 1974 else 1 if y < 1994 else 2
        s.play("first half", 0, length(0, 45, base), period(0, 45))
        s.say("m", s.fixed("half", tally=s.tally()), "sourced"); s.block([(v, t, "opinion") for v, t in st["ht"]]); s.now += 1.2
        s.say("m", s.fixed("back"), "sourced")
        s.play("second half", 45, length(46, 90, base), period(46, 90))
        et = s.m["extra_time"]
        if et:
            s.say("m", f"The whistle goes. Ninety minutes are up. {s.tally()}.", "sourced"); s.block([(v, t, "opinion" if v == "s" else "sourced") for v, t in st["ft"]]); s.now += 1
            s.play("extra time, first half", 90, length(91, 105, 0), period(91, 105))
            s.say("m", f"They change ends. No rest now, just a drink and a word. {s.tally()}.", "sourced")
            s.play("extra time, second half", 105, length(106, 120, 0), period(106, 120))
        else:
            s.say("m", s.fixed("end"), "sourced"); s.block([(v, t, "opinion" if v == "s" else "sourced") for v, t in st["ft"]])
        if y in R.PENS: s.shootout()
        elif et: s.say("m", s.fixed("end"), "sourced")
        s.block([(v, t, "opinion" if v == "s" else "sourced") for v, t in st["end"]]); s.summary()
        return s.export()

    def shootout(s):
        y = s.y; a, c = [t["code"] for t in s.t]; s.now += .5; t0 = s.now
        s.say("m", f"It is over after one hundred and twenty minutes, and it is still level. {s.tally()}. We are going to penalties.", "sourced")
        s.say("s", "Five each. No defenders, no team-mates, nobody to pass to. Just you, the ball and the goalkeeper.", "opinion")
        kicks = R.PENS[y][1]; full = {"ITA": "Italy", "BRA": "Brazil", "FRA": "France", "ARG": "Argentina"}; sc = collections.Counter(); taken = collections.Counter(); gk = {}
        for i, t in enumerate(s.t): gk[t["code"]] = s.pitch(i, 120)["gk"]
        walk = ["{p} is first. It is a very long walk.", "Now {p}.", "{p} puts the ball down, and steps back.", "It is {p}. The whole ground is holding its breath.", "Here is {p}, number {n}.", "{p} is next. Listen to the noise.", "{p} next. No hiding place out there.", "The next man is {p}, number {n}.", "{p}. Everything stops."]
        good = ["Scores! No doubt about it!", "In! He makes it look easy!", "He puts it away!", "Goal! Another one in!", "Yes! He scores!", "It is in the net!", "In it goes!", "That is a very good penalty!"]
        after = {("ITA", "Baresi"): "Three weeks after an operation, he has run for two hours. And now this. He is on his knees.", ("BRA", "Marcio Santos"): "Low to the right, and Pagliuca went the right way. Nobody has scored yet!",
                 ("ITA", "Albertini"): "Top corner. That is the answer after two misses.", ("BRA", "Romario"): "It touched the post on the way in. He will not care.", ("ITA", "Evani"): "High and in the middle, while the goalkeeper dived.",
                 ("BRA", "Branco"): "Bottom left corner. He did not try to break the net for once.", ("ITA", "Massaro"): "Down to his left, two hands on it. That is a huge save.", ("BRA", "Dunga"): "The captain, into the bottom corner. Now Italy must score.",
                 ("ITA", "Roberto Baggio"): "It is still going up. He is looking at the spot. I do not want to look at him.",
                 ("FRA", "Trezeguet"): "Onto the bar, down, and out! The same bar that helped Zidane, and this time it says no.", ("ITA", "Grosso"): "Not a star, not a striker. A left back. And he has just won the World Cup.",
                 ("FRA", "Coman"): "Martinez had been talking to him, walking about, taking his time. And then he saves it.", ("ARG", "Messi"): "He waited, and waited, and rolled it. In a shoot-out. His heart must beat once a minute.",
                 ("ARG", "Dybala"): "Straight down the middle! He came on in the last seconds to do exactly that.", ("FRA", "Tchouameni"): "Martinez threw the ball away before that kick, and made him go and wait. It worked.",
                 ("FRA", "Kolo Muani"): "And Martinez gets a yellow card for his little games. He does not mind one bit.", ("ARG", "Montiel"): "He gave away the penalty that brought us here. Look at him now, his shirt over his face."}
        for i, (code, p, ok, det) in enumerate(kicks):
            taken[code] += 1; n = s.num.get((code, p)); s.now += .8
            opp = next(k for k in s.name if k != code)
            s.say("m", (f"{full[code]} first. " if i == 0 else f"{full[code]}. ") + (walk[0] if i == 0 else walk[1 + (i * 3 + y) % 8]).format(p=p, n=num(n) if n else ""), "sourced", gap=1.6)
            last = i == len(kicks) - 1; sc[code] += ok
            res = (f"He scores! {full[code]} have won the World Cup on penalties!" if ok and last else good[(i * 3 + y) % len(good)] if ok else
                   f"Over the bar! Over the bar! {full[opp]} have won the World Cup!" if last else "Over the bar! He has put it over the bar!" if "over" in det else "Off the bar! He has missed!" if "crossbar" in det else "Wide! It is wide!" if "wide" in det else f"Saved! {gk[opp]} saves!")
            st, _ = s.say("m", res, "sourced"); s.events.append(dict(t=round(st, 2), type="shoot-out kick", skill=["penalty"], team=code, player=p, number=n, scored=bool(ok), detail=det, tally={a: sc[a], c: sc[c]}))
            if (code, p) in after: s.say("s", after[code, p], "opinion")
            if not last: s.say("m", f"{s.name[a]} {nil(sc[a])}, {s.name[c]} {nil(sc[c])}." if sc[a] != sc[c] else (f"{cap(num(sc[a]))} each." if sc[a] else "Still nobody has scored."), "sourced")
        s.pens = dict(sc); s.periods.append(dict(name="shoot-out", start=round(t0, 2), end=round(s.now, 2)))

    def summary(s):
        y = s.y; s.now += .8; ev = [e for e in s.events if e["type"] == "goal"]; ev.sort(key=lambda e: e["clock_t"])
        for t in s.t:
            g = [e for e in ev if e["team"] == t["code"]]
            if g:
                part = [f"{e['player']}{', own goal' if e['own_goal'] else ''}, {num(int(e['minute'].split('+')[0]))}" for e in g]
                s.say("m", f"The {ADJ[t['team']]} goals. " + ". ".join(part) + "." if len(g) > 1 else f"The {ADJ[t['team']]} goal. {part[0]}.", "sourced")
        cols = [c for _, _, _, c, _ in s.cards]
        if y >= 1970:
            yel = sum("yellow" in c for c in cols) + (y == 2022); red = sum("red" in c for c in cols)
            s.say("m", f"In the referee's notebook, {num(yel)} yellow card{'s' * (yel != 1)}" + (f" and {num(red)} red" if red else " and no red") + ".", "sourced")
        w = next(t for t in s.t if t["team"] == s.m["winner"]); s.say("m", f"{w['coach'].split(' (')[0]} is the coach of the champions, and {next(p['name'] for p in w['starters'] if p.get('captain'))} is their captain.", "sourced")
        s.say("s", s.fixed("note"), "sourced")
        s.say("m", s.fixed("out"), "opinion"); s.now += 3

    def export(s):
        y, m, r = s.y, s.m, R.BASIC[s.y]; a, c = s.t; title, thumb = X.TITLES[y]; tot = round(s.now, 1)
        s.events.sort(key=lambda e: e["t"]); s.events = [e for e in s.events]
        for n in [t["coach"] for t in s.t if t["coach"].split()[0] in namegate.ONE]:  # George Raynor: his first name is also that of a reading voice, so he is called Raynor
            for l in s.lines:
                l["text"] = l["caption"] = l["text"].replace(n, n.split()[-1])
        desc = (f"{a['team']} against {c['team']}, {asc(m['venue'])}, {m['city']}, {s.country}, {datetime.date.fromisoformat(m['date']):%d %B %Y}. The whole final, minute by minute, played by stick figures.\n"
                "Goals, chances, bookings and substitutions follow the match record. The passing in between is simulated. No broadcast footage or commentary is used. Voices are AI-generated.")
        return dict(title=title, thumbnail_text=thumb, description=desc, fictional=False, year=y, length_s=tot, teams=[a["team"], c["team"]],
            info=dict(date=m["date"], kick_off=r[0], venue=m["venue"], stadium={k: v for k, v in STADIUM[y].items() if k != "say"}, city=m["city"], country=s.country, attendance=r[1], referee=r[2], conditions=r[3], caution=r[7], coaches={t["code"]: t["coach"] for t in s.t}, sources=r[8]),
            result_after_match=dict(score=s.score, penalties=getattr(s, "pens", None), winner=m["winner"]), periods=s.periods, events=s.events, lines=s.lines)


def markdown(d):
    mm = lambda t: f"{int(t // 60):02}:{int(t % 60):02}"; o = [f"# {d['title']}", "", f"Video {mm(d['length_s'])} · {d['info']['venue']}, {d['info']['city']}, {d['info']['country']} · {d['info']['date']} · kick-off {d['info']['kick_off']} · referee {d['info']['referee']}",
        "", f"Thumbnail text: **{d['thumbnail_text']}**", "", "Only the time and the words. Who reads a line, and whether the play in it is simulated, stands in script.json. For any reading voice use read.txt: nothing in it but the spoken words.", ""]
    ps = {p["start"]: p["name"] for p in d["periods"]}; o.append("## Before the match\n")
    for l in d["lines"]:
        for k in sorted(ps):
            if l["start"] >= k - .01: o.append(f"\n## {ps.pop(k).capitalize()}\n")
        o.append(f"`{mm(l['start'])}` {l['text']}  ")
    return "\n".join(o) + "\n"


if __name__ == "__main__":
    ys = [int(a) for a in sys.argv[1:]] or sorted(FIN); idx = []
    for y in sorted(FIN):
        mt = Match(y); d = mt.build()
        if y not in ys: continue
        os.makedirs(f"{ROOT}/matches/{y}", exist_ok=True)
        json.dump(d, open(f"{ROOT}/matches/{y}/script.json", "w", encoding="utf8"), ensure_ascii=False, indent=1); open(f"{ROOT}/matches/{y}/script.md", "w", encoding="utf8").write(markdown(d)); open(f"{ROOT}/matches/{y}/read.txt", "w", encoding="utf8").write("\n".join(l["text"] for l in d["lines"]) + "\n")
        L = d["lines"]; talk = sum(l["end"] - l["start"] for l in L); w = sum(len(l["text"].split()) for l in L); sim = sum(l["basis"] == "simulated" for l in L)
        idx.append((y, d))
        print(y, f"{d['length_s'] / 60:.1f} min, {len(L)} lines, {w} words, talk {talk / d['length_s']:.0%}, simulated {sim / len(L):.0%}, longest gap {max(b['start'] - a['end'] for a, b in zip(L, L[1:])):.0f}s, late {mt.late}")
    if len(ys) == len(FIN):
        o = ["# 23 scripts", "", "Titles, thumbnails and everything said before kick-off keep the result, the score and the cards secret.", "", "| Year | Title | Thumbnail | Length | Script |", "|---|---|---|---|---|"]
        o += [f"| {y} | {d['title'].replace('|', '·')} | {d['thumbnail_text']} | {int(d['length_s'] // 60)}:{int(d['length_s'] % 60):02} | [read]({y}/script.md) · [words only]({y}/read.txt) · [json]({y}/script.json) |" for y, d in idx]
        open(f"{ROOT}/matches/README.md", "w", encoding="utf8").write("\n".join(o) + "\n")
