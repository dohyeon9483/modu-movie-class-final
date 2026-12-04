"""dansol-no-ironwork 스토리보드 스케치(SVG 12장)를 코드로 그린다.

    python projects/dansol-no-ironwork/sketches/make_sketches.py

1080×1920 세로. 칸마다: 위 라벨 자리 · 왼쪽 «대체 재료 성적표» 자리 · 아래 자막 자리 + 블록형 로우폴리 장면.
성적표 값은 plan.md 장면표 그대로(● 찬 칸 / ○ 빈 칸 / – plan.md 에 값 없음 / ? 확인 필요).
"""
from pathlib import Path

OUT = Path(__file__).resolve().parent
W, H = 1080, 1920
FONT = "Malgun Gothic, Apple SD Gothic Neo, Noto Sans KR, sans-serif"

C = dict(wood="#9a6436", stone="#8f949a", bronze="#4f9a78", alu="#c9d0d8", carbon="#33363b",
         navy="#1f2e5a", orange="#f28c28", sky="#dfe7ee", ground="#b9b2a4", water="#5b8fb8",
         red="#d0402f", night="#141a2a")


def shade(hexc, f):
    h = hexc.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    if f >= 1:
        r, g, b = (int(v + (255 - v) * (f - 1)) for v in (r, g, b))
    else:
        r, g, b = (int(v * f) for v in (r, g, b))
    return f"#{r:02x}{g:02x}{b:02x}"


def box(x, y, w, h, d, col, windows=None, wcol="#fff3c4", stroke="#00000033"):
    """x,y = 앞면 왼쪽 아래. d = 깊이."""
    dx, dy = d * 0.55, d * 0.38
    s = [
        f'<polygon points="{x},{y-h} {x+w},{y-h} {x+w+dx},{y-h-dy} {x+dx},{y-h-dy}" fill="{shade(col,1.25)}" stroke="{stroke}"/>',
        f'<polygon points="{x+w},{y} {x+w+dx},{y-dy} {x+w+dx},{y-h-dy} {x+w},{y-h}" fill="{shade(col,0.72)}" stroke="{stroke}"/>',
        f'<rect x="{x}" y="{y-h}" width="{w}" height="{h}" fill="{col}" stroke="{stroke}"/>',
    ]
    if windows:
        cols, rows = windows
        gw, gh = w / cols, h / rows
        for i in range(cols):
            for j in range(rows):
                s.append(f'<rect x="{x+i*gw+gw*0.25:.0f}" y="{y-h+j*gh+gh*0.25:.0f}" width="{gw*0.5:.0f}" '
                         f'height="{gh*0.45:.0f}" fill="{wcol}" opacity="0.85"/>')
    return "".join(s)


def person(x, y, col="#e0b48a", body="#5a6b8a", s=1.0):
    return (box(x, y, 26 * s, 46 * s, 14 * s, body) +
            box(x + 3 * s, y - 48 * s, 20 * s, 20 * s, 12 * s, col))


def text(x, y, t, size=36, col="#222", weight=700, anchor="middle", extra=""):
    return (f'<text x="{x}" y="{y}" font-family="{FONT}" font-size="{size}" font-weight="{weight}" '
            f'fill="{col}" text-anchor="{anchor}" {extra}>{t}</text>')


def chrome(no, label, card, bg, tag="비교 — 확인 필요", dark=False, accent="#333", card_title="대체 재료 성적표", shift=280):
    ink = "#f4f4f4" if dark else "#222"
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">', bg]
    # 장면 번호
    s.append(f'<rect x="40" y="40" width="120" height="56" rx="10" fill="{accent}"/>' + text(100, 80, f"#{no}", 34, "#fff"))
    # 위 라벨 자리
    dash_l = "" if label else "stroke-dasharray='14 10'"
    dash_c = "" if card else "stroke-dasharray='12 9'"
    fill_l = "#ffffff18" if dark else "#ffffffd9"
    fill_c = "#ffffff14" if dark else "#ffffffe6"
    s.append(f'<rect x="60" y="140" width="960" height="110" rx="14" fill="{fill_l}" '
             f'stroke="{accent}" stroke-width="4" {dash_l}/>')
    s.append(text(84, 168, "위 라벨 자리", 20, "#888", 400, "start"))
    s.append(text(540, 222, label or "(이 장면엔 라벨 없음)", 40 if label else 30, ink if label else "#999"))
    # 성적표 자리
    s.append(f'<g transform="translate(40,300)">')
    s.append(f'<rect width="270" height="{400 if card else 160}" rx="14" fill="{fill_c}" stroke="{accent}" '
             f'stroke-width="3" {dash_c}/>')
    s.append(text(135, 44, card_title, 26, ink))
    if card is None:
        s.append(text(135, 96, "(이 장면엔", 24, "#999", 400) + text(135, 130, "성적표 없음)", 24, "#999", 400))
    else:
        for i, (k, v) in enumerate(zip(["강도", "구하기", "값", "재활용"], card)):
            yy = 110 + i * 72
            s.append(text(26, yy + 12, k, 30, ink, 700, "start"))
            cx = 214
            if v == "●":
                s.append(f'<circle cx="{cx}" cy="{yy}" r="24" fill="{accent}"/>')
            elif v == "○":
                s.append(f'<circle cx="{cx}" cy="{yy}" r="24" fill="none" stroke="{accent}" stroke-width="5"/>')
            elif v == "?":
                s.append(f'<circle cx="{cx}" cy="{yy}" r="24" fill="none" stroke="#999" stroke-width="3" stroke-dasharray="6 6"/>'
                         + text(cx, yy + 12, "?", 32, "#999"))
            else:
                s.append(f'<line x1="{cx-20}" y1="{yy}" x2="{cx+20}" y2="{yy}" stroke="#aaa" stroke-width="5" stroke-dasharray="8 6"/>')
        if tag:
            s.append(f'<rect x="14" y="364" width="242" height="26" rx="6" fill="#fff3cd"/>' + text(135, 384, tag, 18, "#8a5a00"))
    s.append("</g>")
    # 장면 그림은 자막(아래 9 %부터 겹치는 글자)에 덜 가리도록 위로 올린다
    s.append(f'<g transform="translate(0,-{shift})">')
    return s


def caption_zone(dark=False):
    c = "#ffffff55" if dark else "#00000040"
    f = "#ffffff12" if dark else "#00000055"
    return (f'</g><rect x="70" y="1470" width="940" height="290" rx="18" fill="{f}" '
            f'stroke="{c}" stroke-width="3" stroke-dasharray="16 10"/>' + text(96, 1500, "자막 자리", 22, "#ddd", 400, "start"))


def ground(y=1440, col=C["ground"]):
    return f'<rect x="0" y="{y}" width="{W}" height="{H}" fill="{col}"/>'


def sky(top, bot):
    return (f'<defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{top}"/>'
            f'<stop offset="1" stop-color="{bot}"/></linearGradient></defs><rect width="{W}" height="{H}" fill="url(#g)"/>')


def finish(s, name):
    s.append("</svg>")
    (OUT / name).write_text("\n".join(s), encoding="utf-8")


# ---------- #1 제목 · 낯선 서울 ----------
s = chrome(1, None, None, sky("#e8dcc6", "#cfd8d2"), accent="#6b5a44", shift=240)
s.append(ground(1300, "#a99f8c"))
city = [(70, 150, 260, C["stone"]), (240, 120, 380, C["bronze"]), (380, 170, 300, C["wood"]), (560, 130, 460, C["stone"]),
        (700, 160, 330, C["bronze"]), (870, 140, 240, C["wood"])]
for x, w, h, c in city:
    s.append(box(x, 1330, w, h, 70, c, (3, max(2, h // 90))))
s.append(f'<rect x="60" y="730" width="960" height="250" rx="16" fill="#ffffffcc"/>')
s.append(text(540, 850, "만약 인류가 철을 다루는 기술을", 52) + text(540, 935, "끝내 못 익혔다면?", 64))
s.append(text(540, 770, "큰 제목 두 줄 자리", 22, "#888", 400))
s.append(text(540, 1400, "나무 · 돌 · 청동 건물이 섞인 낯선 서울", 28, "#4a4232", 400))
s.append(caption_zone())
finish(s, "s01.svg")

# ---------- #2 대장간 불 꺼짐 ----------
s = chrome(2, "2026 · 서울 → 철 0 t", None, sky("#3a3230", "#5e5248"), dark=True, accent="#c0503a")
s.append(ground(1380, "#4a3e36"))
s.append(box(160, 1380, 330, 260, 120, "#6b5d52"))          # 화덕
s.append(f'<rect x="230" y="1200" width="190" height="70" fill="#2a2420"/>')  # 화구
for i in range(4):  # 꺼진 연기
    s.append(f'<circle cx="{300+i*28}" cy="{1150-i*80}" r="{30+i*12}" fill="#9a9a9a" opacity="{0.5-i*0.1}"/>')
s.append(text(325, 1255, "불 꺼짐", 30, "#888"))
s.append(box(600, 1380, 200, 90, 80, "#55504b") + box(570, 1290, 260, 60, 90, "#6a6560"))  # 모루(빈)
s.append(person(860, 1380, body="#7a5a3a", s=1.6))
s.append(f'<g transform="rotate(-12 600 900)"><rect x="350" y="800" width="560" height="190" rx="12" fill="none" stroke="{C["red"]}" stroke-width="12"/>'
         + text(630, 880, "철 가공 기술", 56, C["red"]) + text(630, 955, "— 없음", 56, C["red"]) + "</g>")
s.append(caption_zone(True))
finish(s, "s02.svg")

# ---------- #3 부엌 · 청동 ----------
s = chrome(3, "부엌 · 철 대신 청동 → 칼 1자루 ○○원", "●○○–", sky("#e3efe8", "#c9ddd2"), accent=C["bronze"])
s.append(ground(1420, "#b8c9bd"))
s.append(box(360, 1420, 560, 560, 120, "#d8e6de", stroke="#2f5a46"))   # 진열장
s.append(f'<rect x="380" y="880" width="520" height="520" fill="#ffffff55" stroke="#2f5a46" stroke-width="4"/>')
s.append(f'<line x1="380" y1="1140" x2="900" y2="1140" stroke="#2f5a46" stroke-width="6"/>')
s.append(f'<polygon points="430,1080 700,1050 700,1080 430,1100" fill="{C["bronze"]}"/><rect x="700" y="1040" width="70" height="44" fill="#6b4a2a"/>')
s.append(box(470, 1380, 200, 120, 90, C["bronze"]) + f'<rect x="440" y="1290" width="30" height="20" fill="{shade(C["bronze"],0.7)}"/>')
s.append(f'<g transform="rotate(8 820 1000)"><rect x="760" y="960" width="150" height="80" rx="8" fill="#fff" stroke="{C["red"]}" stroke-width="4"/>'
         + text(835, 1012, "○○원", 32, C["red"]) + "</g>")
s.append(text(640, 1250, "값표 = 예시", 22, "#8a5a00", 400))
s.append(f'<rect x="740" y="1250" width="150" height="40" rx="8" fill="#fff3cd"/>' + text(815, 1278, "확인 필요", 22, "#8a5a00"))
s.append(caption_zone())
finish(s, "s03.svg")

# ---------- #4 지하철 · 나무 레일 ----------
s = chrome(4, "지하철 · 철 대신 나무 레일 → 교체 매일", "○●––", sky("#4a3f36", "#6a5848"), dark=True, accent=C["wood"])
s.append(ground(1250, "#3b322b"))
for i in range(9):  # 침목
    s.append(f'<polygon points="{40+i*120},1420 {120+i*120},1420 {160+i*120},1300 {80+i*120},1300" fill="#5a3e26"/>')
s.append(f'<polygon points="0,1390 1080,1390 1080,1370 0,1370" fill="{C["wood"]}"/><polygon points="0,1330 1080,1330 1080,1312 0,1312" fill="{C["wood"]}"/>')
s.append(box(380, 1310, 600, 230, 120, "#8a7f70", (5, 1), "#ffe9a8"))  # 열차
s.append(f'<polygon points="180,1395 300,1395 300,1372 180,1372" fill="#c28a52" stroke="{C["red"]}" stroke-width="4"/>')
s.append(text(240, 1460, "닳은 레일", 24, "#f0c9a0"))
s.append(person(140, 1300, body="#c0703a", s=1.4) + person(300, 1290, body="#c0703a", s=1.4))
s.append(box(60, 1250, 160, 26, 40, C["wood"]))  # 새 레일 들고
s.append(caption_zone(True))
finish(s, "s04.svg")

# ---------- #5 돌 빌딩 · 규모 ----------
s = chrome(5, "도심 · 철 대신 돌 → 1층 벽 두께 ○ m", "????", sky("#d9dde2", "#b8bec6"), tag="확인 필요(돌벽 고층 사례)", accent="#5f656c")
s.append(ground(1430, "#a3a39c"))
for x, h in [(360, 180), (870, 150)]:
    s.append(box(x, 1430, 110, h, 50, "#a9adb2", (2, 2)))
# 큰 돌 빌딩(위로 갈수록 좁아짐) — 멀리서 본 규모
s.append(box(500, 1430, 330, 200, 110, C["stone"]) + box(530, 1230, 270, 220, 100, shade(C["stone"], 1.1), (3, 3))
         + box(560, 1010, 210, 220, 90, shade(C["stone"], 1.2), (3, 3)) + box(585, 790, 160, 200, 80, shade(C["stone"], 1.3), (2, 3)))
# 1층 단면: 벽이 방을 먹음
s.append(f'<rect x="530" y="1260" width="270" height="140" fill="#6b7076"/><rect x="640" y="1300" width="50" height="80" fill="#fff3c4"/>')
s.append(f'<line x1="530" y1="1415" x2="640" y2="1415" stroke="{C["red"]}" stroke-width="5"/>' + text(585, 1460, "벽 ○ m", 26, C["red"]))
s.append(text(665, 1290, "방", 22, "#333"))
s.append(f'<line x1="900" y1="780" x2="900" y2="1420" stroke="#333" stroke-width="3"/>' + text(915, 800, "높이 ↑", 26, "#333", 700, "start"))
s.append(text(870, 700, "카메라 멀리", 22, "#555", 400))
s.append(caption_zone())
finish(s, "s05.svg")

# ---------- #6 한강 · 돌 아치 ----------
s = chrome(6, "한강 · 철 대신 돌 아치 → 교각 ○○개", "????", sky("#dbe6ee", "#c3d4e0"), tag="상상 + 확인 필요(아치 경간)", accent="#5f656c")
s.append(f'<rect x="0" y="1160" width="{W}" height="320" fill="{C["water"]}"/>' + ground(1440, "#8f9a86"))
s.append(f'<rect x="0" y="1060" width="{W}" height="40" fill="{C["stone"]}"/>')
for i in range(12):
    x = 20 + i * 90
    s.append(f'<rect x="{x}" y="1100" width="26" height="140" fill="{shade(C["stone"],0.8)}"/>')
    s.append(f'<path d="M{x+26},1240 L{x+26},1150 Q{x+58},1100 {x+90},1150 L{x+90},1240" fill="none" stroke="{shade(C["stone"],0.7)}" stroke-width="6"/>')
s.append(box(380, 1330, 220, 70, 60, "#e8e2d4") + box(440, 1260, 80, 60, 40, "#ffffff"))  # 배
s.append(f'<circle cx="490" cy="1190" r="46" fill="none" stroke="{C["red"]}" stroke-width="10"/><line x1="458" y1="1158" x2="522" y2="1222" stroke="{C["red"]}" stroke-width="10"/>')
s.append(text(800, 1020, "교각 ○○개 (예시)", 30, "#333"))
s.append(caption_zone())
finish(s, "s06.svg")

# ---------- #7 탄소섬유 차 ----------
s = chrome(7, "도로 · 철 대신 탄소섬유 → 차 1대 ○억", "●–○○", sky("#2c2f36", "#45484f"), dark=True, accent="#8a96a8")
s.append(ground(1420, "#24262b"))
s.append(f'<rect x="340" y="860" width="620" height="560" fill="#ffffff10" stroke="#cfd6e0" stroke-width="4"/>')  # 진열장
s.append(f'<ellipse cx="650" cy="1380" rx="270" ry="40" fill="#ffffff22"/>')
s.append(box(470, 1340, 330, 90, 120, C["carbon"]) + box(540, 1250, 190, 70, 100, "#4a4e55"))
for cx in (520, 760):
    s.append(f'<circle cx="{cx}" cy="1345" r="34" fill="#111" stroke="#666" stroke-width="5"/>')
for i in range(5):  # 탄소섬유 결
    s.append(f'<line x1="{480+i*60}" y1="1260" x2="{520+i*60}" y2="1330" stroke="#555" stroke-width="3"/>')
s.append(f'<rect x="590" y="950" width="210" height="90" rx="10" fill="#fff"/>' + text(695, 1008, "○억", 44, C["red"]))
s.append(box(380, 1180, 50, 60, 30, "#8a6a40") + text(405, 1110, "경매 망치", 22, "#ddd", 400))
s.append(f'<g transform="translate(860,1050)"><path d="M0,-40 A40,40 0 1 1 -35,20" fill="none" stroke="#9ad29a" stroke-width="8"/>'
         f'<line x1="-50" y1="-50" x2="50" y2="50" stroke="{C["red"]}" stroke-width="9"/></g>' + text(860, 1130, "재활용 어려움", 22, "#ddd", 400))
s.append(caption_zone(True))
finish(s, "s07.svg")

# ---------- #8 알루미늄 · 전기 ----------
s = chrome(8, "발전소 · 철 대신 알루미늄 → 전기 부족", "????", sky("#e6eaee", "#c8cfd7"), tag="확인 필요", accent="#7d8794")
s.append(ground(1420, "#aab0b6"))
s.append(box(360, 1420, 330, 250, 110, C["alu"], (4, 2), "#fff8d0") + box(420, 1170, 50, 120, 30, C["alu"]))  # 알루미늄 공장
s.append(text(525, 1460, "알루미늄 공장", 26, "#333"))
s.append(box(780, 1420, 200, 200, 90, "#9aa3ad"))   # 발전기·변압기
s.append(f'<rect x="820" y="1260" width="100" height="120" fill="#fff" stroke="{C["red"]}" stroke-width="4" stroke-dasharray="10 7"/>')
s.append(text(870, 1310, "철심", 26, C["red"]) + text(870, 1345, "자리 빔", 22, C["red"], 400))
for i in range(3):  # 전선
    s.append(f'<path d="M780,{1260+i*20} Q735,{1150+i*20} 690,{1220+i*20}" fill="none" stroke="#f2c230" stroke-width="5"/>')
s.append(text(735, 1120, "⚡ 전기 끌어다 씀", 26, "#a07800"))
s.append(caption_zone())
finish(s, "s08.svg")

# ---------- #9 정전 · 반전 ----------
s = chrome(9, "발전소 → 정전", "????", f'<rect width="{W}" height="{H}" fill="{C["night"]}"/>', tag="확인 필요(전기강판·철심)",
           dark=True, accent="#c9a227")
s.append(ground(1420, "#0c0f18"))
for i, (x, w, h) in enumerate([(340, 120, 360), (470, 140, 480), (620, 110, 300), (740, 150, 420), (900, 120, 260)]):
    s.append(box(x, 1420, w, h, 60, "#2a3144", (3, max(2, h // 80)), "#fff3a0" if i < 2 else "#2f3547"))
s.append(text(780, 920, "불이 하나씩 꺼짐 →", 30, "#cfd4e0", 400))
s.append(f'<rect x="360" y="960" width="560" height="60" rx="10" fill="#c9a227"/>' + text(640, 1002, "반전", 34, "#141a2a"))
s.append(caption_zone(True))
finish(s, "s09.svg")

# ---------- #10 진짜 서울 · 철골 (브랜드 남색+주황) ----------
s = chrome(10, "2026 · 진짜 서울", "●●●●", sky(C["navy"], "#2c3f75"), tag="", dark=True, accent=C["orange"], card_title="성적표 · 철")
s.append(ground(1430, "#16213f"))
for x, w, h in [(340, 150, 520), (500, 180, 700), (690, 140, 460), (840, 170, 600)]:
    s.append(box(x, 1430, w, h, 70, "#2d4380", (3, h // 90), "#ffd9a0"))
    for k in range(0, h, 90):  # 철골 보
        s.append(f'<line x1="{x}" y1="{1430-k}" x2="{x+w}" y2="{1430-k}" stroke="{C["orange"]}" stroke-width="6"/>')
    s.append(f'<line x1="{x}" y1="1430" x2="{x}" y2="{1430-h}" stroke="{C["orange"]}" stroke-width="6"/>'
             f'<line x1="{x+w}" y1="1430" x2="{x+w}" y2="{1430-h}" stroke="{C["orange"]}" stroke-width="6"/>')
s.append(text(175, 760, "강하고·흔하고·", 22, "#ffd9a0", 400) + text(175, 790, "싸고·다시 쓰고", 22, "#ffd9a0", 400))
s.append(caption_zone(True))
finish(s, "s10.svg")

# ---------- #11 검은 화면 ----------
s = chrome(11, None, None, f'<rect width="{W}" height="{H}" fill="#000"/>', dark=True, accent="#555", shift=120)
s.append(text(540, 900, "여기까지는 상상입니다.", 60, "#fff"))
for i, lab in enumerate(["실제 숫자 ① ○○", "실제 숫자 ② ○○"]):
    y = 1010 + i * 150
    s.append(f'<rect x="200" y="{y}" width="680" height="110" rx="12" fill="none" stroke="#fff" stroke-width="3" stroke-dasharray="12 8"/>')
    s.append(text(540, y + 55, lab, 40, "#fff") + text(540, y + 92, "생산량 · 재활용률 등 — 확인 필요", 22, "#f2c96b", 400))
s.append(caption_zone(True))
finish(s, "s11.svg")

# ---------- #12 끝 카드 · 소나무 마크 자리 ----------
s = chrome(12, None, None, sky(C["navy"], "#16213f"), dark=True, accent=C["orange"], shift=40)
cx = 540
# 철골 보가 모여 소나무 모양(도형 자리, 실제 로고 아님)
for i, (y, half) in enumerate([(640, 90), (760, 150), (880, 210)]):
    s.append(f'<polygon points="{cx},{y-110} {cx+half},{y} {cx-half},{y}" fill="none" stroke="{C["orange"]}" stroke-width="10"/>')
    s.append(f'<line x1="{cx-half}" y1="{y}" x2="{cx+half}" y2="{y}" stroke="#fff" stroke-width="12"/>')
s.append(f'<rect x="{cx-18}" y="880" width="36" height="110" fill="{C["orange"]}"/>')
s.append(f'<rect x="250" y="490" width="580" height="530" rx="16" fill="none" stroke="#fff" stroke-width="3" stroke-dasharray="14 10"/>')
s.append(text(540, 1060, "로고 자리 — 원본 대기 (도형 표시)", 26, "#cfd6e8", 400))
s.append(text(540, 1150, "단솔제강", 72, "#fff"))
s.append(f'<rect x="250" y="1190" width="580" height="70" rx="10" fill="#fff3cd"/>' + text(540, 1236, "회사 문구 — 확인 필요", 32, "#8a5a00"))
s.append(caption_zone(True))
finish(s, "s12.svg")

print("sketches:", sorted(p.name for p in OUT.glob("s*.svg")))
