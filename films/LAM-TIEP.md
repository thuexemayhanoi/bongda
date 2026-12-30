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
