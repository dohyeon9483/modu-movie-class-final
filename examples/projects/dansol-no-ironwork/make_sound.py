"""dansol-no-ironwork 전용 배경음악 — 코드로 합성(받은 음원 · 과금 호출 없음).

    python projects/dansol-no-ironwork/make_sound.py
        → projects/dansol-no-ironwork/audio/bed.wav (55초, 44.1kHz 스테레오)

설계는 audio/cues.md 에 적어 둔다. 요점:
- 120 BPM(박 0.5초) — 장면 경계(0 · 3 · 7 · 12 · 17 · 24 · 30 · 35 · 41 · 45 · 50초)가 모두 박 위에 떨어진다.
- D 도리안(단조, 호기심) → #9 정전에서 테이프 멈춤 + 침묵 → #10 부터 D 장조(브랜드 구간).
- 장면마다 리드 악기가 재료를 닮게 바뀐다: 청동=종 소리, 나무=마림바 · 우드블록, 돌=낮은 북, 강=흐르는 아르페지오,
  탄소섬유=굵은 신스 베이스, 알루미늄=찌릿한 아르페지오, 철=종 + 꽉 찬 밴드.
"""
from pathlib import Path

import numpy as np
from scipy.signal import lfilter
from scipy.io import wavfile

SR = 44100
DUR = 55.0
BPM = 120
BEAT = 60 / BPM
OUT = Path(__file__).resolve().parent / "audio" / "bed.wav"
rng = np.random.default_rng(20261201)

N = int(DUR * SR)
L = np.zeros(N)
R = np.zeros(N)


def midi(n):
    return 440.0 * 2 ** ((n - 69) / 12)


NOTE = {"C": 0, "C#": 1, "D": 2, "D#": 3, "E": 4, "F": 5, "F#": 6, "G": 7, "G#": 8, "A": 9, "Bb": 10, "B": 11}


def nm(s):  # "D4" → midi
    name, octv = s[:-1], int(s[-1])
    return 12 * (octv + 1) + NOTE[name]


def tt(d):
    return np.arange(int(d * SR)) / SR


def lowpass(x, fc):
    a = np.exp(-2 * np.pi * fc / SR)
    return lfilter([1 - a], [1, -a], x)


def add(t0, sig, gain=1.0, pan=0.0):
    i = int(t0 * SR)
    if i >= N or i + len(sig) <= 0:
        return
    s = sig[: max(0, N - i)] * gain
    l, r = np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)
    L[i:i + len(s)] += s * l
    R[i:i + len(s)] += s * r


# ---------------- 악기 ----------------
def kick(v=1.0):
    t = tt(0.35); f = 45 + 80 * np.exp(-t * 28)
    return v * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9)


def clap(v=1.0):
    t = tt(0.18); n = rng.standard_normal(len(t))
    n = n - lowpass(n, 900); n = lowpass(n, 5000)
    env = np.exp(-t * 22) * (1 + 0.6 * (np.sin(2 * np.pi * 90 * t) > 0) * (t < 0.03))
    return v * 0.9 * n * env


def hat(v=1.0, d=0.05):
    t = tt(d); n = rng.standard_normal(len(t)); n = n - lowpass(n, 7000)
    return v * 0.5 * n * np.exp(-t * 70)


def tom(f, v=1.0):
    t = tt(0.4); fr = f * (1 + 0.6 * np.exp(-t * 20))
    return v * np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t * 7)


def woodblock(f=900, v=1.0):
    t = tt(0.09)
    return v * (np.sin(2 * np.pi * f * t) + 0.4 * np.sin(2 * np.pi * f * 2.7 * t)) * np.exp(-t * 60)


def saw(f, t, h=8):
    return sum(np.sin(2 * np.pi * f * k * t) / k for k in range(1, h + 1))


def bass(f, d, v=1.0, bright=600):
    t = tt(d); env = np.minimum(1, t / 0.005) * np.exp(-t * 3) * np.minimum(1, (d - t) / 0.02)
    return v * 0.5 * lowpass(saw(f, t, 10), bright) * env


def pluck(f, d=0.6, v=1.0, damp=0.996):  # Karplus-Strong
    n = int(SR / f); buf = rng.uniform(-1, 1, n); out = np.zeros(int(d * SR))
    for i in range(len(out)):
        out[i] = buf[i % n]
        buf[i % n] = damp * 0.5 * (buf[i % n] + buf[(i + 1) % n])
    return v * out * np.minimum(1, (d - tt(d)) / 0.05)


def bell(f, d=1.6, v=1.0, idx=2.2):
    t = tt(d); m = idx * np.exp(-t * 3) * np.sin(2 * np.pi * f * 3.5 * t)
    return v * 0.6 * np.sin(2 * np.pi * f * t + m) * np.exp(-t * 2.4)


def marimba(f, v=1.0):
    t = tt(0.5)
    return v * 0.7 * (np.sin(2 * np.pi * f * t) * np.exp(-t * 7) + 0.25 * np.sin(2 * np.pi * f * 4 * t) * np.exp(-t * 25))


def buzz(f, d=0.12, v=1.0):
    t = tt(d); x = sum(np.sin(2 * np.pi * f * k * t) / k for k in (1, 3, 5, 7, 9))
    return v * 0.35 * lowpass(x, 3500) * np.exp(-t * 18)


def pad(fs, d, v=1.0, fc=1400, att=0.4, rel=0.6):
    t = tt(d); x = np.zeros(len(t))
    for f in fs:
        for det in (-0.006, 0, 0.007):
            x += saw(f * (1 + det), t, 6)
    x = lowpass(x / (len(fs) * 3), fc)
    env = np.minimum(1, t / att) * np.minimum(1, np.maximum(0, d - t) / rel)
    return v * 0.5 * x * env


def riser(d, v=1.0):
    t = tt(d); n = rng.standard_normal(len(t)); y = np.zeros(len(t)); seg = int(0.05 * SR)
    for i in range(0, len(t), seg):  # 점점 밝아지는 잡음
        fc = 300 + 6000 * (i / len(t)) ** 2
        y[i:i + seg] = lowpass(n[i:i + seg], fc)
    return v * 0.6 * y * (t / d) ** 2


def drone(f, d, v=1.0):
    t = tt(d)
    return v * (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * f * 2.01 * t)) * (0.7 + 0.3 * np.sin(2 * np.pi * 0.8 * t)) * np.minimum(1, t / 0.6) * np.minimum(1, (d - t) / 0.6)


# ---------------- 화음 · 동기 ----------------
MINOR = [["D3", "F3", "A3"], ["Bb2", "D3", "F3"], ["F3", "A3", "C4"], ["C3", "E3", "G3"]]   # Dm Bb F C (도리안 느낌)
MAJOR = [["D3", "F#3", "A3"], ["A2", "C#3", "E3"], ["B2", "D3", "F#3"], ["G2", "B2", "D3"]]   # D A Bm G
ROOT_MIN = ["D2", "Bb1", "F2", "C2"]
ROOT_MAJ = ["D2", "A1", "B1", "G1"]
MOTIF = [("D5", 0), ("F5", 0.5), ("A5", 1.0), ("G5", 1.5), ("F5", 2.25), ("E5", 2.75), ("D5", 3.0)]        # 호기심 동기(2마디 중 1마디)
MOTIF_B = [("A4", 0), ("C5", 0.5), ("D5", 1.0), ("F5", 1.75), ("E5", 2.5)]
ANTHEM = [("A4", 0), ("D5", 0.5), ("E5", 1.0), ("F#5", 1.5), ("A5", 2.5), ("F#5", 3.0), ("E5", 3.25), ("D5", 3.5)]


def chord_at(t, major=False):
    i = int(t // (4 * BEAT)) % 4
    return (MAJOR if major else MINOR)[i], (ROOT_MAJ if major else ROOT_MIN)[i]


def beats(a, b, step=BEAT):
    x = a
    while x < b - 1e-6:
        yield round(x, 4)
        x += step


SECTIONS = [(0, 3, "intro"), (3, 7, "forge"), (7, 12, "bronze"), (12, 17, "wood"), (17, 24, "stone"), (24, 30, "river"),
            (30, 35, "carbon"), (35, 41.6, "alu"), (41, 45, "blackout"), (45, 50, "anthem"), (50, 55, "end")]


def lead(a, b, inst, motif=MOTIF, alt=MOTIF_B, oct_shift=0, v=1.0, pan=0.25):
    for bar in beats(a, b, 4 * BEAT):
        m = motif if int(bar // (4 * BEAT)) % 2 == 0 else alt
        for n, off in m:
            t0 = bar + off * BEAT
            if t0 < b - 0.05:
                add(t0, inst(midi(nm(n) + oct_shift)), 0.45 * v, pan)


def chords_pad(a, b, major=False, v=1.0, fc=1400):
    x = a
    while x < b - 1e-6:
        bar_end = min(b, (int(x // (4 * BEAT)) + 1) * 4 * BEAT)
        ch, _ = chord_at(x, major)
        add(x, pad([midi(nm(n) + 12) for n in ch], bar_end - x + 0.3, v, fc), 0.5, -0.2)
        x = bar_end


def bassline(a, b, major=False, step=BEAT, v=1.0, bright=600, octave=False):
    for i, x in enumerate(beats(a, b, step)):
        _, r = chord_at(x, major); f = midi(nm(r) + (12 if octave and i % 2 else 0))
        add(x, bass(f, step * 0.9, v, bright), 0.55)


def drums(a, b, kick_every=2, clap_on=True, hats=2, v=1.0):
    for x in beats(a, b):
        bi = int(round(x / BEAT))
        if bi % kick_every == 0:
            add(x, kick(v), 0.9)
        if clap_on and bi % 2 == 1:
            add(x, clap(v), 0.35, 0.1)
    if hats:
        for x in beats(a, b, BEAT / hats):
            add(x, hat(v * (0.8 if int(round(x / (BEAT / hats))) % 2 else 0.5)), 0.3, -0.3)


# ---------------- 구간별 ----------------
# #1 낯선 서울(0~3): 패드가 열리고 첫 동기를 뜯는 소리로
chords_pad(0, 3, v=0.8, fc=900)
add(0, kick(1.2), 0.8)
for n, off in MOTIF[:4]:
    add(1.0 + off * BEAT * 0.5, pluck(midi(nm(n)), 0.7), 0.35, 0.3)
add(2.0, riser(1.0, 0.6), 0.5)

# #2 대장간(3~7): 불이 꺼지듯 어둡게 — 패드 필터 닫힘, 낮은 베이스만. 도장(4.85) 순간 비우고 5초부터 박 시작
chords_pad(3, 4.8, v=0.7, fc=500)
for x in beats(3, 4.8, BEAT * 2):
    add(x, bass(midi(nm("D2")), 0.8, 0.8, 300), 0.5)
drums(5.0, 7, kick_every=2, clap_on=False, hats=2, v=0.7)
bassline(5.0, 7, step=BEAT, v=0.8)

# #3 청동(7~12): 종 소리 리드
drums(7, 12)
bassline(7, 12, step=BEAT / 2, v=0.8)
chords_pad(7, 12, v=0.5)
lead(7, 12, lambda f: bell(f, 1.2, 1, 1.8), v=0.9)

# #4 나무(12~17): 마림바 리드 + 우드블록
drums(12, 17, clap_on=False, hats=0)
for x in beats(12, 17, BEAT / 2):
    if int(round(x / (BEAT / 2))) % 2:
        add(x, woodblock(950 if int(x * 4) % 3 else 720), 0.35, 0.4)
bassline(12, 17, step=BEAT, v=0.8, bright=450)
chords_pad(12, 17, v=0.45, fc=1000)
lead(12, 17, marimba, v=1.1, pan=-0.2)

# #5 돌(17~24): 낮은 북이 점점 촘촘하게 쌓이는 빌드업(층이 쌓이는 것처럼)
chords_pad(17, 24, v=0.6, fc=700)
for x in beats(17, 24, BEAT / 4):
    k = (x - 17) / 7
    step = 2 if k < 0.35 else (1 if k < 0.7 else 0)
    sub = int(round((x - 17) / (BEAT / 4)))
    if step == 0 or sub % (2 ** step) == 0:
        add(x, tom(midi(nm("D2")) * (1 + 0.5 * (sub % 4 == 2)), 0.6 + 0.4 * k), 0.45, (sub % 2) * 0.4 - 0.2)
for x in beats(17, 24):
    add(x, kick(0.8), 0.7)
add(21.5, riser(2.5, 1), 0.6)

# #6 강(24~30): 반으로 느려진 박 + 흐르는 아르페지오. 배가 막히는 26.7초에 잠깐 멈춤
for x in beats(24, 30, 4 * BEAT):
    add(x, kick(0.9), 0.8)
chords_pad(24, 30, v=0.55, fc=1600)
for x in beats(24, 30, BEAT / 2):
    if 26.6 <= x < 27.3:
        continue
    ch, _ = chord_at(x); i = int(round((x - 24) / (BEAT / 2)))
    note = [*ch, ch[1]][i % 4]
    add(x, pluck(midi(nm(note) + 24), 0.5, 1, 0.994), 0.3, 0.35 * np.sin(i))
bassline(24, 26.6, step=BEAT * 2, v=0.7); bassline(27.3, 30, step=BEAT * 2, v=0.7)

# #7 탄소섬유(30~35): 굵은 신스 베이스 + 박수
drums(30, 35, kick_every=1, clap_on=True, hats=2)
bassline(30, 35, step=BEAT / 2, v=1.0, bright=1200, octave=True)
chords_pad(30, 35, v=0.35, fc=1800)

# #8 알루미늄(35~41.6): 찌릿한 아르페지오가 마디마다 한 옥타브씩 올라감 + 끝으로 갈수록 필터가 열림
drums(35, 41.6, kick_every=1, clap_on=True, hats=4)
bassline(35, 41.6, step=BEAT / 2, v=0.8, bright=900)
for x in beats(35, 41.6, BEAT / 4):
    ch, _ = chord_at(x); i = int(round((x - 35) / (BEAT / 4)))
    up = 12 * min(2, int((x - 35) // (4 * BEAT)))
    add(x, buzz(midi(nm(ch[i % 3]) + 12 + up), 0.12, 0.6 + 0.4 * (x - 35) / 6), 0.35, 0.3 if i % 2 else -0.3)
add(39.0, riser(2.0, 1.1), 0.7)

# 41초: 테이프가 멈추듯 음이 떨어지며 꺼짐(0.6초) → 정전
a, b = int(41.0 * SR), int(41.6 * SR)
src_l, src_r = L[a:b].copy(), R[a:b].copy()
n = b - a; pos = np.cumsum(np.linspace(1, 0, n)); pos = np.clip(pos, 0, n - 1)
fade = np.linspace(1, 0, n) ** 1.5
L[a:b] = np.interp(pos, np.arange(n), src_l) * fade
R[a:b] = np.interp(pos, np.arange(n), src_r) * fade
L[b:int(45 * SR)] = 0; R[b:int(45 * SR)] = 0

# #9 정전(41~45): 아주 낮은 웅웅거림만, 끝에서 다음 장면으로 빨려 들어가는 소리
add(41.6, drone(midi(nm("D1")), 3.0, 0.5), 0.5)
add(44.0, riser(1.0, 1.2), 0.7)

# #10 진짜 서울(45~50): D 장조, 꽉 찬 밴드 + 종 소리 리드
drums(45, 50, kick_every=1, clap_on=True, hats=4)
bassline(45, 50, major=True, step=BEAT / 2, v=1.0, bright=900, octave=True)
chords_pad(45, 50, major=True, v=0.7, fc=2600)
lead(45, 50, lambda f: bell(f, 1.0, 1, 1.4), motif=ANTHEM, alt=ANTHEM, v=1.0, pan=0.15)

# #12 끝(50~55): 철골이 맞물리는 세 번(50.75 · 51.25 · 51.75)에 맞춘 화음 찌르기 → 51.85 마지막 화음이 울리며 끝
chords_pad(50, 51.8, major=True, v=0.35, fc=900)
for x in (50.75, 51.25, 51.75):
    add(x, kick(1), 0.8)
    for n in ["D3", "A3", "D4"]:
        add(x, bass(midi(nm(n)), 0.25, 0.8, 1500), 0.3)
add(51.85, pad([midi(nm(n)) for n in ["D3", "F#3", "A3", "E4", "A4"]], 3.15, 1.0, 2000, att=0.05, rel=2.4), 0.6)
for n, off in [("D5", 0), ("A5", 0.12), ("F#5", 0.24), ("E6", 0.36)]:
    add(51.85 + off, bell(midi(nm(n)), 3.0, 0.8, 1.2), 0.3, 0.2)
add(51.85, kick(1.2), 0.8)

# ---------------- 마무리: 끝 부분 페이드, 최고점 맞춤 ----------------
fo = np.ones(N); i0 = int(53.6 * SR); fo[i0:] = np.linspace(1, 0, N - i0)
L *= fo; R *= fo
peak = max(np.abs(L).max(), np.abs(R).max())
L, R = L / peak * 0.89, R / peak * 0.89
OUT.parent.mkdir(parents=True, exist_ok=True)
wavfile.write(OUT, SR, (np.stack([L, R], 1) * 32767).astype(np.int16))
print(f"bed: {OUT} · {DUR}초 · {BPM} BPM")
for a, b, name in SECTIONS:
    print(f"  {a:5.1f}–{b:5.1f}s  {name}")
