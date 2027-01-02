# Checkpoint SEO kênh Stickman Goals

Lúc 13:25 ngày 02/01/2027. Bảng đầy đủ: `YOUTUBE_SEO_MASTER_MATRIX.xlsx`, sổ thay đổi: `CHANGELOG.json`.

## Đã xong
- 100/100 phim trận đã lên kênh, có phụ đề, playlist, thẻ, nhãn AI, hẹn giờ tới 10/04/2027.
- 60/60 Shorts kỹ thuật và luân lưu có Video liên quan.
- 100/100 phim trận có màn hình kết thúc (trước đó chưa có phim nào). 23 phim World Cup và 50 phim Offside đã có sẵn, đã mở kiểm.
- Ảnh bìa đủ cho 173 phim dài và 30 Shorts luân lưu (46 ảnh cuối gắn ngày 02/01/2027).
- Mô tả kênh, từ khóa kênh, trang chủ (video giới thiệu, thêm 2 phần), mô tả 5 playlist.

## Còn lại, làm từ trên xuống
1. Đổi Video liên quan sang phim đúng trận khi phim đó công khai: `better` trong `plan.json`, có ngày. Đến hạn đầu tiên: 3yyTG7myoqQ sang S8fAj30M9Xo, sau 22:00 ngày 02/01/2027.
2. Gắn Video liên quan cho 50 Shorts Offside từ 23/01/2027.
3. Bình luận ghim: chờ chủ kênh đồng ý.
4. Xem số liệu ngày 08/01 và 29/01/2027.

## Không đụng
- Lịch đăng, tên kênh, tiêu đề đang chạy, khai báo trẻ em và AI.
- Shorts "What If?" (50, đã hẹn giờ hết): phiên khác làm.

## Cách làm
- Mã dán vào trang `/video/ID/edit`: `films/upload/page/seo.js` (`__rel`, `__end`, `__run`, `__covers`); danh sách ảnh bìa còn thiếu: `python3 films/upload/covers.py`, gắn xong ghi bằng `covers.py done MÃ ...`.
- Ghi thay đổi vào `CHANGELOG.json`, sửa `plan.json`, rồi `python3 scripts/seo_matrix.py` và tính lại công thức bằng LibreOffice.
