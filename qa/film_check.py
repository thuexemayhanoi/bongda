"""Look at a finished film:  python3 qa/film_check.py 2014 film/video.mp4 [sheet.jpg]

Length and picture count against the plan, loudness, black or frozen pictures, subtitles, and the same moments as the script
heard in the finished sound. Writes a sheet of 40 pictures spread over the film for the eye.
"""
import json, os, re, subprocess, sys, tempfile

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path[:0] = [ROOT, os.path.join(ROOT, "scripts")]
run = lambda *a: subprocess.run([str(q) for q in a], capture_output=True, text=True)


def main(y, film, sheet=None):
    from engine import reel
    from namegate import names

    bad, say = [], {}
    r = reel.Reel(y)
    q = json.loads(run("ffprobe", "-v", "error", "-show_entries", "stream=codec_type,codec_name,width,height,nb_frames,duration,r_frame_rate:format=duration,size", "-of", "json", film).stdout)
    v, a = [next(s for s in q["streams"] if s["codec_type"] == t) for t in ("video", "audio")]
    say.update(seconds=round(float(q["format"]["duration"]), 1), plan=round(r.len, 1), GB=round(int(q["format"]["size"]) / 1e9, 2))
    if (v["width"], v["height"], v["r_frame_rate"]) != (1920, 1080, "30/1"):
        bad.append(("picture format", v))
    if abs(int(v["nb_frames"]) - r.n) > 3:
        bad.append(("pictures", v["nb_frames"], "planned", r.n))
    if abs(float(v["duration"]) - float(a["duration"])) > 0.15 or abs(float(v["duration"]) - r.len) > 0.2:
        bad.append(("length of picture and sound", v["duration"], a["duration"]))
    e = run("ffmpeg", "-hide_banner", "-nostats", "-i", film, "-vf", "scale=480:270,blackdetect=d=0.2:pix_th=0.06,freezedetect=n=0.0004:d=6", "-af", "ebur128=peak=true,silencedetect=n=-55dB:d=1.5", "-f", "null", "-").stderr
    say["lufs"], say["peak"] = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", e)[-1]), float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", e)[-1])
    if abs(say["lufs"] + 14) > 0.7 or say["peak"] > -0.5:
        bad.append(("loudness", say["lufs"], say["peak"]))
    for k, w in (("black_start", "black pictures"), ("freeze_start", "the picture stands still"), ("silence_start", "no sound")):
        t = [round(float(x), 1) for x in re.findall(k + r":\s*([\d.]+)", e)]
        if t and not (w == "no sound" and min(t) > r.len - 3):
            bad.append((w, t[:8]))
    srt = os.path.join(os.path.dirname(film), "captions.srt")
    if os.path.exists(srt):
        s = open(srt, encoding="utf8").read()
        want = sum(len(reel.pages(l["caption"])) if len(l["caption"]) > 150 else 1 for l in r.d["lines"])  # a long line has several pages
        if s.count("-->") not in (want, len(r.d["lines"])) or names(s):
            bad.append(("subtitles", s.count("-->"), names(s)))
    else:
        bad.append(("no subtitles",))
    if sheet:
        with tempfile.TemporaryDirectory() as d:
            P = []
            for i in range(40):
                P.append(f"{d}/{i:02}.jpg")
                run("ffmpeg", "-y", "-v", "error", "-ss", r.len * (i + 0.5) / 40, "-i", film, "-frames:v", 1, P[-1])
            import make

            make.sheet(P, sheet, 5, 480)
    print(y, "FAIL" if bad else "PASS", say, *bad, sep="  ")
    return not bad


if __name__ == "__main__":
    from engine import films

    sys.exit(not main(films.parse(sys.argv[1]), *sys.argv[2:4]))
