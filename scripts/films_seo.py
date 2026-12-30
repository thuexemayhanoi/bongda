"""What goes with a film on YouTube:  python3 scripts/films_seo.py [numbers]  ->  films/seo/NNN.json

Title and thumbnail words come from films/NNN.txt, the opening of the description and the tags from films/seo.txt, chapters from the script.
Chapters never say that there was extra time or a shoot-out.  Nicknames and scores that give the result away stay in the tags."""
import glob, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, HERE)
import build_films as F

GENERAL = ["stickman football", "stickman goals", "football animation", "stickman soccer", "football history"]
mm = lambda t: f"{int(t // 60)}:{int(t % 60):02}"


def posting():
    "film number -> 20:00 in New York on the evening before the day in the sheet of the first films (data/next_matches.xlsx)"
    from datetime import timedelta
    from zoneinfo import ZoneInfo
    from openpyxl import load_workbook
    rows = load_workbook(f"{ROOT}/data/next_matches.xlsx", data_only=True)["20 phim đầu"].iter_rows(min_row=3, values_only=True)
    return {int(r[2]): (r[1] - timedelta(days=1)).replace(hour=20, tzinfo=ZoneInfo("America/New_York")).isoformat() for r in rows if r[2]}


def index():
    "films/INDEX.md: what is ready for YouTube, in posting order"
    from datetime import datetime
    from zoneinfo import ZoneInfo
    J = sorted((json.load(open(p, encoding="utf8")) for p in glob.glob(f"{ROOT}/films/seo/*.json")), key=lambda o: (o.get("order", 999), o["number"]))
    Y = {o["number"]: o for o in json.load(open(f"{ROOT}/films/youtube.json", encoding="utf8"))} if os.path.exists(f"{ROOT}/films/youtube.json") else {}
    out = ["# Phim đã có đủ phụ đề, ảnh bìa và SEO", "", "Tự tạo bằng `python3 scripts/films_seo.py`. Giờ đăng lấy từ `films/youtube.json` (đã hẹn trên kênh), chưa hẹn thì để trống. Video không để trong repo.", "", "| Đăng | Trận số | Tiêu đề | Phụ đề | Ảnh bìa | SEO | Lên kênh, giờ Việt Nam |", "|---|---|---|---|---|---|---|"]
    for o in J:
        n = f"{o['number']:03}"; t = datetime.fromisoformat(Y[o["number"]]["public"]).astimezone(ZoneInfo("Asia/Ho_Chi_Minh")).strftime("%H:%M %d/%m/%Y") if o["number"] in Y else ""
        have = lambda f, w: f"[{w}]({f})" if os.path.exists(f"{ROOT}/films/{f}") else "chưa có"
        out.append(f"| {o.get('order', '')} | {o['number']} | {o['title'].replace(' | Stickman Football', '')} | {have(f'srt/{n}.srt', 'SRT')} | {have(f'thumbs/{n}.jpg', 'JPG')} | {have(f'seo/{n}.json', 'JSON')} | {t} |")
    open(f"{ROOT}/films/INDEX.md", "w", encoding="utf8").write("\n".join(out) + "\n")


def main(only):
    T = {int(l.split("|")[0]): [q.strip() for q in l.split("|")[1:]] for l in open(f"{ROOT}/films/seo.txt", encoding="utf8") if l.strip()}
    os.makedirs(f"{ROOT}/films/seo", exist_ok=True); bad = 0; plan = posting()
    for p in sorted(glob.glob(f"{ROOT}/films/[0-9][0-9][0-9].txt")):
        d = F.read(p); n = int(d["key"][:3])
        if only and n not in only: continue
        s = json.load(open(f"{ROOT}/matches/{d['key']}/script.json", encoding="utf8")); L, P = s["lines"], s["periods"]
        hook, tags = T[n]; a, b = s["teams"]; meet = next(l["start"] for l in L if l.get("shot") == "meet")
        ch = [(0, "The night" if d["light"] == "night" else "The day"), (meet, f"Line-ups: {a} and {b}"), (P[0]["start"], "Kick-off"), (P[0]["end"], "Half-time"), (P[1]["start"], "Second half"), (s["events"][-1]["t"] + 25 if d["pens"] else P[-1]["end"], "After the whistle")]
        final = "FINAL" in d["comp"] and "SEMI" not in d["comp"] and "QUARTER" not in d["comp"]
        place = f"{s['info']['venue']}, {s['info']['city']}"
        hashtags = ["#football", "#stickman", "#championsleague" if "CHAMPIONS LEAGUE" in d["comp"] else "#euros" if "EURO 20" in d["comp"] else "#premierleague" if "PREMIER" in d["comp"] else "#footballhistory"]
        desc = "\n".join([hook, "", f"{a} and {b}, {place}, told minute by minute by stick men: every goal, the chances, the bookings and the changes, with a word on how each goal was scored. No spoilers before kick-off.", "",
                          *[f"{mm(t)} {w}" for t, w in ch], "",
                          "An animated re-enactment, not match footage. Goals, chances, cards and substitutions follow the match record. Where the players stand and the passes in between are simulated. The voice is AI-generated, the music and the sounds are made in code.",
                          "Unofficial fan animation, not connected with any club, league or federation.", "", "Sources: " + ", ".join(q.strip() for q in d["sources"].split(";") if q.strip().startswith("http")), "", " ".join(hashtags)])
        tg = [q.strip() for q in tags.split(";")] + [f"{a} vs {b}".lower()] + GENERAL; tg = list(dict.fromkeys(tg))
        while sum(len(q) + 2 * (" " in q) for q in tg) + len(tg) > 480: tg.pop()
        o = dict(number=n, key=d["key"], title=d["title"], thumbnail_text=d["thumb"], description=desc, tags=tg, hashtags=hashtags, category="17", language="en", audience="not made for kids",
                 playlist="European Cup & Champions League Finals" if final and "EURO 2" not in d["comp"] and "PREMIER" not in d["comp"] else "Euro Finals & Classics" if "EURO 2" in d["comp"] else "Premier League Title Deciders" if "DECIDER" in d["comp"] or "FINAL DAY" in d["comp"] else "Champions League Knockout Nights",
                 chapters=[dict(t=mm(t), title=w) for t, w in ch], seconds=s["length_s"], format="1920x1080, 30 fps", files=dict(captions=f"films/srt/{n:03}.srt", thumbnail=f"films/thumbs/{n:03}.jpg"))
        if n in plan:  # place in the posting order and the hour that was proposed; nothing is scheduled by this
            o |= dict(order=list(plan).index(n) + 1, proposed=plan[n])
        why = [w for w, x in (("title too long", len(d["title"]) > 100), ("description too long", len(desc) > 4900), ("no angle brackets", re.search("[<>]", desc + d["title"])), ("chapter shorter than ten seconds", any(v[0] - u[0] < 10 for u, v in zip(ch, ch[1:]))), ("result in the description", re.search(r"\b\d ?[-–] ?\d\b(?! f)", hook) or re.search(r"\b(extra time|penalt|shoot-out|comeback)", desc, re.I))) if x]
        print(d["key"], len(tg), "tags", len(desc), "characters", *why); bad += bool(why)
        json.dump(o, open(f"{ROOT}/films/seo/{n:03}.json", "w", encoding="utf8"), ensure_ascii=False, indent=1)
    index()
    return bad


if __name__ == "__main__":
    sys.exit(bool(main({int(a[:3]) for a in sys.argv[1:]})))
