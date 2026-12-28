# Thị trấn Offside: 100 chủ đề hài bóng đá người que

Series tiếng Anh mới của kênh: phép thuật, giả tưởng, luật kỳ lạ, tư duy ngược. Chuyện xảy ra ở thị trấn hư cấu Offside, nơi luật bóng đá là luật đời sống. **Phim nào cũng phải có quả bóng.**

Trạng thái ngày 29/12/2026: **mới là nghiên cứu**. Chưa có kịch bản, chưa dựng tài sản, chưa làm phim.

| File | Nội dung |
|---|---|
| `TOPICS.md` | 100 chủ đề, đọc nhanh trên điện thoại |
| `offside_matrix.xlsx` | Đủ 10 tab: chủ đề, tài sản, luật đa dạng, nhân vật, công thức dựng, bằng chứng, dò trùng |
| `topics.json` | 100 chủ đề cho máy đọc, kèm mã tài sản từng phim |
| `assets.json` | 2.189 món tài sản: mã, nhóm, cách làm, đợt, phim nào dùng |

## Kế hoạch

| Đợt | Số phim | Món tài sản phải có thêm |
|---|---|---|
| 1 | 12 (10 Shorts, 2 phim dài) | 444 |
| 2 | 55 | 1.179 |
| 3 | 33 | 566 |

- 50 Shorts dài 2:30 đến 2:55 (mã S01 đến S50), 50 phim dài 10 đến 15 phút (mã L01 đến L50).
- Trong 2.189 món: 1.728 dựng mới, 240 ghép từ module, 213 biến thể, 8 đã có trong repo này. Số đếm từ ma trận, chưa phải từ kịch bản, nên sẽ xê dịch.
- `how` là cách làm, `role` là vai trò, `reference` là mẫu gần tên ở các repo bong, bi-video, stickman-studio. Mẫu khớp theo tên, chưa xem từng hình.

## Luật riêng của series

- Một diện mạo bối cảnh dùng tối đa 5 phim. Hai phim đăng liền nhau không mở ở cùng bối cảnh.
- Mặt 8 nhân vật chính không đổi, chỉ đổi đồ: Pip, Gerald (quả bóng), Gus, Tilly, Baz, Coach Boggle, Ref Crumb, Nana Dot.
- Mọi thứ là hư cấu: không cầu thủ thật, đội thật, cúp thật, logo.
- Luật trận thật trong `AGENTS.md` (đúng quốc gia, đúng sân, đúng năm) không áp cho series này. Luật giọng đọc, cổng chặn tên, bản quyền và QA từ 7 điểm vẫn áp đủ.

## Chờ chủ kênh chốt

1. **Khung hình phim dài.** Ma trận đang ghi phim dài là khung ngang 1920×1080, còn `AGENTS.md` ghi lệnh ngày 28/12/2026 là mọi video mới làm khung dọc.
2. **Giọng phụ** cho Nana Dot và Gerald. Luật đang là một giọng duy nhất, `assets.json` chưa tính giọng phụ.
