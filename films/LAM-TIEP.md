# Hoàn thành 100 phim: làm tới đâu, làm tiếp thế nào

Chủ kênh đã duyệt sẵn (30/12/2026): làm hết ma trận, không hỏi duyệt, vừa làm vừa tải lên kênh và hẹn giờ, SEO đủ. Không đăng sớm hơn giờ hẹn, không sửa lô 1.

**Kịch bản: đủ 100/100** (31/12/2026). Còn lại là kiểm trên GitHub, dựng, tải lên.

## Lịch đăng

Mỗi ngày một phim, 08:00 giờ Việt Nam (20:00 New York). Thứ tự `order`: 013=21, 015=22, 019=23, 021=24, 022=25, 023=26, 025=27, 026=28, 027=29, 029 đến 039 = 30 đến 40, 040=41, 041=42, 042=43, rồi từ 044 trở đi order đúng bằng số phim. Ngày đăng = 31/12/2026 cộng `order` ngày. Phim nào lên rồi: `films/youtube.json`.

## Vòng làm việc

1. `films/tools/chk.sh N` kiểm trên máy, `films/tools/push.sh "lời nhắn"`, `films/tools/go.sh look N N` cho GitHub kiểm.
2. Xong thì `grab.sh <run>`, `sheet.py N N` rồi nhìn `/tmp/sheet.jpg`. Không có BAD thì `lock.sh N N` (đặt `done yes` và ảnh bìa), push, `go.sh batch N N` để dựng.
3. Phim dựng xong có `film-`, `light-`, `report-`. `report` phải PASS. Hỏng tiếng: sửa, push, chạy `render.yml` với `pieces=<run đã vẽ hình>`, `light=true`.
4. Tải lên qua Chrome của chủ kênh: `films/upload/README.md` (`get.sh`, `send.sh`, `studio.js`, `rec.py`).
5. Phim đang chờ gì: `gh run list`, và dòng `done yes` trong `films/NNN.txt`.

Phim đã khóa thì không sửa `engine/director.py` theo cách làm đổi chúng.

## 31/12/2026: chữ phụ đề tràn mép hình

Câu dài hơn khoảng 190 ký tự bị cắt hai mép. `engine/reel.py` (`pages`) giờ chia câu dài thành từng trang. Phim vẽ trước 03:00 ngày 31/12 thì sửa như sau, không vẽ lại cả phim:

- Trên GitHub: `batch.yml` với `pieces=<run đã vẽ>` và `keep=true` (giữ tiếng cũ, chỉ vẽ lại các đoạn 10 giây có chữ tràn). Đang chạy: 031, 033, 040, 041, 045, 048, 050, 051, 058, 059, 061, 062.
- Trên máy này: `python3 make.py fix N --jobs 1` rồi `films/tools/splice.sh <run có film-> N ORDER` (ra `pack.mp4` để tải lên). 029 và 033 làm cách này. 039 do run 52767036009 vẽ nên cũng phải làm cách này.

Tất cả phim còn lại đã nằm trong hàng dựng: run 52829155942 (034 đến 049), 52829225856 (052 đến 100). Không còn phim nào chờ kiểm. Danh sách phát "Premier League Classics" đã tạo.
