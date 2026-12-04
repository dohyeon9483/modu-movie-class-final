# 스토리보드 v2 스케치 SVG 20장 (코드로 그림, 돈 드는 호출 없음). 앞 판: sketches_v1/
# 실행: python sketches/make_sketches.py  (프로젝트 폴더에서)
from pathlib import Path

OUT = Path(__file__).parent
PAPER, INK, CORAL, GREY, DIM = '#F9FAFB', '#030712', '#F7585C', '#9AA0A6', '#6B7280'
KR = "'Malgun Gothic','Noto Sans KR',sans-serif"
MONO = "'Consolas','IBM Plex Mono',monospace"
N = 20


def t(s, x, y, size, col=INK, w=900, anchor='start', f=KR, op=1, ls=0, rot=0):
    tr = f' transform="rotate({rot} {x} {y})"' if rot else ''
    return (f'<text x="{x}" y="{y}" font-family="{f}" font-size="{size}" font-weight="{w}" fill="{col}" '
            f'text-anchor="{anchor}" opacity="{op}" letter-spacing="{ls}"{tr}>{s}</text>')


def rect(x, y, w, h, fill='none', stroke=None, sw=6, rot=0, dash=''):
    st = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ''
    d = f' stroke-dasharray="{dash}"' if dash else ''
    tr = f' transform="rotate({rot} {x + w / 2} {y + h / 2})"' if rot else ''
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}"{st}{d}{tr}/>'


def grid(col='#E5E7EB'):
    g = [f'<line x1="{x}" y1="0" x2="{x}" y2="1920" stroke="{col}" stroke-width="2"/>' for x in range(90, 1080, 150)]
    g += [f'<line x1="0" y1="{y}" x2="1080" y2="{y}" stroke="{col}" stroke-width="2"/>' for y in range(120, 1920, 150)]
    return ''.join(g)


def chrome(no, name, col=GREY):
    return t('MODULABS', 90, 130, 34, col, 700, f=MONO, ls=6) + t(f'{no:02d} / {N} · {name}', 990, 130, 34, col, 700, 'end', MONO, ls=2)


def note(s, y=1820, col=GREY):
    return t(s, 90, y, 34, col, 500)


def slot(prev, cur, nxt, label, cur_size=230, base=INK):
    s = t('모두', 90, 760, 300, base)
    s += rect(70, 830, 940, 330, stroke=base)
    s += t(prev, 110, 880, 120, base, op=.15) + t(cur, 110, 1070, cur_size, CORAL) + t(nxt, 110, 1240, 120, base, op=.15)
    s += rect(70, 1172, 40 + 24 * len(label), 56, base) + t(label, 86, 1213, 34, PAPER if base == INK else INK, 700, f=MONO, ls=3)
    return s


def svg(body, bg=PAPER):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 1920" width="1080" height="1920"><rect width="1080" height="1920" fill="{bg}"/>{body}</svg>'


def paper(no, name, body):
    return svg(grid() + chrome(no, name) + body)


def ink(no, name, body):
    return svg(chrome(no, name, DIM) + body, INK)


S = {}
S[1] = paper(1, 'HOOK', t('연구하고 싶은', 90, 760, 150) + t('주제가', 90, 960, 150) + t('있다면,', 90, 1160, 150) +
             rect(90, 1200, 420, 16, CORAL) + note('박마다 한 줄씩 «타닥» 도착'))
S[2] = svg(t('누구나', 540, 1080, 330, PAPER, anchor='middle', rot=-5) + note('코랄 판 전체 + 도장 «쾅» (한 박 머묾)', col=PAPER), CORAL)
S[3] = paper(3, '누구나 = 모두', t('누구나', 90, 600, 200, INK, op=.18) + t('모두', 90, 1060, 380) +
             rect(70, 1130, 940, 330, stroke=INK, dash='24 16') + t('▮', 110, 1330, 160, CORAL) + note('세 글자가 두 글자로 접힘 → 슬롯 창 «딱»'))
S[4] = paper(4, 'LAB', slot('', '의 연구실', '모임', 'LAB') +
             ''.join(t(f'☑ {s}', 110, 1380 + i * 110, 70, INK, 700) for i, s in enumerate(['공간 무료 지원', 'GPU 무료 지원', '논문 지원 제도'])) + note('체크 셋이 반 박마다'))
S[5] = paper(5, 'FREE · SAFE', t('하고 싶은 연구를', 540, 760, 100, anchor='middle') + t('자유롭게', 540, 980, 220, CORAL, anchor='middle') +
             t('하는,', 540, 1130, 100, anchor='middle') + rect(110, 1240, 860, 300, stroke=INK, sw=14) +
             t('안전한 실험실', 540, 1430, 120, anchor='middle') + note('마지막 박에 네모 테두리가 «닫힘»'))
S[6] = paper(6, 'MOMOS', slot('의 연구실', '모임', '팝', 'STUDY') +
             ''.join(rect(90 + i * 320, 1330 + (i % 2) * 40, 290, 140, INK if i < 2 else CORAL, rot=(-4, 3, -2)[i]) +
                     t(s, 235 + i * 320, 1430 + (i % 2) * 40, 64, PAPER, anchor='middle') for i, s in enumerate(['스터디', '북클럽', '챌린지!'])))
names = ['CUDA Learning Group', 'Agent Memory Club', 'Vibe &amp; Build', 'RSI 에이전트 스터디', '인실리코 실습모임', 'ADP 코드 아카이브']
S[7] = paper(7, 'ANY TOPIC', ''.join(t(n, 90, 330 + i * 150, 70, INK, 700, op=.25 + .1 * i) for i, n in enumerate(names)) +
             rect(60, 1260, 960, 300, CORAL) + t('어떤 주제든', 540, 1390, 130, PAPER, anchor='middle') + t('환영!', 540, 1530, 130, PAPER, anchor='middle') +
             note('실제 모임 이름이 위로 빠르게 흐르다 코랄 띠에 멈춤'))
S[8] = paper(8, 'SEMINAR', slot('모임', '팝', '레터', 'AI/SW') +
             t('지식', 300, 1450, 110) + t('지식', 600, 1420, 110, op=.45) + t('지식', 840, 1480, 110, op=.2) +
             t('노하우', 300, 1620, 110) + t('노하우', 650, 1640, 110, op=.45) + note('박마다 복사되며 퍼짐 = 공유'))
days = '월화수목금토일'
S[9] = paper(9, 'LETTER', slot('팝', '레터', '콘', 'WEEKLY') +
             ''.join(rect(90 + i * 132, 1340, 116, 116, CORAL if i == 0 else 'none', INK, 4) +
                     t(d, 148 + i * 132, 1422, 62, PAPER if i == 0 else INK, anchor='middle') for i, d in enumerate(days)) +
             t('매주 월요일', 110, 1580, 60, INK, 700))
S[10] = paper(10, 'MODUCON', slot('레터', '콘 2026', '', 'EVENT') + rect(90, 1320, 900, 380, INK) +
              t('Deeper in AI', 130, 1430, 84, CORAL, 700, f=MONO) + t('12.12 (토) 10:00–18:00', 130, 1530, 56, PAPER, 700) +
              t('이화여대 ECC · 선착순무료', 130, 1620, 56, PAPER, 700))
S[11] = ink(11, 'VALUE', t('경', 330, 760, 300, DIM, anchor='middle', rot=-8) + t('쟁', 750, 760, 300, DIM, anchor='middle', rot=8) +
            '<line x1="150" y1="680" x2="930" y2="680" stroke="#F7585C" stroke-width="18"/>' +
            t('이 아닌', 540, 960, 80, PAPER, 700, 'middle') + t('상생', 540, 1300, 360, PAPER, anchor='middle') +
            t('의 힘', 540, 1470, 110, CORAL, anchor='middle') + note('마주 보던 경·쟁이 박에 부딪힘 → 줄 그어짐 → 상생이 나란히', col=DIM))
S[12] = paper(12, 'FLIPPED', t('거꾸로', 540, 640, 230, CORAL, anchor='middle', rot=180) + t('거꾸로 학습', 540, 1080, 170, anchor='middle') +
              t('국내 최초 · 2017', 540, 1250, 70, INK, 700, 'middle') + t('풀잎스쿨 (Flipped School)', 540, 1360, 64, GREY, 700, 'middle', MONO) +
              note('뒤집힌 글자가 박에 맞춰 반 바퀴 돌아 바로 섬'))
lines = ''.join(rect(110, 380 + i * 34, 860 - (i * 53 % 200), 14, '#D1D5DB') for i, _ in enumerate(range(14)))
S[13] = paper(13, 'AIFFEL', lines + t('논문 속 AI 기술이,', 90, 1060, 110) + rect(90, 1160, 900, 260, CORAL) +
              t('내가 만든', 130, 1270, 110, PAPER) + t('결과물이 됩니다.', 130, 1390, 100, PAPER) + note('논문 줄글이 박에 접혀 코랄 덩어리 하나가 됨'))
confs = ['NeurIPS', 'ICML', 'ICLR', 'CVPR', 'ICCV', 'MICCAI', 'ACL', 'Interspeech']
S[14] = ink(14, 'PAPERS', ''.join(t(c, 90 + (i % 2) * 480, 520 + (i // 2) * 230, 120, CORAL if i == 0 else PAPER, 700, f=MONO, op=1 if i < 6 else .5) for i, c in enumerate(confs)) +
            t('아이펠 수료생의 연구 결과물', 90, 1530, 54, PAPER, 700) + t('모두의연구소 LAB 논문', 90, 1600, 54, PAPER, 700) + t('워크숍 포함', 90, 1680, 40, DIM, 500) + note('반 박마다 학회 이름 하나씩 찍힘', col=DIM))
S[15] = paper(15, 'TECH FOR IMPACT', t('게임으로 재난 상황 대처법을 배울 수 있을까?', 90, 420, 44, GREY, 700) +
              t('LLM이 느린학습자의 정보 격차를 해소할 수 있을까?', 90, 520, 44, GREY, 700) +
              t('AI 음성 기술이 청각 재활 훈련을 도울 수 있을까?', 90, 620, 44, GREY, 700) +
              t('?', 800, 1250, 600, CORAL, anchor='middle') + t('기술로', 90, 1000, 170) + t('세상을 돕는', 90, 1200, 130) +
              t('연구모임', 90, 1380, 130) + note('LAB 이 실제로 묻는 질문 셋이 박마다 → 큰 «?»'))
S[16] = paper(16, 'AX', t("'툴'", 300, 900, 300, GREY, anchor='middle', op=.5) + t('→', 540, 880, 120, INK, anchor='middle') +
              t("'틀'", 780, 900, 300, CORAL, anchor='middle') + t('을 바꿔야 할 때', 540, 1180, 110, anchor='middle') +
              t('AI 기업교육', 540, 1330, 60, GREY, 700, 'middle', MONO) + note('«ㅜ» 의 세로획 하나가 박에 툭 빠져 «틀»'))
S[17] = ink(17, 'NUMBERS', t('모두', 90, 760, 300, PAPER) + rect(70, 830, 940, 330, stroke=PAPER) +
            t('9,212', 110, 880, 120, PAPER, op=.15) + t('10,212', 110, 1070, 230, CORAL) + t('커뮤니티 연구원', 110, 1270, 70, PAPER, 700) +
            ''.join(t(s, 110, 1420 + i * 90, 50, DIM, 700) for i, s in enumerate(['스터디 활동 수 949', '탑티어 논문 100', 'AI / SW 졸업생 1,258'])) +
            note('드롭 · 2 / 1 / 1 / 2 박 · 2026.12 홈페이지 기준', col=DIM))
S[18] = paper(18, 'MODULABS', slot('콘', '의연구소', '', 'MODULABS', 250) + note('지난 이름 전부가 빠르게 스치고 박에 착지'))
S[19] = paper(19, 'MISSION', t('Share Value,', 90, 860, 150, INK, 700) + t('Grow', 90, 1080, 250, CORAL, 700) + t('Together', 90, 1300, 250, INK, 700) +
              note('두 박에 한 줄, Grow 만 코랄'))
S[20] = ink(20, 'END', t('모두의연구소', 540, 900, 160, PAPER, anchor='middle') +
            t('함께 지식을 공유하고 성장하는', 540, 1040, 50, GREY, 500, 'middle') + t('연구 문화를 전파합니다', 540, 1110, 50, GREY, 500, 'middle') +
            rect(240, 1220, 600, 110, CORAL) + t('modulabs.co.kr', 540, 1295, 60, PAPER, 700, 'middle', MONO))

for p in OUT.glob('s*.svg'):
    p.unlink()
for n, body in S.items():
    (OUT / f's{n:02d}.svg').write_text(body, encoding='utf-8')
print('wrote', len(S))
