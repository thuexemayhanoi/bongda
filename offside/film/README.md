# Máy làm phim Offside

Một phim là một thư mục `offside/shorts/Sxx/` (phim dài: `offside/films/Lxx/`):

| File | Là gì | Ai làm |
|---|---|---|
| `script.txt` | Kịch bản: lời đọc, cảnh, nhân vật, tiếng động | Viết tay |
| `Sxx.srt` | Phụ đề, khớp từng từ với giọng đọc | Máy |
| `Sxx.jpg` | Thumbnail 1080×1920 | Máy, theo `poster` và `thumb` |
| `Sxx.json` | Tiêu đề, 2 tiêu đề dự phòng, mô tả, từ khóa, tag, hashtag, bình luận ghim, thông tin video | Máy, theo đầu kịch bản |

File MP4 nằm ở `out/offside/`, không để trong repo.

## Lệnh

```
python3 offside/film/make.py check S01 S02     soát kịch bản: cú pháp, tên cấm, độ dài, tiêu đề, tag
python3 offside/film/make.py look  S01         thêm bảng ảnh mỗi câu một hình và thumbnail (30 giây), xem trước khi làm phim
python3 offside/film/make.py film  S01         làm trọn: giọng, tiếng, hình, ghép, phụ đề, thumbnail, SEO, tự kiểm
python3 offside/film/make.py test  S01 a.mp4   kiểm một file phim: độ dài, độ to, đỉnh tiếng, hình đứng
```

Làm nhanh nhiều phim: GitHub, tab Actions, "Offside films", điền mã phim cách nhau dấu cách. Mỗi phim một máy, khoảng 8 phút. File tải về giữ 30 ngày.

Quy trình mỗi phim: viết `script.txt`, chạy `look`, xem kỹ `out/offside/Sxx/sheet.jpg`, sửa, rồi mới dựng.

## Đầu kịch bản

```
id: S41
title: tối đa 95 ký tự
alt: "Tiêu đề 2" / Tiêu đề 3
thumb: CHỮ TO/2 ĐẾN 3 DÒNG          mỗi dòng tối đa 14 chữ
hook: CHỮ HIỆN Ở/GIÂY ĐẦU
rule: luật kỳ lạ của phim
poster: 3 | pip.kick.joy@-20 b38@12,48*3.4      cảnh và người trên thumbnail
desc: 3 đến 4 câu mô tả
tags: 6 đến 7 từ khóa riêng (máy tự thêm 8 từ khóa chung)
pin: câu hỏi ghim
---
```

## Thân kịch bản

`# 26 .8` đổi nhạc nền (mã `FNH`), số sau là độ to. Mỗi dòng còn lại là một nhịp: **`bối cảnh máy quay | nhân vật, đồ vật | lời đọc`**.

**Bối cảnh:** `3` là `FBC-003`, `v12` là biến thể `FBV-012`, `s5` là bầu trời `FTR-005`. Bỏ trống thì giữ cảnh cũ. Khung nhìn rộng 112, cao 200, người đứng ở y khoảng 50.

**Máy quay:** `wide`, `mid`, để trống là tự chọn, `cu=pip` cận mặt, `as=x,y,rộng` tự đặt. Thêm `+` tiến vào, `-` lùi ra, `!` rung, `=` đứng yên, `<` `>` lia.

**Nhân vật:** `ai.dáng.mặt@x,y*cỡ^chuyểnđộng=số`

- Ai: `pip til gus baz bog ref nan ger`, `n77` (`FNV-077`), `p` `d` đồ vật, `b` hoặc `ball` quả bóng, `x1` món riêng trong `film/extra.js`. Người thứ hai cùng loại viết `gus:1`.
- Dáng: stand hips wave cheer hold both show point up fold back shy run run2 kick sit keep bow think carry salute shrug scared walk wide book drive lie hands. Tự đặt khớp: `(r_60_lL_-10_10)`.
- Mặt: focus calm smile joy shout fear sad cry angry pain blush doubt smug blank sparkle dizzy sleepy jaw grit quiver love.
- Đồ mặc: `.T5` trang phục `FTP-005`, `.W53` đồ của `FNV-053`, `.w(top:shirt,b,w_n:10)` tự đặt, `.w(in:)` bỏ món đang cầm.
- Cỡ: người và nhóm người ghép từ module là số nhân (`*.6`). Con vật và đồ vật ghi từ 4 trở lên là chiều cao.
- Chuyển động: `^to=x,y,giây`, `^fly=x,caođỉnh,yđáp,giây^spin=.5`, `^drop`, `^pop`, `^at=.4` là bắt đầu lúc 40% câu.
- Người ở lại cho tới khi đổi cảnh. `-pip` bỏ một người, `!` bỏ hết.
- `"CHỮ_BẢNG".r@x,y*cỡ` là tấm bảng, `law"DÒNG_1/DÒNG_2":1` bảng luật, `c37` phép lạ `FCC-037`.

**Lời đọc:** chữ thường là người kể, `pip"..."` là nhân vật nói (cùng một giọng, máy nâng hạ cao độ). `(.4)` nghỉ 0,4 giây, `~a26` tiếng `FAT-026`, `~c33` tiếng chung `FTC-033`, `{{GOAL!}}:g` chữ bật lên màn hình.

## Độ dài

Short phải từ 2:30 đến 2:55. Số từ cộng ba lần số giây nghỉ phải từ 460 đến 575. **Nhắm khoảng 490:** ở mức 460 giọng đọc thường hụt vài giây và máy sẽ dừng, đòi viết thêm.

## Máy tự gác

- Cấm tên MC, tên giọng đọc, nhãn người nói, ký hiệu lọt vào lời đọc.
- Thu xong máy nghe lại từng câu, có chữ ngoài kịch bản thì thu lại.
- Tiếng -14 LUFS, đỉnh dưới -0,8 dB, hình và tiếng lệch không quá 0,25 giây.
- Hai phim liền nhau không mở cùng bối cảnh, một bối cảnh mở tối đa 5 phim.

## Phim dài (L01 đến L50)

- Khung ngang 1920×1080, 10 đến 15 phút, file ở `offside/films/Lxx/`: `script.txt`, và sau khi dựng có `.srt`, `.jpg` (thumbnail), `.json` (SEO). Phim MP4 không để trong repo.
- `make.py check` đòi: số từ + 3 × số giây nghỉ từ 1.980 đến 2.900, ít nhất 3 chương (`== Tên chương`). Thực tế cần khoảng 50 cảnh, mỗi cảnh khoảng 36 từ, chừng 1.900 từ.
- `alt:` là tiêu đề dự phòng, `thumb:` là chữ thumbnail (dấu `/` xuống dòng), `poster:` là hình thumbnail: nhân vật đặt ở x từ 40 trở lên vì chữ nằm bên trái.
- 20 giây cuối là màn hình kết thúc: chừa chỗ cho nút đăng ký, video phù hợp nhất với người xem và danh sách phát.
- Mặt đất ở y = 46. Bóng rơi thì cho `^to=x,46,giây`, để y nhỏ hơn là bóng ra khỏi khung.
- Bóng thường là `ball@x,y*1.6`. Đọc `Ball in... Ball in...` liền nhau máy nghe dễ báo sai chữ, nên viết khác đi.
- Dựng: `gh workflow run "Offside films" --ref main -f ids="L38"`, mỗi phim một máy, khoảng 35 đến 45 phút.
