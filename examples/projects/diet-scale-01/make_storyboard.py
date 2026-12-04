"""diet-scale-01 장면표(scenes.json) + 컷 스케치(sketches/sNN.png) 만들기.
낭독 글자 수로 장면 길이를 계산(1초 SPS 음절 + 쉼)하고, PIL 로 16:9 구도 스케치를 그린다. 과금 · 다운로드 없음.
    python -I -X utf8 make_storyboard.py
"""
import json, re
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
SK = HERE / "sketches"; SK.mkdir(exist_ok=True)
SPS, PAUSE = 6.2, 0.35          # 레퍼런스 1초 6.2음절 → 조금 느리게
W, H = 960, 540
FB = "C:/Windows/Fonts/malgunbd.ttf"; FR = "C:/Windows/Fonts/malgun.ttf"
NAVY, NAVY2, STUDIO, FLOOR = (14, 22, 40), (24, 36, 62), (226, 220, 212), (200, 192, 182)
CORAL, MINT, SKY, YEL, WHITE, INK, GREY = (255, 107, 91), (46, 230, 168), (79, 179, 255), (255, 206, 64), (240, 244, 250), (30, 30, 36), (120, 130, 150)
def F(s, b=True): return ImageFont.truetype(FB if b else FR, s)

# kind: 스케치 종류 · gen: 만드는 방법(AI영상 / AI이미지 / 코드) · say: 낭독(=자막 원문)
S = [
 dict(kind="scale", gen="AI영상 V1", bg="studio", screen="밝은 스튜디오. 운동복 차림의 얼굴 없는 여성 3D 인물이 체중계에 올라선다(V1, 5초). 체중계 숫자판은 비워 두고 숫자는 코드로 얹어 내려간다.", say="덜 먹고, 매일 걸었습니다. 체중계 숫자도 분명 줄었죠.", sound="배경음 시작 · 숫자 내려갈 때 틱틱", note="V1 시작 프레임 = I02"),
 dict(kind="mirror", gen="AI이미지 I03 + 코드", bg="studio", screen="거울 앞 옆모습. 화면이 둘로 갈라지며 왼쪽 «지난달» · 오른쪽 «오늘» — 몸은 같고 숫자만 다름(코드 라벨).", say="그런데 거울 속 몸은 그대로고, 조금만 먹으면 숫자는 금방 돌아옵니다.", sound="숫자 되감기 소리", note="갈라지는 선 = 코드"),
 dict(kind="bigq", gen="코드", bg="navy", screen="짙은 남색. 아주 굵은 큰 글자 «뭐가 빠졌던 걸까?» + 뒤에 얇은 테두리 글자 반복. 제목 로고 «체중계가 말 안 해 주는 것».", say="대체 뭐가 빠졌던 걸까요?", sound="쿵 + 정적", note="타이포 취향: 큰 글자 뒤 얇은 테두리 글자"),
 dict(kind="promise", gen="코드", bg="navy", screen="약속 카드 3장이 차례로 켜짐: 01 체중계 대신 볼 숫자 · 02 집에서 근력운동 2가지 · 03 단백질 한 줄 규칙. 카드마다 작은 그림(줄자 · 의자 · 달걀) 미리보기.", say="오늘은 체중계 대신 봐야 할 숫자, 집에서 하는 근력운동 두 가지, 그리고 단백질 한 줄 규칙까지 정리해 드릴게요.", sound="카드마다 톡", note="레퍼런스 «약속» 단계(2 %)"),
 dict(kind="salad", gen="AI이미지 I04", bg="studio", screen="식탁 앞 인물, 접시에 샐러드 한 줌. 천천히 밀어 들어감(코드 줌).", say="보통은 저녁을 샐러드로 바꾸거나, 아예 굶죠.", sound="", note=""),
 dict(kind="tread", gen="AI이미지 I05", bg="studio", screen="러닝머신 위 인물(옆모습). 코드로 속도선 · 땀방울 아이콘.", say="그리고 땀이 날 때까지 유산소.", sound="발소리 리듬", note=""),
 dict(kind="graph", gen="코드", bg="navy", screen="체중 선그래프가 그려짐: 처음 쭉 내려감 → 평평 → 식사 늘리자 다시 올라감. 오른쪽 위 «예시 그래프».", say="처음 몇 주는 숫자가 쭉 빠집니다. 그러다 어느 순간 멈추고, 식사를 조금 늘리면 바로 다시 올라가죠.", sound="선 그려지는 쓱 · 올라갈 때 낮은 붐", note="실제 자료 아님 → 화면에 «예시»"),
 dict(kind="scale2", gen="AI이미지 I02 + 코드", bg="studio", screen="체중계 클로즈업. 숫자판에서 숫자가 떠올라 화면 위로 분해될 준비.", say="그런데 체중계 숫자는 지방만 재는 게 아닙니다.", sound="", note=""),
 dict(kind="layers", gen="AI이미지 I06 + 코드", bg="navy", screen="반투명 유리 몸(I06) 옆에 세로 막대가 네 층으로 쌓임: 지방(코랄) · 근육(민트) · 수분(하늘) · 뼈 등(회색). 비율은 표시하지 않음.", say="지방, 근육, 수분, 뼈까지 합친 무게라서, 무엇이 빠졌는지는 알려 주지 않죠.", sound="층마다 톡", note="층 높이는 그림일 뿐(수치 아님)"),
 dict(kind="compare", gen="코드", bg="navy", screen="두 칸 비교. 왼쪽 코랄 테두리 «지방 −1kg» · 오른쪽 하늘/민트 테두리 «수분·근육 −1kg». 같은 숫자, 다른 결과 — 가운데 «≠».", say="같은 1킬로라도 지방이 빠진 것과, 수분이나 근육이 빠진 건 전혀 다릅니다.", sound="", note="1kg 은 설명용 가정"),
 dict(kind="glow", gen="AI이미지 I06 + 코드", bg="navy", screen="유리 몸의 허벅지 · 엉덩이 근육이 민트로 빛나다가 깜빡이며 흐려짐 + 동그라미 확대창.", say="문제는 식사만 줄이면, 지방과 함께 근육도 같이 빠진다는 점입니다.", sound="낮은 경고음", note=""),
 dict(kind="cite", gen="코드", bg="navy", screen="인용 카드: «Ballor 외 · Am J Clin Nutr · 1988 / 비만 여성 40명 · 8주». 아래 결과 태그 두 개가 차례로: «식사 제한만» 제지방 ↓ / «+ 근력운동» 제지방 유지.", say="비만 여성 40명을 8주 동안 비교한 연구에서도, 근력운동을 더한 그룹이 식사만 줄인 그룹보다 근육을 포함한 제지방량을 더 잘 지켰습니다.", sound="카드 켜짐 · 태그 톡톡", note="출처 fact-sheet F1 — 원문 확인 필요"),
 dict(kind="hanger", gen="AI이미지 I07", bg="studio", screen="비유 실사 컷: 튼튼한 나무 옷걸이에 원피스가 반듯하게 걸려 있음. 어깨선에 민트 점선(코드).", say="근육은 몸의 옷걸이예요. 옷이 반듯하게 걸리는 건 옷걸이가 잡아 주기 때문이죠.", sound="", note="레퍼런스 «사물 비유» 단계"),
 dict(kind="hanger2", gen="AI이미지 I08", bg="studio", screen="같은 원피스가 가는 철사 옷걸이에 축 처져 걸림. 왼쪽 I07 과 나란히 미끄러져 비교.", say="굶어서 옷걸이까지 줄여 버리면, 숫자는 줄어도 선은 살아나지 않습니다.", sound="", note=""),
 dict(kind="cycle", gen="코드", bg="navy", screen="원형 달력(약 4주) 위로 물방울이 차올랐다 빠지는 곡선. «생리 주기 · 몸속 수분».", say="여성이라면 하나가 더 있습니다. 바로 생리 주기에 따라 몸에 머무는 수분이에요.", sound="물방울", note="주기 길이는 사람마다 다름 — 날짜 숫자는 넣지 않음"),
 dict(kind="cite2", gen="코드", bg="navy", screen="인용 카드: «White 외 · Obstet Gynecol Int · 2011 / 여성 62명 · 765주기». 붓기 곡선의 꼭대기에 «생리 첫날» 핀, 바닥에 «난포기 중반» 핀.", say="여성 62명의 765개 주기를 기록한 연구에서, 붓기는 생리 첫날 가장 심했고, 생리가 끝나고 며칠 뒤 가장 적었습니다.", sound="", note="F2 — 스스로 적은 붓기 점수(체중 아님)라는 점을 작은 글자로"),
 dict(kind="sad", gen="AI이미지 I09 + 코드", bg="studio", screen="체중계 위에서 고개 숙인 인물. 숫자 ↑(코드) → 접시가 비워지는 작은 화살표 순환도: 숫자↑ → 더 굶기 → 근육↓.", say="이걸 모르면 붓기로 오른 숫자에 놀라 더 굶게 되고, 근육을 잃을 위험만 커집니다.", sound="", note="레퍼런스 «노력이 역효과» 단계"),
 dict(kind="tape", gen="AI이미지 I10 + 코드", bg="studio", screen="일시정지 아이콘이 크게 떴다 작아지고, 줄자로 배꼽 높이 허리를 재는 컷. 줄자 위치에 민트 선.", say="잠시 영상을 멈추고 줄자를 준비하세요. 배꼽 높이에서 숨을 편하게 내쉰 채 허리 둘레를 잽니다.", sound="일시정지 띵", note="레퍼런스 «영상 멈추고 자가 확인» 단계"),
 dict(kind="checks", gen="코드", bg="navy", screen="체크 카드 2장: ① 매일 재고 «일주일 평균»만 본다(7칸 막대 → 평균선) ② 지난달과는 «주기의 같은 시점»끼리 비교(달력 두 개에 같은 칸 표시).", say="체중은 매일 재되 일주일 평균만 보고, 지난달과는 주기의 같은 시점끼리 비교하세요.", sound="체크 톡", note=""),
 dict(kind="ok", gen="코드", bg="navy", screen="두 계기: 체중 → (그대로) · 허리 둘레 ↓ (민트). 가운데 큰 글자 «제대로 가는 중».", say="숫자는 그대로인데 둘레가 줄었다면, 제대로 가고 있는 겁니다.", sound="밝은 칭", note=""),
 dict(kind="squat", gen="AI영상 V2", bg="grid", screen="따라 하기 무대(밝은 바닥 + 민트 격자, 코드). 의자 스쿼트 1회(V2, 5초) — 앉았다 일어남. 왼쪽 위 «운동 1».", say="첫 번째는 의자 스쿼트. 발을 골반 너비로 서고, 엉덩이를 뒤로 빼며 의자에 살짝 닿을 때까지 앉습니다.", sound="운동 구간 박자 올라감", note="V2 시작 프레임 = I11 · 5초를 느리게 재생해 길이 맞춤"),
 dict(kind="squat2", gen="AI이미지 I12 + 코드", bg="grid", screen="앉은 자세 정지 컷. 무릎 → 발끝 방향 화살표(민트 ○), 무릎이 안으로 모이는 작은 칸에 빨간 ×. 엉덩이 · 허벅지 근육 확대창.", say="무릎은 발끝 방향과 맞추고, 손을 짚지 말고 발바닥 전체로 밀어 일어납니다.", sound="", note=""),
 dict(kind="hud", gen="AI이미지 I12 + 코드", bg="grid", screen="HUD 라벨 «10~12회 × 3세트» 링이 채워짐 + 다음 단계 화살표 «의자 낮추기 · 천천히 내려가기».", say="10회에서 12회씩 3세트, 쉬워지면 의자를 낮추거나 더 천천히 내려갑니다.", sound="", note="횟수 · 세트 = 일반 권장 범위, F5 확인 필요"),
 dict(kind="bridge", gen="AI영상 V3", bg="grid", screen="같은 무대. 글루트 브릿지 1회(V3, 5초) — 누운 자세에서 엉덩이를 들어 올렸다 내림. 왼쪽 위 «운동 2».", say="두 번째는 글루트 브릿지입니다. 누워서 무릎을 세우고, 발뒤꿈치로 바닥을 눌러 엉덩이를 들어 올립니다.", sound="", note="V3 시작 프레임 = I13"),
 dict(kind="bridge2", gen="AI이미지 I14 + 코드", bg="grid", screen="정점 정지 컷. 어깨-엉덩이-무릎 민트 직선, 허리를 꺾은 작은 칸에 빨간 ×, 엉덩이 근육 빛남.", say="어깨부터 무릎까지 일직선에서 멈추고, 허리를 꺾어 더 올리지 마세요.", sound="", note=""),
 dict(kind="single", gen="AI이미지 I15 + 코드", bg="grid", screen="한 다리 브릿지 컷 + «STEP 2» 라벨 + «15회 × 3세트» · «주 2~3회» 캘린더 칩.", say="15회씩 3세트가 쉬워지면 한 다리로 넘어갑니다. 두 운동 모두 일주일에 2~3번이면 충분합니다.", sound="", note="주 2~3회 = 일반 권장, F5 확인 필요"),
 dict(kind="food", gen="AI이미지 I16 + 코드", bg="studio", screen="위에서 본 식탁: 달걀 · 두부 · 닭가슴살 · 그릭요거트. 마지막 카드 «03 단백질» 켜짐 + 인용 칩 «Leidy 외 · 2015».", say="마지막은 단백질. 감량 중에는 체중 1킬로그램당 하루 1.2에서 1.6그램이, 근육을 지키고 포만감을 높이는 데 도움이 된다는 정리가 있습니다.", sound="", note="F3 — 원문 확인 필요"),
 dict(kind="calc", gen="코드", bg="navy", screen="계산기 화면: 55 kg × 1.2~1.6 = 66~88 g → 세 끼로 나눠 접시 세 개에 «약 22~29 g». 오른쪽 위 «예시».", say="예를 들어 체중이 55킬로라면 하루 약 66에서 88그램, 세 끼에 나누면 한 끼 20그램대 정도입니다.", sound="숫자 굴러가는 소리", note="55kg 은 예시 값 — 화면에 «예시»"),
 dict(kind="warn", gen="AI이미지 I17 + 코드", bg="navy", screen="경고 삼각형 + 목록 4줄이 차례로: 임신 · 수유 중 / 생리가 멈췄거나 불규칙 / 섭식 문제 경험 / 지병 · 복용 약. 뒤에 상담실 컷(I17) 흐리게.", say="단, 임신이나 수유 중이거나, 생리가 멈췄거나, 섭식 문제를 겪었거나, 지병으로 약을 드신다면 식단을 바꾸기 전에 전문가와 먼저 상담하세요.", sound="경고음 한 번", note="레퍼런스 «위험 신호» 단계"),
 dict(kind="summary", gen="코드", bg="navy", screen="두 칸 정리: 왼쪽 «가짜 감량 = 수분 · 근육이 빠진 숫자» / 오른쪽 «진짜 감량 = 근육 지키고 지방이 빠진 둘레». 아래 할 일 칩 3개.", say="정리하면, 가짜 감량은 수분과 근육이 빠진 숫자, 진짜 감량은 근육을 지키며 지방이 빠진 둘레입니다.", sound="", note=""),
 dict(kind="ending", gen="AI이미지 I18 + 코드", bg="studio", screen="첫 장면과 같은 거울 앞. 이번엔 줄자를 들고 섬. 큰 글자 «숫자 말고, 둘레» + 얇은 테두리 글자.", say="숫자는 줄었는데 몸이 그대로였던 이유, 이제 아시겠죠? 오늘 줄자로 허리 둘레 한 번, 지금 재 보세요.", sound="배경음 마무리 · 칭", note="첫 질문 회수(레퍼런스 96 %)"),
]

def syl(t): return len(re.findall(r"[가-힣0-9]", t))

# ---------- 스케치 ----------
def base(bg):
    im = Image.new("RGB", (W, H), NAVY if bg == "navy" else STUDIO); d = ImageDraw.Draw(im)
    if bg == "studio":
        d.rectangle([0, 380, W, H], fill=FLOOR)
    if bg == "grid":
        im.paste((232, 236, 236), [0, 0, W, H]); d.rectangle([0, 330, W, H], fill=(214, 222, 222))
        for i in range(-12, 13):
            d.line([W/2 + i*18, 330, W/2 + i*95, H], fill=(120, 225, 190), width=1)
        for k, y in enumerate([340, 358, 382, 414, 456, 510]):
            d.line([0, y, W, y], fill=(120, 225, 190), width=1)
    if bg == "navy":
        for r in range(260, 0, -20):
            d.ellipse([W/2-r*1.8, H/2-r, W/2+r*1.8, H/2+r], fill=tuple(int(NAVY[i] + (NAVY2[i]-NAVY[i])*(1-r/260)) for i in range(3)))
    return im, d

def person(d, x, y, s=1.0, pose="stand", col=(150, 146, 140), hi=None):
    """얼굴 없는 3D 인물 자리(머리 · 몸통 · 팔다리). y = 발 위치."""
    k = lambda v: v * s
    if pose == "stand":
        d.ellipse([x-k(16), y-k(250), x+k(16), y-k(216)], fill=col)
        d.rounded_rectangle([x-k(26), y-k(212), x+k(26), y-k(110)], k(14), fill=col)
        d.line([x-k(26), y-k(200), x-k(38), y-k(115)], fill=col, width=int(k(12)))
        d.line([x+k(26), y-k(200), x+k(38), y-k(115)], fill=col, width=int(k(12)))
        d.line([x-k(12), y-k(112), x-k(14), y], fill=col, width=int(k(16)))
        d.line([x+k(12), y-k(112), x+k(14), y], fill=col, width=int(k(16)))
    elif pose == "side":
        d.ellipse([x-k(16), y-k(250), x+k(16), y-k(216)], fill=col)
        d.rounded_rectangle([x-k(18), y-k(212), x+k(20), y-k(110)], k(12), fill=col)
        d.line([x, y-k(200), x+k(6), y-k(115)], fill=col, width=int(k(12)))
        d.line([x, y-k(112), x-k(4), y], fill=col, width=int(k(18)))
    elif pose == "squat":
        d.ellipse([x+k(10), y-k(200), x+k(42), y-k(166)], fill=col)
        d.line([x+k(20), y-k(160), x-k(30), y-k(80)], fill=col, width=int(k(30)))
        d.line([x-k(30), y-k(80), x+k(30), y-k(70)], fill=col, width=int(k(18)))
        d.line([x+k(30), y-k(70), x+k(24), y], fill=col, width=int(k(16)))
        d.line([x+k(20), y-k(150), x+k(80), y-k(130)], fill=col, width=int(k(11)))
    elif pose == "bridge":
        d.ellipse([x-k(140), y-k(34), x-k(108), y-k(2)], fill=col)
        d.line([x-k(104), y-k(14), x+k(10), y-k(70)], fill=col, width=int(k(28)))
        d.line([x+k(10), y-k(70), x+k(70), y-k(90)], fill=col, width=int(k(18)))
        d.line([x+k(70), y-k(90), x+k(80), y], fill=col, width=int(k(16)))
        d.line([x-k(100), y-k(6), x-k(20), y-k(2)], fill=col, width=int(k(10)))
    elif pose == "lie":
        d.ellipse([x-k(140), y-k(34), x-k(108), y-k(2)], fill=col)
        d.line([x-k(104), y-k(16), x+k(10), y-k(18)], fill=col, width=int(k(28)))
        d.line([x+k(10), y-k(18), x+k(60), y-k(80)], fill=col, width=int(k(18)))
        d.line([x+k(60), y-k(80), x+k(80), y], fill=col, width=int(k(16)))
    if hi:
        for (cx, cy, r) in hi:
            d.ellipse([x+k(cx)-k(r), y-k(cy)-k(r), x+k(cx)+k(r), y-k(cy)+k(r)], outline=MINT, width=4)

def glass(d, x, y, s=1.0):
    person(d, x, y, s, "stand", col=(60, 110, 170))
    for dy in range(30, 240, 14):
        d.line([x-30*s, y-dy*s, x+30*s, y-dy*s], fill=(90, 150, 220), width=1)

def card(d, box, title, sub="", col=MINT, fill=None):
    d.rounded_rectangle(box, 14, outline=col, width=3, fill=fill or (20, 32, 56))
    d.text((box[0]+18, box[1]+14), title, font=F(26), fill=WHITE)
    if sub: d.text((box[0]+18, box[1]+52), sub, font=F(18, False), fill=(180, 190, 210))

def bigtext(d, txt, y=200, size=92, col=WHITE, outline=True):
    f = F(size); w = d.textlength(txt, font=f)
    if outline:
        for i, dy in enumerate([-110, 110]):
            d.text(((W-w)/2, y+dy), txt, font=f, fill=None, stroke_width=2, stroke_fill=(70, 90, 130))
    d.text(((W-w)/2, y), txt, font=f, fill=col)

def chip(d, x, y, txt, col=MINT):
    f = F(22); w = d.textlength(txt, font=f)
    d.rounded_rectangle([x, y, x+w+28, y+40], 10, outline=col, width=3, fill=(18, 28, 48))
    d.text((x+14, y+6), txt, font=f, fill=col)

def scale(d, x, y, w=150):
    d.rounded_rectangle([x-w/2, y-20, x+w/2, y+10], 10, fill=(245, 245, 245), outline=(160, 160, 160), width=2)
    d.rounded_rectangle([x-30, y-16, x+30, y-4], 4, fill=(40, 44, 52))

def cross(d, x, y, r=18):
    d.line([x-r, y-r, x+r, y+r], fill=CORAL, width=6); d.line([x-r, y+r, x+r, y-r], fill=CORAL, width=6)

def draw(sc):
    k, bg = sc["kind"], sc["bg"]
    im, d = base(bg)
    if k == "scale":
        scale(d, 480, 440); person(d, 480, 425, 1.1)
        d.text((560, 380), "58.2 → 57.1", font=F(28), fill=INK); d.text((560, 414), "(숫자는 코드 · 예시)", font=F(16, False), fill=GREY)
    elif k == "mirror":
        d.rectangle([0, 0, W/2, H], fill=(214, 208, 200)); d.line([W/2+40, 0, W/2-40, H], fill=WHITE, width=5)
        person(d, 240, 470, 1.15, "side"); person(d, 720, 470, 1.15, "side")
        chip(d, 60, 40, "지난달"); chip(d, 560, 40, "오늘"); d.text((300, 480), "같은 몸 · 숫자만 다름", font=F(24), fill=INK)
    elif k == "bigq":
        bigtext(d, "뭐가 빠졌던 걸까?", 210, 86); d.text((360, 440), "체중계가 말 안 해 주는 것", font=F(22), fill=MINT)
    elif k == "promise":
        for i, (t, s) in enumerate([("01 체중계 대신 볼 숫자", "줄자"), ("02 집에서 근력운동 2가지", "의자 · 바닥"), ("03 단백질 한 줄 규칙", "끼니마다")]):
            card(d, [50+i*295, 150, 50+i*295+270, 390], t[:2], t[3:], col=[SKY, MINT, YEL][i])
    elif k == "salad":
        d.rectangle([250, 360, 710, 380], fill=(150, 120, 90)); person(d, 480, 360, 0.9)
        d.ellipse([430, 330, 530, 362], fill=(250, 250, 250), outline=GREY); d.ellipse([462, 336, 498, 352], fill=(110, 180, 90))
    elif k == "tread":
        d.polygon([(300, 440), (680, 440), (700, 470), (280, 470)], fill=(60, 60, 66)); d.line([640, 440, 660, 280], fill=(60, 60, 66), width=8)
        person(d, 470, 440, 1.0, "side")
        for i in range(5): d.line([120, 200+i*40, 240, 200+i*40], fill=SKY, width=3)
    elif k == "graph":
        d.line([120, 100, 120, 440], fill=GREY, width=2); d.line([120, 440, 860, 440], fill=GREY, width=2)
        pts = [(120, 140), (260, 260), (380, 320), (520, 330), (640, 325), (720, 250), (840, 160)]
        d.line(pts, fill=CORAL, width=6, joint="curve"); chip(d, 760, 40, "예시 그래프", YEL)
        d.text((130, 450), "주", font=F(18, False), fill=GREY); d.text((60, 90), "체중", font=F(18, False), fill=GREY)
    elif k == "scale2":
        d.rounded_rectangle([280, 300, 680, 470], 26, fill=(245, 245, 245), outline=(150, 150, 150), width=3)
        d.rounded_rectangle([400, 330, 560, 380], 8, fill=(40, 44, 52))
        for i, c in enumerate([CORAL, MINT, SKY, GREY]): d.ellipse([430+i*30, 230-i*28, 450+i*30, 250-i*28], fill=c)
    elif k == "layers":
        glass(d, 300, 470, 1.4)
        y = 460
        for c, n, hgt in [(GREY, "뼈 등", 40), (SKY, "수분", 120), (MINT, "근육", 90), (CORAL, "지방", 80)]:
            d.rectangle([560, y-hgt, 680, y], fill=c); d.text((700, y-hgt/2-14), n, font=F(26), fill=WHITE); y -= hgt + 4
        d.text((560, 470), "높이는 그림일 뿐", font=F(16, False), fill=GREY)
    elif k == "compare":
        card(d, [70, 110, 430, 430], "지방  -1kg", "", CORAL); card(d, [530, 110, 890, 430], "수분·근육  -1kg", "", SKY)
        bigtext(d, "≠", 220, 90, outline=False)
    elif k == "glow":
        glass(d, 330, 480, 1.5)
        for cx, cy in [(305, 330), (355, 330)]: d.ellipse([cx-24, cy-34, cx+24, cy+34], fill=MINT)
        d.ellipse([620, 120, 840, 340], outline=MINT, width=4); d.line([380, 320, 620, 230], fill=MINT, width=2)
        d.text((660, 210), "근육 ↓", font=F(36), fill=CORAL)
    elif k == "cite":
        card(d, [120, 70, 840, 210], "Ballor 외 · Am J Clin Nutr · 1988", "비만 여성 40명 · 8주", SKY)
        chip(d, 160, 260, "식사 제한만 → 제지방 ↓", CORAL); chip(d, 160, 330, "+ 근력운동 → 제지방 유지", MINT)
    elif k in ("hanger", "hanger2"):
        if k == "hanger2":
            d.line([200, 120, 300, 160], fill=(120, 120, 120), width=2); d.line([200, 120, 100, 160], fill=(120, 120, 120), width=2)
            d.polygon([(110, 165), (290, 165), (330, 470), (70, 470)], fill=(220, 170, 160))
            x0 = 480
        else: x0 = 0
        cx = 480 + (x0 and 220)
        d.arc([cx-20, 70, cx+20, 110], 180, 360, fill=(110, 80, 50), width=5); d.line([cx, 100, cx, 120], fill=(110, 80, 50), width=5)
        d.line([cx-150, 170, cx, 120, cx+150, 170], fill=(150, 105, 60), width=14)
        d.polygon([(cx-140, 175), (cx+140, 175), (cx+120, 480), (cx-120, 480)], fill=(230, 160, 150))
        if k == "hanger": d.line([cx-150, 168, cx, 118, cx+150, 168], fill=MINT, width=3)
    elif k == "cycle":
        d.ellipse([300, 90, 660, 450], outline=(80, 100, 140), width=16)
        d.arc([300, 90, 660, 450], -90, 10, fill=CORAL, width=16); d.arc([300, 90, 660, 450], 10, 200, fill=SKY, width=16)
        d.text((390, 240), "생리 주기", font=F(40), fill=WHITE); d.ellipse([640, 130, 680, 180], fill=SKY)
    elif k == "cite2":
        card(d, [120, 50, 840, 170], "White 외 · Obstet Gynecol Int · 2011", "여성 62명 · 765주기 · 스스로 적은 붓기 점수", SKY)
        pts = [(140, 300), (200, 420), (330, 450), (450, 400), (560, 380), (700, 330), (820, 280)]
        d.line(pts, fill=SKY, width=6, joint="curve")
        chip(d, 120, 230, "생리 첫날 ▲", CORAL); chip(d, 250, 460, "난포기 중반 ▼", MINT)
    elif k == "sad":
        scale(d, 300, 440); person(d, 300, 425, 1.0, "side", col=(140, 136, 130))
        for i, t in enumerate(["숫자 ↑", "더 굶기", "근육 ↓"]):
            ang = [(620, 110), (800, 300), (520, 300)][i]; chip(d, ang[0], ang[1], t, [CORAL, YEL, CORAL][i])
        d.line([720, 160, 820, 290], fill=WHITE, width=3); d.line([790, 330, 650, 330], fill=WHITE, width=3); d.line([560, 290, 640, 160], fill=WHITE, width=3)
    elif k == "tape":
        person(d, 600, 470, 1.4)
        d.line([550, 470-1.4*150, 650, 470-1.4*150], fill=YEL, width=8)
        d.ellipse([110, 140, 330, 360], outline=WHITE, width=8); d.rectangle([180, 190, 200, 310], fill=WHITE); d.rectangle([240, 190, 260, 310], fill=WHITE)
    elif k == "checks":
        card(d, [60, 90, 450, 450], "① 일주일 평균", "", MINT)
        for i, h in enumerate([70, 110, 60, 130, 90, 80, 100]): d.rectangle([100+i*45, 400-h, 130+i*45, 400], fill=SKY)
        d.line([90, 310, 420, 310], fill=YEL, width=4)
        card(d, [510, 90, 900, 450], "② 주기 같은 시점끼리", "", MINT)
        for j in range(2):
            for r in range(4):
                for c in range(7):
                    x, y = 540 + j*180 + c*22, 200 + r*30
                    d.rectangle([x, y, x+18, y+24], outline=GREY, fill=MINT if (r, c) == (1, 2) else None)
    elif k == "ok":
        card(d, [100, 120, 420, 330], "체중  →", "그대로", GREY); card(d, [540, 120, 860, 330], "허리 둘레  ↓", "줄었다", MINT)
        bigtext(d, "제대로 가는 중", 380, 56, MINT, outline=False)
    elif k == "squat":
        d.rectangle([330, 330, 410, 340], fill=(110, 90, 70)); d.line([340, 340, 340, 420], fill=(110, 90, 70), width=6); d.line([400, 340, 400, 420], fill=(110, 90, 70), width=6)
        person(d, 440, 420, 1.2, "squat"); chip(d, 30, 24, "운동 1 · 의자 스쿼트")
        d.text((700, 470), "▶ V2 5초", font=F(24), fill=INK)
    elif k == "squat2":
        person(d, 380, 440, 1.4, "squat", hi=[(-30, 80, 30)])
        d.ellipse([640, 90, 860, 310], outline=MINT, width=4); d.text((690, 180), "엉덩이·허벅지", font=F(22), fill=INK)
        d.rounded_rectangle([660, 360, 860, 500], 12, outline=CORAL, width=3); cross(d, 760, 430); d.text((670, 366), "무릎 안쪽 ×", font=F(18), fill=CORAL)
    elif k == "hud":
        person(d, 300, 440, 1.3, "squat")
        d.ellipse([600, 120, 820, 340], outline=(170, 200, 200), width=14); d.arc([600, 120, 820, 340], -90, 180, fill=MINT, width=14)
        d.text((640, 200), "10~12회", font=F(34), fill=INK); d.text((660, 248), "× 3세트", font=F(28), fill=INK)
        chip(d, 590, 400, "다음: 의자 낮추기 · 천천히")
    elif k == "bridge":
        person(d, 500, 460, 1.6, "bridge"); chip(d, 30, 24, "운동 2 · 글루트 브릿지"); d.text((720, 480), "▶ V3 5초", font=F(24), fill=INK)
    elif k == "bridge2":
        person(d, 480, 460, 1.6, "bridge", hi=[(10, 70, 26)])
        d.line([480-1.6*104, 460-1.6*14, 480+1.6*70, 460-1.6*90], fill=MINT, width=4)
        d.rounded_rectangle([680, 60, 900, 200], 12, outline=CORAL, width=3); cross(d, 790, 130); d.text((690, 66), "허리 꺾기 ×", font=F(18), fill=CORAL)
    elif k == "single":
        person(d, 470, 460, 1.6, "bridge"); d.line([470+1.6*70, 460-1.6*90, 470+1.6*170, 460-1.6*140], fill=(150, 146, 140), width=26)
        chip(d, 30, 24, "STEP 2 · 한 다리"); chip(d, 650, 80, "15회 × 3세트"); chip(d, 650, 140, "주 2~3회", YEL)
    elif k == "food":
        d.rectangle([0, 0, W, H], fill=(205, 190, 170))
        for (x, y, r, c) in [(260, 200, 70, (250, 240, 220)), (480, 300, 90, (240, 236, 226)), (700, 200, 70, (230, 200, 160)), (420, 120, 50, (255, 255, 255))]:
            d.ellipse([x-r, y-r, x+r, y+r], fill=c, outline=(150, 140, 120), width=2)
        chip(d, 30, 470, "03 단백질", YEL); chip(d, 700, 470, "Leidy 외 · 2015", SKY)
    elif k == "calc":
        card(d, [100, 70, 860, 230], "55 kg × 1.2~1.6 g", "= 하루 66~88 g", YEL)
        for i in range(3):
            d.ellipse([170+i*230, 280, 330+i*230, 440], outline=WHITE, width=4); d.text((200+i*230, 340), "22~29 g", font=F(26), fill=WHITE)
        chip(d, 800, 470, "예시", YEL)
    elif k == "warn":
        d.polygon([(160, 120), (60, 300), (260, 300)], outline=YEL, fill=None, width=8); d.text((148, 190), "!", font=F(70), fill=YEL)
        for i, t in enumerate(["임신 · 수유 중", "생리가 멈췄거나 불규칙", "섭식 문제 경험", "지병 · 복용 약"]):
            chip(d, 340, 90+i*80, t, YEL)
        d.text((340, 430), "→ 전문가와 먼저 상담", font=F(28), fill=WHITE)
    elif k == "summary":
        card(d, [60, 70, 450, 330], "가짜 감량", "수분 · 근육이 빠진 숫자", CORAL); card(d, [510, 70, 900, 330], "진짜 감량", "근육 지키고 지방이 빠진 둘레", MINT)
        for i, t in enumerate(["근력운동 2가지", "끼니마다 단백질", "체중은 주 평균"]): chip(d, 100+i*270, 400, t)
    elif k == "ending":
        d.rectangle([520, 40, 860, 470], fill=(236, 232, 226), outline=(180, 175, 168), width=6)
        person(d, 330, 470, 1.4, "side"); d.line([300, 470-1.4*150, 360, 470-1.4*150], fill=YEL, width=7)
        d.text((560, 200), "숫자 말고,", font=F(48), fill=INK); d.text((560, 260), "둘레", font=F(80), fill=INK)
    tag_col = {"AI영상": CORAL, "AI이미지": SKY, "코드": MINT}[sc["gen"].split()[0]]
    f = F(20); tw = d.textlength(sc["gen"], font=f)
    d.rounded_rectangle([W-tw-30, H-44, W-10, H-12], 8, fill=tag_col); d.text((W-tw-20, H-42), sc["gen"], font=f, fill=INK)
    return im

scenes, t = [], 0.0
for i, sc in enumerate(S, 1):
    dur = round(syl(sc["say"]) / SPS + PAUSE, 1)
    p = SK / f"s{i:02d}.png"; draw(sc).save(p)
    scenes.append(dict(no=i, start=round(t, 1), end=round(t + dur, 1), screen=f"[{sc['gen']}] {sc['screen']}",
                       caption=sc["say"], sound=sc["sound"], note=sc["note"], sketch=f"sketches/{p.name}"))
    t += dur
data = dict(title="diet-scale-01 — 체중계가 말 안 해 주는 것 (여성 다이어트 · 가로 16:9 · 약 3분)", project="diet-scale-01",
            size=dict(width=1920, height=1080),
            memo="기획안 v1 (2026-12-02). 낭독 글자 수 ÷ 1초 6음절 + 쉼으로 길이를 잡았다 — 실제 낭독을 받으면 다시 맞춘다. 오른쪽 아래 색 표: 빨강=AI 영상(5초×3) · 파랑=AI 이미지 · 초록=코드. 스케치는 구도 메모용(생성 아님).",
            scenes=scenes)
(HERE / "scenes.json").write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
print("장면", len(scenes), "· 길이", round(t, 1), "초 · 음절", sum(syl(s['say']) for s in S))
