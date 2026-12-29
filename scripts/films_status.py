"""Where every film of data/next_matches.xlsx stands:  python3 scripts/films_status.py [number=status ...]

Films with a script get "Viết kịch bản" and their real length in the note, unless the sheet is further already."""
import glob, json, os, re, sys
from openpyxl import load_workbook

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
P = f"{ROOT}/data/next_matches.xlsx"


def main(argv):
    w = load_workbook(P); s = w["Matrix"]; H = {c.value: c.column for c in s[2]}; given = dict(a.split("=") for a in argv)
    ok = re.findall(r"[^,\"]+", next(v.formula1 for v in s.data_validations.dataValidation if str(v.sqref).startswith("Y3")))
    for r in range(3, s.max_row + 1):
        n = s.cell(r, 1).value
        F = glob.glob(f"{ROOT}/matches/{int(n):03}-*/script.json") if n else []
        if not F: continue
        q = json.load(open(F[0], encoding="utf8"))["length_s"]; st, nt = s.cell(r, H["Trạng thái"]), s.cell(r, H["Ghi chú"])
        if str(n) in given: assert given[str(n)] in ok, given; st.value = given[str(n)]
        elif st.value in ("Chưa làm", "Kiểm dữ kiện"): st.value = "Viết kịch bản"
        nt.value = f"Kịch bản xong, phim dài {int(q // 60)}:{int(q % 60):02}. Lời: matches/{os.path.basename(os.path.dirname(F[0]))}/script.md, SEO: films/seo/{int(n):03}.json"
        print(n, st.value, nt.value)
    w.save(P)


if __name__ == "__main__":
    main(sys.argv[1:])
