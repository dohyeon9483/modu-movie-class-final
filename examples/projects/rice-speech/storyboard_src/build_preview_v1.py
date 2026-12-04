"""스토리보드 v2 → 편집실용 시안(index.html, render(t) 방식) 만들기
- speech.mp4      : 연설 구간만 이어 붙인 미리보기 영상(소리 없음, 브라우저 재생용 H.264)
- preview_audio.m4a : 연설 소리 + 설명 화면 동안 무음 + 화면 전환마다 0.4초 «지직» 소리
- index.html      : window.render(t) · DURATION · READY · AUDIO · WIDTH/HEIGHT · SCENES
자막 시각은 받아쓰기(words.json)의 낱말 시각에 맞춘다. 자막 영어는 실제로 한 말(공식 원고 표기), 한글은 직접 번역.
실행: python -I build_preview.py
"""
import json, re, subprocess, difflib, importlib.util, wave, html as H
from pathlib import Path
import numpy as np

P = Path(__file__).resolve().parents[1]
ROOT = P.parents[1]
SRC = ROOT / "raw" / "President_Kennedys_Speech_at_Rice_University.ogv"
WORDS = json.loads((P / "President_Kennedys_Speech_at_Rice_University.words.json").read_text(encoding="utf-8"))["words"]
SCR = Path(r"C:\Users\admin\AppData\Local\Temp\claude\f2b845d04f214606\9fd53553-ceb7-498f-845c-9c3ee8be1444\scratchpad")
spec = importlib.util.spec_from_file_location("sk", P / "storyboard_src" / "make_sketches.py")
sk = importlib.util.module_from_spec(spec); spec.loader.exec_module(sk)
CREAM, AMBER, TEAL, RUST, DIM = sk.CREAM, sk.AMBER, sk.TEAL, sk.RUST, sk.DIM

def A(**k):  # 애니메이션 지정
    return "data-a='" + json.dumps(k) + "'"

# ---------------- 연설 구간과 자막 ----------------
CLIPS = {
 "C1": dict(src=(118.2, 212.0), cues=[
  ("No man can fully grasp how far and how fast we have come,", "우리가 얼마나 멀리, 얼마나 빨리 왔는지 다 헤아릴 사람은 없습니다"),
  ("but condense, if you will, the 50,000 years of man's recorded history", "하지만 기록된 인류 역사 <b>5만 년</b>을"),
  ("in a time span of but a half-century.", "<b>50년</b>으로 줄여 봅시다"),
  ("Stated in these terms, we know very little about the first 40 years,", "그렇게 보면, 처음 40년에 대해서는 아는 게 거의 없습니다"),
  ("except at the end of them advanced man had learned to use the skins of animals to cover them.", "그 끝 무렵, 인류가 동물 가죽으로 몸을 가렸다는 것 말고는요"),
  ("Then about 10 years ago, under this standard, man emerged from his caves to construct other kinds of shelter.", "이 기준으로 약 <b>10년 전</b>, 인류는 동굴에서 나와 집을 짓기 시작했습니다"),
  ("Only five years ago man learned to write and use a cart with wheels.", "겨우 <b>5년 전</b>에야 글을 쓰고 바퀴 달린 수레를 썼고"),
  ("Christianity began less than two years ago.", "기독교가 시작된 건 2년도 안 됐습니다"),
  ("The printing press came this year,", "인쇄기는 <b>올해</b> 나왔고"),
  ("and then less than two months ago, during this whole 50-year span of human history,", "50년 인류 역사 가운데 불과 <b>두 달 전</b>에"),
  ("the steam engine provided a new source of power.", "증기기관이 새로운 힘을 가져왔습니다"),
  ("Newton explored the meaning of gravity.", "뉴턴은 중력의 의미를 탐구했습니다"),
  ("Last month electric lights and telephones and automobiles and airplanes became available.", "<b>지난달</b>에는 전등과 전화, 자동차와 비행기가 생겼고"),
  ("Only last week did we develop penicillin and television and nuclear power,", "바로 <b>지난주</b>에야 페니실린과 TV, 원자력을 개발했습니다"),
  ("and now if America's new spacecraft succeeds in reaching Venus,", "이제 미국의 새 우주선이 금성에 닿는다면"),
  ("we will have literally reached the stars before midnight tonight.", "<b>오늘 자정 전에</b>, 말 그대로 별에 닿게 됩니다"),
 ]),
 "C2": dict(src=(525.1, 579.3), zoom=(542.0, 562.0, 1.07), cues=[
  ("But why, some say, the Moon? Why choose this as our goal?", "그런데 왜 하필 달이냐고 묻습니다. 왜 그걸 목표로 삼느냐고요"),
  ("And they may well ask, why climb the highest mountain?", "이렇게도 묻겠지요. 왜 가장 높은 산을 오르는가?"),
  ("Why, 35 years ago, fly the Atlantic?", "왜 35년 전, 대서양을 날아서 건넜는가?"),
  ("Why does Rice play Texas?", "<b>왜 라이스대는 텍사스대와 경기를 하는가?</b>"),
  ("We choose to go to the Moon.", "<b>우리는 달에 가기로 했습니다</b>"),
  ("We choose to go to the Moon.", "<b>우리는 달에 가기로 했습니다</b>"),
  ("We choose to go to the Moon in this decade and do the other things,", "이번 10년 안에 달에 가고, 다른 일들도 하기로 했습니다"),
  ("not because they are easy, but because they are hard,", "<b>쉬워서가 아니라, 어렵기 때문입니다</b>"),
  ("because that goal will serve to organize and measure the best of our energies and skills,", "그 목표가 우리 힘과 기술의 최선을 모으고 가늠하게 해 줄 것이고"),
  ("because that challenge is one that we are willing to accept,", "그 도전은 우리가 기꺼이 받아들이고"),
  ("one we are unwilling to postpone, and one we intend to win, and the others, too.", "미루지 않을, 반드시 이길 도전이기 때문입니다. 다른 도전들도요"),
 ], extra=[(547.9, 553.4, "(Applause)", "(박수)")]),
 "C3": dict(src=(608.7, 659.8), cues=[
  ("We have felt the ground shake and the air shattered by the testing of a Saturn C-1 booster rocket,", "새턴 C-1 로켓 시험에 땅이 흔들리고 공기가 갈라지는 걸 느꼈습니다"),
  ("many times as powerful as the Atlas which launched John Glenn,", "존 글렌을 쏘아 올린 아틀라스보다 몇 배나 강하고"),
  ("generating power equivalent to 10,000 automobiles with their accelerators on the floor.", "가속 페달을 끝까지 밟은 <b>자동차 1만 대</b>와 맞먹는 힘을 냅니다"),
  ("We have seen the site where five F-1 rocket engines,", "F-1 로켓 엔진 다섯 개가 들어설 자리도 봤습니다"),
  ("each one as powerful as all eight engines of the Saturn combined,", "하나하나가 새턴 엔진 여덟 개를 합친 만큼 강력한데"),
  ("will be clustered together to make the advanced Saturn missile,", "이것들을 묶어 개량형 새턴 로켓을 만듭니다"),
  ("assembled in a new building to be built at Cape Canaveral as tall as a 48 story structure,", "케이프커내버럴에 새로 지을 건물에서 조립하는데, 높이는 <b>48층</b>"),
  ("as wide as a city block, and as long as two lengths of this field.", "폭은 도시 한 블록, 길이는 이 경기장의 두 배입니다"),
 ]),
 "C4": dict(src=(678.6, 704.4), cues=[
  ("The Mariner spacecraft, the Mariner spacecraft now on its way to Venus", "지금 금성으로 가고 있는 마리너 우주선은"),
  ("is the most intricate instrument in the history of space science.", "우주과학 역사상 가장 정교한 기계입니다"),
  ("The accuracy of that shot is comparable to firing a missile from Cape Canaveral", "그 발사의 정확도는 케이프커내버럴에서 미사일을 쏴서"),
  ("and dropping it in this stadium between the 40-yard lines.", "이 경기장의 <b>40야드 선 사이</b>에 떨어뜨리는 것과 같습니다"),
 ]),
 "C5": dict(src=(856.8, 921.2), cues=[
  ("To be sure, all this costs us all a good deal of money.", "물론 이 모든 일에는 돈이 아주 많이 듭니다"),
  ("This year's space budget is three times what it was in January 1961,", "올해 우주 예산은 1961년 1월의 세 배이고"),
  ("and it is greater than the space budget of the previous eight years combined.", "앞선 8년의 우주 예산을 다 합친 것보다 많습니다"),
  ("That budget now stands at five billion, four hundred million dollars a year —", "이 예산이 지금 한 해 <b>54억 달러</b>입니다"),
  ("a staggering sum, though somewhat less than we pay for cigarettes and cigars every year.", "엄청난 액수지만, <b>해마다 담배와 시가에 쓰는 돈보다는 조금 적습니다</b>"),
  ("Space expenditures will soon rise some more, from 40 cents per person per week", "우주 지출은 곧 더 늘어, 1인당 일주일에 <b>40센트</b>에서"),
  ("to more than 50 cents a week for every man, woman and child in the United States,", "모든 미국인 한 사람당 일주일에 <b>50센트</b> 넘게 될 겁니다"),
  ("for we have given this program a high national priority —", "이 계획을 국가의 최우선 과제로 삼았기 때문입니다"),
  ("even though I realize that this is in some measure an act of faith and vision,", "어느 정도는 믿음과 비전에 기댄 일이라는 걸 압니다"),
  ("for we do not now know what benefits await us.", "어떤 이익이 기다리고 있을지 지금은 모르니까요"),
 ]),
 "C6": dict(src=(921.3, 1007.0), cues=[
  ("But if I were to say, my fellow citizens, that we shall send to the Moon,", "국민 여러분, 제가 이렇게 말한다면 — 우리가 달에 보낼 것은"),
  ("240,000 miles away from the control station in Houston,", "휴스턴 관제소에서 <b>24만 마일</b> 떨어진 곳으로"),
  ("a giant rocket more than 300 feet tall, the length of this football field,", "높이 300피트가 넘는, 이 경기장 길이만 한 거대한 로켓"),
  ("made of new metal alloys, some of which have not yet been invented,", "새 합금으로 만든 — <b>그중 몇몇은 아직 발명되지도 않은</b> — 로켓"),
  ("capable of standing heat and stresses several times more than have ever been experienced,", "지금껏 겪어 본 것보다 몇 배나 큰 열과 압력을 견디고"),
  ("fitted together with a precision better than the finest watch,", "최고급 시계보다 더 정밀하게 조립해"),
  ("carrying all the equipment needed for propulsion, guidance, control, communications, food and survival,", "추진 · 유도 · 조종 · 통신 · 식량 · 생존 장비를 모두 싣고"),
  ("on an untried mission, to an unknown celestial body,", "해 본 적 없는 임무로, 미지의 천체에 갔다가"),
  ("and then return it safely to earth,", "지구로 안전하게 돌아오는데"),
  ("re-entering the atmosphere at speeds of over 25,000 miles per hour,", "시속 2만 5천 마일이 넘는 속도로 대기권에 다시 들어오며"),
  ("causing heat about half that of the temperature of the sun — almost as hot as it is here today —", "태양 온도의 절반쯤 되는 열을 견뎌야 합니다 — <b>오늘 여기만큼 뜨겁죠</b>"),
  ("and do all this, and do all this, and do it right, and do it first before this decade is out —", "이 모든 걸, 제대로, 이 10년이 가기 전에 먼저 해내려면"),
  ("then we must be bold.", "<b>우리는 담대해야 합니다</b>"),
  ("I'm the one who is doing all the work, so we just want you to stay cool for a minute.", "일은 제가 다 하고 있으니, <b>여러분은 잠깐 시원하게 계시죠</b>"),
 ], extra=[(1005.5, 1007.0, "(Laughter)", "(웃음)")]),
 "C7": dict(src=(1050.5, 1086.0), cues=[
  ("Many years ago the great British explorer George Mallory, who was to die on Mount Everest,", "오래전, 훗날 에베레스트에서 숨진 영국 탐험가 조지 맬러리에게"),
  ("was asked why did he want to climb it.", "왜 그 산에 오르려 하느냐고 물었습니다"),
  ("He said, \"Because it is there.\"", "그는 답했습니다. <b>«거기 있으니까.»</b>"),
  ("Well, space is there, and we're going to climb it,", "그래요, <b>우주가 거기 있고, 우리는 오를 겁니다</b>"),
  ("and the Moon and the planets are there, and new hopes for knowledge and peace are there.", "달과 행성들이 거기 있고, 지식과 평화의 새 희망이 거기 있습니다"),
  ("And, therefore, as we set sail we ask God's blessing", "그러니 돛을 올리며 신의 축복을 구합니다"),
  ("on the most hazardous and dangerous and greatest adventure on which man has ever embarked.", "인류가 나선 가장 위험하고, 가장 위대한 모험에"),
  ("Thank you.", "감사합니다"),
 ], extra=[(1084.0, 1086.0, "(Applause)", "(박수)")]),
}

norm = lambda w: re.sub(r"[^a-z0-9]", "", w.lower())
NUMWORDS = {"50000": ["50", "000"], "10000": ["10", "000"], "240000": ["240", "000"], "25000": ["25", "000"]}

def tok(text):
    out = []
    for w in re.split(r"[\s—\-]+", text):
        n = norm(w)
        if n: out += NUMWORDS.get(n, [n])
    return out

def align(clip):
    a, b = clip["src"]
    ws = [w for w in WORDS if a - 0.05 <= w["s"] < b]
    wt = [norm(w["w"]) for w in ws]
    ct, owner = [], []
    for i, (en, _) in enumerate(clip["cues"]):
        tk = tok(en); ct += tk; owner += [i] * len(tk)
    sm = difflib.SequenceMatcher(None, ct, wt, autojunk=False)
    hits = {}
    for blk in sm.get_matching_blocks():
        for k in range(blk.size):
            hits.setdefault(owner[blk.a + k], []).append(ws[blk.b + k])
    cues = []
    for i, (en, ko) in enumerate(clip["cues"]):
        h = hits.get(i)
        if not h: raise SystemExit(f"맞출 수 없는 자막: {en}")
        cues.append(dict(s=h[0]["s"], e=h[-1]["e"], en=en, ko=ko))
    for i, c in enumerate(cues):  # 표시 시각: 말 시작 0.1초 전 ~ 다음 자막 직전(빈틈 1초 이하) 또는 말 끝 0.5초 뒤
        c["s"] = max(a, c["s"] - 0.1)
        nxt = cues[i + 1]["s"] - 0.1 if i + 1 < len(cues) else b
        c["e"] = min(nxt, c["e"] + 0.5) if nxt - c["e"] > 1.0 else nxt
    for s, e, en, ko in clip.get("extra", []):  # 박수 · 웃음 구간은 말 자막이 비켜 간다
        for c in cues:
            if c["s"] < s < c["e"]:
                if c["e"] - e > s - c["s"]: c["s"] = e
                else: c["e"] = s
            elif s <= c["s"] < e:
                c["s"] = e
        cues.append(dict(s=s, e=e, en=en, ko=ko, quiet=True))
    cues.sort(key=lambda c: c["s"])
    return cues

# ---------------- 설명 화면(애니메이션 지정 포함) ----------------
def explain_page(head, subhead, body, ko, warn="", bg=None, stage_style=""):
    w = f'<div class="warn">⚠ {warn}</div>' if warn else ""
    hd = "" if not head else f'''<div class="hd"><span class="pill" {A(**{"in": 0.1})}>EXPLAINER · 한눈에 보기</span>
<div class="h1" {A(**{"in": 0.25})}>{head}</div><div class="h2" {A(**{"in": 0.4})}>{subhead}</div></div>'''
    bgdiv = (f'<div style="position:absolute;inset:26px;border-radius:46px;background:url(\'{bg}\') center/cover;filter:sepia(.35) brightness(.3) contrast(1.1)"></div>'
             if bg else '<div class="crt"></div>')
    return f'''{bgdiv}{w}<div class="bug">● <b>1962</b> · RICE STADIUM</div>{hd}
<div class="stage" style="{stage_style}">{body}</div><div class="fx"></div><div class="grain"></div>
<div class="sub" {A(**{"in": 0.5})}><div class="ko">{ko}</div></div>'''

E_INTRO = f"""<div style="text-align:center">
<div class="en-d" {A(**{"in": 0.6})} style="font-size:26px;letter-spacing:8px;color:{DIM}">JOHN F. KENNEDY · RICE UNIVERSITY · SEPT. 12, 1962</div>
<div {A(reveal=[1.0, 0.8, "c"])} style="width:520px;height:2px;background:{AMBER};margin:30px auto"></div>
<div class="en-d glow" {A(**{"in": 1.4})} style="font-size:112px;font-weight:800;line-height:1.02;letter-spacing:-1px">We choose to go<br>to the Moon</div>
<div {A(reveal=[2.2, 0.8, "c"])} style="width:520px;height:2px;background:{AMBER};margin:34px auto 26px"></div>
<div class="ko-d glow" {A(**{"in": 2.6})} style="font-size:64px;color:{AMBER}">우리는 달에 가기로 했다</div></div>"""

def e_context():
    items = [("1957", "소련<br>스푸트니크 1호", False), ("1961.4", "소련 가가린<br>첫 유인 우주비행", False),
             ("1961.5", "케네디, 의회에<br>«10년 안에 달»", False), ("1962.9", "라이스대 연설<br>(이 영상)", True), ("1969.7", "아폴로 11호<br>달 착륙", False)]
    cells = "".join(f'''<div style="flex:1;text-align:center">
<div class="en-d" {A(**{"in": 1.2 + i * 1.3})} style="height:56px;line-height:56px;font-size:44px;font-weight:700;color:{AMBER if hi else CREAM}">{yr}</div>
<div {A(pop=1.2 + i * 1.3)} style="width:26px;height:26px;margin:18px auto 24px;border-radius:50%;background:{AMBER if hi else '#142826'};border:4px solid {AMBER if hi else TEAL};{'box-shadow:0 0 0 10px rgba(232,178,58,.2)' if hi else ''}"></div>
<div {A(**{"in": 1.4 + i * 1.3})} style="font-size:28px;line-height:1.4;color:{CREAM if hi else '#d9ceb2'}">{txt}</div></div>''' for i, (yr, txt, hi) in enumerate(items))
    return f'''<div style="position:relative;width:100%"><div {A(reveal=[0.8, 5.6, "l"])} style="position:absolute;left:10%;right:10%;top:85px;height:4px;background:{TEAL};opacity:.6"></div>
<div style="display:flex;position:relative">{cells}</div></div>'''

def e_ruler():
    W = 1600
    ticks = "".join(f'<div class="en-d" {A(**{"in": 1.2})} style="position:absolute;left:{y/50*W-30}px;width:60px;top:58px;text-align:center;font-size:22px;color:{DIM}">{y}</div>'
                    f'<div {A(**{"in": 1.2})} style="position:absolute;left:{y/50*W-1}px;top:30px;width:2px;height:22px;background:{DIM}"></div>' for y in range(0, 51, 10))
    ev = "".join(f'<div {A(**{"in": t0})} style="position:absolute;left:{y/50*W-70}px;width:140px;top:-74px;text-align:center;font-size:24px;line-height:1.25">{t}</div>'
                 f'<div {A(**{"in": t0})} style="position:absolute;left:{y/50*W-1}px;top:-14px;width:2px;height:44px;background:{TEAL}"></div>'
                 f'<div {A(pop=t0)} style="position:absolute;left:{y/50*W-7}px;top:29px;width:14px;height:14px;border-radius:50%;background:{TEAL}"></div>'
                 for y, t, t0 in [(40, "40년째<br>가죽옷", 3.6), (45, "10년 전<br>동굴 밖", 4.6)])
    ev += f'<div {A(**{"in": 2.2})} style="position:absolute;left:0;width:{40/50*W}px;top:-44px;text-align:center;font-size:24px;color:{DIM}">처음 40년 — 거의 알 수 없음</div>'
    ev += f'<div {A(reveal=[2.0, 1.2, "l"])} style="position:absolute;left:0;width:{40/50*W - 20}px;top:-12px;height:2px;border-top:2px dashed rgba(143,163,154,.5)"></div>'
    zoom = [("5년 전", "글자 · 바퀴"), ("2년 전", "기독교"), ("올해", "인쇄기"), ("두 달 전", "증기기관"),
            ("지난달", "전기 · 전화<br>자동차 · 비행기"), ("지난주", "페니실린<br>TV · 원자력"), ("오늘 밤", "금성<br>«별에 닿다»")]
    cards = "".join(f'''<div {A(flip=7.4 + i * 1.7)} style="flex:1;height:178px;border-radius:14px;padding:18px 10px;text-align:center;
background:{AMBER if i == 6 else 'rgba(241,228,195,.05)'};border:1.5px solid {AMBER if i == 6 else 'rgba(241,228,195,.18)'};color:{'#14110a' if i == 6 else CREAM}">
<div class="ko-d" style="font-size:32px">{a}</div><div style="font-size:24px;line-height:1.35;margin-top:12px">{b}</div></div>''' for i, (a, b) in enumerate(zoom))
    return f'''<div style="width:{W}px">
<div style="position:relative;height:96px;margin-top:70px">
<div {A(reveal=[0.6, 1.4, "l"])} style="position:absolute;left:0;right:0;top:30px;height:12px;border-radius:6px;background:linear-gradient(90deg,#2b4a46,{TEAL})"></div>
{ticks}{ev}
<div {A(pop=5.8)} style="position:absolute;left:{45/50*W}px;right:-10px;top:18px;height:36px;border:3px solid {AMBER};border-radius:8px"></div>
<div {A(**{"in": 6.4})} style="position:absolute;right:-10px;top:96px;font-size:24px;font-weight:700;color:{AMBER}">마지막 5년 확대 ▼</div></div>
<div style="display:flex;gap:16px;margin-top:56px;perspective:900px">{cards}</div></div>'''

def badge(name, sub, col, t0, dx):
    return f'''<div {A(**{"in": t0, "dx": dx})} style="width:400px;height:380px;border-radius:26px;background:{col};border:4px solid {CREAM};box-shadow:inset 0 0 0 10px rgba(0,0,0,.18);
display:flex;flex-direction:column;align-items:center;justify-content:center;gap:14px">
<div class="en-d" style="font-size:96px;font-weight:800;letter-spacing:2px;line-height:1">{name}</div>
<div style="width:120px;height:2px;background:{CREAM};opacity:.6"></div><div style="font-size:30px">{sub}</div></div>'''

E_RICE = f'''<div style="display:flex;align-items:center;gap:90px">{badge("RICE", "라이스대 · 연설 장소", "#2d4f7c", 0.6, -260)}
<div class="en-d glow" {A(stamp=1.7)} style="font-size:120px;font-weight:800;color:{AMBER}">VS</div>{badge("TEXAS", "텍사스대 · 풋볼 강호", "#a4532b", 0.6, 260)}</div>'''

def e_rhetoric():
    qs = "".join(f'<div class="panel" {A(**{"in": 0.7 + i * 1.1, "dx": -40})} style="padding:18px 28px;font-size:34px"><span class="en-d" style="color:{TEAL};font-weight:700;margin-right:14px">Q</span>{q}</div>'
                 for i, q in enumerate(["왜 가장 높은 산을 오르나?", "왜 35년 전 대서양을 날았나?", "왜 라이스는 텍사스와 붙나?"]))
    return f'''<div style="display:flex;align-items:center;gap:110px">
<div style="width:760px;display:flex;flex-direction:column;gap:16px">{qs}
<div {A(pop=4.2)} style="padding:18px 28px;font-size:34px;border-radius:18px;background:{AMBER};color:#14110a;font-weight:800"><span class="en-d" style="margin-right:14px">A</span>We choose to go to the Moon <span class="en-d" style="font-size:28px">× 3</span></div></div>
<div style="width:560px;text-align:center">
<div class="en-d" {A(**{"in": 6.2})} style="font-size:96px;font-weight:800;color:#6f7f78;position:relative;display:inline-block">EASY<div {A(reveal=[7.6, 0.4, "l"])} style="position:absolute;left:-12px;right:-12px;top:52%;height:8px;background:{RUST};transform:rotate(-4deg)"></div></div>
<div {A(**{"in": 8.0})} style="font-size:32px;color:{DIM};margin:6px 0 30px">쉬워서가 아니라</div>
<div class="en-d glow" {A(stamp=9.4)} style="font-size:160px;font-weight:800;color:{AMBER};line-height:.95">HARD</div>
<div class="ko-d" {A(**{"in": 10.4})} style="font-size:46px;margin-top:16px">어렵기 때문에</div></div></div>'''

def e_cars():
    grid = "".join(f'<div {A(**{"in": 1.2 + r * 0.55, "op": round(max(0.15, 1 - r * 0.17), 2)})} style="display:flex;gap:12px;justify-content:center">' + sk.car(TEAL if r else CREAM) * 12 + '</div>' for r in range(6))
    return f'''<div style="display:flex;align-items:center;gap:140px">
<div style="width:760px;text-align:center"><div class="lbl" {A(**{"in": 0.6})}>새턴 C-1 로켓의 힘</div>
<div style="display:flex;flex-direction:column;gap:12px;margin:26px 0 18px">{grid}</div>
<div class="en-d glow" {A(**{"in": 1.2, "count": [1.2, 4.0, 10000, "× ", ""]})} style="font-size:96px;font-weight:800;color:{AMBER};line-height:1">× 10,000</div>
<div {A(**{"in": 5.4})} style="font-size:28px;margin-top:10px">가속 페달을 끝까지 밟은 자동차</div></div>
<div style="width:560px;text-align:center"><div class="lbl" {A(**{"in": 8.0})}>새 로켓 조립 건물</div>
<div style="display:flex;align-items:flex-end;justify-content:center;gap:34px;height:330px;margin-top:26px;border-bottom:3px solid {DIM}">
<div {A(pop=8.6)} style="text-align:center"><div style="width:16px;height:16px;border-radius:50%;background:{CREAM};margin:0 auto 3px"></div><div style="width:20px;height:28px;border-radius:6px 6px 0 0;background:{CREAM}"></div></div>
<div {A(grow=[9.2, 0.6])} style="width:110px;height:96px;background:#3d5a55;display:flex;align-items:flex-end;justify-content:center;font-size:20px;padding-bottom:6px">보통 건물</div>
<div {A(grow=[10.2, 2.4])} style="width:240px;height:330px;background:repeating-linear-gradient(0deg,{AMBER} 0 12px,#c9952a 12px 14px);color:#14110a;display:flex;align-items:center;justify-content:center"><span class="en-d" {A(count=[10.2, 2.4, 48, "", ""])} style="font-size:64px;font-weight:800">48</span><span class="ko-d" style="font-size:44px">층</span></div></div>
<div {A(**{"in": 13.0})} style="font-size:26px;margin-top:16px;color:#d9ceb2">폭은 도시 한 블록 · 길이는 이 경기장 두 배</div></div></div>'''

def e_field():
    W, Hh, EZ = 780, 460, 50
    blk = (W - 2 * EZ) / 10
    lines = "".join(f'<div style="position:absolute;top:0;bottom:0;left:{EZ + i * blk - 1.5:.0f}px;width:3px;background:rgba(241,228,195,.75)"></div>' for i in range(11))
    nums = "".join(f'<div class="en-d" style="position:absolute;top:22px;left:{EZ + i * blk - 30:.0f}px;width:60px;text-align:center;font-size:24px;font-weight:700">{n}</div>'
                   for i, n in enumerate([10, 20, 30, 40, 50, 40, 30, 20, 10], 1))
    return f'''<div style="display:flex;gap:60px;align-items:center">
<div class="panel" {A(**{"in": 0.5})} style="width:{W}px;height:{Hh}px;position:relative;overflow:hidden">
<svg width="{W}" height="{Hh}" style="position:absolute;inset:0"><g {A(reveal=[1.8, 2.4, "r"])}><path d="M610 300 Q 400 40 170 270" stroke="{AMBER}" stroke-width="5" fill="none" stroke-dasharray="14 12"/></g>
<circle {A(pop=1.2)} cx="610" cy="300" r="12" fill="{RUST}"/><circle {A(pop=4.2)} cx="170" cy="270" r="12" fill="{AMBER}"/></svg>
<div {A(**{"in": 1.2})} style="position:absolute;left:500px;top:326px;width:220px;text-align:center;font-size:26px">케이프커내버럴<div style="font-size:20px;color:{DIM}">플로리다 · 발사</div></div>
<div {A(**{"in": 4.2})} style="position:absolute;left:60px;top:296px;width:220px;text-align:center;font-size:26px">휴스턴<div style="font-size:20px;color:{DIM}">라이스 경기장</div></div>
<div style="position:absolute;left:0;right:0;bottom:16px;text-align:center;font-size:19px;color:{DIM}">[지도 자리 — 퍼블릭 도메인 지도로 교체]</div></div>
<div {A(**{"in": 5.4})} style="width:{W}px;height:{Hh}px;position:relative;overflow:hidden;border-radius:18px;background:#3c6337;border:1.5px solid rgba(241,228,195,.25)">
<div style="position:absolute;top:0;bottom:0;left:0;width:{EZ}px;background:#2f4f2b"></div><div style="position:absolute;top:0;bottom:0;right:0;width:{EZ}px;background:#2f4f2b"></div>
<div {A(reveal=[6.8, 0.8, "c"])} style="position:absolute;top:0;bottom:0;left:{EZ + 4 * blk:.0f}px;width:{2 * blk:.0f}px;background:rgba(232,178,58,.35);box-shadow:inset 0 0 0 4px {AMBER}"></div>
{lines}{nums}
<svg {A(stamp=8.2)} width="110" height="110" style="position:absolute;left:{W / 2 - 55:.0f}px;top:{Hh / 2 - 30:.0f}px"><circle cx="55" cy="55" r="48" fill="none" stroke="{CREAM}" stroke-width="5"/><circle cx="55" cy="55" r="28" fill="none" stroke="{RUST}" stroke-width="5"/><circle cx="55" cy="55" r="9" fill="{AMBER}"/></svg>
<div {A(**{"in": 9.2})} style="position:absolute;left:0;right:0;bottom:18px;text-align:center"><span style="font-size:24px;background:rgba(10,20,18,.85);padding:6px 16px;border-radius:8px">40야드 선 사이 = 폭 20야드</span></div></div></div>'''

def e_money():
    return f'''<div style="display:flex;align-items:center;gap:150px">
<div style="width:820px;position:relative;height:460px">
<svg width="820" height="460" style="position:absolute;inset:0">
<g {A(**{"in": 0.4})}><rect x="404" y="70" width="12" height="340" fill="{DIM}"/><rect x="330" y="404" width="160" height="14" rx="4" fill="{DIM}"/></g>
<g {A(**{"in": 0.7, "tilt": [4.0, 1.4, 5, 410, 80]})}><rect x="90" y="74" width="640" height="10" rx="5" fill="{CREAM}"/>
<line x1="170" y1="84" x2="170" y2="190" stroke="{DIM}" stroke-width="2"/><line x1="650" y1="84" x2="650" y2="190" stroke="{DIM}" stroke-width="2"/></g>
<circle cx="410" cy="78" r="12" fill="{AMBER}"/></svg>
<div {A(**{"in": 1.5, "dy2": [4.0, 1.4, -40]})} style="position:absolute;left:20px;top:150px;width:300px;text-align:center">{sk.rocket(CREAM, 120)}
<div style="font-size:30px;margin-top:6px">우주 예산</div><div class="en-d glow" style="font-size:52px;font-weight:800;color:{AMBER}">$5.4B<span style="font-size:28px"> /년</span></div><div style="font-size:24px;color:{DIM}">54억 달러</div></div>
<div {A(**{"in": 2.5, "dy2": [4.0, 1.4, 30]})} style="position:absolute;left:500px;top:220px;width:300px;text-align:center">{sk.cig(40)}
<div style="font-size:30px;margin-top:16px">담배 · 시가 값</div><div class="ko-d" style="font-size:44px">조금 더 많음</div></div></div>
<div style="width:500px;text-align:center"><div class="lbl" {A(**{"in": 7.0})}>국민 1인당 · 일주일</div>
<div style="display:flex;align-items:center;justify-content:center;gap:28px;margin-top:40px">
<div class="en-d" {A(pop=7.8)} style="width:170px;height:170px;border-radius:50%;background:#b9b3a2;color:#14110a;border:6px double #6f6a5d;display:flex;align-items:center;justify-content:center;font-size:58px;font-weight:800">40¢</div>
<div class="en-d" {A(**{"in": 9.0, "dx": -30})} style="font-size:64px;color:{AMBER}">→</div>
<div class="en-d" {A(pop=10.0)} style="width:210px;height:210px;border-radius:50%;background:{AMBER};color:#14110a;border:6px double #9b7420;display:flex;align-items:center;justify-content:center;font-size:62px;font-weight:800">50¢+</div></div></div></div>'''

def e_check():
    items = ["24만 마일 떨어진 달까지", "300피트 넘는 로켓 = 이 경기장 길이", "아직 발명되지 않은 합금", "최고급 시계보다 정밀하게",
             "시속 2만 5천 마일로 대기권 재진입", "태양 온도의 절반쯤 되는 열", "가 본 적 없는 천체에서 안전하게 귀환"]
    rows = "".join(f'''<div {A(**{"in": 0.8 + i * 1.7, "dx": -30})} style="display:flex;align-items:center;gap:20px;font-size:32px;padding:10px 6px;border-bottom:1px solid rgba(241,228,195,.14)">
<span class="en-d" {A(pop=1.2 + i * 1.7)} style="width:44px;height:44px;flex:none;border-radius:8px;border:2px solid {AMBER};color:{AMBER};display:flex;align-items:center;justify-content:center;font-size:28px;font-weight:800">✓</span>{t}</div>''' for i, t in enumerate(items))
    return f'''<div style="display:flex;align-items:center;gap:110px">
<div style="width:860px">{rows}</div>
<div {A(stamp=14.2, rot=-6)} style="width:500px;height:300px;border:8px double {AMBER};border-radius:22px;display:flex;flex-direction:column;align-items:center;justify-content:center;color:{AMBER}" class="glow">
<div class="en-d" style="font-size:38px;font-weight:600;letter-spacing:6px">THEN</div><div class="en-d" style="font-size:76px;font-weight:800;line-height:1.05;text-align:center">WE MUST<br>BE BOLD</div></div></div>'''

def e_outro():
    cells = "".join(
        f'<div class="en-d" {A(flap=[1.2 + i * 0.28, c]) if c.isdigit() else ""} style="width:{40 if c == "." else 112}px;height:150px;{"" if c == "." else "background:linear-gradient(#26302d 0 49%,#0e1312 49% 51%,#1d2624 51%);border-radius:10px;box-shadow:0 6px 0 #070909;"}'
        f'display:flex;align-items:center;justify-content:center;font-size:110px;font-weight:700;color:{AMBER}">{c}</div>' for i, c in enumerate("1969.7.20"))
    return f'''<div style="text-align:center">
<div {A(**{"in": 0.5})} style="font-size:36px;color:{DIM}">약속한 «이 10년이 가기 전»</div>
<div {A(**{"in": 0.9})} style="display:flex;gap:12px;justify-content:center;margin:34px 0">{cells}</div>
<div class="ko-d" {A(**{"in": 4.6})} style="font-size:60px">아폴로 11호, 달 착륙</div>
<div class="en-d" {A(**{"in": 6.0})} style="font-size:22px;color:{DIM};margin-top:44px;letter-spacing:1px">FOOTAGE: NASA / JOHN F. KENNEDY PRESIDENTIAL LIBRARY (USG-15-29-2) · PUBLIC DOMAIN · VIA WIKIMEDIA COMMONS</div></div>'''

EXPL = {
 "E_INTRO": (12, explain_page("", "", E_INTRO, "1962년, 미국 대통령이 <b>«10년 안에 달에 가겠다»</b>고 선언한 연설", bg="storyboard_img/frame_545.jpg", stage_style="top:120px;bottom:230px")),
 "E_CONTEXT": (18, explain_page("왜 이 연설이 나왔나", "냉전 시대, 미국과 소련의 우주 경쟁", e_context(), "우주 경쟁에서 <b>소련이 앞서던 때</b>, 케네디는 국민을 설득해야 했습니다", warn="연도 · 사건 사실 확인 필요(fact-sheet)")),
 "E_RULER": (25, explain_page("인류 역사 5만 년을 50년으로 줄이면", "케네디의 비유를 한 줄 자로", e_ruler(), "5만 년을 50년으로 줄이면 <b>인쇄기는 올해, 페니실린은 지난주</b>에 나온 셈")),
 "E_RICE": (12, explain_page("«왜 라이스는 텍사스와 붙나?»", "관중이 웃은 이유", E_RICE, "연설 장소 라이스대가 <b>강팀 텍사스대에 도전하는 것</b>에 빗댄 농담", warn="두 학교 라이벌 관계 · 전력 사실 확인 필요")),
 "E_RHET": (18, explain_page("이 대목이 명연설이 된 이유", "질문 셋 → 같은 답 셋 → 반전", e_rhetoric(), "질문 셋에 같은 답 세 번, 그리고 <b>«쉬워서가 아니라 어려워서»</b>")),
 "E_CARS": (22, explain_page("새턴 로켓, 얼마나 크고 셀까", "케네디가 쓴 두 가지 비교", e_cars(), "로켓의 힘은 <b>자동차 1만 대</b>, 조립 건물은 <b>48층 높이</b>")),
 "E_FIELD": (18, explain_page("금성 탐사선의 정확도", "플로리다에서 쏴서 휴스턴 경기장 한가운데로", e_field(), "마리너호의 정확도 = <b>플로리다에서 쏴서 이 경기장 한가운데</b> 맞히기")),
 "E_MONEY": (22, explain_page("달 탐사, 얼마나 들었나", "1962년 케네디가 말한 숫자", e_money(), "연 <b>54억 달러</b> — 국민 한 사람이 <b>일주일에 50센트</b>쯤 내는 셈")),
 "E_CHECK": (24, explain_page("한 문장으로 설명한 달 로켓", "케네디가 쌓아 올린 조건들", e_check(), "1분 넘게 이어진 <b>한 문장</b> — 이걸 다 해내려면 <b>담대해야 한다</b>")),
 "E_OUTRO": (20, explain_page("", "", e_outro(), "약속한 «10년» 안에, 인류는 <b>정말로 달에 내렸습니다</b>", warn="날짜 · 사실 확인 필요(fact-sheet)", stage_style="top:120px;bottom:230px")),
}

ORDER = ["E_INTRO", "E_CONTEXT", "C1", "E_RULER", "C2", "E_RICE", "E_RHET", "C3", "E_CARS", "C4", "E_FIELD", "C5", "E_MONEY", "C6", "E_CHECK", "C7", "E_OUTRO"]
# 스토리보드 장면 번호(연설 구간을 나눈 지점, 원본 초)
SPLITS = {"C1": [148.0, 187.0], "C2": [542.0, 557.5], "C3": [646.0], "C4": [], "C5": [888.0], "C6": [964.0, 1000.5], "C7": [1064.3]}

def run(cmd):
    subprocess.run(cmd, check=True)

def main():
    # 타임라인
    tl, t, proxy = [], 0.0, 0.0
    for key in ORDER:
        if key.startswith("C"):
            c = CLIPS[key]; a, b = c["src"]; d = b - a
            cues = align(c)
            tl.append(dict(kind="speech", key=key, t0=round(t, 3), t1=round(t + d, 3), src=[a, b], proxy=round(proxy, 3),
                           zoom=c.get("zoom"), cues=[dict(s=round(x["s"], 2), e=round(x["e"], 2), en=x["en"], ko=x["ko"], q=x.get("quiet", False)) for x in cues]))
            t += d; proxy += d
        else:
            d, _ = EXPL[key]
            tl.append(dict(kind="explain", key=key, t0=round(t, 3), t1=round(t + d, 3)))
            t += d
    DUR = round(t, 3)
    # 장면 번호(스토리보드와 같은 26개)
    scenes, n = [], 1
    for seg in tl:
        if seg["kind"] == "explain":
            scenes.append(dict(no=n, t=seg["t0"])); n += 1
        else:
            scenes.append(dict(no=n, t=seg["t0"])); n += 1
            for sp in SPLITS[seg["key"]]:
                scenes.append(dict(no=n, t=round(seg["t0"] + sp - seg["src"][0], 2))); n += 1
    # 미리보기 영상(연설 구간만)
    clips = [s for s in tl if s["kind"] == "speech"]
    fc = "".join(f"[0:v]trim={s['src'][0]}:{s['src'][1]},setpts=PTS-STARTPTS[v{i}];" for i, s in enumerate(clips))
    fc += "".join(f"[v{i}]" for i in range(len(clips))) + f"concat=n={len(clips)}:v=1:a=0[v]"
    run(["ffmpeg", "-v", "error", "-y", "-i", str(SRC), "-filter_complex", fc, "-map", "[v]", "-c:v", "libx264", "-preset", "veryfast",
         "-crf", "23", "-g", "12", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(P / "speech.mp4")])
    # 소리
    full = SCR / "rice_full.wav"
    if not full.exists():
        run(["ffmpeg", "-v", "error", "-y", "-i", str(SRC), "-ac", "2", "-ar", "44100", str(full)])
    with wave.open(str(full)) as w:
        sr = w.getframerate(); src = np.frombuffer(w.readframes(w.getnframes()), np.int16).reshape(-1, 2).astype(np.float32) / 32768
    out = np.zeros((int(DUR * sr) + sr, 2), np.float32)
    fade = int(0.04 * sr)
    for s in clips:
        a, b = (int(x * sr) for x in s["src"]); seg = src[a:b].copy()
        ramp = np.linspace(0, 1, fade)[:, None]; seg[:fade] *= ramp; seg[-fade:] *= ramp[::-1]
        o = int(s["t0"] * sr); out[o:o + len(seg)] += seg
    rng = np.random.default_rng(7)
    for seg in tl[1:]:  # 전환 지직: 경계 앞뒤 0.2초
        c = int(seg["t0"] * sr); L = int(0.4 * sr)
        nz = rng.standard_normal((L, 2)).astype(np.float32)
        nz = np.cumsum(nz, axis=0) * 0.02 + nz * 0.6  # 거친 잡음
        env = np.sin(np.linspace(0, np.pi, L))[:, None] ** 0.6
        out[c - L // 2:c - L // 2 + L] += nz * env * 0.07
    out = np.clip(out, -1, 1)
    tmp = SCR / "preview_audio.wav"
    with wave.open(str(tmp), "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes((out * 32767).astype(np.int16).tobytes())
    run(["ffmpeg", "-v", "error", "-y", "-i", str(tmp), "-c:a", "aac", "-b:a", "160k", str(P / "preview_audio.m4a")])
    # html
    tpl = (P / "storyboard_src" / "preview_template.html").read_text(encoding="utf-8")
    expl_html = "".join(f'<section class="ex-scene" id="{k}">{v[1]}</section>' for k, v in EXPL.items())
    page = (tpl.replace("/*CSS*/", sk.CSS).replace("<!--FONT-->", sk.FONT).replace("<!--EXPLAIN-->", expl_html)
               .replace("/*DATA*/", "window.TL=" + json.dumps(tl, ensure_ascii=False) + ";window.DURATION=" + str(DUR) +
                        ";window.SCENES=" + json.dumps(scenes) + ";"))
    idx = P / "index.html"
    if idx.exists():
        k = 1
        while (P / f"index_v{k}.html").exists(): k += 1
        idx.rename(P / f"index_v{k}.html")
    idx.write_text(page, encoding="utf-8")
    ncue = sum(len(s["cues"]) for s in clips)
    print(f"index.html · 전체 {DUR:.1f}초 · 연설 {len(clips)}구간 · 자막 {ncue}개 · 장면 {len(scenes)}개")

if __name__ == "__main__":
    main()
