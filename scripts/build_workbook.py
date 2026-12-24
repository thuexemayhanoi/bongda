"""Build data/world_cup_finals.xlsx:  python3 scripts/build_workbook.py <folder with results.csv>  (then recalculate)"""
import csv, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, HERE)
import finals_research as R, match_extra as X
from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter as L
J = lambda p: json.load(open(f"{ROOT}/{p}", encoding="utf8"))
F = J("data/finals.json"); LU = {int(k): v for k, v in J("data/lineups.json").items()}; SC = {m["year"]: J(f"matches/{m['year']}/script.json") for m in F}
A = "Arial"; HEAD = PatternFill("solid", fgColor="14532D"); BAND = PatternFill("solid", fgColor="F1F6F2"); thin = Side(style="thin", color="D5DDD7")
wb = Workbook()
def sheet(name, heads, rows, widths, note=None, wrap=()):
    ws = wb.create_sheet(name); r0 = 1
    if note: ws["A1"] = note; ws["A1"].font = Font(name=A, size=10, italic=True, color="555555"); r0 = 3
    for c, h in enumerate(heads, 1):
        x = ws.cell(r0, c, h); x.font = Font(name=A, size=10, bold=True, color="FFFFFF"); x.fill = HEAD; x.alignment = Alignment(wrap_text=True, vertical="center"); ws.column_dimensions[L(c)].width = widths[c - 1]
    ws.row_dimensions[r0].height = 32
    for i, row in enumerate(rows, r0 + 1):
        for c, v in enumerate(row, 1):
            x = ws.cell(i, c, v); x.font = Font(name=A, size=10); x.alignment = Alignment(vertical="top", wrap_text=heads[c - 1] in wrap); x.border = Border(bottom=thin)
            if i % 2: x.fill = BAND
    ws.freeze_panes = ws.cell(r0 + 1, 3 if len(heads) > 4 else 1); ws.auto_filter.ref = f"A{r0}:{L(len(heads))}{r0 + len(rows)}"
    return ws, r0 + 1, r0 + len(rows)
wb.remove(wb.active); ov = wb.create_sheet("Overview")

rows = []
for i, m in enumerate(F):
    y = m["year"]; b = R.BASIC[y]; pens = "-".join(map(str, m["penalties"])) if m.get("penalties") else None; lu = LU[y]
    rows.append([str(y), m["date"], b[0].replace("?", " (unverified)"), m["venue"], m["city"], "West Germany" if y == 1974 else m["country"], b[1], b[2], b[3], m["winner"], m["runner_up"], *m["score"], b[4], b[5], "Yes" if m["extra_time"] else "No", pens, lu[0]["coach"], lu[1]["coach"], b[6], b[7]])
ws, a, z = sheet("Finals", ["Year", "Date", "Kick-off (local)", "Stadium", "City", "Host country", "Attendance", "Referee", "Conditions", "Winner", "Runner-up", "Winner goals", "Runner-up goals", "Half-time (winner first)", "After 90 (winner first)", "Extra time", "Shoot-out", "Winning coach", "Other coach", "Story", "Caution"], rows,
    [7, 12, 18, 30, 18, 18, 12, 30, 30, 16, 16, 9, 10, 12, 12, 9, 10, 24, 28, 50, 50], "Results are listed here for the editors. Titles, thumbnails and openings must not show them.", ("Conditions", "Story", "Caution"))
for r in range(a, z + 1): ws.cell(r, 7).number_format = "#,##0"
fin = (a, z)

rows = [[str(y), d["title"], None, d["thumbnail_text"], "Yes" if next(m for m in F if m["year"] == y)["extra_time"] else "No", d["length_s"] / 86400, len(d["lines"]), sum(len(l["text"].split()) for l in d["lines"]), sum(l["basis"] == "simulated" for l in d["lines"]), None, f"matches/{y}/script.md"] for y, d in SC.items()]
ws, a, z = sheet("Titles and scripts", ["Year", "Video title (no result given away)", "Title length", "Thumbnail text", "Extra time", "Script length", "Lines", "Words", "Simulated lines", "Simulated share", "File in the repo"], rows, [7, 72, 9, 24, 9, 10, 8, 8, 11, 11, 28])
for r in range(a, z + 1):
    ws.cell(r, 3, f"=LEN(B{r})"); ws.cell(r, 10, f"=I{r}/G{r}"); ws.cell(r, 10).number_format = "0%"; ws.cell(r, 6).number_format = "[mm]:ss"
    for c in (3, 10): ws.cell(r, c).font = Font(name=A, size=10)
tit = (a, z)

rows = []
for m in F:
    y = m["year"]; ev = [e for e in SC[y]["events"] if e["type"] == "goal"]; ev.sort(key=lambda e: e["clock_t"])
    for g, e, t in zip(m["goals"], ev, X.TECH[y]):
        rows.append([str(y), g["minute"], int(e["minute"].partition("+")[2] or 0), g["team"], g["player"], e["number"], g.get("assist"), "Own goal" if g.get("own_goal") else "Penalty" if g.get("penalty") else "Open play or set piece", t[0], e["how"], t[1], None, e["t"] / 86400])
ws, a, z = sheet("Goals", ["Year", "Minute", "Added", "Team", "Scorer", "Shirt no.", "Assist (dataset)", "Kind", "Technique", "How it was scored", "Replay line in the script", "Match clock in video (s from kick-off)", "Time in the video"], rows,
    [7, 8, 7, 16, 26, 8, 20, 20, 34, 60, 60, 14, 11], "Video clock: one match minute = 10 seconds. The time in the video includes the opening and the breaks.", ("How it was scored", "Replay line in the script", "Technique"))
for r in range(a, z + 1): ws.cell(r, 12, f"=(B{r}+C{r})*10").font = Font(name=A, size=10); ws.cell(r, 13).number_format = "[mm]:ss"
gol = (a, z)

rows = [[str(y), mi, LU_name, p, X_num, "Yellow" if col == "yellow" else "Red" if col == "red" else "Second yellow, red" if "second" in col else "Caution (no cards yet)", why if why not in (None, "story") else None]
        for y in X.CARDS for mi, c, p, col, why in X.CARDS[y] for t in LU[y] if t["code"] == c for LU_name in [t["team"]] for X_num in [next((q["number"] for q in t["starters"] + t["subs"] if q["name"] == p), None)]]
rows.append(["2022", "shoot-out", "Argentina", "Emiliano Martinez", 23, "Yellow", "Delaying tactics during the shoot-out."])
rows.sort(key=lambda r: r[0]); ws, a, z = sheet("Cards", ["Year", "Minute", "Team", "Player", "Shirt no.", "Card", "Reason"], rows, [7, 10, 16, 24, 9, 22, 80], "Yellow and red cards were first used at the 1970 World Cup.", ("Reason",)); car = (a, z)

rows = [[str(y), e["minute"], "estimated" if e.get("minute_estimated") else "recorded", e["type"], next((l["text"] for l in d["lines"] if l["start"] >= e["t"] - 6 and l["basis"] == "sourced"), "")] for y, d in SC.items() for e in d["events"] if e["type"] not in ("goal", "card", "substitution", "shoot-out kick", "background")]
sheet("Key moments", ["Year", "Minute", "Minute status", "Kind", "Script line around it"], rows, [7, 9, 13, 18, 100], None, ("Script line around it",))
rows = [[str(y), t["team"], t["coach"], t["formation"], p["number"], p["name"], "Captain" if p.get("captain") else None, "Starter" if "on" not in p else "Substitute", p.get("on"), p.get("for")] for y in LU for t in LU[y] for p in t["starters"] + t["subs"]]
sheet("Line-ups", ["Year", "Team", "Coach", "Formation", "Shirt no.", "Player", "Captain", "Role", "On (minute)", "Replaced"], rows, [7, 16, 30, 16, 9, 26, 10, 12, 11, 24], "No shirt numbers were worn in 1930, 1934 and 1938.")
rows = [[str(y), i + 1, c, p, "Scored" if ok else "Missed", det] for y in R.PENS for i, (c, p, ok, det) in enumerate(R.PENS[y][1])]
sheet("Shoot-outs", ["Year", "Kick", "Team", "Player", "Result", "Detail"], rows, [7, 7, 8, 22, 10, 60])
kit = lambda k: " / ".join(k[x] for x in ("shirt", "shorts", "socks")) + (f" ({k['pattern']} with {k['shirt2']})" if k.get("pattern") else "")
rows = [[str(m["year"]), m["winner"], kit(m["kits"]["winner"]), m["runner_up"], kit(m["kits"]["runner_up"]), m["kit_status"], m["kit_source"]] for m in F]
sheet("Kits", ["Year", "Winner", "Shirt / shorts / socks", "Runner-up", "Shirt / shorts / socks ", "Status", "Source"], rows, [7, 16, 46, 16, 46, 10, 70], "sourced = both kits confirmed in text for this match; traditional = the country's traditional kit is used (channel owner's decision)."); kr = (4, 3 + len(rows))
ST = J("data/stadiums.json")
rows = [[y, q["name"], q["city"], q["country"], q["opened"], q.get("architects"), q.get("capacity"), "Yes" if q.get("running_track") else "No", q.get("roof"), " ".join(q["say"]), q["source"]] for y, q in ST.items()]
ws, a, z = sheet("Stadiums", ["Year", "Stadium", "City", "Country", "Opened", "Architects", "Capacity", "Running track", "Roof", "Lines in the script", "Source"], rows, [7, 28, 22, 16, 9, 34, 12, 10, 34, 80, 60], "Drawings: qa/stadiums/<year>.jpg. Simplified shapes, not to scale.", ("Architects", "Roof", "Lines in the script"))
for r in range(a, z + 1): ws.cell(r, 7).number_format = "#,##0"
res = [r for r in csv.DictReader(open(os.path.join(sys.argv[1], "results.csv"), encoding="utf8")) if r["tournament"] == "FIFA World Cup"]
rows = [[r["date"][:4], r["date"], r["home_team"], int(r["home_score"]), int(r["away_score"]), r["away_team"], r["city"], r["country"], "Title match" if any(m["date"] == r["date"] and {m["winner"].replace("West ", ""), m["runner_up"].replace("West ", "")} == {r["home_team"], r["away_team"]} for m in F) else None] for r in res]
ws, a, z = sheet("All World Cup matches", ["Year", "Date", "Team A", "A", "B", "Team B", "City", "Country", "Title match"], rows, [7, 12, 22, 5, 5, 22, 22, 20, 12], "Scores after extra time, shoot-outs not included. West Germany is listed as Germany. Source: martj42/international_results (CC0)."); al = (a, z)
rows = [[int(k) if str(k).isdigit() else k, v] for k, v in R.SOURCES.items()] + [["dataset", "https://github.com/martj42/international_results (CC0): results, goal minutes, scorers"], ["wiki", "https://en.wikipedia.org : article of each final, for cards, line-ups, substitutions and chances (read December 2026)"]]
sheet("Sources", ["No.", "Source"], rows, [10, 120])

ov.sheet_view.showGridLines = False; ov.column_dimensions["A"].width = 3; ov.column_dimensions["B"].width = 46; ov.column_dimensions["C"].width = 16; ov.column_dimensions["D"].width = 80
ov["B2"] = "Stickman Goals: World Cup title matches, 1930 to 2026"; ov["B2"].font = Font(name=A, size=16, bold=True, color="14532D")
ov["B3"] = "Match data and script index for the video series"; ov["B3"].font = Font(name=A, size=10, color="555555")
q = lambda s: f"'{s}'"
items = [("Title matches (22 finals + the 1950 decider)", f"=COUNTA(Finals!A{fin[0]}:A{fin[1]})", None, "Sheet Finals"), ("Matches with extra time", f'=COUNTIF(Finals!P{fin[0]}:P{fin[1]},"Yes")', None, "Sheet Finals, column Extra time"),
 ("Decided on penalties", f"=COUNTA(Finals!Q{fin[0]}:Q{fin[1]})", None, "Sheet Shoot-outs"), ("Goals in title matches", f"=SUM(Finals!L{fin[0]}:M{fin[1]})", None, "Shoot-out kicks not counted"),
 ("Goals listed one by one (must be equal)", f"=COUNTA(Goals!A{gol[0]}:A{gol[1]})", None, "Sheet Goals"), ("Yellow cards", f'=COUNTIF(Cards!F{car[0]}:F{car[1]},"*ellow*")', None, "Second yellows included"), ("Players sent off", f'=COUNTIF(Cards!F{car[0]}:F{car[1]},"*red*")', None, "Sheet Cards"),
 ("All World Cup matches", f"=COUNTA('All World Cup matches'!A{al[0]}:A{al[1]})", "#,##0", "Every match of every edition"), ("Scripts written", f"=COUNTA('Titles and scripts'!A{tit[0]}:A{tit[1]})", None, "matches/<year>/script.md"), ("Total script length (hours:minutes)", f"=SUM('Titles and scripts'!F{tit[0]}:F{tit[1]})", "[h]:mm", "All 23 videos"),
 ("Shortest script", f"=MIN('Titles and scripts'!F{tit[0]}:F{tit[1]})", "[mm]:ss", ""), ("Longest script", f"=MAX('Titles and scripts'!F{tit[0]}:F{tit[1]})", "[mm]:ss", ""), ("Matches drawn with traditional kits", f'=COUNTIF(Kits!F{kr[0]}:F{kr[1]},"traditional")', None, "Sheet Kits, status traditional")]
for i, (n, f, nf, d) in enumerate(items, 5):
    for c, v in zip("BCD", (n, f, d)): ov[f"{c}{i}"] = v; ov[f"{c}{i}"].font = Font(name=A, size=11, bold=c == "C"); ov[f"{c}{i}"].border = Border(bottom=thin)
    ov[f"C{i}"].alignment = Alignment(horizontal="right"); ov[f"D{i}"].font = Font(name=A, size=10, color="555555")
    if nf: ov[f"C{i}"].number_format = nf
notes = ["The data follows the match records in the Sources sheet. The passing between recorded moments is simulated and marked in the scripts.", "Where two sources differ by a minute, the script uses the dataset minute. Differences are noted in the Caution column.",
 "Minutes marked estimated: the record gives only the half or the order of events.", "Kits without a source for the match itself use the country's traditional kit."]
for i, n in enumerate(notes, 5 + len(items) + 1): ov[f"B{i}"] = n; ov[f"B{i}"].font = Font(name=A, size=10); ov.merge_cells(f"B{i}:D{i}"); ov[f"B{i}"].alignment = Alignment(wrap_text=True)
wb.save(f"{ROOT}/data/world_cup_finals.xlsx"); print("saved")
