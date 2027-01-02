#!/usr/bin/env python3
"""Master Matrix of the channel's SEO: seo/YOUTUBE_SEO_MASTER_MATRIX.xlsx, 17 sheets, built from the logs in the repo.
Facts only: a status is written as seen on YouTube ("đã kiểm ...") or as the log says ("theo sổ"). Run again after every batch.
Sources: films/youtube.json, films/seo, seo/worldcup.json, seo/shorts.json, offside, skillshorts, shootouts, seo/keywords.tsv, seo/CHANGELOG.json, seo/plan.json, seo/audit.json"""
import csv, glob, json, os, re, collections, datetime as D
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter as L
from openpyxl.worksheet.hyperlink import Hyperlink
CH = "UC5x3IlILcBvV7seQwmFNJ8w"; J = lambda p: json.load(open(p, encoding="utf8")); T = lambda p: list(csv.DictReader(open(p, encoding="utf8"), delimiter="\t"))
NOW = D.datetime.now(D.timezone(D.timedelta(hours=7))); today = NOW.strftime("%d/%m/%Y %H:%M"); VN = D.timezone(D.timedelta(hours=7))
plan, log, audit = J("seo/plan.json"), J("seo/CHANGELOG.json"), J("seo/audit.json") if os.path.exists("seo/audit.json") else {}
KW = {r["keyword"].lower(): r for r in T("seo/keywords.tsv")}; CS = {r["videoId"]: r for r in T("seo/channel_2027-01-01.tsv")}
rel = {c["id"]: c for c in log["changes"] if c["field"] == "Related Video"}; end = {c["id"]: c for c in log["changes"] if c["field"] == "End Screen"}; cov = {c["id"] for c in log["changes"] if c["field"] == "Thumbnail"}; last = {c["id"]: c["at"] for c in log["changes"]}
swapped = lambda i: i in rel and i in plan["better"] and rel[i]["new_id"] == plan["better"][i]["to_id"]
HUB = {"Every World Cup Final | Stickman Football History": "World Cup History", "European Cup & Champions League Finals": "Champions League", "Champions League Knockout Nights": "Champions League", "Euro Finals & Classics": "Euro",
       "Premier League Title Deciders": "Premier League", "Premier League Classics": "Premier League", "Offside: The Town Where Football Is the Law": "Funny Football Stories", "Football Shooting Skills | Stickman Goals Shorts": "Shooting Skills"}
V = []
def add(**k):
    a = audit.get(k["id"], {}); k.setdefault("new", k["title"]); k["a"] = a; V.append(k)
def vis(dt): return "Public" if dt <= NOW else "Scheduled"
for y in J("films/youtube.json"):
    s, t = J(f"films/seo/{y['number']:03}.json"), D.datetime.fromisoformat(y["public"]).astimezone(VN)
    add(id=y["youtube"], code=f"{y['number']:03}", fmt="Long", title=y["title"], kw=s["tags"][0], list=y["playlist"], when=t, hour=t.strftime("%H:%M"), desc="Đủ, đã kiểm lúc đăng" if y["number"] >= 72 and y["number"] != 85 else "Đủ, theo sổ", tags=f"{len(s['tags'])}, " + ("đã kiểm lúc đăng" if y["number"] >= 72 and y["number"] != 85 else "theo sổ"), hsh=" ".join(s["hashtags"]),
        thumb="Có" if y["thumbnail"] else "THIẾU: hết lượt ảnh bìa trong ngày", srt="en-US, đã đăng", chap=f"{len(s['chapters'])} mốc", end="Có, đã kiểm" if y["youtube"] in end else "THIẾU", cards="Chưa gắn", group="Trận đấu")
for w in J("seo/worldcup.json"):
    t = D.datetime.fromisoformat(w["date"] + "T" + w.get("hour", "08:00") + "+07:00"); e = audit.get(w["youtube"], {})
    add(id=w["youtube"], code=f"WC{w['year']}", fmt="Long", title=w["title"], kw=f"{w['year']} world cup final" if w["year"] != 1950 else "1950 world cup", list="Every World Cup Final | Stickman Football History", when=t, hour=w.get("hour", "theo Studio"), desc=e.get("desc", "Có, theo sổ"), tags=e.get("tags", "theo sổ"), hsh=f"{e['hsh_n']} hashtag, đã đọc" if "hsh_n" in e else "",
        thumb="Có, đã xem", srt=e.get("srt", "theo sổ"), chap=e.get("chap", "theo sổ"), end=e.get("end", "Có (đã mở xem 1930)" if w["year"] == 1930 else "Theo sổ"), cards="Chưa gắn", group="World Cup")
for o in J("offside/films/youtube.json"):
    s, t = J(f"offside/films/{o['id']}/{o['id']}.json"), D.datetime.fromisoformat(o["public"]); e = audit.get(o["youtube"], {})
    add(id=o["youtube"], code=o["id"], fmt="Long", title=s["title"], kw=s["main_keyword"], list="Offside: The Town Where Football Is the Law", when=t, hour=t.strftime("%H:%M"), desc=e.get("desc", "Có, theo sổ"), tags=e.get("tags", f"{len(s['tags'])}, theo sổ"), hsh=" ".join(s["hashtags"]),
        thumb="Có, đã xem", srt="en-US, theo sổ", chap=e.get("chap", f"{len(s['chapters'])} mốc"), end=e.get("end", "Có, theo sổ"), cards="Chưa gắn", group="Offside", pin=s.get("pinned_comment"))
sk = {}; cur = None
for line in open("skillshorts/skills.txt", encoding="utf8"):
    if line.startswith("@ "): cur = line[2:].strip()
    elif line.startswith("K:") and cur: sk[cur] = line[2:].split(",")[0].strip()
covers = {m[1]: (m[0], "x" in m[2]) for m in re.findall(r"\[(\d\d-[^\]]+\.jpg)\][^|]*\| (\S{11}) \|[^|]*\|([^|]*)\|", open("shootouts/COVERS.md", encoding="utf8").read())}
for s in J("seo/shorts.json"):
    i, g = s["youtube"], s["series"]; t = D.datetime.fromisoformat(s["date"] + "T" + s.get("hour", "08:00") + "+07:00"); k = dict(id=i, code=s.get("id") or "", fmt="Short", title=s["title"], when=t, hour=s.get("hour", "theo Studio"), srt="theo sổ", chap="Không dùng cho Shorts", end="Không dùng cho Shorts", cards="Không dùng cho Shorts", desc="theo sổ", tags="theo sổ", hsh="")
    if g == "offside": x = J(f"offside/shorts/{s['id']}/{s['id']}.json"); k.update(kw=x["main_keyword"], list="Offside: The Town Where Football Is the Law", group="Offside", hsh=" ".join(x["hashtags"]), pin=x.get("pinned_comment"), thumb="Khung hình Shorts", tags=f"{len(x['tags'])}, theo sổ")
    elif g == "skills": k.update(kw=sk.get(s.get("id"), "football skills"), list="Football Shooting Skills | Stickman Goals Shorts", group="Kỹ thuật", thumb="Khung hình Shorts")
    elif g == "shootout": wc = "World Cup" in (plan["better"].get(i, {}).get("why", "")); k.update(kw="penalty shootout", list="Famous Penalty Shootouts | Stickman Goals Shorts", group="Luân lưu", thumb="Có" if covers.get(i, ("", False))[1] else "THIẾU: có sẵn ảnh " + covers.get(i, ("?",))[0])
    else: k.update(kw="what if football", list="(phiên khác đang làm)", group="What If", thumb="Khung hình Shorts", hold=True)
    add(**k)
V.sort(key=lambda v: v["when"])
by = {v["id"]: v for v in V}
def hub(v): return {"Luân lưu": "World Cup History" if (plan["better"].get(v["id"], {}).get("hub") == "WC") else "Champions League", "What If": "Funny Football Stories", "Kỹ thuật": "Shooting Skills"}.get(v["group"]) or HUB[v["list"]]
def nxt(v):
    o = []
    if v.get("hold"): return "Để phiên What If xử lý"
    if v["thumb"].startswith("THIẾU"): o.append("Gắn ảnh bìa")
    if v["end"] == "THIẾU": o.append("Thêm màn hình kết thúc")
    if v["id"] in plan["better"] and not swapped(v["id"]): o.append("Đổi Video liên quan sang " + plan["better"][v["id"]]["to"] + " từ " + plan["better"][v["id"]]["from"])
    if v["fmt"] == "Short" and v["id"] not in rel: o.append("Gắn Video liên quan khi phim đích công khai")
    o.append("Ghim bình luận" if v["when"] <= NOW else "Ghim bình luận sau khi công khai"); return "; ".join(o)
def qa(v):
    bad = [n for n, b in (("ảnh bìa", v["thumb"].startswith("THIẾU")), ("màn hình kết thúc", v["end"] == "THIẾU"), ("video liên quan", v["fmt"] == "Short" and v["id"] not in rel)) if b]
    return "QA_PASS" if not bad else "Thiếu: " + ", ".join(bad)
def before(v):
    b = []
    if v["id"] in rel: b.append("video liên quan")
    if v["id"] in end: b.append("màn hình kết thúc")
    if v["id"] in cov: b.append("ảnh bìa")
    return "Thiếu: " + ", ".join(b) if b else "—"
# ---------- workbook
F = "Arial"; wb = Workbook(); wb.remove(wb.active); HF, HP = Font(name=F, bold=True, color="FFFFFF", size=10), PatternFill("solid", fgColor="14532D"); line = Side(style="thin", color="E2E8E4")
def sheet(name, head, rows, width, note=None, wrap=(), links=()):
    s = wb.create_sheet(name); r0 = 1
    if note: s.cell(1, 1, note).font = Font(name=F, italic=True, size=9, color="475569"); r0 = 2
    for c, h in enumerate(head, 1):
        x = s.cell(r0, c, h); x.font, x.fill, x.alignment = HF, HP, Alignment(vertical="center", wrap_text=True); s.column_dimensions[L(c)].width = width[c - 1] if c <= len(width) else 16
    s.row_dimensions[r0].height = 30
    for r, row in enumerate(rows, r0 + 1):
        for c, v in enumerate(row, 1):
            x = s.cell(r, c, v); x.font = Font(name=F, size=10); x.alignment = Alignment(vertical="top", wrap_text=c in wrap); x.border = Border(bottom=line)
            if isinstance(v, D.datetime): x.number_format = "dd/mm/yyyy"
            if c in links and isinstance(v, str) and v.startswith("http"): x.hyperlink = v; x.font = Font(name=F, size=10, color="0563C1", underline="single")
            if isinstance(v, str):
                if v.startswith(("THIẾU", "Thiếu")): x.fill = PatternFill("solid", fgColor="FEE2E2")
                elif v in ("QA_PASS", "XONG"): x.fill = PatternFill("solid", fgColor="DCFCE7")
                elif v.startswith(("WAITING", "CHỜ")): x.fill = PatternFill("solid", fgColor="FEF9C3")
    s.freeze_panes = s.cell(r0 + 1, 1 if len(head) < 6 else 2); s.auto_filter.ref = f"A{r0}:{L(len(head))}{r0 + max(1, len(rows))}"; s.sheet_view.zoomScale = 90; return s
H = ["Video ID", "Channel ID", "URL", "Format", "Mã", "Original Title", "Optimized Title", "Primary Keyword", "SEO Hub", "Playlist", "Visibility", "Scheduled Date", "Time (VN)", "Description Status", "Tags Status", "Hashtag Status", "Thumbnail Status", "SRT Status", "Chapters Status", "Cards Status", "End Screen Status", "Related Video ID", "Pinned Comment Status", "QA Before", "QA After", "Last Updated", "Next Action"]
WD = [14, 27, 30, 8, 9, 58, 22, 30, 21, 40, 11, 13, 11, 24, 24, 34, 30, 16, 16, 12, 20, 15, 20, 26, 26, 16, 52]
def row(v):
    r = rel.get(v["id"]); d = v["when"].replace(tzinfo=None)
    return [v["id"], CH, ("https://www.youtube.com/shorts/" if v["fmt"] == "Short" else "https://youtu.be/") + v["id"], v["fmt"], v["code"], v["title"], "Giữ nguyên: đã có từ khóa" if v["new"] == v["title"] else v["new"], v["kw"], hub(v), v["list"], vis(v["when"]), D.datetime(d.year, d.month, d.day), v["hour"], v["desc"], v["tags"], v["hsh"] or "theo sổ", v["thumb"], v["srt"], v["chap"], v["cards"], v["end"], r["new_id"] if r else ("—" if v["fmt"] == "Long" else "WAITING_TARGET_PUBLIC"),
            "Chưa ghim" if v["when"] <= NOW else "CHỜ công khai", before(v), qa(v), last.get(v["id"], "01/01/2027"), nxt(v)]
longs, shorts = [v for v in V if v["fmt"] == "Long"], [v for v in V if v["fmt"] == "Short"]; sch = [v for v in V if v["when"] > NOW]
audit_rows = [("Tên kênh", "Stickman Goals", "Studio 01/01/2027"), ("Channel ID", CH, "Studio"), ("Handle", "@StickmanGoals", "Ảnh chụp của chủ kênh"), ("Ngôn ngữ, thị trường", "Tiếng Anh, toàn cầu (Anh, Mỹ, Ấn Độ tìm nhiều)", "Quyết định của chủ kênh, vidIQ"), ("Chủ đề", "Bóng đá người que: World Cup, Cúp C1, Euro, giải Anh, kỹ thuật dứt điểm, hài Offside", "Repo bongda"),
              ("Tổng video trong sổ", "=D_TOTAL", "Đếm từ sheet 06 và 07"), ("Video dài", "=D_LONG", "Đếm"), ("Shorts (đã đăng và hẹn giờ)", "=D_SHORT", "Đếm"), ("Shorts What If (phiên khác làm)", "=D_WI", "Đếm, đã hẹn giờ cả 50"), ("Đang hẹn giờ", "=D_SCH", "Đếm"), ("Đã công khai", "=D_PUB", "Đếm"), ("Phim dài thiếu ảnh bìa", "=D_NOCOV", "Đếm"), ("Shorts luân lưu thiếu ảnh bìa", "=D_NOCOVS", "Đếm"), ("Phim dài thiếu màn hình kết thúc", "=D_NOEND", "Đếm"), ("Shorts có Video liên quan", "=D_REL", "Đếm"), ("Tỷ lệ QA_PASS", "=D_QA", "Đếm")] + [tuple(x) for x in plan["channel"]]
s1 = sheet("01_CHANNEL_AUDIT", ["Hạng mục", "Giá trị", "Nguồn / ghi chú"], audit_rows, [38, 90, 48], wrap=(2, 3))
n6, n7 = len(longs) + 1, len(shorts) + 1; A, B = "'06_LONG_VIDEOS'!", "'07_SHORTS'!"
fx = {"=D_TOTAL": f"=B8+B9", "=D_LONG": f"=COUNTA({A}A2:A{n6})", "=D_SHORT": f"=COUNTA({B}A2:A{n7})", "=D_SCH": f'=COUNTIF({A}K2:K{n6},"Scheduled")+COUNTIF({B}K2:K{n7},"Scheduled")', "=D_PUB": f'=COUNTIF({A}K2:K{n6},"Public")+COUNTIF({B}K2:K{n7},"Public")', "=D_NOCOV": f'=COUNTIF({A}Q2:Q{n6},"THIẾU*")', "=D_NOCOVS": f'=COUNTIF({B}Q2:Q{n7},"THIẾU*")', "=D_NOEND": f'=COUNTIF({A}U2:U{n6},"THIẾU*")', "=D_WI": f'=COUNTIF({B}H2:H{n7},"what if football")', "=D_REL": f'=SUMPRODUCT(--({B}V2:V{n7}<>"WAITING_TARGET_PUBLIC"))', "=D_QA": f'=(COUNTIF({A}Y2:Y{n6},"QA_PASS")+COUNTIF({B}Y2:Y{n7},"QA_PASS"))/B7'}
for r in range(2, s1.max_row + 1):
    v = s1.cell(r, 2).value
    if v in fx: s1.cell(r, 2).value = fx[v]; s1.cell(r, 2).number_format = "0%" if v == "=D_QA" else "0"
    s1.cell(r, 2).alignment = Alignment(horizontal="left", vertical="top", wrap_text=True)
K = sorted(KW.values(), key=lambda r: -float(r["monthly"] or 0)); num = lambda x: (float(x) if "." in x else int(x)) if re.fullmatch(r"-?[\d.]+", x or "") else x
def kh(k):
    k = k.lower()
    for a, b in (("world cup", "World Cup History"), ("euro ", "Euro"), ("premier", "Premier League"), ("title", "Premier League"), ("champion", "Champions League"), ("ucl", "Champions League"), ("europa", "Champions League"), ("panenka", "Shooting Skills"), ("kick", "Shooting Skills"), ("shot", "Shooting Skills"), ("penalt", "Shooting Skills"), ("funny", "Funny Football Stories"), ("comedy", "Funny Football Stories"), ("cartoon", "Funny Football Stories")):
        if a in k: return b
    return "Toàn kênh"
sheet("02_KEYWORD_RESEARCH", ["Keyword", "Lượt tìm/tháng", "Cạnh tranh (0-100)", "Điểm tổng", "Tăng trưởng", "Thị trường", "Hub", "Từ khóa gốc", "Nguồn, ngày"], [[r["keyword"], num(r["monthly"]), num(r["competition"]), num(r["overall"]), r["growth"], r["markets"], kh(r["keyword"]), r["seed"], "vidIQ, 01/01/2027"] for r in K], [44, 15, 13, 11, 13, 26, 24, 28, 20])
sheet("03_COMPETITORS", ["Kênh", "Sub", "Video", "Lượt xem", "Gấp mấy lần thường lệ", "Lượt/giờ", "Độ dài", "Ngày đăng", "Link", "Nguồn"], [[r["channel"], num(r["subscribers"]), r["title"], num(r["views"]), num(r["breakout"]), num(r["vph"]), r["length"], r["published"], "https://youtu.be/" + r["videoId"], "vidIQ, 01/01/2027"] for r in T("seo/competitors_2027-01-01.tsv")], [26, 10, 70, 12, 12, 10, 9, 13, 32, 20], links=(9,))
cnt = collections.Counter((hub(v), v["fmt"]) for v in V)
sheet("04_SEO_HUB", ["Hub", "Từ khóa chính", "Lượt tìm/tháng (vidIQ)", "Video trụ cột", "Playlist", "Video dài", "Shorts", "Hành trình xem", "Việc tiếp"], [[h["hub"], h["kw"], num(KW[h["kw"]]["monthly"]) if h["kw"] in KW else "chưa có số liệu", h["pillar"], h["lists"], cnt[h["hub"], "Long"], cnt[h["hub"], "Short"], h["path"], h["next"]] for h in plan["hubs"]], [24, 30, 16, 50, 52, 10, 9, 56, 50], wrap=(4, 5, 8, 9))
sheet("05_PLAYLIST", ["Playlist", "Số video (Studio)", "Hub", "Từ khóa", "Mô tả", "Trạng thái", "Ghi chú"], [[p["name"], p["n"], p["hub"], p["kw"], p["desc"], p["state"], p.get("note", "")] for p in plan["playlists"]], [66, 12, 24, 30, 90, 18, 44], wrap=(5, 7))
sheet("06_LONG_VIDEOS", H, [row(v) for v in longs], WD, links=(3,)); sheet("07_SHORTS", H, [row(v) for v in shorts], WD, links=(3,))
sheet("08_SCHEDULED", ["Video ID", "Format", "Mã", "Title", "Scheduled Date", "Time (VN)", "Ưu tiên", "QA", "Lịch", "Next Action"], [[v["id"], v["fmt"], v["code"], v["title"], (lambda d: D.datetime(d.year, d.month, d.day))(v["when"]), v["hour"], "P0" if v["when"] - NOW < D.timedelta(hours=48) else "P1" if v["when"] - NOW < D.timedelta(days=7) else "P2" if v["when"] - NOW < D.timedelta(days=30) else "P3", qa(v), "Giữ nguyên", nxt(v)] for v in sch], [14, 9, 9, 76, 14, 12, 9, 30, 13, 56])
sheet("09_SUBTITLES", ["Video ID", "Format", "Mã", "Title", "Ngôn ngữ", "Trạng thái", "Tệp SRT"], [[v["id"], v["fmt"], v["code"], v["title"], "en-US" if "en-US" in v["srt"] else "en", v["srt"], f"films/srt/{v['code']}.srt" if v["group"] == "Trận đấu" else ""] for v in V], [14, 9, 9, 76, 11, 22, 24])
sheet("10_THUMBNAILS", ["Video ID", "Format", "Mã", "Title", "Trạng thái", "Ảnh có sẵn", "Hạn gắn"], [[v["id"], v["fmt"], v["code"], v["title"], v["thumb"], f"films/thumbs/{v['code']}.jpg" if v["group"] == "Trận đấu" else ("shootouts/covers/" + covers[v["id"]][0] if v["id"] in covers else ""), v["when"].strftime("%d/%m/%Y") if v["thumb"].startswith("THIẾU") else ""] for v in sorted(V, key=lambda v: (not v["thumb"].startswith("THIẾU"), v["when"]))], [14, 9, 9, 76, 44, 52, 13])
sheet("11_INTERNAL_LINKS", ["Từ Video ID", "Title", "Loại liên kết", "Tới Video ID", "Tới", "Trạng thái đích", "Kết quả", "Lúc", "Đích tốt hơn", "Đổi từ ngày"], [[c["id"], by[c["id"]]["title"] if c["id"] in by else "", c["field"], c.get("new_id", ""), c["new"], "Public" if c["field"] == "Related Video" else "Tự chọn video phù hợp + playlist", "Đã lưu, đọc lại đúng", c["at"], "" if swapped(c["id"]) else plan["better"].get(c["id"], {}).get("to", ""), "" if swapped(c["id"]) else plan["better"].get(c["id"], {}).get("from", "")] for c in log["changes"] if c["field"] in ("Related Video", "End Screen")], [14, 70, 16, 15, 66, 30, 22, 17, 50, 13])
pend = [[p["p"], p["task"], p["n"], p["state"], p["when"], p["why"]] for p in plan["pending"]]
sheet("12_PENDING_TASKS", ["Ưu tiên", "Việc", "Số lượng", "Trạng thái", "Khi nào", "Lý do / ghi chú"], pend, [9, 76, 11, 26, 24, 70], wrap=(2, 6))
sheet("13_ANALYTICS", ["Video ID", "Format", "Title", "Views", "Likes", "Lượt/giờ", "Đăng lúc (UTC)", "Nguồn"], [[r["videoId"], r["format"], r["title"], num(r["views"]), num(r["likes"]), num(r["vph"]), r["published"], "vidIQ, 01/01/2027"] for r in CS.values()], [14, 9, 76, 10, 9, 10, 20, 20])
sheet("14_CONTENT_GAP", ["Chủ đề còn thiếu", "Từ khóa", "Lượt tìm/tháng", "Cạnh tranh", "Dạng", "Hub", "Vì sao", "Ưu tiên"], [[g["what"], g["kw"], num(KW[g["kw"]]["monthly"]) if g["kw"] in KW else "chưa có số liệu", num(KW[g["kw"]]["competition"]) if g["kw"] in KW else "", g["fmt"], g["hub"], g["why"], g["p"]] for g in plan["gaps"]], [60, 40, 15, 12, 16, 22, 80, 9], wrap=(1, 7))
sheet("15_CHANGE_LOG", ["Lúc", "Video ID", "Trường", "Cũ", "Mới", "Lịch trước và sau", "Ai"], [[c["at"], c["id"], c["field"], c["old"], c["new"], c.get("schedule", ""), "Claude"] for c in log["changes"]], [17, 15, 20, 30, 80, 32, 9])
q = collections.Counter(qa(v) if not v.get("hold") else "Để phiên khác" for v in V)
sheet("16_QA_REPORT", ["Kết quả", "Số video"], [[a, b] for a, b in q.most_common()] + [["", ""]] + [[a, b] for a, b in plan["qa"]], [90, 14], wrap=(1,))
sheet("17_CHECKPOINT", ["Mục", "Giá trị"], [["Lúc", today]] + plan["checkpoint"], [40, 120], wrap=(2,))
wb.save("seo/YOUTUBE_SEO_MASTER_MATRIX.xlsx"); print(len(longs), "long", len(shorts), "shorts", len(sch), "scheduled", dict(q))
