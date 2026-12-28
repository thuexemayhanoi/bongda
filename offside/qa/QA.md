# QA tài sản Offside

**2189 món, tất cả từ 7 điểm trở lên. Trung bình 8.0.** Điểm từng món ở `qa.json`.

| Nhóm | Số món | 7 điểm | 8 điểm | 9 điểm | Trung bình |
|---|---|---|---|---|---|
| Bối cảnh | 322 | 40 | 211 | 71 | 8.1 |
| Nhân vật phụ, sinh vật | 320 | 26 | 244 | 50 | 8.1 |
| Đạo cụ | 594 | 84 | 417 | 93 | 8.0 |
| Kiểu bóng | 117 | 17 | 78 | 22 | 8.0 |
| Cơ chế, phép lạ | 148 | 20 | 95 | 33 | 8.1 |
| Tiếng riêng | 212 | 43 | 169 | 0 | 7.8 |
| Nhân vật chính | 8 | 0 | 1 | 7 | 8.9 |
| Trang phục dàn chính | 24 | 3 | 14 | 7 | 8.2 |
| Module ghép người | 34 | 5 | 29 | 0 | 7.9 |
| Áo đội hư cấu | 24 | 3 | 16 | 5 | 8.1 |
| Nét mặt mới | 14 | 2 | 12 | 0 | 7.9 |
| Động tác đời thường | 60 | 10 | 40 | 10 | 8.0 |
| Đồ nền dùng chung | 54 | 6 | 41 | 7 | 8.0 |
| Hiệu ứng dùng chung | 30 | 6 | 19 | 5 | 8.0 |
| Trời và ánh sáng | 12 | 2 | 10 | 0 | 7.8 |
| Máy quay, chuyển cảnh, chữ | 24 | 4 | 13 | 7 | 8.1 |
| Nhạc nền dùng chung | 28 | 0 | 28 | 0 | 8.0 |
| Tiếng nền và tiếng động chung | 53 | 7 | 46 | 0 | 7.9 |
| Biến thể bối cảnh | 61 | 9 | 41 | 11 | 8.0 |
| Nhạc chủ đề phim dài | 50 | 0 | 50 | 0 | 8.0 |

## Chấm thế nào

- **Hình** (1.846 món): Claude nhìn từng món trên các bảng ảnh trong thư mục này rồi cho điểm. Món dưới 7 đã vẽ lại. 7 là dùng được, 8 là tốt, 9 là rất tốt. Đây là chấm bằng mắt của AI, chủ kênh xem rồi đổi điểm trong `build.py` nếu thấy khác.
- **Máy kiểm hình** (`node --expose-gc kit/qa.mjs`): món nào cũng vẽ được, không trống, có nét mực, bối cảnh kín khung, món động thì có động. Kết quả ở `machine.json`.
- **Chữ trên hình**: 950 từ tiếng Anh đã soát chính tả và chạy qua `scripts/namegate.py`, không còn từ nào bị chặn. Không có chữ viết ngược, không có biển hiệu bị cắt ngang ở khổ 16:9.
- **Tiếng và nhạc** (343 file): đo độ to, đỉnh, khoảng lặng, chỗ nối vòng lặp. **Chưa có tai người nghe.** Tiếng động được cho máy nhận dạng âm thanh YAMNet nghe: 215/262 tiếng được máy xếp đúng loại trong 3 đoán đầu, 262/262 trong 8 đoán đầu. Các tiếng máy nghe kém đã làm lại, và bản được chọn là bản máy nhận ra rõ nhất, nên con số này là điểm của bài đã luyện, không phải bài thi lạ. Cả 78 bản nhạc máy đều nghe ra là nhạc.

## Nên nghe thử trước

`sound/files/`: FAT-124 phấn viết, FAT-060 bịch bao tải, FAT-046 súp sôi, FAT-024 két mở, FAT-101 đất ngáp, FTC-023 nền sa mạc. Đây là các tiếng máy nhận ra kém chắc nhất.

## Bảng ảnh

### nhan vat chinh

![nhan_vat_chinh](01_nhan_vat_chinh.jpg)

### dan thi tran 1

![dan_thi_tran_1](02_dan_thi_tran_1.jpg)

### dan thi tran 2

![dan_thi_tran_2](03_dan_thi_tran_2.jpg)

### dan thi tran 3

![dan_thi_tran_3](04_dan_thi_tran_3.jpg)

### quan ao

![quan_ao](05_quan_ao.jpg)

### dang nguoi va toc

![dang_nguoi_va_toc](06_dang_nguoi_va_toc.jpg)

### ao dau

![ao_dau](07_ao_dau.jpg)

### net mat

![net_mat](08_net_mat.jpg)

### qua bong

![qua_bong](09_qua_bong.jpg)

### dao cu 1

![dao_cu_1](10_dao_cu_1.jpg)

### dao cu 2

![dao_cu_2](11_dao_cu_2.jpg)

### dao cu 3

![dao_cu_3](12_dao_cu_3.jpg)

### do nen

![do_nen](13_do_nen.jpg)

### boi canh 1

![boi_canh_1](14_boi_canh_1.jpg)

### boi canh 2

![boi_canh_2](15_boi_canh_2.jpg)

### boi canh 3

![boi_canh_3](16_boi_canh_3.jpg)

### boi canh khac gio

![boi_canh_khac_gio](17_boi_canh_khac_gio.jpg)

### bau troi

![bau_troi](18_bau_troi.jpg)

### dong tac

![dong_tac](19_dong_tac.jpg)

### phep la 1

![phep_la_1](20_phep_la_1.jpg)

### phep la 2

![phep_la_2](21_phep_la_2.jpg)

### hieu ung

![hieu_ung](22_hieu_ung.jpg)

### may quay

![may_quay](23_may_quay.jpg)
