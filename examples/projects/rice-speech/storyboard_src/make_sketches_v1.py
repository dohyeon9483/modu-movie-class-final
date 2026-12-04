"""스토리보드용 장면 시안 그림(1920x1080 PNG)과 scenes.json 을 만든다.
연설 장면 = 원본 프레임 + 하단 영어/한글 이중 자막, 설명 장면 = 모션그래픽 시안 + 하단 한글 설명 자막.
실행: python -I make_sketches.py  (프로젝트 폴더 rice-speech 기준 경로를 스스로 찾는다)
"""
import json, subprocess, html, base64
from pathlib import Path
from playwright.sync_api import sync_playwright

P = Path(__file__).resolve().parents[1]          # projects/rice-speech
ROOT = P.parents[1]                              # 작업 폴더
SRC = ROOT / "raw" / "President_Kennedys_Speech_at_Rice_University.ogv"
IMG = P / "storyboard_img"
IMG.mkdir(exist_ok=True)

FONT = '<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/static/pretendard.min.css">'
BASE_CSS = """
*{box-sizing:border-box;margin:0;padding:0}
body{width:1920px;height:1080px;overflow:hidden;font-family:Pretendard,'Malgun Gothic',sans-serif;color:#fff;background:#05070f;position:relative}
.sub{position:absolute;left:0;right:0;bottom:0;padding:0 160px 54px;text-align:center;
  background:linear-gradient(to top,rgba(0,0,0,.88) 0%,rgba(0,0,0,.72) 60%,rgba(0,0,0,0) 100%);padding-top:70px}
.sub .en{font-size:34px;font-weight:500;color:#dfe6f2;line-height:1.3;margin-bottom:10px;letter-spacing:.2px}
.sub .ko{font-size:50px;font-weight:800;line-height:1.3;text-shadow:0 2px 6px rgba(0,0,0,.6)}
.sub .ko b{color:#ffd24a}
.chip{position:absolute;top:36px;left:40px;font-size:24px;font-weight:600;padding:8px 16px;border-radius:8px;background:rgba(0,0,0,.55);border:1px solid rgba(255,255,255,.25)}
.tc{position:absolute;top:36px;right:40px;font-size:22px;color:#9fb0c8;padding:8px 14px;border-radius:8px;background:rgba(0,0,0,.55);font-variant-numeric:tabular-nums}
.tag{display:inline-block;font-size:24px;font-weight:700;color:#05070f;background:#ffd24a;border-radius:6px;padding:4px 12px;margin-bottom:14px}
.ex{position:absolute;inset:0;background:radial-gradient(ellipse at 70% 20%,#1b2a4f 0%,#0a1024 55%,#05070f 100%)}
.stars{position:absolute;inset:0;background-image:radial-gradient(#ffffff55 1px,transparent 1.5px);background-size:90px 90px;opacity:.5}
.title{position:absolute;top:60px;left:90px;font-size:44px;font-weight:800}
.title small{display:block;font-size:26px;font-weight:500;color:#9fb0c8;margin-top:8px}
.stage{position:absolute;left:90px;right:90px;top:270px;bottom:230px}
.arrow{color:#ffd24a}
.note{position:absolute;right:40px;top:40px;font-size:20px;color:#ff9b9b;border:1px dashed #ff9b9b;padding:6px 12px;border-radius:6px}
"""

def frame(t):
    out = IMG / f"frame_{t:.0f}.jpg"
    if not out.exists():
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(t), "-i", str(SRC), "-frames:v", "1", "-q:v", "3", str(out)], check=True)
    return "data:image/jpeg;base64," + base64.b64encode(out.read_bytes()).decode()

def mmss(t):
    return f"{int(t//60)}:{int(t%60):02d}"

def speech_html(s):
    f = frame(s["rep"])
    return f"""<div style="position:absolute;inset:-40px;background:url('{f}') center/cover;filter:blur(28px) brightness(.45)"></div>
<img src="{f}" style="position:absolute;left:240px;top:0;width:1440px;height:1080px;object-fit:cover">
<div class="chip">JFK · 라이스대 연설 · 1962.9.12</div>
<div class="tc">원본 {mmss(s['src'][0])}–{mmss(s['src'][1])}</div>
<div class="sub"><div class="en">{html.escape(s['en'])}</div><div class="ko">{s['ko_html']}</div></div>"""

def explain_html(s):
    note = f'<div class="note">{s["warn"]}</div>' if s.get("warn") else ""
    return f"""<div class="ex"></div><div class="stars"></div>
<div class="title"><span class="tag">{s.get('tagname','한눈에 보기')}</span><br>{s['head']}<small>{s.get('subhead','')}</small></div>
{note}<div class="stage">{s['body']}</div>
<div class="sub"><div class="ko">{s['ko_html']}</div></div>"""

# ---------- 설명 화면 본문 ----------
def box(x, y, w, h, inner, style=""):
    return f'<div style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;{style}">{inner}</div>'

E_INTRO = """<div style="position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:18px;text-align:center">
<div style="font-size:30px;color:#9fb0c8;letter-spacing:6px">JOHN F. KENNEDY · RICE UNIVERSITY · 1962</div>
<div style="font-size:104px;font-weight:900;line-height:1.05">We choose to go<br>to the Moon</div>
<div style="font-size:58px;font-weight:800;color:#ffd24a">우리는 달에 가기로 했다</div></div>"""

def timeline(items):
    n = len(items); out = ['<div style="position:absolute;left:0;right:0;top:190px;height:6px;background:#3b4a6b;border-radius:3px"></div>']
    for i, (yr, txt, hi) in enumerate(items):
        x = int(i * (1740 - 260) / (n - 1))
        c = "#ffd24a" if hi else "#8fb4ff"
        out.append(box(x, 120, 260, 360, f"""<div style="text-align:center"><div style="font-size:40px;font-weight:800;color:{c}">{yr}</div>
<div style="width:26px;height:26px;border-radius:50%;background:{c};margin:22px auto 26px;box-shadow:0 0 0 8px {c}33"></div>
<div style="font-size:28px;line-height:1.35">{txt}</div></div>"""))
    return "".join(out)

E_CONTEXT = timeline([("1957", "소련<br>스푸트니크 1호", False), ("1961.4", "소련 가가린<br>첫 유인 우주비행", False),
                      ("1961.5", "케네디, 의회에<br>«10년 안에 달»", False), ("1962.9.12", "라이스대 연설<br>(이 영상)", True), ("1969.7", "아폴로 11호<br>달 착륙", False)])

def ruler():
    marks = [(0, "0년"), (40, "40년<br>가죽옷"), (45, "10년 전<br>동굴 밖으로"), (50, "지금")]
    o = ['<div style="position:absolute;left:0;right:0;top:110px;height:14px;background:linear-gradient(90deg,#26355a,#3b4a6b);border-radius:7px"></div>',
         '<div style="position:absolute;left:0;top:40px;font-size:30px;color:#9fb0c8">인류 기록 역사 50,000년 → 50년으로 압축</div>']
    for yr, t in [(0, "0년"), (40, "40년<br>가죽옷"), (40.2, ""), (50, "")]:
        pass
    for yr, t in [(0, "처음"), (40, "40년째<br>가죽옷"), (45, "10년 전<br>동굴 밖으로"), (48, "")]:
        x = int(yr / 50 * 1740)
        o.append(box(x - 2, 100, 4, 34, "", "background:#8fb4ff"))
        if t: o.append(box(x - 90, 150, 180, 120, f'<div style="text-align:center;font-size:26px;line-height:1.3">{t}</div>'))
    # 마지막 5년 확대
    o.append(box(1740 - 175, 96, 175, 42, "", "border:3px solid #ffd24a;border-radius:6px"))
    o.append('<div style="position:absolute;left:0;right:0;top:300px;height:2px;border-top:2px dashed #ffd24a55"></div>')
    o.append('<div style="position:absolute;left:0;top:318px;font-size:28px;color:#ffd24a">마지막 5년 확대 ▼</div>')
    zoom = [("5년 전", "글자 · 바퀴"), ("2년 전", "기독교"), ("올해", "인쇄기"), ("두 달 전", "증기기관"), ("지난달", "전기 · 전화<br>자동차 · 비행기"), ("지난주", "페니실린 · TV<br>원자력"), ("오늘 밤", "금성 → 별에 닿다")]
    for i, (a, b) in enumerate(zoom):
        x = int(i * 1740 / len(zoom))
        hi = i == len(zoom) - 1
        o.append(box(x, 370, 230, 190, f"""<div style="height:100%;border-radius:12px;padding:16px;background:{'#ffd24a' if hi else '#16213d'};color:{'#05070f' if hi else '#fff'};border:1px solid #3b4a6b">
<div style="font-size:28px;font-weight:800">{a}</div><div style="font-size:26px;margin-top:10px;line-height:1.3">{b}</div></div>"""))
    return "".join(o)

E_RICE = """<div style="position:absolute;inset:0;display:flex;align-items:center;justify-content:center;gap:120px">
<div style="width:420px;height:420px;border-radius:24px;background:#1d3b7a;display:flex;flex-direction:column;align-items:center;justify-content:center;border:4px solid #8fb4ff">
<div style="font-size:120px;font-weight:900">RICE</div><div style="font-size:30px;color:#cfe0ff">라이스대 · 연설 장소</div></div>
<div style="font-size:110px;font-weight:900;color:#ffd24a">VS</div>
<div style="width:420px;height:420px;border-radius:24px;background:#7a3b14;display:flex;flex-direction:column;align-items:center;justify-content:center;border:4px solid #ffb27a">
<div style="font-size:120px;font-weight:900">TEXAS</div><div style="font-size:30px;color:#ffe0cc">텍사스대 · 풋볼 강호</div></div></div>"""

E_RHETORIC = """<div style="position:absolute;left:0;top:0;width:760px;display:flex;flex-direction:column;gap:20px;font-size:36px">
<div style="padding:18px 24px;background:#16213d;border-radius:12px">Q. 왜 가장 높은 산을 오르나?</div>
<div style="padding:18px 24px;background:#16213d;border-radius:12px">Q. 왜 35년 전 대서양을 날았나?</div>
<div style="padding:18px 24px;background:#16213d;border-radius:12px">Q. 왜 라이스는 텍사스와 붙나?</div>
<div style="padding:18px 24px;background:#ffd24a;color:#05070f;border-radius:12px;font-weight:800">A. We choose to go to the Moon <span style="font-size:28px">× 3</span></div></div>
<div style="position:absolute;left:900px;top:30px;right:0;text-align:center">
<div style="font-size:86px;font-weight:900;color:#6b7a99;text-decoration:line-through;text-decoration-thickness:8px">EASY</div>
<div style="font-size:34px;color:#9fb0c8;margin:-4px 0 24px">쉬워서가 아니라</div>
<div style="font-size:150px;font-weight:900;color:#ffd24a;line-height:1">HARD</div>
<div style="font-size:40px;font-weight:800;margin-top:10px">어렵기 때문에</div></div>"""

def cars():
    icons = "".join('<span style="display:inline-block;width:34px;height:18px;margin:5px;border-radius:6px 10px 4px 4px;background:#8fb4ff"></span>' for _ in range(70))
    return f"""<div style="position:absolute;left:0;top:0;width:820px">
<div style="font-size:34px;color:#9fb0c8;margin-bottom:12px">새턴 C-1 로켓의 힘</div>
<div style="height:330px;overflow:hidden;line-height:0;-webkit-mask-image:linear-gradient(#000 60%,transparent)">{icons*3}</div>
<div style="font-size:72px;font-weight:900;color:#ffd24a;margin-top:-10px">🚗 × 10,000</div>
<div style="font-size:28px">가속 페달을 끝까지 밟은 자동차</div></div>
<div style="position:absolute;left:980px;top:0;right:0">
<div style="font-size:34px;color:#9fb0c8;margin-bottom:12px">새 로켓 조립 건물</div>
<div style="display:flex;align-items:flex-end;gap:40px;height:400px">
<div style="width:30px;height:18px;background:#fff;border-radius:4px" title="사람"></div>
<div style="width:120px;height:110px;background:#3b4a6b;display:flex;align-items:flex-end;justify-content:center;font-size:22px;padding-bottom:6px">보통 건물</div>
<div style="width:300px;height:400px;background:linear-gradient(#ffd24a,#c99a1a);color:#05070f;display:flex;align-items:center;justify-content:center;font-size:56px;font-weight:900">48층</div></div>
<div style="font-size:28px;margin-top:12px">폭은 도시 한 블록 · 길이는 이 경기장 두 배</div></div>"""

E_FIELD = """<div style="position:absolute;left:0;top:10px;width:700px;height:520px;border-radius:16px;background:#101a33;border:1px solid #3b4a6b">
<div style="position:absolute;left:520px;top:300px;font-size:28px">🚀 케이프커내버럴<br><span style="color:#9fb0c8;font-size:22px">(플로리다)</span></div>
<div style="position:absolute;left:90px;top:200px;font-size:28px">🏟 휴스턴<br><span style="color:#9fb0c8;font-size:22px">라이스 경기장</span></div>
<svg width="700" height="520" style="position:absolute;inset:0"><path d="M560 300 Q 380 60 160 200" stroke="#ffd24a" stroke-width="6" fill="none" stroke-dasharray="16 12"/></svg>
<div style="position:absolute;left:24px;bottom:16px;font-size:22px;color:#9fb0c8">지도 자리 — 실제 지도 자료로 교체</div></div>
<div style="position:absolute;left:800px;top:10px;right:0;height:520px;border-radius:16px;background:#1f6b35;overflow:hidden">
<div style="position:absolute;inset:0;background:repeating-linear-gradient(90deg,transparent 0 79px,#ffffffaa 79px 82px)"></div>
<div style="position:absolute;top:0;bottom:0;left:400px;width:160px;background:#ffd24a66;border-left:5px solid #ffd24a;border-right:5px solid #ffd24a"></div>
<div style="position:absolute;left:350px;top:24px;font-size:30px;font-weight:800">40 ← 50 → 40</div>
<div style="position:absolute;left:455px;top:220px;font-size:70px">🎯</div></div>"""

E_MONEY = """<div style="position:absolute;left:0;top:0;width:1000px;height:540px">
<div style="position:absolute;left:480px;top:40px;width:10px;height:380px;background:#8fb4ff"></div>
<div style="position:absolute;left:90px;top:120px;width:820px;height:10px;background:#8fb4ff;transform:rotate(-4deg)"></div>
<div style="position:absolute;left:40px;top:170px;width:330px;text-align:center"><div style="font-size:80px">🚀</div><div style="font-size:34px;font-weight:800">우주 예산</div><div style="font-size:44px;font-weight:900;color:#ffd24a">54억 달러/년</div></div>
<div style="position:absolute;left:620px;top:120px;width:330px;text-align:center"><div style="font-size:80px">🚬</div><div style="font-size:34px;font-weight:800">담배 · 시가 값</div><div style="font-size:44px;font-weight:900">조금 더 많음</div></div></div>
<div style="position:absolute;left:1120px;top:40px;right:0;text-align:center">
<div style="font-size:34px;color:#9fb0c8">국민 1인당 · 일주일</div>
<div style="display:flex;align-items:center;justify-content:center;gap:30px;margin-top:40px">
<div style="width:180px;height:180px;border-radius:50%;background:#b8c2d6;color:#05070f;display:flex;align-items:center;justify-content:center;font-size:64px;font-weight:900">40¢</div>
<div style="font-size:70px" class="arrow">→</div>
<div style="width:200px;height:200px;border-radius:50%;background:#ffd24a;color:#05070f;display:flex;align-items:center;justify-content:center;font-size:64px;font-weight:900">50¢+</div></div></div>"""

def checklist():
    items = ["24만 마일 떨어진 달까지", "300피트 넘는 로켓 = 이 경기장 길이", "아직 발명되지 않은 합금", "최고급 시계보다 정밀하게",
             "시속 2만 5천 마일로 재진입", "태양 온도의 절반쯤 되는 열", "가 본 적 없는 천체에서 안전하게 귀환"]
    rows = "".join(f'<div style="display:flex;gap:18px;align-items:center;font-size:36px;padding:9px 0;border-bottom:1px solid #26355a"><span style="color:#ffd24a;font-weight:900">✓</span>{t}</div>' for t in items)
    return f"""<div style="position:absolute;left:0;top:-30px;width:1000px">{rows}</div>
<div style="position:absolute;right:60px;top:120px;width:520px;height:240px;border:8px solid #ffd24a;border-radius:20px;transform:rotate(-6deg);display:flex;flex-direction:column;align-items:center;justify-content:center">
<div style="font-size:40px;color:#ffd24a;font-weight:700">then</div><div style="font-size:78px;font-weight:900;color:#ffd24a">we must be bold</div></div>"""

E_OUTRO = """<div style="position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;gap:16px">
<div style="font-size:40px;color:#9fb0c8">«이 10년이 가기 전에»</div>
<div style="font-size:120px;font-weight:900;color:#ffd24a">1969. 7. 20</div>
<div style="font-size:52px;font-weight:800">아폴로 11호, 달 착륙</div>
<div style="font-size:26px;color:#9fb0c8;margin-top:40px">영상: NASA / John F. Kennedy Presidential Library (USG-15-29-2), Public Domain — via Wikimedia Commons</div></div>"""

# ---------- 장면 목록 ----------
# kind: speech(src 구간, rep 대표 프레임) / explain(dur 길이)
SC = [
 dict(kind="explain", dur=12, head="", tagname="인트로", body=E_INTRO, bg_frame=545,
      ko_html="1962년, 미국 대통령이 <b>«10년 안에 달에 가겠다»</b>고 선언한 연설",
      screen="원본 프레임을 어둡게 깐 위에 큰 제목 «We choose to go to the Moon» / «우리는 달에 가기로 했다»가 한 줄씩 떠오른다. 연사 · 날짜 · 장소 한 줄.",
      sound="연설 현장 환호(원본 0:03–0:18)를 작게 깔고 시작", note="제목 문구는 연설 원문 그대로"),
 dict(kind="explain", dur=18, head="왜 이 연설이 나왔나", subhead="냉전 시대, 우주 경쟁", body=E_CONTEXT,
      warn="연도 · 사건 사실 확인 필요(fact-sheet)",
      ko_html="우주 경쟁에서 <b>소련이 앞서던 때</b>, 케네디는 국민을 설득해야 했습니다",
      screen="왼쪽에서 오른쪽으로 연표가 그려지며 점이 하나씩 켜진다: 1957 스푸트니크 → 1961 가가린 → 1961 의회 목표 → 1962.9.12 이 연설(노랑 강조) → 1969 달 착륙(흐리게, 마지막에 다시 등장).",
      sound="잔잔한 배경음", note="화면 글자 · 연도는 facts.md 에서 «확인됨»만 쓴다"),
 dict(kind="speech", src=(118.5, 148.0), rep=130, en="condense, if you will, the 50,000 years of man's recorded history in a time span of but a half-century.",
      ko_html="기록된 인류 역사 <b>5만 년</b>을 <b>50년</b>으로 줄여 봅시다", screen="연설 화면(4:3 원본을 가운데, 양옆은 같은 화면을 흐리게). 하단 영어 + 한글 이중 자막.", sound="원본 연설", note="1/3 — 인류사 압축 구간 시작"),
 dict(kind="speech", src=(148.0, 187.0), rep=160, en="Only five years ago man learned to write and use a cart with wheels.",
      ko_html="겨우 <b>5년 전</b>에야 인류는 글을 쓰고 바퀴 달린 수레를 썼습니다", screen="연설 화면 + 이중 자막", sound="원본 연설", note="2/3"),
 dict(kind="speech", src=(187.0, 212.6), rep=205, en="we will have literally reached the stars before midnight tonight.",
      ko_html="<b>오늘 자정 전에</b>, 말 그대로 별에 닿게 됩니다", screen="연설 화면 + 이중 자막", sound="원본 연설", note="3/3 — 이 문장 뒤 설명 화면으로"),
 dict(kind="explain", dur=25, head="인류 역사 5만 년을 50년으로 줄이면", subhead="케네디의 비유를 한 줄 자로", body=ruler(),
      ko_html="5만 년을 50년으로 줄이면 <b>인쇄기는 올해, 페니실린은 지난주</b>에 나온 셈",
      screen="50년짜리 자가 그려지고, 40년째 «가죽옷» · 45년째 «동굴 밖» 표시. 마지막 5년이 노란 틀로 확대되며 카드 7장이 차례로 뒤집힌다(글자 · 바퀴 → … → 오늘 밤 금성). 마지막 카드만 노랑.",
      sound="카드가 뒤집힐 때마다 «톡»", note="카드 내용은 연설 원문 그대로(지어낸 사건 없음)"),
 dict(kind="speech", src=(525.5, 542.0), rep=538, en="Why climb the highest mountain? … Why does Rice play Texas?",
      ko_html="왜 가장 높은 산을 오를까요? … <b>왜 라이스대는 텍사스대와 붙을까요?</b>", screen="연설 화면 + 이중 자막. 마지막 질문 뒤 관중 웃음 · 박수", sound="원본(웃음 · 박수 살림)", note="핵심 구간 시작"),
 dict(kind="speech", src=(542.0, 557.5), rep=545, en="We choose to go to the Moon. We choose to go to the Moon.",
      ko_html="<b>우리는 달에 가기로 했습니다.</b>", screen="연설 화면 + 이중 자막. 실제로 세 번 말한 것을 자막도 세 번 따라간다. 박수 6초(9:07–9:13)는 자막 없이 «(박수)»만",
      sound="원본(박수)", note="자막 강조 1순위 — 화면 살짝 줌인 효과 후보"),
 dict(kind="speech", src=(557.5, 578.0), rep=559, en="not because they are easy, but because they are hard,",
      ko_html="<b>쉬워서가 아니라, 어렵기 때문입니다</b>", screen="연설 화면 + 이중 자막. «easy / hard» 와 «쉬워서 / 어렵기» 강조색", sound="원본 연설", note="연설에서 가장 유명한 구절"),
 dict(kind="explain", dur=12, head="«왜 라이스는 텍사스와 붙나?»", subhead="관중이 웃은 이유", body=E_RICE, warn="두 학교 라이벌 관계 · 전력 사실 확인 필요",
      ko_html="연설 장소인 라이스대가 <b>강팀 텍사스대에 도전하는 것</b>에 달 탐사를 빗댄 농담",
      screen="RICE 와 TEXAS 글자 방패가 양쪽에서 밀려 들어오고 가운데 VS 가 튕긴다. 학교 로고는 쓰지 않고 글자만.", sound="«쿵» 효과음", note="학교 로고 · 마스코트 쓰지 않기"),
 dict(kind="explain", dur=18, head="이 대목이 명연설이 된 이유", subhead="질문 셋 → 같은 답 셋 → 반전", body=E_RHETORIC,
      ko_html="질문 셋에 같은 답 세 번, 그리고 <b>«쉬워서가 아니라 어려워서»</b>",
      screen="왼쪽에 질문 카드 3장이 차례로 쌓이고 마지막에 노란 답 카드. 오른쪽에 EASY 가 나타났다 줄이 그어지고, HARD 가 크게 떨어진다.", sound="질문마다 «톡», HARD 에 «쿵»", note=""),
 dict(kind="speech", src=(608.8, 646.0), rep=625, en="generating power equivalent to 10,000 automobiles with their accelerators on the floor.",
      ko_html="가속 페달을 끝까지 밟은 <b>자동차 1만 대</b>와 맞먹는 힘", screen="연설 화면 + 이중 자막", sound="원본 연설", note="숫자 구간 1/2"),
 dict(kind="speech", src=(646.0, 660.9), rep=650, en="as tall as a 48 story structure, as wide as a city block,",
      ko_html="<b>48층 건물</b> 높이에, 도시 한 블록 폭", screen="연설 화면 + 이중 자막", sound="원본 연설", note="2/2"),
 dict(kind="explain", dur=22, head="새턴 로켓, 얼마나 크고 셀까", subhead="케네디가 쓴 두 가지 비교", body=cars(),
      ko_html="로켓의 힘은 <b>자동차 1만 대</b>, 조립 건물은 <b>48층 높이</b>",
      screen="왼쪽: 자동차 아이콘이 화면을 채우며 불어나고 숫자가 0 → 10,000 으로 올라간다. 오른쪽: 사람 → 보통 건물 → 48층 건물이 아래에서 솟아오른다.",
      sound="숫자 올라가는 «틱틱», 건물 솟을 때 낮은 울림", note="조립 건물이 나중의 어떤 건물인지 덧붙이려면 사실 확인 뒤"),
 dict(kind="speech", src=(681.0, 705.0), rep=700, en="dropping it in this stadium between the 40-yard lines.",
      ko_html="이 경기장의 <b>40야드 선 사이</b>에 떨어뜨리는 셈입니다", screen="연설 화면 + 이중 자막. 앞부분: «금성으로 가는 마리너호는 우주과학 역사상 가장 정교한 기계»", sound="원본 연설", note=""),
 dict(kind="explain", dur=18, head="금성 탐사선의 정확도", subhead="플로리다에서 쏴서 휴스턴 경기장 한가운데로", body=E_FIELD,
      ko_html="마리너호의 정확도 = <b>플로리다에서 쏴서 이 경기장 한가운데</b> 맞히기",
      screen="왼쪽 지도: 케이프커내버럴에서 휴스턴까지 점선 궤적이 그려진다. 오른쪽: 풋볼 경기장으로 줌인, 40야드 선 사이 20야드 띠가 노랗게 켜지고 과녁이 꽂힌다.",
      sound="«슈웅» → «탁»", note="지도는 퍼블릭 도메인 지도(예: 미국 정부 자료)로 교체 — 출처 기록"),
 dict(kind="speech", src=(857.0, 888.0), rep=880, en="a staggering sum, though somewhat less than we pay for cigarettes and cigars every year.",
      ko_html="엄청난 액수지만, <b>해마다 담배와 시가에 쓰는 돈보다는 조금 적습니다</b>", screen="연설 화면 + 이중 자막. 앞부분: «올해 우주 예산은 54억 달러»", sound="원본(관중 반응)", note="반전 웃음 포인트"),
 dict(kind="speech", src=(888.0, 921.6), rep=895, en="from 40 cents per person per week to more than 50 cents a week",
      ko_html="1인당 일주일에 <b>40센트에서 50센트 넘게</b>로", screen="연설 화면 + 이중 자막", sound="원본 연설", note="«Space expenditures» 를 두 번 말함 — 자막은 한 번"),
 dict(kind="explain", dur=22, head="달 탐사, 얼마나 들었나", subhead="1962년 케네디가 말한 숫자", body=E_MONEY,
      ko_html="연 <b>54억 달러</b> — 국민 한 사람이 <b>일주일에 50센트</b>쯤 내는 셈",
      screen="왼쪽 저울: 로켓(우주 예산)과 담배 · 시가가 올라가고, 담배 쪽이 살짝 더 내려간다. 오른쪽: 40¢ 동전이 50¢ 로 커진다.",
      sound="저울 «덜컹», 동전 «짤랑»", note="숫자는 연설 속 1962년 기준 그대로 — 오늘 가치로 바꾸려면 출처 필요"),
 dict(kind="speech", src=(921.6, 964.0), rep=945, en="made of new metal alloys, some of which have not yet been invented,",
      ko_html="새 합금으로 만든 로켓 — <b>그중 몇몇은 아직 발명되지도 않았습니다</b>", screen="연설 화면 + 이중 자막", sound="원본 연설", note="1분 넘게 이어지는 한 문장 1/2"),
 dict(kind="speech", src=(964.0, 1000.5), rep=990, en="and do it right, and do it first before this decade is out — then we must be bold.",
      ko_html="제대로, 이 10년이 가기 전에 먼저 해내려면 — <b>우리는 담대해야 합니다</b>", screen="연설 화면 + 이중 자막", sound="원본(박수)", note="2/2 — «and do all this» 두 번 말함"),
 dict(kind="speech", src=(1000.5, 1009.1), rep=1003, en="I'm the one who is doing all the work, so we just want you to stay cool for a minute.",
      ko_html="일은 제가 다 하고 있으니, <b>여러분은 잠깐 시원하게 계시죠</b>", screen="연설 화면 + 이중 자막. 화면 구석에 «(웃음)» · 온도계 아이콘", sound="원본(웃음)", note="무더운 날씨 즉흥 농담 — 바로 앞 «오늘 여기만큼 뜨겁죠»와 이어짐"),
 dict(kind="explain", dur=24, head="한 문장으로 설명한 달 로켓", subhead="케네디가 쌓아 올린 조건들", body=checklist(),
      ko_html="1분 넘게 이어진 <b>한 문장</b> — 이걸 다 해내려면 <b>담대해야 한다</b>",
      screen="체크리스트 7줄이 한 줄씩 그려지며 ✓ 가 찍힌다. 마지막에 «then we must be bold» 도장이 비스듬히 «쾅».", sound="줄마다 «톡», 도장 «쾅»", note="항목은 모두 연설 원문 속 표현"),
 dict(kind="speech", src=(1050.5, 1064.3), rep=1056, en="He said, \"Because it is there.\"",
      ko_html="그는 말했습니다. <b>«거기 있으니까.»</b>", screen="연설 화면 + 이중 자막. 앞부분: «에베레스트에서 숨진 영국 탐험가 조지 맬러리는 왜 오르냐는 질문에»", sound="원본 연설", note="맺음 1/2"),
 dict(kind="speech", src=(1064.3, 1084.0), rep=1066, en="Well, space is there, and we're going to climb it,",
      ko_html="그래요, <b>우주가 거기 있고, 우리는 오를 겁니다</b>", screen="연설 화면 + 이중 자막 → «Thank you» 뒤 박수", sound="원본(박수)", note="맺음 2/2"),
 dict(kind="explain", dur=20, head="", tagname="그 뒤", body=E_OUTRO, warn="날짜 · 사실 확인 필요(fact-sheet)",
      ko_html="약속한 «10년» 안에, 인류는 <b>정말로 달에 내렸습니다</b>",
      screen="검은 화면에서 «1969. 7. 20» 숫자가 하나씩 돌아가 멈추고, «아폴로 11호, 달 착륙». 맨 아래 출처 표기 한 줄.", sound="박수가 잦아들고 잔잔한 배경음", note="달 착륙 사진을 쓰면 NASA 퍼블릭 도메인 자료 · 출처 기록"),
]

def page(inner):
    return f"<!doctype html><html><head><meta charset='utf-8'>{FONT}<style>{BASE_CSS}</style></head><body>{inner}</body></html>"

def main():
    t = 0.0
    scenes = []
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        pg = b.new_page(viewport={"width": 1920, "height": 1080})
        for i, s in enumerate(SC, 1):
            if s["kind"] == "speech":
                inner = speech_html(s); dur = s["src"][1] - s["src"][0]
            else:
                inner = explain_html(s); dur = s["dur"]
                if s.get("bg_frame"):
                    f = frame(s["bg_frame"])
                    inner = f'<div style="position:absolute;inset:0;background:url(\'{f}\') center/cover;filter:brightness(.28) blur(3px)"></div>' + inner.replace('<div class="ex"></div><div class="stars"></div>', "")
            pg.set_content(page(inner), wait_until="networkidle")
            pg.wait_for_timeout(150)
            png = IMG / f"s{i:02d}.png"
            pg.screenshot(path=str(png))
            ko_plain = html.unescape(s["ko_html"].replace("<b>", "").replace("</b>", ""))
            kind = "연설" if s["kind"] == "speech" else "설명 화면"
            cap = f"[EN] {s['en']}\n[KO] {ko_plain}" if s["kind"] == "speech" else f"[KO 설명] {ko_plain}"
            note = s.get("note", "")
            if s["kind"] == "speech":
                note = f"원본 {mmss(s['src'][0])}–{mmss(s['src'][1])} · " + note
            if s.get("warn"):
                note = (note + " · " if note else "") + "⚠ " + s["warn"]
            scenes.append(dict(no=i, start=round(t, 1), end=round(t + dur, 1), screen=f"[{kind}] " + s["screen"],
                               caption=cap, sound=s.get("sound", ""), note=note, sketch=f"storyboard_img/{png.name}"))
            t += dur
        b.close()
    data = dict(title="케네디 «우리는 달에 가기로 했다» — 해설 편집본 스토리보드", project="rice-speech",
                size={"width": 1920, "height": 1080},
                memo="가로 1920×1080 · 약 %d분 %02d초. 연설 장면은 하단 영어 + 한글 이중 자막, 비유 · 숫자는 대사 뒤 설명 화면(모션그래픽) + 한글 설명 자막. 그림은 시안(실제 움직임 없음). 연설 시각은 받아쓰기 기준이며 시안 때 낱말 시각으로 맞춘다. ⚠ 표시는 화면에 넣기 전 사실 확인이 필요한 것." % (t // 60, t % 60),
                scenes=scenes)
    (P / "scenes.json").write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"장면 {len(scenes)}개, 전체 {t:.1f}초")

if __name__ == "__main__":
    main()
