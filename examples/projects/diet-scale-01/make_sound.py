"""diet-scale-01 전용 배경음 · 효과음 (코드 합성, 받은 음원 없음).
    python -I -X utf8 make_sound.py   →  audio/bed.wav · sfx.json · audio/cues.md
그 뒤 sound-kit 의 sfx_track.py 로 낭독 + 배경음 + 효과음을 audio.wav 하나로 섞는다(맨 아래 안내).

곡 설계 — «정보성 영상 밑에 깔리는 조용한 바닥»
- F장조 · 90BPM(한 마디 2.67초) · 진행 Fmaj7 → Am7 → Dm9 → B♭maj7 (따뜻하고 결론을 서두르지 않는 진행)
- 악기: 낮게 거른 패드(어긋난 톱니파 3겹) · 부드러운 전자 피아노(사인 + 약한 배음, 빨리 사라짐) · 아주 작은 셰이커 · 운동 구간만 작은 킥
- 구간: 도입(벨 동기 F-A-C-E) → 설명(패드 + 피아노) → 연구 카드(셰이커 빼서 가볍게) → 운동(킥 · 셰이커로 박 살림)
        → 단백질(설명과 같음) → 주의(패드만, 더 작게) → 정리 · 끝(벨 동기 다시, 마지막 3초 페이드)
- 낭독이 나오는 동안 배경음을 4dB 낮춤(덕킹), 말 사이 쉼에 살짝 올라옴
"""
import json, wave
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
(HERE / "audio").mkdir(exist_ok=True)
SR = 48000
D = json.loads((HERE / "data.js").read_text(encoding="utf-8").split("=", 1)[1].strip().rstrip(";"))
TL = json.load(open(HERE / "timeline.json", encoding="utf-8"))
TOTAL = D["total"]; N = int(TOTAL * SR)
BPM = 90; BEAT = 60 / BPM; BAR = 4 * BEAT
S = {s["no"]: s for s in D["scenes"]}

def hz(m): return 440 * 2 ** ((m - 69) / 12)
CH = [[53, 57, 60, 64], [57, 60, 64, 67], [50, 57, 60, 64], [46, 53, 57, 62]]   # Fmaj7 Am7 Dm9(근음 빼고 9음 E) B♭maj7
ROOT = [41, 45, 38, 46]

# 구간: (시작, 끝, 이름)
SEC = [(0, S[4]["start"], "intro"), (S[4]["start"], S[12]["start"], "explain"), (S[12]["start"], S[13]["start"], "cite"),
       (S[13]["start"], S[16]["start"], "explain"), (S[16]["start"], S[17]["start"], "cite"), (S[17]["start"], S[21]["start"], "explain"),
       (S[21]["start"], S[27]["start"], "workout"), (S[27]["start"], S[29]["start"], "explain"), (S[29]["start"], S[30]["start"], "warn"),
       (S[30]["start"], TOTAL, "outro")]
def section(t):
    for a, b, n in SEC:
        if a <= t < b: return n
    return "outro"

t = np.arange(N) / SR
out = np.zeros((N, 2), np.float32)
rng = np.random.default_rng(7)

def add(sig, start, gain=1.0, pan=0.0):
    i = int(start * SR); j = min(N, i + len(sig))
    if j <= i: return
    s = sig[: j - i] * gain
    out[i:j, 0] += s * (1 - pan) * .5 * 2 ** .5 * .7071 * 2 ** .5
    out[i:j, 1] += s * (1 + pan) * .5 * 2 ** .5 * .7071 * 2 ** .5

def env(n, a, r):
    e = np.ones(n); ai = int(a * SR); ri = int(r * SR)
    if ai: e[:ai] = np.linspace(0, 1, ai)
    if ri: e[-ri:] *= np.linspace(1, 0, ri)
    return e

def lowpass(x, cut):
    k = np.exp(-2 * np.pi * cut / SR); y = np.zeros_like(x); acc = 0.0
    for i in range(len(x)): acc = (1 - k) * x[i] + k * acc; y[i] = acc
    return y

# ---- 패드: 마디마다 화음, 어긋난 톱니파를 FFT 로 거름(빠르게)
def pad(notes, dur):
    n = int(dur * SR); tt = np.arange(n) / SR; x = np.zeros(n)
    for m in notes:
        for d in (-0.08, 0, 0.07):
            f = hz(m) * 2 ** (d / 12); ph = rng.random()
            x += 2 * ((tt * f + ph) % 1) - 1
    X = np.fft.rfft(x); fr = np.fft.rfftfreq(n, 1 / SR); X *= 1 / (1 + (fr / 900) ** 4); x = np.fft.irfft(X, n)
    x /= (np.abs(x).max() + 1e-9)
    return x * env(n, .9, 1.0)

def epiano(m, dur=1.6):
    n = int(dur * SR); tt = np.arange(n) / SR; f = hz(m)
    x = np.sin(2 * np.pi * f * tt) + .25 * np.sin(2 * np.pi * 2 * f * tt) * np.exp(-tt * 6) + .08 * np.sin(2 * np.pi * 3 * f * tt) * np.exp(-tt * 9)
    return x * np.exp(-tt * 2.2) * env(n, .004, .2)

def bell(m, dur=2.2):
    n = int(dur * SR); tt = np.arange(n) / SR; f = hz(m)
    x = np.sin(2 * np.pi * f * tt) + .4 * np.sin(2 * np.pi * f * 2.76 * tt) * np.exp(-tt * 4)
    return x * np.exp(-tt * 1.6) * env(n, .003, .3)

def kick():
    n = int(.35 * SR); tt = np.arange(n) / SR; f = 110 * np.exp(-tt * 18) + 45
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 9)

def shaker():
    n = int(.06 * SR); x = rng.standard_normal(n); x = x - lowpass(x, 5000); return x * np.exp(-np.arange(n) / SR * 70)

KICK, SHK = kick(), shaker()
nb = int(TOTAL / BAR) + 1
for b in range(nb):
    t0 = b * BAR; sec = section(t0 + .01); c = b % 4
    if sec == "warn": g_pad = .55
    else: g_pad = .8
    add(pad(CH[c], BAR + 1.0), t0, .16 * g_pad)
    add(np.sin(2 * np.pi * hz(ROOT[c] - 12) * np.arange(int(BAR * SR)) / SR) * env(int(BAR * SR), .3, .6), t0, .07 if sec != "warn" else .04)
    if sec in ("explain", "cite", "workout", "outro"):
        for k, (beat, m) in enumerate([(0, CH[c][1]), (1.5, CH[c][2]), (2.5, CH[c][3]), (3.5, CH[c][2])]):
            add(epiano(m + 12), t0 + beat * BEAT, .05 if sec != "cite" else .035, pan=(-.3, .2, .3, -.2)[k])
    if sec in ("intro", "outro") and b % 2 == 0:
        for k, m in enumerate([65, 69, 72, 76]):
            add(bell(m + 12), t0 + k * BEAT * .5, .035, pan=(-.4, -.1, .1, .4)[k])
    if sec in ("explain", "workout", "outro"):
        for k in range(8):
            add(SHK, t0 + k * BEAT / 2, (.018 if k % 2 else .028) * (1.4 if sec == "workout" else 1), pan=.35)
    if sec == "workout":
        for beat in (0, 2):
            add(KICK, t0 + beat * BEAT, .22)

# 마지막 3초 페이드 · 처음 0.8초 페이드인
f = np.ones(N); fo = int(3 * SR); fi = int(.8 * SR); f[-fo:] = np.linspace(1, 0, fo); f[:fi] = np.linspace(0, 1, fi)
out *= f[:, None]

# 덕킹: 낭독 중 −4dB, 말 끝나면 0.4초에 걸쳐 회복
duck = np.ones(N)
for l in TL["lines"]:
    a, b = int(max(0, l["start"] - .1) * SR), int(min(TOTAL, l["end"] + .15) * SR); duck[a:b] = 10 ** (-4 / 20)
k = int(.4 * SR); cs = np.concatenate([[0], np.cumsum(duck)]); idx = np.arange(N)   # 이동 평균(누적합으로 빠르게)
lo = np.clip(idx - k // 2, 0, N); hi = np.clip(idx + k // 2, 0, N); duck = (cs[hi] - cs[lo]) / np.maximum(hi - lo, 1)
out *= duck[:, None]
out /= (np.abs(out).max() + 1e-9); out *= .8

with wave.open(str(HERE / "audio" / "bed.wav"), "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out * 32767).astype(np.int16).tobytes())

# ---- 효과음 시각표(화면에서 무언가 «도착»하는 순간, 작게)
def at(no, k=0.0, frac=None):
    s = S[no]
    return round(s["start"] + k if frac is None else s["vs"] + (s["ve"] - s["vs"]) * frac, 2)
EV = [
    (at(3, .15), "accent", .8, "큰 질문 글자"),
    (at(4, frac=0), "card", 1, "약속 카드 01"), (at(4, frac=.32), "card", 1, "약속 카드 02"), (at(4, frac=.62), "card", 1, "약속 카드 03"),
    (at(7, 4.6), "rise", .7, "그래프 다시 오름"),
    (at(9, .4), "tick", 1, "층 쌓기 시작"),
    (at(10, 2.6), "accent", .8, "≠"),
    (at(11, 2.2), "fall", .7, "근육도 빠진다"),
    (at(12, .2), "card", 1, "인용 카드 1988"),
    (at(14, .9), "swipe", .7, "옷걸이 비교 밀려 들어옴"),
    (at(16, .2), "card", 1, "인용 카드 2011"),
    (at(18, .1), "dim", .8, "일시정지"),
    (at(19, .2), "check", 1, "체크 ①"), (at(19, frac=.52), "check", 1, "체크 ②"),
    (at(20, 2.0), "correct", .6, "제대로 가는 중"),
    (at(22, 2.7), "wrong", .6, "무릎 ×"),
    (at(25, 2.6), "wrong", .6, "허리 ×"),
    (at(28, frac=.2), "count", .6, "단백질 계산"),
    (at(29, .1), "warn", .8, "주의"),
    (at(30, frac=.1), "card", 1, "가짜 감량 카드"), (at(30, frac=.5), "card", 1, "진짜 감량 카드"),
    (at(31, 2.8), "done", .6, "숫자 말고, 둘레"),
]
json.dump([{"t": t1, "name": n, "gain": g1} for t1, n, g1, _ in EV], open(HERE / "sfx.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)

md = ["# diet-scale-01 소리 설계 (make_sound.py)", "", __doc__.split("곡 설계")[1].strip(), "", "## 구간", "", "| 시작 | 끝 | 구간 |", "|---|---|---|"]
md += [f"| {a:.1f} | {b:.1f} | {n} |" for a, b, n in SEC]
md += ["", "## 효과음(기본 크기 0.16 × gain)", "", "| 시각 | 소리 | gain | 화면 |", "|---|---|---|---|"] + [f"| {t1:.2f} | {n} | {g1} | {d} |" for t1, n, g1, d in EV]
(HERE / "audio" / "cues.md").write_text("\n".join(md) + "\n", encoding="utf-8")
print("bed.wav", round(TOTAL, 1), "초 · 마디", nb, "· 효과음", len(EV))
