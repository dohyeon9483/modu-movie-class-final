"""dot-axon-01 스토리보드 v4 — 레퍼런스 비교(assets/ref-compare.md) 반영: 무대 4개 · 캐릭터 · 위쪽 짧은 글자 · 숫자 주인공 · 3D 는 유리 + 흰 선 + 빛.
컷 길이는 format-dot-science 틀 공식(0.6 + 글자 수 × 0.075 + 1.0). 스케치는 PIL 로 그림(과금 없음).
    python -I -X utf8 make_storyboard_v4.py  →  scenes.json · storyboard.md · sketches_v4/c01.png …
"""
import json, math, random
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
OUT = HERE / "sketches_v4"; OUT.mkdir(exist_ok=True)
LOOK, PER, HOLD = 0.6, 0.075, 1.0
FONT = "C:/Windows/Fonts/malgunbd.ttf"

# (무대, 방식, 위쪽 글자, 화면, 소리, 근거, 최소 길이)
CUTS = [
  ("A 책상", "dot", "졸음, 카페인으로\n없앨 수 있을까?",
   "꽉 찬 도트 방(벽지 · 밤 창문 · 스탠드). 책상 앞 사람이 크게 하품, 머그 김, 모니터 빛. 머리 위 배터리 한 칸 깜빡. 위쪽 짧은 도트 글자, «카페인» 노란색", "8비트 하품 · «?»", "질문(사실 아님)", 0),
  ("B 3D 머리", "3d", "답은 뇌 속\n작은 «자리»에",
   "카메라가 사람 머리로 들어가 유리 머리(흰 모서리 선) 속 빛나는 뇌. 별 있는 어두운 배경, 주황 · 파랑 빛 입자가 뇌 안 한 점으로 모이며 다가감(ref-03 결)", "휙 · 반짝", "F5", 0),
  ("C 시냅스 무대", "to-dot", "오래 깨어 있으면\n아데노신이 쌓여요",
   "3D → 도트로 넘어가며 화면 가득 시냅스 단면 무대(위 = 신경 끝 조직, 아래 = 받는 막과 의자 모양 수용체 5개). 졸린 얼굴의 보라 아데노신이 하나씩 떨어지고 오른쪽 위 큰 숫자 ×1 → ×18 이 올라감", "톡톡 + 숫자 틱", "F6", 0),
  ("C 시냅스 무대", "dot", "자리에 앉으면\n'피곤해' 신호!",
   "같은 무대. 아데노신이 의자에 털썩 앉고 머리 위 «Zzz» 말풍선, 막 아래로 보라 신호 물결이 퍼짐", "털썩 ×5 · 하강음 · «!»", "F7 F20", 0),
  ("C 시냅스 무대", "dot", "마시고 약 30분,\n카페인 도착",
   "같은 무대 위쪽에서 눈 뜬 갈색 카페인 캐릭터들이 내려옴. 왼쪽 위 큰 숫자 0 → 30분 카운트. 아래 작게 «사람마다 다를 수 있어요»", "타이머 틱 · 딩", "F17 F19", 0),
  ("C 시냅스 무대", "dot", "자리를 먼저\n막아 버려요",
   "카페인이 «비켜!» 하며 아데노신을 밀어내고 의자에 앉음. 쫓겨난 아데노신은 «?!», «Zzz» 말풍선이 하나씩 꺼짐", "딱 ×4 · 삑", "F8", 0),
  ("C 시냅스 무대", "dot", "피로는 그대로,\n신호만 가린 것!",
   "카메라가 살짝 빠지며 의자는 전부 카페인, 그 위로 아데노신이 잔뜩 쌓여 땀 흘리는 그림. 큰 숫자 «아데노신 ×18 그대로»", "«!» · 흔들림", "F8 F9", 0),
  ("D 숫자 무대", "dot", "성인 하루 최대\n400mg 이하",
   "꽉 찬 도트 부엌 선반 배경. 가운데 거대한 도트 숫자가 0 → 400mg 으로 올라가고, 그 아래 게이지가 노랗게 참. 아래 작게 «출처: 식품의약품안전처»", "숫자 틱(점점 빠르게) · 딩", "F10", 0),
  ("D 숫자 무대", "dot", "커피 4잔이면\n넘을 수 있어요",
   "같은 무대. 커피잔 4개가 하나씩 떨어지며 숫자가 400 을 넘어 빨갛게 깜빡(넘는 정도의 숫자는 쓰지 않고 «400+»). 게이지 끝이 빨강", "착지 ×4 · 경고음", "F22", 0),
  ("D 숫자 무대", "dot", "넘치면 두근거림 ·\n불안이 올 수 있어요",
   "작은 사람 캐릭터의 심장이 크게 쿵쿵, 머리 위 번개 표시(불안 · 신경과민). 배경 빨간 비네팅이 박동에 맞춰 깜빡", "심장 박동 · 경고", "F21", 0),
  ("A 책상", "dot", "그래서 양을 알고\n마시는 게 중요해요",
   "처음 방으로 돌아옴(같은 구도). 사람이 캔 옆면 표시를 들여다봄, 배터리는 그대로 한 칸(효능 표현 없음)", "«!» · 정리음", "F9 F10", 0),
  ("E AXON(광고)", "3d", "AXON은 캔에\n«고카페인 함유» 표시",
   "유리처럼 반사하는 3D AXON 캔(검정 무광 + 파란 신경 무늬가 은은히 빛남), 흰 모서리 선 · 빛 번짐. 캔 아래 표기 쪽으로 카메라가 내려가 이름표 «고카페인 함유 · 355mL». 왼쪽 위 «광고 · 가상 제품»", "캔 따는 칙 · 이름표", "F13 F14", 0),
  ("E AXON(광고)", "3d", "알고 마시는 에너지,\nAXON",
   "블루 · 레드 · ZERO 세 캔이 빛 입자 속에 나란히. 아래 가상 제품 고지 두 줄. 마지막 0.5초 첫 방 도트 화면으로 돌아가 반복 재생이 이어짐", "8비트 징글", "F14 F16", 3.6),
]

# ───────── 스케치 ─────────
W, H, S = 180, 320, 3
f = lambda n: ImageFont.truetype(FONT, n)
BG = (16, 20, 40); PUR, PUR2 = (176, 124, 255), (122, 79, 208); BRN, BRN2 = (216, 150, 79), (148, 89, 42)


def room(d, calm=False):
    for x in range(0, W, 8): d.rectangle([x, 0, x + 3, 200], fill=(40, 46, 82)); d.rectangle([x + 4, 0, x + 7, 200], fill=(34, 40, 72))
    d.rectangle([12, 30, 70, 90], fill=(20, 30, 70), outline=(120, 90, 60), width=3); d.ellipse([48, 38, 62, 52], fill=(250, 230, 150))
    for sx, sy in [(22, 46), (34, 70), (56, 76)]: d.point((sx, sy), fill=(255, 255, 255))
    d.rectangle([0, 200, W, H], fill=(70, 46, 30)); [d.line([0, y, W, y], fill=(58, 38, 24)) for y in range(206, H, 8)]
    d.rectangle([10, 196, 170, 204], fill=(150, 100, 62))
    d.rectangle([118, 150, 164, 184], fill=(30, 34, 52)); d.rectangle([121, 153, 161, 181], fill=(95, 143, 232))
    d.rectangle([56, 148, 106, 198], fill=(61, 95, 168)); d.ellipse([60, 104, 102, 148], fill=(229, 185, 143)); d.chord([60, 100, 102, 130], 180, 360, fill=(44, 34, 30))
    if calm:
        d.line([70, 124, 78, 124], fill=(40, 30, 30), width=2); d.line([86, 124, 94, 124], fill=(40, 30, 30), width=2); d.arc([74, 130, 90, 140], 20, 160, fill=(90, 30, 40), width=2)
        d.rectangle([108, 160, 122, 196], fill=(14, 14, 18), outline=(47, 91, 255))
    else:
        d.line([70, 122, 78, 126], fill=(40, 30, 30), width=2); d.line([86, 126, 94, 122], fill=(40, 30, 30), width=2); d.ellipse([76, 130, 88, 144], fill=(122, 38, 48))
        d.text((112, 86), "Z", font=f(16), fill=PUR); d.text((126, 74), "z", font=f(12), fill=PUR)
    d.rectangle([24, 176, 44, 196], fill=(240, 236, 228)); d.arc([40, 180, 50, 192], 270, 90, fill=(200, 194, 180), width=2)
    d.rectangle([66, 80, 94, 92], outline=(233, 240, 255), width=2); d.rectangle([69, 83, 74, 89], fill=(255, 74, 90))


def synapse(d):
    d.rectangle([0, 0, W, H], fill=(30, 22, 48))
    for y in range(0, 120, 10):
        for x in range((y // 10) % 2 * 10, W, 20): d.ellipse([x - 9, y - 7, x + 9, y + 7], fill=(64, 92, 150), outline=(40, 62, 110))
    d.chord([-20, 60, 200, 150], 0, 180, fill=(52, 82, 140), outline=(159, 214, 255))
    for x in range(10, W, 22): d.ellipse([x, 92, x + 9, 101], outline=(143, 208, 255))
    d.rectangle([0, 222, W, 236], fill=(47, 85, 144))
    for x in range(0, W, 6): d.rectangle([x, 222, x + 3, 225], fill=(75, 120, 189))
    for y in range(238, H, 9):
        for x in range((y // 9) % 2 * 9, W, 18): d.ellipse([x - 8, y - 4, x + 8, y + 4], fill=(56, 40, 80), outline=(44, 30, 64))
    for i in range(5):
        x = 10 + i * 34; d.rectangle([x, 204, x + 4, 222], fill=(111, 224, 200)); d.rectangle([x + 18, 204, x + 22, 222], fill=(111, 224, 200)); d.rectangle([x, 216, x + 22, 222], fill=(111, 224, 200))


def blob(d, x, y, kind, face="sleepy"):
    c1, c2 = (PUR, PUR2) if kind == "ade" else (BRN, BRN2)
    d.ellipse([x - 7, y - 6, x + 7, y + 6], fill=c1, outline=(5, 6, 12)); d.chord([x - 7, y - 6, x + 7, y + 6], 20, 160, fill=c2)
    if face == "sleepy": d.line([x - 4, y - 1, x - 1, y - 1], fill=(5, 6, 12)); d.line([x + 1, y - 1, x + 4, y - 1], fill=(5, 6, 12))
    else: d.rectangle([x - 4, y - 3, x - 2, y], fill=(255, 255, 255)); d.rectangle([x + 2, y - 3, x + 4, y], fill=(255, 255, 255)); d.point((x - 3, y - 1), fill=(0, 0, 0)); d.point((x + 3, y - 1), fill=(0, 0, 0))


def bubble(d, x, y, txt, col=(255, 255, 255)):
    w = 6 * len(txt) + 10; d.rectangle([x, y, x + w, y + 14], fill=col, outline=(5, 6, 12)); d.text((x + 4, y), txt, font=f(10), fill=(20, 20, 30))


def bignum(d, x, y, txt, col=(255, 216, 74), n=26):
    for dx, dy in [(-2, 0), (2, 0), (0, -2), (0, 2)]: d.text((x + dx, y + dy), txt, font=f(n), fill=(5, 6, 12))
    d.text((x, y), txt, font=f(n), fill=col)


def glass_bg(d):
    d.rectangle([0, 0, W, H], fill=(8, 10, 18)); r = random.Random(3)
    for _ in range(60): d.point((r.randrange(W), r.randrange(H)), fill=(200, 210, 255))


def sketch(no):
    im = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(im)
    if no == 1: room(d)
    elif no == 2:
        glass_bg(d); d.ellipse([30, 60, 150, 200], outline=(233, 246, 255), width=2); d.rectangle([66, 196, 114, 250], outline=(233, 246, 255), width=2)
        d.ellipse([52, 80, 128, 140], fill=(239, 156, 194)); r = random.Random(5)
        for _ in range(40): a = r.random() * 6.28; rr = r.random() * 70; d.point((90 + math.cos(a) * rr, 110 + math.sin(a) * rr), fill=(255, 160, 60) if r.random() < .5 else (90, 170, 255))
        d.ellipse([100, 104, 112, 116], outline=(255, 216, 74), width=2)
    elif 3 <= no <= 7:
        synapse(d); r = random.Random(no)
        n = {3: 12, 4: 8, 5: 10, 6: 10, 7: 22}[no]
        for _ in range(n): blob(d, 10 + r.random() * 160, 130 + r.random() * 60, "ade")
        if no == 3: bignum(d, 112, 8, "×18")
        if no in (4,): [blob(d, 21 + i * 34, 212, "ade") for i in range(5)]; bubble(d, 40, 160, "Zzz"); bubble(d, 110, 176, "Zzz")
        if no == 5:
            [blob(d, 30 + i * 30, 40 + (i % 2) * 20, "caf", "open") for i in range(5)]; bignum(d, 8, 8, "30분"); [blob(d, 21 + i * 34, 212, "ade") for i in range(5)]
        if no == 6: [blob(d, 21 + i * 34, 212, "caf", "open") for i in (0, 1, 2, 4)]; blob(d, 123, 212, "ade"); bubble(d, 20, 186, "비켜!", (255, 216, 74)); bubble(d, 120, 170, "?!")
        if no == 7: [blob(d, 21 + i * 34, 212, "caf", "open") for i in range(5)]; bignum(d, 20, 8, "아데노신 ×18", (176, 124, 255), 18)
    elif no in (8, 9):
        d.rectangle([0, 0, W, H], fill=(36, 30, 40))
        for y in (70, 150, 230): d.rectangle([0, y, W, y + 6], fill=(110, 76, 50))
        for i, x in enumerate(range(10, W, 26)): d.rectangle([x, 50, x + 14, 70], fill=[(220, 80, 80), (80, 140, 220), (240, 200, 80)][i % 3])
        bignum(d, 30, 100, "400+" if no == 9 else "400mg", (255, 90, 90) if no == 9 else (255, 216, 74), 34)
        d.rectangle([14, 160, 166, 176], outline=(233, 240, 255), width=2); d.rectangle([17, 163, 163 if no == 9 else 150, 173], fill=(255, 74, 90) if no == 9 else (255, 216, 74))
        if no == 9:
            for i in range(4): d.rectangle([20 + i * 38, 200, 44 + i * 38, 222], fill=(240, 236, 228)); d.rectangle([21 + i * 38, 200, 43 + i * 38, 203], fill=(90, 59, 40))
    elif no == 10:
        d.rectangle([0, 0, W, H], fill=(40, 16, 24)); d.ellipse([60, 40, 120, 100], fill=(42, 55, 94)); d.rectangle([50, 100, 130, 260], fill=(42, 55, 94))
        d.polygon([(70, 140), (90, 165), (110, 140), (100, 128), (90, 136), (80, 128)], fill=(255, 74, 90), outline=(5, 6, 12))
        d.line([(124, 40), (116, 58), (128, 58), (118, 80)], fill=(255, 216, 74), width=3); d.line([(56, 40), (64, 58), (52, 58), (62, 80)], fill=(255, 216, 74), width=3)
    elif no == 11: room(d, calm=True)
    elif no == 12:
        glass_bg(d); d.rectangle([62, 70, 118, 250], fill=(14, 14, 18), outline=(233, 246, 255), width=2)
        for a in range(8): d.line([90, 150, 90 + math.cos(a) * 24, 150 + math.sin(a) * 24], fill=(47, 91, 255), width=2)
        d.text((70, 222), "고카페인 함유", font=f(8), fill=(240, 240, 240)); d.rectangle([4, 4, 70, 18], fill=(58, 63, 85)); d.text((8, 4), "광고 · 가상 제품", font=f(9), fill=(233, 236, 245))
    elif no == 13:
        glass_bg(d)
        for x, c in ((20, (47, 91, 255)), (68, (255, 48, 72)), (116, (240, 240, 240))):
            d.rectangle([x, 110, x + 44, 240], fill=(14, 14, 18), outline=(233, 246, 255), width=1)
            for a in range(8): d.line([x + 22, 160, x + 22 + math.cos(a) * 16, 160 + math.sin(a) * 16], fill=c, width=2)
        d.text((24, 270), "‘AXON’은 교육용 가상 제품입니다", font=f(9), fill=(170, 180, 210)); d.rectangle([4, 4, 70, 18], fill=(58, 63, 85)); d.text((8, 4), "광고 · 가상 제품", font=f(9), fill=(233, 236, 245))
    return im.resize((W * S, H * S), Image.NEAREST)


scenes, t, rows = [], 0.0, ["| # | 무대 | 방식 | 시작–끝(초) | 길이 | 위쪽 글자 | 근거 |", "|---|---|---|---|---|---|---|"]
for i, (stage, mode, cap, screen, sound, ref, mn) in enumerate(CUTS, 1):
    chars = len(cap.replace("\n", "")); dur = round(max(mn, LOOK + chars * PER + HOLD), 2)
    p = OUT / f"c{i:02d}.png"; sketch(i).save(p)
    scenes.append({"no": i, "start": round(t, 2), "end": round(t + dur, 2), "screen": f"[{stage} · {mode}] {screen}", "caption": cap.replace("\n", " "),
                   "sound": sound, "note": f"근거 {ref}; 위쪽 글자 {chars}자 → {dur:.2f}초", "sketch": f"sketches_v4/{p.name}"})
    rows.append(f"| {i} | {stage} | {mode} | {t:.2f}–{t + dur:.2f} | {dur:.2f} | {cap.replace(chr(10), ' ')} | {ref} |")
    t += dur
doc = {"title": "AXON 도트 과학 v4 — 카페인은 어떻게 피곤함을 가릴까 (스토리보드)", "project": "dot-axon-01", "size": {"width": 1080, "height": 1920},
       "memo": "레퍼런스 4편 비교(assets/ref-compare.md) 반영 — 무대 5개(A 책상 · B 3D 머리 · C 시냅스 · D 숫자 · E AXON), 캐릭터, 위쪽 짧은 글자(스토리보드에선 아래에 겹쳐 보임), 숫자 주인공, 3D 는 유리 + 흰 선 + 빛. 문장은 facts.md «확인됨» 표현만. 12~13번 광고 구간.",
       "scenes": scenes}
(HERE / "scenes.json").write_text(json.dumps(doc, ensure_ascii=False, indent=2), encoding="utf-8")
(HERE / "storyboard.md").write_text("# dot-axon-01 장면표 v4\n\n" + "\n".join(rows) + f"\n\n전체 {t:.2f}초\n", encoding="utf-8")
print("\n".join(rows)); print(f"전체 {t:.2f}초")
