"""스토리보드용 장면 시안 그림(1920x1080 PNG)과 scenes.json 을 만든다. (v2 — 1960년대 TV 방송 디자인)
연설 장면 = 원본 프레임 + 하단 영어/한글 이중 자막
설명 화면 = 옛 브라운관(CRT) 느낌 화면 + 모션그래픽 시안 + 하단 한글 설명 자막
실행: python -I make_sketches.py
글꼴(인터넷에서 받음, 모두 SIL OFL): Pretendard(자막) · Black Han Sans(한글 제목) · Jost(영문 · 숫자)
"""
import json, subprocess, html, base64
from pathlib import Path
from playwright.sync_api import sync_playwright

P = Path(__file__).resolve().parents[1]          # projects/rice-speech
ROOT = P.parents[1]
SRC = ROOT / "raw" / "President_Kennedys_Speech_at_Rice_University.ogv"
IMG = P / "storyboard_img"
IMG.mkdir(exist_ok=True)

# ---------- 색 · 글꼴 ----------
CREAM, AMBER, TEAL, RUST, DIM = "#f1e4c3", "#e8b23a", "#5fb3a6", "#d0643a", "#8fa39a"
FONT = ('<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/static/pretendard.min.css">'
        '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Black+Han+Sans&family=Jost:wght@400;500;600;700;800&display=block">')
GRAIN = ("data:image/svg+xml;utf8," + "<svg xmlns='http://www.w3.org/2000/svg' width='300' height='300'><filter id='n'>"
         "<feTurbulence type='fractalNoise' baseFrequency='.9' numOctaves='2' stitchTiles='stitch'/></filter>"
         "<rect width='100%' height='100%' filter='url(%23n)' opacity='1'/></svg>")
CSS = f"""
*{{box-sizing:border-box;margin:0;padding:0}}
body{{width:1920px;height:1080px;overflow:hidden;font-family:Pretendard,sans-serif;color:{CREAM};background:#0a0c0b;position:relative}}
.en-d{{font-family:Jost,sans-serif}} .ko-d{{font-family:'Black Han Sans',sans-serif;font-weight:400}}
/* 하단 자막(연설 · 설명 공통 위치) */
.sub{{position:absolute;left:0;right:0;bottom:0;padding:80px 160px 56px;text-align:center;z-index:20;
  background:linear-gradient(to top,rgba(0,0,0,.9) 0%,rgba(0,0,0,.7) 55%,rgba(0,0,0,0) 100%)}}
.sub .en{{font-size:34px;font-weight:500;color:#e4dcc8;line-height:1.3;margin-bottom:10px}}
.sub .ko{{font-size:50px;font-weight:800;line-height:1.3;color:#fff;text-shadow:0 2px 6px rgba(0,0,0,.6)}}
.sub .ko b{{color:{AMBER}}}
/* 연설 화면 표시 */
.chip{{position:absolute;top:36px;left:40px;font-family:Jost;font-size:22px;font-weight:600;letter-spacing:2px;padding:8px 16px 8px 14px;border-radius:6px;
  background:rgba(10,12,11,.7);border:1px solid rgba(241,228,195,.3);color:{CREAM}}}
.chip i{{display:inline-block;width:10px;height:10px;border-radius:50%;background:{RUST};margin-right:10px;vertical-align:2px}}
.tc{{position:absolute;top:36px;right:40px;font-family:Jost;font-size:20px;color:{DIM};padding:8px 14px;border-radius:6px;background:rgba(10,12,11,.7)}}
/* 브라운관 화면 */
.crt{{position:absolute;inset:26px;border-radius:46px;overflow:hidden;
  background:radial-gradient(ellipse at 50% 42%,#21403c 0%,#142826 50%,#0b1716 100%);
  box-shadow:inset 0 0 140px rgba(0,0,0,.9),inset 0 0 0 2px rgba(241,228,195,.06)}}
.fx{{position:absolute;inset:26px;border-radius:46px;pointer-events:none;z-index:10;
  background:repeating-linear-gradient(0deg,rgba(0,0,0,.22) 0 2px,transparent 2px 4px),
             radial-gradient(ellipse at center,transparent 55%,rgba(0,0,0,.55) 100%)}}
.grain{{position:absolute;inset:26px;border-radius:46px;pointer-events:none;z-index:11;opacity:.09;mix-blend-mode:screen;background:url("{GRAIN}")}}
.hd{{position:absolute;top:86px;left:0;right:0;text-align:center;z-index:5}}
.pill{{display:inline-block;font-family:Jost;font-size:20px;font-weight:600;letter-spacing:4px;color:{AMBER};border:2px solid {AMBER};border-radius:40px;padding:5px 22px 5px 26px}}
.h1{{font-family:'Black Han Sans';font-size:66px;line-height:1.15;margin-top:18px;color:{CREAM};text-shadow:0 0 18px rgba(241,228,195,.18)}}
.h2{{font-size:28px;color:{DIM};margin-top:10px}}
.bug{{position:absolute;top:70px;right:96px;z-index:5;font-family:Jost;font-size:20px;font-weight:600;letter-spacing:3px;color:{DIM}}}
.bug b{{color:{AMBER}}}
.warn{{position:absolute;top:70px;left:96px;z-index:5;font-size:19px;color:#ff9b8a;border:1px dashed #ff9b8a;padding:5px 12px;border-radius:6px;background:rgba(0,0,0,.35)}}
.stage{{position:absolute;left:140px;right:140px;top:330px;bottom:210px;display:flex;align-items:center;justify-content:center;z-index:4}}
.panel{{background:rgba(241,228,195,.05);border:1.5px solid rgba(241,228,195,.18);border-radius:18px}}
.lbl{{font-size:26px;color:{DIM};letter-spacing:1px}}
.glow{{text-shadow:0 0 22px rgba(232,178,58,.45)}}
"""

def frame(t):
    out = IMG / f"frame_{t:.0f}.jpg"
    if not out.exists():
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(t), "-i", str(SRC), "-frames:v", "1", "-q:v", "3", str(out)], check=True)
    return "data:image/jpeg;base64," + base64.b64encode(out.read_bytes()).decode()

def mmss(t):
    return f"{int(t//60)}:{int(t%60):02d}"

# ---------- 아이콘(단색 선 그림) ----------
def car(c=CREAM, w=44):
    return (f'<svg width="{w}" height="{w//2}" viewBox="0 0 44 22"><path d="M3 15 L6 9 Q8 5 13 5 L27 5 Q31 5 33 8 L38 11 Q41 12 41 15 L41 17 L3 17Z" fill="{c}"/>'
            f'<circle cx="12" cy="17" r="3.4" fill="#142826" stroke="{c}" stroke-width="2"/><circle cx="32" cy="17" r="3.4" fill="#142826" stroke="{c}" stroke-width="2"/></svg>')

def rocket(c=CREAM, h=110):
    return (f'<svg height="{h}" viewBox="0 0 40 100"><path d="M20 2 Q32 18 32 46 L32 78 L8 78 L8 46 Q8 18 20 2Z" fill="{c}"/>'
            f'<path d="M8 60 L0 82 L8 78Z M32 60 L40 82 L32 78Z" fill="{RUST}"/><circle cx="20" cy="36" r="6" fill="#142826"/>'
            f'<path d="M13 80 L20 98 L27 80Z" fill="{AMBER}"/></svg>')

def cig(h=36):
    return (f'<svg height="{h}" viewBox="0 0 120 24"><rect x="0" y="6" width="84" height="12" rx="2" fill="{CREAM}"/>'
            f'<rect x="84" y="6" width="26" height="12" rx="2" fill="{AMBER}"/><rect x="110" y="6" width="8" height="12" rx="2" fill="{RUST}"/></svg>')

# ---------- 설명 화면 틀 ----------
def explain_html(s):
    warn = f'<div class="warn">⚠ {s["warn"]}</div>' if s.get("warn") else ""
    hd = "" if not s.get("head") else f'''<div class="hd"><span class="pill">{s.get('pill','EXPLAINER · 한눈에 보기')}</span>
<div class="h1">{s['head']}</div><div class="h2">{s.get('subhead','')}</div></div>'''
    bg = ""
    if s.get("bg_frame"):
        bg = f'<div style="position:absolute;inset:26px;border-radius:46px;background:url(\'{frame(s["bg_frame"])}\') center/cover;filter:sepia(.35) brightness(.3) contrast(1.1)"></div>'
    crt = '<div class="crt"></div>' if not bg else ""
    stage_style = s.get("stage_style", "")
    return f"""{crt}{bg}{warn}<div class="bug">● <b>1962</b> · RICE STADIUM</div>{hd}
<div class="stage" style="{stage_style}">{s['body']}</div>
<div class="fx"></div><div class="grain"></div>
<div class="sub"><div class="ko">{s['ko_html']}</div></div>"""

def speech_html(s):
    f = frame(s["rep"])
    return f"""<div style="position:absolute;inset:-40px;background:url('{f}') center/cover;filter:blur(28px) brightness(.42) sepia(.2)"></div>
<img src="{f}" style="position:absolute;left:240px;top:0;width:1440px;height:1080px;object-fit:cover">
<div class="chip"><i></i>JFK · RICE UNIVERSITY · 1962.9.12</div>
<div class="tc">원본 {mmss(s['src'][0])}–{mmss(s['src'][1])}</div>
<div class="sub"><div class="en">{html.escape(s['en'])}</div><div class="ko">{s['ko_html']}</div></div>"""

# ---------- 설명 화면 본문 (모두 가운데 정렬) ----------
E_INTRO = f"""<div style="text-align:center">
<div class="en-d" style="font-size:26px;letter-spacing:8px;color:{DIM}">JOHN F. KENNEDY · RICE UNIVERSITY · SEPT. 12, 1962</div>
<div style="width:520px;height:2px;background:{AMBER};margin:30px auto"></div>
<div class="en-d glow" style="font-size:112px;font-weight:800;line-height:1.02;letter-spacing:-1px">We choose to go<br>to the Moon</div>
<div style="width:520px;height:2px;background:{AMBER};margin:34px auto 26px"></div>
<div class="ko-d glow" style="font-size:64px;color:{AMBER}">우리는 달에 가기로 했다</div></div>"""

def timeline(items):
    cells = "".join(f'''<div style="flex:1;text-align:center">
<div class="en-d" style="height:56px;line-height:56px;font-size:44px;font-weight:700;color:{AMBER if hi else CREAM}">{yr}</div>
<div style="width:26px;height:26px;margin:18px auto 24px;border-radius:50%;background:{AMBER if hi else '#142826'};border:4px solid {AMBER if hi else TEAL};{'box-shadow:0 0 0 10px rgba(232,178,58,.2)' if hi else ''}"></div>
<div style="font-size:28px;line-height:1.4;color:{CREAM if hi else '#d9ceb2'}">{txt}</div></div>''' for yr, txt, hi in items)
    return f'''<div style="position:relative;width:100%"><div style="position:absolute;left:10%;right:10%;top:85px;height:4px;background:{TEAL};opacity:.6"></div>
<div style="display:flex;position:relative">{cells}</div></div>'''

E_CONTEXT = timeline([("1957", "소련<br>스푸트니크 1호", False), ("1961.4", "소련 가가린<br>첫 유인 우주비행", False),
                      ("1961.5", "케네디, 의회에<br>«10년 안에 달»", False), ("1962.9", "라이스대 연설<br>(이 영상)", True), ("1969.7", "아폴로 11호<br>달 착륙", False)])

def ruler():
    W = 1600
    ticks = "".join(f'<div class="en-d" style="position:absolute;left:{y/50*W-30}px;width:60px;top:58px;text-align:center;font-size:22px;color:{DIM}">{y}</div>'
                    f'<div style="position:absolute;left:{y/50*W-1}px;top:30px;width:2px;height:22px;background:{DIM}"></div>' for y in range(0, 51, 10))
    ev = "".join(f'<div style="position:absolute;left:{y/50*W-70}px;width:140px;top:-74px;text-align:center;font-size:24px;line-height:1.25">{t}</div>'
                 f'<div style="position:absolute;left:{y/50*W-1}px;top:-14px;width:2px;height:44px;background:{TEAL}"></div>'
                 f'<div style="position:absolute;left:{y/50*W-7}px;top:29px;width:14px;height:14px;border-radius:50%;background:{TEAL}"></div>' for y, t in [(40, "40년째<br>가죽옷"), (45, "10년 전<br>동굴 밖")])
    ev += f'<div style="position:absolute;left:0;width:{40/50*W}px;top:-44px;text-align:center;font-size:24px;color:{DIM}">처음 40년 — 거의 알 수 없음</div>'
    ev += f'<div style="position:absolute;left:0;width:{40/50*W - 20}px;top:-12px;height:2px;border-top:2px dashed rgba(143,163,154,.5)"></div>'
    zoom = [("5년 전", "글자 · 바퀴"), ("2년 전", "기독교"), ("올해", "인쇄기"), ("두 달 전", "증기기관"),
            ("지난달", "전기 · 전화<br>자동차 · 비행기"), ("지난주", "페니실린<br>TV · 원자력"), ("오늘 밤", "금성<br>«별에 닿다»")]
    cards = "".join(f'''<div style="flex:1;height:178px;border-radius:14px;padding:18px 10px;text-align:center;
background:{AMBER if i == 6 else 'rgba(241,228,195,.05)'};border:1.5px solid {AMBER if i == 6 else 'rgba(241,228,195,.18)'};color:{'#14110a' if i == 6 else CREAM}">
<div class="ko-d" style="font-size:32px">{a}</div><div style="font-size:24px;line-height:1.35;margin-top:12px">{b}</div></div>''' for i, (a, b) in enumerate(zoom))
    return f'''<div style="width:{W}px">
<div style="position:relative;height:96px;margin-top:70px">
<div style="position:absolute;left:0;right:0;top:30px;height:12px;border-radius:6px;background:linear-gradient(90deg,#2b4a46,{TEAL})"></div>
{ticks}{ev}
<div style="position:absolute;left:{45/50*W}px;right:-10px;top:18px;height:36px;border:3px solid {AMBER};border-radius:8px"></div>
<div style="position:absolute;right:-10px;top:96px;font-size:24px;font-weight:700;color:{AMBER}">마지막 5년 확대 ▼</div></div>
<div style="display:flex;gap:16px;margin-top:56px">{cards}</div></div>'''

def badge(name, sub, col):
    return f'''<div style="width:400px;height:380px;border-radius:26px;background:{col};border:4px solid {CREAM};box-shadow:inset 0 0 0 10px rgba(0,0,0,.18);
display:flex;flex-direction:column;align-items:center;justify-content:center;gap:14px">
<div class="en-d" style="font-size:96px;font-weight:800;letter-spacing:2px;line-height:1">{name}</div>
<div style="width:120px;height:2px;background:{CREAM};opacity:.6"></div><div style="font-size:30px">{sub}</div></div>'''

E_RICE = f'''<div style="display:flex;align-items:center;gap:90px">{badge("RICE", "라이스대 · 연설 장소", "#2d4f7c")}
<div class="en-d glow" style="font-size:120px;font-weight:800;color:{AMBER}">VS</div>{badge("TEXAS", "텍사스대 · 풋볼 강호", "#a4532b")}</div>'''

E_RHETORIC = f'''<div style="display:flex;align-items:center;gap:110px">
<div style="width:760px;display:flex;flex-direction:column;gap:16px">
{''.join(f'<div class="panel" style="padding:18px 28px;font-size:34px"><span class="en-d" style="color:{TEAL};font-weight:700;margin-right:14px">Q</span>{q}</div>' for q in ["왜 가장 높은 산을 오르나?", "왜 35년 전 대서양을 날았나?", "왜 라이스는 텍사스와 붙나?"])}
<div style="padding:18px 28px;font-size:34px;border-radius:18px;background:{AMBER};color:#14110a;font-weight:800"><span class="en-d" style="margin-right:14px">A</span>We choose to go to the Moon <span class="en-d" style="font-size:28px">× 3</span></div></div>
<div style="width:560px;text-align:center">
<div class="en-d" style="font-size:96px;font-weight:800;color:#6f7f78;position:relative;display:inline-block">EASY<div style="position:absolute;left:-12px;right:-12px;top:52%;height:8px;background:{RUST};transform:rotate(-4deg)"></div></div>
<div style="font-size:32px;color:{DIM};margin:6px 0 30px">쉬워서가 아니라</div>
<div class="en-d glow" style="font-size:160px;font-weight:800;color:{AMBER};line-height:.95">HARD</div>
<div class="ko-d" style="font-size:46px;margin-top:16px">어렵기 때문에</div></div></div>'''

def cars():
    grid = "".join(f'<div style="opacity:{max(0.15, 1 - r * 0.17):.2f};display:flex;gap:12px;justify-content:center">' + car(TEAL if r else CREAM) * 12 + '</div>' for r in range(6))
    return f'''<div style="display:flex;align-items:center;gap:140px">
<div style="width:760px;text-align:center"><div class="lbl">새턴 C-1 로켓의 힘</div>
<div style="display:flex;flex-direction:column;gap:12px;margin:26px 0 18px">{grid}</div>
<div class="en-d glow" style="font-size:96px;font-weight:800;color:{AMBER};line-height:1">× 10,000</div>
<div style="font-size:28px;margin-top:10px">가속 페달을 끝까지 밟은 자동차</div></div>
<div style="width:560px;text-align:center"><div class="lbl">새 로켓 조립 건물</div>
<div style="display:flex;align-items:flex-end;justify-content:center;gap:34px;height:330px;margin-top:26px;border-bottom:3px solid {DIM}">
<div style="text-align:center"><div style="width:16px;height:16px;border-radius:50%;background:{CREAM};margin:0 auto 3px"></div><div style="width:20px;height:28px;border-radius:6px 6px 0 0;background:{CREAM}"></div></div>
<div style="width:110px;height:96px;background:#3d5a55;display:flex;align-items:flex-end;justify-content:center;font-size:20px;padding-bottom:6px">보통 건물</div>
<div style="width:240px;height:330px;background:repeating-linear-gradient(0deg,{AMBER} 0 12px,#c9952a 12px 14px);color:#14110a;display:flex;align-items:center;justify-content:center"><span class="en-d" style="font-size:64px;font-weight:800">48</span><span class="ko-d" style="font-size:44px">층</span></div></div>
<div style="font-size:26px;margin-top:16px;color:#d9ceb2">폭은 도시 한 블록 · 길이는 이 경기장 두 배</div></div></div>'''

def field():
    W, H, EZ = 780, 460, 50
    blk = (W - 2 * EZ) / 10
    lines = "".join(f'<div style="position:absolute;top:0;bottom:0;left:{EZ + i * blk - 1.5:.0f}px;width:3px;background:rgba(241,228,195,.75)"></div>' for i in range(11))
    nums = "".join(f'<div class="en-d" style="position:absolute;top:22px;left:{EZ + i * blk - 30:.0f}px;width:60px;text-align:center;font-size:24px;font-weight:700">{n}</div>'
                   for i, n in enumerate([10, 20, 30, 40, 50, 40, 30, 20, 10], 1))
    return f'''<div style="display:flex;gap:60px;align-items:center">
<div class="panel" style="width:{W}px;height:{H}px;position:relative;overflow:hidden">
<svg width="{W}" height="{H}" style="position:absolute;inset:0"><path d="M610 300 Q 400 40 170 270" stroke="{AMBER}" stroke-width="5" fill="none" stroke-dasharray="14 12"/>
<circle cx="610" cy="300" r="12" fill="{RUST}"/><circle cx="170" cy="270" r="12" fill="{AMBER}"/></svg>
<div style="position:absolute;left:500px;top:326px;width:220px;text-align:center;font-size:26px">케이프커내버럴<div style="font-size:20px;color:{DIM}">플로리다 · 발사</div></div>
<div style="position:absolute;left:60px;top:296px;width:220px;text-align:center;font-size:26px">휴스턴<div style="font-size:20px;color:{DIM}">라이스 경기장</div></div>
<div style="position:absolute;left:0;right:0;bottom:16px;text-align:center;font-size:19px;color:{DIM}">[지도 자리 — 퍼블릭 도메인 지도로 교체]</div></div>
<div style="width:{W}px;height:{H}px;position:relative;overflow:hidden;border-radius:18px;background:#3c6337;border:1.5px solid rgba(241,228,195,.25)">
<div style="position:absolute;top:0;bottom:0;left:0;width:{EZ}px;background:#2f4f2b"></div><div style="position:absolute;top:0;bottom:0;right:0;width:{EZ}px;background:#2f4f2b"></div>
<div style="position:absolute;top:0;bottom:0;left:{EZ + 4 * blk:.0f}px;width:{2 * blk:.0f}px;background:rgba(232,178,58,.35);box-shadow:inset 0 0 0 4px {AMBER}"></div>
{lines}{nums}
<svg width="110" height="110" style="position:absolute;left:{W / 2 - 55:.0f}px;top:{H / 2 - 30:.0f}px"><circle cx="55" cy="55" r="48" fill="none" stroke="{CREAM}" stroke-width="5"/><circle cx="55" cy="55" r="28" fill="none" stroke="{RUST}" stroke-width="5"/><circle cx="55" cy="55" r="9" fill="{AMBER}"/></svg>
<div style="position:absolute;left:0;right:0;bottom:18px;text-align:center"><span style="font-size:24px;background:rgba(10,20,18,.85);padding:6px 16px;border-radius:8px">40야드 선 사이 = 폭 20야드</span></div></div></div>'''

E_MONEY = f'''<div style="display:flex;align-items:center;gap:150px">
<div style="width:820px;position:relative;height:460px">
<svg width="820" height="460" style="position:absolute;inset:0">
<rect x="404" y="70" width="12" height="340" fill="{DIM}"/><rect x="330" y="404" width="160" height="14" rx="4" fill="{DIM}"/>
<g transform="rotate(5 410 80)"><rect x="90" y="74" width="640" height="10" rx="5" fill="{CREAM}"/>
<line x1="170" y1="84" x2="170" y2="190" stroke="{DIM}" stroke-width="2"/><line x1="650" y1="84" x2="650" y2="190" stroke="{DIM}" stroke-width="2"/></g>
<circle cx="410" cy="78" r="12" fill="{AMBER}"/></svg>
<div style="position:absolute;left:20px;top:110px;width:300px;text-align:center">{rocket(CREAM, 120)}
<div style="font-size:30px;margin-top:6px">우주 예산</div><div class="en-d glow" style="font-size:52px;font-weight:800;color:{AMBER}">$5.4B<span style="font-size:28px"> /년</span></div><div style="font-size:24px;color:{DIM}">54억 달러</div></div>
<div style="position:absolute;left:500px;top:250px;width:300px;text-align:center">{cig(40)}
<div style="font-size:30px;margin-top:16px">담배 · 시가 값</div><div class="ko-d" style="font-size:44px">조금 더 많음</div></div></div>
<div style="width:500px;text-align:center"><div class="lbl">국민 1인당 · 일주일</div>
<div style="display:flex;align-items:center;justify-content:center;gap:28px;margin-top:40px">
<div class="en-d" style="width:170px;height:170px;border-radius:50%;background:#b9b3a2;color:#14110a;border:6px double #6f6a5d;display:flex;align-items:center;justify-content:center;font-size:58px;font-weight:800">40¢</div>
<div class="en-d" style="font-size:64px;color:{AMBER}">→</div>
<div class="en-d" style="width:210px;height:210px;border-radius:50%;background:{AMBER};color:#14110a;border:6px double #9b7420;display:flex;align-items:center;justify-content:center;font-size:62px;font-weight:800">50¢+</div></div></div></div>'''

def checklist():
    items = ["24만 마일 떨어진 달까지", "300피트 넘는 로켓 = 이 경기장 길이", "아직 발명되지 않은 합금", "최고급 시계보다 정밀하게",
             "시속 2만 5천 마일로 대기권 재진입", "태양 온도의 절반쯤 되는 열", "가 본 적 없는 천체에서 안전하게 귀환"]
    rows = "".join(f'''<div style="display:flex;align-items:center;gap:20px;font-size:32px;padding:10px 6px;border-bottom:1px solid rgba(241,228,195,.14)">
<span class="en-d" style="width:44px;height:44px;flex:none;border-radius:8px;border:2px solid {AMBER};color:{AMBER};display:flex;align-items:center;justify-content:center;font-size:28px;font-weight:800">✓</span>{t}</div>''' for t in items)
    return f'''<div style="display:flex;align-items:center;gap:110px">
<div style="width:860px">{rows}</div>
<div style="width:500px;height:300px;border:8px double {AMBER};border-radius:22px;transform:rotate(-6deg);display:flex;flex-direction:column;align-items:center;justify-content:center;color:{AMBER}" class="glow">
<div class="en-d" style="font-size:38px;font-weight:600;letter-spacing:6px">THEN</div><div class="en-d" style="font-size:76px;font-weight:800;line-height:1.05;text-align:center">WE MUST<br>BE BOLD</div></div></div>'''

def flap(txt):
    return "".join(f'<div class="en-d" style="width:{40 if c in ". " else 112}px;height:150px;{"" if c in ". " else "background:linear-gradient(#26302d 0 49%,#0e1312 49% 51%,#1d2624 51%);border-radius:10px;box-shadow:0 6px 0 #070909;"}'
                   f'display:flex;align-items:center;justify-content:center;font-size:110px;font-weight:700;color:{AMBER}">{c}</div>' for c in txt)

E_OUTRO = f'''<div style="text-align:center">
<div style="font-size:36px;color:{DIM}">약속한 «이 10년이 가기 전»</div>
<div style="display:flex;gap:12px;justify-content:center;margin:34px 0">{flap("1969.7.20")}</div>
<div class="ko-d" style="font-size:60px">아폴로 11호, 달 착륙</div>
<div class="en-d" style="font-size:22px;color:{DIM};margin-top:44px;letter-spacing:1px">FOOTAGE: NASA / JOHN F. KENNEDY PRESIDENTIAL LIBRARY (USG-15-29-2) · PUBLIC DOMAIN · VIA WIKIMEDIA COMMONS</div></div>'''

# ---------- 장면 목록 ----------
SC = [
 dict(kind="explain", dur=12, body=E_INTRO, bg_frame=545, stage_style="top:120px;bottom:230px",
      ko_html="1962년, 미국 대통령이 <b>«10년 안에 달에 가겠다»</b>고 선언한 연설",
      screen="옛 TV 타이틀 카드. 원본 프레임을 세피아 · 어둡게 깔고 주사선 · 필름 잡티. 가운데에 연사 · 날짜 한 줄 → 황색 가로줄 → «We choose to go to the Moon» → «우리는 달에 가기로 했다»가 차례로 떠오른다.",
      sound="연설 현장 환호(원본 0:03–0:18)를 작게, 옛 TV 켜지는 «지직» 한 번", note="제목 문구는 연설 원문 그대로"),
 dict(kind="explain", dur=18, head="왜 이 연설이 나왔나", subhead="냉전 시대, 미국과 소련의 우주 경쟁", body=E_CONTEXT,
      warn="연도 · 사건 사실 확인 필요(fact-sheet)",
      ko_html="우주 경쟁에서 <b>소련이 앞서던 때</b>, 케네디는 국민을 설득해야 했습니다",
      screen="CRT 화면. 가운데 정렬 연표 — 청록 선이 왼쪽에서 오른쪽으로 그어지고 점이 하나씩 켜진다: 1957 → 1961.4 → 1961.5 → 1962.9(황색 강조) → 1969.7.",
      sound="잔잔한 배경음, 점마다 «톡»", note="화면 글자 · 연도는 facts.md 에서 «확인됨»만 쓴다"),
 dict(kind="speech", src=(118.5, 148.0), rep=130, en="condense, if you will, the 50,000 years of man's recorded history in a time span of but a half-century.",
      ko_html="기록된 인류 역사 <b>5만 년</b>을 <b>50년</b>으로 줄여 봅시다", screen="연설 화면(4:3 원본을 가운데, 양옆은 같은 화면을 흐리게). 하단 영어 + 한글 이중 자막.", sound="원본 연설", note="1/3 — 인류사 압축 구간 시작"),
 dict(kind="speech", src=(148.0, 187.0), rep=160, en="Only five years ago man learned to write and use a cart with wheels.",
      ko_html="겨우 <b>5년 전</b>에야 인류는 글을 쓰고 바퀴 달린 수레를 썼습니다", screen="연설 화면 + 이중 자막", sound="원본 연설", note="2/3"),
 dict(kind="speech", src=(187.0, 212.6), rep=205, en="we will have literally reached the stars before midnight tonight.",
      ko_html="<b>오늘 자정 전에</b>, 말 그대로 별에 닿게 됩니다", screen="연설 화면 + 이중 자막", sound="원본 연설", note="3/3 — 이 문장 뒤 설명 화면으로"),
 dict(kind="explain", dur=25, head="인류 역사 5만 년을 50년으로 줄이면", subhead="케네디의 비유를 한 줄 자로", body=ruler(),
      ko_html="5만 년을 50년으로 줄이면 <b>인쇄기는 올해, 페니실린은 지난주</b>에 나온 셈",
      screen="CRT 화면. 0–50년 눈금자가 그려지고 40년째 «가죽옷» · 45년째 «동굴 밖» 점이 켜진다. 마지막 5년에 황색 틀 → 아래 카드 7장이 차례로 뒤집힌다(글자 · 바퀴 → … → 오늘 밤 금성). 마지막 카드만 황색.",
      sound="카드가 뒤집힐 때마다 «탁»(플립 소리)", note="카드 내용은 연설 원문 그대로(지어낸 사건 없음)"),
 dict(kind="speech", src=(525.5, 542.0), rep=538, en="Why climb the highest mountain? … Why does Rice play Texas?",
      ko_html="왜 가장 높은 산을 오를까요? … <b>왜 라이스대는 텍사스대와 붙을까요?</b>", screen="연설 화면 + 이중 자막. 마지막 질문 뒤 관중 웃음 · 박수", sound="원본(웃음 · 박수 살림)", note="핵심 구간 시작"),
 dict(kind="speech", src=(542.0, 557.5), rep=545, en="We choose to go to the Moon. We choose to go to the Moon.",
      ko_html="<b>우리는 달에 가기로 했습니다.</b>", screen="연설 화면 + 이중 자막. 실제로 세 번 말한 것을 자막도 세 번 따라간다. 박수 6초(9:07–9:13)는 자막 없이 «(박수)»만",
      sound="원본(박수)", note="자막 강조 1순위 — 화면 살짝 줌인 효과 후보"),
 dict(kind="speech", src=(557.5, 578.0), rep=559, en="not because they are easy, but because they are hard,",
      ko_html="<b>쉬워서가 아니라, 어렵기 때문입니다</b>", screen="연설 화면 + 이중 자막. «easy / hard» 와 «쉬워서 / 어렵기» 강조색", sound="원본 연설", note="연설에서 가장 유명한 구절"),
 dict(kind="explain", dur=12, head="«왜 라이스는 텍사스와 붙나?»", subhead="관중이 웃은 이유", body=E_RICE, warn="두 학교 라이벌 관계 · 전력 사실 확인 필요",
      ko_html="연설 장소 라이스대가 <b>강팀 텍사스대에 도전하는 것</b>에 빗댄 농담",
      screen="CRT 화면. 옛 경기 중계 자막판처럼 RICE · TEXAS 글자 배지가 양쪽에서 밀려 들어오고 가운데 VS 가 튕긴다. 학교 로고 · 마스코트는 쓰지 않고 글자만.", sound="«쿵» 효과음", note="학교 로고 쓰지 않기"),
 dict(kind="explain", dur=18, head="이 대목이 명연설이 된 이유", subhead="질문 셋 → 같은 답 셋 → 반전", body=E_RHETORIC,
      ko_html="질문 셋에 같은 답 세 번, 그리고 <b>«쉬워서가 아니라 어려워서»</b>",
      screen="CRT 화면. 왼쪽에 질문 카드 3장이 차례로 쌓이고 황색 답 카드. 오른쪽에 EASY 가 나타났다 붉은 줄이 그어지고, HARD 가 크게 떨어진다.", sound="질문마다 «톡», HARD 에 «쿵»", note=""),
 dict(kind="speech", src=(608.8, 646.0), rep=625, en="generating power equivalent to 10,000 automobiles with their accelerators on the floor.",
      ko_html="가속 페달을 끝까지 밟은 <b>자동차 1만 대</b>와 맞먹는 힘", screen="연설 화면 + 이중 자막", sound="원본 연설", note="숫자 구간 1/2"),
 dict(kind="speech", src=(646.0, 660.9), rep=650, en="as tall as a 48 story structure, as wide as a city block,",
      ko_html="<b>48층 건물</b> 높이에, 도시 한 블록 폭", screen="연설 화면 + 이중 자막", sound="원본 연설", note="2/2"),
 dict(kind="explain", dur=22, head="새턴 로켓, 얼마나 크고 셀까", subhead="케네디가 쓴 두 가지 비교", body=cars(),
      ko_html="로켓의 힘은 <b>자동차 1만 대</b>, 조립 건물은 <b>48층 높이</b>",
      screen="CRT 화면. 왼쪽: 자동차 아이콘 줄이 위에서부터 채워지며 숫자가 0 → 10,000 으로 올라간다. 오른쪽: 사람 → 보통 건물 → 48층 건물이 바닥선에서 솟아오른다.",
      sound="숫자 올라가는 «틱틱», 건물 솟을 때 낮은 울림", note="조립 건물이 나중의 어떤 건물인지 덧붙이려면 사실 확인 뒤"),
 dict(kind="speech", src=(681.0, 705.0), rep=700, en="dropping it in this stadium between the 40-yard lines.",
      ko_html="이 경기장의 <b>40야드 선 사이</b>에 떨어뜨리는 셈입니다", screen="연설 화면 + 이중 자막. 앞부분: «금성으로 가는 마리너호는 우주과학 역사상 가장 정교한 기계»", sound="원본 연설", note=""),
 dict(kind="explain", dur=18, head="금성 탐사선의 정확도", subhead="플로리다에서 쏴서 휴스턴 경기장 한가운데로", body=field(),
      ko_html="마리너호의 정확도 = <b>플로리다에서 쏴서 이 경기장 한가운데</b> 맞히기",
      screen="CRT 화면. 왼쪽 지도: 케이프커내버럴에서 휴스턴까지 점선 궤적이 그려진다. 오른쪽: 풋볼 경기장, 40야드 선 사이 20야드 띠가 황색으로 켜지고 과녁이 찍힌다.",
      sound="«슈웅» → «탁»", note="지도는 퍼블릭 도메인 지도로 교체 — 출처 기록"),
 dict(kind="speech", src=(857.0, 888.0), rep=880, en="a staggering sum, though somewhat less than we pay for cigarettes and cigars every year.",
      ko_html="엄청난 액수지만, <b>해마다 담배와 시가에 쓰는 돈보다는 조금 적습니다</b>", screen="연설 화면 + 이중 자막. 앞부분: «올해 우주 예산은 54억 달러»", sound="원본(관중 반응)", note="반전 웃음 포인트"),
 dict(kind="speech", src=(888.0, 921.6), rep=895, en="from 40 cents per person per week to more than 50 cents a week",
      ko_html="1인당 일주일에 <b>40센트에서 50센트 넘게</b>로", screen="연설 화면 + 이중 자막", sound="원본 연설", note="«Space expenditures» 를 두 번 말함 — 자막은 한 번"),
 dict(kind="explain", dur=22, head="달 탐사, 얼마나 들었나", subhead="1962년 케네디가 말한 숫자", body=E_MONEY,
      ko_html="연 <b>54억 달러</b> — 국민 한 사람이 <b>일주일에 50센트</b>쯤 내는 셈",
      screen="CRT 화면. 왼쪽 저울: 로켓(우주 예산 $5.4B)과 담배 · 시가가 올라가고, 담배 쪽이 살짝 더 내려간다. 오른쪽: 40¢ 동전이 50¢+ 로 커진다.",
      sound="저울 «덜컹», 동전 «짤랑»", note="숫자는 연설 속 1962년 기준 그대로 — 오늘 가치로 바꾸려면 출처 필요"),
 dict(kind="speech", src=(921.6, 964.0), rep=945, en="made of new metal alloys, some of which have not yet been invented,",
      ko_html="새 합금으로 만든 로켓 — <b>그중 몇몇은 아직 발명되지도 않았습니다</b>", screen="연설 화면 + 이중 자막", sound="원본 연설", note="1분 넘게 이어지는 한 문장 1/2"),
 dict(kind="speech", src=(964.0, 1000.5), rep=990, en="and do it right, and do it first before this decade is out — then we must be bold.",
      ko_html="제대로, 이 10년이 가기 전에 먼저 해내려면 — <b>우리는 담대해야 합니다</b>", screen="연설 화면 + 이중 자막", sound="원본(박수)", note="2/2 — «and do all this» 두 번 말함"),
 dict(kind="speech", src=(1000.5, 1009.1), rep=1003, en="I'm the one who is doing all the work, so we just want you to stay cool for a minute.",
      ko_html="일은 제가 다 하고 있으니, <b>여러분은 잠깐 시원하게 계시죠</b>", screen="연설 화면 + 이중 자막. 화면 구석에 «(웃음)» · 온도계 아이콘", sound="원본(웃음)", note="무더운 날씨 즉흥 농담 — 바로 앞 «오늘 여기만큼 뜨겁죠»와 이어짐"),
 dict(kind="explain", dur=24, head="한 문장으로 설명한 달 로켓", subhead="케네디가 쌓아 올린 조건들", body=checklist(),
      ko_html="1분 넘게 이어진 <b>한 문장</b> — 이걸 다 해내려면 <b>담대해야 한다</b>",
      screen="CRT 화면. 체크리스트 7줄이 한 줄씩 그려지며 ✓ 가 찍힌다. 마지막에 «THEN WE MUST BE BOLD» 이중 테두리 도장이 비스듬히 «쾅».", sound="줄마다 «톡», 도장 «쾅»", note="항목은 모두 연설 원문 속 표현"),
 dict(kind="speech", src=(1050.5, 1064.3), rep=1056, en="He said, \"Because it is there.\"",
      ko_html="그는 말했습니다. <b>«거기 있으니까.»</b>", screen="연설 화면 + 이중 자막. 앞부분: «에베레스트에서 숨진 영국 탐험가 조지 맬러리는 왜 오르냐는 질문에»", sound="원본 연설", note="맺음 1/2"),
 dict(kind="speech", src=(1064.3, 1084.0), rep=1066, en="Well, space is there, and we're going to climb it,",
      ko_html="그래요, <b>우주가 거기 있고, 우리는 오를 겁니다</b>", screen="연설 화면 + 이중 자막 → «Thank you» 뒤 박수", sound="원본(박수)", note="맺음 2/2"),
 dict(kind="explain", dur=20, body=E_OUTRO, warn="날짜 · 사실 확인 필요(fact-sheet)", stage_style="top:120px;bottom:230px",
      ko_html="약속한 «10년» 안에, 인류는 <b>정말로 달에 내렸습니다</b>",
      screen="CRT 화면. 옛 공항 안내판처럼 «1969.7.20» 숫자판이 한 칸씩 넘어가 멈추고, «아폴로 11호, 달 착륙». 맨 아래 출처 표기 한 줄.", sound="박수가 잦아들고, 숫자판 «탁탁탁»", note="달 착륙 사진을 쓰면 NASA 퍼블릭 도메인 자료 · 출처 기록"),
]

def page(inner):
    return f"<!doctype html><html><head><meta charset='utf-8'>{FONT}<style>{CSS}</style></head><body>{inner}</body></html>"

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
            pg.set_content(page(inner), wait_until="networkidle")
            pg.evaluate("document.fonts.ready")
            pg.wait_for_timeout(200)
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
    data = dict(title="케네디 «우리는 달에 가기로 했다» — 해설 편집본 스토리보드 v2", project="rice-speech",
                size={"width": 1920, "height": 1080},
                memo="가로 1920×1080 · 약 %d분 %02d초. 연설 장면은 하단 영어 + 한글 이중 자막, 비유 · 숫자는 대사 뒤 설명 화면 + 한글 설명 자막. v2: 설명 화면을 1960년대 TV 방송(브라운관 · 주사선 · 필름 잡티 · 크림/황색/청록) 디자인으로 바꾸고 모두 가운데 정렬. 지직거림(노이즈 · 화면 흔들림)은 연설 ↔ 설명 화면이 바뀔 때만 0.3~0.5초, 설명 화면이 떠 있는 동안은 움직이지 않는 옅은 주사선 · 잡티 질감만 둔다. 그림은 정지 시안. ⚠ 표시는 화면에 넣기 전 사실 확인이 필요한 것." % (t // 60, t % 60),
                scenes=scenes)
    (P / "scenes.json").write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"scenes {len(scenes)}, total {t:.1f}s")

if __name__ == "__main__":
    main()
