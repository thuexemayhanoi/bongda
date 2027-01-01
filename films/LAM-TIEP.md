# Hoàn thành 100 phim: làm tới đâu, làm tiếp thế nào

**XONG 100/100 ngày 01/01/2027**: cả 100 phim đã lên kênh, có phụ đề, playlist, màn hình kết thúc, hẹn giờ 08:00 mỗi ngày tới 10/04/2027. Chỉ còn ảnh bìa cho 20 phim (079 đến 084, 086 đến 099, `thumbnail: false` trong `films/youtube.json`), vì YouTube hết lượt ảnh bìa trong ngày. Việc SEO còn lại: `seo/CHECKPOINT.md`. Phần dưới là cách làm, giữ để dùng cho lô sau.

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

## Cập nhật 31/12/2026, 19:05 VN
- 72/100 phim đã hẹn giờ (001 đến 071 và 085), đủ SEO, phụ đề, ảnh bìa. Còn 072 đến 084, 086 đến 100. SEO đủ 100 phim ở films/seo.
- **Tải lên không cần vidIQ nữa.** Trang YouTube lấy phim thẳng từ artifact GitHub: `python3 films/upload/page/ghlink.py thuexemayhanoi/bongda <run> light-<mã phim>` (link sống 10 phút), rồi các lệnh trong SKILL.md của `films/upload/skill/youtube-chrome-uploader.skill`, đường A. RAW = https://raw.githubusercontent.com/thuexemayhanoi/bongda/main/films/ ; json = RAW+'seo/NNN.json' ; thêm {n, day, hour:'08:00', made_for_kids:false, ai:true, thumbnail:'../thumbs/NNN.jpg', studio:RAW+'upload/page/studio.js'}. github.js còn trong localStorage sg_gh.
- Xong thì `films/upload/page/book.sh <run> N <mã video>`: phụ đề, youtube.json, tệp chat, trạng thái Excel. Rồi push.
- Chủ kênh 31/12 19:19: hết quota, tuần sau làm tiếp (hẹn 4/1/2027, 09:00). GitHub tự dựng 072 đến 100 trong lượt 52856949154; lượt trùng 52935817075 đã hủy. Bản light giữ 30 ngày, tới cuối tháng 1.
- Trận không khán giả: engine/mix.py có tiếng nền nhẹ thay cho im lặng (phim 069).
- Chat đã gửi 01 đến 32. Số trong chat = số phim trừ 20.
- Máy chủ kênh 4 GB: mỗi lần một phim, một thẻ, mỗi browser_batch dưới 3 phút, không gửi nhiều lượt chồng nhau khi trang nặng.
- Không còn gì được phép xoá.
- Chủ kênh 31/12 19:49: làm nốt 28 phim ngay, không duyệt từng phim. Phiên nhận việc đang theo dõi lượt 52856949154 và tải lên dần: 072 đến 084 = 13/3 đến 25/3/2027, 086 đến 100 = 27/3 đến 10/4/2027, 08:00 VN. **Phiên khác đừng làm song song**, xem `films/youtube.json` trước. Đã xem lại: 076, 097 đến 100 có đủ nguồn trong `films/NNN.txt`.
- 1/1/2027 00:50: đã hẹn giờ 072 đến 075 và 100 (100 vẽ ở máy của phiên). 076: khâu thu giọng lỗi vì máy nghe "Rowland to" thành "Roll into", đã thêm cách đọc vào `films/say.json`, thu lại ở lượt 53007819173 với hình của lượt 52856949154. 099 đang vẽ ở máy của phiên. Các phim khác vẫn ở lượt 52856949154; phim nào đã có trong `films/youtube.json` thì đừng tải lại.
- 1/1/2027 04:10: đã hẹn giờ 072 đến 078 và 100. Lượt 53007819173 đã hủy (076 thu giọng và ghép ở máy của phiên). 078: khâu ghép trên GitHub làm rơi 4 khung hình cuối nên báo FAIL dù 122 đoạn hình đủ, ghép lại ở máy của phiên thì đủ 36.513 khung và PASS. Gặp FAIL kiểu "pictures ... planned ..." thiếu vài khung thì tải các đoạn `piece-` về ghép lại, không cần vẽ lại. 099 đang vẽ dở ở máy của phiên.
- 1/1/2027 07:12: đã hẹn giờ 072 đến 079 và 100. 080 và 099 đã dựng, kiểm, nén xong ở máy của phiên, chưa tải vì Chrome đang ở kênh Mây Ngũ Sắc, chờ chủ kênh đổi lại Stickman Goals. 081: hình đã vẽ, khâu giọng lỗi vì tên Lawrenson, đã thêm cách đọc vào `films/say.json`, thu lại ở máy của phiên. Lượt 52856949154 chạy với bản `say.json` cũ, nên phim nào lỗi giọng thì thu lại ngoài lượt đó. Matrix: đủ Video ID cho mọi phim đã hẹn giờ, 7 trận thiếu nguồn phút ghi bàn đã kiểm lại.
- 1/1/2027 09:20: sáu phim đã dựng và kiểm PASS, chưa tải: 080, 081, 099 (gói tải nằm ở máy của phiên), 082, 083, 084 (bản light của lượt 52856949154). Chỉ chờ Chrome về đúng kênh Stickman Goals. 086 đang ghép, 087 đang vẽ trên GitHub.
- 1/1/2027 10:30: phim 087 vẽ trong lượt 52856949154 có hai đội cùng áo trắng, KHÔNG đăng bản đó. Đã đổi AC Milan sang áo sọc đỏ đen (áo sân nhà mùa 1992-93), sửa một câu lời, ảnh bìa mới, vẽ lại bằng "Render a match". Đã quét 100 phim: không còn trận nào trùng áo toàn thân.
- 1/1/2027 12:25: 12 phim đã dựng, kiểm PASS và xem ảnh, chưa tải: 080, 081, 099 (gói tải ở máy của phiên), 082, 083, 084, 086, 088, 089, 090, 091 (light của lượt 52856949154), 087 (light của lượt 53081955525, áo mới). Chỉ chờ Chrome về đúng kênh Stickman Goals. 092, 093 đang vẽ trên GitHub.
