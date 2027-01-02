"""Explainer films of 9 to 13 minutes (1920 x 1080).   python3 explain.py <command> <no>     scripts: longplan/scripts/NN.txt

check <no ...>        language, names, length, marks; no recording needed
look  <no> [s ...]    one picture for every picture line (or for these seconds)      -> out/long/NN/look/*.jpg and sheet_*.jpg
walk  <no ...>        works out a picture every 0.4 s without drawing: finds mistakes in movements and marks
voice <no>            read and listen back, times of every word                       -> out/long/NN/voice.json
draw  <no> [part of]  the pictures, in pieces                                         -> out/long/NN/w_*/v_*.mp4
sound <no>            voice, music, crowd, effects                                    -> out/long/NN/sound.wav
join  <no>            the film with .srt, .jpg and .json                              -> out/long/done/
qa    <no>            looks for holes, listens, measures
all   <no>            everything, one after the other
"""
import difflib, glob, json, math, os, re, subprocess, sys

ROOT = os.path.dirname(os.path.abspath(__file__))
os.chdir(ROOT)
sys.path[:0] = [ROOT, f"{ROOT}/scripts"]
from engine import explain as X, tallsound as Z

DONE = "out/long/done"
LOW, HIGH = 8.05 * 60, 13.9 * 60
d = lambda n: f"out/long/{int(n):02d}"
SPEED = 0.88  # about 165 words a minute with the pauses


def film(n):
    p = f"{d(n)}/voice.json"
    return X.Film(n, json.load(open(p)) if os.path.exists(p) else None)


def check(n):
    from check_script import problems
    from namegate import names

    f = film(n)
    bad = [(l["id"], q, l["text"]) for l in f.lines for q in problems(l["text"])]
    h = f.h
    for k in ("title", "alt", "thumb", "desc", "tags"):
        if names(h.get(k, "")):
            bad.append((k, names(h[k]), h[k]))
    W = sum(len(l["text"].split()) for l in f.lines)
    if len(h["title"]) > 70:
        bad.append(("title", "longer than 70"))
    if len(h["tags"]) > 480:
        bad.append(("tags", "too long"))
    gaps = [round(c.len, 1) for c in f.scenes if c.len > 15 and c.kind != "end"]
    print(f"{int(n):02d} {f.len / 60:5.2f} min  {W} words  {len(f.lines)} lines  {len(f.scenes)} pictures  {len(f.chapters)} chapters  grounds {sorted({q[0] for q in X.pieces(f)})}  long pictures {gaps}", *bad, sep="\n   " if bad else " ")
    if bad or not LOW <= f.len <= HIGH:
        print(f"{n}: NOT GOOD")
        return 1
    return 0


def render(L, out, env=None):
    G = {}
    for a, b in L:
        G.setdefault(a, []).append(b)
    for a, b in G.items():
        yield a, b


def look(n, T=None):
    from PIL import Image, ImageDraw

    f = film(n)
    o = f"{d(n)}/look"
    os.makedirs(o, exist_ok=True)
    for q in glob.glob(f"{o}/*.jpg"):
        os.remove(q)
    if not T:
        T = []
        for c in f.scenes:
            at = [a for a in c.sp.get("at", [])] + [q[3] for q in c.sp.get("pins", [])]
            T.append(round(c.t0 + min(c.len - 0.1, max(c.len * 0.72, (max(at) + 0.9) if at and max(at) < c.len else 0)), 2))
    pics = []
    for g, V in X.export(f, d(n), at=T):
        subprocess.run(["node", "web/render.mjs", "all", g, f"{g}/p"], check=True, env={**os.environ, "SCALE": "0.5"})
        for i, v in enumerate(V):
            q = f"{o}/{v:07.2f}.jpg"
            os.replace(f"{g}/p/p_{i:03d}.jpg", q)
            pics.append((v, q))
    pics.sort()
    for k in range(0, len(pics), 30):
        S = Image.new("RGB", (5 * 480, 6 * 290), "white")
        for i, (v, q) in enumerate(pics[k : k + 30]):
            im = Image.open(q).resize((476, 268))
            S.paste(im, ((i % 5) * 480, (i // 5) * 290 + 20))
            c = f.scene(v)
            ImageDraw.Draw(S).text(((i % 5) * 480 + 4, (i // 5) * 290 + 4), f"{v:.1f} {c.kind} {c.text[:70]}", fill="black")
        S.save(f"{o}/sheet_{k // 30}.jpg", quality=82)
    print(n, len(pics), "pictures", o)


def voice(n):
    f = film(n)
    Z.saying_ = Z.saying
    extra = json.load(open("longplan/say.json", encoding="utf8"))
    Z.saying = lambda: {**Z.saying_(), **extra}
    H, bad = Z.voice(f.lines, d(n), (), SPEED)
    f = film(n)
    print(n, "voice", round(sum(H[l["id"]]["dur"] for l in f.lines), 1), "s; film", round(f.len / 60, 2), "min; bad", len(bad), flush=True)
    if bad:
        sys.exit(f"{n}: not good: {bad}")


def walk(n, step=0.4):
    "works out a picture every 0.4 seconds without drawing it: finds mistakes that a single still does not show"
    import json
    import numpy as np

    f, bad = film(n), 0
    for v in np.arange(0, f.n / X.FPS, step):
        try:
            json.dumps(X.pack(f.frame(float(v))))
        except Exception as e:
            bad += 1
            c = next((c for c in f.scenes if c.t0 <= v < c.t1), None)
            print(n, f"{v:.1f} s", type(e).__name__, e, "|", getattr(c, "src", getattr(c, "kind", "?")), flush=True)
            if bad > 12:
                break
    print(n, "walked", "OK" if not bad else f"{bad} mistakes", flush=True)
    return not bad


def draw(n, part=0, of=1):
    f = film(n)
    P = X.pieces(f)
    W = [b - a for _, a, b in P]  # equal shares of pictures, whole stretches together
    t, mine = 0, []
    for i, w in enumerate(W):
        if int((t + w / 2) / sum(W) * of) == part:
            mine.append(i)
        t += w
    for g, L in render(X.export(f, d(n), mine), d(n)):
        subprocess.run(["node", "web/render.mjs", "chunk", g, *map(str, L)], check=True, env={"PRESET": "veryfast", "CRF": "25", "RATE": "4.6", **os.environ})
    print(n, "drawn", len(mine), "of", len(P), flush=True)


def sound(n):
    from engine import tunes

    f = film(n)
    lib = Z.lib
    Z.lib = lambda: tunes.lib(lib(), f)
    try:
        print(n, Z.mix(f, d(n)), flush=True)
    finally:
        Z.lib = lib


def name(n, h=None):
    h = h or X.read(n)[0]
    return f"{int(n):02d}-" + re.sub(r"[^a-z0-9]+", "-", h["title"].lower().replace("'", "")).strip("-")[:60].strip("-")


def stamp(t):
    return f"{int(t) // 60}:{int(t) % 60:02d}"


def seo(n, f):
    h = f.h
    ch = [(0, f.chapters[0][1])] + f.chapters[1:]
    nxt = json.load(open("longplan/next.json", encoding="utf8"))[str(int(n))]
    hs = h.get("hash", "#football #soccer #footballhistory #stickman").split()
    tags, k = [], 0
    for q in dict.fromkeys(t.strip() for t in (h["tags"] + ", stickman football, football animation, football explained, soccer history").split(",")):
        if k + len(q) + 3 < 480:
            tags.append(q)
            k += len(q) + 3
    sim = "The simulated parts are our own model with our own assumptions and are marked on screen. " if h.get("sim") else ""
    desc = "\n".join([h["desc"], "", "CHAPTERS", *[f"{stamp(a)} {t}" for a, t in ch], "", f"Watch next: {nxt['title']}", f"https://youtu.be/{nxt['id']}", "", "An animated explainer. " + sim + "Player positions between real events are simulated, grounds are simplified drawings, no match footage is used. The voice is AI-generated; music and sounds are made in code.", "Unofficial fan animation, not connected with FIFA, UEFA or any club or federation.", "", "Sources: " + h["sources"], "", " ".join(hs)])
    return dict(number=int(n), title=h["title"], title_b=h["alt"], description=desc, tags=tags, keywords=[q.strip() for q in h["tags"].split(",")][:8], hashtags=hs, category="17 Sports", language="en", default_audio_language="en-US", audience="to be declared by the owner", ai_voice=True, playlist=h["playlist"], pinned_comment=h.get("pin", ""), thumbnail_text=h["thumb"].replace("/", " "), chapters=[dict(time=stamp(a), title=t) for a, t in ch],
                watch_next=nxt, seconds=round(f.len, 1), format="1920x1080, 30 fps", suggested_publish=h.get("date", ""), files=dict(video=name(n, h) + ".mp4", captions=name(n, h) + ".srt", thumbnail=name(n, h) + ".jpg"))


def srt(f, path):
    L = []
    for i, c in enumerate(f.caps, 1):
        w, t = c["w"], " ".join(c["w"])
        if len(t) > 42:
            k = min(range(1, len(w)), key=lambda i: abs(len(" ".join(w[:i])) - len(t) / 2) - (6 if w[i - 1][-1] in ",.;:?!" else 0)) if len(w) > 1 else 1
            t = " ".join(w[:k]) + "\n" + " ".join(w[k:])
        L.append(f"{i}\n{Z.stamp(c['a'])} --> {Z.stamp(c['b'])}\n{t.strip()}\n")
    open(path, "w", encoding="utf8").write("\n".join(L))


def thumb(n, path):
    "poster: a picture line; thumb: the big words"
    f = film(n)
    h = f.h
    line, _, sec = h["poster"].rpartition("@@")
    sec = float(sec)
    c = X.KINDS[line.split(" ")[0]](f, line, None)
    c.t0, c.t1, c.turns = 0.0, max(6.0, sec + 1), [0.0]
    c.marks = {i: 0.01 for i in range(1, 9)}
    f.scenes.append(c)
    c.no = len(f.scenes) - 1
    c.clock()
    t = dict(L=h["thumb"].split("/"))
    for q in h.get("thumbopt", "").split():
        a, _, b = q.partition("=")
        t[a] = b.replace("_", " ") if a == "tag" else b if a == "sign" else float(b) if b else 1
    c.sp = c.spec()
    c.sp["thumb"] = t
    o = f"{d(n)}/t_{c.key}"
    X.world(f, c.key, o)
    json.dump([X.pack(c.frame(sec))], open(f"{o}/f_00000.json", "w"))
    subprocess.run(["node", "web/render.mjs", "all", o, o], check=True, env={**os.environ, "AA": "1"})
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", f"{o}/p_000.jpg", "-q:v", "3", path], check=True)
    assert os.path.getsize(path) < 2e6


def join(n):
    import namegate

    f, o = film(n), os.path.abspath(d(n))
    P = X.pieces(f)
    V = [f"{o}/w_{k}/v_{i:05d}.mp4" for i, (k, a, b) in enumerate(P)]
    miss = [v for v in V if not os.path.exists(v)]
    assert not miss, miss
    open(f"{o}/list.txt", "w").write("".join(f"file '{v}'\n" for v in V))
    os.makedirs(DONE, exist_ok=True)
    p = f"{DONE}/{name(n, f.h)}"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", f"{o}/list.txt", "-i", f"{o}/sound.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-t", f"{f.n / 30:.3f}", "-movflags", "+faststart", p + ".mp4"], check=True)
    srt(f, p + ".srt")
    q = seo(n, f)
    json.dump(q, open(p + ".json", "w", encoding="utf8"), ensure_ascii=False, indent=1)
    thumb(n, p + ".jpg")
    hit = [h for t in (q["title"], q["title_b"], q["description"], open(p + ".srt", encoding="utf8").read(), " ".join(q["tags"])) for h in namegate.names(t)]
    assert not hit, hit
    r = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,width,height,nb_frames:format=duration,size", "-of", "json", p + ".mp4"], capture_output=True, text=True, check=True).stdout)
    v = r["streams"][0]
    assert (v["width"], v["height"]) == (1920, 1080) and abs(int(v["nb_frames"]) - f.n) <= 2 and LOW <= float(r["format"]["duration"]) <= HIGH, (r, f.n)
    print("DONE", p, stamp(float(r["format"]["duration"])), round(int(r["format"]["size"]) / 1e6, 1), "MB", flush=True)


def qa(n):
    import soundfile as sf

    f = film(n)
    p = f"{DONE}/{name(n, f.h)}.mp4"
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", p, "-vf", "scale=192:-1,blackdetect=d=0.2:pix_th=0.05,freezedetect=n=0.0002:d=2.5", "-af", "silencedetect=n=-48dB:d=1.2,ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
    hole = [l.split("] ")[-1] for l in r.splitlines() if "black_start" in l or "freeze_start" in l or "silence_start" in l]
    loud = [l for l in r.splitlines() if " I:" in l][-1].split()[1]
    peak = [l for l in r.splitlines() if "Peak:" in l][-1].split()[1]
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", p, "-ac", "1", "-ar", "16000", f"{d(n)}/ear.wav"], check=True)
    x, sr = sf.read(f"{d(n)}/ear.wav", dtype="float32")
    heard, _ = Z.Ear()(x, sr)
    key = lambda t: re.findall(r"[a-z]+", t.lower())
    a, b = key(" ".join(l["text"] for l in f.lines)), key(heard)
    ok = sum(m.size for m in difflib.SequenceMatcher(None, a, b, autojunk=False).get_matching_blocks()) / len(a)
    good = ok >= 0.8 and not [h for h in hole if "black" in h or "silence" in h] and abs(float(loud) + 14) < 1 and float(peak) < 0
    rep = dict(film=int(n), result="PASS" if good else "FAIL", length=stamp(f.len), understood=round(ok, 3), loudness=float(loud), peak=float(peak), holes=hole)
    json.dump(rep, open(f"{DONE}/{name(n, f.h)}.qa.json", "w"), indent=1)
    print("QA", rep, flush=True)
    if not good:
        sys.exit("not good")


def main(a):
    if not a:
        sys.exit(__doc__)
    c, n = a[0], a[1:]
    if c == "check":
        sys.exit(sum(check(q) for q in n))
    if c == "walk":
        sys.exit(not all([walk(q) for q in n]))
    if c == "look":
        look(n[0], [float(q) for q in n[1:]])
    elif c == "draw":
        draw(n[0], *map(int, n[1:3]))
    elif c == "all":
        for q in (voice, sound, draw, join, qa):
            q(n[0])
    elif c == "thumb":
        os.makedirs(d(n[0]), exist_ok=True)
        thumb(n[0], f"{d(n[0])}/thumb.jpg")
    else:
        dict(voice=voice, sound=sound, join=join, qa=qa)[c](n[0])


if __name__ == "__main__":
    try:
        main(sys.argv[1:])
    except RuntimeError as x:
        if os.environ.get("TRACE"):
            raise
        sys.exit(f"ERROR {x}")
