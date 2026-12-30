# Tải phim lên kênh bằng Chrome

`light.sh RUN số...` lấy phim từ GitHub, làm bản nhẹ. `up.py số ngày` gói phim + chữ + thumbnail + phụ đề + lịch vào một file `pack.mp4`.
Gửi `pack.mp4` lên kho tạm (vidIQ `video_upload`, localFile), mở trang tải lên của Studio, rồi trong trang:
1. `fetch(url, Range 900000 byte cuối)` -> `window.M`; `eval(M.lib)`; `__film(url, tổng - 900008)`; xong thì `__fill()`, `__sched()`, gõ giờ 08:00 bằng tay, `__done()`.
2. `/video/ID/translations`: `eval(sessionStorage.lib)`, `__subs()`.
