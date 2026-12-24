# Stickman Goals: chỉ dẫn cho agent

Đọc hết file này trước khi làm bất cứ việc gì trong repo.

## Ý tưởng của chủ kênh

Kênh YouTube **tiếng Anh**, tái hiện **toàn bộ các trận tranh chức vô địch World Cup trong lịch sử** bằng cầu thủ người que.

- Cầu thủ chạy, sút, xoạc, bay người như thi đấu thật, trên sân cỏ, có khán giả và bình luận.
- Kiểu hình cầu thủ như video mẫu 20 giây đã được chủ kênh duyệt. Giữ kiểu này.
- **Áo đấu theo đúng quốc gia và đúng trận đó.**
- Thời lượng còn 1/6 trận thật: 90 phút thành 15 phút, đồng hồ trận chạy nhanh gấp 6. Trận có hiệp phụ 120 phút thành 20 phút.
- Danh sách 23 trận, từ 1930 đến 2026, nằm trong `data/finals.json`. Năm 1950 không có trận chung kết riêng, dùng trận quyết định Uruguay 2-1 Brazil và nói rõ điều đó trong video.

## Luật giọng đọc (bắt buộc)

- **Trong TOÀN BỘ kịch bản, giọng đọc KHÔNG được nói tên MC / bình luận viên.**
- Không có nhãn người nói trong câu đọc ("Commentator:", "MC:", "John:"), không tự giới thiệu ("I'm ...", "My name is ..."), không gọi tên nhau ("Thank you, David", "Back to you").
- Tên cầu thủ, đội tuyển, sân vận động thì đọc bình thường.
- Ai đọc câu nào chỉ ghi ở trường `voice` (`main` hoặc `second`), không ghi trong `text` hay `caption`.
- Chạy `python3 scripts/check_script.py <script.json>` trước khi thu. `scripts/voice.py` tự từ chối kịch bản vi phạm.
- Giọng hiện tại là **giọng tạm**, khai báo ở `data/voices.json`. Khi chủ kênh chọn giọng chính thức, chỉ sửa file đó.

## Trạng thái

- **CHƯA làm clip.** Chỉ dựng video khi chủ kênh yêu cầu rõ trận nào.
- Tài sản phải đạt QA từ **7 đến 10 điểm** mới được dùng. Điểm hiện tại ở `qa/QA_REPORT.md`.
- Trận có `kit_status` là `check` hoặc `partial` phải đối chiếu áo, quần, tất với ảnh chụp trận đó, sửa trong `scripts/build_finals.py`, đổi thành `sourced` kèm nguồn, rồi mới được dựng.

## Quy trình cho mỗi trận

1. Lấy tỷ số, người ghi bàn, phút, kiến tạo từ `data/finals.json`. Tra thêm cách ghi bàn và các pha lớn, ghi nguồn vào `matches/<năm>/notes.md`.
2. Xác nhận áo đấu hai đội và thủ môn bằng ảnh trận.
3. Viết `matches/<năm>/script.json` bằng tiếng Anh, theo mẫu `demo/script.json`. Chạy `check_script.py`.
4. Dựng chuyển động, theo mẫu `demo/film.py`: điểm mốc (giây, x, y) cho từng cầu thủ, đường bóng, các góc máy.
5. Xuất ảnh tĩnh các khoảnh khắc chính, xem kỹ, gửi chủ kênh duyệt. Sau đó mới render video.
6. Chạy `python3 qa/check.py`. Phải ra `RESULT PASS`.

## Đúng sự thật

- Không bịa tỷ số, phút, người ghi bàn, câu nói của người thật.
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
| `engine/poses.py` | 13 tư thế dùng chung (động tác chạy tính trong `run()` của `stickball.py`) |
| `engine/sound.py` | Tiếng khán giả, sút, lưới, còi, trống |
| `data/finals.json` | 23 trận: tỷ số, bàn thắng, sân, màu áo, trạng thái xác minh |
| `data/voices.json` | Giọng đọc tạm |
| `demo/` | Trận mẫu 20 giây, hai đội hư cấu |
| `scripts/` | Tạo dữ liệu trận, kiểm kịch bản, thu giọng |
| `qa/` | Ảnh kiểm tra, phép đo, báo cáo điểm |

Tọa độ sân tính bằng mét: x dọc sân (-52.5 đến 52.5), y ngang sân (-34 đến 34), z là độ cao. Máy quay chính ở phía y âm.
