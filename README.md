# Stickman Goals

Bộ dựng phim bóng đá người que, tái hiện các trận tranh chức vô địch World Cup từ 1930 đến 2026, bình luận tiếng Anh.

Ý tưởng, luật giọng đọc và quy trình: xem [AGENTS.md](AGENTS.md). Điểm chất lượng: xem [qa/QA_REPORT.md](qa/QA_REPORT.md).

Kịch bản và tiêu đề 23 trận: [matches/README.md](matches/README.md). Bảng dữ liệu Excel: [data/world_cup_finals.xlsx](data/world_cup_finals.xlsx).

![23 sân đấu](qa/sheets/stadiums_air.jpg)

![Áo đấu 23 trận](qa/sheets/kits.jpg)

![Luật theo từng thời kỳ](qa/sheets/laws.jpg)

55 động tác cầu thủ: `qa/sheets/moves_1.jpg` đến `moves_6.jpg`. Tín hiệu trọng tài: [signals.jpg](qa/sheets/signals.jpg).

## Cài đặt

Cần Python 3.10 trở lên và FFmpeg.

```bash
pip install -r requirements.txt
mkdir -p ~/.fonts && cp assets/fonts/*.ttf ~/.fonts/ && fc-cache -f
```

## Dùng

```bash
python3 qa/check.py                                  # kiểm dữ liệu, áo, sân, kịch bản, động tác, luật, âm thanh
python3 qa/sheets.py                                 # vẽ lại ảnh kiểm tra, thêm "stadiums", "teams", "moves" hoặc "rules" để chỉ vẽ một loại
python3 demo/film.py still 7.9 14.3                  # ảnh tĩnh của trận mẫu
python3 demo/skills_film.py check                    # clip mẫu kỹ năng 20 giây: kiểm tốc độ, va chạm, việt vị (still, seg như trận mẫu)
python3 scripts/build_scripts.py                     # viết lại cả 23 kịch bản
python3 scripts/check_script.py matches/*/script.json # kịch bản có lộ tên MC hay lộ kết quả không
python3 scripts/voice.py demo/script.json out/voice  # thu giọng tạm
python3 demo/mix.py                                  # trộn âm thanh trận mẫu
```

Giọng đọc cần hai file mô hình Kokoro (khoảng 350 MB). Tải từ GitHub `thewh1teagle/kokoro-onnx`, bản `model-files-v1.0`, đặt vào `~/.cache/kokoro`.

## Nguồn

- Tỷ số và bàn thắng: [martj42/international_results](https://github.com/martj42/international_results), CC0.
- Đội hình, thẻ, thay người, diễn biến: bài Wikipedia của từng trận và các nguồn trong `scripts/finals_research.py`. Lời bình tự viết.
- Áo đấu: nguồn từng trận ghi trong `data/finals.json`.
- Sân đấu: bài Wikipedia của từng sân, link trong `data/stadiums.json`. Hình vẽ giản lược, không đúng tỷ lệ.
- Luật: nguồn từng luật ghi trong `data/laws.json`.
- Phông chữ Anton và Barlow Condensed: SIL Open Font License, bản giấy phép trong `assets/fonts`.

Dự án độc lập, không liên kết với FIFA hay liên đoàn nào.
