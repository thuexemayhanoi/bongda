"""Which skill (engine/skills.py) and which signal (engine/laws.py) belongs to a line or an event. Used by build_scripts.py."""
import re

# simulated lines: first match wins. {n} style names are already filled in, so the player is the name nearest before the verb.
LINE = [(re.compile(r"\b(?:" + p + ")", re.I), m) for p, m in [
    (r"rolls? it (out|to)", "gk_roll"), (r"goes long|kicks it long", "gk_punt"), (r"long throw from|throws it out", "gk_throw"), (r"gathers it", "gk_catch_low"),
    (r"throw-in|for a throw", "throw_in"), (r"a header from|wins the header", "header"), (r"with his back to play\. He turns", "half_turn"), (r"one touch to stop", "first_touch"), (r"chases", "change_of_pace"), (r"shoulder to shoulder", "shield"), (r"drop of the shoulder|both ways|sends? .{3,25} the wrong way|feint|turns .{3,25} one way|takes on|takes three men", "body_feint"), (r"half a yard clear", "change_of_pace"), (r"drags? it back|with his studs|sole of his boot", "drag_back"),
    (r"on the half turn|half turned", "half_turn"), (r"looks? over (his|both|one) shoulders?|two looks|has a look round|knows where", "scan"),
    (r"on his chest|chests? it", "chest_control"), (r"on his thigh", "thigh_control"),
    (r"outside of his (foot|boot)|round the corner", "pass_outside"), (r"chip|floats?|clips?|lifts? it", "chip_pass"),
    (r"heads? it (away|clear)|to the head of|heads? it|in the air", "header"),
    (r"holds? (it|him) (up|off)|backs? into|pins?\b|well held up|body between|keeps his back", "shield"),
    (r"slides? (in|across)|on the ground", "slide_tackle"), (r"reads? it|cuts? (it|that) out|cut out|intercept|saw that|seen that|steps? in\b|steps? in front", "interception"),
    (r"foot through it|clears?\b|cleared|no chances|safety first", "clearance"),
    (r"throws? a leg|gets? the ball|takes? it off|taken off|tackle|pinches|wins? it|won back|foot in|picks his pocket|nicks", "standing_tackle"),
    (r"backing off|showing him|jockey|stays? on his feet|slows? him down", "jockey"),
    (r"forty metres|over the top|right across|switch|hits? it (long|right)|other side of the pitch|long one", "pass_long"),
    (r"threads?|slips? it|slides? it|between (two|the lines)|through ball|into the path", "pass_through"),
    (r"full pace|down the line|sprint|changes? pace|runs? at|bursts?|goes past|by the first man", "change_of_pace"),
    (r"cushions?|first touch|brings? it down|takes? it down|kills? it|collect|picks? it up|a heavy touch", "first_touch"),
    (r"asking twice|(it )?(comes|falls|drops) (to|for) (?!nothing)", "first_touch"), (r"points?\b|asks? for|calling|asking", "point_and_call"), (r"looks? up|looks? for|waits?\b(?! too)", "scan"),
    (r"plays? (it|to)|finds?|gives? it|square|short|back to|lays? it|a simple ball|quick, quick|one touch|(?-i:[A-Z][a-z]+) to (?-i:[A-Z])", "pass_short"), (r"takes it away", "standing_tackle")]]


def line(text, names):
    "names: {player: team code}. Returns {} or {skill, player, team}"
    for rx, skill in LINE:
        m = rx.search(text)
        if m:
            at = sorted((text.find(n), n) for n in names if n in text)
            if not at:
                return dict(skill=skill)
            before = [n for i, n in at if i < m.start()]
            by = re.search(r"\b(by|from) (?=[A-Z])", text)
            who = next((n for i, n in at if by and i == by.end()), None) or (before[-1] if before else at[0][1] if at[0][0] == m.start() else None)
            return dict(skill=skill, player=who, team=names[who]) if who else dict(skill=skill)  # "He slides it into ...": we do not know who
    return {}


GOAL = [(re.compile(p), m) for p, m in [
    (r"own goal", ["header"]), (r"chipped penalty", ["panenka"]), (r"penalty", ["penalty"]), (r"chest control, flick", ["chest_control", "volley"]), (r"chest control", ["chest_control", "volley"]),
    (r"header", ["header"]), (r"half-volley", ["half_volley"]), (r"volley", ["volley"]), (r"slid|stretch", ["slide_finish"]), (r"block tackle", ["standing_tackle"]),
    (r"round the keeper", ["body_feint", "shot_placed"]), (r"feint", ["body_feint", "shot_power"]), (r"swivel|turn and shot", ["half_turn", "shot_power"]),
    (r"curler|swerving", ["shot_curled"]), (r"touch and left-footed drive", ["first_touch", "shot_power"]), (r"solo|run from midfield|breakaway|counter|on the break|dribble", ["change_of_pace", "shot_placed"]),
    (r"interception", ["interception", "shot_placed"]), (r"drive|power|long-range|25 metres|strike", ["shot_power"]), (r"", ["shot_placed"])]]


def goal(technique):
    "the moves of a recorded goal, in order, and the foot (R when the record does not say left)"
    return next(m for rx, m in GOAL if rx.search(technique)), "L" if "left-foot" in technique else "R"


def signal(ev, year):
    "what the referee or his assistant shows"
    k, c = ev["type"], ev.get("card", "") or ""
    if k in ("card", "yellow", "red", "caution"):
        c = c or k
        return "book" if year < 1970 else "red_card" if "red" in c else "yellow_card"
    if k == "disallowed":
        return "flag_offside"
    return dict(goal="goal", penalty="penalty", substitution="flag_substitution").get(k)
