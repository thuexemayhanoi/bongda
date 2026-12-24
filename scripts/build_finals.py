"""Rebuild data/finals.json: match facts from the CC0 martj42/international_results CSVs + the kit table below.

python3 scripts/build_finals.py <folder with results.csv goalscorers.csv shootouts.csv>
"""
import csv, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SKY, WHITE, BLACK = "#8fc4ea", "#ffffff", "#17171d"
NAVY, AZZ, YEL, BRB = "#16224f", "#2457b8", "#ffd91f", "#1d4fa8"
ORA, FRB, RED, HUN = "#f26a1b", "#1f3f94", "#d3202e", "#8e1b2b"


def k(shirt, shorts, socks, trim=None, pattern="solid", shirt2=None, number=None):
    d = dict(shirt=shirt, shorts=shorts, socks=socks, trim=trim or shirt)
    if pattern != "solid":
        d.update(pattern=pattern, shirt2=shirt2)
    if number:
        d["number"] = number
    return d


ARG = lambda sh, so: k(SKY, sh, so, WHITE, "stripes", WHITE, BLACK)
BRA = k(YEL, BRB, WHITE, "#1e8a4a", number="#1e8a4a")
GER = k(WHITE, BLACK, WHITE, BLACK, number=BLACK)
ITA = k(AZZ, WHITE, AZZ, WHITE)
KB = "kitbliss.co.nz, Every World Cup Kit Ever Worn"
# year: date, winner, runner-up, venue, ball, light, winner kit, runner-up kit, kit status, kit source
# status: sourced = text sources name both kits for this very match;
# traditional = no full source, so the team wears its traditional national kit. The owner accepts this, as long as the
# name of the country is on screen (scoreboard and team card). kit_source then lists whatever is known about the match
T = {
    1930: ("1930-07-30", "Uruguay", "Argentina", "Estadio Centenario", "leather", "day", k(SKY, BLACK, BLACK, WHITE), ARG("#8a8d94", BLACK), "sourced", KB),
    1934: ("1934-06-10", "Italy", "Czechoslovakia", "Stadio Nazionale PNF", "leather", "day", k(AZZ, WHITE, BLACK), k(RED, WHITE, "#1d3f8f"), "sourced", KB),
    1938: ("1938-06-19", "Italy", "Hungary", "Stade Olympique de Colombes", "leather", "day", k(AZZ, WHITE, BLACK), k(HUN, WHITE, "#1f7a44"), "sourced", KB),
    1950: ("1950-07-16", "Uruguay", "Brazil", "Maracana", "leather", "day", k(SKY, BLACK, BLACK, WHITE, number=BLACK), k(WHITE, BRB, WHITE, BRB, number=BRB), "sourced", KB),
    1954: ("1954-07-04", "West Germany", "Hungary", "Wankdorf Stadium", "leather", "day", GER, k(HUN, WHITE, "#1f7a44"), "traditional", KB + " (Hungary only)"),
    1958: ("1958-06-29", "Brazil", "Sweden", "Rasunda Stadium", "leather", "day", k(BRB, WHITE, WHITE), k(YEL, BRB, YEL, BRB, number=BRB), "traditional", ""),
    1962: ("1962-06-17", "Brazil", "Czechoslovakia", "Estadio Nacional", "leather", "day", BRA, k(WHITE, RED, "#1d3f8f", RED, number=RED), "traditional", "seznamzpravy.cz line-up photo, cited in agent-bridge issue 3 (Czechoslovakia)"),
    1966: ("1966-07-30", "England", "West Germany", "Wembley", "orange", "day", k(RED, WHITE, RED, number=WHITE), GER, "traditional", "kitgeek.co.uk (England)"),
    1970: ("1970-06-21", "Brazil", "Italy", "Estadio Azteca", "classic", "day", BRA, ITA, "traditional", ""),
    1974: ("1974-07-07", "West Germany", "Netherlands", "Olympiastadion, Munich", "classic", "day", GER, k(ORA, WHITE, ORA, BLACK, number=BLACK), "traditional", "rb-jerseys.com (West Germany)"),
    1978: ("1978-06-25", "Argentina", "Netherlands", "Estadio Monumental", "classic", "day", ARG(BLACK, WHITE), k(ORA, WHITE, ORA, BLACK, number=BLACK), "traditional", ""),
    1982: ("1982-07-11", "Italy", "West Germany", "Santiago Bernabeu", "classic", "night", ITA, GER, "traditional", ""),
    1986: ("1986-06-29", "Argentina", "West Germany", "Estadio Azteca", "classic", "day", ARG(BLACK, WHITE), k("#1f8a55", WHITE, "#1f8a55", WHITE), "traditional", "agent-bridge issue 3 (West Germany green, photo)"),
    1990: ("1990-07-08", "West Germany", "Argentina", "Stadio Olimpico", "classic", "night", GER, k("#1d3b8c", BLACK, "#1d3b8c", WHITE), "traditional", "agent-bridge issue 3 (Argentina dark blue, photo)"),
    1994: ("1994-07-17", "Brazil", "Italy", "Rose Bowl", "classic", "day", BRA, ITA, "traditional", "agent-bridge issue 3 (Italy blue, photo)"),
    1998: ("1998-07-12", "France", "Brazil", "Stade de France", "modern", "night", k(FRB, WHITE, RED, RED), BRA, "traditional", ""),
    2002: ("2002-06-30", "Brazil", "Germany", "International Stadium Yokohama", "modern", "night", BRA, GER, "traditional", ""),
    2006: ("2006-07-09", "Italy", "France", "Olympiastadion, Berlin", "modern", "night", ITA, k(WHITE, WHITE, WHITE, FRB, number=FRB), "traditional", ""),
    2010: ("2010-07-11", "Spain", "Netherlands", "Soccer City", "modern", "night", k(NAVY, NAVY, NAVY, RED), k(ORA, ORA, ORA, BLACK, number=BLACK), "sourced", "FIFA tactical sheet of the match"),
    2014: ("2014-07-13", "Germany", "Argentina", "Maracana", "modern", "day", k(WHITE, WHITE, WHITE, RED, number=BLACK), k(NAVY, NAVY, NAVY, SKY), "sourced", "match reports, see scripts/finals_research.py"),
    2018: ("2018-07-15", "France", "Croatia", "Luzhniki Stadium", "modern", "day", k(FRB, FRB, RED), k(RED, WHITE, WHITE, WHITE, "checks", WHITE, "#1d3b8c"), "traditional", "agent-bridge issue 3 (Croatia checks)"),
    2022: ("2022-12-18", "Argentina", "France", "Lusail Stadium", "modern", "night", ARG(WHITE, WHITE), k(FRB, FRB, FRB), "traditional", "kitgeek.co.uk (Argentina white shorts and socks)"),
    2026: ("2026-07-19", "Spain", "Argentina", "MetLife Stadium", "modern", "day", k(RED, NAVY, NAVY, YEL, number=YEL), ARG(WHITE, WHITE), "traditional", "thedailystar.net, uk.sports.yahoo.com, footyheadlines.com (announced before kick-off)"),
}
CODE = {"Uruguay": "URU", "Argentina": "ARG", "Italy": "ITA", "Czechoslovakia": "TCH", "Hungary": "HUN", "Brazil": "BRA", "West Germany": "FRG", "Germany": "GER", "Sweden": "SWE", "England": "ENG", "Netherlands": "NED", "France": "FRA", "Spain": "ESP", "Croatia": "CRO"}


def main(folder):
    rd = lambda n: list(csv.DictReader(open(os.path.join(folder, n), encoding="utf8")))
    res, gl = rd("results.csv"), rd("goalscorers.csv")
    pens = {1994: [3, 2], 2006: [5, 3], 2022: [4, 2]}
    aet = {1934, 1966, 1978, 1994, 2006, 2010, 2014, 2022, 2026}
    out = []
    for y, (date, a, b, venue, ball, light, ka, kb, st, src) in T.items():
        d = lambda t: "Germany" if t == "West Germany" else t
        m = [r for r in res if r["date"] == date and {r["home_team"], r["away_team"]} == {d(a), d(b)}]
        assert len(m) == 1, y
        m = m[0]
        sc = {m["home_team"]: int(m["home_score"]), m["away_team"]: int(m["away_score"])}
        goals = []
        for g in gl:
            if g["date"] == date and {g["home_team"], g["away_team"]} == {d(a), d(b)}:
                e = dict(minute=int(g["minute"]), team=a if g["team"] == d(a) else b, player=g["scorer"])
                if g["own_goal"] == "TRUE":
                    e["own_goal"] = True
                if g["penalty"] == "TRUE":
                    e["penalty"] = True
                if g.get("assist") not in (None, "", "NA"):
                    e["assist"] = g["assist"]
                goals.append(e)
        f = dict(year=y, date=date, winner=a, runner_up=b, codes=[CODE[a], CODE[b]], score=[sc[d(a)], sc[d(b)]], extra_time=y in aet,
                 venue=venue, city=m["city"], country=m["country"], light=light, ball=ball, shirt_numbers=y >= 1950, goals=goals,
                 kits=dict(winner=ka, runner_up=kb), kit_status=st, kit_source=src)
        if y in pens:
            f["penalties"] = pens[y]
        if y == 1950:
            f["note"] = "Not a one-off final: the deciding match of the final group, which Brazil only needed to draw."
        out.append(f)
    p = os.path.join(HERE, "..", "data", "finals.json")
    json.dump(out, open(p, "w", encoding="utf8"), ensure_ascii=False, indent=1)
    print(len(out), "finals,", sum(len(f["goals"]) for f in out), "goals")


if __name__ == "__main__":
    main(sys.argv[1])
