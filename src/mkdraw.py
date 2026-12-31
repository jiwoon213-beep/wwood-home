# -*- coding: utf-8 -*-
"""만들기 자재 완성 그림(등각 투영 3D 그림) — python3 mkdraw.py  →  assets/mandeul/<slug>.jpg
모델 단위는 mm. B(x, y, z, 가로x, 깊이y, 높이z, 재질). 보는 쪽은 +x·+y·+z(앞쪽이 +y).
새 만들기를 추가하면 MODELS 에 같은 방식으로 상자들을 넣고 다시 실행하세요."""
import math, os, random, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont

MAT = {  # 기본색, 결 방향 표시 여부
    "bangbu": ((168, 146, 104), True), "gujo": ((224, 198, 152), True), "misong": ((228, 192, 140), True),
    "acacia": ((190, 132, 78), True), "rubber": ((214, 168, 110), True), "spruce": ((232, 206, 160), True),
    "mdf": ((190, 152, 110), False), "mdf6": ((176, 140, 100), False), "hapan": ((218, 182, 126), True),
    "osb": ((198, 158, 92), False), "pink": ((238, 160, 172), False), "gyp": ((232, 232, 226), False),
    "daru": ((214, 184, 138), True), "metal": ((58, 58, 62), False), "soil": ((92, 68, 48), False),
    "plant": ((86, 140, 70), False), "wood2": ((150, 104, 64), True), "deck2": ((160, 138, 98), True),
    "conc": ((178, 176, 170), False), "wrap": ((236, 238, 240), False), "siding": ((196, 190, 178), True), "white": ((242, 240, 234), False), "stone": ((122, 120, 116), False),
    "maru": ((170, 122, 80), True), "hapdeck": ((112, 86, 66), True), "foam": ((236, 214, 120), False), "stained": ((128, 84, 52), True),
    "tempa": ((206, 168, 120), True), "tempa2": ((120, 86, 56), False), "acoustic": ((214, 186, 146), True), "hinoki": ((236, 214, 170), True), "putty": ((246, 246, 242), False), "glue": ((200, 196, 170), False), "deco": ((186, 150, 110), True),
    "tilew": ((236, 238, 240), False), "grout": ((168, 170, 172), False), "wproof": ((110, 150, 176), False),
    "tileb": ((216, 206, 188), False), "sil": ((252, 253, 255), False), "gap": ((74, 76, 72), False),
    "ceramic": ((150, 146, 138), False), "seal": ((96, 96, 98), False), "msid": ((226, 228, 230), False), "lauan": ((186, 124, 82), True),
    "chimmok": ((74, 58, 48), True), "grav": ((168, 164, 156), False), "minus": ((196, 198, 200), False),
    "ebod": ((224, 228, 224), False), "wpaper": ((240, 232, 214), False),
    "pc": ((214, 232, 240), False), "pcbar": ((150, 156, 162), False),
    "mesh": ((222, 206, 150), False), "paint": ((178, 198, 186), False),
    "gwool": ((240, 214, 120), False), "shingle": ((92, 94, 98), False), "shingle2": ((72, 74, 78), False), "wrap2": ((58, 62, 70), False), "soffit": ((246, 247, 244), True),
    "tapeb": ((70, 112, 168), False), "butyl": ((52, 54, 60), False),
    "pvcbr": ((124, 88, 58), False), "ucap": ((92, 64, 42), False),
    "birch": ((234, 214, 178), True), "birch2": ((226, 196, 150), True),
    "factron": ((206, 212, 220), False),
    "mtex": ((238, 236, 228), False),
    "cboard": ((188, 190, 186), False),
    "tvblack": ((34, 36, 40), False),
    "living": ((246, 246, 242), True), "mark": ((200, 40, 40), False), "lgroove": ((206, 208, 206), False),
}
S = 2  # 슈퍼샘플


def B(x, y, z, w, d, h, m):
    return (x, y, z, w, d, h, m)


def proj(p, sc, ox, oy):
    x, y, z = p
    return (ox + (x - y) * math.cos(math.pi / 6) * sc, oy + (x + y) * math.sin(math.pi / 6) * sc - z * sc)


def shade(c, k):
    return tuple(max(0, min(255, int(v * k))) for v in c)


def wmark(img):
    """오른쪽 아래 저작권 표시 + 옅은 사선 반복 워터마크"""
    W, H = img.size
    try:
        f = ImageFont.truetype("/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc", max(14, W // 60))
    except OSError:
        f = ImageFont.load_default()
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    t = "© 영진종합목재 wwood.co.kr"
    step = max(260, W // 4)
    for yy in range(-H, H * 2, step // 2):
        for xx in range(-W, W * 2, step):
            d.text((xx + (yy // (step // 2)) % 2 * step // 2, yy), t, fill=(120, 100, 80, 22), font=f)
    lay = lay.rotate(22, resample=Image.BICUBIC, center=(W / 2, H / 2))
    d2 = ImageDraw.Draw(lay)
    tw = d2.textlength(t, font=f)
    d2.rounded_rectangle([W - tw - 30, H - 44, W - 10, H - 12], 8, fill=(255, 255, 255, 190))
    d2.text((W - tw - 20, H - 41), t, fill=(150, 20, 26, 255), font=f)
    out = img.convert("RGBA"); out.alpha_composite(lay)
    return out.convert("RGB")


def save_c(img, path, q):
    ex = img.getexif()
    ex[0x013B] = "영진종합목재(월드건축자재) www.wwood.co.kr".encode("utf-8").decode("latin-1", "ignore") or "Youngjin Wood"
    ex[0x8298] = "Copyright (c) Youngjin Wood (wwood.co.kr). All rights reserved. Unauthorized use prohibited."
    ex[0x013B] = "Youngjin Wood (wwood.co.kr)"
    img.save(path, quality=q, exif=ex)


def render(slug, boxes, out=None, label="", hl=None, size=(1200, 800)):
    random.seed(slug)
    W, H = size[0] * S, size[1] * S
    img = Image.new("RGB", (W, H), (246, 242, 234))
    g = ImageDraw.Draw(img)
    for i in range(H):  # 배경 그라데이션
        t = i / H
        g.line([(0, i), (W, i)], fill=(int(250 - 14 * t), int(247 - 16 * t), int(240 - 20 * t)))
    # 화면 맞춤
    pts = []
    for x, y, z, w, d, h, m in boxes:
        for dx in (0, w):
            for dy in (0, d):
                for dz in (0, h):
                    pts.append((x + dx, y + dy, z + dz))
    p0 = [proj(p, 1, 0, 0) for p in pts]
    minx, maxx = min(p[0] for p in p0), max(p[0] for p in p0)
    miny, maxy = min(p[1] for p in p0), max(p[1] for p in p0)
    sc = min((W * 0.78) / (maxx - minx), (H * 0.70) / (maxy - miny))
    ox = W / 2 - (minx + maxx) / 2 * sc
    oy = H * 0.53 - (miny + maxy) / 2 * sc
    # 바닥 그림자
    gx0 = min(p[0] for p in pts); gx1 = max(p[0] for p in pts); gy0 = min(p[1] for p in pts); gy1 = max(p[1] for p in pts)
    sh = Image.new("L", (W, H), 0); sg = ImageDraw.Draw(sh)
    pad = 60
    sg.polygon([proj(q, sc, ox, oy) for q in [(gx0 - pad, gy0 - pad, 0), (gx1 + pad, gy0 - pad, 0), (gx1 + pad * 3, gy1 + pad * 3, 0), (gx0 - pad, gy1 + pad, 0)]], fill=90)
    sh = sh.filter(ImageFilter.GaussianBlur(28 * S))
    img.paste(Image.new("RGB", (W, H), (120, 105, 85)), (0, 0), sh)
    # 면 목록 (+z 윗면, +x 오른면, +y 앞면)
    faces = []
    for (x, y, z, w, d, h, m) in boxes:
        X, Y, Z = x + w, y + d, z + h
        L = max(w, d, h)
        ax = "x" if L == w else ("y" if L == d else "z")
        bi = len(faces) // 3
        faces.append(((x + X) / 2 + (y + Y) / 2 + Z, [(x, y, Z), (X, y, Z), (X, Y, Z), (x, Y, Z)], m, 1.06, ax, "top", bi))
        faces.append((X + (y + Y) / 2 + (z + Z) / 2, [(X, y, z), (X, Y, z), (X, Y, Z), (X, y, Z)], m, 0.80, ax, "x", bi))
        faces.append(((x + X) / 2 + Y + (z + Z) / 2, [(x, Y, z), (X, Y, z), (X, Y, Z), (x, Y, Z)], m, 0.92, ax, "y", bi))
    # 상자 단위 위상 정렬: A가 B 뒤(어느 축으로든 A 최대 ≤ B 최소)면 A 먼저
    nb = len(boxes)
    def behind(a, b):
        ax0, ay0, az0, aw, ad, ah, _ = a; bx0, by0, bz0, bw, bd, bh, _ = b
        return (ax0 + aw <= bx0 + 0.01) or (ay0 + ad <= by0 + 0.01) or (az0 + ah <= bz0 + 0.01)
    order, done = [], [False] * nb
    for _ in range(nb):
        best = None
        for i in range(nb):
            if done[i]: continue
            if all(done[j] or j == i or not (behind(boxes[i], boxes[j]) is False and behind(boxes[j], boxes[i])) for j in range(nb)):
                best = i; break
        if best is None: best = min((i for i in range(nb) if not done[i]), key=lambda i: sum(boxes[i][:3]))
        done[best] = True; order.append(best)
    rank = {i: r for r, i in enumerate(order)}
    faces = [f + (rank[f[6]],) for f in faces]
    faces.sort(key=lambda f: (f[-1], f[0]))
    faces = [f[:-1] for f in faces]
    for _, quad, m, k, ax, fn, bi in faces:
        base, grain = MAT[m]
        if hl is not None and bi not in hl: base = tuple(int(v * 0.55 + 235 * 0.45) for v in base)
        poly = [proj(q, sc, ox, oy) for q in quad]
        g.polygon(poly, fill=shade(base, k))
        if grain or m in ("osb",):
            lay = Image.new("RGB", (W, H)); lg = ImageDraw.Draw(lay)
            mask = Image.new("L", (W, H), 0); ImageDraw.Draw(mask).polygon(poly, fill=255)
            # 결 방향: 부재의 긴 축
            a, b2, c, d2 = quad
            if m == "osb":
                bb = [min(p[0] for p in poly), min(p[1] for p in poly), max(p[0] for p in poly), max(p[1] for p in poly)]
                lg.rectangle(bb, fill=shade(base, k))
                for _ in range(int((bb[2] - bb[0]) * (bb[3] - bb[1]) / (60 * S * S)) + 5):
                    cx = random.uniform(bb[0], bb[2]); cy = random.uniform(bb[1], bb[3]); r = random.uniform(4, 12) * S
                    lg.ellipse([cx - r, cy - r * 0.5, cx + r, cy + r * 0.5], fill=shade(base, k * random.uniform(0.8, 1.15)))
            else:
                lg.polygon(poly, fill=shade(base, k))
                # 면 위 두 방향 벡터
                u = (quad[1][0] - quad[0][0], quad[1][1] - quad[0][1], quad[1][2] - quad[0][2])
                v = (quad[3][0] - quad[0][0], quad[3][1] - quad[0][1], quad[3][2] - quad[0][2])
                axis = {"x": 0, "y": 1, "z": 2}[ax]
                along, across = (u, v) if abs(u[axis]) >= abs(v[axis]) else (v, u)
                n = max(3, int(math.hypot(*across) / 9) + 2)
                for i in range(n):
                    t = (i + random.uniform(-0.3, 0.3)) / n
                    p1 = [quad[0][j] + across[j] * t for j in range(3)]
                    seg = []
                    for s_ in range(0, 21):
                        tt = s_ / 20
                        wob = math.sin(tt * 6 + i) * 0.012
                        seg.append(proj([p1[j] + along[j] * tt + across[j] * wob for j in range(3)], sc, ox, oy))
                    lg.line(seg, fill=shade(base, k * random.uniform(0.82, 0.95)), width=max(1, int(S * random.uniform(0.8, 1.8))))
            img.paste(lay, (0, 0), mask)
        g.line(poly + [poly[0]], fill=(214, 72, 30) if (hl is not None and bi in hl) else shade(base, k * 0.62), width=S * (2 if (hl is not None and bi in hl) else 1))
    img = img.resize(size, Image.LANCZOS)
    if label:
        dr = ImageDraw.Draw(img)
        try:
            f = ImageFont.truetype("/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc", 30)
            f2 = ImageFont.truetype("/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc", 20)
        except OSError:
            f = f2 = ImageFont.load_default()
        dr.text((40, 34), label, fill=(40, 34, 28), font=f)
        dr.text((40, 76), "완성 모습 그림 · 영진종합목재 www.wwood.co.kr", fill=(120, 108, 92), font=f2)
    if out: save_c(wmark(img), out, 86)
    return img


def rows(n, x0, y0, z, L, wd, gap, th, m, along="x"):
    out = []
    for i in range(n):
        if along == "x": out.append(B(x0, y0 + i * (wd + gap), z, L, wd, th, m))
        else: out.append(B(x0 + i * (wd + gap), y0, z, wd, L, th, m))
    return out


def box_cab(W, D, H, t, m, shelves=(), back="mdf6", top_over=0):
    """옆판 2 + 천판/지판 + 선반 + 뒷판(뒤쪽 y=0)"""
    b = [B(0, 0, 0, t, D, H, m), B(W - t, 0, 0, t, D, H, m), B(t, 0, 0, W - 2 * t, D, t, m), B(t, 0, H - t, W - 2 * t, D, t, m)]
    for z in shelves: b.append(B(t, 6, z, W - 2 * t, D - 6, t, m))
    if back: b.insert(0, B(0, 0, 0, W, 6, H, back))
    return b


def table(L, Wd, H, top_m, leg_m, leg=89, boards=None, frame=True, fm="bangbu"):
    b = []
    for (x, y) in [(0, 0), (L - leg, 0), (0, Wd - leg), (L - leg, Wd - leg)]:
        b.append(B(x, y, 0, leg, leg, H - 25 - (89 if frame else 0) + (89 if frame else 0) - 0, leg_m))
    if frame:
        b += [B(0, 0, H - 25 - 89, L, 38, 89, fm), B(0, Wd - 38, H - 25 - 89, L, 38, 89, fm)]
    b += boards if boards is not None else [B(0, 0, H - 25, L, Wd, 25, top_m)]
    return b


MODELS = {}
# 평상 1800×1200 h400
m = []
for (x, y) in [(0, 0), (1711, 0), (0, 1111), (1711, 1111), (855, 0), (855, 1111)]: m.append(B(x, y, 0, 89, 89, 375, "bangbu"))
m += [B(0, 0, 286, 1800, 38, 89, "bangbu"), B(0, 1162, 286, 1800, 38, 89, "bangbu")]
m += rows(8, 0, 5, 375, 1800, 140, 10, 25, "bangbu")
m += [B(89, 38, 286, 38, 1124, 89, "bangbu"), B(1673, 38, 286, 38, 1124, 89, "bangbu"), B(950, 38, 286, 38, 1124, 89, "bangbu")]
MODELS["pyeongsang"] = ("원목 평상 1800×1200", m)
MODELS["chaekjang"] = ("책장 800×300×1800", box_cab(800, 300, 1800, 18, "misong", shelves=[340, 680, 1020, 1360]))
# 텃밭상자 1200×600×280 + 흙
m = [B(0, 0, 0, 38, 38, 280, "bangbu"), B(1162, 0, 0, 38, 38, 280, "bangbu"), B(0, 562, 0, 38, 38, 280, "bangbu"), B(1162, 562, 0, 38, 38, 280, "bangbu"),
     B(38, 38, 0, 1124, 524, 230, "soil")]
for z in (0, 140):
    m += [B(0, 0, z, 1200, 38, 140, "bangbu"), B(0, 562, z, 1200, 38, 140, "bangbu"), B(0, 38, z, 38, 524, 140, "bangbu"), B(1162, 38, z, 38, 524, 140, "bangbu")]
m += [B(200 + i * 300, 200, 230, 90, 90, 120, "plant") for i in range(3)]
MODELS["tutbat"] = ("텃밭상자 1200×600", m)
# 작은 데크 2400×1800
m = [B(0, 0, 0, 2400, 38, 89, "bangbu"), B(0, 1762, 0, 2400, 38, 89, "bangbu")] + [B(i * 394, 38, 0, 38, 1724, 89, "bangbu") for i in range(7)]
m += rows(15, 0, 0, 89, 1800, 140, 5, 25, "bangbu", along="y")
MODELS["deck"] = ("작은 데크 2400×1800", m)
# 가벽: 스터드 한쪽만 석고보드
m = [B(0, 0, 0, 2400, 89, 38, "gujo"), B(0, 0, 2362, 2400, 89, 38, "gujo")] + [B(i * 394, 0, 38, 38, 89, 2324, "gujo") for i in range(7)]
m += [B(0, 89, 0, 900, 10, 1800, "gyp"), B(0, 89, 1800, 900, 10, 600, "gyp")]
MODELS["gabyeok"] = ("가벽 틀 2400×2400 (석고보드 붙이는 중)", m)
# 벽선반 3단 + 벽
m = [B(0, 0, 0, 1000, 20, 1200, "gyp")]
for z in (250, 600, 950):
    m += [B(150, 20, z - 120, 20, 180, 120, "metal"), B(830, 20, z - 120, 20, 180, 120, "metal"), B(100, 20, z, 800, 200, 18, "misong")]
MODELS["byeokseonban"] = ("벽선반 800×200 3단", m)
# 울타리
m = [B(i * 1800, 0, 0, 89, 89, 1200, "bangbu") for i in range(3)]
m += [B(0, 89, 200, 3689, 38, 89, "bangbu"), B(0, 89, 1000, 3689, 38, 89, "bangbu")]
m += [B(40 + i * 170, 127, 50, 120, 20, 1190, "bangbu") for i in range(21)]
MODELS["ultari"] = ("목재 울타리 3.6m", m)
# 원목 테이블 1200×600 철제다리
m = [B(x, y, 0, 40, 40, 690, "metal") for x, y in [(60, 60), (1100, 60), (60, 500), (1100, 500)]]
m += [B(60, 100, 150, 1080, 400, 30, "rubber"), B(0, 0, 690, 1200, 600, 30, "rubber")]
MODELS["teibeul"] = ("원목 테이블 1200×600", m)
MODELS["sinbaljang"] = ("신발장 900×350×1000", box_cab(900, 350, 1000, 18, "misong", shelves=[190, 380, 570, 760]))
# 벤치
m = [B(x, y, 0, 89, 89, 425, "bangbu") for x, y in [(38, 38), (1373, 38), (38, 313), (1373, 313)]]
m += [B(0, 0, 336, 1500, 38, 89, "bangbu"), B(0, 402, 336, 1500, 38, 89, "bangbu")] + rows(3, 0, 0, 425, 1500, 140, 10, 25, "bangbu")
MODELS["benchi"] = ("원목 벤치 1500", m)
# 침대
m = [B(x, y, 0, 89, 38, 200, "gujo") for x, y in [(40, 40), (1450, 40), (40, 1950), (1450, 1950)]]
m += [B(0, 0, 60, 38, 2040, 140, "gujo"), B(1538, 0, 60, 38, 2040, 140, "gujo"), B(38, 0, 60, 1500, 38, 140, "gujo"), B(38, 2002, 60, 1500, 38, 140, "gujo")]
m += [B(38, 38, 200, 1500, 1964, 18, "hapan"), B(60, 60, 218, 1456, 1920, 220, "gyp")]
m += [B(38, 300 + i * 360, 111, 1500, 38, 89, "gujo") for i in range(5)]
MODELS["chimdae"] = ("평상형 침대 프레임 (퀸)", m)
# 작업대
m = [B(x, y, 0, 38, 89, 812, "gujo") for x, y in [(0, 0), (1762, 0), (0, 511), (1762, 511)]]
m += [B(0, 0, 150, 1800, 38, 89, "gujo"), B(0, 562, 150, 1800, 38, 89, "gujo"), B(38, 38, 239, 1724, 524, 18, "hapan")]
m += [B(0, 0, 723, 1800, 38, 89, "gujo"), B(0, 562, 723, 1800, 38, 89, "gujo"), B(0, 0, 812, 1800, 600, 18, "hapan")]
MODELS["jakeopdae"] = ("목공 작업대 1800×600", m)
MODELS["monitor"] = ("모니터 받침대 600×250", [B(0, 0, 0, 18, 250, 82, "acacia"), B(582, 0, 0, 18, 250, 82, "acacia"), B(0, 0, 82, 600, 250, 18, "acacia")])
# 베란다 선반
m = [B(x, y, 0, 38, 89, 1800, "gujo") for x, y in [(0, 0), (1162, 0), (0, 361), (1162, 361)]]
for z in (100, 600, 1100, 1600):
    m += [B(0, 89, z, 1200, 38, 89, "gujo"), B(0, 323, z, 1200, 38, 89, "gujo"), B(0, 0, z + 89, 1200, 450, 18, "hapan")]
MODELS["beranda"] = ("베란다 수납 선반 4단", m)
# 벽 단열 (다루끼 + 아이소핑크 + 일부 석고)
m = [B(0, 0, 0, 3000, 20, 2400, "gyp"), B(0, 20, 0, 3000, 30, 30, "daru"), B(0, 20, 2370, 3000, 30, 30, "daru")]
m += [B(i * 371, 20, 30, 30, 30, 2340, "daru") for i in range(9)]
m += [B(30 + i * 371, 20, 30, 341, 30, 2340, "pink") for i in range(5)] + [B(0, 50, 0, 1100, 10, 2400, "gyp")]
MODELS["dannyeolbyeok"] = ("벽 단열 — 다루끼 + 아이소핑크 + 석고보드", m)
MODELS["saideu"] = ("사이드테이블 450×400×500", [B(0, 0, 0, 18, 400, 482, "acacia"), B(432, 0, 0, 18, 400, 482, "acacia"), B(18, 0, 80, 414, 400, 18, "acacia"), B(0, 0, 482, 450, 400, 18, "acacia")])
MODELS["hyeongwanbench"] = ("현관 수납 벤치 900", box_cab(900, 350, 450, 18, "misong") )
# 강아지집
m = [B(x, y, 0, 38, 38, 100, "bangbu") for x, y in [(0, 0), (762, 0), (0, 562), (762, 562)]]
m += [B(0, 0, 100, 800, 12, 600, "hapan"), B(0, 12, 100, 12, 576, 600, "hapan"), B(788, 12, 100, 12, 576, 600, "hapan"), B(12, 12, 100, 776, 576, 12, "hapan")]
m += [B(0, 588, 100, 250, 12, 600, "hapan"), B(550, 588, 100, 250, 12, 600, "hapan"), B(250, 588, 500, 300, 12, 200, "hapan")]
m += [B(-50, -50, 700, 900, 700, 12, "hapan")]
MODELS["gaejip"] = ("강아지집 800×600", m)
# 화분대 3단
m = []
for x in (0, 862):
    m += [B(x, 0, 0, 38, 750, 89, "bangbu"), B(x, 0, 0, 38, 89, 900, "bangbu"), B(x, 250, 0, 38, 89, 600, "bangbu"), B(x, 500, 0, 38, 89, 300, "bangbu")]
for i, z in enumerate((900, 600, 300)):
    m += rows(2, 0, i * 250 - 0, z, 900, 120, 10, 25, "bangbu")
    m += [B(150, i * 250 + 30, z + 25, 160, 160, 170, "wood2"), B(500, i * 250 + 30, z + 25, 160, 160, 170, "wood2"), B(170, i * 250 + 50, z + 195, 120, 120, 90, "plant")]
MODELS["hwabundae"] = ("계단식 화분대 3단", m)
MODELS["aichaeksang"] = ("아이 책상 1000×550", [B(0, 0, 0, 18, 550, 582, "acacia"), B(982, 0, 0, 18, 550, 582, "acacia"), B(18, 0, 382, 964, 18, 200, "acacia"), B(0, 0, 582, 1000, 550, 18, "acacia")])
MODELS["geosiljang"] = ("TV 거실장 1500×400", box_cab(1500, 400, 450, 18, "misong") + [B(741, 6, 18, 18, 394, 414, "misong")])
MODELS["seutul"] = ("원목 스툴 300×300", [B(0, 0, 0, 18, 300, 432, "acacia"), B(282, 0, 0, 18, 300, 432, "acacia"), B(18, 110, 120, 264, 18, 80, "acacia"), B(0, 0, 432, 300, 300, 18, "acacia")])
m = [B(x, y, 0, 89, 89, 800, "bangbu") for x, y in [(0, 0), (1111, 0), (0, 511), (1111, 511)]]
m += [B(0, 0, 520, 1200, 38, 280, "bangbu"), B(0, 562, 520, 1200, 38, 280, "bangbu"), B(0, 38, 520, 38, 524, 280, "bangbu"), B(1162, 38, 520, 38, 524, 280, "bangbu"),
      B(38, 38, 520, 1124, 524, 240, "soil")] + [B(200 + i * 300, 200, 760, 90, 90, 120, "plant") for i in range(3)]
MODELS["nopeuntutbat"] = ("다리 달린 텃밭상자", m)
MODELS["haenggeo"] = ("원목 옷걸이 행거 1000", [B(0, 0, 0, 45, 500, 45, "spruce"), B(955, 0, 0, 45, 500, 45, "spruce"), B(0, 228, 45, 45, 45, 1600, "spruce"), B(955, 228, 45, 45, 45, 1600, "spruce"), B(0, 228, 1600, 1000, 45, 45, "spruce")])
m = [B(x, y, 0, 89, 89, 695, "bangbu") for x, y in [(40, 40), (1371, 40), (40, 611), (1371, 611)]]
m += [B(0, 0, 606, 1500, 38, 89, "bangbu"), B(0, 702, 606, 1500, 38, 89, "bangbu")] + rows(5, 0, 0, 695, 1500, 140, 10, 25, "bangbu")
MODELS["yaoeteibeul"] = ("야외 테이블 1500×740", m)
m = [B(0, 0, 0, 1200, 89, 38, "bangbu"), B(0, 400, 0, 1200, 89, 38, "bangbu")] + [B(x, y, 38, 38, 89, 1000, "bangbu") for x, y in [(0, 0), (1162, 0), (0, 400), (1162, 400)]]
m += [B(0, 0, 1000, 1200, 89, 38, "bangbu"), B(0, 400, 1000, 1200, 89, 38, "bangbu")]
for i in range(5):
    for j in range(4): m.append(B(50 + j * 280, 40, 38 + i * 160, 260, 420, 150, "wood2"))
MODELS["jangjak"] = ("장작 보관대 1200", m)
m = [B(0, 0, 0, 1220, 20, 1300, "gyp"), B(0, 20, 100, 1200, 30, 30, "daru"), B(0, 20, 600, 1200, 30, 30, "daru"), B(0, 20, 1100, 1200, 30, 30, "daru"), B(0, 50, 50, 1220, 11, 1200, "osb")]
m += [B(150, 61, 800, 30, 120, 30, "metal"), B(350, 61, 800, 30, 120, 30, "metal"), B(600, 61, 700, 200, 150, 18, "misong"), B(150, 61, 400, 300, 60, 40, "metal")]
MODELS["gongguborad"] = ("공구 정리 벽판 1200×1220", m)
m = []
for (x, z) in [(0, 0), (360, 0), (0, 360), (720, 0)]:
    m += [B(x, 0, z, 350, 6, 350, "mdf6"), B(x, 0, z, 15, 350, 350, "mdf"), B(x + 335, 0, z, 15, 350, 350, "mdf"), B(x + 15, 0, z, 320, 350, 15, "mdf"), B(x + 15, 0, z + 335, 320, 350, 15, "mdf")]
MODELS["cube"] = ("수납 큐브 350 × 4개", m)


# ── 자재 시공법(sigong_data.SG) 그림 ──
SGM = {}
def _wall(W, H, t=100): return [B(0, -t, 0, W, t, H, "conc")]
m = _wall(3000, 2400) + [B(0, 0, 0, 3000, 30, 30, "daru"), B(0, 0, 2370, 3000, 30, 30, "daru")] + [B(i * 424, 0, 30, 30, 30, 2340, "daru") for i in range(8)]
for x in (0, 900, 1800, 2700):
    w = min(900, 3000 - x); m += [B(x, 30, 0, w, 10, 1800, "gyp"), B(x, 30, 1800, w, 10, 600, "gyp")]
m += [B(x - 25, 40, 0, 50, 1, 2400, "putty") for x in (900, 1800, 2700)]
SGM["seokgo-byeok"] = ("석고보드 벽 3.0×2.4m", m, "0:3|3:11|11:19|19:22")
m = [B(0, 0, -100, 3000, 3000, 100, "conc")] + [B(0, 30 + i * 360, 0, 3000, 30, 30, "daru") for i in range(9)]
m += [B(0, i * 100, 30, 3000, 100, 10, "hinoki") for i in range(30)]
m += [B(-20, -20, 40, 3040, 20, 40, "white"), B(-20, 0, 40, 20, 3000, 40, "white")]
SGM["rubaa-cheonjang"] = ("루바 천장 3.0×3.0m (아래에서 본 모습)", m, "0:10|10:12|12:39|39:42")
m = _wall(4000, 2400) + [B(0, 0, 0, 4000, 2, 2400, "wrap")] + [B(i * 440, 2, 0, 38, 38, 2400, "bangbu") for i in range(10)]
m += [B(0, 40, 0, 4000, 10, 60, "metal")] + [B(0, 40 + 0, 40 + i * 200, 4000, 8, min(230, 2400 - 40 - i * 200), "siding") for i in range(12)]
SGM["siding-oebyeok"] = ("외벽 시멘트 사이딩 4.0×2.4m", m, "0:2|2:12|12:14|14:25")
m = [B(0, 0, -40, 3600, 3000, 40, "maru"), B(0, 0, 0, 3600, 20, 2400, "white"), B(0, 0, 0, 20, 3000, 2400, "white")]
m += [B(20, 20, 0, 3580, 9, 90, "wood2"), B(20, 29, 0, 9, 2971, 90, "wood2"), B(20, 20, 2340, 3580, 40, 60, "wood2"), B(20, 60, 2340, 40, 2940, 60, "wood2")]
SGM["molding-georebatgi"] = ("걸레받이·천장 몰딩", m, "0:3|3:5|5:7|*")
m = [B(0, 0, -60, 3600, 3000, 60, "conc"), B(0, -20, 0, 3600, 20, 1200, "white"), B(-20, -20, 0, 20, 3020, 1200, "white")]
for r in range(15):
    off = 0 if r % 2 == 0 else 600; x = -off; k = 0
    while x < 3600:
        L = 1200 if (x + 1200) <= 3600 else 3600 - x
        if x < 0: L = 1200 + x; x = 0
        m.append(B(x, 10 + r * 198, 0, L - 2, 196, 8, "maru")); x += L; k += 1
nb = len(m)
m += [B(0, 0, 8, 3600, 9, 80, "white"), B(0, 9, 8, 9, 2991, 80, "white")]
SGM["gangmaru"] = ("강마루 바닥 시공", m, f"0:3|3:12|12:{nb}|{nb}:{nb + 2}")
m = _wall(3000, 2400)
for p_ in range(3):
    w = 1200 if p_ < 2 else 600
    for j in range(w // 30):
        m.append(B(p_ * 1200 + j * 30, 0, 30, 24, 12, 2340, "tempa")); m.append(B(p_ * 1200 + j * 30 + 24, 0, 30, 6, 6, 2340, "tempa2"))
n1 = 1 + 80; n2 = 1 + 160
m += [B(0, 0, 0, 3000, 18, 30, "wood2"), B(0, 0, 2370, 3000, 18, 30, "wood2")]
SGM["tempa-byeok"] = ("템바보드 포인트 벽", m, f"0|1:{n1}|{n1}:{len(m) - 2}|{len(m) - 2}:{len(m)}")
m = _wall(3600, 2400) + [B(i * 395, 0, 0, 30, 30, 2400, "daru") for i in range(10)]
m += [B(i * 395 + 30, 0, 0, 365, 28, 2400, "pink") for i in range(9)]
m += [B(x, 30, 0, 1200, 9, 2400, "acoustic") for x in (0, 1200, 2400)]
m += [B(0, 39, 0, 3600, 12, 40, "wood2"), B(0, 39, 2360, 3600, 12, 40, "wood2")]
SGM["heumeum-byeok"] = ("흡음 타공판 벽", m, "0:11|11:20|20:22|22:25")
m = [B(0, i * 375, 0, 2400, 38, 89, "bangbu") for i in range(9)]
m += [B(i * 145 - 0, -20, 89, 140, 3040, 20, "hapdeck") for i in range(17)]
m += [B(-40, -60, 69, 40, 3120, 40, "hapdeck"), B(2425, -60, 69, 40, 3120, 40, "hapdeck")]
SGM["hapdeck-sigong"] = ("합성데크 2.4×3.0m", m, "0:9|9:10|10:26|26:28")
m = [B(0, 0, 0, 600, 130, 2400, "gyp"), B(1500, 0, 0, 600, 130, 2400, "gyp"), B(600, 0, 2100, 900, 130, 300, "gyp")]
m += [B(605, -5, 0, 40, 140, 2095, "white"), B(1455, -5, 0, 40, 140, 2095, "white"), B(605, -5, 2055, 890, 140, 40, "white")]
m += [B(600, 20, 0, 5, 90, 2100, "foam"), B(1495, 20, 0, 5, 90, 2100, "foam"), B(600, 20, 2095, 900, 90, 5, "foam")]
m += [B(648, 95, 3, 804, 38, 2048, "white"), B(1380, 133, 1000, 20, 60, 20, "metal")]
SGM["munteul-gyoche"] = ("방문·문틀 교체", m, "0:3|3:6|6:9|9:11")
m = [B(0, 0, 0, 900, 40, 2100, "white"), B(0, 40, 1050, 900, 1, 1050, "wood2"), B(0, 40, 0, 900, 1, 1050, "wood2"), B(780, 41, 1000, 80, 40, 20, "metal")]
SGM["film-sigong"] = ("인테리어 필름 — 문짝", m, "0|0|1|2:4")
m = [B(0, i * 400, 0, 2400, 38, 89, "bangbu") for i in range(9)]
bb = [B(i * 145, -20, 89, 140, 3260, 25, "bangbu") for i in range(17)]
m += bb + [B(i * 145, -20, 114, 140, 3260, 1, "stained") for i in range(17)]
SGM["oilstain"] = ("오일스테인 칠하기 — 데크", m, f"0:26|26:31|31:43|*")
m = _wall(3600, 2400) + [B(i * 395, 0, 0, 30, 30, 2400, "daru") for i in range(10)]
m += [B(0, 30, 0, 1220, 11, 2400, "osb"), B(1223, 30, 0, 1220, 11, 2400, "osb"), B(2446, 30, 0, 1154, 11, 2400, "osb")]
SGM["osb-byeok"] = ("OSB 벽 마감", m, "0:11|11|12|13")
m = [B(0, 0, -60, 3600, 2800, 60, "conc"), B(0, -20, 0, 3600, 20, 1200, "white"), B(-20, -20, 0, 20, 2820, 1200, "white")]
m += [B(0, 0, 0, 3600, 2800, 1, "glue"), B(1800, 0, 1, 6, 2800, 0.5, "metal"), B(0, 1400, 1, 3600, 6, 0.5, "metal")]
n1 = len(m)
for r in range(19):
    yw = min(152, 2800 - r * 152)
    off = (r * 305) % 914; x = 0; L = 914 - off
    while x < 3600:
        L = min(L, 3600 - x); m.append(B(x, r * 152, 2, L - 2, yw - 2, 3, "deco")); x += L; L = 914
n2 = len(m)
m += [B(0, 0, 5, 3600, 9, 90, "white"), B(0, 9, 5, 9, 2791, 90, "white")]
SGM["decotile"] = ("데코타일 방 바닥 3.6×2.8m", m, f"0:3|3:{n1}|{n1}:{n2}|{n2}:{n2 + 2}")

m = _wall(2000, 2300) + [B(0, 0, 0, 2000, 1, 2300, "wproof"), B(0, 1, 0, 2000, 5, 2300, "glue"), B(1000, 6, 0, 4, 0.5, 2300, "metal"), B(0, 6, 303, 2000, 0.5, 4, "metal")]
n1 = len(m)
for r in range(8):
    for c in range(4):
        z, x = r * 303, c * 603
        m.append(B(x, 8, z, min(600, 2000 - x), 10, min(300, 2300 - z), "tilew"))
n2 = len(m)
m += [B(c * 603 - 3, 8, 0, 3, 9, 2300, "grout") for c in (1, 2, 3)] + [B(0, 8, r * 303 - 3, 2000, 9, 3, "grout") for r in range(1, 8)]
m += [B(0, 18, 0, 2000, 6, 10, "white")]
SGM["yoksil-tile"] = ("욕실 벽 타일 2.0×2.3m", m, f"0:2|2:{n1}|{n1}:{n2}|{n2}:{n2 + 11}")

m = [B(0, 0, -60, 3600, 2700, 60, "conc"), B(0, -20, 0, 3600, 20, 900, "white"), B(-20, -20, 0, 20, 2720, 900, "white"), B(0, 0, 0, 3600, 2700, 1, "wrap")]
xs = [0, 405, 810, 1205, 1610, 2015, 2425, 2830, 3235, 3570]
m += [B(x, 0, 1, 30, 2700, 30, "daru") for x in xs]
m += [B(a + 30, 0, 1, b - a - 30, 2700, 30, "pink") for a, b in zip(xs, xs[1:])]
for x0, w, top in [(0, 1218, False), (1220, 1218, True), (2440, 1160, False)]:
    if top: m += [B(x0, 0, 31, w, 258, 11.5, "hapan"), B(x0, 260, 31, w, 2440, 11.5, "hapan")]
    else: m += [B(x0, 0, 31, w, 2438, 11.5, "hapan"), B(x0, 2440, 31, w, 260, 11.5, "hapan")]
SGM["isopink-badak"] = ("아이소핑크 바닥 단열 3.6×2.7m", m, "0:4|4:14|14:23|*")
m = [B(0, 0, -100, 3600, 2700, 100, "conc"), B(0, 0, 0, 30, 2700, 30, "daru"), B(3570, 0, 0, 30, 2700, 30, "daru")]
m += [B(30, y, 0, 3540, 30, 30, "daru") for y in (0, 450, 900, 1350, 1800, 2250, 2670)]
for i, x in enumerate((0, 900, 1800, 2700)):
    a = 1800 if i % 2 == 0 else 900
    m += [B(x + 1, 0, 30, 898, a - 1, 9.5, "gyp"), B(x + 1, a + 1, 30, 898, 2699 - a, 9.5, "gyp")]
m += [B(x - 25, 0, 39.5, 50, 2700, 1, "putty") for x in (900, 1800, 2700)]
m += [B(-20, -20, 30, 3640, 20, 50, "white"), B(-20, 0, 30, 20, 2700, 50, "white")]
SGM["seokgo-cheonjang"] = ("석고보드 천장 3.6×2.7m (아래에서 본 모습)", m, "0:3|3:10|10:18|18:23")
m = [B(0, -100, -30, 2600, 1300, 30, "conc"), B(0, -100, 0, 600, 100, 2400, "conc"), B(1450, -100, 0, 1150, 100, 2400, "conc"), B(600, -100, 2000, 850, 100, 400, "conc"), B(500, 0, 2104, 2100, 1, 4, "metal")]
m += [B(525, 0, 2060, 2050, 38, 89, "gujo")]
m += [B(550, 38, 2080, 2000, 40, 50, "metal"), B(640, 48, 2040, 40, 20, 40, "metal"), B(1370, 48, 2040, 40, 20, 40, "metal"), B(575, 40, 10, 900, 36, 2030, "white")]
m += [B(1490, 30, 0, 50, 56, 8, "metal"), B(610, 76, 900, 25, 15, 250, "metal"), B(525, 80, 2045, 2050, 12, 105, "white")]
SGM["jungmun"] = ("원슬라이딩 중문 개구부 0.85×2.0m", m, "0:5|5:6|6:10|10:13")

m = [B(0, -20, 0, 2000, 19, 1200, "tileb"), B(-20, -20, 0, 19, 1620, 1200, "tileb"), B(-20, -20, -20, 2020, 1620, 19, "tileb"), B(0, 2, 0, 1500, 698, 550, "white")]
m += [B(1500, -1, 300, 500, 1, 3, "gap")] + [B(0, -1, z, 2000, 1, 3, "gap") for z in (600, 900)]
m += [B(x, -1, 550 if x < 1500 else 0, 3, 1, 650 if x < 1500 else 1200, "gap") for x in (300, 600, 900, 1200, 1800)]
m += [B(-1, y, 600, 1, 3, 600, "gap") for y in (300, 600)] + [B(-1, y, 0, 1, 3, 1200, "gap") for y in (900, 1200)] + [B(-1, 700, z, 1, 900, 3, "gap") for z in (300,)] + [B(-1, 0, z, 1, 1600, 3, "gap") for z in (600, 900)]
m += [B(x, 700, -1, 3, 900, 1, "gap") for x in (300, 600, 900, 1200)] + [B(1500, 0, -1, 500, 3, 1, "gap")] + [B(1500, y, -1, 500, 3, 1, "gap") for y in (300, 600)] + [B(0, 1000, -1, 2000, 3, 1, "gap"), B(0, 1300, -1, 2000, 3, 1, "gap"), B(1800, 0, -1, 3, 700, 1, "gap")]
n0 = len(m)
J = [(0, 0, 550, 1500, 12, 12), (0, 12, 550, 12, 690, 12), (0, 702, 0, 1500, 12, 12), (1500, 2, 0, 12, 712, 12), (1512, 0, 0, 488, 12, 12), (0, 714, 0, 12, 886, 12), (0, 0, 562, 12, 12, 638), (1500, 0, 12, 12, 12, 538)]
m += [B(x, y, z, w, d, h, "gap") for x, y, z, w, d, h in [(a, b, c, max(w, 3) if w > 12 else 3, max(d, 3) if d > 12 else 3, 2 if h == 12 else h) for a, b, c, w, d, h in J]]
n1 = len(m)
m += [B(*j, "sil") for j in J]
SGM["silicone-julnun"] = ("욕실 실리콘 다시 하기 — 욕조·바닥 모서리", m, f"0:{n1}|{n0}:{n1}|{n1}:{len(m)}|*")

m = [B(-325, -127, 0, 89, 89, 280, "bangbu"), B(1436, -127, 0, 89, 89, 280, "bangbu"), B(-300, -890, 280, 38, 852, 235, "bangbu"), B(1462, -890, 280, 38, 852, 235, "bangbu"), B(-300, -38, 280, 1800, 38, 235, "bangbu")]
m += [B(-300, 20 - 140 - 145 * i, 515, 1800, 140, 25, "bangbu") for i in range(6)] + [B(-100, 150, -80, 1400, 600, 80, "conc")]
m += [B(38, 430, 0, 543, 89, 38, "bangbu"), B(619, 430, 0, 543, 89, 38, "bangbu")] + [B(x, 468, 38, 12, 12, 8, "metal") for x in (120, 480, 700, 1060)]
SX = (0, 581, 1162)
for x in SX: m += [B(x, 0, 120, 38, 95, 215, "bangbu"), B(x, 95, 60, 38, 95, 275, "bangbu"), B(x, 190, 0, 38, 90, 335, "bangbu"), B(x, 280, 0, 38, 280, 155, "bangbu")]
for x in SX: m += [B(x + 38, 0, 283, 50, 3, 50, "metal"), B(x + 38, 3, 283, 3, 47, 50, "metal")] if x < 1162 else [B(x - 50, 0, 283, 50, 3, 50, "metal"), B(x - 3, 3, 283, 3, 47, 50, "metal")]
m += [B(38, 0, 150, 543, 38, 89, "bangbu"), B(619, 0, 150, 543, 38, 89, "bangbu")]
m += [B(0, y, z, 1200, 140, 25, "bangbu") for y, z in ((0, 335), (145, 335), (280, 155), (425, 155))]
SGM["deck-gyedan"] = ("방부목 데크 계단 폭 1.2m · 높이 0.54m (3단)", m, "0:18|18:30|30:38|38:42")

FX = [i * 455 for i in range(8)] + [3555]
m = _wall(3600, 2700) + [B(0, 0, 0, 3600, 2, 2700, "wrap")] + [B(x, 2, 0, 45, 20, 2700, "metal") for x in FX]
m += [B(0, 22, 0, 3600, 5, 60, "metal")]
RZ = [50 + i * 455 for i in range(6)]
def _row(z, j): h = min(455, 2700 - z); return [B(0, 27, z, j - 5, 16, h, "ceramic"), B(j + 5, 27, z, 3595 - j, 16, h, "ceramic")]
m += _row(RZ[0], 2730) + [B(x + 5, 27, RZ[0] + 440, 35, 12, 30, "white") for x in FX]
for k in range(1, 6): m += _row(RZ[k], 2730 if k % 2 == 0 else 910)
m += [B(-10, 22, 2700, 3620, 40, 20, "metal")] + [B((2730 if k % 2 == 0 else 910) - 5, 40, RZ[k], 10, 4, min(455, 2700 - RZ[k]), "seal") for k in range(6)]
SGM["ceramic-siding"] = ("외벽 세라믹사이딩(V16) 3.6×2.7m", m, "0:11|11:12|12:23|23:40")

BX = [0, 600, 1200, 1800, 2400, 2962]
m = _wall(3000, 2400) + [B(0, 0, 0, 3000, 2, 2400, "wrap")] + [B(x, 2, 0, 38, 38, 2400, "bangbu") for x in BX]
m += [B(0, 40, 0, 3000, 6, 40, "metal"), B(-20, 40, 2380, 3040, 22, 20, "msid"), B(-20, 40, 0, 20, 22, 2380, "msid"), B(3000, 40, 0, 20, 22, 2380, "msid")]
MZ = [30 + i * 380 for i in range(7)]
m += [B(5, 46, MZ[0], 2990, 16, 380, "msid")] + [B(x + 13, 62, MZ[0] + 362, 12, 1, 12, "metal") for x in BX]
m += [B(5, 46, z, 2990, 16, min(380, 2380 - z), "msid") for z in MZ[1:]] + [B(5, 62, z - 22, 2990, 3, 26, "msid") for z in MZ[1:]]
SGM["metal-siding"] = ("외벽 메탈사이딩 3.0×2.4m", m, "0:8|8:12|12:19|19:31")

PX = [0, 1170, 2340, 3511]
m = [B(0, -38, -210, 3600, 38, 185, "bangbu")] + [B(x, -1200, -210, 38, 1162, 185, "bangbu") for x in (0, 1181, 2381, 3562)]
m += [B(0, 5 - 145 * (i + 1), -25, 3600, 140, 25, "bangbu") for i in range(8)]
m += [B(x, 0, -210, 89, 89, 1110, "bangbu") for x in PX] + [B(x + 35, 89, z, 20, 4, 20, "metal") for x in PX for z in (-170, -90)]
m += [B(0, 89, 100, 3600, 38, 89, "bangbu"), B(0, 89, 811, 3600, 38, 89, "bangbu")]
m += [B(i * 137, 127, 50, 38, 38, 850, "bangbu") for i in range(27)]
m += [B(-20, 25, 900, 3640, 140, 38, "bangbu")]
SGM["deck-nangan"] = ("방부목 데크 난간 3.6m · 높이 0.94m", m, "0:25|25:27|27:54|54:55")


m = [B(-400, 0, -300, 2050, 400, 300, "soil")] + [B(-400, -400 * k - 400, -300, 2050, 400, 150 * k + 200, "soil") for k in range(4)] + [B(-400, -2000, -300, 2050, 400, 900, "soil")]
m += [B(x, -400 * k - 400, -300, 400, 400, 150 * k + 450, "soil") for k in range(4) for x in (-400, 1250)]
m += [B(-400, 0, 0, 2050, 400, 20, "plant"), B(-400, -2000, 600, 2050, 400, 20, "plant")] + [B(x, -400 * k - 400, 150 * k + 150, 400, 400, 20, "plant") for k in range(4) for x in (-400, 1250)]
m += [B(0, -400 * k - 400, 150 * k - 100, 1250, 400, 100, "grav") for k in range(4)]
m += [B(0, -400 * k - 240, 150 * k, 1250, 240, 150, "chimmok") for k in range(4)]
m += [B(x - 8, -400 * k - 128, 150 * k + 148, 16, 16, 3, "metal") for k in range(4) for x in (200, 1050)]
m += [B(0, -400 * k - 400, 150 * k, 1250, 160, 100, "soil") for k in range(4)] + [B(0, -400 * k - 400, 150 * k + 100, 1250, 160, 50, "grav") for k in range(4)]
SGM["chimmok-gyedan"] = ("침목 조경 계단 폭 1.25m · 높이 0.6m (4단)", m, "0:28|28:32|32:40|40:48")
m = [B(0, 0, -30, 3600, 2700, 30, "maru"), B(0, -20, -30, 3600, 20, 1200, "white"), B(-20, -20, -30, 20, 2720, 1200, "white")]
m += [B(x, y, 0, 14, 14, 1, "metal") for (x, y) in ((600, 400), (1500, 900), (2400, 1700), (900, 2200), (3000, 600), (2000, 2400))]
for (y0, w, cuts) in ((5, 1220, (2440,)), (1228, 1220, (1280,)), (2451, 244, (2440,))):
    xs = [5] + [5 + c + 3 for c in cuts] + [3598]
    m += [B(xs[i], y0, 0, xs[i + 1] - xs[i] - 3, w, 11.5, "hapan") for i in range(len(xs) - 1)]
m += [B(x, y, 11.5, 12, 12, 1, "metal") for x in range(150, 3600, 300) for y in range(150, 2700, 300)]
m += [B(5, 1203, 12.5, 3590, 50, 1, "putty"), B(5, 2426, 12.5, 3590, 50, 1, "putty"), B(2422, 5, 12.5, 50, 1220, 1, "putty"), B(1268, 1228, 12.5, 50, 1220, 1, "putty"), B(2422, 2451, 12.5, 50, 244, 1, "putty")]
m += [B(5, 5, 13.5, 3590, 1500, 2, "deco"), B(0, 0, 11.5, 3600, 9, 80, "wood2"), B(0, 9, 11.5, 9, 2691, 80, "wood2")]
SGM["hapan-badak-deotbang"] = ("합판 바닥 덧방 3.6×2.7m (11.5mm)", m, "0:9|9:13|13:123|*")

m = _wall(3600, 2400) + [B(0, 0, 0, 3600, 30, 30, "daru"), B(0, 0, 2370, 3600, 30, 30, "daru")] + [B(i * 396, 0, 30, 30, 30, 2340, "daru") for i in range(10)]
m += [B(0, 30, 0, 3600, 3, 25, "minus"), B(0, 30, 2375, 3600, 3, 25, "minus")]
for k, x in enumerate((0, 900, 1800, 2700)):
    lo = 1800 if k % 2 == 0 else 550
    m += [B(x, 30, 25, 900, 9.5, lo, "gyp"), B(x, 30, 25 + lo, 900, 9.5, 2350 - lo, "gyp")]
m += [B(x - 25, 39.5, 25, 50, 1, 2350, "putty") for x in (900, 1800, 2700)]
SGM["minus-molding-sigong"] = ("마이너스 몰딩 벽 3.6×2.4m (천장·바닥 그림자 홈)", m, "0:13|13:15|15:23|23:26")
m = _wall(3600, 2300) + [B(0, 0, z, 3600, 30, 30, "daru") for z in (0, 378, 756, 1134, 1512, 1890, 2270)]
m += [B(i * 110, 30, 10, min(110, 3600 - i * 110), 12, 2280, "spruce") for i in range(33)]
m += [B(0, 42, 0, 3600, 13, 70, "hinoki"), B(0, 42, 2230, 3600, 13, 70, "hinoki")]
SGM["ruba-byeok"] = ("루바 벽 3.6×2.3m (스프러스 세로 붙이기)", m, "0:8|8:18|18:41|41:43")
m = _wall(3600, 2400)
for x0 in (0, 900, 1800, 2700):
    m += [B(x0 + 50, 0, 100, 30, 8, 2200, "foam"), B(x0 + 820, 0, 100, 30, 8, 2200, "foam"), B(x0 + 50, 0, 100, 800, 8, 30, "foam"), B(x0 + 50, 0, 2270, 800, 8, 30, "foam")]
    m += [B(x0 + 430, 0, z, 40, 8, 40, "foam") for z in (600, 1200, 1800)]
m += [B(x, 8, 0, 900, 13, 2400, "ebod") for x in (0, 900, 1800, 2700)]
m += [B(x - 50, 21, 0, 100, 1, 2400, "putty") for x in (900, 1800, 2700)]
m += [B(0, 22, 0, 1060, 1, 2400, "wpaper"), B(1060, 22, 0, 1060, 1, 2400, "wpaper")]
SGM["ebod-dobae"] = ("이보드 단열 벽 3.6×2.4m (13T, 도배 바탕)", m, "0|1:29|29:33|33:38")
PX = [0, 1170, 2340, 3511]
FX = [x + 44.5 - 150 for x in PX]
SXg = [-400] + [v for f in FX for v in (f, f + 300)] + [3900]
m = [B(SXg[2 * i], -105.5, -450, SXg[2 * i + 1] - SXg[2 * i], 300, 450, "soil") for i in range(5)] + [B(-400, -600, -450, 4300, 494.5, 450, "soil")]
m += [B(f, -105.5, -450, 300, 300, 480, "conc") for f in FX]
m += [B(x - 10, -10, 30, 109, 109, 6, "metal") for x in PX] + [B(x - 5, 10, 36, 5, 69, 150, "metal") for x in PX] + [B(x + 89, 10, 36, 5, 69, 150, "metal") for x in PX]
m += [B(x, 0, 36, 89, 89, 1200, "bangbu") for x in PX]
m += [B(0, 89, 250, 3600, 38, 89, "bangbu"), B(0, 89, 950, 3600, 38, 89, "bangbu")]
m += [B(i * 125, 127, 120, 95, 15, 1100, "bangbu") for i in range(29)]
SGM["bangbu-ultari"] = ("방부목 울타리 3.6m · 높이 1.2m (콘크리트 기초)", m, "0:10|10:26|26:28|28:57")
_ps = 300 / 2111
def _rz(y): return 2540 - _ps * (y - 44)
m = [B(x, y, 0, 89, 89, h, "bangbu") for x in (0, 3511) for y, h in ((0, 2400), (2111, 2100))]
m += [B(0, 25, 2400, 3600, 38, 140, "bangbu"), B(0, 2136, 2100, 3600, 38, 140, "bangbu")]
_RX = [0, 591, 1201, 1811, 2421, 3001, 3562]
_SEG = [-50 + 100 * i for i in range(24)]
m += [B(x, y, _rz(y + 100), 38, 100, 89, "bangbu") for x in _RX for y in _SEG]
_SH = [(0, 1220), (1220, 2440), (2440, 3600)]
for a, b in _SH:
    m += [B(a, y, _rz(y + 100) + 89, b - a, 100, 10, "pc") for y in _SEG]
m += [B(x - 20, y, _rz(y + 100) + 99, 40, 100, 6, "pcbar") for x in (1220, 2440) for y in _SEG]
m += [B(0, -70, _rz(-50) + 79, 3600, 20, 30, "pcbar"), B(0, 2350, _rz(2350) + 79, 3600, 20, 30, "pcbar")]
m += [B(-15, y, _rz(y + 100) + 84, 15, 100, 20, "pcbar") for y in _SEG] + [B(3600, y, _rz(y + 100) + 84, 15, 100, 20, "pcbar") for y in _SEG]
SGM["polycarbo-jibung"] = ("폴리카보네이트 온실 지붕 3.6×2.4m (복층 10T)", m, "0:174|174:198|198:294|294:344")
m = [B(0, -200, 0, 450, 200, 2400, "conc"), B(1950, -200, 0, 450, 200, 2400, "conc"), B(450, -200, 0, 1500, 200, 800, "conc"), B(450, -200, 2000, 1500, 200, 400, "conc")]
m += [B(470, -170, 820, 1460, 150, 60, "white"), B(470, -170, 1920, 1460, 150, 60, "white"), B(470, -170, 880, 60, 150, 1040, "white"), B(1870, -170, 880, 60, 150, 1040, "white"), B(530, -100, 880, 1340, 10, 1040, "pc")]
m += [B(450, -150, 800, 1500, 150, 20, "foam"), B(450, -150, 820, 20, 150, 1160, "foam"), B(1930, -150, 820, 20, 150, 1160, "foam")]
m += [B(425, 0, 780, 1550, 30, 60, "foam"), B(425, 0, 840, 60, 30, 1130, "foam"), B(1915, 0, 840, 60, 30, 1130, "foam")]
m += [B(450, -150, 1980, 1500, 150, 20, "foam"), B(425, 0, 1960, 1550, 30, 60, "foam")]
m += [B(395, 30, 750, 1610, 12, 90, "white"), B(395, 30, 1960, 1610, 12, 90, "white"), B(395, 30, 840, 90, 12, 1120, "white"), B(1915, 30, 840, 90, 12, 1120, "white")]
SGM["uretan-foam"] = ("창틀 둘레 우레탄폼 틈 메우기 — 창 1.5×1.2m", m, "0:9|9:15|15:17|17:21")
m = [B(0, 0, 0, 600, 130, 2400, "wpaper"), B(1500, 0, 0, 600, 130, 2400, "wpaper"), B(600, 0, 2100, 900, 130, 300, "wpaper")]
m += [B(600, 0, 0, 40, 130, 2100, "wood2"), B(1460, 0, 0, 40, 130, 2100, "wood2"), B(640, 0, 2060, 820, 130, 40, "wood2")]
m += [B(540, 130, 0, 100, 15, 2160, "wood2"), B(1460, 130, 0, 100, 15, 2160, "wood2"), B(640, 130, 2100, 820, 15, 60, "wood2")]
m += [B(570, 145, 900, 30, 1, 40, "putty"), B(1500, 145, 1400, 30, 1, 30, "putty"), B(900, 145, 2120, 50, 1, 20, "putty")]
m += [B(540, 145, 0, 100, 1, 2160, "glue"), B(1460, 145, 0, 100, 1, 2160, "glue"), B(640, 145, 2100, 820, 1, 60, "glue"), B(640, 0, 0, 1, 145, 2060, "glue"), B(1459, 0, 0, 1, 145, 2060, "glue"), B(640, 0, 2059, 820, 145, 1, "glue")]
m += [B(538, 146, 0, 104, 2, 2162, "white"), B(1458, 146, 0, 104, 2, 2162, "white"), B(640, 146, 2100, 820, 2, 62, "white"), B(641, 0, 0, 2, 146, 2059, "white"), B(1457, 0, 0, 2, 146, 2059, "white"), B(640, 0, 2057, 820, 146, 2, "white")]
m += [B(538, 148, 0, 2, 4, 2162, "sil"), B(1560, 148, 0, 2, 4, 2162, "sil")]
m += [B(645, 40, 5, 810, 40, 2050, "stained"), B(1380, 80, 1000, 60, 40, 20, "metal")]
SGM["munteul-film"] = ("문틀 필름 리폼 — 방문틀 900×2100", m, "0:12|12:18|18:24|24:28")
m = [B(0, 6, 0, 18, 554, 820, "gyp"), B(2382, 6, 0, 18, 554, 820, "gyp"), B(791, 6, 118, 18, 554, 702, "gyp"), B(1591, 6, 118, 18, 554, 702, "gyp")]
m += [B(18, 6, 100, 2364, 554, 18, "gyp"), B(0, 0, 0, 2400, 6, 820, "mdf6"), B(18, 520, 0, 2364, 18, 100, "gyp"), B(0, 0, 820, 2400, 600, 30, "stone")]
m += [B(x, 500, z, 12, 40, 40, "metal") for x in (18, 779, 809, 1579, 1609, 2370) for z in (200, 680)]
m += [B(i * 400.6, 560, 102, 397, 15, 715, "white") for i in range(6)]
m += [B(i * 400.6 + (327 if i % 2 == 0 else 50), 575, 620, 20, 20, 150, "metal") for i in range(6)]
SGM["sinkdae-munjjak"] = ("싱크대 하부장 문짝 교체 — 폭 2400 문짝 6장", m, "0:8|8:20|20:26|26:32")
m = _wall(3600, 2400) + [B(x, 0, z, 900, 10, h, "gyp") for x in (0, 900, 1800, 2700) for z, h in ((0, 1800), (1800, 600))]
m += [B(x - 25, 10, 0, 50, 1, 2400, "mesh") for x in (900, 1800, 2700)] + [B(0, 10, 1775, 3600, 1, 50, "mesh")]
m += [B(0, 11, 0, 3600, 2, 2400, "putty"), B(0, 13, 0, 3600, 2, 2400, "paint")]
SGM["seokgo-peinteu"] = ("석고보드 벽 퍼티·페인트 마감 3.6×2.4m", m, "0:9|9:13|13|14")
_ps2 = 300 / 2111
def _rz2(y): return 2540 - _ps2 * (y - 44)
m = [B(x, y, 0, 89, 89, h, "bangbu") for x in (0, 3511) for y, h in ((0, 2400), (2111, 2100))]
m += [B(0, 25, 2400, 3600, 38, 140, "bangbu"), B(0, 2136, 2100, 3600, 38, 140, "bangbu")]
_RX2 = [0, 400, 800, 1200, 1600, 2000, 2400, 2800, 3200, 3562]
_SEG2 = [-50 + 100 * i for i in range(24)]
m += [B(x, y, _rz2(y + 100), 38, 100, 89, "bangbu") for x in _RX2 for y in _SEG2]
m += [B(0, y, _rz2(y + 100) + 89, 3600, 100, 11, "osb") for y in _SEG2]
_n1 = len(m)
m += [B(0, y, _rz2(y + 100) + 100, 3600, 100, 2, "wrap2") for y in _SEG2]
m += [B(0, 2350, _rz2(2350) + 70, 3600, 25, 45, "metal")] + [B(xx, y, _rz2(y + 100) + 90, 12, 100, 30, "metal") for xx in (-12, 3600) for y in _SEG2]
_n2 = len(m)
m += [B(-8, y, _rz2(y + 100) + 102, 3616, 100, 7, "shingle" if (i // 2) % 2 == 0 else "shingle2") for i, y in enumerate(_SEG2[1:])]
_n3 = len(m)
m += [B(-8, -50, _rz2(50) + 102, 3616, 100, 9, "shingle2"), B(-12, -75, _rz2(50) + 92, 3624, 25, 60, "metal")]
SGM["shingle-jibung"] = ("아스팔트 슁글 외쪽 지붕 3.6×2.4m (OSB·방수시트·슁글)", m, f"0:{_n1}|{_n1}:{_n2}|{_n2}:{_n3}|{_n3}:{len(m)}")
DPX, DPY = [0, 1170, 2340, 3511], [0, 1156, 2311]
m = [B(x - 55, y - 55, 0, 200, 200, 150, "conc") for y in DPY for x in DPX]
m += [B(x - 5, y - 5, 150, 99, 99, 6, "metal") for y in DPY for x in DPX]
m += [B(x, y, 156, 89, 89, 164, "bangbu") for y in DPY for x in DPX]
m += [B(0, y + 25, 320, 3600, 38, 140, "bangbu") for y in DPY]
m += [B(i * 395, 0, 460, 38, 2400, 140, "bangbu") for i in range(10)]
m += [B(0, i * 123, 600, 3600, 120 if i < 19 else 63, 20, "bangbu") for i in range(20)]
SGM["bangbu-deck"] = ("방부목 데크 3.6×2.4m · 높이 약 0.62m", m, "0:36|36:39|39:49|49:69")
m = [B(-100, -600, -60, 3200, 1300, 60, "conc"), B(-100, -600, 0, 100, 1300, 2440, "conc"), B(0, -100, 2400, 3000, 289, 40, "conc")]
m += [B(0, 0, 0, 3000, 89, 38, "gujo"), B(0, 0, 2362, 3000, 89, 38, "gujo")]
_sx = [0] + [i * 450 - 19 for i in range(1, 7)] + [2962]
m += [B(x, 0, 38, 38, 89, 2324, "gujo") for x in _sx]
m += [B(a + 38, 0, 1781, b - a - 38, 89, 38, "gujo") for a, b in zip(_sx, _sx[1:])]
for a, b in zip(_sx, _sx[1:]):
    m += [B(a + 38, 20, 38, b - a - 38, 50, 1743, "gwool"), B(a + 38, 20, 1819, b - a - 38, 50, 543, "gwool")]
for x in (0, 900, 1800, 2700):
    w = min(900, 3000 - x); m += [B(x, -9.5, 0, w, 9.5, 1800, "gyp"), B(x, -9.5, 1800, w, 9.5, 600, "gyp")]
for x in (0, 900, 1800, 2700):
    w = min(900, 3000 - x); m += [B(x, 89, 0, w, 9.5, 1800, "gyp"), B(x, 89, 1800, w, 9.5, 600, "gyp")]
m += [B(x - 25, 98.5, 0, 50, 1, 2400, "putty") for x in (900, 1800, 2700)] + [B(0, 98.5, 1775, 3000, 1, 50, "putty")]
SGM["gabyeok-sigong"] = ("구조목 2×4 가벽 3.0×2.4m (양면 석고보드·속 글라스울)", m, "0:5|5:20|20:42|42:54")
m = _wall(3000, 2400) + [B(-100, -100, -60, 3200, 900, 60, "conc"), B(0, 28, 0, 3000, 3, 1, "metal")]
m += [B(110 + 300 * i, 0, 110 + 300 * j, 80, 20, 80, "glue") for j in range(8) for i in range(10)]
m += [B(x + 100, 20, 0, min(900, 3000 - x) - 200, 9.5, 10, "daru") for x in (0, 900, 1800, 2700)]
for k, x in enumerate((0, 900, 1800, 2700)):
    w = min(900, 3000 - x); h1 = 1800 if k % 2 == 0 else 590
    m += [B(x, 20, 10, w, 9.5, h1, "gyp"), B(x, 20, 10 + h1, w, 9.5, 2390 - h1, "gyp")]
m += [B(x - 25, 29.5, 10, 50, 1, 2390, "putty") for x in (900, 1800, 2700)]
m += [B(x, 29.5, (1810 if k % 2 == 0 else 600) - 25, min(900, 3000 - x), 1, 50, "putty") for k, x in enumerate((0, 900, 1800, 2700))]
SGM["seokgo-bondeu"] = ("석고보드 본드 떠붙이기 벽 3.0×2.4m (콘크리트 벽)", m, "0:3|3:83|83:95|95:102")
xs = [0, 450, 900, 1350, 1800, 2250, 2700, 3150, 3570]
m = _wall(3600, 2400) + [B(0, 0, 0, 3600, 30, 30, "daru"), B(0, 0, 2370, 3600, 30, 30, "daru")] + [B(x, 0, 30, 30, 30, 2340, "daru") for x in xs]
m += [B(a + 30, 0, 30, b - a - 30, 30, 2340, "pink") for a, b in zip(xs, xs[1:])] + [B(0, 30, 1100, 3600, 1, 1300, "wrap")]
for k, x in enumerate((0, 900, 1800, 2700)):
    lo = 1800 if k % 2 == 0 else 600
    m += [B(x, 31, 0, 900, 9.5, lo, "gyp"), B(x, 31, lo, 900, 9.5, 2400 - lo, "gyp")]
m += [B(x - 25, 40.5, 0, 50, 1, 2400, "putty") for x in (900, 1800, 2700)]
SGM["isopink-byeok"] = ("아이소핑크 벽 단열 3.6×2.4m (다루끼·30T·석고보드)", m, "0:1|1:12|12:21|21:32")
m = [B(0, 0, -30, 3600, 620, 30, "hapan"), B(0, -150, -30, 3600, 150, 700, "siding"), B(0, 620, -30, 3600, 30, 180, "wood2")]
m += [B(0, y, 0, 3600, 38, 38, "bangbu") for y in (0, 291, 582)]
m += [B(0, 0, 38, 3600, 24, 14, "white"), B(0, 596, 38, 3600, 24, 14, "white"), B(0, 24, 38, 20, 572, 14, "white"), B(3580, 24, 38, 20, 572, 14, "white")]
m += [B(20 + i * 296.7 + 2, 14, 40, 292.7, 592, 9, "soffit") for i in range(12)]
m += [B(0, -3, 0, 3600, 3, 50, "sil"), B(0, 620, 150, 3600, 4, 4, "sil")]
SGM["soffit-cheoma"] = ("처마 PVC 소핏 3.6×0.6m (아래에서 본 모습)", m, "0:6|6:10|10:22|22:24")
m = [B(0, -1000, 190 * i, 850, 1000 - 250 * i, 190, "conc") for i in range(4)]
for i in range(4):
    zl = 190 * i + (30 if i else 0)
    m += [B(0, -250 * i, zl, 850, 12, 190 * (i + 1) - zl, "misong"), B(0, -250 * (i + 1), 190 * (i + 1), 850, 282, 30, "lauan")]
m += [B(25, -250 * i - 8, 190 * (i + 1) + 30, 800, 40, 3, "metal") for i in range(4)]
SGM["gyedan-ripom"] = ("실내 계단 리폼 폭 850 (4단 부분)", m, "0:4|4:8|8:12|12:16")
m = [B(-100, -100, -100, 3100, 760, 100, "conc"), B(0, -100, 0, 3000, 100, 700, "conc"), B(-100, -100, 0, 100, 760, 700, "conc"), B(400, 0, 320, 2200, 4, 380, "pc"), B(0, 150, 0, 3000, 4, 1, "metal")]
m += [B(0, 81, 0, 3000, 60, 30, "daru"), B(0, 81, 120, 3000, 60, 30, "daru")] + [B(x, 81, 30, 30, 60, 90, "daru") for x in (0, 2425, 2970)]
m += [B(0, 141, 0, 2440, 9, 150, "mdf"), B(2440, 141, 0, 560, 9, 150, "mdf")]
m += [B(0, 150, 0, 3000, 1, 151, "white"), B(0, 141, 150, 3000, 10, 1, "white"), B(0, 40, 0, 3000, 25, 15, "metal"), B(0, 44, 15, 3000, 8, 640, "wpaper"), B(0, 151, 0, 3000, 3, 3, "sil")]
SGM["keoteun-box"] = ("커튼박스 폭 3.0m · 깊이 150 · 높이 150 (위아래 뒤집어 본 모습)", m, "0:5|5:10|10:12|12:17")
m = [B(-100, -100, -200, 6200, 340, 200, "conc"), B(0, 0, 0, 6000, 140, 38, "gujo"), B(0, 0, 2362, 6000, 140, 38, "gujo")]
for x in list(range(0, 5962, 406)) + [5962]:
    if x + 38 > 2402 and x < 3678:
        m += [B(x, 0, 38, 38, 140, 824, "gujo"), B(x, 0, 2250, 38, 140, 112, "gujo")]
    else:
        m += [B(x, 0, 38, 38, 140, 2324, "gujo")]
m += [B(2402, 0, 38, 38, 140, 2324, "gujo"), B(3640, 0, 38, 38, 140, 2324, "gujo"), B(2440, 0, 862, 1200, 140, 38, "gujo"), B(2440, 0, 2100, 1200, 140, 150, "gujo")]
n1 = len(m)
for k, x in enumerate((0, 1220, 2440, 3660, 4880)):
    w = min(1217, 6000 - x)
    if k == 2:
        m += [B(x, 140, 0, w, 11, 900, "osb"), B(x, 140, 2100, w, 11, 300, "osb"), B(3640, 140, 900, x + w - 3640, 11, 1200, "osb")]
    else:
        m += [B(x, 140, 0, w, 11, 2400, "osb")]
n2 = len(m)
m += [B(0, 151, -50, 6000, 1, 950, "wrap"), B(0, 151, 900, 2440, 1, 550, "wrap"), B(3640, 151, 900, 2360, 1, 550, "wrap")]
m += [B(0, 152, 1300, 2440, 1, 1100, "wrap"), B(3640, 152, 1300, 2360, 1, 1100, "wrap"), B(2440, 152, 2100, 1200, 1, 300, "wrap")]
n3 = len(m)
m += [B(0, 153, 1270, 2390, 1, 60, "tapeb"), B(3690, 153, 1270, 2310, 1, 60, "tapeb")]
m += [B(2390, 154, 850, 1300, 1, 50, "butyl"), B(2390, 154, 850, 50, 1, 1300, "butyl"), B(3640, 154, 850, 50, 1, 1300, "butyl"), B(2390, 155, 2100, 1300, 1, 50, "butyl")]
SGM["osb-tairap-oebyeok"] = ("목조 외벽 6.0×2.4m · 창 1.2×1.2m (OSB 11.1mm + 타이랩)", m, "0:%d|%d:%d|%d:%d|%d:%d" % (n1, n1, n2, n2, n3, n3, len(m)))
xs = [0, 450, 900, 1350, 1800, 2250, 2700, 2970]
m = _wall(3000, 2400) + [B(0, 10, 0, 3000, 60, 30, "daru"), B(0, 10, 2370, 3000, 60, 30, "daru")] + [B(x, 10, 30, 30, 60, 2340, "daru") for x in xs]
m += [B(a + 30, 10, 30, b - a - 30, 50, 2340, "gwool") for a, b in zip(xs, xs[1:])]
for x in (0, 900, 1800, 2700):
    w = min(900, 3000 - x); m += [B(x, 70, 0, w, 9.5, 1800, "gyp"), B(x, 70, 1800, w, 9.5, 600, "gyp")]
for x, w in ((0, 450), (450, 900), (1350, 900), (2250, 750)):
    m += [B(x, 79.5, 0, w, 9.5, 600, "gyp"), B(x, 79.5, 600, w, 9.5, 1800, "gyp")]
m += [B(x - 25, 89, 0, 50, 1, 2400, "putty") for x in (450, 1350, 2250)] + [B(0, 89, 575, 3000, 1, 50, "putty")]
SGM["bangeum-byeok"] = ("석고보드 2겹 방음벽 3.0×2.4m (띄운 다루끼 틀·글라스울 50T)", m, "0:1|1:11|11:26|26:38")
m = [B(x, y, 0, 45, 45, 1500, "spruce") for x, y in [(0, 0), (755, 0), (0, 255), (755, 255)]]
m += [B(45, 0, z, 710, 45, 45, "spruce") for z in (100, 460, 820, 1180, 1455)] + [B(45, 255, z, 710, 45, 45, "spruce") for z in (100, 460, 820, 1180, 1455)]
m += [B(45, 0, z + 45, 710, 300, 18, "misong") for z in (100, 460, 820, 1180)]
MODELS["sadariseonban"] = ("원목 사다리 선반 800×300×1500", m)
m = [B(0, 0, 0, 18, 600, 870, "misong"), B(1182, 0, 0, 18, 600, 870, "misong"), B(18, 582, 0, 1164, 18, 60, "misong"), B(18, 6, 0, 1164, 18, 60, "misong"),
     B(18, 6, 60, 1164, 594, 18, "misong"), B(18, 6, 450, 1164, 594, 18, "misong"), B(18, 0, 0, 1164, 6, 870, "mdf6"), B(0, 0, 870, 1200, 600, 30, "rubber")]
MODELS["aillaendeu"] = ("아일랜드 작업대 1200×600×900", m)
m = [B(0, 0, 0, 18, 350, 400, "misong"), B(382, 0, 0, 18, 350, 400, "misong"), B(18, 0, 0, 364, 18, 100, "misong"), B(18, 0, 182, 364, 350, 18, "misong"), B(18, 0, 382, 364, 175, 18, "misong")]
MODELS["balpan"] = ("2단 원목 발판 400×350×400", m)
m = [B(0, 0, 0, 1050, 400, 18, "misong"), B(0, 0, 18, 1050, 6, 682, "mdf6")] + [B(x, 6, 18, 18, 394, 682, "misong") for x in (0, 344, 688, 1032)]
MODELS["bunrisugeo"] = ("3칸 분리수거함 1050×400×700", m)
m = [B(0, 0, 0, 600, 600, 18, "misong"), B(0, 0, 18, 45, 45, 800, "spruce"), B(555, 555, 18, 45, 45, 400, "spruce"), B(300, 300, 418, 300, 300, 18, "misong"),
     B(0, 0, 818, 300, 300, 18, "misong"), B(0, 0, 836, 45, 45, 382, "spruce"), B(0, 0, 1218, 300, 300, 18, "misong")]
MODELS["kaetower"] = ("원목 캣타워 600×600×1240", m)
m = [B(0, 0, 0, 800, 400, 18, "misong"), B(0, 0, 18, 800, 18, 432, "misong"), B(0, 18, 18, 18, 364, 432, "misong"), B(782, 18, 18, 18, 364, 432, "misong"), B(0, 382, 18, 800, 18, 432, "misong"), B(0, 0, 450, 800, 400, 18, "misong")]
MODELS["jangnangam"] = ("장난감 수납함 800×400×468", m)
m = [B(x, y, 0, 45, 45, 320, "spruce") for x, y in [(30, 30), (925, 30), (30, 525), (925, 525)]]
m += [B(75, 43, 240, 850, 18, 80, "misong"), B(43, 75, 240, 18, 450, 80, "misong"), B(939, 75, 240, 18, 450, 80, "misong"), B(75, 538, 240, 850, 18, 80, "misong"), B(0, 0, 320, 1000, 600, 30, "rubber")]
MODELS["jwatak"] = ("원목 좌탁 1000×600×350", m)
m = [B(0, 0, 0, 18, 400, 1200, "misong"), B(18, 0, 0, 564, 6, 1200, "mdf6")] + [B(18, 6, z, 564, 394, 18, "misong") for z in (60, 420, 780, 1182)] + [B(582, 0, 0, 18, 400, 1200, "misong")]
MODELS["renjidae"] = ("주방 렌지대 600×400×1200", m)
m = [B(0, 0, 0, 1800, 900, 18, "misong"), B(18, 0, 18, 1764, 18, 364, "misong"), B(0, 0, 18, 18, 900, 364, "misong"), B(1782, 0, 18, 18, 900, 364, "misong"),
     B(594, 18, 18, 18, 882, 364, "misong"), B(1188, 18, 18, 18, 882, 364, "misong"), B(0, 0, 382, 1800, 900, 18, "misong")]
MODELS["sunappyeongsang"] = ("수납 평상 1800×900×400", m)
m = [B(0, 0, 0, 18, 400, 732, "misong"), B(882, 0, 0, 18, 400, 732, "misong"), B(18, 0, 632, 864, 18, 100, "misong"), B(18, 382, 632, 864, 18, 100, "misong"),
     B(0, 0, 732, 900, 400, 18, "misong"), B(0, 0, 750, 18, 150, 232, "misong"), B(882, 0, 750, 18, 150, 232, "misong"), B(0, 0, 982, 900, 150, 18, "misong")]
MODELS["hwajangdae"] = ("원목 화장대 900×400×750", m)
m = [B(0, 0, 0, 800, 6, 700, "mdf6"), B(0, 6, 0, 18, 294, 700, "misong"), B(782, 6, 0, 18, 294, 700, "misong"), B(18, 6, 0, 764, 294, 18, "misong"), B(18, 6, 682, 764, 294, 18, "misong"),
     B(18, 6, 602, 764, 18, 80, "misong"), B(18, 26, 340, 764, 274, 18, "misong"), B(1, 300, 1, 397, 18, 697, "misong"), B(402, 300, 1, 397, 18, 697, "misong"),
     B(370, 318, 40, 12, 14, 100, "metal"), B(418, 318, 40, 12, 14, 100, "metal")]
MODELS["sangbujang"] = ("주방 상부장 800×300×700", m)
m = [B(x, y, 0, 38, 38, 780, "bangbu") for x, y in [(0, 0), (962, 0), (0, 362), (962, 362)]]
m += [B(38, 0, 742, 924, 38, 38, "bangbu"), B(38, 362, 742, 924, 38, 38, "bangbu")]
m += [B(x, 0, z, 20, 400, 120, "bangbu") for x in (-20, 1000) for z in (100, 380, 660)]
m += [B(-20, y, 780, 1040, 120, 20, "bangbu") for y in (0, 140, 280)]
MODELS["silwoegi"] = ("에어컨 실외기 커버 1040×400×800", m)
m = [B(0, 0, 0, 900, 38, 140, "bangbu"), B(0, 522, 0, 900, 38, 140, "bangbu")] + [B(x, 38, 0, 38, 484, 140, "bangbu") for x in (0, 431, 862)]
m += [B(0, y, 140, 900, 140, 25, "bangbu") for y in (0, 140, 280, 420)]
m += [B(0, 0, 165, 900, 38, 140, "bangbu"), B(0, 242, 165, 900, 38, 140, "bangbu")] + [B(x, 38, 165, 38, 204, 140, "bangbu") for x in (0, 431, 862)]
m += [B(0, y, 305, 900, 140, 25, "bangbu") for y in (0, 140)]
MODELS["deckgyedan"] = ("데크 계단 2단 900×560×330", m)
m = [B(0, 0, 0, 600, 380, 18, "misong"), B(0, 0, 18, 600, 18, 314, "misong"), B(0, 362, 18, 600, 18, 314, "misong"), B(0, 18, 18, 18, 344, 314, "misong"), B(582, 18, 18, 18, 344, 314, "misong"),
     B(0, 0, 332, 600, 380, 18, "misong"), B(-12, 150, 240, 12, 80, 22, "metal"), B(600, 150, 240, 12, 80, 22, "metal")]
MODELS["kaempingbox"] = ("원목 캠핑 박스 600×380×350", m)
m = [B(0, 40, 0, 800, 500, 100, "gap"), B(0, 0, 100, 800, 560, 720, "white"), B(0, 0, 820, 800, 600, 30, "tilew"),
     B(1, 560, 100, 397, 15, 720, "mdf"), B(402, 560, 100, 397, 15, 720, "mdf"), B(372, 575, 690, 12, 14, 110, "metal"), B(416, 575, 690, 12, 14, 110, "metal")]
MODELS["sinkmunjjak"] = ("싱크대 문짝 397×720 2장", m)
m = [B(80, 0, 0, 38, 89, 1000, "gujo"), B(1482, 0, 0, 38, 89, 1000, "gujo"), B(118, 25, 150, 1364, 38, 89, "gujo"),
     B(0, 89, 400, 1600, 18, 600, "misong"), B(-20, 0, 1000, 1640, 150, 18, "misong")]
MODELS["headboard"] = ("원목 침대 헤드보드 1600×1018", m)

STEPS = {"pyeongsang": "6:8,16:19|0:6|8:16|*", "chaekjang": "1:5|5:9|0|*", "tutbat": "0:4,7:9,11:13|5:7,9:11|4,13:16", "deck": "0:2|2:9|9:24|*",
         "gabyeok": "0:2|2:9|9:11|*", "byeokseonban": "0|1:3,4:6,7:9|3,6,9|*", "ultari": "0:3|3:5|5:26|*", "teibeul": "5|0:4|4|*",
         "sinbaljang": "1:5|5:9|0|*", "benchi": "4:6|0:4|6:9|*", "chimdae": "4:8|10:15|0:4|8:10", "jakeopdae": "4:6,7:9|0:4|6|9",
         "monitor": "0:2|2|*|*", "beranda": "0:4|4:6,7:9,10:12,13:15|6,9,12,15|*", "dannyeolbyeok": "1:3|3:12|12:17|17", "saideu": "0:3|3|*|*",
         "hyeongwanbench": "1:4|4|0|*", "gaejip": "8:11|4:8|0:4|11", "hwabundae": "0:8|8:10|13:15,18:20|10:13,15:18,20:23", "aichaeksang": "0:3|3|*|*",
         "geosiljang": "1:4,5|4|0|*", "seutul": "0:2|2|3|*", "nopeuntutbat": "4:8|0:4|8|9:12", "haenggeo": "0:4|4|*|*", "yaoeteibeul": "4:6|0:4|6:11|*",
         "jangjak": "0:2|2:6|6:8|8:28", "gongguborad": "1:4|4|5:9|*", "cube": "1:5|0|5:20|*",
         "sadariseonban": "0,1,4:9|2,3,9:14|14:18|*", "aillaendeu": "0:4|4:6|6|*", "balpan": "0:2,3|4|2|*", "bunrisugeo": "0,2,5|3:5|1|*", "kaetower": "0:3|3:5|5:7|*", "jangnangam": "0:5|0:5|5|*", "jwatak": "0:8|0:8|8|*", "renjidae": "0,6|2:6|1|*", "sunappyeongsang": "0:4|4:6|6|*", "hwajangdae": "0:4|4|5:8|*", "sangbujang": "1:5|0,5|6|7:11", "silwoegi": "0:6|6:12|12:15|*", "deckgyedan": "0:5|5:9|9:14|*", "kaempingbox": "0:3|3:5|6:8|*", "sinkmunjjak": "0:3|3:5|5:7|*", "headboard": "0:3|3|4|*", "silnaehwa": "0:3|3|4|5:7", "hwabunonsil": "0:8|8:16|16:28|*", "gangajigyedan": "0:7|7:9|9:13|13:16", "yangnyeomseonban": "0:3|3|4|5:7", "mdfseonbanjang": "0:4|4:7|7|*", "teureongkeu": "0:3|3:5,7|5:7|*"}
m = [B(0, 0, 0, 18, 260, 600, "misong"), B(582, 0, 0, 18, 260, 600, "misong"), B(18, 0, 30, 564, 260, 18, "misong"), B(18, 0, 290, 564, 260, 18, "misong"), B(18, 0, 582, 564, 260, 18, "misong"),
     B(18, 0, 48, 564, 18, 60, "misong"), B(18, 0, 308, 564, 18, 60, "misong")]
MODELS["silnaehwa"] = ("원목 실내화 선반 600×260×600", m)
m = [B(x, y, 0, 38, 38, 1500, "bangbu") for x, y in [(0, 0), (1162, 0), (0, 562), (1162, 562)]]
m += [B(38, 0, 100, 1124, 38, 38, "bangbu"), B(38, 562, 100, 1124, 38, 38, "bangbu"), B(0, 38, 100, 38, 524, 38, "bangbu"), B(1162, 38, 100, 38, 524, 38, "bangbu")]
m += [B(x, 38, z, 38, 524, 38, "bangbu") for z in (600, 1100) for x in (0, 1162)]
m += [B(38, 0, 1462, 1124, 38, 38, "bangbu"), B(38, 562, 1462, 1124, 38, 38, "bangbu"), B(0, 38, 1462, 38, 524, 38, "bangbu"), B(1162, 38, 1462, 38, 524, 38, "bangbu")]
m += [B(5, y, z, 1190, 120, 20, "bangbu") for z in (138, 638, 1138) for y in (38, 173, 307, 442)]
m += [B(0, 0, 1500, 1200, 600, 6, "wrap")]
MODELS["hwabunonsil"] = ("소형 화분 온실 1200×600×1500", m)
m = [B(x, 0, 0, 18, 200, 450, "misong") for x in (0, 382)] + [B(x, 200, 0, 18, 200, 300, "misong") for x in (0, 382)] + [B(x, 400, 0, 18, 200, 150, "misong") for x in (0, 382)]
m += [B(18, 0, 0, 364, 18, 432, "misong"), B(18, 582, 0, 364, 18, 132, "misong"), B(18, 382, 132, 364, 218, 18, "misong"),
      B(18, 382, 150, 364, 18, 132, "misong"), B(18, 182, 282, 364, 218, 18, "misong"), B(18, 182, 300, 364, 18, 132, "misong"), B(18, 0, 432, 364, 200, 18, "misong")]
m += [B(50, y, z, 300, 160, 4, "gap") for y, z in ((420, 150), (220, 300), (20, 450))]
MODELS["gangajigyedan"] = ("강아지 계단 3단 400×600×450", m)
m = [B(0, 0, 0, 18, 200, 450, "misong"), B(482, 0, 0, 18, 200, 450, "misong"), B(18, 0, 0, 464, 200, 18, "misong"), B(18, 0, 216, 464, 200, 18, "misong"), B(18, 0, 432, 464, 200, 18, "misong"),
     B(18, 182, 18, 464, 18, 40, "misong"), B(18, 182, 234, 464, 18, 40, "misong")]
MODELS["yangnyeomseonban"] = ("원목 양념통 선반 500×200×450", m)
m = [B(0, 0, 0, 15, 300, 1500, "mdf"), B(785, 0, 0, 15, 300, 1500, "mdf"), B(15, 0, 0, 770, 300, 15, "mdf"), B(15, 0, 1485, 770, 300, 15, "mdf")]
m += [B(15, 0, z, 770, 300, 15, "mdf") for z in (360, 720, 1080)]
m += [B(0, -6, 0, 800, 6, 1500, "mdf6")]
MODELS["mdfseonbanjang"] = ("MDF 다용도 선반장 800×300×1500", m)
m = [B(0, 0, 0, 800, 400, 12, "hapan"), B(0, 0, 12, 800, 12, 288, "hapan"), B(0, 388, 12, 800, 12, 288, "hapan"),
     B(0, 12, 12, 12, 376, 288, "hapan"), B(788, 12, 12, 12, 376, 288, "hapan"),
     B(263, 12, 12, 12, 376, 200, "hapan"), B(525, 12, 12, 12, 376, 200, "hapan"),
     B(797, 140, 230, 4, 120, 35, "gap")]
MODELS["teureongkeu"] = ("차량 트렁크 정리함 800×400×300", m)
# 책상 위 2단 선반
m = [B(0, 0, 0, 18, 200, 432, "misong"), B(782, 0, 0, 18, 200, 432, "misong"), B(18, 0, 210, 764, 200, 18, "misong"),
     B(18, 0, 372, 764, 18, 60, "misong"), B(0, 0, 432, 800, 200, 18, "misong")]
MODELS["deskseonban"] = ("책상 위 2단 선반 800×200×450", m)
STEPS["deskseonban"] = "0:3|3|4|*"
# 미니 창고 (앞이 +y, 지붕은 뒤로 기울어짐 — 계단식 조각으로 표현)
m = [B(0, 0, 0, 1200, 38, 89, "bangbu"), B(0, 862, 0, 1200, 38, 89, "bangbu")]
m += [B(x, 38, 0, 38, 824, 89, "bangbu") for x in (0, 581, 1162)]
m += [B(0, 0, 89, 1200, 900, 12, "hapan")]  # 5
m += [B(0, 0, 101, 38, 89, 1300, "bangbu"), B(1162, 0, 101, 38, 89, 1300, "bangbu"), B(581, 0, 101, 38, 89, 1300, "bangbu"),
      B(0, 811, 101, 38, 89, 1400, "bangbu"), B(1162, 811, 101, 38, 89, 1400, "bangbu")]  # 6-10
m += [B(0, 0, 1401, 1200, 89, 38, "bangbu"), B(0, 811, 1501, 1200, 89, 38, "bangbu")]  # 11-12
m += [B(0, -12, 0, 1200, 12, 1440, "hapan")]  # 13 뒷벽
_N = 9
for xw in (-12, 1200):  # 옆벽: 비스듬한 윗변을 세로 띠로
    for k in range(_N):
        y0 = -12 + k * 912 / _N; ym = y0 + 912 / _N / 2
        m.append(B(xw, y0, 0, 12, 912 / _N, 1440 + 100 * (ym + 12) / 912, "hapan"))
_c = len(m)
_R = 10
def _zr(y): return 1439 + (y - 44) * 100 / 811
for k in range(_R):  # 서까래 3개
    y0 = -60 + k * 1010 / _R
    for x in (0, 581, 1162):
        m.append(B(x, y0, _zr(y0 + 50.5), 38, 1010 / _R, 89, "bangbu"))
_c2 = len(m)
for k in range(_R):  # 지붕판
    y0 = -60 + k * 1020 / _R
    m.append(B(-60, y0, _zr(y0 + 51) + 89, 1320, 1020 / _R, 12, "hapan"))
_c3 = len(m)
m += [B(0, 900, 0, 1200, 12, 101, "hapan"), B(2, 900, 111, 596, 12, 1420, "hapan"), B(602, 900, 111, 596, 12, 1420, "hapan")]
m += [B(560, 912, 760, 12, 8, 120, "metal"), B(628, 912, 760, 12, 8, 120, "metal")]
MODELS["minichanggo"] = ("미니 창고 1200×900", m)
STEPS["minichanggo"] = f"0:6|6:13|13:{_c}|*"

# 실내 단상 1800×1200×300 (앞쪽 +y)
m = [B(0, 0, 193, 1800, 38, 89, "gujo"), B(0, 1162, 193, 1800, 38, 89, "gujo")]
m += [B(x, 38, 193, 38, 1124, 89, "gujo") for x in (0, 441, 881, 1322, 1762)]
m += [B(x, y, 0, 89, 38, 282, "gujo") for x in (38, 919, 1673) for y in (38, 1086)]
m += [B(0, 0, 282, 1800, 1200, 17.5, "hapan")]
MODELS["dansang"] = ("실내 단상 1800×1200×300", m)
STEPS["dansang"] = "0:7|7:13|13|*"
# 미니 청소함 450×300×1200
m = [B(0, 0, 0, 18, 300, 1200, "misong"), B(432, 0, 0, 18, 300, 1200, "misong"), B(18, 0, 0, 414, 300, 18, "misong"), B(18, 0, 1182, 414, 300, 18, "misong"),
     B(18, 0, 800, 414, 300, 18, "misong"), B(18, 0, 1000, 414, 300, 18, "misong"), B(0, -6, 0, 450, 6, 1200, "mdf6"),
     B(60, 150, 18, 30, 30, 760, "metal"), B(40, 120, 18, 70, 90, 20, "metal"), B(300, 60, 18, 110, 200, 260, "paint")]
MODELS["cheongsoham"] = ("미니 청소함 450×300×1200", m)
STEPS["cheongsoham"] = "0:4|4:6|6|*"
# 뚜껑 수납함 500×350×312 (합판 12mm, 앞쪽 +y)
m = [B(0, 0, 0, 500, 350, 12, "hapan"), B(0, 0, 12, 500, 12, 288, "hapan"), B(0, 338, 12, 500, 12, 288, "hapan"),
     B(0, 12, 12, 12, 326, 288, "hapan"), B(488, 12, 12, 12, 326, 288, "hapan"),
     B(0, 0, 300, 500, 350, 12, "hapan"), B(70, -3, 280, 40, 3, 40, "metal"), B(390, -3, 280, 40, 3, 40, "metal"), B(220, 350, 250, 60, 12, 18, "metal")]
MODELS["ttukkeongsunap"] = ("뚜껑 수납함 500×350×310", m)
STEPS["ttukkeongsunap"] = "0:3|3:5|5:8|*"
# 고양이 스크래쳐 450×450×636 (미송 18T + 스프러스 90각 + 노끈)
m = [B(0, 0, 0, 450, 450, 18, "misong"), B(180, 180, 18, 90, 90, 600, "spruce"), B(176, 176, 48, 98, 98, 540, "mesh"), B(75, 75, 618, 300, 300, 18, "misong")]
MODELS["seukeuraecheo"] = ("고양이 스크래쳐 450×450×640", m)
STEPS["seukeuraecheo"] = "0:2|2|3|*"
# 트럭 공구통 1000×450×450 (내수 합판 12mm, 2×2 모서리 보강)
m = [B(0, 0, 0, 1000, 450, 12, "hapan"), B(0, 0, 12, 1000, 12, 426, "hapan"), B(0, 438, 12, 1000, 12, 426, "hapan"),
     B(0, 12, 12, 12, 426, 426, "hapan"), B(988, 12, 12, 12, 426, 426, "hapan")]
m += [B(x, y, 12, 38, 38, 426, "gujo") for x, y in ((12, 12), (950, 12), (12, 400), (950, 400))]  # 5-8
m += [B(0, 0, 438, 1000, 450, 12, "hapan")]  # 9 뚜껑
m += [B(-12, 185, 330, 12, 80, 22, "metal"), B(1000, 185, 330, 12, 80, 22, "metal"), B(490, 450, 370, 20, 8, 60, "metal")]  # 10-12
MODELS["gongutong"] = ("트럭 공구통 1000×450×450", m)
STEPS["gongutong"] = "0:3|3:9|10:12|*"
# 원목 매거진랙 400×300×1000 (아카시아 18T)
m = [B(0, 0, 0, 18, 300, 982, "acacia"), B(382, 0, 0, 18, 300, 982, "acacia")]
m += [B(18, 0, z, 364, 300, 18, "acacia") for z in (60, 380, 700)]  # 2-4 선반
m += [B(18, 282, z + 18, 364, 18, 80, "acacia") for z in (60, 380, 700)]  # 5-7 앞 턱
m += [B(18, 0, z + 218, 364, 18, 60, "acacia") for z in (60, 380, 700)]  # 8-10 뒷막이
m += [B(0, 0, 982, 400, 300, 18, "acacia")]  # 11 윗판
MODELS["maegeojinraek"] = ("원목 매거진랙 400×300×1000", m)
STEPS["maegeojinraek"] = "0:5|5:8|8:11|*"
# 원목 파티션 1200×1800 (구조재 2×4 틀 + 다루끼 간살 16개)
m = [B(0, -255.5, 0, 38, 600, 89, "spruce"), B(1162, -255.5, 0, 38, 600, 89, "spruce"),
     B(0, 0, 89, 38, 89, 1711, "spruce"), B(1162, 0, 89, 38, 89, 1711, "spruce")]  # 0-3 발·기둥
m += [B(38, 0, 150, 1124, 89, 38, "spruce"), B(38, 0, 1762, 1124, 89, 38, "spruce")]  # 4-5 가로대
_g = (1124 - 16 * 30) / 17
m += [B(38 + _g + i * (30 + _g), 29.5, 188, 30, 30, 1574, "daru") for i in range(16)]  # 6-21 간살
MODELS["patisyeon"] = ("원목 파티션 1200×1800", m)
STEPS["patisyeon"] = "0:4|4:6|6:22|*"
# 원목 계단 디딤판 교체 (콘크리트 3단, 폭 900, 단 높이 180, 깊이 260 — 오를수록 뒤쪽 -y)
m = [B(0, 0, 0, 900, 780, 180, "conc"), B(0, 0, 180, 900, 520, 180, "conc"), B(0, 0, 360, 900, 260, 180, "conc")]  # 0-2
m += [B(0, 780, 0, 900, 18, 180, "rubber"), B(0, 520, 180, 900, 300, 30, "rubber")]  # 3-4 첫 단
m += [B(0, 520, 210, 900, 18, 150, "rubber"), B(0, 260, 360, 900, 300, 30, "rubber"),
      B(0, 260, 390, 900, 18, 150, "rubber"), B(0, 0, 540, 900, 300, 30, "rubber")]  # 5-8
m += [B(0, y, z, 900, 30, 3, "gap") for y, z in ((780, 210), (520, 390), (260, 570))]  # 9-11 논슬립
MODELS["gyedanpan"] = ("원목 계단 디딤판 교체 폭 900 3단", m)
STEPS["gyedanpan"] = "0:3|3:5|5:9|*"
# 나무 입간판 600×1200 (방부목 2×4 틀 + 내수합판 12mm 양면)
m = [B(0, -180.5, 0, 38, 450, 89, "bangbu"), B(562, -180.5, 0, 38, 450, 89, "bangbu"),
     B(0, 0, 89, 38, 89, 1111, "bangbu"), B(562, 0, 89, 38, 89, 1111, "bangbu")]  # 0-3 발·기둥
m += [B(38, 0, 400, 524, 89, 38, "bangbu"), B(38, 0, 1162, 524, 89, 38, "bangbu")]  # 4-5 가로대
m += [B(0, 89, 400, 600, 12, 800, "hapan"), B(0, -12, 400, 600, 12, 800, "hapan")]  # 6-7 간판판
MODELS["ipganpan"] = ("나무 입간판 600×1200", m)
STEPS["ipganpan"] = "0:4|4:6|6|*"
# 원목 사과박스 500×330×300 (미송 집성판 18T 살대)
m = [B(0, 18 + i * 102, 0, 500, 90, 18, "misong") for i in range(3)]  # 0-2 바닥 살대
m += [B(0, 18, 18, 18, 294, 282, "misong"), B(482, 18, 18, 18, 294, 282, "misong")]  # 3-4 끝판
m += [B(500, 115, 230, 1, 100, 30, "gap"), B(-1, 115, 230, 1, 100, 30, "gap")]  # 5-6 손잡이 구멍
m += [B(0, 312, z, 500, 18, 90, "misong") for z in (0, 105, 210)]  # 7-9 앞 살대
m += [B(0, 0, z, 500, 18, 90, "misong") for z in (0, 105, 210)]  # 10-12 뒤 살대
MODELS["sagwabox"] = ("원목 사과박스 500×330×300", m)
STEPS["sagwabox"] = "0:7|7:10|10:13|*"


# 원목 우산꽂이 300×300×600 (미송 집성판 18T)
m = [B(0, 0, 0, 300, 18, 600, "misong"), B(0, 18, 0, 18, 264, 600, "misong"), B(282, 18, 0, 18, 264, 600, "misong")]  # 0-2 뒷판·옆판
m += [B(18, 18, 30, 264, 264, 18, "misong")]  # 3 바닥판
m += [B(0, 282, 0, 300, 18, 600, "misong"), B(18, 132, 520, 264, 18, 60, "misong")]  # 4-5 앞판·칸막이
MODELS["usangoji"] = ("원목 우산꽂이 300×300×600", m)
STEPS["usangoji"] = "0:3|3|4:6|*"
# 원목 휴지통 300×300×450 (미송 집성판 18T, 뚜껑)
m = [B(18, 18, 0, 264, 264, 18, "misong"), B(0, 18, 0, 18, 264, 450, "misong"), B(282, 18, 0, 18, 264, 450, "misong")]  # 0-2
m += [B(0, 0, 0, 300, 18, 450, "misong"), B(0, 282, 0, 300, 18, 450, "misong")]  # 3-4 앞뒤판
m += [B(20, 20, 432, 260, 260, 18, "misong"), B(0, 0, 450, 300, 300, 18, "misong"), B(110, 141, 468, 80, 18, 30, "misong")]  # 5-7 뚜껑
MODELS["hyujitong"] = ("원목 휴지통 300×300×450", m)
STEPS["hyujitong"] = "0:3|3:5|5:8|*"


# 창가 선반 1200×265 (벽 y<0, 다루끼 30×30 틀 + MDF 15mm, ㄱ자 받침 철물)
m = [B(-150, -20, -500, 1500, 20, 1500, "white"), B(100, 0, 150, 1000, 2, 700, "pc")]  # 0-1 벽·창
m += [B(0, 0, 0, 1200, 30, 30, "daru")]  # 2 벽 목상
m += [b for x in (40, 587, 1135) for b in (B(x, 0, -200, 25, 4, 196, "metal"), B(x, 4, -4, 25, 216, 4, "metal"))]  # 3-8 ㄱ자 받침 철물
m += [B(0, 220, 0, 1200, 30, 30, "daru")]  # 9 앞 목상
m += [B(x, 30, 0, 30, 190, 30, "daru") for x in (0, 292.5, 585, 877.5, 1170)]  # 10-14 가로대
m += [B(0, 250, 0, 1200, 15, 30, "mdf")]  # 15 앞판
m += [B(0, 0, 30, 1200, 265, 15, "mdf")]  # 16 상판
MODELS["changgaseonban"] = ("창가 선반 1200×265", m)
STEPS["changgaseonban"] = "0:9|9:15|15|*"
# 원목 책 보관함 400×300×250 (미송 집성판 18T)
m = [B(18, 18, 0, 364, 264, 18, "misong"), B(0, 0, 0, 18, 300, 250, "misong"), B(382, 0, 0, 18, 300, 250, "misong")]  # 0-2
m += [B(18, 0, 0, 364, 18, 250, "misong"), B(18, 282, 0, 364, 18, 120, "misong")]  # 3-4 뒷판·앞판
m += [B(18, 141, 18, 364, 18, 200, "misong")]  # 5 칸막이
MODELS["chaekbogwan"] = ("원목 책 보관함 400×300×250", m)
STEPS["chaekbogwan"] = "0:3|3:5|5|*"

# 차박 평탄화 보드 1800×1000 (내수합판 12mm 2장 + 다루끼 받침대·다리, 회색은 차 바닥·접은 좌석)
m = [B(-100, -100, -20, 1200, 2000, 20, "conc"), B(0, 900, 0, 1000, 900, 120, "conc")]  # 0-1 트렁크 바닥·접은 좌석
m += [B(x, 900, 120, 30, 900, 30, "daru") for x in (0, 485, 970)]  # 2-4 좌석 쪽 받침대
m += [B(0, 900, 150, 1000, 900, 12, "hapan")]  # 5 좌석 쪽 상판
m += [B(x, y, 0, 30, 30, 120, "daru") for x in (0, 485, 970) for y in (0, 870)]  # 6-11 다리
m += [B(x, 0, 120, 30, 900, 30, "daru") for x in (0, 485, 970)]  # 12-14 트렁크 쪽 받침대
m += [B(0, 0, 150, 1000, 900, 12, "hapan")]  # 15 트렁크 쪽 상판
m += [B(0, 895, 162, 1000, 10, 1, "metal")]  # 16 피아노 경첩
MODELS["chabakboard"] = ("차박 평탄화 보드 1800×1000", m)
STEPS["chabakboard"] = "0:2|2:6|6:16|*"
# 원목 병 캐리어 280×190×250 (미송 집성판 12T)
m = [B(12, 0, 0, 256, 190, 12, "misong"), B(0, 0, 0, 12, 190, 160, "misong"), B(268, 0, 0, 12, 190, 160, "misong")]  # 0-2 바닥·옆판
m += [B(12, 89, 12, 256, 12, 238, "misong"), B(90, 88, 210, 100, 1, 25, "gap"), B(90, 101, 210, 100, 1, 25, "gap")]  # 3-5 손잡이판·구멍
m += [B(12, 0, 12, 256, 12, 70, "misong"), B(12, 178, 12, 256, 12, 70, "misong")]  # 6-7 앞뒤 테두리
MODELS["byeongkaeri"] = ("원목 병 캐리어 280×190×250", m)
STEPS["byeongkaeri"] = "0:3|3:6|6:8|*"


# 싱크대 하부 선반 (내수합판 12mm 바닥판 800×540 + ㄷ자 선반 700×350×250, 앞쪽 +y)
m = [B(0, 0, 0, 800, 540, 12, "hapan")]  # 0 바닥판
m += [B(50, 170, 12, 12, 350, 238, "hapan"), B(738, 170, 12, 12, 350, 238, "hapan")]  # 1-2 다리판
m += [B(50, 170, 250, 700, 350, 12, "hapan")]  # 3 윗판
m += [B(380, 20, 12, 40, 40, 400, "pcbar")]  # 4 배관(참고)
MODELS["sinkseonban"] = ("싱크대 하부 선반 바닥판 800×540 + ㄷ자 선반 700×350×250", m)
STEPS["sinkseonban"] = "0,4|1:3|3|*"
# 원목 노트북 거치대 380×260×150 (아카시아 18T)
m = [B(0, 0, 0, 18, 260, 132, "acacia"), B(362, 0, 0, 18, 260, 132, "acacia")]  # 0-1 옆판
m += [B(18, 0, 72, 344, 18, 60, "acacia")]  # 2 뒤 가로대
m += [B(0, 0, 132, 380, 260, 18, "acacia")]  # 3 상판
MODELS["notebookgeochi"] = ("원목 노트북 거치대 380×260×150", m)
STEPS["notebookgeochi"] = "0:2|2|3|*"
# 원목 휴지보관함 176×160×850 (미송 18T, 앞이 트임)
m = [B(18, 0, 0, 140, 160, 18, "misong"), B(0, 0, 0, 18, 160, 850, "misong"), B(158, 0, 0, 18, 160, 850, "misong")]  # 0-2 아래판·옆판
m += [B(18, 0, 832, 140, 160, 18, "misong")]  # 3 윗판
m += [B(18, 0, 18, 140, 18, 50, "misong"), B(18, 0, 782, 140, 18, 50, "misong"), B(18, 142, 18, 140, 18, 50, "misong")]  # 4-6 뒤 가로대·앞턱
m += [B(33, 25, 18 + 110 * i, 110, 110, 106, "white") for i in range(7)]  # 7-13 두루마리 휴지
MODELS["hyujibogwan"] = ("원목 휴지보관함 176×160×850", m)
STEPS["hyujibogwan"] = "0:3|3|4:7|*"
# 목재 화단 경계 2400×900 (방부목 2×6 세움 + 2×2 말뚝)
m = [B(0, 0, 0, 2400, 38, 140, "bangbu"), B(0, 862, 0, 2400, 38, 140, "bangbu")]  # 0-1 긴 판
m += [B(0, 38, 0, 38, 824, 140, "bangbu"), B(2362, 38, 0, 38, 824, 140, "bangbu")]  # 2-3 짧은 판
for x in (38, 781, 1581, 2324):
    m += [B(x, 38, 0, 38, 38, 140, "bangbu"), B(x, 824, 0, 38, 38, 140, "bangbu")]  # 4-11 말뚝(땅 위 부분)
m += [B(76, 76, 0, 2248, 748, 110, "soil")]  # 12 화단 흙
m += [B(250 + i * 400, 300, 110, 120, 120, 160, "plant") for i in range(5)]  # 13-17 식물
MODELS["hwadangyeonggye"] = ("목재 화단 경계 2400×900", m)
STEPS["hwadangyeonggye"] = "0:2|2:4|4:12|*"

# 강아지 밥그릇 받침대 400×250×200 (미송 18T, 그릇 구멍 2개)
m = [B(0, 0, 0, 18, 250, 182, "misong"), B(382, 0, 0, 18, 250, 182, "misong"), B(18, 0, 102, 364, 18, 80, "misong")]  # 0-2 옆판·뒤 가로대
m += [B(0, 0, 182, 400, 250, 18, "misong"), B(25, 50, 200, 150, 150, 1, "gap"), B(225, 50, 200, 150, 150, 1, "gap")]  # 3-5 상판·구멍
m += [B(15, 40, 200, 170, 170, 14, "pcbar"), B(215, 40, 200, 170, 170, 14, "pcbar")]  # 6-7 그릇
MODELS["gaebapgeureut"] = ("강아지 밥그릇 받침대 400×250×200", m)
STEPS["gaebapgeureut"] = "0:3|3:6|6:8|*"
# 원목 바테이블 1200×450×1000 (미송 18T 다리판 + 고무나무 30T 상판)
m = [B(50, 25, 0, 18, 400, 970, "misong"), B(1132, 25, 0, 18, 400, 970, "misong"), B(68, 35, 150, 1064, 380, 18, "misong")]  # 0-2 옆판·선반
m += [B(68, 25, 168, 1064, 18, 80, "misong"), B(68, 25, 870, 1064, 18, 100, "misong")]  # 3-4 뒤 가로대
m += [B(0, 0, 970, 1200, 450, 30, "rubber")]  # 5 상판
MODELS["bateibeul"] = ("원목 바테이블 1200×450×1000", m)
STEPS["bateibeul"] = "0:3|3:5|5|*"

# 합판 카운터 수납장 1200×450×900 (17.5T, 막힌 손님 쪽은 뒤 -y, 열린 직원 쪽이 보이는 +y)
m = [B(18, 18, 0, 1164, 432, 18, "hapan"), B(0, 0, 0, 18, 450, 882, "hapan"), B(1182, 0, 0, 18, 450, 882, "hapan")]  # 0-2 바닥판·옆판
m += [B(18, 0, 0, 1164, 18, 882, "hapan")]  # 3 앞판(손님 쪽)
m += [B(18, 18, 420, 1164, 432, 18, "hapan")]  # 4 가운데 선반
m += [B(0, 0, 882, 1200, 450, 18, "hapan")]  # 5 상판
m += [B(100, 80, 438, 300, 250, 120, "white"), B(700, 60, 18, 350, 300, 200, "mesh"), B(850, 120, 900, 300, 220, 60, "metal")]  # 6-8 소품
MODELS["kaunteosunapjang"] = ("합판 카운터 수납장 1200×450×900", m)
STEPS["kaunteosunapjang"] = "0:3|3|4|*"

# 원목 크리스마스트리 높이 1200 (다루끼 기둥·가지 + 미송 18T 받침)
m = [B(0, 0, 0, 350, 350, 18, "misong"), B(160, 160, 18, 30, 30, 1180, "daru")]  # 0-1 받침판·기둥
m += [B(130, 160, 18, 30, 30, 100, "daru"), B(190, 160, 18, 30, 30, 100, "daru"), B(160, 130, 18, 30, 30, 100, "daru"), B(160, 190, 18, 30, 30, 100, "daru")]  # 2-5 보강 블록
m += [B(175 - L // 2, 190, 250 + i * 130, L, 30, 30, "daru") for i, L in enumerate((600, 520, 440, 360, 280, 200, 120))]  # 6-12 가지
m += [B(145, 190, 1110, 60, 10, 60, "foam")]  # 13 별 장식
m += [B(175 - L // 2 + 30, 193, 250 + k * 130 - 24, 24, 24, 24, c) for k, L, c in ((0, 600, "pvcbr"), (0, 600, "tapeb"), (2, 440, "tapeb"), (4, 280, "pvcbr"))]  # 14-17 오너먼트(가지 아래에 매닮)
m[15] = B(175 + 300 - 54, 193, 226, 24, 24, 24, "tapeb")
MODELS["namutree"] = ("원목 크리스마스트리 높이 1200", m)
STEPS["namutree"] = "0:2|2:6|6:13|*"
# 책상 발받침대 450×300×120 (미송 18T)
m = [B(0, 0, 0, 18, 300, 102, "misong"), B(432, 0, 0, 18, 300, 102, "misong")]  # 0-1 옆판
m += [B(18, 0, 22, 414, 18, 80, "misong"), B(18, 282, 22, 414, 18, 80, "misong")]  # 2-3 앞뒤 가로대
m += [B(0, 0, 102, 450, 300, 18, "misong")]  # 4 상판
MODELS["balbatchim"] = ("책상 발받침대 450×300×120", m)
STEPS["balbatchim"] = "0:2|2:4|4|*"

# 캠핑 선반 600×300×400 (내수합판 12T)
m = [B(0, 0, 0, 12, 300, 400, "hapan"), B(588, 0, 0, 12, 300, 400, "hapan")]  # 0-1 옆판
m += [B(12, 0, 50, 576, 300, 12, "hapan")]  # 2 아래 선반
m += [B(12, 0, 388, 576, 300, 12, "hapan"), B(12, 0, 328, 576, 12, 60, "hapan")]  # 3-4 위 선반·뒤 가로대
m += [B(60, 60, 62, 200, 160, 120, "metal"), B(340, 80, 62, 180, 140, 90, "white"), B(80, 90, 400, 90, 90, 110, "white"), B(380, 100, 400, 80, 80, 180, "metal")]  # 5-8 소품
MODELS["kaempingseonban"] = ("캠핑 선반 600×300×400", m)
STEPS["kaempingseonban"] = "0:2|2|3:5|*"

# 코너 선반 350×350×1200 (자작합판 15T, 벽쪽 두 면만 막음)
m = [B(0, 0, 0, 15, 350, 1200, "birch"), B(15, 0, 0, 335, 15, 1200, "birch")]  # 0-1 벽쪽 판
m += [B(15, 335, 0, 335, 15, 60, "birch"), B(335, 15, 0, 15, 320, 60, "birch"), B(15, 15, 60, 335, 335, 15, "birch")]  # 2-4 아래 받침·맨 아래 선반
m += [B(15, 15, z, 335, 335, 15, "birch") for z in (435, 810, 1185)]  # 5-7 선반
m += [B(60, 60, 75, 200, 200, 170, "mesh"), B(40, 40, 450, 35, 170, 230, "tapeb"), B(75, 40, 450, 30, 170, 210, "pvcbr"), B(105, 40, 450, 40, 170, 240, "white")]  # 8-11 소품
m += [B(110, 110, 825, 110, 110, 100, "white"), B(125, 125, 925, 80, 80, 110, "plant")]  # 12-13 화분
MODELS["koneoseonban"] = ("코너 선반 350×350×1200", m)
STEPS["koneoseonban"] = "0:2|2:5|5:8|*"
# 낚싯대 거치대 600×300×450 (미송 18T, 12구). 조립 순서 그림: 판 가공 → 옆판 → 윗판·가로대 → 완성
_hx = [18 + 57 + 90 * i for i in range(6)]
m = [B(18, 0, 50, 564, 300, 18, "misong")] + [B(x - 18, y - 18, 68, 36, 36, 1, "gap") for y in (90, 210) for x in _hx]  # 0-12 아래판·홈
m += [B(0, 0, 0, 18, 300, 450, "misong"), B(582, 0, 0, 18, 300, 450, "misong")]  # 13-14 옆판
m += [B(18, 0, 352, 564, 18, 80, "misong"), B(18, 0, 432, 564, 300, 18, "misong")]  # 15-16 뒤 가로대·윗판
m += [B(x - 20, y - 20, 450, 40, 40, 1, "gap") for y in (90, 210) for x in _hx]  # 17-28 구멍
for _x, _y, _h in ((_hx[0], 90, 560), (_hx[2], 90, 640), (_hx[4], 90, 600), (_hx[1], 210, 520), (_hx[3], 210, 580)):  # 29- 낚싯대(아래 손잡이·위)
    m += [B(_x - 13, _y - 13, 69, 26, 26, 363, "metal"), B(_x - 13, _y - 13, 451, 26, 26, 90, "metal"), B(_x - 5, _y - 5, 541, 10, 10, _h, "tapeb")]
MODELS["naksitdae"] = ("낚싯대 거치대 600×300×450 (12구)", m)
STEPS["naksitdae"] = "0:13|13:15|15:29|*"
# 원목 커튼박스 2000×150×200 (미송 18T, 벽 y<0, 창 1800 위 150, ㄱ자 브라켓 3개)
m = [B(-200, -20, -1500, 2400, 20, 1800, "white"), B(100, 0, -1350, 1800, 2, 1200, "pc")]  # 0-1 벽·창
m += [b for x in (40, 988, 1935) for b in (B(x, 0, 32, 25, 4, 150, "metal"), B(x, 4, 178, 25, 120, 4, "metal"))]  # 2-7 ㄱ자 브라켓
m += [B(0, 0, 182, 2000, 132, 18, "misong"), B(0, 0, 0, 18, 132, 182, "misong"), B(1982, 0, 0, 18, 132, 182, "misong")]  # 8-10 윗판·옆 마구리
m += [B(0, 132, 0, 2000, 18, 200, "misong")]  # 11 앞판
m += [B(60, 60, 166, 1880, 20, 12, "metal"), B(70, 50, -1450, 420, 40, 1616, "wpaper"), B(1510, 50, -1450, 420, 40, 1616, "wpaper")]  # 12-14 레일·커튼
MODELS["keoteunbox"] = ("원목 커튼박스 2000×150×200", m)
STEPS["keoteunbox"] = "0:8|8:11|11|*"
# 이동식 테이블 1000×500×773 (미송 18T 박스 4개 450×400×330 + 바퀴 65 + 고무 30T 상판)
m = [B(x, y, 0, 60, 60, 65, "metal") for x in (30, 810) for y in (30, 310)] + [B(0, 0, 65, 900, 400, 18, "misong")]  # 0-4 바퀴·밑판
def _ibox(x0, z0): return [B(x0, 0, z0, 450, 400, 18, "misong"), B(x0, 0, z0 + 312, 450, 400, 18, "misong"), B(x0, 0, z0 + 18, 18, 400, 294, "misong"), B(x0 + 432, 0, z0 + 18, 18, 400, 294, "misong")]
m += _ibox(0, 83) + _ibox(450, 83)  # 5-12 아래 박스
m += _ibox(0, 413) + _ibox(450, 413)  # 13-20 위 박스
m += [B(-50, -50, 743, 1000, 500, 30, "rubber")]  # 21 상판
m += [B(60, 60, 101, 300, 300, 200, "mesh"), B(520, 40, 431, 40, 300, 240, "tapeb"), B(560, 40, 431, 35, 300, 220, "pvcbr"), B(595, 40, 431, 45, 300, 250, "white")]  # 22-25 바구니·책
MODELS["idongteibeul"] = ("이동식 테이블 1000×500×773", m)
STEPS["idongteibeul"] = "0:5|5:13|13:21|*"
# 원목 수납 의자 450×350×450 (미송 18T, 앞쪽 +y)
m = [B(18, 18, 30, 414, 314, 18, "misong"), B(18, 0, 0, 414, 18, 432, "misong"), B(18, 332, 0, 414, 18, 432, "misong")]  # 0-2 바닥·뒤·앞
m += [B(0, 0, 0, 18, 350, 432, "misong"), B(432, 0, 0, 18, 350, 432, "misong")]  # 3-4 옆판
m += [B(19, 25, 402, 30, 300, 30, "daru"), B(401, 25, 402, 30, 300, 30, "daru"), B(0, 0, 432, 450, 350, 18, "misong"),
      B(80, -3, 412, 40, 3, 40, "metal"), B(330, -3, 412, 40, 3, 40, "metal")]  # 5-9 걸림목·뚜껑·경첩
MODELS["sunapuija"] = ("원목 수납 의자 450×350×450", m)
STEPS["sunapuija"] = "0:3|3:5|5:10|*"
# 방부목 퇴비함 900×900×570 (4×4 기둥 + 20×120 판 4줄, 앞쪽 +y)
m = [B(x, y, 0, 89, 89, 570, "bangbu") for x in (20, 791) for y in (20, 791)]  # 0-3 기둥
_tz = (0, 150, 300, 450)
m += [B(x, 20, z, 20, 860, 120, "bangbu") for x in (0, 880) for z in _tz]  # 4-11 옆판
m += [B(0, 0, z, 900, 20, 120, "bangbu") for z in _tz]  # 12-15 뒤판
m += [B(0, 880, z, 900, 20, 120, "bangbu") for z in _tz]  # 16-19 앞판
m += [B(110, 110, 0, 680, 680, 380, "soil")]  # 20 퇴비
MODELS["toebiham"] = ("방부목 퇴비함 900×900×570", m)
STEPS["toebiham"] = "0:12|12:16|16:20|*"
m = [B(50, 30, 0, 18, 340, 282, "wood2"), B(532, 30, 0, 18, 340, 282, "wood2"), B(68, 191, 202, 464, 18, 80, "wood2"), B(0, 0, 282, 600, 400, 18, "wood2")]
MODELS["kaempingteibeul"] = ("캠핑 좌식 테이블 600×400×300", m)
STEPS["kaempingteibeul"] = "0:2|2|3|*"
m = [B(0, 0, 0, 260, 12, 98, "misong"), B(0, 138, 0, 260, 12, 98, "misong"), B(0, 12, 0, 12, 126, 98, "misong"), B(248, 12, 0, 12, 126, 98, "misong"),
     B(0, 0, 98, 55, 150, 12, "misong"), B(205, 0, 98, 55, 150, 12, "misong"), B(55, 0, 98, 150, 60, 12, "misong"), B(55, 90, 98, 150, 60, 12, "misong")]
MODELS["gaktisyu"] = ("원목 각티슈 케이스 260×150×110", m)
STEPS["gaktisyu"] = "0:4|4:8|4:8|*"
def _idx(spec, n):
    if spec == "*": return set(range(n))
    out = set()
    for part in spec.split(","):
        if ":" in part: a, b = part.split(":"); out |= set(range(int(a), int(b)))
        else: out.add(int(part))
    return out


def mk_steps_text(root):
    import ast
    src = open(os.path.join(root, "build.py"), encoding="utf-8").read()
    i = src.find("    MK = ["); j = src.find("\n    ]\n", i)
    lst = ast.literal_eval(src[i + 9:j + 6].strip())
    return {x[0]: (x[1], x[5]) for x in lst}


def render_steps(slug, boxes, out, title, caps, spec):
    parts = spec.split("|"); n = len(boxes)
    shown = set(); panels = []
    for k, sp in enumerate(parts):
        new = _idx(sp, n); shown |= new
        sub = [boxes[i] for i in sorted(shown)]
        hl = None if sp == "*" else {sorted(shown).index(i) for i in new}
        panels.append(render(slug + str(k), sub, None, "", hl, (600, 400)))
    cols = 2; rows_ = (len(panels) + 1) // 2
    W, H = 1200, 70 + rows_ * 470
    img = Image.new("RGB", (W, H), (250, 247, 241)); dr = ImageDraw.Draw(img)
    fb = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"; fr = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
    F = lambda p, z: ImageFont.truetype(p, z)
    dr.text((30, 18), title if title.endswith("순서") else f"{title} 만드는 순서", fill=(40, 34, 28), font=F(fb, 30))
    for k, pnl in enumerate(panels):
        x0 = (k % cols) * 600; y0 = 70 + (k // cols) * 470
        img.paste(pnl, (x0, y0))
        dr.ellipse([x0 + 16, y0 + 12, x0 + 60, y0 + 56], fill=(200, 16, 26)); dr.text((x0 + 38, y0 + 34), str(k + 1), fill="white", font=F(fb, 26), anchor="mm")
        cap = caps[k] if k < len(caps) else ""
        lines, cur = [], ""
        for ch in cap:
            if dr.textlength(cur + ch, font=F(fr, 19)) > 560: lines.append(cur); cur = ch
            else: cur += ch
        if cur: lines.append(cur)
        for li, t in enumerate(lines[:3]): dr.text((x0 + 20, y0 + 400 + li * 23), t, fill=(60, 52, 44), font=F(fr, 19))
    dr.line([(600, 70), (600, H)], fill=(225, 218, 205), width=2)
    for r in range(1, rows_): dr.line([(0, 70 + r * 470), (W, 70 + r * 470)], fill=(225, 218, 205), width=2)
    dr.text((W - 20, H - 14), "영진종합목재 www.wwood.co.kr", fill=(150, 138, 120), font=F(fr, 16), anchor="rs")
    save_c(wmark(img), out, 84)


m = [B(0, -100, 0, 3600, 100, 2400, "conc"), B(0, 0, 0, 3600, 10, 2400, "wpaper"), B(0, 10, 958, 3600, 1, 4, "gap")]
m += [B(x, 10, z, 4, 1, 60, "gap") for x in (100, 1167, 1267, 2333, 2433, 3500) for z in (150, 2240)]
n1 = len(m)
m += [B(0, 10, 900, 3600, 9, 60, "white")]
n2 = len(m)
def _fr(x, z, w, h):
    return [B(x, 10, z, w, 9, 30, "white"), B(x, 10, z + h - 30, w, 9, 30, "white"), B(x, 10, z + 30, 30, 9, h - 60, "white"), B(x + w - 30, 10, z + 30, 30, 9, h - 60, "white")]
for x in (100, 1267, 2433):
    m += _fr(x, 150, 1067, 650)
n3 = len(m)
for x in (100, 1267, 2433):
    m += _fr(x, 1060, 1067, 1240)
m += [B(0, 19, 959, 3600, 1, 2, "sil")]
SGM["wainscoting-byeok"] = ("웨인스코팅 몰딩 벽 3.6×2.4m (허리 몰딩 + 액자 6칸)", m, "0:%d|%d:%d|%d:%d|%d:%d" % (n1, n1, n2, n2, n3, n3, len(m)))

_PP = [0, 2311]
m = [B(x - 105.5, y - 105.5, 0, 300, 300, 100, "conc") for y in _PP for x in _PP]
m += [B(x - 5, y - 5, 100, 99, 99, 6, "metal") for y in _PP for x in _PP]
m += [B(x, y, 106, 89, 89, 2300, "bangbu") for y in _PP for x in _PP]
m += [B(-300, y, 2221, 3000, 38, 185, "bangbu") for y in (-38, 89, 2273, 2400)]
m += [B(44.5 + k * 462.2 - 19, -300, 2406, 38, 3000, 140, "bangbu") for k in range(6)]
for x in _PP:
    for y in _PP:
        sx = 1 if x == 0 else -1; sy = 1 if y == 0 else -1
        m += [B((89 + 75 * i) if sx > 0 else (2311 - 75 - 75 * i), y, 1960 + 75 * i, 75, 89, 146, "bangbu") for i in range(5)]
        m += [B(x, (89 + 75 * i) if sy > 0 else (2311 - 75 - 75 * i), 1960 + 75 * i, 89, 75, 146, "bangbu") for i in range(5)]
m += [B(-300, -300 + j * 296.2, 2546, 3000, 38, 38, "bangbu") for j in range(11)]
SGM["bangbu-pagora"] = ("방부목 파고라 2.4×2.4m · 지붕 3.0×3.0m (콘크리트 기초·기둥받침)", m, "0:8|8:16|16:62|62:73")

_LP = [0, 1175.5, 2351]
m = [B(-300, -300, -100, 3040, 700, 100, "conc")]
m += [B(x - 5, -5, 0, 99, 99, 5, "metal") for x in _LP] + [B(x - 5, 10, 5, 5, 69, 120, "metal") for x in _LP] + [B(x + 89, 10, 5, 5, 69, 120, "metal") for x in _LP]
n1 = len(m)
m += [B(x, 0, 5, 89, 89, 1995, "bangbu") for x in _LP]
n2 = len(m)
m += [B(a, 51, z, 1086.5, 38, 89, "bangbu") for a in (89, 1264.5) for z in (150, 1861)]
n3 = len(m)
for x0 in (0, 1220):
    m += [B(x0 + 20 + k * 100, 89, 150, 25, 5, 1800, "pvcbr") for k in range(12)]
    m += [B(x0, 94, 170 + k * 100, 1220, 5, 25, "pvcbr") for k in range(18)]
    m += [B(x0 + 3, 87, 1943, 1214, 14, 14, "ucap"), B(x0 + 3, 87, 143, 1214, 14, 14, "ucap")]
    m += [B(x0, 87, 155, 12, 14, 1790, "ucap"), B(x0 + 1208, 87, 155, 12, 14, 1790, "ucap")]
SGM["lattice-garimak"] = ("PVC 래티스 가림막 2.44m · 높이 2.0m (기둥받침·4×4 기둥 3개)", m, "0:%d|%d:%d|%d:%d|%d:%d" % (n1, n1, n2, n2, n3, n3, len(m)))

m = _wall(3000, 2400) + [B(0, 0, 0, 3000, 30, 30, "daru"), B(0, 0, 2370, 3000, 30, 30, "daru")]
_xs = [0, 400, 800, 1205, 1610, 2015, 2425, 2710, 2970]
m += [B(x, 0, 30, 30, 30, 2340, "daru") for x in _xs]
m += [B(a + 30, 0, 1185, b - a - 30, 30, 30, "daru") for a, b in zip(_xs, _xs[1:])]
m += [B(0, 30, 5, 1219, 12, 2390, "birch"), B(1221, 30, 5, 1218, 12, 2390, "birch"), B(2441, 30, 5, 559, 12, 2390, "birch")]
m += [B(0, 42, 5, 1219, 1, 2390, "birch2"), B(1221, 42, 5, 1218, 1, 2390, "birch2"), B(2441, 42, 5, 559, 1, 2390, "birch2")]
SGM["jajak-hapan-byeok"] = ("자작합판 벽 3.0×2.4m (12mm 세로 3장)", m, "0:3|3:20|20:23|23:26")

m = _wall(3000, 2400) + [B(995, 0, 0, 10, 1, 2400, "gap"), B(1995, 0, 0, 10, 1, 2400, "gap")]
m += [B(0, 0, 0, 999, 5, 2400, "factron"), B(1000, 0, 0, 999, 5, 2400, "factron"), B(2000, 0, 0, 1000, 5, 2400, "factron")]
m += [B(975, 5, 0, 50, 1, 2400, "sil"), B(1975, 5, 0, 50, 1, 2400, "sil"), B(0, 5, 2350, 3000, 1, 50, "sil"), B(0, 5, 0, 3000, 1, 50, "sil")]
SGM["factron-gyeollo"] = ("팩트론 결로 단열 벽 3.0×2.4m (단면접착 5T 세로 3장)", m, "0:1|1:3|3:6|6:10")

m = [B(0, 0, -100, 3600, 3000, 100, "conc"), B(0, 0, 0, 3600, 30, 30, "daru"), B(0, 2970, 0, 3600, 30, 30, "daru")]
_FX = [min(max(k * 300 - 15, 0), 3570) for k in range(13)]
m += [B(x, 30, 0, 30, 2940, 30, "daru") for k, x in enumerate(_FX) if k not in (4, 8)]
n1 = len(m)
m += [B(_FX[k], 30, 0, 30, 2940, 30, "gujo") for k in (4, 8)]
n2 = len(m)
def _texrow(i):
    y = i * 300; xs = [0, 600, 1200, 1800, 2400, 3000, 3600] if i % 2 == 0 else [0, 300, 900, 1500, 2100, 2700, 3300, 3600]
    return [B(a + 2, y + 2, 30, b - a - 4, 296, 12, "mtex") for a, b in zip(xs, xs[1:])]
for i in range(1, 9): m += _texrow(i)
n3 = len(m)
m += _texrow(0) + _texrow(9)
m += [B(-20, -20, 30, 3640, 20, 50, "white"), B(-20, 0, 30, 20, 3000, 50, "white")]
SGM["tex-cheonjang"] = ("천장 텍스(마이텍스) 교체 3.6×3.0m (아래에서 본 모습)", m, "0:%d|%d:%d|%d:%d|%d:%d" % (n1, n1, n2, n2, n3, n3, len(m)))

m = [B(0, 0, -12, 4200, 3000, 12, "hapan"), B(0, -20, -12, 4200, 20, 1200, "white"), B(-20, -20, -12, 20, 3020, 1200, "white")]
m += [B(x, 0, 0, 40, 10, 30, "wood2") for x in (300, 1300, 2300, 3300)] + [B(0, y, 0, 10, 40, 30, "wood2") for y in (400, 1400, 2400)]
n1 = len(m)
_HJ = [600, 2400, 1200, 3000, 1800, 3600]
def _hrow(r):
    y = 10 + r * 2980 / 43; j = _HJ[r % 6]
    return [B(12, y + 0.6, 0, j - 14, 68, 15, "maru"), B(j + 1, y + 0.6, 0, 4188 - j - 1, 68, 15, "maru")]
for r in range(3): m += _hrow(r)
n2 = len(m)
for r in range(3, 43): m += _hrow(r)
n3 = len(m)
m += [B(0, 0, 15, 4200, 9, 90, "white"), B(0, 9, 15, 9, 2991, 90, "white")]
SGM["wonmok-hurorying"] = ("원목 후로링 마루 4.2×3.0m (합판 바닥 위)", m, "0:%d|%d:%d|%d:%d|%d:%d" % (n1, n1, n2, n2, n3, n3, len(m)))

m = [B(0, 0, -100, 3000, 1500, 100, "conc"), B(0, 0, 0, 3000, 30, 30, "daru"), B(0, 1470, 0, 3000, 30, 30, "daru")]
m += [B(x, 30, 0, 30, 1440, 30, "daru") for x in (0, 400, 800, 1200, 1600, 2000, 2400, 2800, 2970)]
n1 = len(m)
def _lv(i): return [B(5, i * 300 + 1, 30, 2990, 298, 8, "living")] + [B(5, i * 300 + 150, 38, 2990, 2, 0.5, "lgroove")]
m += _lv(0) + _lv(1)
n2 = len(m)
m += _lv(2) + _lv(3) + _lv(4)
n3 = len(m)
m += [B(2300, 520, 38, 450, 450, 2, "lgroove"), B(2315, 535, 40, 420, 420, 2, "living")]
m += [B(-20, -20, 30, 3040, 20, 50, "white"), B(-20, 0, 30, 20, 1500, 50, "white")]
SGM["living-cheonjang"] = ("리빙 천장재 베란다 천장 3.0×1.5m (아래에서 본 모습)", m, "0:%d|%d:%d|%d:%d|%d:%d" % (n1, n1, n2, n2, n3, n3, len(m)))

m = _wall(2400, 2300)
m += [B(0, 0, z, 2400, 30, 30, "metal") for z in (35, 585, 1135, 1685, 2215)]
m += [B(10 + i * 160, 30, 5, 140, 15, 2290, "misong") for i in range(15)]
SGM["ganssal-artwall"] = ("집성판 간살 아트월 2.4×2.3m (미송 140mm 띠 15줄·20mm 간격)", m, "0:6|6:7|7:20|20:21")

# 샤시 둘레 창문 몰딩: 벽 2.4×2.4, 거친 개구부 1540×1240(x430~1970, z880~2120), 폼 20mm 링 → 1500×1200
m = [B(0, -200, 0, 430, 200, 2400, "conc"), B(1970, -200, 0, 430, 200, 2400, "conc"), B(430, -200, 0, 1540, 200, 880, "conc"), B(430, -200, 2120, 1540, 200, 280, "conc")]
m += [B(430, -200, 880, 1540, 80, 50, "white"), B(430, -200, 2070, 1540, 80, 50, "white"), B(430, -200, 930, 50, 80, 1140, "white"), B(1920, -200, 930, 50, 80, 1140, "white"), B(1180, -200, 930, 50, 80, 1140, "white")]
m += [B(480, -165, 930, 700, 12, 1140, "pc"), B(1230, -185, 930, 690, 12, 1140, "pc")]
m += [B(430, -120, 880, 1540, 120, 20, "foam"), B(430, -120, 2100, 1540, 120, 20, "foam"), B(430, -120, 900, 20, 120, 1200, "foam"), B(1950, -120, 900, 20, 120, 1200, "foam")]
n1 = len(m)
m += [B(450, -120, 2091, 1500, 120, 9, "white"), B(450, -120, 900, 1500, 120, 9, "white"), B(450, -120, 909, 9, 120, 1182, "white"), B(1941, -120, 909, 9, 120, 1182, "white")]
n2 = len(m)
m += [B(399, 0, 2091, 1602, 12, 60, "white"), B(399, 0, 849, 1602, 12, 60, "white"), B(399, 0, 909, 60, 12, 1182, "white"), B(1941, 0, 909, 60, 12, 1182, "white")]
n3 = len(m)
m += [B(459, -124, 2087, 1482, 4, 4, "sil"), B(459, -124, 909, 1482, 4, 4, "sil"), B(459, -124, 913, 4, 4, 1174, "sil"), B(1937, -124, 913, 4, 4, 1174, "sil")]
SGM["changmun-molding"] = ("샤시 둘레 창문 몰딩 마감 — 창 1.5×1.2m, 깊이 120mm", m, "0:%d|%d:%d|%d:%d|%d:%d" % (n1, n1, n2, n2, n3, n3, len(m)))

# 목조 벽 인슐레이션: 2×6 스터드 406 간격 3.6×2.4m, 바깥 OSB(-y), 실내 쪽(+y)에 단열재·방습 비닐·다루끼·석고보드
_st = [0] + [i * 406 - 19 for i in range(1, 9)] + [3562]
m = [B(-100, -200, -200, 3800, 500, 200, "conc"), B(0, -11, 0, 3600, 11, 2400, "osb"), B(0, 0, 0, 3600, 140, 38, "gujo"), B(0, 0, 2324, 3600, 140, 38, "gujo"), B(0, 0, 2362, 3600, 140, 38, "gujo")]
m += [B(x, 0, 38, 38, 140, 2286, "gujo") for x in _st]
n1 = len(m)
m += [B(a + 38, 2, 38, b - a - 38, 136, 2286, "gwool") for a, b in zip(_st, _st[1:])]
n2 = len(m)
m += [B(0, 140, 0, 3600, 1, 1800, "wrap"), B(0, 141, 1650, 3600, 1, 750, "wrap")]
n3 = len(m)
m += [B(0, 142, z, 3600, 30, 30, "daru") for z in (0, 300, 600, 900, 1200, 1500, 1800, 2100, 2370)]
n4 = len(m)
for k, x in enumerate((0, 900, 1800, 2700)):
    lo = 1800 if k % 2 == 0 else 600
    m += [B(x, 172, 10, 900, 12.5, lo, "gyp"), B(x, 172, 10 + lo, 900, 12.5, 2390 - lo, "gyp")]
SGM["insul-mokjo-byeok"] = ("목조 벽 인슐레이션 단열 3.6×2.4m (2×6 스터드·R-21·방습 비닐·석고보드 12.5T)", m, "0:%d|%d:%d|%d:%d|%d:%d" % (n2, n2, n3, n3, n4, n4, len(m)))

def _nz(y): return 190 + 0.76 * (-y)  # 계단 앞코 선 높이
m = [B(-100, -3000, -40, 1050, 3500, 40, "conc"), B(-100, -3000, 0, 100, 3500, 3200, "conc")]
m += [B(0, -3000, 190 * i, 850, 3000 - 250 * i, 190, "conc") for i in range(10)]
n1 = len(m)
m += [B(0, y, _nz(y + 12.5) + 880 - 45, 1, 25, 8, "mark") for y in range(-2450, 200, 25)]
_by = (50, -733, -1517, -2300)
m += [B(0, y - 20, _nz(y) + 880 - 70 - 60, 1, 40, 40, "mark") for y in _by]
n2 = len(m)
for y in _by:
    zb = _nz(y) + 880 - 70
    m += [B(1, y - 30, zb - 80, 8, 60, 60, "metal"), B(9, y - 8, zb - 60, 62, 16, 16, "metal"), B(62, y - 8, zb - 44, 16, 16, 36, "metal"), B(45, y - 25, zb - 8, 50, 50, 8, "metal")]
n3 = len(m)
m += [B(45, y, _nz(y + 12.5) + 880 - 70, 50, 25, 70, "misong") for y in range(-2450, 200, 25)]
n4 = len(m)
m += [B(0, 150, _nz(162.5) + 880 - 70, 45, 50, 70, "misong"), B(0, -2450, _nz(-2437.5) + 880 - 70, 45, 50, 70, "misong")]
SGM["gyedan-sonseuchim"] = ("계단 벽 손스침 설치 10단 (미송 집성 50×70·브라켓 4개)", m, "0:%d|%d:%d|%d:%d|%d:%d" % (n2, n2, n3, n3, n4, n4, len(m)))

m = _wall(3000, 2400) + [B(0, 0, z, 3000, 30, 30, "daru") for z in (0, 885, 1785, 2370)]
m += [B(c - 15, 0, 30, 30, 30, 2340, "daru") for c in (15, 400, 800, 1200, 1500, 1800, 2200, 2600, 2985)]
n2 = len(m)
for z0, hh, cuts in ((0, 900, (0, 1800, 3000)), (900, 900, (0, 1200, 3000)), (1800, 600, (0, 1800, 3000))):
    for a, b in zip(cuts, cuts[1:]):
        m.append(B(a + 1.5, 30, z0 + 1.5, b - a - 3, 9, hh - 3, "cboard"))
n3 = len(m)
m += [B(0, 39, 875, 3000, 1, 50, "mesh"), B(0, 39, 1775, 3000, 1, 50, "mesh"), B(1775, 39, 0, 50, 1, 900, "mesh"), B(1175, 39, 900, 50, 1, 900, "mesh"), B(1775, 39, 1800, 50, 1, 600, "mesh")]
n4 = len(m)
m += [B(0, 40, 0, 3000, 4, 1206, "grout")] + [B(c * 300 + 1.5, 44, r * 603 + 1.5, 297, 8, 600, "tilew") for r in range(2) for c in range(10)]
SGM["cement-board-byeok"] = ("시멘트보드 벽 3.0×2.4m (9T 타일 바탕)", m, "0:%d|%d:%d|%d:%d|%d:%d" % (n2, n2, n3, n3, n4, n4, len(m)))

m = _wall(3000, 2400) + [B(0, 0, z, 3000, 30, 30, "daru") for z in (0, 1185, 2370)]
m += [B(c - 15, 0, 30, 30, 30, 2340, "daru") for c in (15, 407, 813, 1220, 1627, 2033, 2440, 2720, 2985)]
n2 = len(m)
m += [B(a + 1.5, 30, 0, b - a - 3, 11.5, 2400, "hapan") for a, b in ((0, 1220), (1220, 2440), (2440, 3000))]
n3 = len(m)
for z0, hh, cuts in ((0, 900, (0, 1800, 3000)), (900, 900, (0, 900, 2700, 3000)), (1800, 600, (0, 1800, 3000))):
    for a, b in zip(cuts, cuts[1:]):
        m.append(B(a + 1, 41.5, z0 + 1, b - a - 2, 9.5, hh - 2, "gyp"))
n4 = len(m)
m += [B(0, 51, 875, 3000, 1, 50, "putty"), B(0, 51, 1775, 3000, 1, 50, "putty"), B(1775, 51, 0, 50, 1, 900, "putty"), B(875, 51, 900, 50, 1, 900, "putty"), B(2675, 51, 900, 50, 1, 900, "putty"), B(1775, 51, 1800, 50, 1, 600, "putty")]
m += [B(1200, 52, 1150, 600, 30, 400, "metal"), B(850, 82, 1000, 1300, 40, 740, "tvblack")]
SGM["hapan-bogang-byeok"] = ("합판 보강 TV 벽 3.0×2.4m (다루끼·합판 11.5mm·석고보드 9.5T)", m, "0:%d|%d:%d|%d:%d|%d:%d" % (n2, n2, n3, n3, n4, n4, len(m)))

H = 1400
m = [B(-100, 0, 0, 100, 3000, 2000, "conc"), B(2400, 0, 0, 100, 3000, H + 18, "conc")]
m += [B(0, 0, H - 140, 38, 3000, 140, "gujo"), B(2362, 0, H - 140, 38, 3000, 140, "gujo")]
_jc = (19, 407, 813, 1220, 1627, 2033, 2440, 2720, 2981)
m += [B(38, (a + b) / 2 - 8, H - 70 + (35 if i % 2 else -35) - 8, 3, 16, 16, "metal") for i, (a, b) in enumerate(zip(_jc, _jc[1:]))]
n2 = len(m)
for c in _jc:
    m.append(B(38, c - 19, H - 140, 2324, 38, 140, "gujo"))
    for x0 in (38, 2302):
        m += [B(x0, c - 21, H - 140, 60, 2, 112, "metal"), B(x0, c + 19, H - 140, 60, 2, 112, "metal"), B(x0, c - 21, H - 143, 60, 42, 3, "metal")]
n3 = len(m)
m += [B(1201, a + 19, H - 140, 38, b - a - 38, 140, "gujo") for a, b in zip(_jc, _jc[1:])]
n4 = len(m)
for x0, w, cuts in ((0, 1220, (0, 2440, 3000)), (1220, 1180, (0, 1220, 3000))):
    for a, b in zip(cuts, cuts[1:]):
        m.append(B(x0 + 1, a + 1, H, w - 2, b - a - 2, 18, "osb"))
SGM["darak-jangseon-badak"] = ("수납 다락 바닥 3.0×2.4m (구조목 2×6 장선·LUS26·OSB TG 18.3mm)", m, "0:%d|%d:%d|%d:%d|%d:%d" % (n2, n2, n3, n3, n4, n4, len(m)))

MAT["cedar"] = ((196, 128, 92), True)
m = [B(0, -111, 0, 3000, 100, 2400, "conc"), B(0, -11, 0, 3000, 11, 2400, "osb"), B(0, 0, 0, 3000, 1, 2400, "wrap")]
_bx = [round(i * (3000 - 38) / 8) for i in range(9)]
m += [B(x, 1, 0, 38, 38, 2400, "bangbu") for x in _bx] + [B(0, 1, -8, 3000, 40, 8, "mesh")]
n2 = len(m)
_rz = [10 + i * 98 for i in range(24)]
m += [B(0, 39, z, 3000, 19, 90, "cedar") for z in _rz[:4]]
n3 = len(m)
m += [B(0, 39, z, 3000, 19, 90, "cedar") for z in _rz[4:]]
n4 = len(m)
m += [B(0, 58, 0, 90, 19, 2400, "stained"), B(2910, 58, 0, 90, 19, 2400, "stained")]
SGM["jeoksammok-oebyeok"] = ("적삼목 외벽 판벽 3.0×2.4m (방부목 2×2 통기 각재·1×4 가로 24줄·8mm 간격)", m, "0:%d|%d:%d|%d:%d|%d:%d" % (n2, n2, n3, n3, n4, n4, len(m)))

# 다락 경사 천장 단열: 경사면을 펼쳐 세운 모습. 지붕 OSB(-y), 2×8 서까래 600 간격(깊이 185, +y가 실내), 래프트벤트·아이소핑크 2겹·다루끼·석고보드
MAT["rvent"] = ((214, 220, 226), False)
_rf = [0] + [i * 600 - 19 for i in range(1, 6)] + [3562]
m = [B(0, -11, 0, 3600, 11, 2400, "osb")]
m += [B(x, 0, 0, 38, 185, 2400, "gujo") for x in _rf]
m += [B(a + 38, 0, 0, b - a - 38, 25, 2400, "rvent") for a, b in zip(_rf, _rf[1:])]
n1 = len(m)
for a, b in zip(_rf, _rf[1:]):
    for z0, h in ((0, 900), (900, 900), (1800, 600)):
        m.append(B(a + 39, 26, z0 + 1, b - a - 40, 50, h - 2, "pink"))
n2 = len(m)
for a, b in zip(_rf, _rf[1:]):
    for z0, h in ((0, 600), (600, 900), (1500, 900)):
        m.append(B(a + 39, 77, z0 + 1, b - a - 40, 50, h - 2, "pink"))
m += [B(0, 185, z, 3600, 30, 30, "daru") for z in (0, 300, 600, 900, 1200, 1500, 1800, 2100, 2370)]
n3 = len(m)
for k, x in enumerate((0, 900, 1800, 2700)):
    lo = 1800 if k % 2 == 0 else 600
    m += [B(x, 215, 0, 900, 12.5, lo, "gyp"), B(x, 215, lo, 900, 12.5, 2400 - lo, "gyp")]
SGM["gyeongsa-cheonjang-dangyeol"] = ("다락 경사 천장 단열 3.6×2.4m (서까래 600·래프트벤트·아이소핑크 2겹)", m, "0:%d|%d:%d|%d:%d|%d:%d" % (n1, n1, n2, n2, n3, n3, len(m)))

if __name__ == "__main__":
    root = os.path.dirname(os.path.abspath(__file__))
    od = os.path.join(root, "assets", "mandeul"); os.makedirs(od, exist_ok=True)
    only = set(sys.argv[1:])
    TXT = mk_steps_text(root)
    sys.path.insert(0, root)
    from sigong_data import SG as _SG
    SGT = {x[0]: x[6] for x in _SG}
    od2 = os.path.join(root, "assets", "sigongbeop"); os.makedirs(od2, exist_ok=True)
    for slug, (label, boxes, spec) in SGM.items():
        if only and slug not in only: continue
        render(slug, boxes, os.path.join(od2, slug + ".jpg"), label)
        render_steps(slug, boxes, os.path.join(od2, slug + "-steps.jpg"), label.split(" — ")[0].split(" (")[0] + " 순서", SGT.get(slug, []), spec)
        print("ok", slug)
    for slug, (label, boxes) in MODELS.items():
        if only and slug not in only: continue
        render(slug, boxes, os.path.join(od, slug + ".jpg"), label)
        if slug in STEPS and slug in TXT:
            render_steps(slug, boxes, os.path.join(od, slug + "-steps.jpg"), TXT[slug][0], TXT[slug][1], STEPS[slug])
        print("ok", slug)
