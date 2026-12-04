# make_sketches.py 가 불러 쓰는 v2 컷 그림(카페인 중심). 도형 도우미는 make_sketches.py 에 있다.
import math


def person(d, cx, cy, col=(230, 200, 170), yawn=True):
    d.ellipse([cx - 16, cy - 18, cx + 16, cy + 14], fill=col)                 # 머리
    d.rectangle([cx - 20, cy + 16, cx + 20, cy + 60], fill=(70, 90, 140))     # 몸
    d.rectangle([cx - 8, cy - 6, cx - 3, cy - 4], fill=(30, 30, 30)); d.rectangle([cx + 3, cy - 6, cx + 8, cy - 4], fill=(30, 30, 30))
    if yawn:
        d.ellipse([cx - 5, cy + 1, cx + 5, cy + 11], fill=(90, 30, 30))


def battery(d, x, y, cells=1, col=(255, 80, 80)):
    d.rectangle([x, y, x + 26, y + 12], outline=(235, 240, 255)); d.rectangle([x + 26, y + 3, x + 28, y + 9], fill=(235, 240, 255))
    for i in range(cells):
        d.rectangle([x + 2 + i * 6, y + 2, x + 6 + i * 6, y + 10], fill=col)


def head3d(d, cx, cy, glass):
    d.ellipse([cx - 45, cy - 55, cx + 45, cy + 40], outline=glass, width=1)
    d.rectangle([cx - 18, cy + 38, cx + 18, cy + 70], outline=glass)
    # 뇌: 주름 몇 줄
    d.ellipse([cx - 32, cy - 42, cx + 32, cy + 8], fill=(200, 140, 170), outline=(255, 190, 210))
    for k in range(-24, 25, 10):
        d.arc([cx + k - 8, cy - 36, cx + k + 8, cy - 4], 200, 340, fill=(150, 90, 120))


def torso(d, glass, dot):
    d.ellipse([70, 20, 110, 60], outline=glass)                         # 머리
    d.rounded_rectangle([45, 62, 135, 225], 18, outline=glass)          # 몸통
    d.line([90, 48, 90, 120], fill=(230, 160, 160), width=3)            # 입 → 식도
    d.ellipse([80, 115, 115, 145], outline=(230, 160, 160), width=2)     # 위
    for y in range(150, 200, 8):                                          # 장
        d.arc([65, y, 115, y + 12], 0, 180, fill=(230, 160, 160))
    d.line([125, 210, 125, 40], fill=(220, 60, 70), width=2)            # 혈관(위로)
    for (x, y) in [(90, 60), (90, 95), (98, 130), (110, 160), (122, 150), (125, 110), (125, 80)]:
        d.rectangle([x - 1, y - 1, x + 2, y + 2], fill=dot)


def cut_v2(no, M):
    canvas, tag, synapse, particles, qmark, big = M.canvas, M.tag, M.synapse, M.particles, M.qmark, M.big
    RED, WHITE, YEL, GLASS, PURP, BROWN, SKY, GREY = M.RED, M.WHITE, M.YEL, M.GLASS, M.PURP, M.BROWN, M.SKY, M.GREY
    im, d = canvas()
    if no == 1:
        person(d, 90, 130); battery(d, 77, 82); d.text((112, 70), "Zz", fill=PURP)
        d.rectangle([30, 195, 150, 205], fill=(110, 80, 60)); tag(d, "DOT", YEL)
    elif no == 2:
        head3d(d, 90, 130, GLASS); qmark(d); tag(d, "3D", SKY)
    elif no == 3:
        synapse(d); d.line([150, 180, 150, 195], fill=WHITE); d.text((122, 197), "receptor", fill=WHITE); tag(d, "3D", SKY)
    elif no == 4:
        synapse(d); particles(d, 26, (15, 100, 165, 155), PURP, 4)
        d.ellipse([130, 20, 165, 55], outline=WHITE); d.line([147, 37, 147, 24], fill=WHITE); d.line([147, 37, 158, 44], fill=WHITE)
        d.rectangle([10, 290, 16, 296], fill=PURP); d.text((20, 288), "adenosine", fill=WHITE); tag(d, "3D>DOT", SKY)
    elif no == 5:
        synapse(d, [PURP] * 5); particles(d, 18, (15, 100, 165, 155), PURP, 5); d.text((20, 25), "Zz", fill=PURP)
        battery(d, 130, 25); qmark(d, "!"); tag(d, "DOT", YEL)
    elif no == 6:
        d.rounded_rectangle([65, 60, 115, 190], 5, outline=GLASS); d.rectangle([68, 56, 112, 60], fill=(160, 165, 175))
        particles(d, 18, (70, 80, 110, 185), BROWN, 6, r=3); qmark(d)
        d.rectangle([10, 290, 16, 296], fill=BROWN); d.text((20, 288), "caffeine", fill=WHITE); tag(d, "3D", SKY)
    elif no == 7:
        torso(d, GLASS, BROWN); d.text((8, 120), "stomach", fill=WHITE); d.text((130, 225), "blood", fill=(220, 60, 70)); tag(d, "3D", SKY)
    elif no == 8:
        d.ellipse([45, 30, 135, 110], fill=(200, 140, 170))
        d.arc([38, 22, 142, 118], 0, 360, fill=YEL, width=2); d.text((140, 70), "gate", fill=YEL)
        d.line([90, 300, 90, 112], fill=(220, 60, 70), width=4)
        for y in (260, 220, 180, 140, 100, 80):
            d.rectangle([88, y, 92, y + 4], fill=BROWN)
        tag(d, "3D>DOT", SKY)
    elif no == 9:
        d.ellipse([50, 60, 130, 140], outline=WHITE, width=2)
        d.pieslice([52, 62, 128, 138], -90, 90, fill=(110, 80, 60)); d.text((62, 150), "~30 min", fill=YEL)
        d.ellipse([60, 190, 120, 240], fill=(200, 140, 170)); d.line([105, 195, 105, 175], fill=BROWN, width=2); d.rectangle([105, 175, 118, 182], fill=BROWN)
        d.text((22, 290), "varies by person", fill=GREY); tag(d, "DOT", YEL)
    elif no == 10:
        synapse(d, [BROWN, BROWN, BROWN, PURP, BROWN]); particles(d, 14, (15, 100, 165, 155), PURP, 10)
        d.text((20, 25), "Zz", fill=GREY); d.line([18, 24, 36, 36], fill=RED); tag(d, "DOT", YEL)
    elif no == 11:
        synapse(d, [BROWN] * 5); particles(d, 34, (15, 95, 165, 155), PURP, 11); qmark(d, "!"); tag(d, "DOT", YEL)
    else:
        return None
    return big(im)
