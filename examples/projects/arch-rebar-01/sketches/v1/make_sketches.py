"""arch-rebar-01 스토리보드 구도 스케치(SVG, 과금 없음). 실행: python make_sketches.py"""
from pathlib import Path

W, H = 1080, 1920
OUT = Path(__file__).parent
FONT = "font-family='Pretendard, Malgun Gothic, sans-serif' font-weight='900'"


def svg(body):
    return (f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 {W} {H}'>"
            f"<defs><marker id='ar' markerWidth='8' markerHeight='8' refX='4' refY='4' orient='auto'>"
            f"<path d='M0,0 L8,4 L0,8 z' fill='context-stroke'/></marker></defs>"
            f"<rect width='{W}' height='{H}' fill='#d9dcdf'/>{body}</svg>")


def tag(txt, y=90):
    return (f"<rect x='40' y='{y-50}' width='{len(txt)*30+40}' height='70' rx='10' fill='#222' opacity='.8'/>"
            f"<text x='60' y='{y}' font-size='40' fill='#fff' {FONT}>{txt}</text>")


def big(txt, y, size=200, color='#111'):
    return (f"<text x='540' y='{y+40}' font-size='{size*1.25}' text-anchor='middle' fill='none' stroke='{color}' "
            f"stroke-width='3' opacity='.35' {FONT}>{txt}</text>"
            f"<text x='540' y='{y}' font-size='{size}' text-anchor='middle' fill='{color}' stroke='#fff' "
            f"stroke-width='10' paint-order='stroke' {FONT}>{txt}</text>")


def beam(y=900, h=260, sag=0, xray=False):
    op = ".45" if xray else "1"
    d = (f"M80,{y} Q540,{y+sag} 1000,{y} L1000,{y+h} Q540,{y+h+sag} 80,{y+h} Z")
    s = (f"<rect x='40' y='{y+h}' width='90' height='700' fill='#a9adb1'/>"
         f"<rect x='950' y='{y+h}' width='90' height='700' fill='#a9adb1'/>"
         f"<path d='{d}' fill='#9a9ea3' stroke='#555' stroke-width='6' opacity='{op}'/>")
    return s


def arrow(x1, y1, x2, y2, c, w=16):
    return f"<line x1='{x1}' y1='{y1}' x2='{x2}' y2='{y2}' stroke='{c}' stroke-width='{w}' marker-end='url(#ar)'/>"


def caption(t):
    return (f"<rect x='60' y='1560' width='960' height='150' rx='20' fill='#000' opacity='.55'/>"
            f"<text x='540' y='1655' font-size='50' text-anchor='middle' fill='#fff' {FONT}>{t}</text>")


s1 = svg(tag("클립 A · 느린 밀어넣기") + beam(1000) + big("왜 철근?", 600)
         + "".join(arrow(x, 760, x, 960, '#e11', 18) for x in (300, 540, 780))
         + caption("콘크리트는 돌처럼 단단한데, 왜…"))

crack = "M560,1240 L530,1180 L575,1130 L540,1070 L565,1030"
s2 = svg(tag("클립 B · 고정 카메라") + beam(900, sag=60)
         + arrow(150, 860, 470, 860, '#1b6fe0') + arrow(930, 860, 610, 860, '#1b6fe0')
         + arrow(470, 1260, 150, 1260, '#e11') + arrow(610, 1260, 930, 1260, '#e11')
         + f"<text x='540' y='840' font-size='60' text-anchor='middle' fill='#1b6fe0' {FONT}>누름</text>"
         + f"<text x='540' y='1340' font-size='60' text-anchor='middle' fill='#e11' {FONT}>당김</text>"
         + f"<path d='{crack}' fill='none' stroke='#111' stroke-width='10'/>"
         + big("빠직", 560, 170, '#e11') + caption("…당기는 힘엔 약하거든요."))

bars = "".join(f"<line x1='110' y1='{y}' x2='970' y2='{y}' stroke='#f08a1c' stroke-width='22'/>"
               f"<circle cx='{x}' cy='{y}' r='0'/>" for y, x in ((1100, 0), (1130, 0)))
s3 = svg(tag("클립 C 앞 · X-ray") + beam(900, xray=True) + bars
         + "<rect x='60' y='1060' width='960' height='8' fill='#5ff' opacity='.9'/>"
         + "<rect x='60' y='880' width='960' height='180' fill='#5ff' opacity='.12'/>"
         + arrow(300, 1250, 300, 1140, '#e11') + arrow(780, 1250, 780, 1140, '#e11')
         + f"<text x='540' y='1220' font-size='56' text-anchor='middle' fill='#f08a1c' {FONT}>철근</text>"
         + big("아래쪽에", 620, 160) + caption("그래서 당겨지는 아래쪽에 철근을."))

s4 = svg(tag("클립 C 뒤 · 버팀") + beam(1000)
         + "".join(arrow(x, 820, x, 970, '#e11', 18) for x in (380, 700))
         + f"<text x='280' y='560' font-size='90' text-anchor='middle' fill='#555' {FONT}>누름=</text>"
         + f"<text x='280' y='680' font-size='90' text-anchor='middle' fill='#555' {FONT}>콘크리트</text>"
         + f"<text x='800' y='560' font-size='90' text-anchor='middle' fill='#f08a1c' {FONT}>당김=</text>"
         + f"<text x='800' y='680' font-size='90' text-anchor='middle' fill='#f08a1c' {FONT}>철근</text>"
         + big("철근콘크리트", 400, 130) + caption("누르는 건 콘크리트가, 당기는 건 철근이."))

for i, s in enumerate((s1, s2, s3, s4), 1):
    (OUT / f"s0{i}.svg").write_text(s, encoding="utf-8")
print("ok")
