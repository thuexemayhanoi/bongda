# Báo cáo QA tài sản, ngày 24/12/2026

Mức đạt: từ 7 đến 10. Điểm hình ảnh do AI tự chấm khi xem ảnh trong `qa/sheets`. Phần dữ liệu và âm thanh có phép đo bằng `qa/check.py`. Chủ kênh nên xem và nghe lại trước khi dùng.

| Tài sản | Điểm | Căn cứ | Điểm còn yếu |
|---|---|---|---|
| Dữ liệu 23 trận, 84 bàn | 9 | Tổng bàn khớp mọi tỷ số. Đội hình và số áo đối chiếu hai nguồn từ 1950 | Vài phút lệch 1 giữa các nguồn. Đội hình 1930, 1934, 1938 mới có một nguồn |
| Kịch bản 23 trận | 8 | Máy kiểm: khớp tỷ số, phút, đủ tên cầu thủ, huấn luyện viên, trọng tài, không lộ kết quả, dài 17 đến 29 phút | 35% số câu là đường chuyền mô phỏng (ban đầu là 51%). Vài câu ngắn còn lặp giữa các video |
| Cầu thủ, 14 tư thế, 10 khuôn mặt | 8,5 | `poses.jpg`, `stage.jpg` | |
| 82 động tác | 8 | `moves_1.jpg` đến `moves_9.jpg`. Đo: chân trụ trượt tối đa 0,1 cm, bóng lệch chỗ chạm tối đa 4,1 cm, chạy vào ra mọi động tác không bị nhảy | Mới xem ảnh tĩnh và đo, chưa duyệt bằng video |
| Máy dựng trận tự động | 8 | Chơi thử đủ 23 trận: 84 bàn vào lưới đúng giây, đúng người ghi bàn. Không ai chạy quá 11 m/s. Khoảng 97% cầu thủ được gọi tên đang ở bên bóng | Khoảng 3% câu gọi tên chưa kịp có bóng |
| Góc máy | 8 | Bóng luôn trong khung ở các cảnh theo bóng, không cảnh nào ngắn hơn 0,35 giây | Chưa có người xem trọn một trận |
| Sân khấu three.js | 8,5 | `stage.jpg`, cùng nét với bộ vẽ đã duyệt, 10 giây phim vẽ trong khoảng 33 giây trên máy 2 nhân | Mép khán đài hơi răng cưa khi phóng to |
| Cúp, trao cúp, ghế dự bị, huấn luyện viên, bảng thay người, bảng luân lưu, băng đội trưởng | 8 | `stage.jpg`. Cúp là mẫu tự thiết kế | Đội thắng đứng hàng ngang khá đều nhau |
| Thumbnail | 7,5 | `thumbs.jpg`, ba kiểu mỗi trận, không lộ kết quả | Ba kiểu dùng chung cho mọi trận |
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
| 29 âm thanh, nhạc cụ và nhạc | 7,5 | 48 kHz, không vỡ tiếng, vòng lặp không lách cách | Mới đo, **chưa có người nghe duyệt**. Nhạc cụ là tiếng tổng hợp, không phải thu thật |
| Bản trộn cả trận | 7,5 | Thử trận 2014: -14 LUFS, đỉnh -1,7 dB, giọng cao hơn khán giả 13,9 dB (trung vị), khán giả đã giảm 20% theo yêu cầu chủ kênh. Máy vẫn nghe ra 86% số từ trong bản trộn. **Chủ kênh duyệt ngày 25/12/2026** qua đoạn mẫu 34 giây | Chưa nghe trọn một trận |
| Giọng bình luận: một giọng Mỹ, miễn phí | 7,5 | Trận 2014: máy nghe lại cả 288 câu, không câu nào thừa chữ, không câu nào phải thu lại. Câu hô bàn thắng được nâng giọng. **Chủ kênh duyệt ngày 25/12/2026** qua đoạn mẫu 34 giây | Chưa nghe trọn một trận. Tên cầu thủ đọc theo kiểu Mỹ |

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

- Bóng nhảy xa khi hình cắt cảnh (1974), cầu thủ đứng chồng nhau khi luân lưu: đã sửa trong máy dựng.
- Khoảng 10% góc máy gần để bóng chạy ra ngoài khung: nay máy quay dẫn theo bóng và cắt đúng lúc.
- Bản đọc kịch bản có nhãn "Voice 1", "voice 2", số 1 và 2 ở đầu mỗi câu: đã xóa ở cả 23 trận. Thêm `read.txt` chỉ có lời đọc.
- Giọng đọc có thể chèn thêm chữ: nay máy nghe lại từng câu, có chữ thừa thì thu lại.

- Tên MC và tên giọng TTS: một cổng chung `scripts/namegate.py` cho lời đọc, phụ đề, chữ trên hình, tiêu đề, mô tả, thumbnail và file thu.

## Nguồn áo

- Có nguồn cho đúng trận: 1930, 1934, 1938, 1950, 2010, 2014.
- 17 trận còn lại dùng áo truyền thống của nước đó, theo quyết định của chủ kênh. Tên quốc gia có trên bảng tỷ số và thẻ đội hình.
