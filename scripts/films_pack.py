"""python3 scripts/films_pack.py RUN 13 15 19 ...  ->  out/pack/01 .. : what the owner uploads, in the order given.

RUN is the "Render a batch" run that made the films.  Every film gets four files with one name (place, then title): the lighter video
(under 400 MB), thumbnail, subtitles, words.  The subtitles are also copied to films/srt/.  Letters, digits, spaces and . _ - only."""
import json, os, re, shutil, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
run, numbers = sys.argv[1], [int(a) for a in sys.argv[2:]]
os.makedirs("films/srt", exist_ok=True)
for i, n in enumerate(numbers, 1):
    d = json.load(open(f"films/seo/{n:03}.json", encoding="utf8")); title = d["title"].replace(" | Stickman Football", "")
    name = f"{i:02} - " + re.sub(r" +", " ", re.sub(r"[^A-Za-z0-9 ._-]", "", re.sub(r"(: |\? |, )", " - ", title))).strip()
    out, tmp = f"out/pack/{i:02}", f"out/pack/tmp{n}"; os.makedirs(out, exist_ok=True)
    subprocess.run(["gh", "run", "download", run, "-R", "thuexemayhanoi/bongda", "-n", "light-" + d["key"], "-D", tmp], check=True)
    os.replace(tmp + "/light.mp4", f"{out}/{name}.mp4"); shutil.copy(tmp + "/captions.srt", f"films/srt/{n:03}.srt"); os.replace(tmp + "/captions.srt", f"{out}/{name}.srt"); shutil.rmtree(tmp)
    shutil.copy(f"films/thumbs/{n:03}.jpg", f"{out}/{name}.jpg")
    open(f"{out}/{name}.txt", "w", encoding="utf8").write("\n".join(["TIÊU ĐỀ (dán vào Title):", "", d["title"], "", "", "MÔ TẢ (dán vào Description):", "", d["description"], "", "", "THẺ (dán vào Tags):", "", ", ".join(d["tags"]), "", "", "CÀI ĐẶT:", "", "Danh sách phát: " + d["playlist"], "Không dành cho trẻ em", "Danh mục: Thể thao", "Ngôn ngữ video và phụ đề: Tiếng Anh", "Phụ đề: file .srt cùng tên (chọn Có thời gian)", ""]))
    print(name, round(os.path.getsize(f"{out}/{name}.mp4") / 1048576), "MB")
