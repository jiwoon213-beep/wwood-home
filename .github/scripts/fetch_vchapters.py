"""우리 유튜브 일반영상·라이브(yt_all.tsv L·V)의 장면을 챕터(설명란 0:00 ○○)마다 뽑음.
유튜브 미리보기 장면 묶음(storyboard, 320x180)을 받아 챕터 시간의 칸을 잘라 냄. 챕터가 없으면 고르게 10장.
결과: src/assets/vc/<id>-<초>.jpg, src/data/vchapters.json {id: [[초, 설명], ...]}. 이미 처리한 영상은 건너뜀."""
import os, re, json, gzip, io, time, urllib.request
from PIL import Image
MAXV = int(os.environ.get("MAXV", "400"))
OUT = "src/assets/vc"; os.makedirs(OUT, exist_ok=True)
JP = "src/data/vchapters.json"
M = json.load(open(JP, encoding="utf-8")) if os.path.exists(JP) else {}
D = json.load(gzip.open("src/data/vdesc.json.gz"))
rows = [l.rstrip("\n").split("\t") for l in open("src/data/yt_all.tsv", encoding="utf-8") if l.count("\t") >= 4]
todo = [r for r in rows if r[1] in ("L", "V", "S") and r[0] not in M][:MAXV]
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130 Safari/537.36", "Accept-Language": "ko-KR,ko;q=0.9", "Cookie": "CONSENT=YES+1; SOCS=CAI"}
def get(u): return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=30).read()
def ts(s):
    p = [int(x) for x in s.split(":")]; return p[0] * 60 + p[1] if len(p) == 2 else p[0] * 3600 + p[1] * 60 + p[2]
# 장면 묶음 주소 정보(src/data/vsb.txt — 사장님 컴퓨터 브라우저에서 모음): id sqp끝 칸수 간격초 서명 길이초 [w,h,cols,rows,lv]
P = "-oaymwENSDfyq4qpAwVwAcABBqLzl_8DBg"
SB = {}
for l in open("src/data/vsb.txt", encoding="utf-8"):
    f = l.split()
    if len(f) >= 6: SB[f[0]] = ((f[1][1:] if f[1].startswith("!") else P + f[1]), int(f[2]), int(float(f[3]) * 1000), "rs$AOn4CL" + f[4], int(f[5]), f[6] if len(f) > 6 else "")
todo = [r for r in todo if r[0] in SB]
sheets = {}
def badframe(fr):  # 검은 화면·깨진 화면·로고/엔딩 화면·뭉개진 화면은 버림(사장님 2026-12-02 "검은 거 다 지워")
    from PIL import ImageStat
    g = fr.convert("L"); w, h = g.size
    if ImageStat.Stat(g.crop((0, 0, int(w * .12), h))).stddev[0] < 3: g = g.crop((int(w * .36), 0, int(w * .64), h))
    g = g.resize((96, 96)); px = list(g.getdata())
    sm = list(g.resize((24, 24)).resize((96, 96)).getdata())
    return sum(p < 35 for p in px) / len(px) > 0.55 or sum(abs(a - b) for a, b in zip(px, sm)) / len(px) < 4.5
def enhance(fr):  # 보정: 2배 확대 + 노이즈 제거 + 밝기·색 + 선명하게
    from PIL import ImageFilter, ImageEnhance, ImageOps
    fr = fr.convert("RGB").resize((fr.width * 2, fr.height * 2), Image.LANCZOS)
    fr = ImageOps.autocontrast(fr.filter(ImageFilter.MedianFilter(3)), cutoff=1)
    fr = ImageEnhance.Color(fr).enhance(1.15)
    return fr.filter(ImageFilter.UnsharpMask(radius=2.2, percent=140, threshold=2))

done = 0
for vid, typ, _, _, title in todo:
    if vid not in SB: continue
    sqp, cnt, itv, sigh, dur, ex = SB[vid]
    w, hh, cols, rws, lv = (320, 180, 3, 3, 3) if not ex else tuple(map(int, ex.split(",")))
    base = f"https://i.ytimg.com/sb/{vid}/storyboard3_L$L/$N.jpg?sqp={sqp}"; name = "M$M"
    desc = (D.get(vid) or [""])[0] or ""
    ch = [(ts(t), c.strip()[:60]) for t, c in re.findall(r"(?m)^\s*\[?(\d{1,2}:\d{2}(?::\d{2})?)\]?\s*[-–:]?\s*(.+)$", desc)]
    ch = [(t, c) for t, c in ch if t < dur]
    if len(ch) < 2: ch = []
    want = 20 if typ == "V" else (4 if typ == "S" else 10)  # 챕터가 적으면 고르게 채워 최소 want 장(라이브는 20장)
    if len(ch) < want:
        n = min(want - len(ch), max(2, dur // 8) if typ == "S" else max(3, dur // 30)); ext = [(int(dur * (k + 0.5) / n), "") for k in range(n)]
        ch = sorted(ch + [e for e in ext if all(abs(e[0] - c[0]) > (3 if typ == "S" else 20) for c in ch)])
    out = []
    for i, (t, c) in enumerate(ch):
        nxt = ch[i + 1][0] if i + 1 < len(ch) else dur
        s = int(min(max(t + 3, t + (nxt - t) * 0.3), max(0, dur - 2)))
        k = min(cnt - 1, s * 1000 // itv); per = cols * rws; sh, pos = k // per, k % per
        url = base.replace("$L", str(lv)).replace("$N", name.replace("$M", str(sh))) + "&sigh=" + sigh
        try:
            if url not in sheets: sheets.clear(); sheets[url] = Image.open(io.BytesIO(get(url))).convert("RGB")
            im = sheets[url]; x, y = (pos % cols) * w, (pos // cols) * hh
            fr = im.crop((x, y, x + w, y + hh))
            if fr.size != (320, 180):
                if fr.width * 9 < fr.height * 16 - 8:  # 세로 화면(라이브 등): 가운데 두고 양옆 어둡게
                    fr = fr.resize((int(fr.width * 180 / fr.height), 180)); bg = Image.new("RGB", (320, 180), (24, 22, 20)); bg.paste(fr, ((320 - fr.width) // 2, 0)); fr = bg
                else: fr = fr.resize((320, 180))
            e_ = enhance(fr)
            if badframe(e_): continue
            fp = f"{OUT}/{vid}-{s}.jpg"; e_.save(fp, "JPEG", quality=82, optimize=True, progressive=True); out.append([s, c])
        except Exception as e:
            print("FAIL sheet", vid, e)
    M[vid] = out; done += 1
    print("ok", vid, len(out))
    time.sleep(0.5)
json.dump(M, open(JP, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
print("videos", done, "total", len(M), "frames", sum(len(v) for v in M.values()))
