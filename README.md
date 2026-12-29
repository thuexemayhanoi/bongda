# Stickman Goals

Bộ dựng phim bóng đá người que, tái hiện các trận tranh chức vô địch World Cup từ 1930 đến 2026, bình luận tiếng Anh.

Ý tưởng, luật giọng đọc và quy trình: xem [AGENTS.md](AGENTS.md). Điểm chất lượng: xem [qa/QA_REPORT.md](qa/QA_REPORT.md).

Kịch bản và tiêu đề 23 trận: [matches/README.md](matches/README.md). Bảng dữ liệu Excel: [data/world_cup_finals.xlsx](data/world_cup_finals.xlsx). Matrix 100 phim tiếp theo (Cúp C1, Euro, giải Anh): [data/next_matches.xlsx](data/next_matches.xlsx).

![23 sân đấu](qa/sheets/stadiums_air.jpg)

![Áo đấu 23 trận](qa/sheets/kits.jpg)

![Luật theo từng thời kỳ](qa/sheets/laws.jpg)

![Cảnh dựng bằng three.js](qa/sheets/stage.jpg)

82 động tác cầu thủ: `qa/sheets/moves_1.jpg` đến `moves_9.jpg`. Tín hiệu trọng tài: [signals.jpg](qa/sheets/signals.jpg).

## Cài đặt

Cần Python 3.10 trở lên, Node 20 trở lên, FFmpeg và Chrome.

```bash
pip install -r requirements.txt
python3 make.py setup        # tải giọng đọc (350 MB), phông chữ, three.js, báo thiếu gì
```

## Dùng

```bash
python3 make.py stills 2014                  # ảnh các khoảnh khắc chính, để duyệt trước
python3 make.py thumb 2014                   # ba thumbnail
python3 make.py preview 2014 1290 1312       # trang 3D cho điện thoại, tự xoay góc nhìn
python3 make.py video 2014 --from 1290 --to 1320   # một đoạn
python3 make.py video 2014                   # cả trận: giọng, âm thanh, hình, phụ đề
python3 make.py check                        # mọi phép kiểm
```

Lệnh bị ngắt thì chạy lại, máy làm tiếp chỗ dở. Vẽ nhanh trên nhiều máy: tab Actions của GitHub, "Render a match".

Tốc độ đo ngày 24/12/2026 trên máy 2 nhân, không card đồ họa: 10 giây phim Full HD vẽ trong khoảng 33 giây.

```bash
python3 scripts/build_scripts.py                       # viết lại cả 23 kịch bản
python3 scripts/check_script.py matches/*/script.json  # kịch bản có lộ tên MC, tên giọng, nhãn hay kết quả không
python3 scripts/voice.py --listen matches/2014/script.json out/2014/voice  # cho máy nghe lại file thu
python3 qa/match_check.py 2014                         # chơi thử một trận và đo
python3 qa/sheets.py                                   # vẽ lại ảnh kiểm tra
python3 demo/film.py still 7.9 14.3                    # ảnh tĩnh của trận mẫu 20 giây
```

## Nguồn

- Tỷ số và bàn thắng: [martj42/international_results](https://github.com/martj42/international_results), CC0.
- Đội hình, thẻ, thay người, diễn biến: bài Wikipedia của từng trận và các nguồn trong `scripts/finals_research.py`. Lời bình tự viết.
- Áo đấu: nguồn từng trận ghi trong `data/finals.json`.
- Sân đấu: bài Wikipedia của từng sân, link trong `data/stadiums.json`. Hình vẽ giản lược, không đúng tỷ lệ.
- Luật: nguồn từng luật ghi trong `data/laws.json`.
- Phông chữ Anton và Barlow Condensed: SIL Open Font License, bản giấy phép trong `assets/fonts`.

Dự án độc lập, không liên kết với FIFA hay liên đoàn nào.
