"""dot-axon-01 전용 배경음악 v6 «Little Seat» — 처음부터 다시 설계(코드 합성, 받은 음원 · 과금 없음).

v5 에서 고친 점
  · 박 하나 = 0.55초(약 109BPM) — 화면의 심장 박동(0.55초)과 같아서 박동 소리가 곡과 어긋나지 않는다.
  · 거친 사각파 대신 사인 · 삼각파 + 저역 통과 필터, 잔향(공간감). 일부러 음정을 흔드는 부분 없음.
  · 주제 선율 하나(D장조 «자장가»)를 오르골로 시작해 마지막 AXON 에서 밝게 완성 — 곡이 한 이야기로 이어진다.
  · 구간이 바뀔 때 뚝 끊지 않고 악기를 하나씩 더하거나 뺀다.

구간(장면 흐름) — 컷 시작에 가장 가까운 박에서 바뀜
  1 잠       컷 1~4    Bm–G–D–A · 오르골(주제) + 따뜻한 패드
  2 여행     컷 5~8    + 부드러운 베이스 · 8분 플럭 아르페지오 · 셰이커
  3 사건     컷 9~10   + 부드러운 킥 · 손뼉, 주제를 리드로
  4 신중     컷 11~15  Em–Bm–F#–Bm · 시계 틱 · 낮은 패드, 심장 컷(13~14)은 박마다 «쿵-쿵» 박동
  5 고민     컷 16~17  Gmaj7–A(sus)의 열린 패드 + 오르골 주제 앞부분만(물음표처럼 멈춤)
  6 AXON     컷 18~19  D–A–Bm–G · 킥 · 베이스 · 아르페지오 · 리드가 주제를 끝까지, 마지막 D 화음으로 맺음
"""
import numpy as np
from scipy.signal import butter, lfilter, fftconvolve

SR = 44100
BEAT = 0.55
BPM = round(60 / BEAT, 2)
NOTE = lambda m: 440 * 2 ** ((m - 69) / 12)
rng = np.random.default_rng(1209)

CH = {  # 화음(MIDI)
    "Bm": [47, 50, 54], "G": [43, 47, 50], "D": [50, 54, 57], "A": [45, 49, 52],
    "Em": [52, 55, 59], "F#": [54, 58, 61], "Gmaj7": [43, 47, 50, 54], "Asus": [45, 50, 52],
}
PROG = {
    "sleep": ["Bm", "G", "D", "A"], "travel": ["Bm", "G", "D", "A"], "event": ["Bm", "G", "D", "A"],
    "careful": ["Em", "Bm", "F#", "Bm"], "doubt": ["Gmaj7", "Asus", "Gmaj7", "Asus"], "axon": ["D", "A", "Bm", "G"],
}
# 주제 선율(8분음표 칸, MIDI, 길이(8분음표)) — 4마디
THEME = [
    [(0, 78, 2), (2, 81, 2), (4, 83, 3), (7, 81, 1)],
    [(0, 78, 2), (2, 76, 2), (4, 74, 4)],
    [(0, 78, 2), (2, 81, 2), (4, 86, 2), (6, 85, 2)],
    [(0, 83, 3), (3, 81, 1), (4, 78, 4)],
]


def lp(x, hz, order=2):
    b, a = butter(order, hz / (SR / 2)); return lfilter(b, a, x)


def hp(x, hz):
    b, a = butter(2, hz / (SR / 2), "high"); return lfilter(b, a, x)


def t_(n): return np.arange(n) / SR


def adsr(n, a=.01, d=.2, s=.6, r=.2):
    e = np.ones(n) * s; na, nd, nr = int(a * SR), int(d * SR), int(r * SR)
    e[:na] = np.linspace(0, 1, max(1, na))[:len(e[:na])]
    e[na:na + nd] = np.linspace(1, s, max(1, nd))[:len(e[na:na + nd])]
    if nr: e[-nr:] *= np.linspace(1, 0, min(nr, n))
    return e


def bell(f, n):
    t = t_(n); x = np.sin(2 * np.pi * f * t) + .35 * np.sin(2 * np.pi * 2 * f * t) + .12 * np.sin(2 * np.pi * 3.01 * f * t)
    return x * np.exp(-t / .55) * np.minimum(1, t / .003)


def pad(notes, n):
    t = t_(n); x = sum(np.sin(2 * np.pi * NOTE(m) * t) + .5 * np.sin(2 * np.pi * NOTE(m) * 1.004 * t) + .5 * np.sin(2 * np.pi * NOTE(m) * .996 * t) for m in notes)
    return x / (2 * len(notes)) * adsr(n, a=.6, d=.5, s=.85, r=.8)


def pluck(f, n):
    t = t_(n); ph = (f * t) % 1; x = 2 * np.abs(2 * ph - 1) - 1
    return lp(x * np.exp(-t / .16), 2200)


def lead(f, n):
    t = t_(n); vib = 1 + .004 * np.sin(2 * np.pi * 5.2 * t) * np.minimum(1, t / .25)
    ph = np.cumsum(f * vib) / SR; x = np.where(ph % 1 < .5, 1., -1.)
    return lp(x, 1900, 2) * adsr(n, a=.02, d=.15, s=.7, r=.12)


def sub(f, n):
    t = t_(n); return np.sin(2 * np.pi * f * t) * adsr(n, a=.01, d=.25, s=.55, r=.08)


def kick(n, soft=1.0):
    t = t_(n); f = 42 + 70 * np.exp(-t * 30); return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 10) * soft


def clap(n):
    t = t_(n); x = rng.uniform(-1, 1, n); x = hp(lp(x, 3200), 900)
    return x * (np.exp(-t * 28) + .5 * np.exp(-np.maximum(0, t - .012) * 30) * (t > .012))


def shaker(n):
    x = hp(rng.uniform(-1, 1, n), 6500); return x * np.exp(-t_(n) * 55)


def tick(n):
    t = t_(n); return np.sin(2 * np.pi * 2800 * t) * np.exp(-t * 120)


def reverb(x, wet=.22, dur=1.4):
    n = int(SR * dur); ir = rng.uniform(-1, 1, n) * np.exp(-t_(n) / .38); ir = lp(ir, 5000); ir /= np.abs(ir).sum() ** .5 * 4
    y = fftconvolve(x, ir)[: len(x)]; return x + wet * y / max(1e-9, np.abs(y).max()) * np.abs(x).max()


def compose(cuts, dur):
    N = int(SR * (dur + 2)); bus = {k: np.zeros(N) for k in ("music", "drums")}

    def put(x, t, g=1., b="music"):
        i = int(round(t * SR)); j = min(N, i + len(x))
        if 0 <= i < N: bus[b][i:j] += x[: j - i] * g

    sec_of = {**{n: "sleep" for n in range(1, 5)}, **{n: "travel" for n in range(5, 9)}, 9: "event", 10: "event",
              **{n: "careful" for n in range(11, 16)}, 16: "doubt", 17: "doubt", 18: "axon", 19: "axon"}
    bounds = []
    for c in cuts:
        s = sec_of.get(c["n"], "travel")
        if not bounds or bounds[-1][1] != s: bounds.append((round(c["start"] / BEAT) * BEAT, s, c["n"]))
    heart = [(c["start"], c["end"]) for c in cuts if c["n"] in (13, 14)]
    nbeats = int(dur / BEAT) + 1
    for bi, (b0, s, cn) in enumerate(bounds):
        b1 = bounds[bi + 1][0] if bi + 1 < len(bounds) else dur
        k0 = int(round(b0 / BEAT)); k1 = min(nbeats, int(round(b1 / BEAT)))
        for k in range(k0, k1):
            t = k * BEAT; rel = k - k0; bar, b4 = divmod(rel, 4); ch = CH[PROG[s][bar % 4]]; root = ch[0]
            final = s == "axon" and t > dur - 2.6
            if final: continue
            if b4 == 0:  # 패드 — 마디마다
                put(pad([m + 12 for m in ch], int(SR * BEAT * 4.6)), t, {"sleep": .22, "doubt": .26, "careful": .18}.get(s, .15))
            # 주제 선율: 잠(오르골) · 고민(앞 2마디만, 오르골) · 사건(리드) · AXON(리드 + 오르골 겹침)
            ph = THEME[bar % 4]
            if s in ("sleep", "doubt", "event", "axon") and b4 == 0 and not (s == "doubt" and bar % 4 >= 2) and not (s == "event" and bar % 2):
                for slot, m, ln in ph:
                    st = t + slot * BEAT / 2
                    if s in ("sleep", "doubt"): put(bell(NOTE(m), int(SR * 1.2)), st, .16)
                    else: put(lead(NOTE(m - 12), int(SR * ln * BEAT / 2 * .95)), st, .1); put(bell(NOTE(m), int(SR * 1.0)), st, .07 if s == "axon" else 0)
            if s in ("travel", "event", "axon"):
                for j in range(2): put(pluck(NOTE(ch[(b4 * 2 + j) % len(ch)] + 12), int(SR * .5)), t + j * BEAT / 2, .14)
                put(sub(NOTE(root - 12), int(SR * BEAT * .9)), t, .32)
                put(shaker(int(SR * .08)), t + BEAT / 2, .05, "drums")
            if s in ("event", "axon"):
                if s == "axon" or b4 in (0, 2): put(kick(int(SR * .3), .8), t, .55, "drums")
                if b4 in (1, 3): put(clap(int(SR * .25)), t, .2, "drums")
            if s == "careful":
                put(sub(NOTE(root - 24 if root >= 52 else root - 12), int(SR * BEAT * 1.8)), t, .25) if b4 % 2 == 0 else None
                in_heart = any(a <= t < e for a, e in heart)
                if not in_heart:   # 심장 컷은 효과음 박동(heart8)만 들리게 곡은 비운다
                    put(tick(int(SR * .03)), t, .08, "drums"); put(tick(int(SR * .03)), t + BEAT / 2, .04, "drums")
    # 마지막: D 화음 + 오르골 주제 마지막 음
    end = max(0, dur - 2.6); n = int(SR * 3)
    put(pad([62, 66, 69, 74], n), end, .3); put(sub(NOTE(38), n), end, .3); put(bell(NOTE(86), int(SR * 2)), end, .18); put(bell(NOTE(78), int(SR * 2)), end + .02, .12)
    put(kick(int(SR * .5), 1.0), end, .5, "drums")
    music = reverb(bus["music"], .3); drums = reverb(bus["drums"], .08, .6)
    out = (music + drums)[: int(SR * dur)]
    fade = int(SR * .4); out[-fade:] *= np.linspace(1, 0, fade)
    out /= max(1e-6, np.abs(out).max()) / 0.85
    table = "\n".join(f"| {b:.2f}s | 컷 {n}~ | {s} |" for b, s, n in bounds)
    return out, "| 시작 | 컷 | 구간 |\n|---|---|---|\n" + table
