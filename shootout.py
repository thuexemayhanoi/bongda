"""Penalty shoot-outs as tall films (1080 x 1920, about 2:45).   python3 shootout.py <command> <id>

list                 all matches with the length of the film
voice  <id>          read and listen back, times of every word        -> out/pens/<id>/voice
draw   <id> [part of]  the pictures                                   -> out/pens/<id>/v_*.mp4
sound  <id>          kicks, crowd, music, voice                       -> out/pens/<id>/sound.wav
join   <id>          the film with its .srt, .json and .jpg           -> out/pens/done/
qa     <id>          listen to the finished film and look for holes
all    <id>          everything, one after the other
"""
import glob, json, math, os, re, subprocess, sys

ROOT = os.path.dirname(os.path.abspath(__file__))
os.chdir(ROOT)
sys.path[:0] = [ROOT, f"{ROOT}/scripts"]
from engine import shootout as S, tallsound as Z

DONE, SPEED = "out/pens/done", 0.95


def ids():
    return list(S.load())


def d(i):
    return f"out/pens/{i}"


def film(i):
    p = f"{d(i)}/voice.json"
    return S.Film(i, json.load(open(p)) if os.path.exists(p) else None)


def voice(i):
    L = S.scripts()[i]["lines"]
    last = [l["id"] for l in L if l.get("part") == "call"][-1:]
    H, bad = Z.voice(L, d(i), last, SPEED)
    f = film(i)
    print(i, "voice", round(sum(q["dur"] for q in H.values()), 1), "s in", len(L), "lines; film", round(f.len, 1), "s; bad", len(bad), flush=True)
    if bad or not S.LOW <= f.len <= S.HIGH:
        sys.exit(f"{i}: not good: {bad} length {f.len:.1f}")


def draw(i, part=0, of=1):
    f = S.export(i, d(i), json.load(open(f"{d(i)}/voice.json")), part=[])
    n = math.ceil(f.n / 300)
    mine = [c for c in range(n) if c % of == part]
    S.export(i, d(i), json.load(open(f"{d(i)}/voice.json")), part=mine)
    subprocess.run(["node", "web/render.mjs", "chunk", d(i), *map(str, mine)], check=True, env={"PRESET": "veryfast", "CRF": "25", "RATE": "6.5", **os.environ})  # about 45 MB a minute


def sound(i):
    print(i, Z.mix(film(i), d(i)), flush=True)


def seo(i, f):
    m, t = S.load(i), S.scripts()[i]
    comp = m["comp"].title().replace("Uefa", "UEFA")
    a, b = m["teams"]
    tags = [f"{a} v {b} {m['year']}", "penalty shootout", "penalty shootout animation", "stickman football", "stickman football animation", "stickman soccer", "football history", "football animation"] + t["tags"]
    out, n = [], 0
    for q in dict.fromkeys(tags):
        if n + len(q) + 3 < 470:
            out.append(q)
            n += len(q) + 3
    wc = i.startswith("wc")
    hs = ["#shorts", "#penaltyshootout", "#football", "#soccer", "#stickman", "#footballhistory", "#worldcup" if wc else "#championsleague" if "CHAMPIONS" in m["comp"] else "#europeanfootball"]
    word = lambda p: next(l["text"] for l in t["lines"] if l["part"] == p)
    first = {q["name"]: 1 for q in m["kicks"]}
    desc = "\n".join([f"{word('O')} Every kick of the {a} v {b} penalty shootout, in order.", "", f"{t['note']}.", f"Penalty takers: {', '.join(first)}.", "",
                      "An unofficial animated re-enactment. The order of the kicks, who shot and how each one ended are real. Body positions, runs and the exact spot in the goal are simulated. The voice is AI-generated, music and sounds are made in code, no match footage is used. Not affiliated with FIFA, UEFA or any club.", "", f"Source: {m['source'].replace(' ', '_')}", "", " ".join(hs)])
    return dict(id=i, title=t["title"], title_alternatives=[f"{a} v {b} {m['year']}: Every Penalty, Kick by Kick"], description=desc, tags=out, keywords=out[:8], hashtags=hs, category="17", language="en", audience="not made for kids", format="1080x1920, 30 fps", seconds=round(f.len, 1),
                event=dict(name=t["note"], teams=m["teams"], competition=comp, venue=m["venue"], source=m["source"]), files=dict(video=f"{name(i)}.mp4", captions=f"{name(i)}.srt", thumbnail=f"{name(i)}.jpg"))


def name(i):
    m = S.load(i)
    n = json.load(open("shootouts/order.json")).index(i) + 1
    return f"{n:02d}-" + re.sub(r"[^a-z0-9]+", "-", f"{m['teams'][0]} {m['teams'][1]} {m['year']}".lower()).strip("-")


def join(i):
    import namegate

    f, o = film(i), d(i)
    n = math.ceil(f.n / 300)
    V = [f"{o}/v_{c:05d}.mp4" for c in range(n)]
    miss = [v for v in V if not os.path.exists(v)]
    assert not miss, miss
    open(f"{o}/list.txt", "w").write("".join(f"file '{os.path.basename(v)}'\n" for v in V))
    os.makedirs(DONE, exist_ok=True)
    p = f"{DONE}/{name(i)}"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", f"{o}/list.txt", "-i", f"{o}/sound.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-t", f"{f.n / 30:.3f}", "-movflags", "+faststart", p + ".mp4"], check=True)
    Z.srt(f, p + ".srt")
    q = seo(i, f)
    json.dump(q, open(p + ".json", "w", encoding="utf8"), ensure_ascii=False, indent=1)
    thumb(i, p + ".jpg")
    hit = [h for t in (q["title"], q["description"], open(p + ".srt", encoding="utf8").read(), " ".join(q["tags"])) for h in namegate.names(t)]
    assert not hit, hit
    s = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,width,height,nb_frames:format=duration,size", "-of", "json", p + ".mp4"], capture_output=True, text=True, check=True)
    r = json.loads(s.stdout)
    v = r["streams"][0]
    assert (v["width"], v["height"]) == (1080, 1920) and int(v["nb_frames"]) == f.n and S.LOW <= float(r["format"]["duration"]) <= S.HIGH + 0.5, r
    print("DONE", p, r["format"]["duration"], "s", round(int(r["format"]["size"]) / 1e6, 1), "MB", flush=True)


def thumb(i, path):
    "a picture of the first seconds with the big words: nothing about how it ends"
    o = f"{d(i)}/thumb"
    S.export(i, o, json.load(open(f"{d(i)}/voice.json")), at=[1.5])
    F = json.load(open(f"{o}/f_00000.json"))
    F[0]["o"]["v"].pop("cap", None)
    json.dump(F, open(f"{o}/f_00000.json", "w"))
    subprocess.run(["node", "web/render.mjs", "all", o, o], check=True, env={**os.environ, "AA": "1"})
    os.replace(f"{o}/p_000.jpg", path)


def qa(i):
    "listen to and look through the finished file: is every word understood under crowd and music, is there a hole?"
    import difflib
    import numpy as np, soundfile as sf

    p = f"{DONE}/{name(i)}.mp4"
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", p, "-vf", "scale=108:-1,blackdetect=d=0.2:pix_th=0.06,freezedetect=n=0.0003:d=1.5", "-af", "silencedetect=n=-45dB:d=0.8,ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    hole = [l.split("] ")[-1] for l in r.splitlines() if "black_start" in l or "freeze_start" in l or "silence_start" in l]
    loud = [l for l in r.splitlines() if " I:" in l][-1].split()[1]
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", p, "-ac", "1", "-ar", "16000", f"{d(i)}/ear.wav"], check=True)
    x, sr = sf.read(f"{d(i)}/ear.wav", dtype="float32")
    heard, _ = Z.Ear()(x, sr)
    key = lambda t: re.findall(r"[a-z]+", t.lower())
    a, b = key(" ".join(l["text"] for l in film(i).lines)), key(heard)
    ok = sum(m.size for m in difflib.SequenceMatcher(None, a, b, autojunk=False).get_matching_blocks()) / len(a)
    print("QA", i, f"understood {ok:.0%}", "loudness", loud, "holes", hole, flush=True)
    if ok < 0.6 or [h for h in hole if "black" in h or "silence" in h]:
        sys.exit("not good")


def main(a, doc=__doc__):
    if not a:
        sys.exit(doc)
    if a[0] == "list":
        for i in ids():
            f = film(i)
            print(i, round(f.len, 1), f.t["title"])
    elif a[0] == "all":
        for q in (voice, sound, draw, join, qa):
            q(a[1])
    elif a[0] == "draw":
        draw(a[1], *map(int, a[2:4]))
    else:
        dict(voice=voice, sound=sound, join=join, qa=qa, thumb=lambda i: thumb(i, f"{d(i)}/thumb.jpg"))[a[0]](a[1])


if __name__ == "__main__":
    main(sys.argv[1:])
