"""modulabs-promo 전용 곡 + 효과음 v2 — 코드 합성(받은 음원 · 과금 호출 없음). 앞 판: make_sound_v1.py · audio_v1.wav

    python make_sound.py   (프로젝트 폴더에서)  →  audio.wav (48kHz 스테레오)

v1 에서 «화음이 안 맞던» 원인과 고친 것
- 틱 · 착지음 높이가 무작위 · 고정 → 음 있는 효과음은 전부 «그 순간 마디의 화음 구성음»에서만 고른다(chord_tone).
  틱 · 릴 · 타자 · 종이 소리는 음 없는 잡음으로.
- 종소리 배음에 4.2배(조율 밖) → 정수배 배음만(1 · 2 · 3 · 4).
- Am 위에 F 찌르기 · G 위에 C 찌르기 → 찌르기도 그 마디 화음으로.
- 리버브 · 킥 눌림(사이드체인) · 리미터가 없어 거칠었음 → 버스별 리버브 · 킥마다 음악을 눌렀다 놓기 · 부드러운 리미터.

곡: A 단조(가온 음계 A B C D E F G 만), 120BPM, 마디(4박 = 2초)마다 Am · F · C · G, 끝 네 마디는 Am · F · C · (F → C).
사건 시각은 cues.js(화면과 같은 표)에서 읽는다.
"""
import json
import re
from pathlib import Path

import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, fftconvolve, sosfilt

HERE = Path(__file__).resolve().parent
CU = json.loads(re.sub(r"^\s*window\.CUES\s*=\s*", "", (HERE / "cues.js").read_text(encoding="utf-8")).strip().rstrip(";"))
SR = 48000
B = 60 / CU["bpm"]
T0, acc = [], 0
for s in CU["scenes"]:
    T0.append(acc * B)
    acc += s["beats"]
DUR = acc * B
N = int((DUR + 1.0) * SR)
rng = np.random.default_rng(20261201)
bus = {k: np.zeros((N, 2)) for k in ["drums", "bass", "music", "fx"]}
SEND = {"drums": 0.06, "bass": 0.0, "music": 0.28, "fx": 0.22}

# 화면 사건(절대 시각). reel · typing 의 값은 «장면 안 끝 시각»
EV = []
for j, s in enumerate(CU["scenes"]):
    for u, k, v in s["ev"]:
        EV.append((T0[j] + u, k, (T0[j] + v) if k in ("reel", "typing") else v))

# ───────── 화음 ─────────
BARS = ["Am", "F", "C", "G", "Am", "F", "C", "G", "Am", "F", "C", "G", "Am", "F", "C", "F", "C", "C"]
VOICE = {"Am": [57, 60, 64], "F": [57, 60, 65], "C": [55, 60, 64], "G": [55, 59, 62]}
ROOT = {"Am": 45, "F": 41, "C": 48, "G": 43}
SCALE = {9, 11, 0, 2, 4, 5, 7}   # A 단조 음 이름(피치 클래스)


def chord(t):
    name = BARS[min(len(BARS) - 1, int(t // (4 * B)))]
    if t >= 31.0:
        name = "C"
    return name


def chord_tone(t, idx, octave=1):
    """그 순간 화음의 구성음 — idx 가 커지면 위로 올라간다."""
    v = sorted(set(n % 12 for n in VOICE[chord(t)]))
    base = 60 + 12 * (octave - 1)
    notes = []
    for o in range(4):
        for pc in v:
            m = base + o * 12 + ((pc - base) % 12)
            notes.append(m)
    notes = sorted(set(notes))
    return notes[idx % len(notes)] + 12 * (idx // len(notes))


def mtof(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def tt(d):
    return np.arange(int(d * SR)) / SR


def lp(y, f, o=2):
    return sosfilt(butter(o, min(f, SR / 2 - 100), "low", fs=SR, output="sos"), y)


def hp(y, f, o=2):
    return sosfilt(butter(o, f, "high", fs=SR, output="sos"), y)


def bp(y, f0, f1, o=2):
    return sosfilt(butter(o, [f0, min(f1, SR / 2 - 100)], "band", fs=SR, output="sos"), y)


def put(name, t, y, g=1.0, pan=0.0):
    i = int(round(t * SR))
    if i >= N or len(y) == 0:
        return
    if i < 0:
        y = y[-i:]
        i = 0
    y = y[: N - i] * g
    bus[name][i:i + len(y), 0] += y * np.sqrt(0.5 * (1 - pan))
    bus[name][i:i + len(y), 1] += y * np.sqrt(0.5 * (1 + pan))


def put_end(name, t_end, y, g=1.0, pan=0.0):
    put(name, t_end - len(y) / SR, y, g, pan)


def adsr(n, a=0.003, d=0.2, s=0.0, r=0.05, hold=None):
    t = np.arange(n) / SR
    e = np.where(t < a, t / max(a, 1e-6), s + (1 - s) * np.exp(-(t - a) / max(d, 1e-6)))
    if hold is not None and int(hold * SR) < n:
        k = int(hold * SR)
        e[k:] = e[k] * np.exp(-np.arange(n - k) / SR / max(r, 1e-6))
    return e


def saw(f, d, det=0.0):
    t = tt(d)
    ph = (t * f * 2 ** (det / 1200) + rng.random()) % 1.0
    return 2 * ph - 1


def sine(f, d):
    return np.sin(2 * np.pi * f * tt(d))


def tri(f, d):
    ph = (tt(d) * f) % 1.0
    return 4 * np.abs(ph - 0.5) - 1


def noise(d):
    return rng.standard_normal(int(d * SR))


# ───────── 악기 ─────────
def kick(v=1.0):
    t = tt(0.45)
    f = 44 + 120 * np.exp(-t * 32)
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 7.5)
    y[: int(0.004 * SR)] += hp(noise(0.004), 2500) * 0.4
    return v * y


def clap(v=1.0):
    y = np.zeros(int(0.32 * SR))
    for o in (0.0, 0.011, 0.022):
        b = bp(noise(0.012), 1100, 2600) * adsr(int(0.012 * SR), 0.0005, 0.004)
        i = int(o * SR)
        y[i:i + len(b)] += b
    tail = bp(noise(0.3), 900, 3000) * adsr(int(0.3 * SR), 0.001, 0.07)
    y[: len(tail)] += tail * 0.7
    return v * y * 0.9


def hat(v=1.0, open_=False):
    d = 0.22 if open_ else 0.045
    return v * hp(noise(d), 7500) * adsr(int(d * SR), 0.0005, 0.08 if open_ else 0.012) * 0.5


def snare(v=1.0):
    d = 0.18
    y = bp(noise(d), 1200, 6000) * adsr(int(d * SR), 0.0005, 0.045) + 0.4 * sine(190, d) * adsr(int(d * SR), 0.001, 0.03)
    return v * y


def crash(v=1.0):
    d = 1.6
    return v * hp(noise(d), 4500) * adsr(int(d * SR), 0.002, 0.5) * 0.35


def bass(m, d=0.22, v=1.0):
    n = int(d * SR)
    y = lp(saw(mtof(m), d) + saw(mtof(m), d, 7), 650) * 0.45 + sine(mtof(m - 12), d) * 0.6
    return v * y * adsr(n, 0.004, d * 0.7, 0.3, 0.04, hold=d * 0.8)


def pad(notes, d, v=1.0, cutoff=1500):
    n = int(d * SR)
    y = np.zeros(n)
    for m in notes:
        for det in (-7, 7):
            y += saw(mtof(m), d, det)
    y = lp(y, cutoff) / (len(notes) * 2)
    env = np.minimum(1, np.arange(n) / (0.25 * SR)) * np.minimum(1, (n - np.arange(n)) / (0.35 * SR))
    return v * y * env


def pluck(m, d=0.3, v=1.0):
    n = int(d * SR)
    y = tri(mtof(m), d) * 0.8 + np.sign(sine(mtof(m), d)) * 0.12
    return v * lp(y, 5200) * adsr(n, 0.002, d * 0.35)


def bell(m, d=1.2, v=1.0):
    t = tt(d)
    f = mtof(m)
    y = sum(a * np.sin(2 * np.pi * f * k * t) * np.exp(-t * dk) for k, a, dk in [(1, 1, 2.6), (2, 0.45, 4.5), (3, 0.22, 7), (4, 0.1, 9)])
    return v * y * np.minimum(1, t / 0.002) * 0.6


def stab(notes, d=0.35, v=1.0):
    n = int(d * SR)
    y = np.zeros(n)
    for m in notes:
        for det in (-9, 9):
            y += saw(mtof(m), d, det)
    return v * lp(y, 3200) / (len(notes) * 2) * adsr(n, 0.003, d * 0.4, 0.0)


def impact(v=1.0):
    t = tt(0.9)
    f = 32 + 70 * np.exp(-t * 9)
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 4.5)
    y += lp(noise(0.9), 1600) * np.exp(-t * 9) * 0.5
    return v * y


def thud(v=1.0):
    t = tt(0.3)
    f = 55 + 90 * np.exp(-t * 26)
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 13)
    y[: int(0.006 * SR)] += bp(noise(0.006), 1500, 5000) * 0.3
    return v * y


def tick(v=1.0):   # 음 없는 «딱»
    d = 0.012
    return v * bp(noise(d), 2500, 7000) * adsr(int(d * SR), 0.0003, 0.003) * 0.7


def key(v=1.0):    # 타자 한 번
    d = 0.05
    y = tick(1.0)
    body = lp(noise(d), 900) * adsr(int(d * SR), 0.001, 0.012) * 0.6
    out = np.zeros(int(d * SR))
    out[: len(y)] += y
    out += body
    return v * out


def flick(v=1.0):  # 종이 넘김
    d = 0.06
    return v * bp(noise(d), 1800, 6500) * adsr(int(d * SR), 0.004, 0.018) * 0.6


def sweep(d, f0, f1, v=1.0, q=1.3):
    """잡음 띠가 f0 → f1 로 쓸고 지나감(덩어리마다 필터 바꿈)."""
    n = int(d * SR)
    src = noise(d)
    out = np.zeros(n)
    blk = 512
    for i in range(0, n, blk):
        k = i / max(1, n - 1)
        fc = f0 * (f1 / f0) ** k
        lo, hi = fc / (1 + 0.5 / q), fc * (1 + 0.5 / q)
        seg_ = src[max(0, i - 2048): i + blk]
        y = bp(seg_, max(40, lo), min(hi, SR / 2 - 200))
        out[i:i + blk] = y[-len(out[i:i + blk]):]
    return v * out


def whoosh(d, v=1.0):
    y = sweep(d, 500, 6000, 1.0)
    return v * y * np.linspace(0, 1, len(y)) ** 2 * 0.9


def riser(d, v=1.0):
    t = tt(d)
    y = sweep(d, 300, 8000, 1.0) * (t / d) ** 2 * 0.7
    y += np.sin(2 * np.pi * np.cumsum(200 * (8 ** (t / d))) / SR) * (t / d) ** 2 * 0.12
    return v * y


def glide(m0, m1, d, v=1.0):
    t = tt(d)
    f = mtof(m0) * (mtof(m1) / mtof(m0)) ** (t / d)
    return v * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 3) * np.minimum(1, t / 0.005)


# ───────── 편곡 ─────────
def in_any(t, spans):
    return any(a <= t < b for a, b in spans)


GROOVE = [(3.5, 14.5), (16.5, 24.0), (24.5, 27.5)]
DROP = (24.5, 27.5)
kicks = []
nb = int(round(DUR / B))
for b in range(nb):
    t = b * B
    ch = chord(t + 0.01)
    full = in_any(t, GROOVE)
    if full:
        drop = DROP[0] <= t < DROP[1]
        put("drums", t, kick(1.0 if drop else 0.9)); kicks.append((t, 1.0))
        if b % 2 == 1:
            put("drums", t, clap(0.75 if drop else 0.6), pan=0.05)
        put("drums", t + B / 2, hat(0.55, open_=(b % 4 == 3)), pan=0.25)
        if t >= 8.5:
            put("drums", t + B / 4, hat(0.22), pan=-0.3); put("drums", t + 3 * B / 4, hat(0.22), pan=-0.3)
        put("bass", t + B / 2, bass(ROOT[ch], 0.22, 1.0 if drop else 0.85))
        if b % 4 == 3:
            put("bass", t + 3 * B / 4, bass(ROOT[ch] + 7, 0.12, 0.6))
        if t >= 16.5 and b % 2 == 1:
            put("music", t + B / 2, stab([m + 12 for m in VOICE[ch]], 0.22, 0.8 if drop else 0.55), pan=0.15)
        if t >= 8.5:   # 16분 아르페지오 — 화음 구성음만
            for k in range(4):
                put("music", t + k * B / 4, pluck(chord_tone(t, (b * 4 + k) % 6, 2), 0.22, 0.32 if not drop else 0.4), pan=-0.4 + 0.27 * k)
# 도입 · 브레이크 · 끝의 가벼운 박
for t in (2.5, 3.0):
    put("drums", t, kick(0.6)); kicks.append((t, 0.6))
for t in (28.5, 29.0, 29.5, 30.5):
    put("drums", t, kick(0.8)); kicks.append((t, 0.8))
for t in (30.0, 31.0):
    put("drums", t, clap(0.45))
for t in np.arange(29.5, 31.0, B):
    put("drums", t + B / 2, hat(0.3), pan=0.25)
# 패드: 마디마다(브레이크 · 끝에서 크게, 그루브에서 작게)
for bar in range(len(BARS)):
    t = bar * 4 * B
    if t >= DUR:
        break
    ch = chord(t + 0.01)
    v = 1.0 if (t < 3.5 or 14.0 <= t < 16.5 or t >= 30.0) else 0.55
    put("music", t, pad(VOICE[ch], 4 * B + 0.4, v * 0.9), pan=-0.1)
    put("music", t, pad([m + 12 for m in VOICE[ch]], 4 * B + 0.4, v * 0.35, 2600), pan=0.2)
# 16 끝: 스네어 롤(빨라짐) → 17 드롭
t = 23.5
while t < 24.5 - 1e-6:
    k = (t - 23.5) / 1.0
    put("drums", t, snare(0.25 + 0.5 * k), pan=0.05)
    t += B / 4 if k < 0.5 else B / 8
put_end("fx", 24.5, riser(1.0, 0.6))
put("fx", 24.5, crash(1.0), pan=0.1)

# ───────── 화면 사건 → 효과음 ─────────
for t, k, v in EV:
    if k == "type":
        put("fx", t, key(0.9)); put("music", t, pluck(chord_tone(t, 2 + int(v) * 2, 2), 0.35, 0.5), pan=-0.2 + 0.2 * v)
    elif k == "impact":
        put("fx", t, impact(0.9 * v)); put("drums", t, kick(0.9)); kicks.append((t, 1.0))
    elif k == "thud":
        put("fx", t, thud(0.9 * v))
    elif k == "stamp":
        put("fx", t, thud(0.85 * v)); put("drums", t, clap(0.4 * v)); put("fx", t, tick(0.6))
    elif k == "tick":
        put("fx", t, tick(0.9 * v), pan=0.2)
    elif k == "whoosh":
        put_end("fx", t, whoosh(max(0.1, v), 0.55))
    elif k == "riser":
        put_end("fx", t, riser(v, 0.7))
    elif k == "reel":   # 슬롯 «드르륵»: 간격 0.03 → 0.09 로 느려지며 끝 시각 v 에 멈춤
        end, tt0 = v, t
        times = []
        x_ = end
        gap = 0.085
        while x_ > tt0 + 1e-4:
            times.append(x_)
            x_ -= gap
            gap = max(0.028, gap * 0.86)
        for q in times[1:]:
            put("fx", q, tick(0.55), pan=0.3 * np.sin(q * 40))
        put("fx", tt0, lp(noise(end - tt0 + 0.02), 2500) * np.linspace(0.12, 0.02, int((end - tt0 + 0.02) * SR)), 1.0)
    elif k == "typing":
        q = t
        while q < v - 1e-4:
            put("fx", q, key(0.35 + 0.15 * rng.random()), pan=rng.uniform(-0.3, 0.3))
            q += B / 8
    elif k == "land":
        ch = chord(t + 0.01)
        put("fx", t, tick(1.0)); put("fx", t, thud(0.5))
        put("music", t, bell(chord_tone(t, 3 + int(v) % 3, 2), 1.0, 0.45), pan=0.15)
        put("music", t, stab([m + 12 for m in VOICE[ch]], 0.28, 0.6))
    elif k == "bigland":
        ch = chord(t + 0.01)
        put("fx", t, impact(1.0)); put("drums", t, kick(1.1)); kicks.append((t, 1.0)); put("fx", t, crash(1.0))
        put("music", t, stab([m + 12 for m in VOICE[ch]] + [VOICE[ch][0] + 24], 1.0, 1.2))
        for j2 in range(5):
            put("music", t + j2 * 0.07, bell(chord_tone(t, 3 + j2, 2), 1.2, 0.3), pan=-0.4 + 0.2 * j2)
    elif k == "pop":
        put("music", t, bell(chord_tone(t, 4 + int(v), 2), 0.5, 0.4), pan=-0.3 + 0.3 * v); put("fx", t, tick(0.5))
    elif k == "flip":
        put("fx", t, flick(0.8)); put("music", t, pluck(chord_tone(t, 3 + int(v), 2), 0.18, 0.35))
    elif k == "ding":
        put("music", t, bell(chord_tone(t, 5 + int(v), 2), 1.4, 0.55)); put("music", t, bell(chord_tone(t, 3 + int(v), 2), 1.2, 0.3))
    elif k == "hit16":
        put("music", t, pluck(chord_tone(t, int(v), 2), 0.2, 0.55), pan=-0.4 if int(v) % 2 else 0.4); put("drums", t, hat(0.5))
    elif k == "snap":
        put("fx", t, tick(1.0)); put("music", t, bell(chord_tone(t, 6, 2), 0.6, 0.4))
    elif k == "fall":
        top = chord_tone(t, 4, 2)
        put("fx", t, glide(top, top - 12, v, 0.18))
    elif k == "drop":
        put("fx", t, impact(1.0)); kicks.append((t, 1.0))
        put("music", t, stab([m + 12 for m in VOICE[chord(t + 0.01)]], 0.6, 1.0))
    elif k == "stab":
        put("music", t, stab([m + 12 for m in VOICE[chord(t + 0.01)]], 0.45, 0.9))
    elif k == "shimmer":
        for j2 in range(6):
            put("music", t + j2 * B / 8, pluck(chord_tone(t, 2 + j2, 2), 0.35, 0.4), pan=-0.5 + 0.2 * j2)
# 끝: 화음 한 번 길게
put("music", 31.0, pad([48, 55, 60, 64], 2.0, 0.9, 2200))
put("music", 32.0, bell(chord_tone(32.0, 5, 2), 1.0, 0.3))

# ───────── 섞기: 킥 눌림 · 리버브 · 리미터 ─────────
duck = np.ones(N)
for t, v in kicks:
    i = int(t * SR)
    n = int(0.24 * SR)
    if i < N:
        seg_ = 1 - 0.5 * v * np.exp(-np.arange(min(n, N - i)) / SR / 0.07)
        duck[i:i + len(seg_)] = np.minimum(duck[i:i + len(seg_)], seg_)
for k in ("music", "bass"):
    bus[k] *= duck[:, None]
GAIN = {"drums": 0.95, "bass": 0.85, "music": 0.8, "fx": 0.8}
mix = sum(bus[k] * GAIN[k] for k in bus)
ir_n = int(1.8 * SR)
ir = np.stack([rng.standard_normal(ir_n) * np.exp(-np.arange(ir_n) / SR / 0.45) for _ in range(2)], 1)
ir = np.stack([lp(ir[:, c], 6000) for c in range(2)], 1) * 0.02
send = sum(bus[k] * SEND[k] for k in bus)
wet = np.stack([fftconvolve(send[:, c], ir[:, c])[:N] for c in range(2)], 1)
mix = mix + wet
mix = np.stack([hp(mix[:, c], 28) for c in range(2)], 1)
mix = mix[: int(DUR * SR)]
fade = np.ones(len(mix))
nf = int(0.25 * SR)
fade[-nf:] = np.linspace(1, 0, nf)
mix *= fade[:, None]
mix /= np.max(np.abs(mix)) + 1e-9
mix = np.tanh(1.6 * mix) / np.tanh(1.6)          # 부드러운 리미터
mix *= 10 ** (-1 / 20) / (np.max(np.abs(mix)) + 1e-9)
OUT = HERE / "audio.wav"
wavfile.write(OUT, SR, (mix * 32767).astype(np.int16))

rms = 20 * np.log10(np.sqrt((mix ** 2).mean()) + 1e-12)
clipped = int((np.abs(mix) >= 0.9999).sum())
print(f"{OUT.name}: {len(mix) / SR:.2f}초 · 최고점 -1.0 dBFS · RMS {rms:.1f} dBFS · 잘린 표본 {clipped}")
for a in range(0, int(DUR), 3):
    s_ = mix[a * SR:(a + 3) * SR]
    print(f"  {a:>2}-{a + 3:<2}초  {20 * np.log10(np.sqrt((s_ ** 2).mean()) + 1e-12):6.1f} dBFS")
