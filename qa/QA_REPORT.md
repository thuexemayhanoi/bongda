# Báo cáo QA tài sản, ngày 24/12/2026

Mức đạt: từ 7 đến 10. Điểm hình ảnh do AI tự chấm khi xem ảnh trong `qa/sheets`. Phần dữ liệu và âm thanh có phép đo bằng `qa/check.py`. Chủ kênh nên xem và nghe lại trước khi dùng.

| Tài sản | Điểm | Căn cứ | Điểm còn yếu |
|---|---|---|---|
| Dữ liệu 23 trận, 84 bàn | 9 | Tổng bàn khớp mọi tỷ số | Chưa có đội hình, số áo từng cầu thủ |
| Cầu thủ và 14 tư thế | 8,5 | `poses.jpg` | Chưa có động tác ném biên, đỡ bóng bằng đùi |
| Khung thành, lưới | 8,5 | `ground_*.jpg` | |
| Bảng tỷ số, phụ đề, chữ GOAL | 8,5 | `crowd_goal.jpg` | |
| Hình vẽ áo 23 trận | 8,5 | `kits.jpg`, hai đội phân biệt được ở mọi trận | Tay áo một màu với áo sọc |
| **Độ đúng của áo** | **7** | 5 trận có nguồn chữ cho cả hai đội, 5 trận có cho một đội | **18 trận còn phải đối chiếu ảnh, xem danh sách dưới** |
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

- Có nguồn cho một đội: 1954, 1962, 1966, 1974, 2022.
- Chưa có nguồn chữ trực tiếp: 1958, 1970, 1978, 1982, 1986, 1990, 1994, 1998, 2002, 2006, 2010, 2014, 2018.

Đủ nguồn cả hai đội: 1930, 1934, 1938, 1950, 2026. Trận 2026 dựa trên thông báo trước giờ bóng lăn.
