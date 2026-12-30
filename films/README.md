# Phim trận câu lạc bộ và Euro

Mỗi trận một file `films/NNN.txt` (NNN là số thứ tự trong `data/next_matches.xlsx`). Máy đọc file này, dựng kịch bản đủ 17 đến 29 phút vào `matches/<mã phim>/`, rồi mọi lệnh cũ chạy được với số hoặc mã phim.

```bash
python3 scripts/build_films.py 1        # kịch bản: matches/001-milan-liverpool-2005/
python3 qa/films_check.py 1             # luật: không lộ kết quả, đúng tỷ số, đủ tên, không trùng câu
python3 qa/match_check.py 1             # chơi thử cả trận mà không vẽ
python3 make.py stills 1                # ảnh để duyệt
```

Mô tả, thẻ, mốc chương cho YouTube: `python3 scripts/films_seo.py` ghi vào `films/seo/NNN.json`, câu mở đầu và thẻ lấy từ `films/seo.txt`. Ảnh bìa để đăng: `films/thumbs/NNN.jpg` (dùng ảnh này, không dùng thumb trong gói film cũ của lô 1). Phụ đề của tiếng đã chốt: `films/srt/NNN.srt`, chép từ `captions.srt` trong `report-<mã>` của lần dựng cuối. Bảng tổng theo thứ tự đăng: `films/INDEX.md` (cùng lệnh trên tự tạo).

Lô 1 (20 phim) đã lên kênh ngày 30/12/2026: link và giờ đăng thật ở `films/youtube.json`, mỗi ngày 1 phim lúc 20h New York, từ 31/12/2026 đến 19/1/2027 (chủ kênh chọn). Giờ trong `INDEX.md` và `proposed` chỉ là đề xuất cũ.

Dựng phim trên GitHub: Actions, "Render a match", ô `year` điền **mã phim đầy đủ** (`001-milan-liverpool-2005`). Cả lô: Actions, "Render a batch", ô `keys` điền các mã cách nhau bằng dấu cách, mỗi lúc dựng 2 phim.

## Viết một phim

Đầu file là dữ kiện, mỗi dòng một mục:

| Dòng | Nghĩa |
|---|---|
| `key`, `title`, `thumb`, `comp`, `date`, `time` | Mã phim, tiêu đề, chữ thumbnail, dòng giải đấu trên thẻ, ngày, giờ địa phương |
| `ground`, `att`, `ref`, `light` | Sân (tên trong `data/grounds.json`), khán giả, trọng tài (`ref ?`: nguồn không ghi tên), `night` hoặc `day` |
| `banner`, `party`, `note` | Chữ trên tường ở cuối phim (mặc định CHAMPIONS, trận lượt về tự đổi), đội ăn mừng nếu không phải đội thắng trận (021: thua mà vô địch), một dòng dưới tỷ số cuối. Trận không có cúp thì bắt buộc đặt `banner` |
| `winner`, `score`, `home`, `agg`, `through`, `cup` | Đội thắng, tỷ số theo thứ tự bảng chữ cái, đội nhà (`-` là sân trung lập), tỷ số lượt đi, đội đi tiếp, có lễ trao cúp hay không |
| `kits`, `sources` | `sourced` hoặc `traditional`; nguồn |
| `ground_line`, `weather`, `mood`, `laws` | Câu về sân, không khí, màu tiếng khán giả, luật được nhắc |
| `team`, `xi`, `sub`, `card` | Đội, sơ đồ, HLV, màu áo; 11 người từ thủ môn rồi từng hàng phải sang trái (`*` là đội trưởng); thay người; thẻ (`card 24~`: nguồn chỉ cho biết có thẻ, phút là ước lượng) |

Sau đó là diễn biến có thật: `@54 goal LIV Gerrard (Riise)`, các loại khác: `penalty`, `save`, `chance`, `woodwork`, `clearance`, `disallowed`, `appeal`, `injury`, `collision`, `free kick`, `block`, `story`. Dưới mỗi diễn biến:

- `L` câu dẫn vào, `M` câu chính, `S` câu bàn (đọc chậm hơn).
- Bàn thắng phải có `H` (cách ghi bàn, để máy dựng đúng) và `T` (kỹ thuật dứt điểm | câu lúc quay chậm).
- `~ s ...` hoặc `~ m ...` là chuyện bên lề có thật, máy tự xếp vào chỗ trống; `~48 m ...` là đúng phút đó.
- `: pre`, `: ht`, `: ft`, `: end`, `: last` là trước trận, giờ nghỉ, hết giờ, sau trận, câu cuối.
- `slow 2 90 95 22` là từ phút 90 đến 95 của hiệp 2, mỗi phút trận dài 22 giây phim thay vì 10, để kể kịp khi bàn thắng dồn dập. `bias 0-1.5` là số bàn một đội còn thiếu cho mục tiêu của mình (trận quyết định ngôi vô địch), để lời bình không khen nhầm đội.
- `V ...` ngay dưới dòng `@`: **ai có mặt trong tình huống, bắt buộc**, để hình không phải đoán từ lời bình.
  - Cú sút (`save chance woodwork clearance block disallowed free kick`): `V Người sút (Người chuyền) < Người cản`, thêm `| head`, `| foot`, `| bicycle` khi câu chữ dễ hiểu nhầm.
  - Lỗi (`penalty appeal collision`): `V Người bị phạm lỗi < Người phạm lỗi | cách`, cách là `trip slide hold hand`, thêm `wait` (trọng tài chờ trợ lý), `screen` (xem VAR rồi mới cho), `point` (chỉ còn chỉ tay vào chấm, lỗi đã xảy ra từ trước), `other` (thổi ngược lại).
  - Đau, chuột rút (`injury`): `V Tên`, không ai đốn anh ta.
  - `V screen` dưới `@.. story`: trọng tài dừng trận, đi xem màn hình.
  - Từ lúc cho phạt đền tới lúc sút không ai đá bóng, máy cũng không chèn lời bình.
- `done yes` khi phim đã dựng: máy không viết lại `script.json` của phim đó nữa. Kho câu dùng chung cho mọi phim, nên sửa một phim là lời tự động của các phim sau đổi theo.
- `change Câu cũ. => Câu mới.` đổi đúng một câu máy viết trong phim đó (khi giọng đọc làm máy nghe ra tên giọng, hay câu dở), câu mới không dài hơn câu cũ, các câu khác giữ nguyên.
- `skip 44 Tên` bỏ một cú sút có trong biên bản, `skip 44 all` bỏ cả phút đó.
- `pen MIL Serginho 27 over | ...` là từng quả luân lưu.

Sự kiện có thật từng cú sút lấy từ biên bản, nằm ở `films/record/NNN.json`. Lời thì tự viết, không chép câu của ai. Câu nối giữa các diễn biến nằm ở `scripts/phrases_b.py`. Cách đọc tên nước ngoài: `films/say.json`, chuỗi trong dấu `/.../` là ký hiệu âm.
