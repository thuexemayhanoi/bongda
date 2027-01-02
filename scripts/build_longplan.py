#!/usr/bin/env python3
"""Plan of 30 long videos (8 to 15 minutes): data/long_videos_30.xlsx. Text in longplan/videos.py, numbers from seo/*.tsv, dates from the logs of the channel.
What a person types in the workbook (status, results) is kept: run with the old file in place and the yellow cells are copied over."""
import csv, datetime as D, json, os, sys, collections
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); os.chdir(R); sys.path[:0] = ["longplan", "scripts"]
from videos import V, S, PL
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter as L
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.formatting.rule import FormulaRule
from openpyxl.worksheet.properties import PageSetupProperties
OUT = "data/long_videos_30.xlsx"; J = lambda p: json.load(open(p, encoding="utf8")); T = lambda p: list(csv.DictReader(open(p, encoding="utf8"), delimiter="\t")); vn = D.timezone(D.timedelta(hours=7))
# films that are finished (longplan/seo/NN-*.json): the real title, length and tags
import glob
DONE = {int(j["number"]): j for j in map(J, glob.glob("longplan/seo/*.json"))}
for v in V:
    if v["n"] in DONE: j = DONE[v["n"]]; v.update(title=j["title"], alt=j["title_b"], mins=round(j["seconds"] / 60, 1), thumb=j["thumbnail_text"]); v.update(tags=", ".join(j["tags"])) if isinstance(v.get("tags"), str) else None
KW = {r["keyword"]: r for r in T("seo/keywords.tsv")}; CO = {r["videoId"]: r for r in T("seo/competitors_2027-01-01.tsv")}
CO["BLMhylkO2eo"] = dict(videoId="BLMhylkO2eo", channel="Tifo Football (kênh lớn)", subscribers="", views="266126", length="", published="2017-03-28", title="Tactics Explained: Zonal & Man Marking", breakout="")
FILM = {}; same = collections.Counter()
for y in J("films/youtube.json"): d = D.datetime.fromisoformat(y["public"]).astimezone(vn).date(); FILM[y["youtube"]] = (y["title"].split(" |")[0], d); same[d] += 1
for w in J("seo/worldcup.json"): d = D.date.fromisoformat(w["date"]); FILM[w["youtube"]] = (w["title"].split(" |")[0], d); same[d] += 1
for o in J("offside/films/youtube.json"): same[D.date.fromisoformat(o["public"][:10])] += 1
keep = {}
if os.path.exists(OUT):
    w = load_workbook(OUT)
    for n, cols in (("30 VIDEO", "U"), ("Theo dõi", "CEFGHJKL")):
        if n in w.sheetnames: keep.update({(n, f"{c}{r}"): w[n][f"{c}{r}"].value for c in cols for r in range(4, 40) if w[n][f"{c}{r}"].value is not None})
F = "Arial"; wb = Workbook(); wb.remove(wb.active); line = Border(bottom=Side(style="thin", color="E2E8E4")); INP = PatternFill("solid", fgColor="FFF9C4"); HP = PatternFill("solid", fgColor="14532D")
COL = dict(A="DBEAFE", B="DCFCE7", C="FEE2E2", D="EDE9FE", E="FFEDD5", F="FCE7F3"); num = lambda x: int(float(x)) if x not in (None, "") else None
def head(s, r, H, W):
    for c, h in enumerate(H, 1): x = s.cell(r, c, h); x.font = Font(name=F, bold=True, color="FFFFFF", size=10); x.fill = HP; x.alignment = Alignment(wrap_text=True, vertical="center"); s.column_dimensions[L(c)].width = W[c - 1]
    s.row_dimensions[r].height = 32
def put(s, r, c, v, **k):
    x = s.cell(r, c, v); x.font = Font(name=F, size=k.get("size", 10), bold=k.get("bold", False), color=k.get("color", "000000"), italic=k.get("italic", False), underline=k.get("u")); x.alignment = Alignment(wrap_text=k.get("wrap", False), vertical="top", horizontal=k.get("h")); x.border = line
    if k.get("fmt"): x.number_format = k["fmt"]
    if k.get("fill"): x.fill = PatternFill("solid", fgColor=k["fill"])
    return x
def link(s, r, c, url, text=None): x = put(s, r, c, text or url, color="0563C1", u="single"); x.hyperlink = url; return x
def sheet(n, title, note, tab="14532D"): s = wb.create_sheet(n); s.sheet_properties.tabColor = tab; put(s, 1, 1, title, bold=True, size=14).border = Border(); put(s, 2, 1, note, italic=True, size=9, color="475569").border = Border(); return s
SRC = "vidIQ, YouTube, 01/01/2027"; WD = ["Thứ 2", "Thứ 3", "Thứ 4", "Thứ 5", "Thứ 6", "Thứ 7", "CN"]; n0, n1 = 4, 3 + len(V); order = sorted(V, key=lambda v: v["n"])
# 1 overview
o = sheet("Tổng quan", "Stickman Goals: 30 video dài 8 đến 15 phút để kiếm giờ xem", "Lập ngày 02/01/2027. Ô nền vàng là ô để điền. Các ô khác tự tính.", "CA8A04"); o.column_dimensions["A"].width = 30; o.column_dimensions["B"].width = 96
rows = [("KẾT LUẬN", None), ("Làm gì", "Chuyển từ kể lại trọn một trận sang video giải thích 9 đến 13 phút, mỗi video trả lời một câu hỏi người xem đang tìm."), ("Vì sao", "Phim kể trọn trận của kênh mới được nhiều nhất 41 lượt (01/01/2027). Video dài từ 8 phút, dạng tổng hợp, đối đầu, giải thích của các kênh dưới 71.000 người đăng ký đạt 59.600 đến 526.300 lượt. Đây là những video thành công nhất được chọn ra, không phải mức trung bình."), ("Làm trước", "5 video thử, 12/01 đến 22/01/2027. Chấm sau 7 và 28 ngày ở sheet Theo dõi. Từ 2 video đạt trở lên thì làm tiếp loạt của nó."), ("Đích giờ xem", "8.000 giờ trong 365 ngày và 1.000 người đăng ký, áp dụng cho kênh xin mới từ 01/02/2027. Giờ xem Shorts không tính (sheet Điều kiện YPP)."),
        ("TIẾN ĐỘ", None), ("Tổng số video", f"=COUNTA('30 VIDEO'!C{n0}:C{n1})"), ("Đã công khai", f"=COUNTIF('30 VIDEO'!U{n0}:U{n1},\"Đã công khai\")"), ("Đang làm", f"=COUNTIF('30 VIDEO'!U{n0}:U{n1},\"Viết kịch bản\")+COUNTIF('30 VIDEO'!U{n0}:U{n1},\"Đang dựng\")+COUNTIF('30 VIDEO'!U{n0}:U{n1},\"Đã dựng\")+COUNTIF('30 VIDEO'!U{n0}:U{n1},\"Đã hẹn giờ\")"), ("Chưa làm", f"=COUNTIF('30 VIDEO'!U{n0}:U{n1},\"Chưa làm\")"), ("Tổng thời lượng (phút)", f"=SUM('30 VIDEO'!K{n0}:K{n1})"), ("Giờ xem đã có từ 30 video", "='Giờ xem'!B18"),
        ("CÁCH DÙNG", None), ("30 VIDEO", "Bảng chính: tiêu đề, từ khóa, ngày đăng. Chọn Trạng thái ở cột cuối."), ("Hook và dàn ý", "Câu mở đầu, 6 đoạn, chữ trên thumbnail, dữ kiện phải tra trước khi viết."), ("SEO", "Tiêu đề A và B để thử, mô tả, thẻ, hashtag, playlist, phim dẫn sang. Chép thẳng vào Studio."), ("Theo dõi", "Điền số liệu từ YouTube Studio, máy tự chấm ĐẠT hay CHƯA."), ("Giờ xem", "Cần bao nhiêu lượt xem để đủ giờ. Đổi ô vàng là tính lại."),
        ("ĐÃ SỬA SO VỚI BÁO CÁO", None), ("Lịch đăng", "Báo cáo đề nghị 02/02 đến 16/02, nhưng từ 23/01 đến 17/02 kênh đã có 2 đến 3 phim dài mỗi ngày. Đợt 2 dời sang 19/02, đúng lúc đủ 28 ngày số liệu của đợt thử."), ("Tiêu đề", "Viết lại cho bớt lặp chữ Explained và không lộ đội thắng, theo luật của kênh. Bản gần với báo cáo để ở cột Tiêu đề B."), ("Dữ kiện", "Số lần gặp nhau ở World Cup lấy từ bảng 1.068 trận: Anh và Argentina 6, Đức và Hà Lan 3, Brazil và Argentina 4. 1950 không có chung kết riêng."), ("CHƯA CHẮC", None), ("Video đối chứng", "Vài video nhiều lượt nhất chỉ dài 2 đến 4 phút, nên chứng minh có người quan tâm chủ đề, chưa chứng minh họ xem hết 12 phút. Video chiến thuật đối chứng là của kênh lớn, từ năm 2017. Vì vậy phải thử 5 video trước."), ("Số liệu từ khóa", "Là ước tính của công cụ. Ô ghi 'chưa có số liệu' nghĩa là chưa đo, không phải không ai tìm."), ("Rủi ro lớn nhất", "YouTube không cho kiếm tiền với video lặp khuôn, dễ thay cho nhau. 30 video này phải khác nhau về nội dung, nhịp và hình, không chỉ thay tên đội.")]
for r, (a, b) in enumerate(rows, 4):
    if b is None: put(o, r, 1, a, bold=True, color="FFFFFF").fill = HP; o.cell(r, 2).fill = HP; continue
    put(o, r, 1, a, bold=True, wrap=True); put(o, r, 2, b, wrap=True, h="left", fmt="0" if str(b).startswith("=") else None)
r = len(rows) + 6; head_row = r
for c, h in enumerate(["Loạt video", "Playlist nên tạo (chỉ tạo khi loạt có từ 2 video)", "Số video", "Tổng phút"], 1): x = put(o, r, c, h, bold=True, color="FFFFFF"); x.fill = HP
o.column_dimensions["C"].width = 11; o.column_dimensions["D"].width = 11
for i, (k, t) in enumerate(S.items(), 1): put(o, r + i, 1, f"{k}. {t}", fill=COL[k]); put(o, r + i, 2, PL[k] + " | Stickman Football"); put(o, r + i, 3, f"=COUNTIF('30 VIDEO'!B{n0}:B{n1},A{r + i})", fmt="0"); put(o, r + i, 4, f"=SUMIF('30 VIDEO'!B{n0}:B{n1},A{r + i},'30 VIDEO'!K{n0}:K{n1})", fmt="0")
# 2 main
m = sheet("30 VIDEO", "30 video dài, xếp theo ưu tiên", "Tìm/tháng và Cạnh tranh (0 đến 100, càng thấp càng dễ): " + SRC + ". Riêng video 2: Google Mỹ, 02/01/2027. Phim dài cùng ngày: số phim kênh đã hẹn sẵn hôm đó.")
head(m, 3, ["#", "Loạt", "Tiêu đề (tiếng Anh)", "Ký tự", "Từ khóa chính", "Tìm/ tháng", "Cạnh tranh", "Từ khóa phụ", "Tìm/ tháng", "Cạnh tranh", "Dài (phút)", "Video gần giống nhất đã chạy tốt", "Lượt xem", "Link", "Độ khó dựng", "Ưu tiên", "Ngày đăng đề nghị", "Thứ", "Giờ VN", "Phim dài cùng ngày", "Trạng thái"], [5, 24, 58, 7, 34, 11, 10, 27, 11, 10, 8, 62, 11, 30, 10, 11, 13, 8, 8, 10, 15])
for r, v in enumerate(order, n0):
    d = D.date.fromisoformat(v["day"]); a, b = KW.get(v["kw"]), KW.get(v["kw2"]); c = CO[v["like"][0]]; f = COL[v["s"]]
    put(m, r, 1, v["n"], bold=True, h="center"); put(m, r, 2, f"{v['s']}. {S[v['s']]}", fill=f); put(m, r, 3, v["title"], bold=True, wrap=True); put(m, r, 4, f"=LEN(C{r})", fmt="0", h="center"); put(m, r, 5, v["kw"], wrap=True)
    if v["n"] == 2: put(m, r, 6, 74000, fmt="#,##0"); put(m, r, 7, "Thấp", h="center")
    else: put(m, r, 6, num(a["monthly"]) if a else "chưa có số liệu", fmt="#,##0", color="000000" if a else "94A3B8", wrap=True); put(m, r, 7, num(a["competition"]) if a else None, fmt="0", h="center")
    put(m, r, 8, v["kw2"], wrap=True); put(m, r, 9, num(b["monthly"]), fmt="#,##0"); put(m, r, 10, num(b["competition"]), fmt="0", h="center"); put(m, r, 11, v["mins"], fmt="0.0", h="center")
    put(m, r, 12, f"{c['title']}\n{c['channel'].replace(' (short)', '')}" + (", " + f"{num(c['subscribers']):,}".replace(",", ".") + " người đăng ký" if c["subscribers"] else "") + f", dài {c['length'] or 'chưa rõ'}, đăng {c['published'][5:7]}/{c['published'][:4]}", wrap=True); put(m, r, 13, num(c["views"]), fmt="#,##0"); link(m, r, 14, "https://youtu.be/" + c["videoId"])
    put(m, r, 15, v["hard"], fill={"Dễ": "DCFCE7", "Vừa": "FEF9C3", "Khó": "FEE2E2"}[v["hard"]]); put(m, r, 16, v["prio"], bold=v["prio"].startswith("Thử")); put(m, r, 17, D.datetime(d.year, d.month, d.day), fmt="dd/mm/yyyy", h="center"); put(m, r, 18, WD[d.weekday()]); put(m, r, 19, "21:00"); put(m, r, 20, same[d], fmt="0", h="center")
    u = keep.get(("30 VIDEO", f"U{r}"), "Chưa làm"); u = "Đã dựng" if v["n"] in DONE and u in ("Chưa làm", "Viết kịch bản", "Đang dựng") else "Đang dựng" if u == "Chưa làm" else u; put(m, r, 21, u).fill = INP; m.row_dimensions[r].height = 42
dv = DataValidation(type="list", formula1='"Chưa làm,Viết kịch bản,Đang dựng,Đã dựng,Đã hẹn giờ,Đã công khai,Dừng"', allow_blank=False); m.add_data_validation(dv); dv.add(f"U{n0}:U{n1}"); m.freeze_panes = "D4"; m.auto_filter.ref = f"A3:U{n1}"
# 3 hook
h = sheet("Hook và dàn ý", "Câu mở đầu, dàn ý và dữ kiện phải tra", "Số từ lời đọc = số phút nhân ô vàng. 145 từ mỗi phút là giả định, đổi được."); put(h, 2, 9, "Từ mỗi phút", bold=True); put(h, 2, 10, 145, color="0000FF").fill = INP
head(h, 3, ["#", "Tiêu đề", "Chữ trên thumbnail", "Hook 10 giây đầu (tiếng Anh)", "Dàn ý 6 đoạn", "Dùng lại được gì", "Phải tra hoặc làm trước", "Loạt", "Dài (phút)", "Số từ lời đọc"], [5, 40, 18, 58, 56, 40, 46, 22, 11, 12])
for r, v in enumerate(order, n0):
    put(h, r, 1, v["n"], bold=True, h="center"); put(h, r, 2, f"='30 VIDEO'!C{r}", bold=True, wrap=True); put(h, r, 3, v["thumb"], bold=True, wrap=True); put(h, r, 4, v["hook"], wrap=True); put(h, r, 5, "\n".join(f"{i}. {x}" for i, x in enumerate(v["plan"], 1)), wrap=True); put(h, r, 6, v["reuse"], wrap=True); put(h, r, 7, v["check"], wrap=True, color="B91C1C" if "PHẢI" in v["check"] else "000000"); put(h, r, 8, f"{v['s']}. {S[v['s']]}", fill=COL[v["s"]], wrap=True); put(h, r, 9, f"='30 VIDEO'!K{r}", fmt="0"); put(h, r, 10, f"=I{r}*$J$2", fmt="#,##0"); h.row_dimensions[r].height = 92
h.freeze_panes = "C4"
# 4 SEO
q = sheet("SEO", "Bộ SEO chép thẳng vào YouTube Studio", "Dùng Tiêu đề A để đăng, Tiêu đề B để thử trong Studio. Video đã dựng có sẵn mốc chương thật.")
head(q, 3, ["#", "Tiêu đề A", "Tiêu đề B", "Mô tả", "Thẻ", "Số ký tự thẻ", "Hashtag", "Playlist", "Phim dẫn sang", "Link phim", "Phim công khai từ"], [5, 46, 46, 84, 60, 9, 40, 40, 46, 30, 13])
BASE = {"A": ["football rules", "soccer rules explained"], "B": ["world cup history", "every world cup final"], "C": ["football rivalry", "football history documentary"], "D": ["football tactics animation", "soccer tactics explained"], "E": ["football simulation", "what if football"], "F": ["european cup final", "football history documentary"]}; HT = dict(A="#football #footballrules #stickman", B="#football #worldcup #stickman", C="#football #footballhistory #stickman", D="#football #tactics #stickman", E="#football #whatif #stickman", F="#football #championsleague #stickman")
for r, v in enumerate(order, n0):
    t, d = FILM[v["film"]]; tags = list(dict.fromkeys([v["kw"], v["kw2"], *BASE[v["s"]], "football explained", "soccer history", "stickman football", "football animation"])); ht = "#football #womensworldcup #stickman" if v["n"] == 30 else HT[v["s"]]
    txt = v["desc"] + f"\n\nWatch next: {t}\nhttps://youtu.be/{v['film']}\n\nAn animated explainer, not match footage. " + ("The simulated parts are fiction and are marked on screen. " if v["s"] == "E" else "") + "The voice is AI-generated.\nUnofficial fan animation, not connected with any club, league or federation.\n\n" + ht
    if v["n"] in DONE: j = DONE[v["n"]]; txt, tags, ht = j["description"], j["tags"], " ".join(j["hashtags"])
    put(q, r, 1, v["n"], bold=True, h="center"); put(q, r, 2, f"='30 VIDEO'!C{r}", bold=True, wrap=True); put(q, r, 3, v["alt"], wrap=True); put(q, r, 4, txt, wrap=True); put(q, r, 5, ", ".join(tags), wrap=True); put(q, r, 6, f"=LEN(E{r})", fmt="0"); put(q, r, 7, ht, wrap=True); put(q, r, 8, PL[v["s"]] + " | Stickman Football", wrap=True); put(q, r, 9, t, wrap=True); link(q, r, 10, "https://youtu.be/" + v["film"]); put(q, r, 11, D.datetime(d.year, d.month, d.day), fmt="dd/mm/yyyy"); q.row_dimensions[r].height = min(400, max(150, 13 * (txt.count("\n") + len(txt) // 95 + 2)))
q.freeze_panes = "C4"
# 5 tracking
k = sheet("Theo dõi", "Chấm điểm sau khi đăng", "Điền ô vàng bằng số trong YouTube Studio. Ngưỡng là do mình tự đặt để quyết định làm tiếp, không phải chuẩn của YouTube. Dòng 4 là ví dụ, không tính vào tổng.", "CA8A04")
TH = ["#", "Tiêu đề", "Video ID", "Dài (phút)", "Lượt xem 7 ngày", "Còn xem ở giây 30", "Tỷ lệ xem trung bình", "CTR", "Kết quả 7 ngày", "Lượt xem 28 ngày", "Giờ xem 28 ngày", "Ghi chú", "Kết quả 28 ngày"]; head(k, 3, TH, [5, 52, 15, 9, 11, 12, 12, 9, 15, 12, 12, 34, 15])
for c, (a, b, f) in enumerate([("Lượt 7 ngày từ", 205, "#,##0"), ("Giây 30 từ", .65, "0%"), ("Xem TB từ", .35, "0%"), ("CTR từ", .04, "0.0%"), ("Lượt 28 ngày từ", 1000, "#,##0"), ("hoặc giờ xem từ", 60, "#,##0")]): put(k, 3 + c, 15, a, bold=True); put(k, 3 + c, 16, b, fmt=f, color="0000FF").fill = INP
put(k, 10, 15, "205 = 5 lần phim dài tốt nhất (41 lượt, 01/01/2027).", italic=True, size=9); put(k, 11, 15, "CTR 4% là giả định, thay bằng mức trung bình của kênh.", italic=True, size=9); k.column_dimensions["O"].width = 24; k.column_dimensions["P"].width = 10; k.column_dimensions["N"].width = 3
def verdict(r): return f'=IF(COUNT(E{r}:H{r})<4,"Chờ số liệu",IF((E{r}>=$P$3)+(F{r}>=$P$4)+(G{r}>=$P$5)+(H{r}>=$P$6)>=3,"ĐẠT","CHƯA ĐẠT"))', f'=IF(COUNT(J{r}:K{r})=0,"Chờ số liệu",IF((J{r}>=$P$7)+(K{r}>=$P$8)>=1,"ĐẠT","CHƯA ĐẠT"))'
for c, x in enumerate(["VD", "Ví dụ: một video thử", "abc123XYZ00", 11, 260, .68, .38, .045, None, 1150, 78, "Làm tiếp loạt này"], 1): put(k, 4, c, x, italic=True, color="64748B", fmt={5: "#,##0", 6: "0%", 7: "0%", 8: "0.0%", 10: "#,##0", 11: "#,##0"}.get(c))
a, b = verdict(4); put(k, 4, 9, a, italic=True); put(k, 4, 13, b, italic=True)
for i, v in enumerate(order):
    r = 5 + i; put(k, r, 1, v["n"], bold=True, h="center"); put(k, r, 2, f"='30 VIDEO'!C{n0 + i}", wrap=True); put(k, r, 4, f"='30 VIDEO'!K{n0 + i}", fmt="0")
    for c, f in ((3, None), (5, "#,##0"), (6, "0%"), (7, "0%"), (8, "0.0%"), (10, "#,##0"), (11, "#,##0.0"), (12, None)): put(k, r, c, keep.get(("Theo dõi", f"{L(c)}{r}")), fmt=f, color="0000FF").fill = INP
    a, b = verdict(r); put(k, r, 9, a, bold=True); put(k, r, 13, b, bold=True)
e = 4 + len(V)
for c in "IM": k.conditional_formatting.add(f"{c}4:{c}{e}", FormulaRule(formula=[f'{c}4="ĐẠT"'], fill=PatternFill("solid", bgColor="BBF7D0"))); k.conditional_formatting.add(f"{c}4:{c}{e}", FormulaRule(formula=[f'{c}4="CHƯA ĐẠT"'], fill=PatternFill("solid", bgColor="FECACA")))
r = e + 1; put(k, r, 2, "Tổng", bold=True); put(k, r, 5, f"=SUM(E5:E{e})", fmt="#,##0", bold=True); put(k, r, 10, f"=SUM(J5:J{e})", fmt="#,##0", bold=True); put(k, r, 11, f"=SUM(K5:K{e})", fmt="#,##0.0", bold=True); k.freeze_panes = "C4"
# 6 hours
g = sheet("Giờ xem", "Cần bao nhiêu lượt xem để đủ giờ", "Đây là phép tính, không phải dự báo. Đổi ô vàng là tính lại."); g.column_dimensions["A"].width = 46
for c in "BCDE": g.column_dimensions[c].width = 16
for r, a, b, f in ((4, "Số video", f"=COUNTA('30 VIDEO'!C{n0}:C{n1})", "0"), (5, "Dài trung bình (phút)", f"=AVERAGE('30 VIDEO'!K{n0}:K{n1})", "0.0"), (6, "Đích giờ xem", 8000, "#,##0")): put(g, r, 1, a, bold=True); x = put(g, r, 2, b, fmt=f, color="0000FF" if r == 6 else "000000"); x.fill = INP if r == 6 else PatternFill()
for c, t in enumerate(["Tỷ lệ xem trung bình", .3, .4, .5], 1): x = put(g, 8, c, t, bold=True, fmt="0%"); x.fill = INP if c > 1 else HP; x.font = Font(name=F, bold=True, size=10, color="0000FF" if c > 1 else "FFFFFF")
for r, a, f in ((9, "Phút xem mỗi lượt", "=$B$5*{c}8"), (10, "Giờ xem mỗi 1.000 lượt", "=1000*{c}9/60"), (11, "Tổng lượt cần", "=ROUNDUP($B$6*60/{c}9,0)"), (12, "Lượt cần mỗi video", "=ROUNDUP({c}11/$B$4,0)"), (13, "Lượt mỗi video cho mốc 3.000 giờ", "=ROUNDUP(3000*60/{c}9/$B$4,0)")):
    put(g, r, 1, a, bold=True)
    for c in "BCD": put(g, r, ord(c) - 64, f.format(c=c), fmt="0.0" if r < 11 else "#,##0")
put(g, 15, 1, "Tiến độ thật", bold=True, color="FFFFFF").fill = HP
for r, a, b, f in ((16, "Lượt xem 28 ngày của các video đã điền", f"='Theo dõi'!J{e + 1}", "#,##0"), (17, "Giờ xem kênh hiện có (xem tab Kiếm tiền)", None, "#,##0"), (18, "Giờ xem 28 ngày của 30 video", f"='Theo dõi'!K{e + 1}", "#,##0.0"), (19, "Còn thiếu tới đích", "=MAX(0,B6-MAX(B17,B18))", "#,##0"), (20, "Đã đạt", "=MAX(B17,B18)/B6", "0.0%")): put(g, r, 1, a, bold=True); x = put(g, r, 2, b, fmt=f, color="0000FF" if r == 17 else "000000"); x.fill = INP if r == 17 else PatternFill()
put(g, 22, 1, "Đọc thế nào: thường chỉ vài video trúng kéo phần lớn giờ xem, nên lượt mỗi video là mức trung bình, không phải mức video nào cũng phải đạt.", italic=True, wrap=True); g.row_dimensions[22].height = 44
# 7 keywords
w = sheet("Từ khóa", "Từ khóa dùng cho video dài", SRC + ". Nên dùng: cạnh tranh tới 45. Từ 60 trở lên chỉ làm từ khóa phụ."); head(w, 3, ["Từ khóa", "Tìm/ tháng", "Cạnh tranh", "Điểm tổng", "Nên dùng thế nào", "Dùng ở video số"], [52, 12, 11, 10, 30, 18])
no = ("highlight", "shorts", "fifa world cup", "stickman", "goal highlights"); rows = [x for x in KW.values() if num(x["monthly"]) and num(x["monthly"]) >= 15000 and not any(z in x["keyword"] and x["keyword"] not in ("stickman football",) for z in no)]
for r, x in enumerate(sorted(rows, key=lambda x: -num(x["monthly"])), 4): put(w, r, 1, x["keyword"]); put(w, r, 2, num(x["monthly"]), fmt="#,##0"); put(w, r, 3, num(x["competition"]), fmt="0"); put(w, r, 4, num(x["overall"]), fmt="0"); put(w, r, 5, f'=IF(C{r}<=45,"Từ khóa chính",IF(C{r}<60,"Chính hoặc phụ","Chỉ làm từ khóa phụ"))'); put(w, r, 6, ", ".join(str(v["n"]) for v in order if x["keyword"] in (v["kw"], v["kw2"])))
w.auto_filter.ref = f"A3:F{3 + len(rows)}"; w.freeze_panes = "B4"
# 8 competitors
z = sheet("Đối thủ", "Video của kênh khác đã chạy tốt", SRC + ". Gấp mấy lần: so với mức thường của chính kênh đó. Học cách đặt vấn đề, không chép tiêu đề hay kịch bản."); head(z, 3, ["Kênh", "Người đăng ký", "Video", "Lượt xem", "Gấp mấy lần", "Dài", "Ngày đăng", "Link", "Gợi ý cho video số"], [28, 12, 72, 12, 10, 9, 13, 32, 20])
for r, x in enumerate(sorted(CO.values(), key=lambda x: -num(x["views"])), 4): put(z, r, 1, x["channel"]); put(z, r, 2, num(x["subscribers"]), fmt="#,##0"); put(z, r, 3, x["title"], wrap=True); put(z, r, 4, num(x["views"]), fmt="#,##0"); put(z, r, 5, float(x["breakout"]) if x["breakout"] else None, fmt="0.0"); put(z, r, 6, x["length"] or "chưa rõ"); put(z, r, 7, x["published"]); link(z, r, 8, "https://youtu.be/" + x["videoId"]); put(z, r, 9, ", ".join(str(v["n"]) for v in order if x["videoId"] in v["like"]))
z.freeze_panes = "B4"
# 9 events
ev = sheet("Sự kiện 2027", "Ngày lớn để canh đăng", "Theo báo cáo nghiên cứu 02/01/2027. Xem lại nguồn trước khi chốt lịch."); head(ev, 3, ["Sự kiện", "Khi nào", "Ở đâu", "Video liên quan", "Nguồn"], [44, 30, 52, 16, 92])
for r, x in enumerate([("60 năm chung kết C1 1967 và 50 năm chung kết C1 1977", "25/05/2027", "Lisbon 1967, Rome 1977", "27, 28", "https://en.wikipedia.org/wiki/1967_European_Cup_final"), ("Chung kết Champions League", "05/06/2027", "Estadio Metropolitano, Madrid", "26, 29", "https://www.uefa.com/uefachampionsleague/news/029d-1eb2d5faf53c-d67c9fed04fa-1000--2027-uefa-champions-league-final-estadio-metropolitano-m/"), ("World Cup nữ", "24/06 đến 25/07/2027", "Brazil, 32 đội, khai mạc và chung kết ở Maracana", "30", "https://inside.fifa.com/tournament-organisation/media-releases/womens-world-cup-brazil-2027-match-schedule-confirmed"), ("Gold Cup", "17/06 đến 11/07/2027", "Mỹ và Canada", "", "https://www.concacaf.com/competitions/gold-cup/news/at-t-stadium-awarded-2027-concacaf-gold-cup-final"), ("AFCON", "19/06 đến 17/07/2027", "Kenya, Tanzania, Uganda", "", "https://www.cafonline.com/afcon/news/kenya-tanzania-and-uganda-to-each-host-an-opening-ceremony-at-the-historic-totalenergies-caf-afcon-pamoja-2027/"), ("Asian Cup: đã dời", "23/12/2027 đến 21/01/2028, chờ FIFA duyệt", "Ả Rập Xê Út", "", "https://en.tempo.co/read/2122913/afc-postpones-asian-cup-to-december-2027"), ("Copa America: không có trong 2027", "Giải tới là 2028", "Mỹ", "", "https://en.wikipedia.org/wiki/2028_Copa_Am%C3%A9rica")], 4):
    for c, t in enumerate(x[:4], 1): put(ev, r, c, t, wrap=True)
    link(ev, r, 5, x[4])
# 10 YPP
y = sheet("Điều kiện YPP", "Điều kiện kiếm tiền và những gì phải tránh", "Dòng ghi 'đã đọc': đã mở trang chính thức ngày 02/01/2027. Dòng ghi 'báo cáo': lấy từ báo cáo nghiên cứu, chưa mở lại trang gốc."); head(y, 3, ["Mục", "Nội dung", "Kiểm", "Nguồn"], [34, 104, 12, 66])
H1, H2, H3 = "https://support.google.com/youtube/answer/12843009?hl=en", "https://support.google.com/youtube/answer/1311392?hl=en", "https://support.google.com/youtube/answer/2467968?hl=en"
for r, x in enumerate([("Kiếm tiền đầy đủ, kênh xin từ 01/02/2027", "1.000 người đăng ký và 8.000 giờ xem hợp lệ trong 365 ngày, hoặc 20 triệu lượt xem Shorts trong 90 ngày", "đã đọc", H1), ("Mức thấp hơn (fan funding, mua sắm)", "500 người đăng ký và 3.000 giờ xem trong 1 năm, hoặc 3 triệu lượt xem Shorts trong 90 ngày", "đã đọc", H1), ("Giờ xem Shorts", "Không tính vào 8.000 giờ. Shorts chỉ giúp kéo người đăng ký và dẫn sang video dài", "đã đọc", H1), ("Mức cũ tới hết 31/01/2027", "1.000 người đăng ký và 4.000 giờ. Trang chính thức không nói đơn nộp trước 01/02 mà chưa duyệt thì xử lý ra sao", "báo cáo", "https://support.google.com/youtube/answer/72851?hl=en"), ("Không được kiếm tiền", "Video lặp lại, dễ thay cho nhau, ít giá trị; cùng nhân vật, cùng tình huống, cùng kết cục theo một khuôn; nội dung AI làm từ khuôn chung, nhìn như sản xuất hàng loạt", "đã đọc", H2), ("Được kiếm tiền", "Loạt video mà mỗi tập có câu chuyện, trọng tâm hoặc ý tưởng riêng; mở đầu và kết giống nhau vẫn được nếu phần chính khác; dùng AI như công cụ cho ý tưởng của mình", "đã đọc", H2), ("Giọng AI", "Trang chính sách không nhắc riêng tới giọng AI", "đã đọc", H2), ("Quảng cáo giữa video", "Dành cho video dài trên 8 phút. Nên để ít nhất 8 phút 30 giây", "báo cáo", H3), ("Việc nên làm", "Mỗi video có câu hỏi, dàn ý, nhịp và hình riêng. Xen kẽ các loạt khi đăng. Ghi simulation với video What If", "đề xuất", ""), ("Tránh", "Câu nói của người thật không có nguồn; chữ highlights, full match, live; dự đoán kết quả; logo, huy hiệu, cúp giống bản thật; tiêu đề lộ đội thắng", "đề xuất", "")], 4):
    put(y, r, 1, x[0], bold=True, wrap=True); put(y, r, 2, x[1], wrap=True); put(y, r, 3, x[2], fill={"đã đọc": "DCFCE7", "báo cáo": "FEF9C3", "đề xuất": "E2E8F0"}[x[2]])
    if x[3]: link(y, r, 4, x[3])
for s in wb: s.sheet_view.showGridLines = False; s.sheet_view.zoomScale = 90; s.page_setup.orientation = "landscape"; s.page_setup.paperSize = 8; s.page_setup.fitToWidth = 1; s.page_setup.fitToHeight = 0; s.sheet_properties.pageSetUpPr = PageSetupProperties(fitToPage=True)
wb.save(OUT); print(OUT, [s.title for s in wb], "kept", len(keep))
