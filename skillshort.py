"""Ways of shooting as Shorts (1080 x 1920, 35 to 55 seconds).   python3 skillshort.py <command> <id>

list | voice | draw <id> [part of] | sound | join | qa | thumb | all      the same commands as shootout.py
Words: skillshorts/skills.txt.  Finished films: out/skills/done/S01-panenka.mp4 .srt .json .jpg
"""
import sys

import shootout as P
from engine import skill_short as S

P.S, P.DONE, P.SPEED = S, "out/skills/done", 1.0
P.ids = S.order
P.d = lambda i: f"out/skills/{i}"
P.name = lambda i: f"S{S.order().index(i) + 1:02d}-{i}"


def seo(i, f):
    t = S.scripts()[i]
    W = {l["id"]: l["text"] for l in t["lines"]}
    wrong = W["m"].removeprefix("But ").removeprefix("be careful. ")
    wrong = wrong[0].upper() + wrong[1:]
    out, n = [], 0
    for q in dict.fromkeys(t["tags"] + ["shooting technique", "football skills", "soccer skills", "how to shoot a soccer ball", "football tutorial", "soccer training", "stickman football", "stickman soccer", "football animation"]):
        if n + len(q) + 3 < 470:
            out.append(q)
            n += len(q) + 3
    hs = ["#shorts", "#football", "#soccer", "#footballskills", "#soccertraining", "#stickman"]
    desc = "\n".join([W["o"], "", *(f"{j}. {W[f'p{j}']}" for j in (1, 2, 3)), "", f"The usual mistake: {wrong}", "", W["q"], "",
                      "An animated explanation. Movements are simulated and simplified; train with a coach and warm up first. The voice is AI-generated, music and sounds are made in code, no match footage is used. Unofficial, not affiliated with FIFA, UEFA or any club.", "", " ".join(hs)])
    title = t["title"] if len(t["title"]) > 90 else t["title"] + " #shorts"
    return dict(id=i, title=title, description=desc, tags=out, keywords=out[:8], hashtags=hs, category="17", language="en", audience="not made for kids", format="1080x1920, 30 fps", seconds=round(f.len, 1),
                files=dict(video=f"{P.name(i)}.mp4", captions=f"{P.name(i)}.srt", thumbnail=f"{P.name(i)}.jpg"))


P.seo = seo

if __name__ == "__main__":
    P.main(sys.argv[1:], __doc__)
