"""whatif-no-fatigue 전용 소리 — 배경음악(이 영상만을 위해 설계) + 효과음 시각표.

    python audio/make_sound.py
      → audio/bed.wav   배경음악(깜빡임 끊김 · 멈춤 포함)
      → sfx.json        효과음 시각표(시안 window.SFX 와 같은 시각)
    그다음 sound-kit 의 sfx_track.py 로 섞어 audio.wav 를 만든다(README 는 audio/cues.md).

과금 호출 · 받은 음원 없음. 전부 numpy 합성.
"""
import json
from pathlib import Path

import numpy as np
from scipy.signal import butter, lfilter

HERE = Path(__file__).resolve().parent
PROJ = HERE.parent
SR = 48000
DUR = 51.0
N = int(DUR * SR)
BPM = 120                  # 한 박 0.5초 → 장면 경계(3 · 7 · 12 · 17 · 22 · 28 · 33 · 38 · 42 · 47초)가 모두 박 위
EIGHTH = 0.25
rng = np.random.default_rng(11)

# 장면 시작(초) — index.html v2 와 같다
STARTS = [0, 3, 7, 12, 17, 22, 28, 33, 38, 42, 47]
# 깜빡임(장면 시작 기준) — index.html BLINKS 와 같다
BLINKS = {6: [(1.2, 1.7), (2.9, 3.4), (4.55, 5.05)], 9: [(0.45, 0.75), (1.2, 1.7), (2.05, 2.7)]}
STOP9 = 38 + 2.95          # 장면 9 마지막 깜빡임 = 음악 완전히 멈춤


def section(t):
    if t < 3: return "intro"
    if t < 12: return "groove"
    if t < 17: return "busy"
    if t < 22: return "brain"
    if t < 28: return "uneasy"
    if t < 33: return "blurry"
    if t < 38: return "drive"
    if t < STOP9: return "fade9"
    if t < 47: return "drone"
    return "outro"


# ---------------- 악기 ----------------
def tt(d): return np.arange(int(d * SR)) / SR
def mf(m): return 440.0 * 2 ** ((m - 69) / 12)
def bp(lo, hi): return butter(2, [lo / (SR / 2), hi / (SR / 2)], btype="band")
def hp(f): return butter(2, f / (SR / 2), btype="high")
def lp(f): return butter(2, f / (SR / 2), btype="low")


def kick(soft=False):
    t = tt(0.32); f = 46 + (60 if soft else 95) * np.exp(-t * 32)
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * (11 if soft else 8))
    return y * (0.6 if soft else 1.0)


def clap():
    t = tt(0.2); n = rng.standard_normal(len(t)); b, a = bp(1200, 5200)
    y = lfilter(b, a, n) * np.exp(-t * 24) * 1.6
    for k in (0.008, 0.017):  # 손뼉 겹침
        i = int(k * SR); y[i:] += lfilter(b, a, rng.standard_normal(len(t) - i)) * np.exp(-t[: len(t) - i] * 30) * 0.8
    return y * 0.45


def hat(open_=False):
    t = tt(0.16 if open_ else 0.05); b, a = hp(7000)
    return lfilter(b, a, rng.standard_normal(len(t))) * np.exp(-t * (25 if open_ else 90)) * 0.35


def pluck(m, d=0.45, bright=1.0, detune=0.0, vib=0.0):
    t = tt(d); f = mf(m) * 2 ** (detune / 1200)
    ph = 2 * np.pi * f * t + (vib * np.sin(2 * np.pi * 5.2 * t) if vib else 0)
    y = np.sin(ph) + 0.18 * np.sin(2 * ph) + bright * 0.32 * np.sin(4 * ph) * np.exp(-t * 22)
    return y * np.minimum(1, t / 0.003) * np.exp(-t * 7.5) * 0.32


def bass(m, d):
    t = tt(d); f = mf(m); ph = 2 * np.pi * f * t
    y = np.sin(ph) + 0.35 * np.sin(2 * ph) + 0.12 * np.sin(3 * ph)
    e = np.minimum(1, t / 0.006) * np.exp(-t * 2.6); e[-int(0.03 * SR):] *= np.linspace(1, 0, int(0.03 * SR))
    return y * e * 0.42


def pad(notes, d, bright=2200):
    t = tt(d); y = np.zeros(len(t))
    for m in notes:
        for det in (-6, 0, 6):
            f = mf(m) * 2 ** (det / 1200)
            for h in range(1, 6):
                y += np.sin(2 * np.pi * f * h * t + h * 0.7) / h
    b, a = lp(bright); y = lfilter(b, a, y)
    e = np.minimum(1, t / 0.35) * np.minimum(1, (d - t) / 0.45)
    return y * e * 0.025


def bell(m, d=2.2):
    t = tt(d); f = mf(m)
    y = np.sin(2 * np.pi * f * t) * np.exp(-t * 2.6) + 0.45 * np.sin(2 * np.pi * 2.76 * f * t) * np.exp(-t * 5.5) + 0.2 * np.sin(2 * np.pi * 5.4 * f * t) * np.exp(-t * 9)
    return y * np.minimum(1, t / 0.002) * 0.22


L = np.zeros(N); R = np.zeros(N)


def add(sig, t, gain=1.0, pan=0.0):
    i = int(round(t * SR)); m = min(len(sig), N - i)
    if i < 0 or m <= 0: return
    a = (pan + 1) * np.pi / 4
    L[i:i + m] += sig[:m] * gain * np.cos(a) * 1.414; R[i:i + m] += sig[:m] * gain * np.sin(a) * 1.414


# ---------------- 곡 설계 ----------------
MAJOR = [  # F장조 I – vi – IV – V (마디 2초)
    {"root": 41, "pad": [65, 69, 72], "mel": [72, None, 69, 72, 74, None, 72, 69]},
    {"root": 38, "pad": [62, 65, 69], "mel": [69, None, 65, 69, 72, None, 69, 65]},
    {"root": 46, "pad": [62, 65, 70], "mel": [70, None, 65, 70, 74, None, 72, 70]},
    {"root": 48, "pad": [64, 67, 72], "mel": [72, None, 67, 72, 76, 74, 72, None]},
]
MINOR = [  # D단조 i – VI – iv – V — 같은 동기를 느리고 비게
    {"root": 38, "pad": [62, 65, 69], "mel": [74, None, None, 72, 69, None, None, None]},
    {"root": 46, "pad": [62, 65, 70], "mel": [70, None, None, 69, 65, None, None, None]},
    {"root": 43, "pad": [62, 67, 70], "mel": [70, None, None, 69, 67, None, None, None]},
    {"root": 45, "pad": [61, 64, 69], "mel": [73, None, None, 76, 73, None, 69, None]},
]

steps = int(DUR / EIGHTH)
for k in range(steps):
    t = k * EIGHTH; sec = section(t); bar = int(t // 2); s = k % 8
    if sec in ("drone", "outro"): continue
    prog = MAJOR if sec in ("intro", "groove", "busy", "brain") else MINOR
    ch = prog[bar % 4]
    # 드럼
    if sec == "intro":
        if s in (0, 4): add(kick(), t, 0.8)
        if s % 2: add(hat(), t, 0.7, 0.3)
    elif sec in ("groove", "busy"):
        if s in (0, 3, 4): add(kick(), t, 0.9)
        if s in (2, 6): add(clap(), t, 0.9, -0.1)
        add(hat(open_=(s == 7)), t, 0.8 if s % 2 else 0.5, 0.3)
        if sec == "busy": add(hat(), t + 0.125, 0.45, -0.3)          # 16분 하이햇 — 바쁜 새벽 청소
    elif sec == "brain":
        if s in (0, 4): add(kick(soft=True), t, 0.7)                  # 심장 소리처럼 둥둥만
    elif sec in ("uneasy", "blurry"):
        if s in (0, 5): add(kick(soft=True), t, 0.85)
        if s == 4: add(clap(), t, 0.55)
        if s % 2 == 0: add(hat(), t, 0.4, 0.3)
    elif sec in ("drive", "fade9"):
        if s % 2 == 0: add(kick(), t, 0.75 if sec == "drive" else 0.5)  # 쉬지 않는 반복(200회)
        if s in (2, 6): add(clap(), t, 0.6 if sec == "drive" else 0.35)
        add(hat(), t, 0.4, 0.3)
    # 베이스
    if sec == "brain":
        if s == 0: add(bass(ch["root"], 1.9), t, 0.8)
    elif prog is MAJOR:
        if s in (0, 3, 4, 6): add(bass(ch["root"] + (12 if s == 6 else 0), 0.24), t, 0.9)
    else:
        if s in (0, 4): add(bass(ch["root"], 0.45), t, 0.9 if sec != "fade9" else 0.6)
    # 멜로디
    m = ch["mel"][s]
    if sec == "brain":   # 화음음 아르페지오, 어둡게(필터는 아래 구간 처리)
        arp = ch["pad"] + [ch["pad"][1] + 12]
        add(pluck(arp[s % 4] + 12, 0.5, bright=0.4), t, 0.5, 0.4 if s % 2 else -0.4)
    elif m is not None:
        if sec == "intro" or sec == "groove":
            add(pluck(m), t, 0.9, -0.15)
        elif sec == "busy":
            add(pluck(m + 12, 0.35), t, 0.55, -0.2); add(pluck(m, 0.4), t, 0.6, 0.2)
        elif sec == "uneasy":
            add(pluck(m, 0.6, detune=-9), t, 0.6, -0.25); add(pluck(m, 0.6, detune=9), t, 0.6, 0.25)   # 살짝 어긋난 두 줄
        elif sec == "blurry":
            add(pluck(m, 0.7, vib=1.6), t, 0.8, -0.1)                                                 # 술 취한 듯 흔들리는 음
        elif sec in ("drive", "fade9"):
            add(pluck(m, 0.4, detune=-12), t, 0.6 if sec == "drive" else 0.4, 0)
    # 패드(마디 첫 박)
    if s == 0 and sec in ("groove", "busy", "brain", "uneasy", "blurry", "drive", "fade9"):
        add(pad(ch["pad"], 2.0, 1600 if prog is MINOR else 2400), t, 0.9 if sec == "brain" else 0.6)

mus = np.stack([L, R], 1)

# 구간 처리 — 뇌 속(17–22초)은 먹먹하게
b, a = lp(1400); i0, i1 = int(17 * SR), int(22 * SR)
x = 0.15 * SR; seg = lfilter(b, a, mus[i0 - int(x):i1 + int(x)], axis=0)[int(x):int(x) + (i1 - i0)]
fade = np.ones(i1 - i0); r = int(0.15 * SR); fade[:r] = np.linspace(0, 1, r); fade[-r:] = np.linspace(1, 0, r)
mus[i0:i1] = mus[i0:i1] * (1 - fade[:, None]) + seg * fade[:, None] * 1.25

# 장면 9 — 마지막 깜빡임에서 테이프가 멈추듯 느려지며 멈춤
i_stop = int(STOP9 * SR); ln = int(0.45 * SR)
rate = np.linspace(1, 0, ln) ** 1.3; pos = np.cumsum(rate)
src = mus[i_stop:i_stop + int(pos[-1]) + 2].copy()
stop = np.stack([np.interp(pos, np.arange(len(src)), src[:, c]) for c in (0, 1)], 1) * np.linspace(1, 0, ln)[:, None]
mus[i_stop:] = 0; mus[i_stop:i_stop + ln] = stop

# 장면 10(42–47) — 아주 낮은 바탕음(D단조 낮은 패드)
drone = pad([38, 45, 50], 5.6, 700) * 1.3
add_d = np.stack([drone, drone], 1); j = int(41.6 * SR); mus[j:j + len(drone)] += add_d[: N - j] if j + len(drone) > N else add_d
# 장면 11(47–51) — 가볍게 다시: 처음 동기를 오르골로
L[:] = 0; R[:] = 0
for q, m in enumerate([72, 69, 72, 74, 72, 69, 67, 69]):
    add(bell(m), 47.0 + q * 0.5, 0.9, -0.2 + 0.05 * q)
add(pad([65, 69, 72], 4.0, 2400), 47.0, 0.7); add(bass(41, 3.5), 47.0, 0.5)
for m in (65, 69, 72, 77): add(bell(m, 3.0), 50.0, 0.55)
mus += np.stack([L, R], 1)
mus[-int(0.6 * SR):] *= np.linspace(1, 0, int(0.6 * SR))[:, None]

# 깜빡임 — 화면이 꺼지는 동안 음악도 꺼짐(앞뒤 15ms)
gate = np.ones(N)
for no, wins in BLINKS.items():
    for a0, b0 in wins:
        s0, e0 = int((STARTS[no - 1] + a0) * SR), int((STARTS[no - 1] + b0) * SR); r = int(0.015 * SR)
        gate[s0:e0] = 0; gate[s0 - r:s0] = np.minimum(gate[s0 - r:s0], np.linspace(1, 0, r)); gate[e0:e0 + r] = np.minimum(gate[e0:e0 + r], np.linspace(0, 1, r))
mus *= gate[:, None]

mus /= max(1e-9, np.abs(mus).max()) / 0.8


def write(path, y):
    import wave
    with wave.open(str(path), "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(y, -1, 1) * 32767).astype("<i2").tobytes())


write(HERE / "bed.wav", mus)

# ---------------- 효과음 시각표(시안 window.SFX 와 같은 시각) ----------------
LOCAL = {  # index.html sfxLocal 와 같은 값 · 이름 → 효과음
  1: [[0.1, "제목 등장"], [0.45, "제목 둘째 줄"], [0.5, "하품"], [1.4, "하품"]],
  2: [[0.5, "말풍선 퐁"], [0.8, "말풍선 퐁"], [1.1, "말풍선 퐁"], [1.4, "말풍선 퐁"], [1.9, "빈 말풍선"], [1.5, "자막 뒤"]],
  3: [[0.2, "불 꺼짐"], [0.5, "불 꺼짐"], [0.8, "불 꺼짐"], [1.1, "불 꺼짐"], [2.0, "도장"], [2.6, "도장"], [3.2, "도장"], [3.8, "도장"]],
  4: [[0.5, "가구 쿵"], [1.1, "가구 쿵"], [1.7, "가구 쿵"], [2.3, "가구 쿵"], [2.9, "가구 쿵"], [3.5, "가구 쿵"], [4.1, "완료 딩"]],
  5: [[0.3, "구슬 톡"], [1.3, "구슬 톡"], [2.3, "구슬 톡"], [3.3, "구슬 톡"], [2.0, "신호 끊김"]],
  6: [[1.2, "깜빡(음악 끊김)"], [2.9, "깜빡(음악 끊김)"], [4.55, "깜빡(음악 끊김)"]],
  7: [[0.7, "틀림 삑"], [2.0, "틀림 삑"], [3.3, "틀림 삑"]],
  8: [[0.3, "들기"], [1.4, "들기"], [2.5, "들기"], [3.6, "들기"], [4.6, "200 도착"]],
  9: [[0.45, "깜빡(음악 끊김)"], [1.2, "깜빡(음악 끊김)"], [2.05, "깜빡(음악 끊김)"], [2.95, "음악 멈춤"]],
  10: [[0.4, "계기판"], [2.5, "바늘 빨강"]],
  11: [[0.6, "하품"], [1.6, "기지개"], [0.4, "곡 다시"]],
}
MAP = {  # 화면 사건 → (효과음, 크기). None = 음악으로만 표현
  "제목 등장": ("pop", 1.0), "제목 둘째 줄": ("accent", 0.9), "하품": ("fall", 0.45), "말풍선 퐁": ("pop", 0.7), "빈 말풍선": ("question", 0.8),
  "자막 뒤": None, "불 꺼짐": ("click", 1.2), "도장": ("lock", 0.9), "가구 쿵": ("shift", 1.0), "완료 딩": ("ding", 0.6),
  "구슬 톡": ("tick", 0.8), "신호 끊김": ("warn", 0.7), "깜빡(음악 끊김)": None, "틀림 삑": ("wrong", 0.85), "들기": ("step", 0.7),
  "200 도착": ("check", 0.9), "음악 멈춤": None, "계기판": ("tag", 0.6), "바늘 빨강": ("warn", 0.8), "기지개": ("rise", 0.5), "곡 다시": None,
}
ev = []
for no, items in LOCAL.items():
    for at, nm in items:
        m = MAP[nm]
        if m: ev.append({"t": round(STARTS[no - 1] + at, 3), "name": m[0], "gain": m[1], "scene": no, "what": nm})
for no in range(2, 12):   # 장면이 휙 넘어갈 때(카메라 휙)
    ev.append({"t": STARTS[no - 1], "name": "swipe", "gain": 0.6, "scene": no, "what": "장면 전환"})
ev.sort(key=lambda e: e["t"])
(PROJ / "sfx.json").write_text(json.dumps(ev, ensure_ascii=False, indent=1), encoding="utf-8")
print(f"bed.wav {DUR}s · sfx.json {len(ev)}개")
