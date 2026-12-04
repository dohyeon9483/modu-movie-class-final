"""arch-rebar-01 v2 구도 스케치(SVG, 과금 없음) — 레퍼런스 문법: 회색 콘크리트 + 빨강 하나 + 흰 큰 낱말 + 어절 자막(63 %).
실행: python make_sketches.py   (앞 판: v1/)"""
from pathlib import Path

W, H = 1080, 1920
OUT = Path(__file__).parent
F = "font-family='Pretendard, Malgun Gothic, sans-serif' font-weight='900'"
RED = "#e3262b"


def svg(body, tag):
    return (f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 {W} {H}'>"
            "<defs><marker id='ar' markerWidth='6' markerHeight='6' refX='3' refY='3' orient='auto'>"
            "<path d='M0,0 L6,3 L0,6 z' fill='context-stroke'/></marker>"
            "<filter id='glow'><feGaussianBlur stdDeviation='6' result='b'/><feMerge><feMergeNode in='b'/><feMergeNode in='SourceGraphic'/></feMerge></filter>"
            "<linearGradient id='sky' x1='0' y1='0' x2='0' y2='1'><stop offset='0' stop-color='#f4f5f6'/><stop offset='1' stop-color='#cfd3d6'/></linearGradient></defs>"
            f"<rect width='{W}' height='{H}' fill='url(#sky)'/>{body}"
            f"<rect x='30' y='30' width='{len(tag)*26+40}' height='60' rx='8' fill='#222' opacity='.75'/>"
            f"<text x='50' y='72' font-size='34' fill='#fff' {F}>{tag}</text>"
            "<text x='1010' y='1870' font-size='28' fill='#888' text-anchor='end'>스케치 · 그림 아님</text></svg>")


def cap(word):  # 어절 자막 — 63 % 높이
    return (f"<text x='540' y='1225' font-size='58' text-anchor='middle' fill='#fff' stroke='#111' "
            f"stroke-width='3' paint-order='stroke' {F}>{word}</text>")


def big(lines, y=820, size=150):
    out = ""
    for i, t in enumerate(lines):
        yy = y + i * size * 1.15
        sp = " ".join(t)
        out += (f"<text x='540' y='{yy+30}' font-size='{size*1.3}' text-anchor='middle' fill='none' stroke='#fff' "
                f"stroke-width='2.5' opacity='.55' {F}>{sp}</text>"
                f"<text x='540' y='{yy}' font-size='{size}' text-anchor='middle' fill='#fff' "
                f"style='filter:drop-shadow(0 6px 10px rgba(0,0,0,.45))' {F}>{sp}</text>")
    return out


def label(x, y, t):
    w = len(t) * 40 + 36
    return (f"<rect x='{x}' y='{y}' width='{w}' height='64' rx='6' fill='{RED}'/>"
            f"<text x='{x+18}' y='{y+46}' font-size='40' fill='#fff' {F}>{t}</text>")


def arrow(x1, y1, x2, y2, c=RED, w=14):
    return f"<line x1='{x1}' y1='{y1}' x2='{x2}' y2='{y2}' stroke='{c}' stroke-width='{w}' marker-end='url(#ar)'/>"


def conc(x, y, w, h, op=1):
    return f"<rect x='{x}' y='{y}' width='{w}' height='{h}' fill='#a7abaf' stroke='#7d8186' stroke-width='4' opacity='{op}'/>"


def frame_building():  # 골조 전경
    s = ""
    for fl in range(7):
        y = 420 + fl * 190
        s += conc(140, y, 800, 34)
        for x in (140, 400, 660, 910):
            s += conc(x, y + 34, 30, 156)
    return s


def section(beam_y=900, sag=0, op=1):  # 단면: 기둥 두 개 + 보 + 위아래 층
    d = f"M120,{beam_y} Q540,{beam_y+sag} 960,{beam_y} L960,{beam_y+120} Q540,{beam_y+120+sag} 120,{beam_y+120} Z"
    return (conc(0, 300, 1080, 60) + conc(0, 1560, 1080, 60) + conc(60, 360, 70, 1200) + conc(950, 360, 70, 1200)
            + f"<path d='{d}' fill='#a7abaf' stroke='#7d8186' stroke-width='4' opacity='{op}'/>")


def rings(cx, cy):
    return "".join(f"<ellipse cx='{cx}' cy='{cy}' rx='{r}' ry='{r*.22}' fill='none' stroke='{RED}' stroke-width='12' opacity='{o}' filter='url(#glow)'/>"
                   for r, o in ((120, 1), (220, .75), (330, .5)))


def crack(x, y, up=180):
    return (f"<path d='M{x},{y} l-25,-{up*.3} l35,-{up*.25} l-20,-{up*.25} l30,-{up*.2} M{x+10},{y-up*.55} l60,-40' "
            f"fill='none' stroke='{RED}' stroke-width='9' filter='url(#glow)'/>")


def ball(cx, cy):
    return f"<circle cx='{cx}' cy='{cy}' r='70' fill='#6e7275'/><circle cx='{cx-22}' cy='{cy-22}' r='18' fill='#9a9ea2'/>"


S = {}
S[1] = svg(frame_building() + f"<rect x='395' y='795' width='300' height='60' fill='none' stroke='{RED}' stroke-width='8'/>"
           + cap("위에서"), "1 · 0.0–1.2 · 클립 A-1 · 골조 밀어 들어감")
S[2] = svg(section() + ball(540, 760) + rings(540, 900) + crack(540, 1020, 120)
           + big(["누름"], 560) + cap("아래에서"), "2 · 1.2–2.8 · 클립 A-2 · 쇠공 → 원 → 금")
S[3] = svg(section(860, 70) + arrow(200, 830, 470, 830, "#fff") + arrow(880, 830, 610, 830, "#fff")
           + arrow(470, 1060, 200, 1060) + arrow(610, 1060, 880, 1060)
           + label(150, 720, "압축") + label(760, 1090, "인장") + big(["휨"], 640, 190) + cap("당겨지거든요."),
           "3 · 2.8–5.0 · 클립 A-3 · 고정 · 화살표+라벨")
cyl = lambda x, h=520: f"<rect x='{x}' y='{1400-h}' width='200' height='{h}' rx='14' fill='#a7abaf' stroke='#7d8186' stroke-width='4'/>"
S[4] = svg(conc(0, 1400, 1080, 520) + cyl(220) + cyl(660) + conc(190, 760, 260, 50) + arrow(320, 560, 320, 740)
           + label(220, 470, "누르기") + cap("누르는"), "4 · 5.0–6.4 · 클립 B-1 · 시편 두 개")


def gauge(cx, cy, frac, t):
    import math
    a = math.pi * (1 - frac)
    x2, y2 = cx + 150 * math.cos(a), cy - 150 * math.sin(a)
    return (f"<path d='M{cx-180},{cy} A180,180 0 0 1 {cx+180},{cy}' fill='none' stroke='{RED}' stroke-width='30'/>"
            f"<line x1='{cx}' y1='{cy}' x2='{x2:.0f}' y2='{y2:.0f}' stroke='#222' stroke-width='12'/>"
            f"<circle cx='{cx}' cy='{cy}' r='16' fill='#222'/>" + label(cx - 80, cy + 30, t))


S[5] = svg(conc(0, 1400, 1080, 520) + cyl(220) + f"<rect x='660' y='880' width='200' height='230' rx='14' fill='#a7abaf'/>"
           f"<rect x='660' y='1160' width='200' height='240' rx='14' fill='#a7abaf'/>" + crack(760, 1150, 60)
           + gauge(320, 640, .95, "누르기") + gauge(760, 640, .12, "당기기") + cap("약합니다."),
           "5 · 6.4–8.0 · 클립 B-2 · 계기판 두 개(숫자 없음)")
S[6] = svg(conc(0, 0, 1080, 760) + crack(540, 740, 600) + crack(380, 740, 300) + crack(720, 740, 380)
           + f"<line x1='600' y1='520' x2='780' y2='420' stroke='{RED}' stroke-width='4' stroke-dasharray='10 8'/>"
           + label(700, 340, "인장 균열") + cap("그래서"), "6 · 8.0–10.0 · 클립 B-3 · 보 아랫면 가까이")
bars = "".join(f"<line x1='130' y1='{y}' x2='950' y2='{y}' stroke='{RED}' stroke-width='18' filter='url(#glow)'/>" for y in (990, 1010))
S[7] = svg(section(900, 0, .4) + bars + "<rect x='120' y='960' width='840' height='6' fill='#fff' opacity='.9'/>"
           + f"<line x1='990' y1='900' x2='990' y2='1000' stroke='{RED}' stroke-width='5'/><line x1='975' y1='900' x2='1005' y2='900' stroke='{RED}' stroke-width='5'/><line x1='975' y1='1000' x2='1005' y2='1000' stroke='{RED}' stroke-width='5'/>"
           + label(560, 1060, "철근 — 아래쪽") + big(["철근"], 640, 170) + cap("아래쪽에"), "7 · 10.0–11.6 · 클립 C-1 · 반투명 보 + 철근")
path = (f"<path d='M540,1010 L130,1010 L95,1010 L95,1500 M540,1010 L950,1010 L985,1010 L985,1500' fill='none' stroke='{RED}' "
        f"stroke-width='10' filter='url(#glow)' marker-end='url(#ar)'/>")
S[8] = svg(section(900, 0) + ball(540, 760) + rings(540, 900) + path + cap("콘크리트가,"), "8 · 11.6–13.0 · 클립 C-2 · 버팀 → 경로선")
S[9] = svg(frame_building() + big(["철근", "콘크리트"], 700, 160) + cap("철근이."), "9 · 13.0–15.0 · 클립 C-3 · 뒤로 빠짐 + 큰 낱말")

for i, s in S.items():
    (OUT / f"s{i:02d}.svg").write_text(s, encoding="utf-8")
print("ok", len(S))
