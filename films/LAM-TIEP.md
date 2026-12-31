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

## Trạng thái 31/12/2026, 08:00

- Đang chờ gì, phim nào xong mà chưa lên kênh: `films/tools/state.sh` (một dòng mỗi lượt, `ready:` là đã có bản nhỏ để tải lên). Đã lên kênh: `films/youtube.json`.
- Tải lên: `get.sh <run> N ORDER`, gửi `pack.mp4` qua vidIQ (`send.sh`), rồi các bước trong `films/upload/README.md`. Làm từng phim một trong một thẻ, vì Chrome cho thẻ nền ngủ.
- **Ảnh bìa**: YouTube giới hạn số ảnh bìa mỗi ngày. Phim nào `thumbnail: false` trong `youtube.json` là chưa có. `films/upload/thumbs.py` gói các ảnh thiếu vào một file nhỏ để gắn sau.
- Câu phụ đề dài được chia trang (`pages` trong `engine/reel.py`). Phim vẽ trước 03:00 ngày 31/12: `batch.yml` với `pieces=<run đã vẽ>`, `keep=true`, hoặc `films/tools/local.sh` trên máy này.
- Phim đã ghép mà thiếu bản nhỏ: workflow "Small copy" (`light.yml`), `films="<run>:<mã phim> ..."`.
- Tiếng hỏng ở phim vẽ trong lượt cũ: `batch.yml` với `pieces=<run đã vẽ>`, không đặt `keep`.

## Cập nhật 31/12/2026, 14:00 VN
- 61/100 phim đã hẹn giờ (001 đến 048 trừ 043 xem youtube.json, 050 đến 062). Còn 049, 063 đến 100.
- Chạy: 52852808341 (049, chỉ còn bản nhỏ), 52856949154 (064 đến 100), 52914803105 (063, tiếng đã sửa tên Alaba).
- Phụ đề phim 60 (2zHebZS4mdA) phải kiểm lại: mở "Chỉnh sửa phụ đề", thấy chữ máy tự chép thì nạp lại bằng __subs().
- Phim 032 có một bản nháp hỏng trên kênh (tải dở, không bao giờ công khai), chờ chủ kênh cho phép xoá.
- Máy chủ kênh 4 GB: mỗi lượt một phim, mỗi lần một thẻ mới. Đưa tệp vào xong thì ĐỂ YÊN 2 đến 3 phút cho tải, rồi mới điền SEO. Trợ giúp nằm ở localStorage sg_H, sg_Q (n: [link, số byte]).
- Ảnh bìa: các phim thumbnail false trong youtube.json, thử lại sau 05:00 ngày 1/1.
