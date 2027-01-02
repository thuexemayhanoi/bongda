#!/usr/bin/env python3
"""covers.py: the videos without their cover, soonest first, as the line to run after films/upload/page/seo.js is pasted.
covers.py done ID ...  writes down the covers that are on (shootouts/COVERS.md or films/youtube.json)."""
import json, os, re, sys
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."); M, Y = os.path.join(R, "shootouts/COVERS.md"), os.path.join(R, "films/youtube.json")
md, films = open(M, encoding="utf8").read(), json.load(open(Y, encoding="utf8"))
if sys.argv[1:2] == ["done"]:
    for i in sys.argv[2:]:
        md, n = re.subn(r"(\| " + re.escape(i) + r" \|[^|\n]*\|) +\|", r"\1 x |", md); f = [x for x in films if x["youtube"] == i]
        for x in f: x["thumbnail"] = True
        print(i, "ok" if n or f else "NOT FOUND")
    open(M, "w", encoding="utf8").write(md); json.dump(films, open(Y, "w", encoding="utf8"), indent=1, ensure_ascii=False); sys.exit()
q = [[m[2], m[0][:18].strip(), "shootouts/covers/" + m[1]] for m in re.findall(r"^\| ([^|]+?) \| \[([^\]]+\.jpg)\][^|]*\| (\S{11}) \|[^|]*\| +\|$", md, re.M)]
q += [[y["youtube"], y["title"][:18].strip(), f"films/thumbs/{y['number']:03}.jpg"] for y in films if not y["thumbnail"]]
miss = [a for a in q if not os.path.exists(os.path.join(R, a[2]))]; print(len(q), "covers to put on", "missing pictures:" if miss else "", miss or ""); print("__covers(" + json.dumps(q, ensure_ascii=False, separators=(",", ":")) + ")")
