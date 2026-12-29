# Thị trấn Offside: 100 chủ đề hài bóng đá người que

Series tiếng Anh mới của kênh: phép thuật, giả tưởng, luật kỳ lạ, tư duy ngược. Chuyện xảy ra ở thị trấn hư cấu Offside, nơi luật bóng đá là luật đời sống. **Phim nào cũng phải có quả bóng.**

Trạng thái ngày 29/12/2026: **đã dựng đủ 2.189 món tài sản, món nào cũng từ 7 điểm** (`qa/QA.md`, có bảng ảnh để xem). **Xong 50 phim dài L01 đến L50**, đã lên kênh và hẹn giờ 23/1 đến 17/2/2027, link ở `offside/films/youtube.json`, thumbnail riêng gắn sau vì YouTube giới hạn số lần mỗi ngày. **Lô 1 xong: 50 Shorts S01 đến S50**, khung dọc, 2:30 đến 2:46. Kịch bản, phụ đề, thumbnail và SEO của từng phim ở `shorts/Sxx/`, danh sách ở `shorts/README.md`. File MP4 gửi thẳng cho chủ kênh, không để trong repo. Tiếp theo là lô 2: 50 phim dài L01 đến L50. Đăng YouTube thì chờ chủ kênh bảo.

| Đường dẫn | Nội dung |
|---|---|
| `TOPICS.md` | 100 chủ đề, đọc nhanh trên điện thoại |
| `offside_matrix.xlsx` | Đủ 10 tab: chủ đề, tài sản, luật đa dạng, nhân vật, công thức dựng, bằng chứng, dò trùng |
| `topics.json` | 100 chủ đề cho máy đọc, kèm mã tài sản từng phim |
| `assets.json` | 2.189 món tài sản: mã, tên, nhóm, đợt, phim nào dùng |
| `kit/` | 1.846 món hình, vẽ bằng code (Canvas 2D), nét nào cũng phóng to được không vỡ |
| `sound/files/` | 343 file tiếng và nhạc `.ogg`, 48 kHz: 212 tiếng riêng, 53 tiếng chung, 28 nhạc nền, 50 nhạc phim |
| `film/` | Máy làm phim: từ `script.txt` ra MP4, phụ đề, thumbnail, SEO. Cách viết kịch bản ở `film/README.md` |
| `shorts/` | 50 Shorts: kịch bản, SRT, JPG, JSON từng phim |
| `qa/` | Điểm từng món (`qa.json`), báo cáo (`QA.md`), 23 bảng ảnh |

## Tài sản hình

| Mã | Nhóm | Số món | File |
|---|---|---|---|
| FCH | Nhân vật chính | 8 | `kit/cast.js`, Gerald ở `kit/all.js` |
| FTP, FMG, FAO | Trang phục, module dáng và tóc, áo đấu hư cấu | 82 | `kit/cast.js` |
| FNV | Dân thị trấn, con vật, quái vật | 320 | `kit/people.js`, `kit/beasts.js` |
| FNM | Nét mặt | 14 | `kit/person.js` |
| FDT | Động tác | 60 | `kit/moves.js` |
| FBG | Kiểu quả bóng | 117 | `kit/balls.js` |
| FDC, FDN | Đạo cụ, đồ nền | 648 | `kit/props0.js` đến `props9.js` |
| FBC, FBV, FTR | Bối cảnh, biến thể giờ và thời tiết, bầu trời | 395 | `kit/sets1.js` đến `sets4.js`, `kit/looks.js` |
| FCC | Cơ chế, phép lạ | 148 | `kit/tricks.js` |
| FHU, FMC | Hiệu ứng, máy quay và chuyển cảnh | 54 | `kit/fx.js`, `kit/camera.js` |

Cách vẽ một cảnh (chạy trong trình duyệt hoặc Node):

```js
import { Pen, STORE } from './kit/pen.js';
import './kit/all.js';
const g = new Pen(ctx, { t: 1.2, lw: .55 });         // t là giây, mọi thứ tự chuyển động theo t
ctx.setTransform(k, 0, 0, k, 100 * k, 200 * k);       // sân khấu vuông: x -100..100, y 0..200, y đi lên
g.draw('U FBC-003 0 0 1; U FCH-001 -20 50 .31 0 run m joy; U FCH-002 6 50 .05 0 joy; U FDC-004 40 50 .4');
//      bối cảnh          Pip chạy, mặt vui                Gerald                     cái ô
```

- Chữ viết tắt của bút ở đầu `kit/pen.js`. Người viết theo `kit/person.js`: `b:` dáng, `hr:` tóc, `top:` áo, `p:` tư thế, `m:` nét mặt.
- Bối cảnh vuông, cắt được cả hai khổ. Khung dọc là `[-56.25, 0, 112.5, 200]`, khung ngang là `STORE[id].wide` (đã chỉnh để không cắt ngang biển hiệu).
- Phép lạ và máy quay nhận bối cảnh, nhân vật khác: `STORE['FCC-018'].draw(g, 'bare')` vẽ phép lạ không kèm nền mẫu, `shot('FMC-002', ...)` trong `kit/camera.js`.
- Xem ảnh: `node kit/sheet.mjs ra.jpg FDC- 1 60`, `node kit/setsheet.mjs ra.jpg FBC- 1 40 6 250 tall`, `node kit/strip.mjs ra.jpg FCC- 1 20`. Cần `npm i @napi-rs/canvas` trong thư mục `offside/`.

## Tài sản tiếng

- `sound/make.py` dựng lại toàn bộ, `sound/effects.py` và `sound/better.py` là cách làm từng tiếng, `sound/tunes.py` là nhạc. Mọi thứ tính bằng code, không lấy mẫu của ai.
- Tiếng người trong đám đông lấy từ `sound/bank/`: 72 câu ngắn do giọng đọc miễn phí của repo thu, đã cho máy nghe lại, không có tên riêng.
- Nền (FTC-001 đến 024) và nhạc lặp được liền mạch. `sound/measured.json` có độ dài, độ to từng file.

## Kế hoạch

| Đợt | Số phim | Món tài sản |
|---|---|---|
| 1 | 12 (10 Shorts, 2 phim dài) | 444 |
| 2 | 55 | thêm 1.179 |
| 3 | 33 | thêm 566 |

50 Shorts dài 2:30 đến 2:55 (mã S01 đến S50), 50 phim dài 10 đến 15 phút (mã L01 đến L50). Số món đếm từ ma trận, chưa phải từ kịch bản, nên khi viết kịch bản sẽ thêm bớt vài món.

## Luật riêng của series

- Một diện mạo bối cảnh dùng tối đa 5 phim. Hai phim đăng liền nhau không mở ở cùng bối cảnh.
- Mặt 8 nhân vật chính không đổi, chỉ đổi đồ: Pip, Gerald (quả bóng), Gus, Tilly, Baz, Coach Boggle, Ref Crumb, Nana Dot.
- Mọi thứ là hư cấu: không cầu thủ thật, đội thật, cúp thật, logo.
- Luật trận thật trong `AGENTS.md` (đúng quốc gia, đúng sân, đúng năm) không áp cho series này. Luật giọng đọc, cổng chặn tên, bản quyền và QA từ 7 điểm vẫn áp đủ.
- Sửa hay thêm món nào thì chạy lại: `node kit/frames.mjs`, `node --expose-gc kit/qa.mjs`, `sh qa/sheets.sh`, `python3 qa/build.py`. Phải in ra đủ số món, không có `NOT PASSED`.

## Chờ chủ kênh chốt

1. **Khung hình phim dài: ngang 1920×1080** (chủ kênh chốt ngày 29/12/2026). Shorts vẫn khung dọc.
2. **Giọng phụ** cho Nana Dot và Gerald. Luật đang là một giọng duy nhất.
3. **Nghe tiếng.** Chưa có tai người nghe 343 file âm thanh, xem mục "Nên nghe thử trước" trong `qa/QA.md`.
