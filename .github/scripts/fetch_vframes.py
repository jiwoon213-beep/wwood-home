"""우리 유튜브 일반영상(yt_all.tsv 의 L)마다 장면 3장(유튜브 자동 장면 1·2·3)을 받아 src/assets/vf/<id>-<n>.jpg(800x450)로 저장.
이미 있는 것은 건너뜀. 사이트에서 '영상 속 현장 장면' 갤러리로 쓰임(build.py VFR)."""
import os, io, urllib.request
from PIL import Image, ImageFilter, ImageEnhance, ImageOps
def enhance(im):  # 보정: 밝기·색·선명
    im = ImageOps.autocontrast(im.convert("RGB"), cutoff=1)
    return ImageEnhance.Color(im).enhance(1.12).filter(ImageFilter.UnsharpMask(radius=1.6, percent=110, threshold=2))
OUT = "src/assets/vf"; os.makedirs(OUT, exist_ok=True)
ids = [l.split("\t")[0] for l in open("src/data/yt_all.tsv", encoding="utf-8") if l.count("\t") >= 2 and l.split("\t")[1] in ("L", "V")]  # 일반영상 + 라이브
BLK = set(open("src/data/vf_block.txt").read().split()) if os.path.exists("src/data/vf_block.txt") else set()  # 인트로·끝 카드(로고·구독 화면)
new = 0
for vid in ids:
    for n in (1, 2, 3):
        fp = f"{OUT}/{vid}-{n}.jpg"
        if os.path.exists(fp) or f"{vid}-{n}.jpg" in BLK: continue
        for k in (f"maxres{n}", f"sd{n}", f"hq{n}"):
            try:
                b = urllib.request.urlopen(urllib.request.Request(f"https://i.ytimg.com/vi/{vid}/{k}.jpg", headers={"User-Agent": "Mozilla/5.0"}), timeout=20).read()
            except Exception:
                continue
            if len(b) < 3000: continue
            im = Image.open(io.BytesIO(b)).convert("RGB")
            w, h = im.size; ch = int(w * 9 / 16); top = max(0, (h - ch) // 2)
            im = im.crop((0, top, w, top + min(ch, h))).resize((800, 450), Image.LANCZOS)
            # 거의 검은 화면(영상 시작·끝)은 버림
            if sum(im.convert("L").resize((32, 18)).getdata()) / 576 < 18: break
            enhance(im).save(fp, "JPEG", quality=82, optimize=True, progressive=True); new += 1
            break
print("new frames", new, "total", len(os.listdir(OUT)))
