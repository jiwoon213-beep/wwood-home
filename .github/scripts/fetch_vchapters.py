"""우리 유튜브 일반영상·라이브(yt_all.tsv L·V)를 낮은 화질로 받아, 설명란 챕터(0:00 ○○) 시간마다 장면을 뽑음.
챕터가 없으면 영상 길이를 고르게 나눠 최대 10장. 결과: src/assets/vc/<id>-<초>.jpg(640x360), src/data/vchapters.json {id: [[초, 설명], ...]}.
이미 처리한 영상은 건너뜀. 한 번에 MAXV 개."""
import os, re, json, gzip, subprocess, sys, time
MAXV = int(os.environ.get("MAXV", "400")); DEADLINE = time.time() + int(os.environ.get("SECS", "15000"))
OUT = "src/assets/vc"; os.makedirs(OUT, exist_ok=True)
JP = "src/data/vchapters.json"
M = json.load(open(JP, encoding="utf-8")) if os.path.exists(JP) else {}
D = json.load(gzip.open("src/data/vdesc.json.gz"))
rows = [l.rstrip("\n").split("\t") for l in open("src/data/yt_all.tsv", encoding="utf-8") if l.count("\t") >= 4]
todo = [r for r in rows if r[1] in ("L", "V") and r[0] not in M][:MAXV]
def ts(s):
    p = [int(x) for x in s.split(":")]; return p[0] * 60 + p[1] if len(p) == 2 else p[0] * 3600 + p[1] * 60 + p[2]
def save():
    json.dump(M, open(JP, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
done = 0
for vid, typ, _, _, title in todo:
    if time.time() > DEADLINE: break
    desc = (D.get(vid) or [""])[0] or ""
    ch = [(ts(t), c.strip()[:60]) for t, c in re.findall(r"(?m)^\s*\[?(\d{1,2}:\d{2}(?::\d{2})?)\]?\s*[-–:]?\s*(.+)$", desc)]
    fn = f"/tmp/{vid}.mp4"
    r = subprocess.run(["yt-dlp", "-q", "--no-warnings", "-f", "bv*[height<=480][ext=mp4]/bv*[height<=480]/b[height<=480]", "-o", fn, f"https://www.youtube.com/watch?v={vid}"], capture_output=True, text=True, timeout=600)
    if not os.path.exists(fn):
        print("FAIL", vid, r.stderr[-300:]); continue
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", fn], capture_output=True, text=True).stdout.strip() or 0)
    if len(ch) < 2:
        n = max(3, min(10, int(dur // 60)))
        ch = [(int(dur * (k + 0.5) / n), "") for k in range(n)]
    out = []
    for i, (t, c) in enumerate(ch):
        nxt = ch[i + 1][0] if i + 1 < len(ch) else dur
        s = min(max(t + 3, t + (nxt - t) * 0.3), max(0, dur - 1))  # 챕터 시작 자막 화면을 피해 조금 뒤
        fp = f"{OUT}/{vid}-{int(s)}.jpg"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(s), "-i", fn, "-frames:v", "1", "-vf", "scale=640:360:force_original_aspect_ratio=decrease,pad=640:360:(ow-iw)/2:(oh-ih)/2", "-q:v", "5", fp])
        if os.path.exists(fp) and os.path.getsize(fp) > 4000: out.append([int(s), c])
    os.remove(fn)
    M[vid] = out; done += 1
    if done % 20 == 0: save()
    print("ok", vid, len(out))
save()
print("videos", done, "total", len(M), "frames", sum(len(v) for v in M.values()))
