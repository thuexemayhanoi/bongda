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
- Ai đọc câu nào chỉ ghi ở trường `voice` (`main` hoặc `second`), không ghi trong `text` hay `caption`.
- **Không nói trước kết quả.** Tiêu đề, thumbnail, mô tả và mọi câu trước giờ bóng lăn không được lộ tỷ số, đội thắng thua, số thẻ vàng, thẻ đỏ. Tên hai đội luôn xếp theo bảng chữ cái, không xếp đội thắng trước.
- Thẻ, bàn thắng, thay người chỉ được đọc đúng phút xảy ra. Tổng kết để ở cuối video.
- Mỗi bàn thắng phải có cách ghi bàn và một câu phân tích kỹ thuật dứt điểm (`TECH` trong `scripts/match_extra.py`).
- Chạy `python3 scripts/check_script.py <script.json>` trước khi thu. `scripts/voice.py` tự từ chối kịch bản vi phạm.
- Giọng hiện tại là **giọng tạm**, khai báo ở `data/voices.json`. Khi chủ kênh chọn giọng chính thức, chỉ sửa file đó.

## Trạng thái

- **Đã có kịch bản đủ 23 trận** ở `matches/`, dài 17 đến 29 phút. Mục lục: `matches/README.md`.
- **CHƯA làm clip.** Chỉ dựng video khi chủ kênh yêu cầu rõ trận nào.
- Tài sản phải đạt QA từ **7 đến 10 điểm** mới được dùng. Điểm hiện tại ở `qa/QA_REPORT.md`.
- `kit_status`: `sourced` là áo có nguồn cho đúng trận đó (6 trận), `traditional` là áo truyền thống của nước đó (17 trận). Cả hai đều được dựng. Muốn đổi áo thì sửa trong `scripts/build_finals.py`.
- Tên quốc gia viết đầy đủ phải có trên bảng tỷ số và thẻ đội hình. `set_match()` trong `engine/stickball.py` tự lo việc này.

## Quy trình cho mỗi trận

1. Đọc `matches/<năm>/script.md`. Muốn sửa lời thì sửa `scripts/stories_a.py` (1930 đến 1974), `scripts/stories_b.py` (1978 đến 2026), `scripts/match_extra.py` hoặc `scripts/phrases.py`, rồi chạy `python3 scripts/build_scripts.py`. **Không sửa tay `script.json`, lần dựng sau sẽ ghi đè.**
2. Gọi `set_match(trận)` để nạp áo, tên nước, bóng và sân. Mở đầu bằng thẻ sân `cards.ground(năm)` và thẻ đội hình `cards.teams(năm)`.
3. Thu giọng, rồi lấy độ dài thật của từng câu để căn lại. Giờ trong kịch bản là ước lượng theo tốc độ giọng tạm, lệch khoảng 3%.
   `events` trong `script.json` cho biết lúc nào có bàn, thẻ, thay người. `t` là lúc hiện trong video, `clock_t` là đúng theo đồng hồ trận.
4. Dựng chuyển động, theo mẫu `demo/film.py`: điểm mốc (giây, x, y) cho từng cầu thủ, đường bóng, các góc máy.
5. Xuất ảnh tĩnh các khoảnh khắc chính, xem kỹ, gửi chủ kênh duyệt. Sau đó mới render video.
6. Chạy `python3 qa/check.py`. Phải ra `RESULT PASS`.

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
- Âm thanh tự tạo bằng code trong `engine/sound.py`. Không thêm nhạc hay tiếng động không rõ giấy phép.
- Không dùng API trả phí. Khi đăng, ghi trong mô tả là giọng đọc bằng AI.

## Bản đồ repo

| Đường dẫn | Nội dung |
|---|---|
| `engine/stickball.py` | Sân, bốn khán đài, khung thành, cầu thủ, áo, bóng, bảng tỷ số |
| `engine/stadium.py` | 23 sân: hình dáng, tầng khán đài, mái, đường chạy, tháp, núi, phố xung quanh. `inside()` nhìn từ trong sân, `wide()` nhìn từ trên cao |
| `engine/cards.py` | Thẻ sân (tên, thành phố, năm mở cửa, sức chứa) và thẻ đội hình (tên nước, áo, 11 cầu thủ, huấn luyện viên) |
| `engine/poses.py` | 13 tư thế dùng chung (động tác chạy tính trong `run()` của `stickball.py`) |
| `engine/sound.py` | Tiếng khán giả, sút, lưới, còi, trống |
| `data/finals.json` | 23 trận: tỷ số, bàn thắng, sân, màu áo, trạng thái xác minh |
| `data/lineups.json` | Đội hình, số áo, đội trưởng, huấn luyện viên, thay người |
| `data/stadiums.json` | Dữ kiện 23 sân, nguồn, hai câu bình luận cho mỗi sân. Sửa trực tiếp file này |
| `data/road.json` | Đường vào chung kết và các lần gặp trước ở World Cup. Tạo bằng `scripts/build_road.py` |
| `data/world_cup_finals.xlsx` | Bảng tổng hợp: 23 trận, bàn thắng, thẻ, đội hình, luân lưu, áo, sân, 1.068 trận World Cup, nguồn. Tạo bằng `scripts/build_workbook.py` |
| `matches/<năm>/` | Kịch bản từng trận: `script.md` để đọc, `script.json` để thu giọng và dựng hình |
| `data/voices.json` | Giọng đọc tạm |
| `demo/` | Trận mẫu 20 giây, hai đội hư cấu |
| `scripts/` | Tạo dữ liệu trận, nghiên cứu (`finals_research.py`), viết và kiểm kịch bản, thu giọng |
| `qa/` | Ảnh kiểm tra, phép đo, báo cáo điểm. `qa/stadiums/` và `qa/teams/` có ảnh từng sân, từng thẻ đội hình |

Tọa độ sân tính bằng mét: x dọc sân (-52.5 đến 52.5), y ngang sân (-34 đến 34), z là độ cao. Máy quay chính ở phía y âm.
