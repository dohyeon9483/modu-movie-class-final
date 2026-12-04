"""modulabs-promo 전용 배경음악 + 효과음 — 코드로 합성(받은 음원 · 과금 호출 없음).

    python make_sound.py   (프로젝트 폴더에서)  →  audio.wav (33초, 44.1kHz 스테레오)

설계
- 120 BPM(박 0.5초). 장면 경계 20개가 전부 박 위 — index.html 의 SCN 박 수와 같은 표(BEATS)에서 시각을 계산한다.
- 조성: A 단조 ↔ C 장조(Am · F · C · G 반복), 끝 세 장면은 F → G → C 로 «답» 느낌.
- 구간: 도입(1–3, 패드 + 타자 소리만) → 그루브(4–10, 킥 · 클랩 · 베이스 · 뜯는 아르페지오)
  → 브레이크(11, 드럼 빠지고 충돌음 · 화음) → 그루브 2(12–16, 16 끝에 스네어 롤 + 올라가는 잡음)
  → 드롭(17 숫자, 가장 꽉 참) → 슬롯 착지(18, 가장 큰 화음) → 조용한 끝(19–20, 패드 꼬리).
- 효과음은 화면에서 무엇이 «도착»하는 시각에 놓는다(index.html 의 장면별 박과 같은 값).
"""
from pathlib import Path

import numpy as np
from scipy.io import wavfile
from scipy.signal import lfilter

SR, BPM = 44100, 120
B = 60 / BPM
BEATS = [3, 2, 2, 4, 3, 3, 3, 3, 3, 3, 4, 3, 3, 4, 3, 3, 6, 4, 3, 4]
T0 = np.concatenate([[0], np.cumsum(BEATS)])[:-1] * B          # 장면 시작 시각
DUR = sum(BEATS) * B                                            # 33.0
N = int(DUR * SR) + SR // 2
L, R = np.zeros(N), np.zeros(N)
rng = np.random.default_rng(20261201)
OUT = Path(__file__).resolve().parent / 'audio.wav'


def S(n):  # 장면 번호(1부터) → 시작 시각
    return T0[n - 1]


def tt(d):
    return np.arange(int(d * SR)) / SR


def lp(x, fc):
    a = np.exp(-2 * np.pi * fc / SR)
    return lfilter([1 - a], [1, -a], x)


def hp(x, fc):
    return x - lp(x, fc)


def hz(m):
    return 440 * 2 ** ((m - 69) / 12)


def add(t0, sig, g=1.0, pan=0.0):
    i = int(round(t0 * SR))
    if i >= N or len(sig) == 0:
        return
    s = sig[:N - i] * g
    L[i:i + len(s)] += s * np.cos((pan + 1) * np.pi / 4)
    R[i:i + len(s)] += s * np.sin((pan + 1) * np.pi / 4)


# ───────── 악기 ─────────
def kick(v=1.0, d=.35):
    t = tt(d); f = 42 + 110 * np.exp(-t * 30)
    return v * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 8)


def clap(v=1.0):
    t = tt(.2); n = lp(hp(rng.standard_normal(len(t)), 900), 6000)
    return v * .8 * n * (np.exp(-t * 20) + .5 * np.exp(-((t - .012) ** 2) / 1e-5))


def hat(v=1.0, d=.05):
    t = tt(d); return v * .4 * hp(rng.standard_normal(len(t)), 7500) * np.exp(-t * 80)


def tick(v=1.0, f=2200):  # 타자 · 슬롯 «틱»
    t = tt(.04); return v * (np.sin(2 * np.pi * f * t) * .6 + hp(rng.standard_normal(len(t)), 3000) * .5) * np.exp(-t * 160)


def thud(v=1.0):  # 도장 · 착지 «쿵»
    t = tt(.4); f = 60 + 90 * np.exp(-t * 25)
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 10)
    return v * (body + .35 * lp(rng.standard_normal(len(t)), 1800) * np.exp(-t * 30))


def ding(m, v=1.0, d=.9):  # 착지 «딩» — 종 같은 배음
    t = tt(d); f = hz(m)
    s = sum(a * np.sin(2 * np.pi * f * k * t) * np.exp(-t * (3 + k * 2)) for k, a in [(1, 1), (2.01, .5), (3.02, .25), (4.2, .12)])
    return v * .5 * s * np.minimum(1, t / .003)


def pluck(m, v=1.0, d=.35):
    t = tt(d); f = hz(m); s = np.sign(np.sin(2 * np.pi * f * t)) * .5 + np.sin(2 * np.pi * f * t)
    return v * .3 * lp(s, 2500) * np.exp(-t * 9)


def bass(m, v=1.0, d=.23):
    t = tt(d); f = hz(m); s = np.sin(2 * np.pi * f * t) + .35 * np.sin(2 * np.pi * 2 * f * t)
    return v * .55 * s * np.minimum(1, t / .005) * np.exp(-t * 4)


def pad(ms, d, v=1.0):
    t = tt(d); s = np.zeros(len(t))
    for m in ms:
        for det in (-.08, .08):
            f = hz(m) * 2 ** (det / 12); s += np.sin(2 * np.pi * f * t) + .25 * np.sin(2 * np.pi * 2 * f * t)
    env = np.minimum(1, t / .08) * np.minimum(1, (d - t) / .15)
    return v * .06 * lp(s, 1800) * env


def stab(ms, v=1.0, d=.45):
    t = tt(d); s = sum(np.sign(np.sin(2 * np.pi * hz(m) * t)) * .4 + np.sin(2 * np.pi * hz(m) * t) for m in ms)
    return v * .12 * lp(s, 3000) * np.exp(-t * 6)


def whoosh(d, v=1.0, up=True):
    t = tt(d); n = rng.standard_normal(len(t)); env = (t / d) ** 2 if up else (1 - t / d) ** 2
    fc = 600 + 5000 * (t / d if up else 1 - t / d)
    out = np.zeros(len(t)); y = 0.0
    for i in range(0, len(t), 256):  # 덩어리마다 차단 주파수를 바꾸는 저역 통과
        a = np.exp(-2 * np.pi * fc[i] / SR); seg = n[i:i + 256]
        seg_f, _ = lfilter([1 - a], [1, -a], seg, zi=[y * a]); out[i:i + 256] = seg_f; y = seg_f[-1] if len(seg_f) else y
    return v * .5 * out * env


def rattle(t0, t1, v=.5, start=.03, end=.03, f=2600):  # 슬롯 «드르륵»: 간격이 start → end 로 바뀜
    t = t0
    while t < t1 - .005:
        k = (t - t0) / max(1e-6, t1 - t0); add(t, tick(v * (.6 + .4 * k), f + 400 * hash01(t)), pan=.2 * np.sin(t * 40)); t += lerp(start, end, k)


def hash01(t):
    return (np.sin(t * 127.1) * 43758.5453) % 1


def lerp(a, b, k):
    return a + (b - a) * k


# ───────── 화음 (마디 = 4박 = 2초) ─────────
AM, F, C, G = [57, 60, 64], [53, 57, 60], [48, 52, 55], [55, 59, 62]
PROG = [AM, F, C, G]
ROOT = {id(AM): 45, id(F): 41, id(C): 48, id(G): 43}


def chord_at(t):
    if t >= S(19):
        return C
    if t >= S(18):
        return G if t < S(18) + 1 else C
    return PROG[int(t // 2) % 4]


# 패드: 전 구간(브레이크 · 끝에서 더 크게)
for bar in range(int(np.ceil(DUR / 2))):
    t0 = bar * 2; ch = chord_at(t0 + .01)
    v = 1.6 if S(11) <= t0 < S(12) or t0 >= S(19) else 1.0
    add(t0, pad([m + 12 for m in ch], min(2.0, DUR - t0 + .4), v), pan=-.1)

# 드럼 · 베이스 · 아르페지오
GROOVE = [(S(4), S(11)), (S(12), S(17)), (S(17), S(18))]
for a, b in GROOVE:
    nb = int(round((b - a) / B))
    for k in range(nb):
        t = a + k * B; drop = a == S(17)
        add(t, kick(1.0 if drop else .85))
        if k % 2 == 1:
            add(t, clap(.55 if not drop else .7))
        add(t + B / 2, hat(.5), pan=.3)
        if drop:
            add(t + B / 4, hat(.25), pan=-.3); add(t + 3 * B / 4, hat(.25), pan=-.3)
        ch = chord_at(t + .01); root = ROOT[id(ch)]
        add(t, bass(root, 1.1 if drop else .9)); add(t + B / 2, bass(root + 12, .5 if not drop else .8))
    # 16분 아르페지오(작게)
    for k in range(nb * 4):
        t = a + k * B / 4; ch = chord_at(t + .01); m = ch[k % 3] + 12 * (1 + (k // 3) % 2)
        add(t, pluck(m, .35 if a != S(17) else .45), pan=.35 * np.sin(k))

# 16 끝: 스네어 롤 + 올라가는 잡음 → 17 드롭
t = S(16) + .5
while t < S(17) - .01:
    k = (t - (S(16) + .5)) / 1.0; add(t, clap(.25 + .35 * k), pan=.1); t += lerp(.125, .0625, k)
add(S(17) - 1.0, whoosh(1.0, .7))
add(S(17), kick(1.3, .6)); add(S(17), stab([m + 12 for m in AM], 1.2, .8)); add(S(17), whoosh(.8, .5, up=False))

# ───────── 효과음: 화면 도착 시각 ─────────
# 1 훅: 낱말 셋 타닥 + 밑줄
for b in (0, .5, 1.0):
    add(S(1) + b, tick(.9, 1800)); add(S(1) + b, thud(.25))
add(S(1) + 1.05, whoosh(.2, .25))
# 2 누구나 도장
add(S(2), thud(1.0)); add(S(2), stab([m + 12 for m in AM], .6, .5)); add(S(2) + .5, tick(.4, 2400))
# 3 누구나 → 모두, 창 열림
add(S(3) + .2, whoosh(.3, .4)); add(S(3) + .5, thud(.7)); add(S(3) + .75, tick(.8, 1400)); add(S(3) + .75, hat(.6, .08))
# 슬롯 착지(4 · 6 · 8 · 9 · 10): 0.3초 드르륵 → 박에 딩
for n, m in [(4, 76), (6, 77), (8, 79), (9, 81), (10, 83)]:
    rattle(S(n) + .2, S(n) + .5, .45, .035, .07); add(S(n) + .5, ding(m, .8)); add(S(n) + .5, tick(.7, 1500))
# 4 체크 셋
for k in range(3):
    add(S(4) + 1 + k * .25, tick(.6, 3000 + k * 300))
# 5 자유롭게 · 안전한 실험실
add(S(5), tick(.6, 1800)); add(S(5) + .2, whoosh(.3, .4)); add(S(5) + .5, ding(84, .6, .6)); add(S(5) + .75, tick(.5))
add(S(5) + .7, whoosh(.3, .3)); add(S(5) + 1.0, thud(.8))
# 6 도장 셋
for k, v in enumerate((.7, .8, 1.0)):
    add(S(6) + .75 + k * .25, thud(v)); add(S(6) + .75 + k * .25, hat(.4, .1))
# 7 모임 이름 흐름 → 환영!
rattle(S(7), S(7) + .75, .35, .0625, .0625, 3200)
add(S(7) + .75, thud(.8)); add(S(7) + .75, stab([m + 12 for m in chord_at(S(7) + .8)], .6)); add(S(7) + 1.0, thud(.9))
# 8 지식 · 노하우 복사 «뽁» 점점 높게
for b0, base in ((.5, 72), (.75, 76)):
    for c in range(3):
        add(S(8) + b0 + c * .25, ding(base + c * 2, .35, .25), pan=-.3 + c * .3)
# 9 요일 똑딱 → 월요일 딩
for k in range(6):
    add(S(9) + .5 + k * .125, tick(.4, 2000 + k * 150), pan=-.5 + k * .17)
add(S(9) + 1.25, ding(88, .8)); add(S(9) + 1.25, thud(.4))
# 10 티켓 올라옴
add(S(10) + .6, whoosh(.4, .45)); add(S(10) + 1.0, thud(.7)); add(S(10) + 1.25, tick(.5))
# 11 브레이크: 경·쟁 충돌 → 줄 → 상생 화음 → 의 힘
add(S(11) + .2, whoosh(.3, .5)); add(S(11) + .5, thud(1.1)); add(S(11) + .5, clap(.8))
add(S(11) + .8, whoosh(.2, .3)); add(S(11) + 1.0, tick(.6, 1200))
add(S(11) + 1.5, stab([m + 12 for m in F], .9, .9)); add(S(11) + 1.5, kick(.7)); add(S(11) + 1.75, ding(81, .7))
# 12 거꾸로 회전 → 착지
add(S(12) + .2, whoosh(.3, .45)); add(S(12) + .5, thud(.7)); add(S(12) + .75, thud(.6)); add(S(12) + 1.0, tick(.5)); add(S(12) + 1.25, tick(.4))
# 13 논문 줄 → 접힘
rattle(S(13), S(13) + .5, .2, .03, .03, 4000); add(S(13) + .5, tick(.6)); add(S(13) + .75, whoosh(.25, .35)); add(S(13) + 1.0, thud(.7)); add(S(13) + 1.25, tick(.5))
# 14 학회 이름 8개 — 16분 간격 타격(음이 오름)
for k in range(8):
    add(S(14) + k * .125, ding(72 + [0, 2, 4, 7, 9, 12, 14, 16][k], .35, .3), pan=-.4 if k % 2 == 0 else .4); add(S(14) + k * .125, hat(.5, .06))
add(S(14) + 1.0, tick(.5)); add(S(14) + 1.25, tick(.5))
# 15 질문 셋 → ?
for k in range(3):
    add(S(15) + k * .25, ding(79 + k * 3, .35, .4))
add(S(15) + .75, thud(.9)); add(S(15) + 1.0, tick(.5)); add(S(15) + 1.25, thud(.6))
# 16 툴 → 틀: 흔들림 → 획 빠짐 «톡» → 떨어짐
add(S(16), thud(.6)); rattle(S(16) + .3, S(16) + .5, .25, .02, .02, 1800)
add(S(16) + .5, tick(1.0, 900)); add(S(16) + .5, ding(91, .5, .4)); add(S(16) + .55, whoosh(.5, .25, up=False))
add(S(16) + 1.0, thud(.6))
# 17 숫자: 굴림 → 멈춤마다 화음
for Lt in (1.0, 1.5, 2.0):
    rattle(S(17) + Lt - .2, S(17) + Lt, .3, .025, .04, 3000)
    add(S(17) + Lt, stab([m + 12 for m in chord_at(S(17) + Lt + .01)], .8, .4))
# 18 슬롯 빠르게 돌다 착지 — 가장 큰 화음
rattle(S(18), S(18) + 1.0, .45, .025, .12)
add(S(18) + 1.0, kick(1.2, .6)); add(S(18) + 1.0, stab([60, 64, 67, 72], 1.2, 1.2)); add(S(18) + 1.0, ding(84, .9, 1.5))
add(S(18) + 1.4, whoosh(.1, .3))
# 19 미션 세 줄
add(S(19), thud(.6)); add(S(19) + .3, whoosh(.2, .3)); add(S(19) + .5, ding(79, .6)); add(S(19) + .8, whoosh(.2, .35)); add(S(19) + 1.0, thud(.7))
# 20 끝
add(S(20) + .3, whoosh(.2, .25)); add(S(20) + 1.0, ding(84, .55, 1.6)); add(S(20) + 1.0, pad([60, 64, 67, 72], 2.0, 1.2))

# ───────── 마무리: 끝 0.3초 페이드, 최고점 -1 dBFS ─────────
L, R = L[:int(DUR * SR)], R[:int(DUR * SR)]
fade = np.ones(len(L)); nf = int(.3 * SR); fade[-nf:] = np.linspace(1, 0, nf)
L *= fade; R *= fade
peak = max(np.abs(L).max(), np.abs(R).max()); g = 10 ** (-1 / 20) / peak
st = np.stack([L * g, R * g], 1)
wavfile.write(OUT, SR, (st * 32767).astype(np.int16))
rms = 20 * np.log10(np.sqrt((st ** 2).mean()) + 1e-12)
clipped = int((np.abs(st) >= .9999).sum())
print(f'{OUT.name}: {len(L) / SR:.2f}초 · 최고점 -1.0 dBFS · RMS {rms:.1f} dBFS · 잘린 표본 {clipped}')
for a in range(0, int(DUR), 3):
    seg = st[a * SR:(a + 3) * SR]; print(f'  {a:>2}–{a + 3:<2}초  {20 * np.log10(np.sqrt((seg ** 2).mean()) + 1e-12):6.1f} dBFS')
