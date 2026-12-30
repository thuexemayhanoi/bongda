# Lô 2: bàn giao cho phiên sau

Lô 1 xong hết: 20 phim đã lên kênh và hẹn giờ, link ở `films/youtube.json`. Còn 80 trận, mỗi lô 20 phim.

**20 trận lô 2** (STT trong `data/next_matches.xlsx`): 13, 15, 19, 21, 22, 23, 25, 26, 27, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39.

**Làm tới đâu:** xem cột Trạng thái của sheet Matrix và các file `films/NNN.txt` đã có. Trận nào đang dở thì làm nốt trước. Đọc trước khi làm: `AGENTS.md`, `films/README.md`, sheet Quy tắc, vài phim mẫu (`films/001.txt`, `films/005.txt`, `films/043.txt`).

## Chủ kênh đã chốt

- Khung ngang 1920x1080, kiểu hình và giọng như lô 1. Không cần gửi phim mẫu nữa, không cần duyệt từng bước.
- Làm từng nhóm 5 trận, xong trận nào commit và push trận đó, để hết quota thì phiên khác nối được. Luôn `git pull --rebase` trước khi push vì có phiên khác cùng đẩy.
- Phim giao vào chat lần lượt từ 01, tên file có tiêu đề, mỗi phim đủ mp4, jpg, srt, txt. Chỉ đăng YouTube khi chủ kênh bảo.

## Từng bước cho một nhóm

1. **Dữ kiện.** Đội hình, số áo, thẻ, thay người, từng cú sút, tổ trọng tài: ít nhất hai nguồn khớp nhau. Trận từ khoảng 2002: `scripts/match_record.py` lấy biên bản ESPN vào `films/record/NNN.json` (máy nào bị chặn mạng thì dùng công cụ đọc web). Trận cũ: UEFA, Wikipedia, báo thời đó. Không có nguồn thì bỏ chi tiết đó, không đoán.
2. **Sân mới.** Phần lớn sân lô 2 chưa có bản vẽ: xem sheet "Sân cần vẽ", thêm vào `data/grounds.json` theo cách của lô 1, điểm QA từ 7.
3. **Viết** `films/NNN.txt`. Mọi tình huống có dòng `V`. Lời viết riêng cho từng trận, vui kiểu Anh, không lộ kết quả trước giờ bóng lăn. Tên nước ngoài thêm vào `films/say.json`.
4. **Kiểm, tất cả phải đạt:**
   - `python3 scripts/build_films.py N`, `python3 qa/films_check.py`, `python3 qa/match_check.py N`
   - `python3 qa/films/shooters.py N`: không được có chữ WRONG
   - `python3 qa/films/scenes.py out/pen.jpg N penalty,appeal,disallowed`: nhìn ảnh từng quả phạt đền
   - `python3 qa/films/listen.py N "Tên1|Tên2"`: câu BAD sẽ làm bước thu tiếng dừng. Sửa cách đọc trong `films/say.json` trước, cùng lắm mới đổi câu bằng `change`. Tên dễ dính tên giọng đọc: Adam(s), Nicol, Lewis, Eric/Erik, Michael, George, Daniel, Emma.
   - `python3 make.py stills N` và nhìn ảnh.
5. **Ảnh bìa** `films/thumbs/NNN.jpg` (đầu người không đè chữ tên đội), **SEO** ở `films/seo.txt` rồi `python3 scripts/films_seo.py`.
6. Thêm `done yes` vào từng phim đã đạt, chạy `python3 qa/check.py --fast`, phải ra RESULT PASS, rồi push. Sau `done yes` không sửa `engine/director.py` theo cách làm đổi các phim đã khóa.
7. **Dựng** (mỗi lúc 2 phim, máy tự làm luôn bản nhẹ dưới 400 MB):
   `gh api -X POST repos/thuexemayhanoi/bongda/actions/workflows/batch.yml/dispatches -f ref=main -f 'inputs[keys]=013-... 015-...' -f 'inputs[together]=2'`
   Khoảng 1 giờ rưỡi mỗi lượt. Chỉ hỏng tiếng thì sửa, push, chạy lại với `-f 'inputs[pieces]=<số lần chạy đã vẽ hình>'` (giữ 7 ngày).
8. **Nhìn kết quả:** tải `report-<mã>`, đọc `check.txt` (PASS), nhìn `sheet.jpg`. `python3 qa/films/hear.py N=phim.mp4` để nghe tên trong phim đã xong.
9. **Giao:** `python3 scripts/films_pack.py <số lần chạy> N N N ...` xếp sẵn bộ 4 file ở `out/pack/`. Ô chat nhận tối đa 400 MB mỗi file.
10. Đặt trạng thái `python3 scripts/films_status.py "13=Chờ duyệt"`, tính lại công thức file Excel, commit, push.

## Lỗi lô 1 đã gặp, đừng lặp lại

- Bảng cách đọc tên không được máy dùng: khi thu tiếng phải thấy dòng `... names are read from the lists`.
- Người vừa vào sân đã nhận thẻ thì hình hiện nhầm người: `match_check.py` giờ bắt được.
- Lần chạy có trên 100 gói file thì bước tải sẵn của GitHub bỏ sót: `render.yml` giờ tải từng gói theo tên.
