"""Films about club and Euro matches (films/*.txt), next to the 23 World Cup finals.

A match is known by a key such as "001-milan-liverpool-2005" (001 = number in data/next_matches.xlsx).  Film(key) is a number, the
year of the match, so every question about the laws or the look of that year works as before; as text it is the key, so files and
folders find it.  Two matches of one year are never equal, and a film is never equal to a plain year.
"""
import json, os

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
PATH = f"{ROOT}/films/films.json"  # written by scripts/build_films.py
_read = lambda n: json.load(open(f"{ROOT}/data/{n}.json", encoding="utf8"))


class Film(int):
    def __new__(cls, key, year=None):
        o = int.__new__(cls, year or int(key[-4:]))
        o.key = key
        return o

    __str__ = lambda s: s.key
    __format__ = lambda s, f: format(s.key, f)
    __hash__ = lambda s: hash(s.key)
    __eq__ = lambda s, o: isinstance(o, Film) and o.key == s.key
    __ne__ = lambda s, o: not s == o
    __reduce__ = lambda s: (Film, (s.key, int(s)))


def all():
    "every film: match record, line-ups and ground"
    D = json.load(open(PATH, encoding="utf8")) if os.path.exists(PATH) else {}
    return {k: {**v, "match": {**v["match"], "year": Film(k, v["match"]["year"])}} for k, v in D.items()}


def load(n):
    "data/finals.json, lineups.json or stadiums.json, with the films added"
    d = _read(n)
    if n == "finals":
        return d + [v["match"] for v in all().values()]
    if n in ("lineups", "stadiums"):
        d.update({k: v[n] for k, v in all().items()})
    return d


def parse(a):
    "2014 -> the World Cup final; 1, 001 or the whole key -> a film"
    a = str(a)
    if a.isdigit() and int(a) >= 1900:
        return int(a)
    D = all()
    k = next((k for k in D if k == a or a.isdigit() and int(k[:3]) == int(a)), None)
    return D[k]["match"]["year"] if k else None


def title(y):
    "the line on the cards, e.g. CHAMPIONS LEAGUE FINAL 2005"
    if isinstance(y, Film):
        return next(v for k, v in all().items() if k == y.key)["match"]["comp"]
    return f"WORLD CUP {y}  " + ("DECIDING MATCH" if y == 1950 else "FINAL")
