"""스토리보드용 스케치 12장(SVG, 1080×1920)을 코드로 그린다. 생성 API 없음.

    python make_sketches.py      → 같은 폴더에 s01.svg … s12.svg

칸 배치(모든 컷 공통)
  위 라벨 자리  y 110–250   «시각 · 장소 → 결과»
  왼쪽 HUD 자리 x 40–420, y 300–640  깨어 있는 시간 · 느끼는 피로 · 몸의 실제 피로
  그림 자리     y 660–1500
  자막 자리     y 1560–1770 (스토리보드가 자막을 이 위에 겹쳐 보여 준다)
"""
from pathlib import Path

W, H = 1080, 1920
HERE = Path(__file__).resolve().parent
FONT = "Malgun Gothic, Apple SD Gothic Neo, sans-serif"
ORANGE = "#f08a24"


def shade(hex_, f):
    h = hex_.lstrip("#")
    if len(h) == 3:
        h = "".join(ch * 2 for ch in h)
    r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    c = lambda v: max(0, min(255, int(v * f)))
    return f"#{c(r):02x}{c(g):02x}{c(b):02x}"


def t(x, y, s, size=36, fill="#fff", anchor="start", weight=700, extra=""):
    return (f'<text x="{x}" y="{y}" font-family="{FONT}" font-size="{size}" font-weight="{weight}" '
            f'fill="{fill}" text-anchor="{anchor}" {extra}>{s}</text>')


def cube(x, y, w, h, d, col):
    """로우폴리 블록: 앞면 + 윗면 + 옆면."""
    dx, dy = d, -d * 0.6
    return (f'<polygon points="{x},{y} {x + dx},{y + dy} {x + w + dx},{y + dy} {x + w},{y}" fill="{shade(col, 1.18)}"/>'
            f'<polygon points="{x + w},{y} {x + w + dx},{y + dy} {x + w + dx},{y + h + dy} {x + w},{y + h}" fill="{shade(col, .72)}"/>'
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{col}"/>')


def person(cx, by, s=1.0, shirt="#7d8a9c", mouth="line", arms="down", tilt=0, skin="#f1c7a0", pants="#3c4250"):
    """블록형 인물. cx: 가운데, by: 발바닥 y. mouth: line|yawn|talk, arms: down|up|lift|desk."""
    g = []
    u = lambda v: v * s
    # 다리
    g.append(cube(-u(34), -u(120), u(30), u(120), u(14), pants))
    g.append(cube(u(4), -u(120), u(30), u(120), u(14), pants))
    # 몸통
    g.append(cube(-u(48), -u(250), u(96), u(135), u(22), shirt))
    # 팔
    if arms == "down":
        g.append(cube(-u(74), -u(245), u(24), u(120), u(10), shirt))
        g.append(cube(u(50), -u(245), u(24), u(120), u(10), shirt))
    elif arms == "desk":
        g.append(cube(-u(74), -u(245), u(24), u(80), u(10), shirt))
        g.append(cube(u(50), -u(245), u(24), u(80), u(10), shirt))
    elif arms in ("up", "lift"):
        g.append(cube(-u(74), -u(370), u(24), u(130), u(10), shirt))
        g.append(cube(u(50), -u(370), u(24), u(130), u(10), shirt))
        g.append(cube(-u(74), -u(392), u(24), u(24), u(8), skin))
        g.append(cube(u(50), -u(392), u(24), u(24), u(8), skin))
    # 머리
    head = [cube(-u(40), -u(335), u(80), u(80), u(20), skin),
            f'<rect x="{-u(40)}" y="{-u(345)}" width="{u(80)}" height="{u(22)}" fill="#2b2b2b"/>',
            f'<rect x="{-u(24)}" y="{-u(305)}" width="{u(10)}" height="{u(8) if mouth != "yawn" else u(3)}" fill="#222"/>',
            f'<rect x="{u(12)}" y="{-u(305)}" width="{u(10)}" height="{u(8) if mouth != "yawn" else u(3)}" fill="#222"/>']
    if mouth == "yawn":
        head.append(f'<ellipse cx="{-u(2)}" cy="{-u(276)}" rx="{u(11)}" ry="{u(15)}" fill="#5a2020"/>')
    elif mouth == "talk":
        head.append(f'<rect x="{-u(12)}" y="{-u(282)}" width="{u(22)}" height="{u(9)}" fill="#5a2020"/>')
    else:
        head.append(f'<rect x="{-u(12)}" y="{-u(278)}" width="{u(22)}" height="{u(4)}" fill="#222"/>')
    g.append(f'<g transform="rotate({tilt} 0 {-u(260)})">{"".join(head)}</g>')
    return f'<g transform="translate({cx} {by})">{"".join(g)}</g>'


def label(text, bg="rgba(0,0,0,.55)"):
    if text is None:
        return (f'<rect x="90" y="110" width="900" height="130" rx="22" fill="none" stroke="#8a8f99" '
                f'stroke-width="4" stroke-dasharray="18 14"/>' + t(540, 190, "위 라벨 자리 — 이 장면은 없음", 36, "#8a8f99", "middle", 400))
    return (f'<rect x="90" y="110" width="900" height="130" rx="22" fill="{bg}"/>'
            + t(540, 192, text, 50, "#fff", "middle", 800)
            + t(110, 100, "위 라벨 «시각 · 장소 → 결과»", 24, "#8a8f99", "start", 700))


def hud(rows=None, note=None):
    """rows=(깨어 있는 시간, 느끼는 피로, 실제 피로 %) 또는 note 문자열. 둘 다 없으면 빈 자리."""
    box = 'x="40" y="300" width="400" height="340" rx="18"'
    if rows is None and note is None:
        return (f'<rect {box} fill="none" stroke="#8a8f99" stroke-width="4" stroke-dasharray="16 12"/>'
                + t(240, 480, "HUD 자리 — 없음", 32, "#8a8f99", "middle", 400))
    out = [f'<rect {box} fill="rgba(10,14,22,.72)" stroke="#fff" stroke-opacity=".25" stroke-width="3"/>',
           t(60, 340, "HUD", 24, "#9fb0c8", "start", 700),
           f'<rect x="330" y="314" width="96" height="36" rx="8" fill="#ffd34d"/>', t(378, 341, "상상", 24, "#222", "middle", 800)]
    if note is not None:
        out += [t(60, 400, "깨어 있는 시간", 26, "#cfd6e2", "start", 400),
                t(60, 470, "느끼는 피로", 26, "#cfd6e2", "start", 400),
                t(60, 540, "몸의 실제 피로", 26, "#cfd6e2", "start", 400),
                f'<rect x="56" y="560" width="368" height="64" rx="10" fill="#b4570c"/>',
                t(240, 603, note, 30, "#fff", "middle", 800)]
        return "".join(out)
    awake, felt, real = rows
    out += [t(60, 395, "깨어 있는 시간", 26, "#cfd6e2", "start", 400), t(420, 398, awake, 44, "#fff", "end", 800),
            t(60, 465, "느끼는 피로", 26, "#cfd6e2", "start", 400), t(420, 468, felt, 44, "#7ee0a0", "end", 800),
            t(60, 535, "몸의 실제 피로", 26, "#cfd6e2", "start", 400)]
    if real is None:
        out.append(t(420, 538, "값 정할 것", 32, "#ffb36b", "end", 800))
    else:
        out += [t(420, 538, f"{real} %", 44, "#ff6b6b", "end", 800),
                f'<rect x="60" y="560" width="360" height="26" rx="13" fill="#333a48"/>',
                f'<rect x="60" y="560" width="{360 * real / 100:.0f}" height="26" rx="13" fill="#e0453a"/>']
    out.append(t(60, 620, "실제 지표 아님", 22, "#9fb0c8", "start", 400))
    return "".join(out)


def caption_zone():
    return ('<rect x="80" y="1560" width="920" height="210" rx="20" fill="none" stroke="#8a8f99" '
            'stroke-width="4" stroke-dasharray="20 14"/>' + t(100, 1548, "자막 자리", 26, "#8a8f99", "start", 700))


def svg(bg, body, lab, hud_args=(None, None), no=0, extra_top=""):
    rows, note = hud_args
    foot = t(1040, 1880, f"#{no} · 스케치(구도 확인용)", 24, "#8a8f99", "end", 400)
    lab_svg = label(lab) if lab is not False else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">'
            f'{bg}{body}{extra_top}{lab_svg}{hud(rows, note)}{caption_zone()}{foot}</svg>')


def flat_bg(top, bottom, floor_y=1380, floor="#c9b79a"):
    return (f'<defs><linearGradient id="bg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{top}"/>'
            f'<stop offset="1" stop-color="{bottom}"/></linearGradient></defs><rect width="{W}" height="{H}" fill="url(#bg)"/>'
            f'<rect y="{floor_y}" width="{W}" height="{H - floor_y}" fill="{floor}"/>')


def desk(x, y, w=230, col="#b7c3d0"):
    return cube(x, y, w, 40, 40, col) + cube(x + 20, y + 40, 18, 110, 8, shade(col, .7)) + cube(x + w - 38, y + 40, 18, 110, 8, shade(col, .7))


def monitor(x, y, lit=False):
    return cube(x, y, 110, 75, 12, "#2c3340") + (f'<rect x="{x + 8}" y="{y + 8}" width="94" height="59" fill="#d8f0ff"/>' if lit else "")


def bubble(x, y, txt=None, dashed=False):
    st = 'fill="none" stroke="#555b66" stroke-width="5" stroke-dasharray="14 10"' if dashed else 'fill="#fff"'
    s = f'<rect x="{x - 75}" y="{y - 60}" width="150" height="100" rx="40" {st}/><polygon points="{x - 15},{y + 38} {x + 5},{y + 70} {x + 20},{y + 38}" {st if not dashed else "fill=\"none\""}/>'
    if txt:
        s += t(x, y + 12, txt, 52, "#5560a0", "middle", 800)
    elif dashed:
        s += t(x, y + 6, "(빈칸)", 26, "#555b66", "middle", 400)
    return s


def fact_tag(txt, col="#b4570c"):
    """사실 꼬리표 — 자막에 가리지 않게 라벨 아래 오른쪽(HUD 옆)."""
    return f'<rect x="460" y="290" width="590" height="62" rx="10" fill="{col}"/>' + t(755, 332, txt, 27, "#fff", "middle", 800)


# ---------------- 장면 ----------------
def office(yawn_all=True, hero_yawn=False, bubbles=False):
    b = flat_bg("#ffe7c7", "#f6d3a6", 1380, "#d9c3a0")
    b += '<rect x="560" y="700" width="420" height="260" fill="#cfe7ff" stroke="#fff" stroke-width="10"/>'  # 창문
    for x in (60, 410, 760):
        b += desk(x, 1240, 260)
        b += monitor(x + 70, 1165)
    b += person(170, 1395, 1.15, "#7d8a9c", "yawn" if yawn_all else "line", "desk", -12)
    b += person(870, 1395, 1.15, "#8a9c7d", "yawn" if yawn_all else "line", "desk", 10)
    b += person(540, 1395, 1.25, ORANGE, "yawn" if hero_yawn else "line", "up" if hero_yawn else "down", 0)
    b += t(540, 1450, "주인공(주황 셔츠)", 26, "#7a4a12", "middle", 700)
    if bubbles:
        b += bubble(230, 920, "zZ") + bubble(930, 920, "zZ") + bubble(560, 860, dashed=True)
    return b


def s01():
    body = office(True, False)
    title = ('<rect x="60" y="90" width="960" height="200" rx="26" fill="rgba(0,0,0,.6)"/>'
             + t(540, 175, "만약 이 세상에서", 64, "#fff", "middle", 900)
             + t(540, 258, "나만 피로를 못 느낀다면?", 64, "#ffd34d", "middle", 900)
             + t(80, 82, "큰 제목 두 줄(위 라벨 대신)", 24, "#7a4a12", "start", 700))
    return svg("", body, False, (None, None), 1, title)


def s02():
    return svg("", office(True, False, True), "PM 3:00 · 사무실 → 하품 0회", (("0 h", "0 %", 10), None), 2)


def s03():
    b = flat_bg("#141a2a", "#0b0f18", 1380, "#1a1f2b")
    b += '<polygon points="470,660 610,660 840,1400 240,1400" fill="#fff3c4" fill-opacity=".16"/>'  # 내 자리만 밝음(정적인 빛)
    b += '<rect x="500" y="650" width="80" height="22" fill="#fff3c4"/>'
    for x in (40, 800):
        b += desk(x, 1240, 230, "#2a3242") + monitor(x + 60, 1165)
    b += desk(400, 1240, 280, "#c8d3df") + monitor(560, 1165, True)
    for i in range(9):
        b += cube(420, 1200 - i * 46, 120, 40, 20, "#f4f4ee" if i % 2 else "#e6e6dc")
    b += person(620, 1395, 1.2, ORANGE, "line", "desk")
    b += t(480, 760, "서류 탑", 28, "#fff3c4", "middle", 700)
    return svg("", b, "PM 11:00 · 야근 → 남은 사람 1명", (("16 h", "0 %", 35), None), 3)


def s04():
    b = flat_bg("#1d2950", "#2e3c6a", 1380, "#a88d6c")
    b += '<rect x="640" y="690" width="320" height="260" fill="#0f1730" stroke="#d9d0c0" stroke-width="10"/>'
    b += '<circle cx="880" cy="760" r="38" fill="#f5efc8"/>' + t(800, 920, "AM 4:00", 36, "#f5efc8", "middle", 800)
    b += cube(80, 1180, 300, 150, 60, "#6e8fb0")  # 소파(옮겨지는 중)
    b += '<path d="M 230 1150 q 60 -90 150 -30" fill="none" stroke="#fff" stroke-width="6" stroke-dasharray="14 10"/>'
    b += cube(720, 1150, 180, 210, 40, "#b08a5a")  # 장
    b += cube(560, 1300, 90, 70, 30, "#d4b27a") + cube(570, 1240, 70, 60, 26, "#d4b27a")  # 상자
    b += person(470, 1400, 1.2, ORANGE, "line", "down")
    b += '<rect x="560" y="1050" width="12" height="340" fill="#8a6a40" transform="rotate(18 566 1220)"/>'  # 밀대
    for x, y in ((150, 1100), (930, 1080), (640, 1180)):
        b += t(x, y, "✓", 54, "#7ee0a0", "middle", 900)
    return svg("", b, "AM 4:00 · 집 → 정리 완료 100 %", (("21 h", "0 %", 50), None), 4)


def s05():
    b = flat_bg("#2a1838", "#401f4c", 1500, "#401f4c")
    b += ('<path d="M 300 1460 L 300 1250 Q 150 1200 170 1000 Q 190 720 520 690 Q 880 680 930 960 Q 960 1120 860 1220 '
          'L 860 1460 Z" fill="#f1c7a0" fill-opacity=".18" stroke="#f1c7a0" stroke-width="8"/>')
    b += '<path d="M 260 1010 Q 300 760 540 740 Q 820 740 860 980 Q 860 1140 700 1170 Q 520 1200 360 1150 Q 250 1110 260 1010 Z" fill="#f4a6b8" fill-opacity=".35" stroke="#f4a6b8" stroke-width="6"/>'
    import random
    rnd = random.Random(5)
    for i in range(34):  # 쌓이는 분자(아래부터)
        x = 330 + (i % 10) * 46 + rnd.randint(-6, 6)
        y = 1130 - (i // 10) * 44 + rnd.randint(-6, 6)
        b += f'<circle cx="{x}" cy="{y}" r="19" fill="#ffd34d" stroke="#b48a1c" stroke-width="3"/>'
    b += '<path d="M 450 900 l 0 -50 m -20 20 l 20 -20 l 20 20" stroke="#ffd34d" stroke-width="6" fill="none"/>'
    b += t(560, 880, "쌓이는 중", 30, "#ffd34d", "start", 700)
    b += cube(720, 820, 120, 70, 24, "#e0453a") + t(780, 868, "졸림", 30, "#fff", "middle", 800)
    b += '<path d="M 660 1000 Q 700 960 720 930" stroke="#cfd6e2" stroke-width="8" fill="none"/>'
    b += '<path d="M 740 905 Q 760 880 770 892" stroke="#cfd6e2" stroke-width="8" fill="none"/>'
    b += t(735, 930, "✕", 44, "#ff6b6b", "middle", 900) + t(790, 1000, "배선 끊김", 28, "#ff9a9a", "start", 700)
    b += fact_tag("사실: 확인 필요(아데노신)", "#b4570c")
    return svg("", b, "뇌 속 · 아데노신 → 쌓이는 중", (None, "확인 필요"), 5)


def s06():
    b = flat_bg("#e3ecf5", "#c8d6e6", 1380, "#9aa9b8")
    b += cube(170, 1220, 740, 50, 60, "#7a6a58")  # 회의 탁자
    b += person(300, 1395, 1.15, ORANGE, "talk", "desk")
    b += person(780, 1395, 1.15, "#7d8a9c", "line", "desk", 14)
    b += t(860, 980, "?", 90, "#2f6fd6", "middle", 900)
    # 0.5초 꺼짐 — 어둡게 덮이는 한 칸을 오른쪽 위 작은 그림으로
    b += '<rect x="560" y="660" width="420" height="250" rx="14" fill="#0b0d12" fill-opacity=".9"/>'
    b += t(770, 760, "0.5초 꺼짐", 40, "#cfd6e2", "middle", 800) + t(770, 815, "화면 전체가 까맣게", 28, "#9aa0aa", "middle", 400)
    b += t(770, 870, "번쩍임 없음 · 어둡게만", 26, "#ffb36b", "middle", 700)
    b += fact_tag("사실: 확인 필요(마이크로 수면)", "#b4570c")
    return svg("", b, "DAY 2 · 회의 → 0.5초 꺼짐", (("32 h", "0 %", 65), None), 6)


def s07():
    b = flat_bg("#e9fbf1", "#c9eedb", 1380, "#a7c9b6")
    for i in range(4):
        b += cube(520 + i * 130, 700, 110, 300, 20, ["#f2c14e", "#5ab0e0", "#e07a5a", "#8fd17a"][i])
    b += cube(80, 1190, 920, 70, 50, "#e8e8e8")  # 계산대
    b += person(290, 1395, 1.15, ORANGE, "talk", "desk")
    b += person(820, 1180, 1.0, "#2f8f6a", "line", "desk", -10)
    b += t(900, 760, "…?", 60, "#2f6fd6", "middle", 900)
    b += '<rect x="430" y="920" width="230" height="250" fill="#fff" stroke="#bbb" stroke-width="4"/>'
    for i in range(3):
        b += t(460, 980 + i * 70, "₩ ????", 32, "#444", "start", 700) + t(640, 985 + i * 70, "✕", 44, "#e0453a", "end", 900)
    b += fact_tag("음주 비교: 확인 필요(원 연구 찾기)", "#b4570c")
    return svg("", b, "DAY 2 · 편의점 → 계산 3번 틀림", (None, "확인 필요"), 7)


def s08():
    b = flat_bg("#ffe1d6", "#f3c3b3", 1380, "#5a5a66")
    b += cube(260, 760, 560, 24, 10, "#555555")  # 바벨
    b += cube(200, 700, 60, 150, 20, "#222") + cube(820, 700, 60, 150, 20, "#222")
    b += person(540, 1395, 1.3, ORANGE, "line", "lift")
    b += t(900, 1050, "200", 96, "#e0453a", "middle", 900) + t(900, 1100, "회째", 30, "#7a2a20", "middle", 700)
    # 팔 단면
    b += '<circle cx="180" cy="1100" r="120" fill="#f4a6a0" stroke="#7a2a20" stroke-width="6"/>'
    b += '<path d="M 120 1060 l 40 30 l -10 30 M 210 1040 l -20 50 l 30 20 M 160 1160 l 50 -20" stroke="#7a2a20" stroke-width="5" fill="none"/>'
    b += t(180, 1260, "팔 단면 · 가는 금", 26, "#7a2a20", "middle", 700)
    b += fact_tag("사실: 확인 필요(통증 신호의 보호 역할)", "#b4570c")
    return svg("", b, "DAY 3 · 헬스장 → 같은 무게 200회", (("—", "0 %", None), None), 8)


def s09():
    b = flat_bg("#9aa7b5", "#6f7c8c", 1380, "#4c5560")
    for x in (60, 820):
        b += cube(x, 760, 200, 620, 40, "#5e6977")
    b += person(540, 1395, 1.2, ORANGE, "line", "down", 8)
    # 깜빡임이 점점 길어지는 필름 띠(어두운 칸 = 꺼짐)
    widths = [(0, 0), (1, 0), (0, 0), (1, 1), (0, 0), (1, 1), (1, 1), (1, 1)]
    for i, (dark, _) in enumerate(widths):
        x = 470 + i * 64
        b += f'<rect x="{x}" y="680" width="56" height="90" rx="6" fill="{"#0b0d12" if dark else "#dfe6ee"}"/>'
    b += t(725, 810, "꺼짐이 점점 길어짐 → 마지막 정지", 26, "#fff", "middle", 700)
    b += '<rect x="470" y="830" width="500" height="54" rx="8" fill="#0b0d12" fill-opacity=".85"/>' + t(720, 867, "어둡게만 · 번쩍임 없음", 26, "#ffb36b", "middle", 700)
    b += fact_tag("반전: 피로 = 경고등", "#e0453a")
    return svg("", b, "DAY 4 · 거리 → 꺼짐 3초", (("100 h", "0 %", 95), None), 9)


def s10():
    b = flat_bg("#1a1d24", "#101217", 1500, "#101217")
    b += '<path d="M 120 1350 Q 540 700 960 1350 Z" fill="#232733" stroke="#3a4050" stroke-width="8"/>'
    b += '<circle cx="360" cy="1180" r="120" fill="none" stroke="#cfd6e2" stroke-width="8"/><line x1="360" y1="1180" x2="430" y2="1100" stroke="#ff6b6b" stroke-width="8"/>'
    b += '<circle cx="720" cy="1180" r="120" fill="none" stroke="#cfd6e2" stroke-width="8"/><line x1="720" y1="1180" x2="650" y2="1110" stroke="#ff6b6b" stroke-width="8"/>'
    for i, x in enumerate((420, 500, 580, 660)):
        b += f'<rect x="{x}" y="960" width="60" height="50" rx="8" fill="none" stroke="#5a6070" stroke-width="5" stroke-dasharray="8 6"/>'
    b += t(540, 940, "경고등 자리 — 모두 비어 있음(안 켜짐)", 28, "#9aa0aa", "middle", 700)
    b += fact_tag("사실: 확인 필요(선천성 무통증)", "#b4570c")
    return svg("", b, "실제 · 무통증", (None, "확인 필요"), 10)


def s11():
    b = f'<rect width="{W}" height="{H}" fill="#000"/>'
    b += t(540, 900, "여기까지는 상상입니다.", 60, "#fff", "middle", 800)
    b += t(540, 1010, "실제로 ○○", 56, "#fff", "middle", 800)
    b += '<rect x="250" y="1050" width="580" height="60" rx="10" fill="#b4570c"/>' + t(540, 1091, "○○ = 확인 필요(확인된 숫자 1~2개)", 28, "#fff", "middle", 800)
    b += t(540, 1220, "따라 하지 마세요.", 60, "#ffd34d", "middle", 900)
    return svg("", b, None, (None, None), 11)


def s12():
    return svg("", office(True, True), "PM 3:00 · 사무실", (None, None), 12)


if __name__ == "__main__":
    for i, f in enumerate((s01, s02, s03, s04, s05, s06, s07, s08, s09, s10, s11, s12), 1):
        (HERE / f"s{i:02d}.svg").write_text(f(), encoding="utf-8")
    print("sketches: s01.svg … s12.svg")
