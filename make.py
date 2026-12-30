"""One command for everything.  python3 make.py <what> <year> [...]

  setup              what is installed, what is missing
  check              all quality checks
  stills 2014        the key moments as pictures, for approval, before any video        out/2014/stills/ and stills.jpg
  stills 2014 90 1300.5     pictures at these seconds
  thumb 2014         three thumbnails 1280 x 720                                         out/2014/thumb_*.jpg
  srt 2014           subtitles for YouTube                                               out/2014/captions.srt
  voice 2014         record the commentary and listen back to it                         out/2014/voice/
  sound 2014         commentary, stands, instruments, music                              out/2014/sound.wav
  video 2014         pictures and sound together, only when the owner has said so        out/2014/video.mp4
  video 1            the same for film 001 of films/ (club and Euro matches): number or whole key
  video 2014 --from 1290 --to 1320      a part of it                                     out/2014/part_1290_1320.mp4
  preview 2014 1290 1312    a 3D page for a phone: turn the camera yourself              out/2014/preview/

A stopped run goes on where it was. --jobs N: how many pictures are drawn at once (default: half the processors, at least 2).
"""
import argparse, glob, json, math, os, shutil, subprocess, sys, time

ROOT = os.path.dirname(os.path.abspath(__file__))
os.chdir(ROOT)
sys.path.insert(0, ROOT)
sh = lambda *a, **k: subprocess.run([str(q) for q in a], check=True, **k)
NODE = "web/render.mjs"
T = lambda s: f"{int(s // 60)}:{int(s % 60):02}"


def node_ready():
    if not os.path.exists("web/node_modules/three"):
        sh("npm", "ci", "--silent", "--no-audit", "--no-fund", cwd="web")


def setup():
    ok = True
    for n, t in (("ffmpeg", shutil.which("ffmpeg")), ("node", shutil.which("node")), ("npm", shutil.which("npm"))):
        print("ok     " if t else "MISSING", n)
        ok &= bool(t)
    for m in "numpy scipy cairocffi cv2 soundfile kokoro_onnx faster_whisper".split():
        t = subprocess.run([sys.executable, "-c", f"import {m}"], capture_output=True).returncode == 0
        print("ok     " if t else "MISSING", "python", m)
        ok &= t
    d = os.path.expanduser("~/.cache/kokoro")
    for f in ("kokoro-v1.0.onnx", "voices-v1.0.bin"):
        if not os.path.exists(f"{d}/{f}"):
            os.makedirs(d, exist_ok=True)
            sh("curl", "-fsSL", "--retry", "3", "-o", f"{d}/{f}.tmp", f"https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/{f}")
            os.replace(f"{d}/{f}.tmp", f"{d}/{f}")
        print("ok      voice model", f)
    os.makedirs(os.path.expanduser("~/.fonts"), exist_ok=True)
    for f in glob.glob("assets/fonts/*.ttf"):
        shutil.copy(f, os.path.expanduser("~/.fonts"))
    if shutil.which("fc-cache"):
        sh("fc-cache", "-f")
    node_ready()
    print("ok      three.js", json.load(open("web/node_modules/three/package.json"))["version"])
    sys.exit(not ok)


def moments(r):
    "one picture for everything that is worth approving"
    out, seen, kinds = [], {}, "pens board end sub big".split()
    for q in r.cuts:
        t = (q["a"] + q["b"]) / 2
        f = r.frame(t)
        K = [k for k in kinds if k in f["o"]] + [q["cam"]] + ([q["png"]] if q.get("png") else []) + (["booking"] if any(m["prop"] in ("yellow", "red") for m in f["men"]) else [])
        if any(seen.get(k, 0) < (12 if k == "big" else 6 if k == "booking" else 1) for k in K if k in kinds or k == "booking") or any(k not in seen for k in K):
            out.append(t)
        for k in K:
            seen[k] = seen.get(k, 0) + 1
    return out


def sheet(files, out, cols=4, w=640):
    import cv2, numpy as np

    I = [cv2.resize(cv2.imread(f), (w, w * 9 // 16), interpolation=cv2.INTER_AREA) for f in files]
    while len(I) % cols:
        I.append(np.zeros_like(I[0]))
    cv2.imwrite(out, np.vstack([np.hstack(I[k : k + cols]) for k in range(0, len(I), cols)]), [1, 88])


def stills(y, times, d):
    from engine import export, reel

    node_ready()
    r = reel.Reel(y)
    times = times or moments(r)
    look = f"{d}/look"
    export.assets(r, look)
    json.dump([export.pack(r.frame(t)) for t in times], open(f"{look}/f_00000.json", "w"), separators=(",", ":"))
    shutil.rmtree(f"{d}/stills", ignore_errors=True)
    sh("node", NODE, "all", look, f"{d}/stills")
    F = []
    for f, t in zip(sorted(glob.glob(f"{d}/stills/p_*.jpg")), times):
        F.append(f"{d}/stills/{int(t // 60):02}m{t % 60:05.2f}s.jpg")
        os.replace(f, F[-1])
    sheet(F, f"{d}/stills.jpg")
    print(len(F), f"pictures in {d}/stills, all together in {d}/stills.jpg")


def srt(y, d):
    import soundfile as sf

    S = json.load(open(f"matches/{y}/script.json", encoding="utf8"))
    st = lambda t: f"{int(t // 3600):02}:{int(t // 60) % 60:02}:{int(t) % 60:02},{int(round(t % 1 * 1000)) % 1000:03}"
    out = []
    from engine import reel

    for l in S["lines"]:
        p = f"{d}/voice/{l['id']}.wav"
        a, b = l["start"], l["start"] + sf.info(p).duration if os.path.exists(p) else l["end"]
        b = max(b, a + 0.8)
        P = reel.pages(l["caption"]) if len(l["caption"]) > 150 else [l["caption"]]
        for q in P:
            e = a + (b - a) * len(q) / sum(map(len, P[P.index(q) :]))
            w = q.split()
            cut = min(range(1, len(w) + 1), key=lambda k: abs(len(" ".join(w[:k])) - len(" ".join(w[k:]))) - (12 if w[k - 1][-1] in ".!?," else -12 if k < len(w) and w[k - 1][0].isupper() and w[k][0].isupper() else 0)) if len(q) > 42 else len(w)
            out.append(f"{len(out) + 1}\n{st(a)} --> {st(e)}\n" + "\n".join(filter(None, (" ".join(w[:cut]), " ".join(w[cut:])))) + "\n")
            a = e
    open(f"{d}/captions.srt", "w", encoding="utf8").write("\n".join(out))
    print(len(out), "subtitles in", f"{d}/captions.srt")


def gate(y, d=None, r=None):
    "no name of a presenter or a reading voice: script, screen, recordings, subtitles"
    sys.path.insert(0, f"{ROOT}/scripts")
    import namegate

    if not namegate.gate(y, d, r):
        sys.exit("a name of a voice or a presenter, or a recording nobody listened to: change the script or record again")


def voice(y, d):
    gate(y)
    sh(sys.executable, "scripts/voice.py", f"matches/{y}/script.json", f"{d}/voice")


def draw(y, d, chunks, jobs):
    "pictures of these ten second pieces, a few at a time; pieces that exist are kept"
    from engine import export, reel

    node_ready()
    todo = [i for i in chunks if not os.path.exists(f"{d}/v_{i:05d}.mp4")]
    print(f"{len(chunks)} pieces, {len(chunks) - len(todo)} already there", flush=True)
    if not todo:
        return
    r = reel.Reel(y)
    export.assets(r, d)
    t0, per = time.time(), 5
    for k in range(0, len(todo), jobs * per):
        L = todo[k : k + jobs * per]
        for i in L:
            if not os.path.exists(f"{d}/f_{i:05d}.json"):
                export.chunk(r, i, f"{d}/f_{i:05d}.json")
        P = [subprocess.Popen(["node", NODE, "chunk", d, *map(str, L[j::jobs])], stdout=subprocess.DEVNULL) for j in range(min(jobs, len(L)))]
        if any([p.wait() for p in P]):
            sys.exit("drawing stopped; run the same command again to go on")
        for i in L:
            os.remove(f"{d}/f_{i:05d}.json")
        n = k + len(L)
        s = (time.time() - t0) / n
        print(f"{n}/{len(todo)} pieces, {s:.0f} s each, {T(s * (len(todo) - n))} left", flush=True)


def wide(y):
    "ten second pieces with a caption that was wider than the picture before long captions were cut into pages"
    from PIL import ImageFont

    f = ImageFont.truetype("assets/fonts/BarlowCondensed-Bold.ttf", 50)
    out = set()
    for l in json.load(open(f"matches/{y}/script.json", encoding="utf8"))["lines"]:
        w = l["caption"].split()
        if len(l["caption"]) > 150 and min(max(f.getlength(" ".join(w[:k])), f.getlength(" ".join(w[k:]))) for k in range(1, len(w))) > 1780:
            out |= set(range(int(max(l["start"] - 0.1, 0) // 10), int((l["end"] + 0.2) // 10) + 1))
    return sorted(out)


def join(d, chunks, sound, out, cut=None):
    if gone := [i for i in chunks if not os.path.exists(f"{d}/v_{i:05d}.mp4")]:
        sys.exit(f"{len(gone)} of {len(chunks)} picture files are missing, the first is v_{gone[0]:05d}.mp4: nothing was joined")
    open(f"{d}/list.txt", "w").write("".join(f"file 'v_{i:05d}.mp4'\n" for i in chunks))
    sh("ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", 0, "-i", f"{d}/list.txt", "-i", sound, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-shortest", "-movflags", "+faststart", out)
    q = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,duration,width,height,nb_frames", "-of", "json", out], capture_output=True, text=True).stdout)["streams"]
    print(out, q)


def video(y, d, a, b, jobs):
    from engine import mix, reel

    r = reel.Reel(y)
    n = math.ceil(r.n / 300)
    gate(y, None, r)
    if a is None and b is None:
        voice(y, d)
        srt(y, d)
        gate(y, d)
        if not os.path.exists(f"{d}/sound.wav"):
            mix.mix(y, d)
        draw(y, d, range(n), jobs)
        return join(d, range(n), f"{d}/sound.wav", f"{d}/video.mp4")
    i0, i1 = int((a or 0) // 10), min(n, math.ceil((b or r.len) / 10))
    draw(y, d, range(i0, i1), jobs)
    keep = f"{d}/sound.wav.keep"
    if os.path.exists(f"{d}/sound.wav"):
        os.replace(f"{d}/sound.wav", keep)
    mix.mix(y, d, i0 * 10, min(i1 * 10, r.len))
    os.replace(f"{d}/sound.wav", f"{d}/part.wav")
    if os.path.exists(keep):
        os.replace(keep, f"{d}/sound.wav")
    join(d, range(i0, i1), f"{d}/part.wav", f"{d}/part_{i0 * 10}_{i1 * 10}.mp4")


def preview(y, a, b, d):
    from engine import export, reel

    node_ready()
    p = f"{d}/preview"
    shutil.rmtree(p, ignore_errors=True)
    os.makedirs(f"{p}/scene")
    r = reel.Reel(y)
    export.assets(r, f"{p}/scene")
    os.replace(f"{p}/scene/crowd.bin", f"{p}/scene/crowd.dat")
    shutil.rmtree(f"{p}/scene/cards")
    json.dump([export.pack(r.frame(a + n / 30)) for n in range(int((b - a) * 30))], open(f"{p}/scene/frames.json", "w"), separators=(",", ":"))
    n = sum(os.path.getsize(q) for q in glob.glob(f"{p}/scene/*"))
    open(f"{p}/index.html", "w", encoding="utf8").write(open("web/index.html", encoding="utf8").read().replace('data-bytes="4300000"', f'data-bytes="{n}"'))
    os.makedirs(f"{p}/fonts")
    for f in glob.glob("assets/fonts/*.ttf"):
        shutil.copy(f, f"{p}/fonts")
    sh("npx", "esbuild", "preview.js", "--bundle", "--minify", "--format=esm", "--log-level=warning", f"--outfile={ROOT}/{p}/app.js", cwd="web")
    F = [q for q in glob.glob(p + "/**", recursive=True) if os.path.isfile(q)]
    print(p, len(F), "files,", round(sum(map(os.path.getsize, F)) / 1e6, 1), "MB. Look at it: python3 -m http.server -d", p)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("what", choices="setup check stills thumb srt voice sound video draw fix join preview".split())
    p.add_argument("year", nargs="?", help="2014, or the number or key of a film in films/")
    p.add_argument("rest", type=float, nargs="*")
    p.add_argument("--from", dest="a", type=float)
    p.add_argument("--to", dest="b", type=float)
    p.add_argument("--jobs", type=int, default=max(2, (os.cpu_count() or 2) // 2))
    q = p.parse_args()
    if q.what == "setup":
        setup()
    if q.what == "check":
        sys.exit(subprocess.run([sys.executable, "qa/check.py"]).returncode)
    from engine import films

    q.year = films.parse(q.year) if q.year else None
    if not q.year or not os.path.exists(f"matches/{q.year}"):
        p.error("which match? years: " + " ".join(sorted(f for f in os.listdir("matches") if os.path.isdir(f"matches/{f}"))))
    y, d = q.year, f"out/{q.year}"
    os.makedirs(d, exist_ok=True)
    if q.what == "stills":
        stills(y, q.rest, d)
    if q.what == "thumb":
        from engine import thumb

        thumb.make(y, d)
    if q.what == "srt":
        srt(y, d)
    if q.what == "voice":
        voice(y, d)
    if q.what == "sound":
        from engine import mix

        mix.mix(y, d)
    if q.what == "video":
        video(y, d, q.a, q.b, q.jobs)
    if q.what == "draw":  # for the parallel machines: python3 make.py draw 2014 <part> <of>
        from engine import reel

        n = math.ceil(reel.Reel(y).n / 300)
        draw(y, d, range(int(q.rest[0]), n, int(q.rest[1])), q.jobs)
    if q.what == "fix":  # films drawn before 31 Dec 2026: only the pieces with a caption that ran off the picture
        draw(y, d, wide(y), q.jobs)
    if q.what == "join":
        if os.path.exists(p := f"{d}/voice/heard.json"):  # recordings made before 31 Dec 2026 keep the listener's own spelling
            sys.path.insert(0, f"{ROOT}/scripts")
            from voice import respell

            H = json.load(open(p, encoding="utf8"))
            for l in json.load(open(f"matches/{y}/script.json", encoding="utf8"))["lines"]:
                if (h := H.get(l["id"])) and h.get("heard"):
                    h["heard"] = respell(l["text"], h["heard"])
            json.dump(H, open(p, "w", encoding="utf8"), ensure_ascii=False)
        srt(y, d)
        gate(y, d)
        join(d, range(len(glob.glob(f"{d}/v_*.mp4"))), f"{d}/sound.wav", f"{d}/video.mp4")
    if q.what == "preview":
        preview(y, *q.rest, d)
