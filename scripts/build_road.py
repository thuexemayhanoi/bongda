"""Write data/road.json, every earlier World Cup match of the two title-match teams:  python3 scripts/build_road.py

Source: sheet "All World Cup matches" of data/world_cup_finals.xlsx (martj42/international_results, CC0). Needs openpyxl.
road: this tournament, before the title match. met: the two teams against each other at earlier World Cups.
Team names are put back to the name used in that year.
"""
import json, os
from openpyxl import load_workbook
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def then(n, y):
    if n == "Germany" and 1950 <= y <= 1990: return "West Germany"
    if n == "German DR": return "East Germany"
    if n == "Serbia" and y <= 2002: return "Yugoslavia"
    if n == "Serbia" and y == 2006: return "Serbia and Montenegro"
    if n == "Russia" and y <= 1990: return "the Soviet Union"
    if n == "Czech Republic" and y <= 1990: return "Czechoslovakia"
    if n == "DR Congo" and y == 1974: return "Zaire"
    if n == "Indonesia" and y == 1938: return "the Dutch East Indies"
    return n


if __name__ == "__main__":
    rows = list(load_workbook(f"{ROOT}/data/world_cup_finals.xlsx", read_only=True)["All World Cup matches"].iter_rows(min_row=4, values_only=True))
    M = [dict(y=int(r[0]), d=str(r[1])[:10], a=then(r[2], int(r[0])), x=r[3], z=r[4], b=then(r[5], int(r[0]))) for r in rows]
    out = {}
    for f in json.load(open(f"{ROOT}/data/finals.json", encoding="utf8")):
        T = sorted([f["winner"], f["runner_up"]]); y = f["year"]; o = {"road": {}, "met": []}
        for t in T:
            o["road"][t] = [dict(date=m["d"], opp=m["b"] if m["a"] == t else m["a"], us=m["x"] if m["a"] == t else m["z"], them=m["z"] if m["a"] == t else m["x"])
                            for m in M if m["y"] == y and m["d"] < f["date"] and t in (m["a"], m["b"])]
        g = lambda n: n.replace("West ", "")
        o["met"] = [dict(year=m["y"], score={g(m["a"]): m["x"], g(m["b"]): m["z"]}) for m in M if m["y"] < y and {g(m["a"]), g(m["b"])} == {g(t) for t in T}]
        out[str(y)] = o
    json.dump(out, open(f"{ROOT}/data/road.json", "w", encoding="utf8"), ensure_ascii=False, indent=1)
