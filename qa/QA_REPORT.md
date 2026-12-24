# Báo cáo QA tài sản, ngày 24/12/2026

Mức đạt: từ 7 đến 10. Điểm hình ảnh do AI tự chấm khi xem ảnh trong `qa/sheets`. Phần dữ liệu và âm thanh có phép đo bằng `qa/check.py`. Chủ kênh nên xem và nghe lại trước khi dùng.

| Tài sản | Điểm | Căn cứ | Điểm còn yếu |
|---|---|---|---|
| Dữ liệu 23 trận, 84 bàn | 9 | Tổng bàn khớp mọi tỷ số. Đội hình và số áo đối chiếu hai nguồn từ 1950 | Vài phút lệch 1 giữa các nguồn. Đội hình 1930, 1934, 1938 mới có một nguồn |
| Kịch bản 23 trận | 8 | Máy kiểm: khớp tỷ số, phút, đủ tên cầu thủ, huấn luyện viên, trọng tài, không lộ kết quả, dài 17 đến 29 phút | 35% số câu là đường chuyền mô phỏng (ban đầu là 51%). Vài câu ngắn còn lặp giữa các video |
| Cầu thủ và 14 tư thế | 8,5 | `poses.jpg` | |
| 55 động tác kỹ năng | 8 | `moves_1.jpg` đến `moves_6.jpg`. Đo: chân trụ trượt tối đa 0,1 cm, bóng lệch chỗ chạm tối đa 4,1 cm, chạy vào ra mọi động tác không bị nhảy | Mới xem ảnh tĩnh, chưa duyệt bằng video. Mặt luôn cau |
| Thẻ luật | 8,5 | `laws.jpg`, đúng năm, có nguồn | |
| 22 tín hiệu trọng tài | 7,5 | `signals.jpg` | Vài tín hiệu chỉ tay khá giống nhau, nên quay từ bên hông |
| Khung thành, lưới | 8,5 | `ground_*.jpg` | |
| Bảng tỷ số, phụ đề, chữ GOAL | 8,5 | `crowd_goal.jpg` | |
| Hình vẽ áo 23 trận | 8,5 | `kits.jpg`, hai đội phân biệt được ở mọi trận | Tay áo một màu với áo sọc |
| Độ đúng của áo | 7,5 | 6 trận có nguồn cho đúng trận, 17 trận dùng áo truyền thống, đều có tên quốc gia | Áo truyền thống có thể khác vài chi tiết so với áo mặc hôm đó |
| Khán giả | 8 | `crowd_goal.jpg`, màu theo hai đội | Mặt giống nhau khi quay gần |
| Bóng 4 kiểu theo thời kỳ | 8 | `balls.jpg` | |
| Thủ môn, trọng tài | 8 | Màu tự tránh trùng hai đội | Màu áo thủ môn chưa theo trận thật |
| Sân cỏ | 7,5 | `final_*.jpg` | Cỏ hơi nhòe khi máy sát mặt sân |
| 23 sân vận động | 8 | `stadiums_air.jpg`, `stadiums_inside.jpg`, dữ kiện có nguồn từng sân | Hình giản lược, không đúng tỷ lệ, chưa đối chiếu ảnh từng sân |
| Thẻ sân, thẻ đội hình | 8,5 | `teams.jpg`, `qa/stadiums`, tên nước đọc rõ, không lộ kết quả | |
| Hiệu ứng âm thanh, 11 file | 7,5 | 48 kHz, không vỡ tiếng | Mới đo, chưa có người nghe duyệt |
| Giọng bình luận tạm | 7 | Máy nhận dạng nghe đúng cả 7 câu | Độ phấn khích chưa có người nghe duyệt |

## Đã sửa để đạt 7

- Áo thủ môn trùng màu vàng của Brazil: nay tự chọn màu khác hai đội.
- Giày hồng ở trận 1930: nay giày nâu, đen theo thời kỳ.
- Số trước ngực ở trận cũ: nay chỉ có ở lưng, ba trận đầu không có số.
- Khán giả nhạt như cát khi làm mờ nền: nay rõ màu hai đội.
- Chỉ có một khung thành và hai khán đài: nay đủ hai khung thành, bốn khán đài.

- Mọi trận dùng chung một kiểu sân: nay 23 trận có 23 hình sân.
- Câu trọng tài nói với đội trưởng, không có nguồn, nằm trong 15 trận: đã xóa.
- Câu nối lặp ở cả 23 video: nay một câu có mặt nhiều nhất trong 6 video.
- Cầu thủ rời động tác bị kéo vọt về đường chạy, bàn chân tới 87 m/s: nay giảm tốc, tăng tốc và đứng dậy như thật, tối đa 27 m/s.

## Nguồn áo

- Có nguồn cho đúng trận: 1930, 1934, 1938, 1950, 2010, 2014.
- 17 trận còn lại dùng áo truyền thống của nước đó, theo quyết định của chủ kênh. Tên quốc gia có trên bảng tỷ số và thẻ đội hình.
