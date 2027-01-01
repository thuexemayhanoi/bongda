# Stickman Goals: chỉ dẫn cho agent

Đọc hết file này trước khi làm bất cứ việc gì trong repo.

## Ý tưởng của chủ kênh

Kênh YouTube **tiếng Anh**, tái hiện **toàn bộ các trận tranh chức vô địch World Cup trong lịch sử** bằng cầu thủ người que.

- Cầu thủ chạy, sút, xoạc, bay người như thi đấu thật, trên sân cỏ, có khán giả và bình luận.
- Kiểu hình cầu thủ như video mẫu 20 giây đã được chủ kênh duyệt. Giữ kiểu này.
- **Áo đấu theo đúng quốc gia.** Có nguồn về áo của đúng trận đó thì theo nguồn. Thiếu dữ liệu thì dùng **áo truyền thống hiện tại của nước đó**, vẫn tính là chuẩn, **miễn là có tên quốc gia** (chủ kênh chốt ngày 24/12/2026).
- **Mỗi trận một sân riêng**, dựng theo sân thật của trận đó: 23 sân, thông tin sân có trong lời bình.
- Thời lượng còn 1/6 trận thật: 90 phút thành 15 phút, đồng hồ trận chạy nhanh gấp 6. Trận có hiệp phụ 120 phút thành 20 phút.
- Danh sách 23 trận, từ 1930 đến 2026, nằm trong `data/finals.json`. Năm 1950 không có trận chung kết riêng, dùng trận quyết định Uruguay 2-1 Brazil và nói rõ điều đó trong video.

## Luật giọng đọc (bắt buộc)

- **Trong TOÀN BỘ kịch bản, giọng đọc KHÔNG được nói tên MC / bình luận viên.**
- Không có nhãn người nói trong câu đọc ("Commentator:", "MC:", "John:"), không tự giới thiệu ("I'm ...", "My name is ..."), không gọi tên nhau ("Thank you, David", "Back to you").
- Tên cầu thủ, đội tuyển, sân vận động thì đọc bình thường.
- Ai đọc câu nào chỉ ghi ở trường `voice` (`main` hoặc `second`), không ghi trong `text`, `caption` hay `script.md`.
- **Không có tên giọng TTS** (George, Michael, Kokoro...) và **không có nhãn hay chỉ dẫn** ("Voice 1", "[excited]", dấu sao, ngoặc) trong bất kỳ bản kịch bản nào, vì giọng đọc đôi khi đọc luôn các chữ đó. Tên người thật trùng tên giọng (trọng tài George Reader...) khai báo trong `PEOPLE` của `scripts/namegate.py`.
- Đưa kịch bản cho công cụ đọc nào thì dùng `matches/<năm>/read.txt`: chỉ có lời đọc, không có gì khác.
- **Thu xong phải nghe lại.** `scripts/voice.py` tự cho máy nghe từng câu, câu nào có chữ ngoài kịch bản thì thu lại, vẫn sai thì báo lỗi và dừng. Tên nước ngoài mà giọng đọc sai thì ghi cách đọc vào `say` trong `data/voices.json` (Puc đọc là Pooch), kịch bản và phụ đề giữ chữ đúng. File thu ở nơi khác thì kiểm bằng `python3 scripts/voice.py --listen <script.json> <thư mục>`.
- **Không nói trước kết quả.** Tiêu đề, thumbnail, mô tả và mọi câu trước giờ bóng lăn không được lộ tỷ số, đội thắng thua, số thẻ vàng, thẻ đỏ. Tên hai đội luôn xếp theo bảng chữ cái, không xếp đội thắng trước.
- Thẻ, bàn thắng, thay người chỉ được đọc đúng phút xảy ra. Tổng kết để ở cuối video.
- Mỗi bàn thắng phải có cách ghi bàn và một câu phân tích kỹ thuật dứt điểm (`TECH` trong `scripts/match_extra.py`).
- Chạy `python3 scripts/check_script.py <script.json>` trước khi thu. `scripts/voice.py` tự từ chối kịch bản vi phạm.
- **Cổng chặn tên** `scripts/namegate.py` (chủ kênh yêu cầu 24/12/2026): không tên MC, không tên giọng TTS (cả giọng Anh Kokoro lẫn giọng Việt như Hải Đăng, có dấu hay không dấu) trong lời đọc, phụ đề, chữ trên hình, tiêu đề, thumbnail, mô tả, file thu. `make.py voice` và `make.py video` tự gọi cổng này, `qa/check.py` kiểm đủ 23 trận. Gặp tên thì sửa kịch bản, **không nới cổng**. Người, câu lạc bộ, địa danh có thật bị trùng tên thì thêm vào `PEOPLE`.
- **Kênh tiếng Anh dùng giọng Anh bản xứ, không dùng giọng Việt** (chủ kênh chốt 24/12/2026). 11 giọng chọn sẵn ở `library` trong `data/voices.json`, lấy từ dàn giọng của `stickman-studio`. Nghe cả 11: `python3 scripts/sampler.py out/voices.mp3`.
- **Một giọng Mỹ duy nhất đọc mọi trận**, đã chốt ngày 24/12/2026, ghi ở `voices` trong `data/voices.json`. `main` và `second` là cùng một người, câu `second` đọc chậm hơn một chút. Muốn đổi giọng chỉ sửa file đó.
- Câu hô bàn thắng tự được nâng giọng (`lift` trong `scripts/voice.py`): cao hơn, nhanh hơn một chút.

## Kỹ năng cầu thủ và luật bóng đá

- 82 động tác ở `engine/skills.py` (có phạm lỗi, ngã, đau, ăn mừng, buồn, nâng cúp, bảng thay người), danh mục và kỹ năng theo 7 vị trí ở `data/skills.json`. Khuôn mặt: focus, calm, smile, joy, shout, fear, sad, cry, angry, pain. Không chấm điểm kỹ năng của cầu thủ thật.
- Kỹ thuật biểu tượng (`signature`: elastico, xoay người kiểu Cruyff, rabona...) **không gán cho cầu thủ thật trong trận thật** nếu không có nguồn. Penalty bấm bóng năm 2006 là có thật.
- Trong `script.json`, câu mô phỏng có `skill`, `player`, `team` (máy tự gán ở `scripts/cues.py`, câu không rõ ai làm thì để trống). Bàn thắng có `skill` theo thứ tự và `foot`. `foot` là `L` chỉ khi dữ liệu ghi chân trái, còn lại là `R` theo mặc định, chưa phải dữ kiện.
- 44 luật ở `data/laws.json`, mỗi luật có năm áp dụng và nguồn. **Luật phải đúng với năm của trận**: trước 1970 không có thẻ và không thay người, trước 1938 không có vòng cung ở vòng cấm, đến 1990 đứng ngang hàng vẫn là việt vị. Muốn thêm câu luật thì sửa file này.
- `engine/laws.py` có 22 tín hiệu trọng tài, vị trí đứng đúng luật khi giao bóng, đá phạt, penalty, và hàm `offside()`, `faults()` để kiểm. Dựng tình huống nào thì chạy kiểm tình huống đó.

## Trạng thái

- **Đã có kịch bản đủ 23 trận** ở `matches/`, dài 17 đến 29 phút. Mục lục: `matches/README.md`.
- **Máy dựng trận tự động đã xong cho cả 23 trận** (`make.py`). **Đã làm xong video cả 23 trận** ngày 25/12/2026 theo yêu cầu của chủ kênh, link từng phim ở `matches/FILMS.md` (GitHub giữ đến cuối tháng 3/2027), không để trong repo. Đăng YouTube thì chờ chủ kênh bảo.
- Tài sản phải đạt QA từ **7 đến 10 điểm** mới được dùng. Điểm hiện tại ở `qa/QA_REPORT.md`.
- `kit_status`: `sourced` là áo có nguồn cho đúng trận đó (6 trận), `traditional` là áo truyền thống của nước đó (17 trận). Cả hai đều được dựng. Muốn đổi áo thì sửa trong `scripts/build_finals.py`.
- Tên quốc gia viết đầy đủ phải có trên bảng tỷ số và thẻ đội hình. `set_match()` trong `engine/stickball.py` tự lo việc này.

## Quy trình cho mỗi trận

Mọi việc qua một lệnh, `python3 make.py --help` để xem đủ. Lệnh bị ngắt thì chạy lại, máy làm tiếp chỗ dở.

1. Đọc `matches/<năm>/script.md`. Muốn sửa lời thì sửa `scripts/stories_a.py` (1930 đến 1974), `scripts/stories_b.py` (1978 đến 2026), `scripts/match_extra.py` hoặc `scripts/phrases.py`, rồi chạy `python3 scripts/build_scripts.py`. **Không sửa tay `script.json`, lần dựng sau sẽ ghi đè.**
2. `python3 qa/match_check.py <năm>`: chơi thử cả trận mà không vẽ. Phải ra `OK`.
3. `python3 make.py stills <năm>`: ảnh các khoảnh khắc chính. Xem kỹ, gửi chủ kênh duyệt. `make.py thumb <năm>` làm ba thumbnail.
4. Chủ kênh duyệt rồi mới chạy `python3 make.py video <năm>`: thu giọng và nghe lại, trộn âm, vẽ, ghép, phụ đề. Muốn xem trước một đoạn: `--from 1290 --to 1320`.
5. Cần nhanh: GitHub, tab Actions, "Render a match", chọn năm. 16 máy vẽ cùng lúc, tải phim ở cuối trang chạy. Phim xong máy tự kiểm bằng `qa/film_check.py` và để lại `report-<năm>` (kết quả kiểm, 40 ảnh). Chỉ sửa tiếng thì điền thêm số của lần chạy đã vẽ hình vào ô `pieces`, máy không vẽ lại. Chỉ khởi động bằng tay.
6. Chạy `python3 qa/check.py` (khoảng 5 phút, thêm `--fast` để bỏ phần chơi thử). Phải ra `RESULT PASS`.

Máy dựng hoạt động thế nào:

- `engine/director.py` đọc `script.json` và mô phỏng cả trận: ai có bóng, chuyền, chạy, bàn thắng đúng giây, đúng người, đúng cách ghi bàn. Sai chỗ nào sửa luật ở đây, không vá từng trận.
- `engine/reel.py` chọn góc máy, quay chậm, thẻ, bảng, chữ, và cho biết mỗi khung hình có gì. `paint()` vẽ lại bằng bộ vẽ cũ để đối chiếu.
- `engine/export.py` ghi dữ liệu cho `web/stage.js`. Sân và khán đài lấy thẳng từ `engine/stadium.py`, nên sửa hình sân chỉ sửa ở file đó.
- `web/stage.js` vẽ bằng three.js (sân, khán đài, khán giả, cỏ) và canvas (cầu thủ, bóng, lưới, chữ). `web/render.mjs` chạy nó không cần màn hình. Máy có card đồ họa: đặt `GPU=1`.
- `engine/mix.py` đặt tiếng theo sự kiện và trộn cả trận, -14 LUFS. Độ to của khán giả là `STANDS` ở đầu file (0,8: chủ kênh cho giảm 20% và duyệt mức này ngày 25/12/2026). `engine/music.py` là nhạc cụ và nhạc của kênh.

## Đúng sự thật

- Không bịa tỷ số, phút, người ghi bàn, câu nói của người thật.
- Mỗi câu có trường `basis`: `sourced` là sự việc có thật, `opinion` là lời bàn, `simulated` là đường chuyền mô phỏng. Câu `simulated` không được nói tới cú sút, cứu thua, phạt góc, lỗi hay thẻ.
- Sự kiện có `minute_estimated` là phút ước lượng, nguồn chỉ cho biết hiệp hoặc thứ tự.
- Dữ kiện về sân lấy từ `data/stadiums.json`, có link nguồn từng sân. Hình sân là bản vẽ giản lược, không đúng tỷ lệ. Ghi rõ trong mô tả video.
- Vị trí từng cầu thủ giữa các bàn thắng là mô phỏng. Ghi rõ trong mô tả video.
- Các trận 1930, 1934, 1938 không vẽ số áo. Trước 1994 chỉ vẽ số ở lưng. Đây là quy ước đang dùng, thấy ảnh trận khác thì sửa theo ảnh.

## Bản quyền

- Không dùng hình, tiếng, lời bình của truyền hình. Lời bình viết mới hoàn toàn.
- Không vẽ logo giải, huy hiệu đội, nhãn hãng áo, thiết kế bóng của hãng, cúp vàng giống bản thật.
- Biển quảng cáo chỉ dùng khẩu hiệu của kênh.
- Âm thanh và nhạc tự tạo bằng code trong `engine/sound.py` và `engine/music.py`. Không thêm nhạc hay tiếng động không rõ giấy phép.
- Không dùng API trả phí. Khi đăng, ghi trong mô tả là giọng đọc bằng AI.

## Bản đồ repo

| Đường dẫn | Nội dung |
|---|---|
| `engine/stickball.py` | Sân, bốn khán đài, khung thành, cầu thủ, áo, bóng, bảng tỷ số |
| `engine/stadium.py` | 23 sân: hình dáng, tầng khán đài, mái, đường chạy, tháp, núi, phố xung quanh. `inside()` nhìn từ trong sân, `wide()` nhìn từ trên cao |
| `engine/cards.py` | Thẻ luật, thẻ sân (tên, thành phố, năm mở cửa, sức chứa) và thẻ đội hình (tên nước, áo, 11 cầu thủ, huấn luyện viên) |
| `engine/skills.py` | 82 động tác: chuyền, sút, qua người, phòng ngự, thủ môn, phạm lỗi, ngã, ăn mừng, buồn. `Actor` nối chạy với kỹ năng |
| `engine/laws.py` | Tín hiệu trọng tài, thẻ, cờ, vị trí đúng luật, kiểm việt vị theo năm |
| `make.py` | Một lệnh cho mọi việc: `setup`, `check`, `stills`, `thumb`, `srt`, `voice`, `sound`, `video`, `preview` |
| `engine/director.py` | Đạo diễn: biến kịch bản thành trận đấu của 22 người, trọng tài và bóng |
| `engine/reel.py` | Danh sách góc máy, ai đứng trước máy, chữ và bảng trên hình |
| `engine/export.py` | Xuất sân, khán giả, khung hình cho three.js |
| `engine/mix.py` | Trộn âm cả trận theo sự kiện |
| `engine/music.py` | Kèn, trống samba, vuvuzela, kèn hơi, cái lắc gỗ, tiếng "ooh", la ó, vỗ tay, cột dọc, mưa, nhạc mở đầu và kết |
| `engine/thumb.py` | Ba kiểu thumbnail, không lộ kết quả |
| `web/` | Sân khấu three.js: `stage.js` vẽ, `render.mjs` xuất ảnh và video, `index.html` và `preview.js` là trang xem 3D trên điện thoại |
| `.github/workflows/render.yml` | Vẽ một trận trên nhiều máy GitHub cùng lúc, khởi động bằng tay |
| `engine/poses.py` | 13 tư thế dùng chung (động tác chạy tính trong `run()` của `stickball.py`) |
| `engine/sound.py` | Tiếng khán giả, sút, lưới, còi, trống |
| `data/finals.json` | 23 trận: tỷ số, bàn thắng, sân, màu áo, trạng thái xác minh |
| `data/lineups.json` | Đội hình, số áo, đội trưởng, huấn luyện viên, thay người |
| `data/stadiums.json` | Dữ kiện 23 sân, nguồn, hai câu bình luận cho mỗi sân. Sửa trực tiếp file này |
| `data/skills.json` | Danh mục kỹ năng và kỹ năng chính của 7 vị trí |
| `data/laws.json` | 44 luật: năm áp dụng, thẻ hiển thị, câu bình luận, nguồn |
| `data/road.json` | Đường vào chung kết và các lần gặp trước ở World Cup. Tạo bằng `scripts/build_road.py` |
| `data/world_cup_finals.xlsx` | Bảng tổng hợp: 23 trận, bàn thắng, thẻ, đội hình, luân lưu, áo, sân, 1.068 trận World Cup, nguồn. Tạo bằng `scripts/build_workbook.py` |
| `data/next_matches.xlsx` | Matrix 100 phim dài sắp làm: Cúp C1, Euro, giải Anh. Tiêu đề, thứ tự đăng, dữ kiện, từng bàn thắng, mức kiểm chứng, sân cần vẽ. Sửa trực tiếp file này, điền cột Trạng thái khi làm. Trận ghi CHƯA ĐỦ NGUỒN thì tra thêm trước khi dựng |
| `films/` | Phim trận câu lạc bộ và Euro (100 trận trong `next_matches.xlsx`): mỗi trận một file chữ, cách viết ở `films/README.md`. Dựng kịch bản bằng `scripts/build_films.py`, kiểm bằng `qa/films_check.py`. Mọi lệnh `make.py` nhận số phim hoặc mã phim thay cho năm |
| `matches/<năm>/` | Kịch bản từng trận: `script.md` để xem có giờ, `read.txt` chỉ có lời đọc, `script.json` để máy thu giọng và dựng hình |
| `seo/` | SEO của kênh: Master Matrix (`YOUTUBE_SEO_MASTER_MATRIX.xlsx`, dựng bằng `scripts/seo_matrix.py`), việc còn lại ở `CHECKPOINT.md`, sổ thay đổi `CHANGELOG.json` |
| `matches/FILMS.md` | Link tải 23 phim đã xong |
| `data/voices.json` | Giọng đang dùng, 11 giọng Anh để chọn, giọng khán giả |
| `demo/` | Trận mẫu 20 giây, hai đội hư cấu. `skills_film.py`: clip mẫu 20 giây dùng `skills.Actor`, nối 6 kỹ năng, có quay chậm |
| `scripts/` | Tạo dữ liệu trận, nghiên cứu (`finals_research.py`), viết và kiểm kịch bản, thu giọng |
| `qa/` | Ảnh kiểm tra, phép đo, báo cáo điểm. `match_check.py` chơi thử cả trận và đo. `film_check.py` kiểm phim đã xong: độ dài, độ to, hình đen hay đứng, phụ đề. `qa/stadiums/` và `qa/teams/` có ảnh từng sân, từng thẻ đội hình |

Tọa độ sân tính bằng mét: x dọc sân (-52.5 đến 52.5), y ngang sân (-34 đến 34), z là độ cao. Máy quay chính ở phía y âm.

## Tall films: penalty shoot-outs

`shootout.py`, `engine/shootout.py`, `engine/spot.py`, `engine/tallsound.py`, `web/tall.js` and `shootouts/` make 1080 x 1920 films of 30 famous shoot-outs (owner's order, 28 Dec 2026: every new video is upright). All rules above hold for them too; what is special is in `shootouts/README.md`. Channel: Stickman Goals.

## Ways of shooting: Shorts
- `python3 skillshort.py all panenka` makes one vertical Short of 30 to 56 seconds with .srt, .json and .jpg in `out/skills/done/`. Words and settings: `skillshorts/skills.txt` (format in `skillshorts/README.md`), director: `engine/skill_short.py`, extra moves: `engine/shots.py`. All of them on GitHub: workflow "Shooting technique Shorts".
- The players and kits are invented. A real goal is only told, never "shown": the picture is the same simulated shot again. Tell only goals that are well documented.

## Thị trấn Offside: series hài hư cấu

`offside/` là series tiếng Anh riêng (100 chủ đề, phép thuật và luật kỳ lạ, phim nào cũng có quả bóng), không phải trận thật. Tài sản đã dựng đủ 2.189 món, đọc `offside/README.md` trước khi dùng. Làm phim bằng `python3 offside/film/make.py`, cách viết kịch bản ở `offside/film/README.md`, làm hàng loạt bằng workflow "Offside films". 50 Shorts S01 đến S50 và 50 phim dài L01 đến L50 (khung ngang) đã xong ngày 29/12/2026, đã hẹn giờ trên kênh, link phim dài ở `offside/films/youtube.json`. Điểm từng món ở `offside/qa/qa.json`.
