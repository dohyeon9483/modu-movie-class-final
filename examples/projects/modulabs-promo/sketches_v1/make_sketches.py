# 스토리보드용 스케치 SVG 10장 (코드로 그림, 돈 드는 호출 없음)
# 실행: python sketches/make_sketches.py  (프로젝트 폴더에서)
from pathlib import Path

OUT = Path(__file__).parent
PAPER, INK, CORAL, GREY = '#F9FAFB', '#030712', '#F7585C', '#9AA0A6'
KR = "'Malgun Gothic','Noto Sans KR',sans-serif"
MONO = "'Consolas','IBM Plex Mono',monospace"


def t(s, x, y, size, col=INK, w=900, anchor='start', f=KR, op=1, ls=0):
    return (f'<text x="{x}" y="{y}" font-family="{f}" font-size="{size}" font-weight="{w}" '
            f'fill="{col}" text-anchor="{anchor}" opacity="{op}" letter-spacing="{ls}">{s}</text>')


def grid(col='#E5E7EB'):
    g = [f'<line x1="{x}" y1="0" x2="{x}" y2="1920" stroke="{col}" stroke-width="2"/>' for x in range(90, 1080, 150)]
    g += [f'<line x1="0" y1="{y}" x2="1080" y2="{y}" stroke="{col}" stroke-width="2"/>' for y in range(120, 1920, 150)]
    return ''.join(g)


def chrome(no, name, col=GREY):
    return t('MODULABS', 90, 130, 34, col, 700, f=MONO, ls=6) + t(f'{no:02d} / 10 · {name}', 990, 130, 34, col, 700, 'end', MONO, ls=2)


def slot(prev, cur, nxt, label, cur_size=230, cur_col=CORAL, base=INK):
    """고정된 «모두» + 아래 슬롯 창(위 · 아래로 지난 / 다음 이름이 흐리게)."""
    s = t('모두', 90, 760, 300, base)
    s += f'<rect x="70" y="830" width="940" height="330" fill="none" stroke="{base}" stroke-width="6"/>'
    s += t(prev, 110, 880, 120, base, op=.15)
    s += t(cur, 110, 1070, cur_size, cur_col)
    s += t(nxt, 110, 1240, 120, base, op=.15)
    s += f'<rect x="70" y="1172" width="220" height="56" fill="{base}"/>' + t(label, 86, 1213, 34, PAPER if base == INK else INK, 700, f=MONO, ls=3)
    return s


def svg(body, bg=PAPER):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 1920" width="1080" height="1920"><rect width="1080" height="1920" fill="{bg}"/>{body}</svg>'


S = {}
# S1 훅 — 모눈 종이 위로 박마다 한 낱말
S[1] = svg(grid() + chrome(1, 'HOOK') +
           t('연구하고', 90, 620, 190) + t('싶은 주제가', 90, 840, 190) + t('있다면,', 90, 1060, 190) +
           f'<rect x="90" y="1110" width="420" height="16" fill="{CORAL}"/>' +
           f'<rect x="560" y="1220" width="380" height="150" fill="{CORAL}" transform="rotate(-6 750 1295)"/>' +
           t('누구나', 750, 1335, 110, PAPER, anchor='middle') +
           t('↑ 박 0·1·2·3 에 한 낱말씩 «타닥» 도착 / 박 5 에 «누구나» 도장', 90, 1600, 36, GREY, 500))
# S2 «누구나» → «모두» : 세 글자가 두 글자로 접힘
S[2] = svg(grid() + chrome(2, '누구나 = 모두') +
           t('누구나', 90, 600, 200, INK, op=.18) +
           '<path d="M300 660 C 300 720, 300 720, 300 760" stroke="#9AA0A6" stroke-width="6" fill="none" marker-end="url(#a)"/>' +
           t('모두', 90, 1060, 380) +
           f'<rect x="70" y="1130" width="940" height="330" fill="none" stroke="{INK}" stroke-width="6" stroke-dasharray="24 16"/>' +
           t('▮', 110, 1330, 160, CORAL) +
           t('빈 슬롯 창이 박에 «딱» 열림, 커서 깜빡임', 90, 1600, 36, GREY, 500))
# S3 모두의 연구실 — 체크 세 줄
S[3] = svg(grid() + chrome(3, 'LAB') + slot('', '의 연구실', '모임', 'LAB') +
           ''.join(t(f'☑ {s}', 110, 1380 + i * 110, 70, INK, 700) for i, s in enumerate(['공간 무료 지원', 'GPU 무료 지원', '논문 지원 제도']))
           + t('함께하는 모두의 연구실, LAB', 110, 1760, 40, GREY, 500))
# S4 모두모임 — 세 낱말 도장
S[4] = svg(grid() + chrome(4, 'MOMOS') + slot('의 연구실', '모임', '팝', 'STUDY') +
           ''.join(f'<rect x="{90 + i * 320}" y="{1330 + (i % 2) * 40}" width="290" height="140" fill="{INK if i < 2 else CORAL}" transform="rotate({(-4, 3, -2)[i]} {235 + i * 320} 1400)"/>' + t(s, 235 + i * 320, 1430 + (i % 2) * 40, 64, PAPER, anchor='middle') for i, s in enumerate(['스터디', '북클럽', '챌린지!']))
           + t('함께 성장하는 즐거움, 모두모임', 110, 1700, 40, GREY, 500))
# S5 모두팝 — 낱말이 복사되어 퍼짐(공유)
S[5] = svg(grid() + chrome(5, 'SEMINAR') + slot('모임', '팝', '레터', 'AI/SW') +
           t('지식', 300, 1450, 110) + t('지식', 600, 1420, 110, INK, op=.45) + t('지식', 840, 1480, 110, INK, op=.2) +
           t('노하우', 300, 1620, 110) + t('노하우', 650, 1640, 110, INK, op=.45) +
           t('AI부터 SW까지, 지식과 노하우를 공유하는 세미나', 110, 1790, 38, GREY, 500))
# S6 모두레터 — 요일 줄, 월요일만 코랄
days = '월화수목금토일'
S[6] = svg(grid() + chrome(6, 'LETTER') + slot('팝', '레터', '콘', 'WEEKLY') +
           ''.join(f'<rect x="{90 + i * 132}" y="1340" width="116" height="116" fill="{CORAL if i == 0 else "none"}" stroke="{INK}" stroke-width="4"/>' + t(d, 148 + i * 132, 1422, 62, PAPER if i == 0 else INK, anchor='middle') for i, d in enumerate(days))
           + t('매주 월요일, 모두레터가 찾아갑니다', 110, 1580, 50, INK, 700)
           + t('↑ 일주일이 박마다 한 칸씩 지나가다 «월»에 멈춤', 110, 1700, 36, GREY, 500))
# S7 모두콘 — 행사 티켓
S[7] = svg(grid() + chrome(7, 'MODUCON') + slot('레터', '콘 2026', '', 'EVENT') +
           f'<rect x="90" y="1320" width="900" height="380" fill="{INK}"/>' +
           t('Deeper in AI', 130, 1430, 84, CORAL, 700, f=MONO) +
           t('12.12 (토) 10:00–18:00', 130, 1530, 56, PAPER, 700) + t('이화여대 ECC · 선착순무료', 130, 1620, 56, PAPER, 700) +
           f'<line x1="830" y1="1320" x2="830" y2="1700" stroke="{PAPER}" stroke-width="4" stroke-dasharray="14 12"/>')
# S8 숫자 — 같은 슬롯 창 안에서 숫자가 굴러 멈춤
S[8] = svg(chrome(8, 'NUMBERS', '#6B7280') +
           t('모두', 90, 760, 300, PAPER) +
           f'<rect x="70" y="830" width="940" height="330" fill="none" stroke="{PAPER}" stroke-width="6"/>' +
           t('9,212', 110, 880, 120, PAPER, op=.15) + t('10,212', 110, 1070, 230, CORAL) +
           t('커뮤니티 연구원', 110, 1270, 70, PAPER, 700) +
           ''.join(t(s, 110, 1420 + i * 90, 50, '#6B7280', 700) for i, s in enumerate(['스터디 활동 수 949', '탑티어 논문 100', 'AI / SW 졸업생 1,258'])) +
           t('2 박마다 다음 숫자 · 2026.12 홈페이지 기준', 110, 1780, 34, '#6B7280', 500), bg=INK)
# S9 모두의연구소 — 슬롯이 빠르게 돌다 착지
S[9] = svg(grid() + chrome(9, 'MODULABS') + slot('콘', '의연구소', '', 'OUR MISSION', 250) +
           t('Share Value,', 110, 1420, 110, INK, 700) + t('Grow Together', 110, 1550, 110, INK, 700) +
           t('지난 이름 전부(연구실 · 모임 · 팝 · 레터 · 콘)가 빠르게 스쳐 지나감', 110, 1720, 34, GREY, 500))
# S10 끝 — 조용히
S[10] = svg(chrome(10, 'END', '#6B7280') +
            t('모두의연구소', 540, 900, 160, PAPER, anchor='middle') +
            t('함께 지식을 공유하고 성장하는', 540, 1040, 50, '#9AA0A6', 500, 'middle') + t('연구 문화를 전파합니다', 540, 1110, 50, '#9AA0A6', 500, 'middle') +
            f'<rect x="240" y="1220" width="600" height="110" fill="{CORAL}"/>' + t('modulabs.co.kr', 540, 1295, 60, PAPER, 700, 'middle', MONO), bg=INK)

for n, body in S.items():
    (OUT / f's{n:02d}.svg').write_text(body, encoding='utf-8')
print('wrote', len(S))
