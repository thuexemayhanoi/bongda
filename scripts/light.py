"""light.py video.mp4 light.mp4: a copy of a finished film, Full HD still, under 400 MB: what fits in the chat."""
import os, subprocess, sys

src, out = sys.argv[1:3]
seconds = lambda f: float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f], capture_output=True, text=True, check=True).stdout)
rate = int(375 * 8388.608 / seconds(src) - 160)
# one quick pass: 25 minutes on a GitHub machine instead of 90, and the eye sees no difference in flat colours
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", src, "-c:v", "libx264", "-preset", "faster", "-tune", "animation", "-b:v", f"{rate}k", "-maxrate", "6000k", "-bufsize", "12000k", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", out], check=True)
mb = os.path.getsize(out) / 1048576
print(round(mb), "MB,", rate, "kbit/s,", seconds(src), seconds(out))
assert mb < 396 and abs(seconds(src) - seconds(out)) < 0.2
