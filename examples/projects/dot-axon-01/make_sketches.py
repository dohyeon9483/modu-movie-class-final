"""스토리보드용 컷 스케치(sketches/cNN.png) — PIL 로 180×320 도트 해상도에 그려 ×3 으로 키움. 과금 · 다운로드 없음.
3D 컷은 «3D» 표, 도트 컷은 «DOT» 표를 왼쪽 위에. 실제 시안이 아니라 구도 메모용.
    python -I -X utf8 make_sketches.py   →  sketches/c01.png … c15.png, scenes.json 의 sketch 칸 채움
"""
import json, math, random
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
OUT = HERE / "sketches"; OUT.mkdir(exist_ok=True)
W, H, S = 180, 320, 3
BG, FLOOR = (20, 26, 44), (29, 37, 64)
BLUE, BLUE2, RED, WHITE = (47, 91, 255), (111, 149, 255), (255, 48, 72), (235, 240, 255)
YEL, GLASS, PURP, BROWN, SKY = (255, 216, 74), (159, 214, 255), (170, 110, 255), (170, 110, 60), (120, 220, 255)
GREY, DARK = (90, 100, 130), (10, 11, 16)


def canvas():
    im = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(im)
    d.rectangle([0, 230, W, H], fill=FLOOR)
    return im, d


def tag(d, txt, col):
    d.rectangle([3, 3, 3 + 6 * len(txt) + 4, 13], fill=col); d.text((5, 3), txt, fill=DARK)


def ad(d):
    d.rectangle([110, 3, 176, 13], fill=(60, 60, 70)); d.text((113, 3), "AD/virtual", fill=WHITE)


def branches(d, cx, cy, col, depth=4, ang=-90, ln=22, seed=1, w=1):
    random.seed(seed)
    def br(x, y, a, l, k):
        if k == 0 or l < 3: return
        x2, y2 = x + l * math.cos(math.radians(a)), y + l * math.sin(math.radians(a))
        d.line([x, y, x2, y2], fill=col, width=w)
        for da in (-28, 26):
            br(x2, y2, a + da + random.randint(-8, 8), l * 0.68, k - 1)
    for a in range(0, 360, 60):
        br(cx, cy, a + ang, ln, depth)


def can(d, x, y, w=44, h=120, col=BLUE, glass=False, label=True):
    body = GLASS if glass else (16, 16, 20)
    d.rounded_rectangle([x, y, x + w, y + h], 5, fill=None if glass else body, outline=GLASS if glass else GREY, width=1)
    d.rectangle([x + 3, y - 4, x + w - 3, y], fill=(160, 165, 175))
    branches(d, x + 14, y + h * 0.45, col, depth=3, ln=9, seed=x)
    if label:
        for i, ch in enumerate("AXON"):
            d.text((x + w - 11, y + 18 + i * 14), ch, fill=col)


def neuron(d, cx, cy, col=GLASS, axon_len=90, labels=False):
    branches(d, cx, cy, col, depth=3, ang=180, ln=12, seed=7)
    d.ellipse([cx - 9, cy - 9, cx + 9, cy + 9], outline=col, fill=(40, 60, 90))
    d.line([cx + 9, cy, cx + 9 + axon_len, cy], fill=col, width=2)
    ex = cx + 9 + axon_len
    for a in (-30, 0, 30):
        d.line([ex, cy, ex + 10 * math.cos(math.radians(a)), cy + 10 * math.sin(math.radians(a))], fill=col)
    if labels:
        for (lx, ly, tx, txt) in [(cx - 25, cy - 20, (8, 60), "dendrite"), (cx, cy, (60, 95), "soma"), (cx + 60, cy, (100, 160), "AXON")]:
            d.line([lx, ly, tx[0] + 10, tx[1] + 10], fill=WHITE)
            d.text(tx, txt, fill=YEL if txt == "AXON" else WHITE)


def particles(d, n, box, col, seed, r=2):
    random.seed(seed)
    for _ in range(n):
        x, y = random.randint(box[0], box[2]), random.randint(box[1], box[3])
        d.rectangle([x, y, x + r, y + r], fill=col)


def synapse(d, receptors_fill=None):
    # 위: 축삭 끝(둥근 단추), 아래: 받는 막 + 컵 모양 수용체 5개
    d.pieslice([40, 40, 140, 140], 0, 180, fill=(40, 60, 90), outline=GLASS)
    d.line([90, 20, 90, 90], fill=GLASS, width=3)
    d.rectangle([10, 170, 170, 180], fill=(40, 60, 90), outline=GLASS)
    for i in range(5):
        x = 22 + i * 32
        d.line([x, 160, x, 170], fill=GLASS); d.line([x + 10, 160, x + 10, 170], fill=GLASS); d.line([x, 170, x + 10, 170], fill=GLASS)
        if receptors_fill:
            c = receptors_fill[i]
            if c: d.rectangle([x + 3, 162, x + 7, 167], fill=c)


def qmark(d, ch="?", col=YEL):
    d.text((84, 205), ch, fill=col); d.rectangle([80, 202, 98, 218], outline=col)


def big(im):
    return im.resize((W * S, H * S), Image.NEAREST)


def cut(no):
    im, d = canvas()
    if no == 1:
        d.rounded_rectangle([68, 70, 112, 190], 5, fill=(12, 12, 16)); branches(d, 82, 124, BLUE, depth=3, ln=9, seed=68); tag(d, "DOT", YEL)
    elif no == 2:
        can(d, 68, 70); qmark(d); tag(d, "3D", SKY)
    elif no == 3:
        can(d, 40, 70, glass=True, label=False); neuron(d, 120, 120, axon_len=40); tag(d, "3D", SKY)
    elif no == 4:
        neuron(d, 50, 130, labels=True); d.text((40, 115), ">", fill=YEL); tag(d, "3D", SKY)
    elif no == 5:
        for i in range(6):
            d.rectangle([10 + i * 28, 120, 32 + i * 28, 140], fill=(60, 80, 120), outline=GLASS)
        d.line([0, 130, W, 130], fill=GLASS, width=2); d.rectangle([90, 126, 97, 133], fill=YEL); d.rectangle([118, 126, 125, 133], fill=YEL)
        tag(d, "3D>DOT", SKY)
    elif no == 6:
        d.line([0, 130, 150, 130], fill=GLASS, width=3); d.text((60, 145), "AXON", fill=YEL); qmark(d, "!"); tag(d, "DOT", YEL)
    elif no == 7:
        synapse(d); d.rectangle([140, 200, 160, 218], outline=BROWN); d.text((146, 205), "c", fill=BROWN); qmark(d); tag(d, "3D", SKY)
    elif no == 8:
        synapse(d, [SKY, None, SKY, None, SKY]); particles(d, 14, (40, 100, 140, 155), SKY, 8); tag(d, "3D>DOT", SKY)
    elif no == 9:
        synapse(d, [PURP] * 5); particles(d, 30, (15, 100, 165, 155), PURP, 9)
        d.ellipse([130, 20, 165, 55], outline=WHITE); d.line([147, 37, 147, 24], fill=WHITE); d.line([147, 37, 158, 40], fill=WHITE)
        d.text((20, 25), "Zz", fill=PURP); tag(d, "DOT", YEL)
    elif no == 10:
        synapse(d, [BROWN, BROWN, PURP, BROWN, BROWN]); particles(d, 14, (15, 100, 165, 155), PURP, 10); particles(d, 8, (15, 100, 165, 155), BROWN, 11)
        d.text((20, 25), "Zz", fill=GREY); d.line([18, 24, 36, 36], fill=RED); tag(d, "DOT", YEL)
    elif no == 11:
        synapse(d, [BROWN] * 5); particles(d, 30, (15, 100, 165, 155), PURP, 12); qmark(d, "!"); tag(d, "DOT", YEL)
    elif no == 12:
        can(d, 68, 70); qmark(d); ad(d); tag(d, "3D", SKY)
    elif no == 13:
        can(d, 40, 40, w=90, h=200, label=False)
        d.rectangle([50, 200, 120, 228], fill=(16, 16, 20)); d.text((54, 204), "High caffeine", fill=WHITE); d.text((54, 216), "355 mL", fill=WHITE)
        d.line([120, 210, 150, 255], fill=YEL); d.text((110, 258), "label", fill=YEL); ad(d); tag(d, "3D", SKY)
    elif no == 14:
        d.text((20, 70), "adult max / day", fill=WHITE)
        for i in range(20):
            d.rectangle([20 + i * 7, 100, 25 + i * 7, 160], fill=YEL)
        d.text((60, 170), "400mg", fill=YEL); d.text((20, 290), "src: MFDS", fill=GREY); ad(d); tag(d, "DOT", YEL)
    elif no == 15:
        for x, c in ((20, BLUE), (68, RED), (116, WHITE)):
            can(d, x, 70, col=c)
        d.text((72, 205), "AXON", fill=WHITE); d.text((10, 295), "virtual product notice", fill=GREY); ad(d); tag(d, "3D", SKY)
    return big(im)


import sys; sys.path.insert(0, str(HERE))
from sketch_cuts_v2 import cut_v2   # v2: 1~11번은 카페인 컷, 12~15번(AXON)은 위 cut() 그대로
scenes_path = HERE / "scenes.json"
doc = json.loads(scenes_path.read_text(encoding="utf-8"))
for s in doc["scenes"]:
    p = OUT / f"c{s['no']:02d}.png"; (cut_v2(s["no"], sys.modules[__name__]) or cut(s["no"])).save(p)
    s["sketch"] = f"sketches/{p.name}"
scenes_path.write_text(json.dumps(doc, ensure_ascii=False, indent=2), encoding="utf-8")
print("sketches:", len(doc["scenes"]))
