"""python3 film/mix.py <folder>   voice + music + sounds of the place + effects -> sound.wav, -14 LUFS

Besides the sounds written in the script, the stage makes its own: a pop when something appears, steps, a kick when the ball flies, a whoosh between places."""
import json, os, re, subprocess, sys
import numpy as np, soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
F = os.path.join(HERE, "..", "sound", "files")
SR = 48000
_c = {}


def load(i):
    if i not in _c:
        x, sr = sf.read(f"{F}/{i}.ogg", dtype="float32")
        _c[i] = x if x.ndim == 2 else np.stack([x, x], 1)
    return _c[i]


# which places sound like what
AMB = [(1, r"đêm|khuya|nửa đêm"), (3, r"lớp|phòng học"), (4, r"sân trường|sân chơi"), (5, r"chợ"), (6, r"bếp|nhà hàng|tiệm bánh|quán"), (8, r"tòa|hội trường|phòng họp|nhà thờ"), (9, r"bệnh viện|phòng khám|nha khoa|phòng sinh"), (10, r"xe buýt|tàu|xe "), (11, r"biển|bãi biển|cảng|hải đảo"), (12, r"rừng|công viên|hồ|vườn"), (13, r"núi|đỉnh|trời|mây|vách"), (14, r"dưới nước|đáy"), (15, r"hang"), (16, r"vũ trụ|mặt trăng|không gian"), (17, r"nhà máy|xưởng|công trường"), (18, r"siêu thị|cửa hàng|tiệm|bưu điện|ngân hàng|trung tâm"), (20, r"thư viện|văn phòng|phòng luật|bảo tàng"), (21, r"tiệc|đám cưới|sinh nhật|lễ"), (22, r"làng|nông trại|đồi|đồng"), (23, r"sa mạc"), (24, r"tù|đồn"), (7, r"phòng khách|phòng ngủ|nhà|phòng"), (1, r"phố|ngã tư|đường|bãi")]


def place(i, name):
    n = name.lower()
    if re.search(r"sân (chính|bóng|đấu|cỏ)|khán đài|sân offside|khung thành", n):
        return "crowd"
    for k, r in AMB:
        if re.search(r, n):
            return f"FTC-{2 if k == 1 and 'đêm' in n else k:03d}"
    return "FTC-001"


def main():
    d = sys.argv[1]
    P, T = json.load(open(f"{d}/plan.json")), json.load(open(f"{d}/time.json"))
    names = {a["id"]: a["name"] for a in json.load(open(os.path.join(HERE, "..", "assets.json")))}
    n = int(T["end"] * SR)
    v = sf.read(f"{d}/voice.wav", dtype="float32")[0]
    v = np.pad(v, (0, max(0, n - len(v))))[:n]
    B, bt = P["beats"], T["beats"]
    fx, mu, am = (np.zeros((n, 2), np.float32) for _ in range(3))

    def put(o, i, t, g=1.0, pan=0.0, cutoff=None):
        x = load(i)
        if cutoff and len(x) > cutoff * SR:
            x = x[: int(cutoff * SR)].copy()
            k = int(0.15 * SR)
            x[-k:] *= np.linspace(1, 0, k)[:, None]
        a = int(max(0, t) * SR)
        x = x[: max(0, n - a)]
        o[a : a + len(x)] += x * g * np.array([1 - max(0, pan), 1 + min(0, pan)], np.float32)

    def bed(o, i, a, b, g, fade=0.35):
        x = load(i)
        m = int((b - a) * SR)
        if m <= 0:
            return
        y = np.tile(x, (m // len(x) + 2, 1))[: m + int(fade * SR)].copy()
        k = int(fade * SR)
        y[:k] *= np.linspace(0, 1, k)[:, None]
        y[-k:] *= np.linspace(1, 0, k)[:, None]
        s = int(a * SR)
        y = y[: n - s]
        o[s : s + len(y)] += y * g

    rms = lambda i: np.sqrt((load(i) ** 2).mean()) + 1e-6
    # music: one bed until the script names another
    runs = []
    for b, t in zip(B, bt):
        m = b["music"] or dict(id="FNH-001", vol=1)
        if runs and runs[-1][0] == (m["id"], m["vol"]):
            runs[-1][2] = t["t1"]
        else:
            runs.append([(m["id"], m["vol"]), t["t0"], t["t1"]])
    runs[-1][2] = T["end"]
    for (i, vol), a, b in runs:
        bed(mu, i, a, b, 0.055 / rms(i) * vol)
    # the sound of the place
    a0 = 0
    for k, b in enumerate(B):
        if k + 1 == len(B) or B[k + 1]["set"] != b["set"]:
            i = place(b["set"], names.get(b["set"], ""))
            t0, t1 = bt[a0]["t0"], bt[k]["t1"]
            if i == "crowd":
                bed(am, "FTC-004", t0, t1, 0.006 / rms("FTC-004"))
                bed(am, "FAT-043", t0, t1, 0.014 / rms("FAT-043"))
            else:
                bed(am, i, t0, t1, 0.017 / rms(i))
            a0 = k + 1
    # effects
    last = {}

    def once(i, t, g, pan=0, gap=0.35, cutoff=None):
        if t - last.get(i, -9) > gap:
            put(fx, i, t, g, pan, cutoff)
            last[i] = t

    for k, (b, t) in enumerate(zip(B, bt)):
        marks = {m["n"]: m["t"] for m in t["items"] if m["kind"] == "mark"}
        d0 = t["t1"] - t["t0"]
        if b["fresh"] and k:
            once("FAT-048" if k % 2 else "FAT-090", t["t0"] - 0.08, 0.16, cutoff=0.6)
        for m in t["items"]:
            if m["kind"] == "sfx":
                put(fx, m["id"], m["t"], 0.42 * m["vol"], cutoff=4.5)
            elif m["kind"] == "pop":
                once("FTC-035", m["t"], 0.2)
        old = {o["key"] for o in B[k - 1]["cast"]} if k and not b["fresh"] else set()
        for o in b["cast"]:
            A = o["at"]
            s = t["t0"] + (marks.get(o.get("mark"), 0) - t["t0"] if o.get("mark") is not None else (A["at"][0] if A["at"][0] >= 1 else A["at"][0] * d0) if "at" in A else 0)
            pan = max(-0.6, min(0.6, o.get("x", 0) / 70))
            new = o["key"] not in old
            if new and o["type"] not in ("fx", "trick") and (not b["fresh"] or s > t["t0"] + 0.05 or "pop" in A):
                once("FAT-033" if o["type"] == "law" else "FTC-035", s, 0.13, pan)
            if "fly" in A:
                once("FTC-033", s, 0.3, pan, cutoff=0.35)
            if "drop" in A:
                once("FTC-031", s + 0.36, 0.34, pan)
            if "jump" in A:
                once("FTC-036", s, 0.12, pan)
            if "to" in A and (o.get("run") or o.get("walk")):
                once("FTC-029" if o.get("run") else "FTC-025", s, 0.16, pan, 1.2, min(2.2, d0))
    # everything goes down while somebody talks
    e = np.sqrt(np.convolve(v**2, np.ones(4800) / 4800, "same"))
    e = np.convolve(np.clip(e / 0.05, 0, 1), np.hanning(9600) / np.hanning(9600).sum(), "same")[:, None]
    y = v[:, None] * 1.0 + fx * (1 - 0.25 * e) + mu * (1.35 - 0.6 * e) + am * (1.2 - 0.4 * e)
    k = int(0.35 * SR)
    y[-k:] *= np.linspace(1, 0, k)[:, None]
    sf.write(f"{d}/raw.wav", np.clip(y * 0.7, -1, 1), SR, subtype="PCM_16")
    q = subprocess.run(["ffmpeg", "-hide_banner", "-i", f"{d}/raw.wav", "-af", "loudnorm=I=-14:TP=-1.2:LRA=9:print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr
    m = json.loads(q[q.rindex("{") : q.rindex("}") + 1])
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", f"{d}/raw.wav", "-af", f"loudnorm=I=-14:TP=-1.2:LRA=9:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true,aresample=192000,alimiter=limit=0.78:level=disabled,aresample=48000", "-ar", "48000", f"{d}/sound.wav"], check=True)
    print("sound", round(T["end"], 1), "s, before", m["input_i"], "LUFS")


if __name__ == "__main__":
    main()
