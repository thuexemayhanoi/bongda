"""One command for the films of the town of Offside.

python3 offside/film/make.py check S01 S02      reads the scripts: format, assets, forbidden names, length, title, tags
python3 offside/film/make.py look  S01          the same, then a sheet with one picture of every line and the thumbnail, without a voice (30 s)
python3 offside/film/make.py film  S01          everything: voice, picture, sound, film, subtitles, thumbnail, SEO, and a last check
python3 offside/film/make.py seo   S01          only the thumbnail, the subtitles and the SEO file again

Films and working files go to out/offside/ (never into the repo). S01.srt, S01.jpg and S01.json go next to the script in offside/shorts/S01/."""
import json, os, re, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
OFF = os.path.join(HERE, "..")
ROOT = os.path.abspath(os.path.join(OFF, ".."))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
from check_script import problems  # noqa: E402
from namegate import names  # noqa: E402

BASE = ["football cartoon", "funny cartoon", "stickman animation", "funny football", "football animation", "soccer cartoon", "comedy cartoon", "animated story"]
def run(*a, **k):
    if subprocess.run([str(q) for q in a], **k).returncode:
        raise SystemExit(f"stopped at {os.path.basename(str(a[1]))}")



kind = lambda i: "shorts" if i[0] == "S" else "films"
home = lambda i: os.path.join(OFF, kind(i), i)
work = lambda i: os.path.join(ROOT, "out", "offside", i)


def plan(i):
    os.makedirs(work(i), exist_ok=True)
    p = f"{work(i)}/plan.json"
    run("node", f"{HERE}/script.mjs", f"{home(i)}/script.txt", p)
    return json.load(open(p))


def gate(i, P, soft=False):
    "what a viewer can read or hear: no names of presenters or of reading voices, no labels, no stage directions"
    H, bad = P["head"], []
    T = [(f"line {b['line']}", s["text"]) for b in P["beats"] for s in b["segs"]]
    for w, t in T:
        bad += [f"{w}: {q}: {t}" for q in problems(t)]
        if re.search(r'[@~^|<>{}_]|:\S|[a-z]\d*"\S', t):
            bad.append(f"{w}: a sign that must not be read aloud: {t}")
    read = [("title", H["title"]), ("thumb", H["thumb"].replace("/", " ")), ("hook", H["hook"].replace("/", " ")), ("desc", H["desc"]), ("tags", H["tags"]), ("pin", H["pin"]), ("rule", H["rule"])]
    read += [(f"line {b['line']}", o["text"].replace("/", " ")) for b in P["beats"] for o in b["cast"] if o.get("text")] + [(f"line {b['line']}", m["text"]) for b in P["beats"] for m in b["items"] if m["kind"] == "pop"]
    for w, t in read:
        bad += [f"{w}: name of a voice {q}: {t}" for q in names(t)]
        if re.search(r"\b(commentator|narrator|presenter|announcer|voice-?over)\b", t, re.I):
            bad.append(f"{w}: says who reads: {t}")
    if len(", ".join(tags(H))) > 480:
        bad.append("tags longer than 480 letters")
    n = P["words"] + int(3 * P["rests"])  # a second of silence is as long as three words
    if i[0] == "S" and not 460 <= n <= 575:
        bad.append(f"{P['words']} words and {P['rests']} s of pauses = {n}; a Short needs 460 to 575")
    if i[0] == "L" and not 1880 <= n <= 2900:
        bad.append(f"{P['words']} words and {P['rests']} s of pauses = {n}; a long film needs 1880 to 2900")
    if i[0] == "L" and sum(1 for b in P["beats"] if b.get("chapter")) < 3:
        bad.append("a long film needs three chapters or more")
    if len(H["thumb"].split("/")) > 3 or max(map(len, H["thumb"].split("/"))) > 14:
        bad.append("thumbnail: up to three lines of 14 letters")
    if bad:
        print(i, "NOT YET\n  " + "\n  ".join(bad))
        if not soft:
            raise SystemExit(1)


def tags(H):
    out = []
    for t in [q.strip().lower() for q in H["tags"].split(",")] + BASE:
        if t and t not in out:
            out.append(t)
    return out


def srt(i):
    "the words as they are said: up to two short lines at a time, never over the end of a sentence"
    T = json.load(open(f"{work(i)}/time.json"))
    W = [w for b in T["beats"] for w in b["words"]]
    C = []
    for k, w in enumerate(W):
        c = C[-1] if C else None
        n = sum(len(q[0]) + 1 for q in c) + len(w[0]) if c else 0
        if not c or n > (72 if i[0] == "L" else 56) or c[-1][3] != w[3] or re.search(r"[.!?][\"”]?$", c[-1][0]) and n > 14 or w[1] - c[-1][2] > 0.8 or w[2] - c[0][1] > (5 if i[0] == "L" else 4.2):
            C.append([])
        C[-1].append(w)
    st = lambda t: f"{int(t // 3600):02d}:{int(t // 60) % 60:02d}:{int(t) % 60:02d},{int(round(t * 1000)) % 1000:03d}"
    L = []
    for k, c in enumerate(C):
        a, z = c[0][1], c[-1][2]
        z = min(z + 0.35, C[k + 1][0][1] - 0.02) if k + 1 < len(C) else z + 0.6
        s = " ".join(q[0] for q in c)
        if len(s) > (40 if i[0] == "L" else 30):
            m = min((q.start() for q in re.finditer(" ", s)), key=lambda q: abs(q - len(s) / 2))
            s = s[:m] + "\n" + s[m + 1 :]
        L.append(f"{k + 1}\n{st(a)} --> {st(max(z, a + 0.3))}\n{s}\n")
    open(f"{home(i)}/{i}.srt", "w", encoding="utf8").write("\n".join(L))
    return len(L)


def seo(i, P):
    H, T = P["head"], json.load(open(f"{work(i)}/time.json"))
    g = tags(H)
    own = ["#" + re.sub(r"[^a-z0-9]", "", t.lower()) for t in H["tags"].split(",")[:2]]
    hs = (["#shorts"] if i[0] == "S" else []) + ["#football", "#animation", "#funny"] + own
    hs = list(dict.fromkeys(hs))[:6]
    title = re.sub(r"\s+", " ", H["title"])
    ch = [(b["chapter"], t["t0"]) for b, t in zip(P["beats"], T["beats"]) if b.get("chapter")]
    if ch:
        ch[0] = (ch[0][0], 0)
    chap = "".join(f"{int(t) // 60}:{int(t) % 60:02d} {c}\n" for c, t in ch) + "\n" if ch else ""
    body = f"{H['desc']}\n\n{H['pin']}\n\n{chap}This is Offside, a small town where football is the law. Every film is one strange rule, one very bad day and one football.\n\nEverything here is made up: the town, the people, the rules and the scores. Drawn with code, with an AI voice. No real players, clubs or competitions.\n\n{' '.join(hs)}"
    d = dict(id=i, series="Offside, the town where football is the law", title=title, title_alternatives=[q.strip() for q in H.get("alt", "").split("/") if q.strip()], description=body, main_keyword=g[0], keywords=g[:8], tags=g, hashtags=hs,
             category="Comedy", category_id="23", language="en", default_audio_language="en-US", hook=H["hook"].replace("/", " "), town_law=H["rule"], pinned_comment=H["pin"],
             video=f"{i}.mp4", thumbnail=f"{i}.jpg", thumbnail_text=H["thumb"].replace("/", " "), subtitles=f"{i}.srt",
             format="1920x1080, 30 fps" if i[0] == "L" else "1080x1920, 30 fps", seconds=round(T["end"], 1), words=P["words"], ai_voice=True, made_for_kids=None, made_for_kids_note="The owner decides this when uploading.",
             chapters=[dict(at=round(t), title=c) for c, t in ch], end_screen=dict(start=round(T["end"] - 20, 2), end=round(T["end"], 2), elements=["subscribe", "video: best for viewer", "playlist"]) if P.get("close") else None, upload=dict(privacy="private until the owner says so", playlist="Offside: The Town Where Football Is the Law", comments="on"))
    json.dump(d, open(f"{home(i)}/{i}.json", "w", encoding="utf8"), ensure_ascii=False, indent=1)


def poster(i):
    run("node", f"{HERE}/shoot.mjs", work(i), "--poster", f"{home(i)}/{i}.jpg")


def test(i, f):
    "the finished film: length, size, loudness, black or standing picture"
    q = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration,size:stream=codec_type,width,height,r_frame_rate,duration", "-of", "json", f], capture_output=True, text=True, check=True).stdout)
    v, a = [next(s for s in q["streams"] if s["codec_type"] == k) for k in ("video", "audio")]
    d, bad = float(q["format"]["duration"]), []
    if (v["width"], v["height"], v["r_frame_rate"]) != ((1920, 1080, "30/1") if i[0] == "L" else (1080, 1920, "30/1")):
        bad.append(f"size {v['width']}x{v['height']} {v['r_frame_rate']}")
    if i[0] == "S" and not 149.5 <= d <= 175.5:
        bad.append(f"{d:.1f} s long")
    if i[0] == "L" and not 600 <= d <= 901:
        bad.append(f"{d:.1f} s long")
    if abs(float(v["duration"]) - float(a["duration"])) > 0.25:
        bad.append("picture and sound differ in length")
    e = subprocess.run(["ffmpeg", "-hide_banner", "-i", f, "-vf", "scale=270:-2,blackdetect=d=0.15:pix_th=0.06,freezedetect=n=0.0004:d=1.6", "-af", "ebur128=peak=true,silencedetect=n=-50dB:d=1.5", "-f", "null", "-"], capture_output=True, text=True).stderr
    I, pk = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", e)[-1]), float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", e)[-1])
    if abs(I + 14) > 1:
        bad.append(f"{I} LUFS")
    if pk > -0.5:
        bad.append(f"peak {pk}")
    for k, w in (("black_start", "black picture"), ("freeze_start", "standing picture"), ("silence_start", "silence")):
        for t in re.findall(k + r"[:=]\s*(-?[\d.]+)", e):
            bad.append(f"{w} at {t}")
    return dict(id=i, seconds=round(d, 1), mb=round(int(q["format"]["size"]) / 1e6, 1), lufs=I, peak=pk, problems=bad)


def main():
    if sys.argv[1] == "test":  # a finished film: make.py test S01 some/where/S01.mp4
        r = test(sys.argv[2], sys.argv[3])
        print(json.dumps(r))
        raise SystemExit(bool(r["problems"]))
    what, ids = sys.argv[1], [a for a in sys.argv[2:] if re.fullmatch(r"[SL]\d+", a)]
    late = 0
    for i in ids:
        t0 = time.time()
        try:
            P = plan(i)
            gate(i, P, what == "look")
        except SystemExit:
            if len(ids) == 1:
                raise
            late = 1
            continue
        w = work(i)
        if what == "look":
            g = w + "/guess"
            os.makedirs(g, exist_ok=True)
            json.dump(P, open(g + "/plan.json", "w"))
            run("python3", f"{HERE}/voice.py", g + "/plan.json", g, "--guess", stdout=subprocess.DEVNULL)
            run("node", f"{HERE}/shoot.mjs", g, "--sheet", f"{w}/sheet.jpg", "1", stdout=subprocess.DEVNULL)
            run("node", f"{HERE}/shoot.mjs", g, "--poster", f"{w}/poster.jpg")
        if what in ("film", "voice"):
            run("python3", f"{HERE}/voice.py", f"{w}/plan.json", w)
            print(i, srt(i), "subtitles", flush=True)
            seo(i, P)
            poster(i)
        if what == "seo":
            srt(i), seo(i, P), poster(i)
        if what == "film":
            run("python3", f"{HERE}/mix.py", w)
            run("node", f"{HERE}/shoot.mjs", w, f"{w}/picture.mp4")
            f = os.path.join(ROOT, "out", "offside", i + ".mp4")
            run("ffmpeg", "-y", "-v", "error", "-i", f"{w}/picture.mp4", "-i", f"{w}/sound.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-metadata", f"title={P['head']['title']}", "-movflags", "+faststart", "-shortest", f)
            r = test(i, f)
            json.dump(r, open(f"{w}/test.json", "w"))
            run("node", f"{HERE}/shoot.mjs", w, "--sheet", f"{w}/sheet.jpg", "1", stdout=subprocess.DEVNULL)
            print(json.dumps(r), f"{time.time() - t0:.0f} s of work", flush=True)
            if r["problems"]:
                raise SystemExit(1)
    raise SystemExit(late)


if __name__ == "__main__":
    main()
