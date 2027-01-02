# Checkpoint SEO kênh Stickman Goals

Lúc 16:45 ngày 01/01/2027. Bảng đầy đủ: `YOUTUBE_SEO_MASTER_MATRIX.xlsx`, sổ thay đổi: `CHANGELOG.json`.

## Đã xong
- 100/100 phim trận đã lên kênh, có phụ đề, playlist, thẻ, nhãn AI, hẹn giờ tới 10/04/2027.
- 60/60 Shorts kỹ thuật và luân lưu có Video liên quan.
- 100/100 phim trận có màn hình kết thúc (trước đó chưa có phim nào). 23 phim World Cup và 50 phim Offside đã có sẵn, đã mở kiểm.
- Mô tả kênh, từ khóa kênh, trang chủ (video giới thiệu, thêm 2 phần), mô tả 5 playlist.

## Còn lại, làm từ trên xuống
1. Ảnh bìa: Shorts luân lưu 05 đến 30 (`shootouts/COVERS.md`), rồi 20 phim dài có `thumbnail: false` trong `films/youtube.json`. YouTube giới hạn mỗi ngày; báo hết lượt thì dừng, hôm sau làm tiếp.
2. Đổi Video liên quan sang phim đúng trận khi phim đó công khai: `better` trong `plan.json`, có ngày.
3. Gắn Video liên quan cho 50 Shorts Offside từ 23/01/2027.
4. Bình luận ghim: chờ chủ kênh đồng ý.
5. Xem số liệu ngày 08/01 và 29/01/2027.

## Không đụng
- Lịch đăng, tên kênh, tiêu đề đang chạy, khai báo trẻ em và AI.
- Shorts "What If?" (17 đã hẹn giờ, 33 bản nháp): phiên khác đang làm.

## Cách làm
- Mã dán vào trang `/video/ID/edit`: `films/upload/page/seo.js` (`__rel`, `__end`, `__run`, `__covers`); danh sách ảnh bìa còn thiếu: `python3 films/upload/covers.py`, gắn xong ghi bằng `covers.py done MÃ ...`.
- Ghi thay đổi vào `CHANGELOG.json`, sửa `plan.json`, rồi `python3 scripts/seo_matrix.py` và tính lại công thức bằng LibreOffice.
