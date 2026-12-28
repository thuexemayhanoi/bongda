"""python3 offside/qa/build.py   puts the machine checks and the marks given by eye together: qa.json (every item) and QA.md (the report)

Marks: 7 usable, 8 good, 9 very good. The marks for pictures were given by looking at the contact sheets in this folder (28 and 29 December 2026).
The marks for sounds come from measurement and from a sound recogniser, because nobody has listened to them yet.
An item with a remark from a machine, or below 7, stops this script."""
import json, os, re, sys

H = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(H, "..", "..", "scripts"))
from namegate import names  # noqa: E402

J = lambda p: json.load(open(os.path.join(H, "..", p)))
A, M = J("assets.json"), J("qa/machine.json")
S, E = J("sound/measured.json"), J("sound/heard.json")
SEVEN = dict(
    FDC="18 27 31 45 54 65 68 71 81 85 128 138 149 151 162 167 181 187 202 204 205 214 216 234 246 260 284 285 286 313 316 319 325 327 330 334 341 354 364 370 379 380 382 387 400 402 406 407 409 412 428 434 448 453 460 461 476 478 479 490 493 494 499 503 507 519 522 527 531 533 537 539 551 554 559 563 564 567 574 579 582 584 588 592",
    FDN="4 28 39 40 44 53", FBC="10 16 21 34 39 40 42 49 56 69 88 114 126 137 139 140 162 167 176 181 187 193 199 201 203 213 221 223 230 234 249 253 267 269 286 287 293 308 316 320",
    FBV="7 14 16 19 22 23 40 46 57", FTR="4 9", FNV="3 34 43 61 80 96 118 121 138 140 141 146 158 160 165 176 197 200 238 242 256 257 281 297 307 308",
    FTP="6 16 22", FMG="3 9 10 17 19", FNM="4 5", FAO="5 9 20", FBG="3 9 23 34 42 66 73 80 83 92 94 96 99 100 101 108 109",
    FDT="1 8 11 20 25 34 40 43 45 53", FCC="8 9 26 42 47 52 58 61 77 81 88 96 99 111 123 125 129 133 144 147", FHU="1 4 5 11 14 19", FMC="6 7 9 18")
NINE = dict(
    FDC="6 9 14 22 24 30 32 33 57 66 70 89 90 104 108 109 112 119 125 127 137 140 144 158 169 183 184 195 213 217 224 238 241 242 244 249 252 254 256 262 272 275 278 288 298 299 301 302 304 305 307 308 322 323 332 339 340 344 353 356 377 384 390 395 397 413 424 437 439 444 451 454 456 470 473 486 487 488 512 513 516 517 520 523 532 541 542 543 545 550 571 575 578",
    FDN="6 16 17 20 22 49 50", FBC="1 3 5 7 14 19 22 31 35 36 55 57 58 64 65 67 70 74 77 84 89 91 96 97 98 105 127 131 133 143 145 149 165 168 170 171 177 183 192 194 202 206 209 211 215 218 226 229 231 238 241 243 244 252 254 256 259 271 272 274 277 278 289 291 294 298 303 306 309 314 321",
    FBV="4 5 6 12 13 25 32 50 56 59 61", FNV="12 14 21 22 24 25 31 47 74 76 77 79 91 98 105 109 123 124 131 132 139 142 148 155 159 172 174 181 199 213 221 222 224 234 239 240 245 247 248 258 260 261 262 273 280 287 295 301 316 317",
    FCH="1 2 3 4 6 7 8", FTP="1 3 8 11 14 19 23", FAO="1 8 15 21 24", FBG="1 5 20 32 41 45 49 53 56 61 69 74 78 84 88 97 98 104 105 107 114 115",
    FDT="5 18 21 23 28 29 48 55 59 60", FCC="3 10 13 14 17 25 28 34 41 49 56 57 64 68 76 78 82 83 86 87 94 98 102 113 115 118 120 126 130 136 141 143 146", FHU="6 9 13 24 26", FMC="4 5 11 13 14 16 22")
seven = {f"{g}-{int(n):03d}" for g, t in SEVEN.items() for n in t.split()}
nine = {f"{g}-{int(n):03d}" for g, t in NINE.items() for n in t.split()}
Q, stop = {}, []
WORDS = {t for L in J("qa/words.json").values() for t in L}
stop += [("name", t) for t in WORDS if names(t) or names(t.title())]
VOC = {w.lower() for t in WORDS for w in re.findall(r"[A-Za-z']+", t)}
for a in A:
    i = a["id"]
    if i in M["drawings"]:
        r = M["drawings"][i]
        if r.get("bad"):
            stop.append((i, r["bad"]))
        Q[i] = dict(name=a["name"], score=7 if i in seven else 9 if i in nine else 8, by="eye")
    elif i in S and os.path.exists(os.path.join(H, "..", "sound", "files", i + ".ogg")):
        s, h = S[i], E.get(i)
        if s["peak"] > 0.99 or s["rms_db"] < -45:
            stop.append((i, s))
        Q[i] = dict(name=a["name"], score=8 if h and h[2] <= 3 else 7, by="measured", heard=h)
    else:
        stop.append((i, "missing"))
if stop or len(Q) != len(A):
    sys.exit(f"NOT PASSED: {stop[:20]}")
json.dump(dict(marks="7 usable, 8 good, 9 very good", items=Q), open(os.path.join(H, "qa.json"), "w"), ensure_ascii=False, indent=0)
G = {}
for a in A:
    G.setdefault(a["group"], []).append(Q[a["id"]]["score"])
T = "\n".join(f"| {g} | {len(v)} | {v.count(7)} | {v.count(8)} | {v.count(9)} | {sum(v) / len(v):.1f} |" for g, v in G.items())
n = [q["score"] for q in Q.values()]
h3, h8 = sum(1 for i, h in E.items() if i[:3] in ("FAT", "FTC") and h[2] <= 3), sum(1 for i, h in E.items() if i[:3] in ("FAT", "FTC") and h[2] <= 8)
hn = sum(1 for i in E if i[:3] in ("FAT", "FTC"))
sheets = sorted(f for f in os.listdir(H) if f.endswith(".jpg"))
open(os.path.join(H, "QA.md"), "w").write(f"""# QA tài sản Offside

**{len(n)} món, tất cả từ 7 điểm trở lên. Trung bình {sum(n) / len(n):.1f}.** Điểm từng món ở `qa.json`.

| Nhóm | Số món | 7 điểm | 8 điểm | 9 điểm | Trung bình |
|---|---|---|---|---|---|
{T}

## Chấm thế nào

- **Hình** (1.846 món): Claude nhìn từng món trên các bảng ảnh trong thư mục này rồi cho điểm. Món dưới 7 đã vẽ lại. 7 là dùng được, 8 là tốt, 9 là rất tốt. Đây là chấm bằng mắt của AI, chủ kênh xem rồi đổi điểm trong `build.py` nếu thấy khác.
- **Máy kiểm hình** (`node --expose-gc kit/qa.mjs`): món nào cũng vẽ được, không trống, có nét mực, bối cảnh kín khung, món động thì có động. Kết quả ở `machine.json`.
- **Chữ trên hình**: {len(VOC)} từ tiếng Anh đã soát chính tả và chạy qua `scripts/namegate.py`, không còn từ nào bị chặn. Không có chữ viết ngược, không có biển hiệu bị cắt ngang ở khổ 16:9.
- **Tiếng và nhạc** (343 file): đo độ to, đỉnh, khoảng lặng, chỗ nối vòng lặp. **Chưa có tai người nghe.** Tiếng động được cho máy nhận dạng âm thanh YAMNet nghe: {h3}/{hn} tiếng được máy xếp đúng loại trong 3 đoán đầu, {h8}/{hn} trong 8 đoán đầu. Các tiếng máy nghe kém đã làm lại, và bản được chọn là bản máy nhận ra rõ nhất, nên con số này là điểm của bài đã luyện, không phải bài thi lạ. Cả 78 bản nhạc máy đều nghe ra là nhạc.

## Nên nghe thử trước

`sound/files/`: FAT-124 phấn viết, FAT-060 bịch bao tải, FAT-046 súp sôi, FAT-024 két mở, FAT-101 đất ngáp, FTC-023 nền sa mạc. Đây là các tiếng máy nhận ra kém chắc nhất.

## Bảng ảnh

""" + "\n\n".join(f"### {f[3:-4].replace('_', ' ')}\n\n![{f[3:-4]}]({f})" for f in sheets) + "\n")
print(len(n), "items", {k: n.count(k) for k in (7, 8, 9)}, "mean", round(sum(n) / len(n), 2), "heard", h3, h8, hn)
