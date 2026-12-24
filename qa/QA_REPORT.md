# Báo cáo QA tài sản, ngày 24/12/2026

Mức đạt: từ 7 đến 10. Điểm hình ảnh do AI tự chấm khi xem ảnh trong `qa/sheets`. Phần dữ liệu và âm thanh có phép đo bằng `qa/check.py`. Chủ kênh nên xem và nghe lại trước khi dùng.

| Tài sản | Điểm | Căn cứ | Điểm còn yếu |
|---|---|---|---|
| Dữ liệu 23 trận, 84 bàn | 9 | Tổng bàn khớp mọi tỷ số. Đội hình và số áo đối chiếu hai nguồn từ 1950 | Vài phút lệch 1 giữa các nguồn. Đội hình 1930, 1934, 1938 mới có một nguồn |
| Kịch bản 23 trận | 8 | Máy kiểm: khớp tỷ số, phút, đủ tên cầu thủ, huấn luyện viên, trọng tài, không lộ kết quả, dài 17 đến 29 phút | Khoảng một nửa số câu là đường chuyền mô phỏng, nhiều nhất ở các trận trước 1954 vì ít tư liệu. Một số câu nối lặp lại giữa các video |
| Cầu thủ và 14 tư thế | 8,5 | `poses.jpg` | Chưa có động tác ném biên, đỡ bóng bằng đùi |
| Khung thành, lưới | 8,5 | `ground_*.jpg` | |
| Bảng tỷ số, phụ đề, chữ GOAL | 8,5 | `crowd_goal.jpg` | |
| Hình vẽ áo 23 trận | 8,5 | `kits.jpg`, hai đội phân biệt được ở mọi trận | Tay áo một màu với áo sọc |
| **Độ đúng của áo** | **7** | 6 trận có nguồn chữ cho cả hai đội | **17 trận còn phải đối chiếu ảnh, xem danh sách dưới** |
| Khán giả | 8 | `crowd_goal.jpg`, màu theo hai đội | Mặt giống nhau khi quay gần |
| Bóng 4 kiểu theo thời kỳ | 8 | `balls.jpg` | |
| Thủ môn, trọng tài | 8 | Màu tự tránh trùng hai đội | Màu áo thủ môn chưa theo trận thật |
| Sân cỏ | 7,5 | `final_*.jpg` | Cỏ hơi nhòe khi máy sát mặt sân |
| Sân vận động ngày và đêm | 7,5 | Sân trước 1970 không mái, không đèn | Kiểu chung, chưa giống từng sân thật |
| Hiệu ứng âm thanh, 11 file | 7,5 | 48 kHz, không vỡ tiếng | Mới đo, chưa có người nghe duyệt |
| Giọng bình luận tạm | 7 | Máy nhận dạng nghe đúng cả 7 câu | Độ phấn khích chưa có người nghe duyệt |

## Đã sửa để đạt 7

- Áo thủ môn trùng màu vàng của Brazil: nay tự chọn màu khác hai đội.
- Giày hồng ở trận 1930: nay giày nâu, đen theo thời kỳ.
- Số trước ngực ở trận cũ: nay chỉ có ở lưng, ba trận đầu không có số.
- Khán giả nhạt như cát khi làm mờ nền: nay rõ màu hai đội.
- Chỉ có một khung thành và hai khán đài: nay đủ hai khung thành, bốn khán đài.

## Áo chưa đủ nguồn, phải xem ảnh trận trước khi dựng

- Có nguồn cho một phần: 1954, 1958, 1962 (màu tất Tiệp Khắc), 1966, 1974, 2018 (tất Pháp), 2022 (quần Argentina), 2026 (tất Tây Ban Nha, quần Argentina).
- Chưa có nguồn chữ trực tiếp: 1970, 1978, 1982, 1986 (Tây Đức xanh lá hay trắng còn mâu thuẫn), 1990, 1994, 1998, 2002, 2006.

Đủ nguồn cả hai đội: 1930, 1934, 1938, 1950, 2010, 2014.
