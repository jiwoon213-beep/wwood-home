"""쇼핑몰(wwood.kr) 상품 상세에 올린 우리 현장·시공·실물 사진을 홈페이지로 가져옴(사장님 2026-12-02 "wwood.kr 시공사진 전부 우리 것, 전부 올려도 된다").
상품 상세(shoplist.php?idx=..&pmode=view)의 편집기 사진(/common/ezs_editor/popup/upload/...)을 받음.
사장님 2026-12-02 "우리가 다 찍은 거야, 다 써" → 사진은 전부 씀. 뺌: 여러 상품에 같이 붙은 안내 그림(같은 그림 3개 상품 이상), 가로 300 미만, 아주 긴 세로 그림, 글자(쇼핑 안내문) 위주 그림(OCR 글자 60자 이상), mallphotos_block.txt.
저장: src/assets/mallp/<상품id>-<n>.jpg (가로 최대 1200, 위치정보 등 메타 제거), 목록 src/data/mallphotos.json {id: [[파일, 원래 이름], ...]}"""
import os, io, re, json, time, collections, urllib.request, urllib.parse
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageStat
R = os.path.join(os.path.dirname(__file__), "..", "..", "src")
D = os.path.join(R, "assets", "mallp"); os.makedirs(D, exist_ok=True)
JP = os.path.join(R, "data", "mallphotos.json")
OLD = json.load(open(JP, encoding="utf-8")) if os.path.exists(JP) else {}
UA = {"User-Agent": "Mozilla/5.0 wwood-mallphotos"}
def get(u, t=20): return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=t).read()
SIG = {l.split("\t")[0] for l in open(os.path.join(R, "data", "products.tsv"), encoding="utf-8") if not l.startswith("#") and l.count("\t") >= 3 and any(c.split("/")[0] in ("54", "59") and c != "54/373" for c in l.rstrip("\n").split("\t")[3].split(","))}  # 시공·시공사례 분류(업체소개 제외)
ids = [l.split("\t")[0] for l in open(os.path.join(R, "data", "products.tsv"), encoding="utf-8") if not l.startswith("#") and l.count("\t") >= 3]
RX = re.compile(r"(?:https?:)?(?://(?:www\.)?wwood\.kr)?(?:\.\./)*/?common/ezs_editor/popup/upload/[^\"'\s<>)]+?\.(?:jpe?g|png)", re.I)
def page(i):
    try:
        h = get(f"https://wwood.kr/home/mall/shoplist.php?idx={i}&pmode=view").decode("utf-8", "ignore")
        return i, list(dict.fromkeys("/common/" + m.split("/common/", 1)[1] for m in RX.findall(h)))
    except Exception as e:
        print("page fail", i, e); return i, []
with ThreadPoolExecutor(6) as ex: P = dict(ex.map(page, ids))
cnt = collections.Counter(u for v in P.values() for u in v)
import subprocess, tempfile, shutil
HAS_OCR = bool(shutil.which("tesseract"))
def textish(im):  # 쇼핑 안내문·설명 그림(글자가 대부분)만 거름 — 사진 속 작은 글자·워터마크는 통과
    if not HAS_OCR:
        px = list(im.convert("L").resize((96, 96)).getdata()); return sum(p > 235 for p in px) / len(px) > 0.6
    with tempfile.NamedTemporaryFile(suffix=".png") as f:
        im.convert("L").save(f.name)
        t = subprocess.run(["tesseract", f.name, "-", "-l", "kor+eng", "--psm", "6"], capture_output=True, text=True).stdout
    t = re.sub(r"(?i)copyright|all ?rights? ?reserved|by|월드건축자재|www\.?wwood\.?kr", "", t)
    return len(re.findall(r"[가-힣]", t)) >= 40 or len(re.findall(r"[A-Za-z0-9가-힣]", t)) >= 120
BLK = set(l.strip() for l in open(os.path.join(R, "data", "mallphotos_block.txt"), encoding="utf-8") if l.strip() and not l.startswith("#")) if os.path.exists(os.path.join(R, "data", "mallphotos_block.txt")) else set()
def one(a):
    i, n, u = a
    out = f"{i}-{n}.jpg"
    if out in BLK: return i, None, u
    if os.path.exists(os.path.join(D, out)): return i, out, u
    try:
        im = Image.open(io.BytesIO(get("https://wwood.kr" + u))); im.seek(0); im = im.convert("RGB")
        if im.width < 300 or im.height > im.width * 2.2 or textish(im): return i, None, u
        if im.width > 1200: im = im.resize((1200, round(im.height * 1200 / im.width)), Image.LANCZOS)
        im.save(os.path.join(D, out), "JPEG", quality=80, optimize=True, progressive=True)  # 새로 저장 → EXIF·위치정보 없음
        return i, out, u
    except Exception as e:
        print("img fail", u, e); return i, None, u
jobs = []
MAIN = {}
for l in open(os.path.join(R, "data", "products.tsv"), encoding="utf-8"):
    r = l.rstrip("\n").split("\t")
    if r[0] != "#" and len(r) >= 4 and r[0] in SIG and r[2].startswith("@"): MAIN[r[0]] = r[2].replace("@", "/common/ezs_data/product/", 1)
for i, u in MAIN.items(): jobs.append((i, 0, u))  # 시공 분류는 대표 사진(현장 사진)도 크게 받음
for i, v in P.items():
    n = 0
    for u in v:
        if cnt[u] >= 3: continue
        n += 1; jobs.append((i, n, u))
M = collections.defaultdict(list)
with ThreadPoolExecutor(6) as ex:
    for i, out, u in ex.map(one, jobs):
        if out: M[i].append([out, urllib.parse.unquote(u.rsplit("/", 1)[1])[:80]])
def _dh(f):
    g = Image.open(f).convert("L").resize((9, 8)); q = list(g.getdata())
    return sum(1 << k for k in range(64) if q[(k // 8) * 9 + k % 8] > q[(k // 8) * 9 + k % 8 + 1])
HG = collections.defaultdict(set)
for i, v in M.items():
    for f, o in v: HG[_dh(os.path.join(D, f))].add(i)
BADH = {h for h, v in HG.items() if len(v) >= 3}  # 같은 그림이 3개 상품 이상 = 공통 안내 그림
for i in list(M):
    M[i] = [x for x in M[i] if _dh(os.path.join(D, x[0])) not in BADH]
    if not M[i]: del M[i]
json.dump(dict(sorted(M.items(), key=lambda x: int(x[0]))), open(JP, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
print("products", len(P), "with photos", len(M), "photos", sum(len(v) for v in M.values()), "candidates", len(jobs))
