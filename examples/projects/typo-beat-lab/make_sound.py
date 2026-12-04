"""typo-beat-lab 전용 곡 + 효과음(코드 합성, 받은 음원 없음, 돈 드는 호출 없음).

timeline.json(박 목록)을 읽어 화면 사건과 같은 박에 소리를 놓는다.
곡 설계: D 단조 · 120BPM · 12마디(24초). 구간마다 편성을 바꾼다 → audio/cues.md
실행: python make_sound.py  → audio.wav (48kHz 스테레오)
"""
import json
from pathlib import Path

import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve

HERE = Path(__file__).parent
TL = json.loads((HERE / "timeline.json").read_text(encoding="utf-8"))
SR = 48000
B = TL["beat"]
DUR = TL["duration"]
N = int(DUR * SR)
rng = np.random.default_rng(1207)

# 버스(악기 묶음): 나중에 크기 · 리버브를 따로 준다
bus = {k: np.zeros((N, 2)) for k in ["drums", "bass", "keys", "fx", "pad"]}


def mtof(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def tt(d):
    return np.arange(int(d * SR)) / SR


def put(name, b, y, gain=1.0, pan=0.0):
    """박 b 에 소리 y(모노)를 더한다. 소리의 «타격점»이 박 위에 오도록 0번 표본이 박."""
    i = int(round(b * B * SR))
    if i >= N or len(y) == 0:
        return
    y = y[: N - i] * gain
    l, r = np.sqrt(0.5 * (1 - pan)), np.sqrt(0.5 * (1 + pan))
    bus[name][i:i + len(y), 0] += y * l
    bus[name][i:i + len(y), 1] += y * r


def put_end(name, b_end, y, gain=1.0, pan=0.0):
    """소리의 끝이 박 b_end 에 오도록(올라가는 소리 · 떨어지는 소리는 «도착»이 박)."""
    put(name, b_end - len(y) / SR / B, y, gain, pan)


def env(n, a=0.002, d=0.2, s=0.0, r=0.05, hold=None):
    t = np.arange(n) / SR
    e = np.where(t < a, t / max(a, 1e-6), 1.0)
    dec = np.exp(-(t - a) / max(d, 1e-6))
    e = np.where(t >= a, s + (1 - s) * dec, e)
    if hold is not None:
        k = int(hold * SR)
        if k < n:
            rel = np.exp(-np.arange(n - k) / SR / max(r, 1e-6))
            e[k:] = e[k] * rel
    return e


def lp(y, f, order=2):
    return sosfilt(butter(order, min(f, SR / 2 - 100) / (SR / 2), "low", output="sos"), y)


def hp(y, f, order=2):
    return sosfilt(butter(order, f / (SR / 2), "high", output="sos"), y)


def bp(y, f0, f1, order=2):
    return sosfilt(butter(order, [f0 / (SR / 2), f1 / (SR / 2)], "band", output="sos"), y)


def saw(f, d):
    t = tt(d)
    return 2 * ((t * f) % 1.0) - 1


def square(f, d, duty=0.5):
    t = tt(d)
    return np.where((t * f) % 1.0 < duty, 1.0, -1.0)


def sine(f, d, ph=0):
    return np.sin(2 * np.pi * f * tt(d) + ph)


def noise(d):
    return rng.uniform(-1, 1, int(d * SR))


# ───────── 악기 ─────────
def kick(d=0.45, f0=160, f1=42, punch=1.0):
    t = tt(d)
    f = f1 + (f0 - f1) * np.exp(-t * 28)
    ph = 2 * np.pi * np.cumsum(f) / SR
    body = np.sin(ph) * np.exp(-t * 7)
    click = lp(noise(0.006), 6000) * punch * 0.5
    body[: len(click)] += click
    return np.tanh(body * 1.6)


def snare(d=0.25, tone=190):
    t = tt(d)
    n = bp(noise(d), 1200, 9000) * np.exp(-t * 18)
    b = np.sin(2 * np.pi * tone * t) * np.exp(-t * 25)
    return 0.8 * n + 0.6 * b


def clap(d=0.3):
    y = np.zeros(int(d * SR))
    for k, off in enumerate([0, 0.011, 0.022]):
        i = int(off * SR)
        seg = bp(noise(d - off), 900, 5000) * np.exp(-tt(d - off) * (60 if k < 2 else 14))
        m = min(len(y) - i, len(seg)); y[i:i + m] += seg[:m]
    return y * 0.7


def hat(d=0.06, open_=False):
    d = 0.28 if open_ else d
    t = tt(d)
    return hp(noise(d), 7500) * np.exp(-t * (14 if open_ else 70))


def tom(note, d=0.35):
    t = tt(d)
    f = mtof(note) * (1 + 0.6 * np.exp(-t * 30))
    ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph) * np.exp(-t * 9) + 0.15 * lp(noise(d), 2500) * np.exp(-t * 30)


def crash(d=1.6):
    t = tt(d)
    return hp(noise(d), 4000) * np.exp(-t * 2.6) * 0.6


def pluck(note, d=0.5, bright=5000):
    f = mtof(note)
    y = 0.6 * saw(f, d) + 0.4 * square(f * 1.002, d, 0.3)
    y = lp(y, bright) * env(len(y), 0.002, 0.18)
    return y


def bell(note, d=1.2):
    f = mtof(note)
    t = tt(d)
    mod = np.sin(2 * np.pi * f * 3.5 * t) * 2.2 * np.exp(-t * 4)
    return np.sin(2 * np.pi * f * t + mod) * np.exp(-t * 3.2)


def ding2(d=1.4):
    """엘리베이터 도착 종(두 음)."""
    a = bell(88, d)
    b = bell(84, d - 0.18)
    y = a.copy()
    i = int(0.18 * SR)
    y[i:i + len(b)] += b
    return y * 0.5


def chord_notes(root, kind):
    iv = {"m": [0, 3, 7, 10, 14], "M": [0, 4, 7, 11, 14], "sus": [0, 5, 7, 10, 14]}[kind]
    return [root + x for x in iv]


def stab(notes, d, timbre):
    """드롭의 박마다 음색이 바뀌는 화음 타격(글꼴이 바뀌는 것과 같은 박)."""
    y = np.zeros(int(d * SR))
    for k, m in enumerate(notes):
        f = mtof(m)
        if timbre == "poster":     # 굵은 톱니 묶음
            v = sum(saw(f * c, d) for c in (0.995, 1.0, 1.005)) / 3; v = lp(v, 3200)
        elif timbre == "classic":  # 피아노 결(배음이 빨리 사라짐)
            t = tt(d); v = sum(np.sin(2 * np.pi * f * h * t) * np.exp(-t * (2.5 + h * 1.5)) / h for h in (1, 2, 3, 4))
        elif timbre == "brush":    # 거친 붓: 잡음 섞인 낮은 소리
            v = 0.6 * lp(saw(f, d), 1400) + 0.4 * bp(noise(d), f * 0.9, f * 3.2)
        elif timbre == "sf":       # 사각파 + 아래로 미끄러짐
            t = tt(d); ff = f * (1 + 0.5 * np.exp(-t * 25)); ph = 2 * np.pi * np.cumsum(ff) / SR
            v = np.sign(np.sin(ph)) * 0.6; v = lp(v, 4200)
        elif timbre == "pop":      # 밝은 뜯는 소리
            v = pluck(m + 12, d, 9000)
        elif timbre == "diary":    # 부드러운 사인
            v = sine(f, d) * 0.9 + 0.1 * sine(f * 2, d)
        elif timbre == "fairy":    # 종소리
            v = bell(m + 12, d) * 0.8
        else:                      # game: 칩튠 아르페지오
            t = tt(d); step = (np.floor(t / 0.03) % 3).astype(int)
            ff = f * np.array([1, 1.26, 1.5])[step]; ph = 2 * np.pi * np.cumsum(ff) / SR
            v = np.sign(np.sin(ph)) * 0.5
        y += v / len(notes)
    e = env(len(y), 0.003, 0.22 if timbre not in ("fairy", "classic") else 0.5, 0.0)
    return y * e * 1.6


def bass(note, d):
    f = mtof(note)
    y = sine(f, d) + 0.35 * lp(saw(f, d), 600)
    return np.tanh(y * 1.4) * env(len(y), 0.004, 0.6, 0.6, 0.05, hold=d - 0.05)


def pad(notes, d, cutoff=1800):
    y = np.zeros(int(d * SR))
    for m in notes:
        f = mtof(m)
        y += sum(saw(f * c, d) for c in (0.997, 1.003)) / 2
    y = lp(y / len(notes), cutoff)
    t = tt(d)
    a = np.minimum(1, t / 0.4) * np.minimum(1, (d - t) / 0.4)
    return y * a


def riser(d, f0=300, f1=5000):
    """잡음이 위로 쓸려 올라가며 커지는 소리(끝이 박)."""
    n = int(d * SR)
    y = noise(d)
    out = np.zeros(n)
    hop = 512
    for s in range(0, n, hop):
        k = s / n
        fc = f0 * (f1 / f0) ** k
        seg = y[max(0, s - 2048): s + hop]
        out[s:s + hop] = bp(seg, fc * 0.7, min(fc * 1.4, SR / 2 - 200))[-len(out[s:s + hop]):]
    return out * np.linspace(0.05, 1, n) ** 2


def glide(f0, f1, d):
    t = tt(d)
    f = f0 * (f1 / f0) ** (t / d)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.minimum(1, t / 0.02)


def reverse_cymbal(d=0.5):
    return crash(d)[::-1] * 0.8


def reverb(x, sec=1.6, wet=0.25):
    n = int(sec * SR)
    t = np.arange(n) / SR
    ir = rng.normal(0, 1, (n, 2)) * np.exp(-t * 4.5)[:, None]
    ir[:, 0] = lp(ir[:, 0], 6000); ir[:, 1] = lp(ir[:, 1], 6000)
    out = np.stack([fftconvolve(x[:, c], ir[:, c])[: len(x)] for c in (0, 1)], 1)
    out /= (np.max(np.abs(out)) + 1e-9) / (np.max(np.abs(x)) + 1e-9)
    return x + wet * out


# ───────── 박 목록에서 사건 꺼내기 ─────────
EV = TL["events"]
def evs(kind):
    return [e for e in EV if e["kind"] == kind]


D = 50  # D3 (근음)
cues = []  # (박, 무엇) — cues.md 용
def cue(b, what):
    cues.append((b, what))

# ===== 마디 1–2 (박 0–8) S1 획 조립: 북 없이, 획 하나 = 뜯는 음 하나 =====
put("pad", 0, pad([D + 12, D + 15, D + 19, D + 26], 4.0, 900), 0.18)
put("drums", 0, kick(0.4, 120, 40, 0.3), 0.55); cue(0, "약한 킥 + 패드(첫 점)")
for e in evs("stroke"):
    put("keys", e["b"], pluck(e["note"], 0.45, 4200), 0.42, pan=-0.3 + 0.05 * e["i"])
    put("fx", e["b"], hat(0.03), 0.18, pan=0.3)
cue(0.5, "획 13개 = 뜯는 음 13개(8분음표, D단조 5음 음계로 오르내림)")
b = evs("flip")[0]["b"]
put("drums", b, kick(0.5, 170, 40), 0.9)
put("keys", b, stab(chord_notes(D + 12, "m"), 0.9, "poster"), 0.5)
put("fx", b, crash(1.2), 0.35)
put_end("fx", b, riser(1.0, 400, 6000), 0.25)
cue(b, "완성 · 색 뒤집기: 킥 + 화음 + 심벌(올라가는 잡음이 이 박에 도착)")

# ===== 마디 3–4 (박 8–16) S2 글자 드럼: 공이 떨어질 때마다 북, 낱말 자리마다 음높이 =====
TOM = {(0, 0): 50, (0, 1): 53, (0, 2): 57, (1, 0): 45, (1, 1): 48, (1, 2): 52}
for e in evs("bounce"):
    put("drums", e["b"], tom(TOM[(e["row"], e["col"])] , 0.4), 0.75, pan=-0.35 + 0.35 * e["col"])
    put("drums", e["b"], kick(0.3, 140, 50, 0.4), 0.45)
cue(8, "공이 낱말에 떨어질 때마다 탐(낱말 자리마다 음높이 다름) + 약한 킥")
for k in range(8, 16):
    if k >= 12:
        put("drums", k + 0.5, hat(), 0.25)
put("bass", 8, bass(D - 12 + 10, 4.0 - 0.02), 0.5)    # Bb
put("bass", 12, bass(D - 12 + 3, 4.0 - 0.02), 0.5)    # F
put("pad", 8, pad([D + 10, D + 14, D + 17], 4.0, 1200), 0.14)
put("pad", 12, pad([D + 3, D + 7, D + 10 + 2], 4.0, 1200), 0.14)
cue(12, "반 박 하이햇 시작")
put_end("fx", 16, riser(2.0, 200, 7000), 0.4)
put_end("fx", 16, glide(220, 880, 0.5), 0.12)
put("drums", 16, kick(0.5, 170, 40), 1.0); put("fx", 16, crash(1.6), 0.45)
cue(15, "공이 커지며 글자 뒤로 → 올라가는 잡음이 16 에 도착, 16 킥 + 심벌")

# ===== 마디 5–6 (박 16–24) S3 엘리베이터: 4박 킥, 16분 하이햇, 층마다 한 음씩 오름 =====
for k in range(16, 24):
    if k < 22:
        put("drums", k, kick(), 0.85)
    for s in range(4):
        put("drums", k + s * 0.25, hat(0.04), 0.16 if s % 2 else 0.24, pan=0.2)
    if k % 2 == 1:
        put("drums", k, clap(), 0.4)
put("bass", 16, bass(D - 12 + 5, 2.98), 0.55)   # G
put("bass", 18, bass(D - 12 + 7, 2.98), 0.55)   # A
put("bass", 20, bass(D - 12 + 10, 1.98), 0.55)  # Bb
put("bass", 22, bass(D - 12 + 12, 1.98), 0.55)  # C
for e in evs("floor"):
    put("keys", e["b"], pluck(62 + [0, 3, 5, 7][e["i"]] + 12, 0.5, 6000), 0.45)
    put("fx", e["b"], tom(40 + 3 * e["i"], 0.3), 0.35)
cue(17, "줄이 한 층 올라올 때마다 한 음씩 오르는 음 + 낮은 쿵")
put("fx", evs("ding")[0]["b"], ding2(), 0.5); cue(21, "도착 종(두 음)")
for e in evs("hop"):
    put("keys", e["b"], pluck(86 - 2 * e["i"], 0.18, 8000), 0.22, pan=0.4)
cue(21, "마지막 줄 글자 튀기 = 16분음표 높은 뜯는 음")
for e in evs("exit"):
    put_end("fx", e["b"] + 0.25, glide(400, 1600, 0.12), 0.12, pan=-0.3 + 0.2 * e["i"])
    put("fx", e["b"], hat(0.05), 0.3)
cue(22, "줄 퇴장(8분음표) = 짧게 올라가는 휙")

# ===== 마디 7 (박 24–28) S4 팔레트 빌드업: 칩 낙하 → 강조가 빨라짐 → 28 에 터짐 =====
CHIP_NOTES = [74, 77, 81, 86]
for e in evs("chip"):
    put("keys", e["b"], bell(CHIP_NOTES[e["i"]], 0.6), 0.28)
    put("drums", e["b"], kick(0.25, 130, 55, 0.2), 0.4)
cue(24, "칩 4장 낙하 = 종소리 4음(8분음표)")
for e in evs("hl"):
    put("drums", e["b"], snare(), 0.45 + 0.08 * e["i"])
cue(26, "강조 6번(8분 → 16분으로 빨라짐) = 스네어 롤")
put_end("fx", 28, riser(2.0, 300, 9000), 0.55)
put_end("fx", 28, reverse_cymbal(0.5), 0.35)
put("pad", 24, pad([D + 12, D + 15, D + 19, D + 24], 2.0, 700) * np.linspace(0.3, 1.0, int(2.0 * SR)), 0.22)
put("bass", 24, bass(D - 12, 1.98), 0.35)
cue(26, "올라가는 잡음 + 거꾸로 심벌, 끝이 28(드롭)")

# ===== 마디 8–9 (박 28–36) S5 드롭: 4박 킥, 2 · 4박 박수, 박마다 음색이 바뀌는 화음 =====
CHORDS = [(D + 12, "m")] * 4 + [(D + 8 + 12, "M")] * 2 + [(D + 10 + 12, "M")] * 2   # Dm Dm Dm Dm Bb Bb C C
BASSN = [D - 12] * 4 + [D - 12 + 8] * 2 + [D - 12 + 10] * 2
put("fx", 28, crash(1.8), 0.5)
for e in evs("genre"):
    k = e["b"]
    put("drums", k, kick(), 1.0)
    if e["i"] % 2 == 1:
        put("drums", k, clap(), 0.6)
    put("drums", k + 0.5, hat(open_=True), 0.18)
    put("drums", k + 0.25, hat(), 0.1); put("drums", k + 0.75, hat(), 0.1)
    root, kind = CHORDS[e["i"]]
    put("keys", k, stab(chord_notes(root, kind)[:4], 0.48, e["g"]), 0.6, pan=0.15 * ((-1) ** e["i"]))
    put("bass", k, bass(BASSN[e["i"]], 0.46), 0.7)
    put("bass", k + 0.5, bass(BASSN[e["i"]] + 12, 0.22), 0.35)
cue(28, "드롭: 박마다 글꼴이 바뀌면 화음 음색도 바뀜(포스터=톱니, 고전=피아노결, 붓=거친 잡음, SF=사각파, 팝=뜯음, 일기=사인, 동화=종, 게임=칩튠)")
for e in evs("label"):
    put("fx", e["b"], hat(0.02), 0.2, pan=0.5)

# ===== 마디 10 (박 36–40) S6 쉼(브레이크): 다 빠지고 착지 한 번 =====
put("pad", 36, pad([D + 12, D + 17, D + 21], 4.0, 600), 0.16)
put("keys", evs("shwi")[0]["b"], bell(81, 0.5), 0.15)
cue(36, "브레이크: 북 · 베이스 빠짐, 낮은 패드만 + «쉬» 등장 작은 종")
put("fx", evs("hang")[0]["b"], tom(64, 0.15), 0.12)
put_end("fx", 38, glide(1400, 160, 0.5), 0.22)
cue(37.5, "ㅁ 이 떨어지는 휘파람(높음 → 낮음), 끝이 38")
land = evs("land")[0]["b"]
put("drums", land, kick(0.7, 190, 32), 1.1)
put("drums", land, tom(38, 0.6), 0.6)
put("bass", land, bass(D - 12, 1.9), 0.5)
cue(land, "착지: 깊은 킥 + 낮은 탐 + 베이스")
put("keys", evs("rest_text")[0]["b"], bell(86, 1.0), 0.22)
put_end("fx", 40, riser(1.0, 300, 6000), 0.3)
cue(39, "«쉼도 박자다» 종, 40 으로 올라가는 잡음")

# ===== 마디 11–12 (박 40–48) S7 줌 아웃 고리: 다시 꽉 찬 박 → 46 마지막 화음 =====
put("fx", 40, crash(1.6), 0.45)
SEC = [(40, D - 12 + 8, (D + 8 + 12, "M")), (42, D - 12 + 10, (D + 10 + 12, "M")), (44, D - 12, (D + 12, "m"))]
for b0, bn, (cr, ck) in SEC:
    put("bass", b0, bass(bn, 1.98), 0.55)
    put("pad", b0, pad(chord_notes(cr, ck)[:4], 2.0, 1600), 0.16)
for k in range(40, 46):
    put("drums", k, kick(), 0.9)
    put("drums", k + 0.5, hat(), 0.22)
    if k % 2 == 1:
        put("drums", k, clap(), 0.5)
for e in evs("zoom1") + evs("zoom2"):
    put("fx", e["b"], crash(1.0), 0.3)
    put("keys", e["b"], stab(chord_notes(D + 12 + (10 if e["kind"] == "zoom1" else 0), "M" if e["kind"] == "zoom1" else "m")[:4], 0.5, "poster"), 0.45)
    put_end("fx", e["b"], riser(0.5, 800, 8000), 0.18)
cue(42, "줌 아웃 도착 두 번(42 · 44) = 화음 타격 + 심벌, 직전에 짧은 쓸림")
SEQ = [62, 65, 69, 72, 74, 77, 81, 86]
for e in evs("light"):
    put("keys", e["b"], pluck(SEQ[e["i"]], 0.3, 7000), 0.38, pan=-0.5 + e["i"] / 7)
cue(44, "줄 8개 불 켜짐 = 16분음표로 오르는 음 8개(시퀀서)")
fin = evs("collapse")[0]["b"]
put_end("fx", fin, reverse_cymbal(0.5), 0.4)
put("drums", fin, kick(0.8, 180, 35), 1.1)
put("fx", fin, crash(2.0), 0.5)
put("keys", fin, stab(chord_notes(D + 12, "m"), 1.0, "classic"), 0.6)
put("pad", fin, pad(chord_notes(D + 12, "m") + [D + 24], 2.0, 2200), 0.3)
put("bass", fin, bass(D - 12, 1.9), 0.6)
cue(fin, "한 점으로 모임: 마지막 Dm9 화음 + 깊은 킥 + 심벌, 48 까지 울림")

# ───────── 섞기 ─────────
GAIN = {"drums": 0.9, "bass": 0.8, "keys": 0.75, "fx": 0.7, "pad": 0.8}
WET = {"drums": 0.08, "bass": 0.0, "keys": 0.22, "fx": 0.25, "pad": 0.3}
mix = np.zeros((N, 2))
for k, y in bus.items():
    y = reverb(y, 1.6, WET[k]) if WET[k] > 0 else y
    mix += y * GAIN[k]
# 킥이 칠 때 패드 · 건반을 살짝 눌러 숨 쉬게(사이드체인 흉내)
side = np.ones(N)
for e in [x for x in range(48)]:
    i = int(e * B * SR); n = int(0.18 * SR)
    if i < N:
        side[i:i + n] = np.minimum(side[i:i + n], 0.6 + 0.4 * np.linspace(0, 1, len(side[i:i + n])))
mix = mix - (bus["pad"] * GAIN["pad"]) * (1 - side)[:, None]
mix = hp(mix.T, 25).T
# 끝 0.3초 페이드
f = int(0.3 * SR); mix[-f:] *= np.linspace(1, 0, f)[:, None]
# 부드러운 리미터
peak = np.max(np.abs(mix))
mix = np.tanh(mix / peak * 1.3) / np.tanh(1.3) * 0.89

out = HERE / "audio.wav"
pcm = (np.clip(mix, -1, 1) * 32767).astype("<i2")
import wave
with wave.open(str(out), "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())

# 곡 설계 기록
(HERE / "audio").mkdir(exist_ok=True)
lines = ["# typo-beat-lab 소리 설계 (코드 합성 · 이 영상 전용)", "",
         "- D 단조 · 120BPM(한 박 0.5초) · 12마디 · 24초. 사건 시각은 모두 `timeline.json` 의 박 번호에서 가져옴(화면과 같은 파일).",
         "- 화음 진행: Dm(1–2) · Bb–F(3–4) · G–A–Bb–C(5–6) · Dm(7) · Dm–Bb–C(8–9 드롭) · Dm 패드(10 브레이크) · Bb–C–Dm(11–12)",
         "- 구간: 북 없음(1–2) → 글자 드럼(3–4) → 4박 킥 + 16분 하이햇(5–6) → 빌드업(7) → 드롭(8–9) → 브레이크(10) → 다시 꽉 참 → 마지막 화음(11–12)", "",
         "| 박 | 초 | 소리 |", "|---|---|---|"]
for b, w_ in sorted(cues, key=lambda c: c[0]):
    lines.append(f"| {b:g} | {b * B:.2f} | {w_} |")
(HERE / "audio" / "cues.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
print("audio.wav", f"{DUR}s", "peak", round(float(np.max(np.abs(mix))), 3))
