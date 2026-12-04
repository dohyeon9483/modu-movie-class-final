"""스토리보드 v2 → 편집실용 시안(index.html, render(t) 방식) — 시안 v2
코멘트 반영(2026-11-30):
  · 11.5초 «인트로가 너무 길고 지루함» → 인트로 12초 → 약 6초, 움직임을 빠르게
  · 15.4초 «설명 부분에 효과음이 없고, 하단 자막이 한 줄뿐, 자막에 맞춰 화면 효과가 진행돼야 함»
      → 설명 화면마다 자막을 3~7개 마디로 나누고, 마디가 바뀔 때마다 화면 동작 + 효과음이 같이 일어나게
      → 설명 화면 동안만 잔잔한 배경음악(코드 합성), 연설 위에는 깔지 않음
연설 자막 · 정렬 규칙은 build_preview_v1.py 의 것을 그대로 쓴다.
효과음 · 배경음악: sound-kit(_shared/sfx.py · music_synth.py) 코드 합성 — 받은 음원 없음.
실행: python -I build_preview.py
"""
import json, re, subprocess, importlib.util, wave, sys
from pathlib import Path
import numpy as np

P = Path(__file__).resolve().parents[1]
ROOT = P.parents[1]
SKILLS = ROOT / ".claude" / "skills"
SCR = Path(r"C:\Users\admin\AppData\Local\Temp\claude\f2b845d04f214606\9fd53553-ceb7-498f-845c-9c3ee8be1444\scratchpad")

def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m

v1 = load("v1", P / "storyboard_src" / "build_preview_v1.py")     # CLIPS · align · SRC
sk = v1.sk
sys.path.insert(0, str(SKILLS / "_shared")); sys.path.insert(0, str(SKILLS / "sound-kit" / "scripts"))
import sfx as SFX
import music_synth as MUS
CREAM, AMBER, TEAL, RUST, DIM = sk.CREAM, sk.AMBER, sk.TEAL, sk.RUST, sk.DIM
A = v1.A

# ---------------- 마디(자막) 시간 ----------------
def plain(h): return re.sub(r"<[^>]+>", "", h)
def beat_len(h): return round(max(1.9, len(plain(h)) / 9.5 + 0.55), 2)   # v3: 자막 전환을 빠르게(v2: 7자/초 + 1초)
SPEED = 0.6   # v3: 마디 안 동작 간격을 0.6배로

class Ex:
    """설명 화면 하나: 자막 마디 목록 → 마디 시작 시각 S[i], 효과음 목록"""
    def __init__(self, caps, lead=0.25, tail=0.5, lens=None):
        self.caps = caps; self.S = []; t = lead
        for i, c in enumerate(caps):
            self.S.append(round(t, 2)); t += (lens[i] if lens else beat_len(c))
        self.dur = round(t + tail, 2)
        self.capt = [dict(s=self.S[i], e=(self.S[i + 1] if i + 1 < len(caps) else self.dur), h=c) for i, c in enumerate(caps)]
        self.sfx = []
        self.L = [(self.S[i + 1] if i + 1 < len(self.S) else self.dur) - self.S[i] for i in range(len(self.S))]
    def b(self, i, off=0.0): return round(self.S[i] + min(off * SPEED, max(0.0, self.L[i] - 0.3)), 2)
    def s(self, t, name, gain=1.0): self.sfx.append((t, name, gain)); return t

# ---------------- 설명 화면 틀 ----------------
def page(ex, head, subhead, body, warn="", bg=None, stage_style=""):
    w = f'<div class="warn">⚠ {warn}</div>' if warn else ""
    hd = "" if not head else f'''<div class="hd"><span class="pill" {A(**{"in": 0.0})}>EXPLAINER · 한눈에 보기</span>
<div class="h1" {A(**{"in": 0.1})}>{head}</div><div class="h2" {A(**{"in": 0.2})}>{subhead}</div></div>'''
    bgdiv = (f'<div style="position:absolute;inset:26px;border-radius:46px;background:url(\'{bg}\') center/cover;filter:sepia(.35) brightness(.3) contrast(1.1)"></div>'
             if bg else '<div class="crt"></div>')
    if head: ex.s(0.05, "sweep", .8)
    return f'''{bgdiv}{w}<div class="bug">● <b>1962</b> · RICE STADIUM</div>{hd}
<div class="stage" style="{stage_style}">{body}</div><div class="fx"></div><div class="grain"></div>
<div class="sub"><div class="ko"></div></div>'''

# ---------------- 1. 인트로 (약 6초) ----------------
def x_intro():
    ex = Ex(["1962년, 미국 대통령이 <b>«10년 안에 달에 가겠다»</b>고 선언합니다"], lead=0.9, tail=0.6, lens=[3.4])
    body = f"""<div style="text-align:center">
<div class="en-d" {A(**{"in": 0.15})} style="font-size:26px;letter-spacing:8px;color:{DIM}">JOHN F. KENNEDY · RICE UNIVERSITY · SEPT. 12, 1962</div>
<div {A(reveal=[0.3, 0.4, "c"])} style="width:520px;height:2px;background:{AMBER};margin:30px auto"></div>
<div class="en-d glow" {A(stamp=0.5)} style="font-size:112px;font-weight:800;line-height:1.02;letter-spacing:-1px">We choose to go<br>to the Moon</div>
<div {A(reveal=[0.8, 0.4, "c"])} style="width:520px;height:2px;background:{AMBER};margin:34px auto 26px"></div>
<div class="ko-d glow" {A(**{"in": 0.9})} style="font-size:64px;color:{AMBER}">우리는 달에 가기로 했다</div></div>"""
    ex.s(0.0, "open", 1.0); ex.s(0.5, "dudung", .7); ex.s(0.9, "accent", .8)
    return ex, page(ex, "", "", body, bg="storyboard_img/frame_545.jpg", stage_style="top:120px;bottom:230px")

# ---------------- 2. 배경 ----------------
def x_context():
    ex = Ex(["1957년, 소련이 첫 인공위성 <b>스푸트니크</b>를 쏘아 올렸고",
             "1961년 4월, 소련의 <b>가가린</b>이 처음으로 우주를 날았습니다",
             "한 달 뒤 케네디는 의회에서 <b>«10년 안에 달에»</b>를 약속했고",
             "1962년 9월, 그 약속을 국민에게 설득한 연설이 <b>바로 이것</b>입니다"])
    items = [("1957", "소련<br>스푸트니크 1호"), ("1961.4", "소련 가가린<br>첫 유인 우주비행"), ("1961.5", "케네디, 의회에<br>«10년 안에 달»"), ("1962.9", "라이스대 연설<br>(이 영상)")]
    cells = ""
    for i, (yr, txt) in enumerate(items):
        hi = i == 3; t0 = ex.b(i, 0.15)
        cells += f'''<div style="flex:1;text-align:center">
<div class="en-d" {A(**{"in": t0})} style="height:56px;line-height:56px;font-size:48px;font-weight:700;color:{AMBER if hi else CREAM}">{yr}</div>
<div {A(pop=t0)} style="width:28px;height:28px;margin:18px auto 24px;border-radius:50%;background:{AMBER if hi else '#142826'};border:4px solid {AMBER if hi else TEAL};{'box-shadow:0 0 0 12px rgba(232,178,58,.22)' if hi else ''}"></div>
<div {A(**{"in": t0 + 0.2})} style="font-size:30px;line-height:1.4;color:{CREAM if hi else '#d9ceb2'}">{txt}</div></div>'''
        ex.s(t0, "ding" if hi else "pop", .5 if hi else .7)
    body = f'''<div style="position:relative;width:100%"><div {A(reveal=[0.2, ex.b(3, 0.2) - 0.2, "l"])} style="position:absolute;left:12.5%;right:12.5%;top:85px;height:4px;background:{TEAL};opacity:.6"></div>
<div style="display:flex;position:relative">{cells}</div></div>'''
    return ex, page(ex, "왜 이 연설이 나왔나", "냉전 시대, 미국과 소련의 우주 경쟁", body, warn="연도 · 사건 사실 확인 필요(fact-sheet)")

# ---------------- 3. 인류사 50년 자 ----------------
def x_ruler():
    ex = Ex(["인류 역사 <b>5만 년</b>을 <b>50년짜리 자</b>로 줄여 보면",
             "처음 40년 동안은 <b>거의 아무것도</b> 모릅니다",
             "40년째에 겨우 가죽옷, <b>10년 전</b>에야 동굴에서 나왔죠",
             "진짜 변화는 전부 <b>마지막 5년</b>에 몰려 있습니다",
             "5년 전 글자와 바퀴, 2년 전 기독교, <b>올해 인쇄기</b>",
             "두 달 전 증기기관, <b>지난달</b> 전기 · 자동차 · 비행기",
             "<b>지난주</b> 페니실린과 TV — 그리고 <b>오늘 밤, 별에 닿습니다</b>"])
    W = 1600
    ticks = "".join(f'<div class="en-d" {A(**{"in": ex.b(0, 0.6)})} style="position:absolute;left:{y/50*W-30}px;width:60px;top:58px;text-align:center;font-size:22px;color:{DIM}">{y}</div>'
                    f'<div {A(**{"in": ex.b(0, 0.6)})} style="position:absolute;left:{y/50*W-1}px;top:30px;width:2px;height:22px;background:{DIM}"></div>' for y in range(0, 51, 10))
    ev = ""
    for y, t, off in [(40, "40년째<br>가죽옷", 0.2), (45, "10년 전<br>동굴 밖", 1.6)]:
        t0 = ex.b(2, off)
        ev += (f'<div {A(**{"in": t0})} style="position:absolute;left:{y/50*W-70}px;width:140px;top:-74px;text-align:center;font-size:24px;line-height:1.25">{t}</div>'
               f'<div {A(**{"in": t0})} style="position:absolute;left:{y/50*W-1}px;top:-14px;width:2px;height:44px;background:{TEAL}"></div>'
               f'<div {A(pop=t0)} style="position:absolute;left:{y/50*W-7}px;top:29px;width:14px;height:14px;border-radius:50%;background:{TEAL}"></div>')
        ex.s(t0, "tick", 1.0)
    ev += f'<div {A(**{"in": ex.b(1, 0.3)})} style="position:absolute;left:0;width:{40/50*W}px;top:-44px;text-align:center;font-size:24px;color:{DIM}">처음 40년 — 거의 알 수 없음</div>'
    ev += f'<div {A(reveal=[ex.b(1, 0.1), 0.9, "l"])} style="position:absolute;left:0;width:{40/50*W - 20}px;top:-12px;height:2px;border-top:2px dashed rgba(143,163,154,.6)"></div>'
    ex.s(ex.b(1, 0.1), "sweep", .7)
    zoom = [("5년 전", "글자 · 바퀴"), ("2년 전", "기독교"), ("올해", "인쇄기"), ("두 달 전", "증기기관"),
            ("지난달", "전기 · 전화<br>자동차 · 비행기"), ("지난주", "페니실린<br>TV · 원자력"), ("오늘 밤", "금성<br>«별에 닿다»")]
    when = [ex.b(4, 0.1), ex.b(4, 1.5), ex.b(4, 3.0), ex.b(5, 0.1), ex.b(5, 1.6), ex.b(6, 0.1), ex.b(6, 2.6)]
    cards = ""
    for i, (a, b) in enumerate(zoom):
        cards += f'''<div {A(flip=when[i])} style="flex:1;height:178px;border-radius:14px;padding:18px 10px;text-align:center;
background:{AMBER if i == 6 else 'rgba(241,228,195,.05)'};border:1.5px solid {AMBER if i == 6 else 'rgba(241,228,195,.18)'};color:{'#14110a' if i == 6 else CREAM}">
<div class="ko-d" style="font-size:32px">{a}</div><div style="font-size:24px;line-height:1.35;margin-top:12px">{b}</div></div>'''
        ex.s(when[i], "ding" if i == 6 else "card", .55 if i == 6 else 1.0)
    body = f'''<div style="width:{W}px">
<div style="position:relative;height:96px;margin-top:70px">
<div {A(reveal=[ex.b(0, 0.1), 0.8, "l"])} style="position:absolute;left:0;right:0;top:30px;height:12px;border-radius:6px;background:linear-gradient(90deg,#2b4a46,{TEAL})"></div>
{ticks}{ev}
<div {A(pop=ex.b(3, 0.15))} style="position:absolute;left:{45/50*W}px;right:-10px;top:18px;height:36px;border:3px solid {AMBER};border-radius:8px"></div>
<div {A(**{"in": ex.b(3, 0.5)})} style="position:absolute;right:-10px;top:96px;font-size:24px;font-weight:700;color:{AMBER}">마지막 5년 확대 ▼</div></div>
<div style="display:flex;gap:16px;margin-top:56px">{cards}</div></div>'''
    ex.s(ex.b(0, 0.1), "rise", .8); ex.s(ex.b(3, 0.15), "circle", 1.0)
    return ex, page(ex, "인류 역사 5만 년을 50년으로 줄이면", "케네디의 비유를 한 줄 자로", body)

# ---------------- 4. 라이스 vs 텍사스 ----------------
def x_rice():
    ex = Ex(["라이스대는 연설이 열린 <b>바로 이 경기장의 주인</b>",
             "상대는 당시 풋볼 강호였던 <b>텍사스대</b>",
             "이기기 어려운 상대에게 도전하기 — <b>달 탐사도 그렇다</b>는 농담이었죠"])
    def badge(name, sub, col, t0, dx):
        return f'''<div {A(**{"in": t0, "dx": dx})} style="width:400px;height:380px;border-radius:26px;background:{col};border:4px solid {CREAM};box-shadow:inset 0 0 0 10px rgba(0,0,0,.18);
display:flex;flex-direction:column;align-items:center;justify-content:center;gap:14px">
<div class="en-d" style="font-size:96px;font-weight:800;letter-spacing:2px;line-height:1">{name}</div>
<div style="width:120px;height:2px;background:{CREAM};opacity:.6"></div><div style="font-size:30px">{sub}</div></div>'''
    body = f'''<div style="display:flex;align-items:center;gap:90px">{badge("RICE", "라이스대 · 연설 장소", "#2d4f7c", ex.b(0, 0.1), -260)}
<div class="en-d glow" {A(stamp=ex.b(2, 0.1))} style="font-size:120px;font-weight:800;color:{AMBER}">VS</div>{badge("TEXAS", "텍사스대 · 풋볼 강호", "#a4532b", ex.b(1, 0.1), 260)}</div>'''
    ex.s(ex.b(0, 0.05), "whoosh", .6); ex.s(ex.b(1, 0.05), "whoosh", .6); ex.s(ex.b(2, 0.1), "ttaeng", .6)
    return ex, page(ex, "«왜 라이스는 텍사스와 붙나?»", "관중이 웃은 이유", body, warn="두 학교 라이벌 관계 · 전력 사실 확인 필요")

# ---------------- 5. 명연설이 된 이유 ----------------
def x_rhet():
    ex = Ex(["케네디는 먼저 <b>질문을 세 번</b> 던졌습니다",
             "그리고 <b>같은 답</b>을 세 번 되풀이했죠",
             "이유는 <b>«쉬워서»가 아니라</b>",
             "<b>«어렵기 때문에»</b> — 이 반전이 명연설을 만들었습니다"])
    qs = ""
    for i, q in enumerate(["왜 가장 높은 산을 오르나?", "왜 35년 전 대서양을 날았나?", "왜 라이스는 텍사스와 붙나?"]):
        t0 = ex.b(0, 0.1 + i * 0.8)
        qs += f'<div class="panel" {A(**{"in": t0, "dx": -40})} style="padding:18px 28px;font-size:34px"><span class="en-d" style="color:{TEAL};font-weight:700;margin-right:14px">Q</span>{q}</div>'
        ex.s(t0, "question", .8)
    body = f'''<div style="display:flex;align-items:center;gap:110px">
<div style="width:760px;display:flex;flex-direction:column;gap:16px">{qs}
<div {A(pop=ex.b(1, 0.15))} style="padding:18px 28px;font-size:34px;border-radius:18px;background:{AMBER};color:#14110a;font-weight:800"><span class="en-d" style="margin-right:14px">A</span>We choose to go to the Moon <span class="en-d" {A(count=[ex.b(1, 0.3), 1.2, 3, "× ", ""])} style="font-size:28px">× 3</span></div></div>
<div style="width:560px;text-align:center">
<div class="en-d" {A(**{"in": ex.b(2, 0.1)})} style="font-size:96px;font-weight:800;color:#6f7f78;position:relative;display:inline-block">EASY<div {A(reveal=[ex.b(2, 1.0), 0.35, "l"])} style="position:absolute;left:-12px;right:-12px;top:52%;height:8px;background:{RUST};transform:rotate(-4deg)"></div></div>
<div {A(**{"in": ex.b(2, 0.4)})} style="font-size:32px;color:{DIM};margin:6px 0 30px">쉬워서가 아니라</div>
<div class="en-d glow" {A(stamp=ex.b(3, 0.1))} style="font-size:160px;font-weight:800;color:{AMBER};line-height:.95">HARD</div>
<div class="ko-d" {A(**{"in": ex.b(3, 0.6)})} style="font-size:46px;margin-top:16px">어렵기 때문에</div></div></div>'''
    ex.s(ex.b(1, 0.15), "pop", .9); ex.s(ex.b(2, 0.1), "tick_lo", 1.0); ex.s(ex.b(2, 1.0), "wrong", .8); ex.s(ex.b(3, 0.1), "dudung", .7)
    return ex, page(ex, "이 대목이 명연설이 된 이유", "질문 셋 → 같은 답 셋 → 반전", body)

# ---------------- 6. 새턴 로켓 ----------------
def x_cars():
    ex = Ex(["새턴 C-1 로켓 한 대의 힘은",
             "가속 페달을 끝까지 밟은 <b>자동차 1만 대</b>와 맞먹습니다",
             "이 로켓을 조립할 새 건물은",
             "무려 <b>48층 높이</b> — 폭은 도시 한 블록입니다"])
    grid = "".join(f'<div {A(**{"in": ex.b(0, 0.3) + r * 0.35, "op": round(max(0.15, 1 - r * 0.17), 2)})} style="display:flex;gap:12px;justify-content:center">' + sk.car(TEAL if r else CREAM) * 12 + '</div>' for r in range(6))
    body = f'''<div style="display:flex;align-items:center;gap:140px">
<div style="width:760px;text-align:center"><div class="lbl" {A(**{"in": ex.b(0, 0.05)})}>새턴 C-1 로켓의 힘</div>
<div style="display:flex;flex-direction:column;gap:12px;margin:26px 0 18px">{grid}</div>
<div class="en-d glow" {A(**{"in": ex.b(1, 0.0), "count": [ex.b(1, 0.1), 1.3, 10000, "× ", ""]})} style="font-size:96px;font-weight:800;color:{AMBER};line-height:1">× 10,000</div>
<div {A(**{"in": ex.b(1, 2.3)})} style="font-size:28px;margin-top:10px">가속 페달을 끝까지 밟은 자동차</div></div>
<div style="width:560px;text-align:center"><div class="lbl" {A(**{"in": ex.b(2, 0.05)})}>새 로켓 조립 건물</div>
<div {A(**{"in": ex.b(2, 0.05)})} style="display:flex;align-items:flex-end;justify-content:center;gap:34px;height:330px;margin-top:26px;border-bottom:3px solid {DIM}">
<div {A(pop=ex.b(2, 0.4))} style="text-align:center"><div style="width:16px;height:16px;border-radius:50%;background:{CREAM};margin:0 auto 3px"></div><div style="width:20px;height:28px;border-radius:6px 6px 0 0;background:{CREAM}"></div></div>
<div {A(grow=[ex.b(2, 1.0), 0.5])} style="width:110px;height:96px;background:#3d5a55;display:flex;align-items:flex-end;justify-content:center;font-size:20px;padding-bottom:6px">보통 건물</div>
<div {A(grow=[ex.b(3, 0.1), 1.0])} style="width:240px;height:330px;background:repeating-linear-gradient(0deg,{AMBER} 0 12px,#c9952a 12px 14px);color:#14110a;display:flex;align-items:center;justify-content:center"><span class="en-d" {A(count=[ex.b(3, 0.1), 1.0, 48, "", ""])} style="font-size:64px;font-weight:800">48</span><span class="ko-d" style="font-size:44px">층</span></div></div>
<div {A(**{"in": ex.b(3, 1.9)})} style="font-size:26px;margin-top:16px;color:#d9ceb2">폭은 도시 한 블록 · 길이는 이 경기장 두 배</div></div></div>'''
    ex.s(ex.b(0, 0.05), "tick_lo", 1.0); ex.s(ex.b(0, 0.3), "rise", .7)
    ex.s(ex.b(1, 0.1), "count", .9); ex.s(ex.b(1, 2.3), "lock", 1.0)
    ex.s(ex.b(2, 0.4), "pop", .6); ex.s(ex.b(2, 1.0), "step", 1.0)
    ex.s(ex.b(3, 0.1), "rise", 1.0); ex.s(ex.b(3, 1.7), "ttaeng", .45)
    return ex, page(ex, "새턴 로켓, 얼마나 크고 셀까", "케네디가 쓴 두 가지 비교", body)

# ---------------- 7. 마리너호 정확도 ----------------
def x_field():
    ex = Ex(["금성으로 날아간 <b>마리너호</b>의 정확도를 케네디는 이렇게 비유했습니다",
             "플로리다 <b>케이프커내버럴</b>에서 미사일을 쏴서",
             "휴스턴 이 경기장의 <b>40야드 선 사이</b>에 떨어뜨리는 것"])
    W, Hh, EZ = 780, 460, 50
    blk = (W - 2 * EZ) / 10
    lines = "".join(f'<div style="position:absolute;top:0;bottom:0;left:{EZ + i * blk - 1.5:.0f}px;width:3px;background:rgba(241,228,195,.75)"></div>' for i in range(11))
    nums = "".join(f'<div class="en-d" style="position:absolute;top:22px;left:{EZ + i * blk - 30:.0f}px;width:60px;text-align:center;font-size:24px;font-weight:700">{n}</div>'
                   for i, n in enumerate([10, 20, 30, 40, 50, 40, 30, 20, 10], 1))
    t_cape, t_arc, t_hou, t_band, t_tgt = ex.b(1, 0.1), ex.b(1, 0.6), ex.b(2, 0.1), ex.b(2, 0.9), ex.b(2, 1.8)
    body = f'''<div style="display:flex;gap:60px;align-items:center">
<div class="panel" {A(**{"in": ex.b(0, 0.2)})} style="width:{W}px;height:{Hh}px;position:relative;overflow:hidden">
<svg width="{W}" height="{Hh}" style="position:absolute;inset:0"><path {A(**{"in": t_arc})} d="M610 300 Q 400 40 170 270" stroke="{AMBER}" stroke-width="5" fill="none" stroke-dasharray="14 12"/>
<circle {A(pop=t_cape)} cx="610" cy="300" r="12" fill="{RUST}"/><circle {A(pop=t_hou)} cx="170" cy="270" r="12" fill="{AMBER}"/></svg>
<div {A(**{"in": t_cape})} style="position:absolute;left:500px;top:326px;width:220px;text-align:center;font-size:26px">케이프커내버럴<div style="font-size:20px;color:{DIM}">플로리다 · 발사</div></div>
<div {A(**{"in": t_hou})} style="position:absolute;left:60px;top:296px;width:220px;text-align:center;font-size:26px">휴스턴<div style="font-size:20px;color:{DIM}">라이스 경기장</div></div>
<div style="position:absolute;left:0;right:0;bottom:16px;text-align:center;font-size:19px;color:{DIM}">[지도 자리 — 퍼블릭 도메인 지도로 교체]</div></div>
<div {A(**{"in": t_hou})} style="width:{W}px;height:{Hh}px;position:relative;overflow:hidden;border-radius:18px;background:#3c6337;border:1.5px solid rgba(241,228,195,.25)">
<div style="position:absolute;top:0;bottom:0;left:0;width:{EZ}px;background:#2f4f2b"></div><div style="position:absolute;top:0;bottom:0;right:0;width:{EZ}px;background:#2f4f2b"></div>
<div {A(reveal=[t_band, 0.6, "c"])} style="position:absolute;top:0;bottom:0;left:{EZ + 4 * blk:.0f}px;width:{2 * blk:.0f}px;background:rgba(232,178,58,.35);box-shadow:inset 0 0 0 4px {AMBER}"></div>
{lines}{nums}
<svg {A(stamp=t_tgt)} width="110" height="110" style="position:absolute;left:{W / 2 - 55:.0f}px;top:{Hh / 2 - 30:.0f}px"><circle cx="55" cy="55" r="48" fill="none" stroke="{CREAM}" stroke-width="5"/><circle cx="55" cy="55" r="28" fill="none" stroke="{RUST}" stroke-width="5"/><circle cx="55" cy="55" r="9" fill="{AMBER}"/></svg>
<div {A(**{"in": t_tgt + 0.4})} style="position:absolute;left:0;right:0;bottom:18px;text-align:center"><span style="font-size:24px;background:rgba(10,20,18,.85);padding:6px 16px;border-radius:8px">40야드 선 사이 = 폭 20야드</span></div></div></div>'''
    ex.s(ex.b(0, 0.2), "chapter", .8); ex.s(t_cape, "tick", 1.0); ex.s(t_arc, "whoosh", .55); ex.s(t_hou, "tick", 1.0)
    ex.s(t_band, "highlight", 1.0); ex.s(t_tgt, "ttaeng", .5)
    return ex, page(ex, "금성 탐사선의 정확도", "플로리다에서 쏴서 휴스턴 경기장 한가운데로", body)

# ---------------- 8. 예산 ----------------
def x_money():
    ex = Ex(["1962년 미국의 우주 예산은 한 해 <b>54억 달러</b>",
             "엄청난 돈이지만, 케네디는 <b>«담배와 시가에 쓰는 돈보다 적다»</b>고 했죠",
             "국민 한 사람당 <b>일주일에 40센트</b>,",
             "곧 <b>50센트 넘게</b> 늘어날 거라고 했습니다"])
    t_beam, t_tilt, t40, t50 = ex.b(0, 0.1), ex.b(1, 0.4), ex.b(2, 0.1), ex.b(3, 0.2)
    body = f'''<div style="display:flex;align-items:center;gap:150px">
<div style="width:820px;position:relative;height:460px">
<svg width="820" height="460" style="position:absolute;inset:0">
<g {A(**{"in": t_beam})}><rect x="404" y="70" width="12" height="340" fill="{DIM}"/><rect x="330" y="404" width="160" height="14" rx="4" fill="{DIM}"/></g>
<g {A(**{"in": t_beam, "tilt": [t_tilt, 1.0, 5, 410, 80]})}><rect x="90" y="74" width="640" height="10" rx="5" fill="{CREAM}"/>
<line x1="170" y1="84" x2="170" y2="190" stroke="{DIM}" stroke-width="2"/><line x1="650" y1="84" x2="650" y2="190" stroke="{DIM}" stroke-width="2"/></g>
<circle cx="410" cy="78" r="12" fill="{AMBER}"/></svg>
<div {A(**{"in": ex.b(0, 0.4), "dy2": [t_tilt, 1.0, -40]})} style="position:absolute;left:20px;top:150px;width:300px;text-align:center">{sk.rocket(CREAM, 120)}
<div style="font-size:30px;margin-top:6px">우주 예산</div><div class="en-d glow" style="font-size:52px;font-weight:800;color:{AMBER}">$5.4B<span style="font-size:28px"> /년</span></div><div style="font-size:24px;color:{DIM}">54억 달러</div></div>
<div {A(**{"in": ex.b(1, 0.0), "dy2": [t_tilt, 1.0, 30]})} style="position:absolute;left:500px;top:220px;width:300px;text-align:center">{sk.cig(40)}
<div style="font-size:30px;margin-top:16px">담배 · 시가 값</div><div class="ko-d" style="font-size:44px">조금 더 많음</div></div></div>
<div style="width:500px;text-align:center"><div class="lbl" {A(**{"in": t40 - 0.1})}>국민 1인당 · 일주일</div>
<div style="display:flex;align-items:center;justify-content:center;gap:28px;margin-top:40px">
<div class="en-d" {A(pop=t40)} style="width:170px;height:170px;border-radius:50%;background:#b9b3a2;color:#14110a;border:6px double #6f6a5d;display:flex;align-items:center;justify-content:center;font-size:58px;font-weight:800">40¢</div>
<div class="en-d" {A(**{"in": t50 - 0.2, "dx": -30})} style="font-size:64px;color:{AMBER}">→</div>
<div class="en-d" {A(pop=t50)} style="width:210px;height:210px;border-radius:50%;background:{AMBER};color:#14110a;border:6px double #9b7420;display:flex;align-items:center;justify-content:center;font-size:62px;font-weight:800">50¢+</div></div></div></div>'''
    ex.s(t_beam, "step", 1.0); ex.s(ex.b(0, 0.4), "pop", .6); ex.s(ex.b(1, 0.0), "pop", .5); ex.s(t_tilt, "shift", 1.0)
    ex.s(t40, ("cell", {"i": 2}), 1.0); ex.s(t50, "ding", .5)
    return ex, page(ex, "달 탐사, 얼마나 들었나", "1962년 케네디가 말한 숫자", body)

# ---------------- 9. 한 문장 체크리스트 ----------------
def x_check():
    ex = Ex(["케네디는 달 로켓이 해내야 할 일을 <b>한 문장</b>으로 쌓아 올렸습니다",
             "24만 마일 너머로, 이 경기장만 한 로켓을",
             "아직 발명되지 않은 합금으로, 시계보다 정밀하게",
             "시속 2만 5천 마일로 돌아오며 태양 절반의 열을 견디고",
             "가 본 적 없는 곳에서 <b>무사히 돌아오기</b>까지",
             "그러니 — <b>담대해야 한다</b>"])
    items = ["24만 마일 떨어진 달까지", "300피트 넘는 로켓 = 이 경기장 길이", "아직 발명되지 않은 합금", "최고급 시계보다 정밀하게",
             "시속 2만 5천 마일로 대기권 재진입", "태양 온도의 절반쯤 되는 열", "가 본 적 없는 천체에서 안전하게 귀환"]
    when = [ex.b(1, 0.1), ex.b(1, 1.6), ex.b(2, 0.1), ex.b(2, 1.9), ex.b(3, 0.1), ex.b(3, 2.2), ex.b(4, 0.1)]
    rows = ""
    for i, t in enumerate(items):
        rows += f'''<div {A(**{"in": when[i], "dx": -30})} style="display:flex;align-items:center;gap:20px;font-size:32px;padding:10px 6px;border-bottom:1px solid rgba(241,228,195,.14)">
<span class="en-d" {A(pop=when[i] + 0.25)} style="width:44px;height:44px;flex:none;border-radius:8px;border:2px solid {AMBER};color:{AMBER};display:flex;align-items:center;justify-content:center;font-size:28px;font-weight:800">✓</span>{t}</div>'''
        ex.s(when[i] + 0.25, "check", 1.0)
    body = f'''<div style="display:flex;align-items:center;gap:110px">
<div style="width:860px">{rows}</div>
<div {A(stamp=ex.b(5, 0.15), rot=-6)} style="width:500px;height:300px;border:8px double {AMBER};border-radius:22px;display:flex;flex-direction:column;align-items:center;justify-content:center;color:{AMBER}" class="glow">
<div class="en-d" style="font-size:38px;font-weight:600;letter-spacing:6px">THEN</div><div class="en-d" style="font-size:76px;font-weight:800;line-height:1.05;text-align:center">WE MUST<br>BE BOLD</div></div></div>'''
    ex.s(ex.b(5, 0.15), "dudung", .7)
    return ex, page(ex, "한 문장으로 설명한 달 로켓", "케네디가 쌓아 올린 조건들", body)

# ---------------- 10. 그 뒤 ----------------
def x_outro():
    ex = Ex(["그리고 약속한 <b>«10년»</b> 안에",
             "<b>1969년 7월 20일</b>, 아폴로 11호가 달에 내렸습니다",
             "케네디는 그 장면을 보지 못했지만, <b>약속은 지켜졌습니다</b>"], tail=1.5)
    cells = ""
    for i, c in enumerate("1969.7.20"):
        flap = A(flap=[ex.b(1, 0.05) + i * 0.12, c]) if c.isdigit() else ""
        cells += (f'<div class="en-d" {flap} style="width:{40 if c == "." else 112}px;height:150px;{"" if c == "." else "background:linear-gradient(#26302d 0 49%,#0e1312 49% 51%,#1d2624 51%);border-radius:10px;box-shadow:0 6px 0 #070909;"}'
                  f'display:flex;align-items:center;justify-content:center;font-size:110px;font-weight:700;color:{AMBER}">{c}</div>')
    body = f'''<div style="text-align:center">
<div {A(**{"in": ex.b(0, 0.1)})} style="font-size:36px;color:{DIM}">약속한 «이 10년이 가기 전»</div>
<div {A(**{"in": ex.b(0, 0.3)})} style="display:flex;gap:12px;justify-content:center;margin:34px 0">{cells}</div>
<div class="ko-d" {A(**{"in": ex.b(1, 1.3)})} style="font-size:60px">아폴로 11호, 달 착륙</div>
<div class="en-d" {A(**{"in": ex.b(2, 0.3)})} style="font-size:22px;color:{DIM};margin-top:44px;letter-spacing:1px">FOOTAGE: NASA / JOHN F. KENNEDY PRESIDENTIAL LIBRARY (USG-15-29-2) · PUBLIC DOMAIN · VIA WIKIMEDIA COMMONS</div></div>'''
    ex.s(ex.b(0, 0.3), "count", .7)
    for i, c in enumerate("1969.7.20"):
        if c.isdigit(): ex.s(ex.b(1, 0.05) + i * 0.12, "lock", .8)
    ex.s(ex.b(1, 1.3), "ding", .55); ex.s(ex.b(2, 0.3), "close", .8)
    return ex, page(ex, "", "", body, warn="날짜 · 사실 확인 필요(fact-sheet)", stage_style="top:120px;bottom:230px")

BUILD = {"E_INTRO": x_intro, "E_CONTEXT": x_context, "E_RULER": x_ruler, "E_RICE": x_rice, "E_RHET": x_rhet,
         "E_CARS": x_cars, "E_FIELD": x_field, "E_MONEY": x_money, "E_CHECK": x_check, "E_OUTRO": x_outro}
ORDER, SPLITS = v1.ORDER, v1.SPLITS

def run(cmd): subprocess.run(cmd, check=True)

def main():
    EX = {k: f() for k, f in BUILD.items()}
    tl, t, proxy = [], 0.0, 0.0
    for key in ORDER:
        if key.startswith("C"):
            c = v1.CLIPS[key]; a, b = c["src"]; d = b - a
            cues = v1.align(c)
            tl.append(dict(kind="speech", key=key, t0=round(t, 3), t1=round(t + d, 3), src=[a, b], proxy=round(proxy, 3), zoom=c.get("zoom"),
                           cues=[dict(s=round(x["s"], 2), e=round(x["e"], 2), en=x["en"], ko=x["ko"], q=x.get("quiet", False)) for x in cues]))
            t += d; proxy += d
        else:
            ex, _ = EX[key]
            tl.append(dict(kind="explain", key=key, t0=round(t, 3), t1=round(t + ex.dur, 3), caps=ex.capt))
            t += ex.dur
    DUR = round(t, 3)
    scenes, n = [], 1
    for seg in tl:
        scenes.append(dict(no=n, t=seg["t0"])); n += 1
        if seg["kind"] == "speech":
            for sp in SPLITS[seg["key"]]:
                scenes.append(dict(no=n, t=round(seg["t0"] + sp - seg["src"][0], 2))); n += 1
    # 소리: 연설 + 설명 화면 배경음악 + 효과음 + 전환 지직
    SR = SFX.SR
    full = SCR / "rice_full48.wav"
    if not full.exists():
        run(["ffmpeg", "-v", "error", "-y", "-i", str(v1.SRC), "-ac", "2", "-ar", str(SR), str(full)])
    with wave.open(str(full)) as w:
        src = np.frombuffer(w.readframes(w.getnframes()), np.int16).reshape(-1, 2).astype(np.float32) / 32768
    out = np.zeros((int(DUR * SR) + SR, 2), np.float32)
    fade = int(0.04 * SR)
    for s in tl:
        if s["kind"] != "speech": continue
        a, b = (int(x * SR) for x in s["src"]); seg = src[a:b].copy()
        ramp = np.linspace(0, 1, fade)[:, None]; seg[:fade] *= ramp; seg[-fade:] *= ramp[::-1]
        o = int(s["t0"] * SR); out[o:o + len(seg)] += seg
    # 배경음악(설명 화면 동안만, 0.4초 페이드)
    bpm = 100; bars = int(DUR / (240 / bpm)) + 2   # v3: 처음부터 비트 있는 drop 구간
    bed, *_ = MUS.make(bpm, bars, f"1-{bars}:drop", key="D", major=True, seed=5)
    bed = np.asarray(bed, np.float32)
    if bed.ndim == 1: bed = np.stack([bed, bed], 1)
    bed = bed[:len(out)] / (np.sqrt((bed ** 2).mean()) + 1e-9) * 0.04
    gate = np.zeros(len(out), np.float32); fl = int(0.4 * SR)
    for s in tl:
        if s["kind"] == "explain":
            a, b = int(s["t0"] * SR), int(s["t1"] * SR); gate[a:b] = 1
            gate[a:a + fl] = np.linspace(0, 1, fl); gate[b - fl:b] = np.linspace(1, 0, fl)
    out[:len(bed)] += bed * gate[:len(bed), None]
    # 효과음
    events = []
    for s in tl:
        if s["kind"] == "explain":
            events += [(s["t0"] + tt, nm, g) for tt, nm, g in EX[s["key"]][0].sfx]
    SFX.mix(out, events)
    rng = np.random.default_rng(7)
    for seg in tl[1:]:
        c = int(seg["t0"] * SR); L = int(0.4 * SR)
        nz = rng.standard_normal((L, 2)).astype(np.float32); nz = np.cumsum(nz, axis=0) * 0.02 + nz * 0.6
        env = np.sin(np.linspace(0, np.pi, L))[:, None] ** 0.6
        out[c - L // 2:c - L // 2 + L] += nz * env * 0.07
    peak = float(np.abs(out).max()); clipped = int((np.abs(out) > 1).sum())
    out = np.clip(out, -1, 1)
    tmp = SCR / "preview_audio.wav"; SFX.write_wav(tmp, out)
    run(["ffmpeg", "-v", "error", "-y", "-i", str(tmp), "-c:a", "aac", "-b:a", "160k", str(P / "preview_audio.m4a")])
    # html
    tpl = (P / "storyboard_src" / "preview_template.html").read_text(encoding="utf-8")
    expl_html = "".join(f'<section class="ex-scene" id="{k}">{v[1]}</section>' for k, v in EX.items())
    pagehtml = (tpl.replace("/*CSS*/", sk.CSS).replace("<!--FONT-->", sk.FONT).replace("<!--EXPLAIN-->", expl_html)
                .replace("/*DATA*/", "window.TL=" + json.dumps(tl, ensure_ascii=False) + ";window.DURATION=" + str(DUR) + ";window.SCENES=" + json.dumps(scenes) + ";"))
    (P / "index.html").write_text(pagehtml, encoding="utf-8")
    (P / "sfx.json").write_text(json.dumps([dict(t=round(a, 2), name=(b if isinstance(b, str) else b[0]), gain=c) for a, b, c in sorted(events, key=lambda e: e[0])], ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"index.html · total {DUR:.1f}s · explain caps {sum(len(EX[k][0].capt) for k in EX)} · sfx {len(events)} · peak {peak:.2f} · clipped {clipped}")
    for s in tl:
        if s["kind"] == "explain": print(f"  {s['key']:10s} {s['t0']:7.1f}  {s['t1'] - s['t0']:5.1f}s  caps {len(s['caps'])}")

if __name__ == "__main__":
    main()
