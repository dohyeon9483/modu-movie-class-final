"""dot-axon-01 전용 배경음악 «Adenosine Lullaby → AXON» — 코드로만 합성(받은 음원 · 과금 없음).

설계(장면 흐름에 맞춘 6구간, 104BPM · 4/4, 구간 경계는 그 컷 시작 다음 박에 맞춤)
  1 졸음      컷 1~4    A단조 Am–F–C–G, 오르골(삼각파 고음) 아르페지오 + 낮은 패드. 드럼 없음
  2 여행      컷 5~8    같은 진행, 삼각파 베이스 8분음표 + 하이햇 + 25% 펄스 아르페지오(16분)
  3 자리뺏기  컷 9~10   킥 · 스네어 들어옴, 펄스 리드 동기(A–C–E–D) — 카페인이 자리를 막는 «사건»
  4 긴장      컷 11~15  Dm–Am–E–Am, 하프타임 · 베이스 A 반복 · 초침 같은 림샷, 심장 컷은 킥이 박동처럼
  5 헷갈림    컷 16~17  패드만, 반음 흔들리는 아르페지오(? 동기)
  6 AXON      컷 18~19  C장조로 밝게 C–G–Am–F, 드럼 · 베이스 · 리드 훅, 마지막 C 화음으로 맺음
"""
import numpy as np

SR = 44100
BPM = 104
BEAT = 60 / BPM
NOTE = lambda m: 440 * 2 ** ((m - 69) / 12)

# 화음(뿌리 음 MIDI) — 구간마다
PROG = {
    "sleep":   [(57, "m"), (53, "M"), (48, "M"), (55, "M")],
    "travel":  [(57, "m"), (53, "M"), (48, "M"), (55, "M")],
    "block":   [(57, "m"), (53, "M"), (48, "M"), (55, "M")],
    "tense":   [(50, "m"), (57, "m"), (52, "M"), (57, "m")],
    "confuse": [(53, "M"), (52, "M"), (53, "M"), (52, "M")],
    "axon":    [(48, "M"), (55, "M"), (57, "m"), (53, "M")],
}
TRI = lambda root, q: [root, root + (3 if q == "m" else 4), root + 7]


def tri(f, n):
    ph = np.cumsum(np.full(n, f) if np.ndim(f) == 0 else f) / SR
    return 2 * np.abs(2 * (ph % 1) - 1) - 1


def pulse(f, n, duty=.25):
    ph = np.cumsum(np.full(n, f)) / SR
    return np.where((ph % 1) < duty, 1.0, -1.0)


def env(n, a=.005, d=None, sus=0.0):
    e = np.ones(n); na = max(1, int(a * SR)); e[:na] = np.linspace(0, 1, na)
    if d: e[na:] *= sus + (1 - sus) * np.exp(-np.arange(n - na) / (d * SR))
    return e


rng = np.random.default_rng(104)


def kick(n):
    t = np.arange(n) / SR; f = 45 + 95 * np.exp(-t * 28); return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9)


def snare(n):
    t = np.arange(n) / SR; nz = rng.uniform(-1, 1, n); nz = nz - np.concatenate([[0], nz[:-1]]) * .6
    return (nz * .7 + np.sin(2 * np.pi * 190 * t) * .4) * np.exp(-t * 22)


def hat(n, open_=False):
    nz = rng.uniform(-1, 1, n); nz = nz - np.concatenate([[0], nz[:-1]])
    return nz * np.exp(-np.arange(n) / SR * (14 if open_ else 60)) * .5


def compose(cuts, dur):
    N = int(SR * (dur + 1.5)); out = np.zeros(N)

    def put(x, t, g=1.0):
        i = int(t * SR); j = min(N, i + len(x))
        if 0 <= i < N: out[i:j] += x[: j - i] * g

    # 구간 경계(컷 번호 → 구간) — 그 컷 시작 다음 박에 맞춘다
    sec_of_cut = {**{n: "sleep" for n in range(1, 5)}, **{n: "travel" for n in range(5, 9)}, 9: "block", 10: "block",
                  **{n: "tense" for n in range(11, 16)}, 16: "confuse", 17: "confuse", 18: "axon", 19: "axon"}
    bounds = []
    for c in cuts:
        s = sec_of_cut.get(c["n"], "travel")
        if not bounds or bounds[-1][1] != s:
            bounds.append((np.ceil(c["start"] / BEAT - 1e-6) * BEAT, s, c["n"]))
    sec_at = lambda t: [s for (b, s, _) in bounds if b <= t + 1e-6][-1]
    heart_cuts = {13, 14}
    heart_win = [(c["start"], c["end"]) for c in cuts if c["n"] in heart_cuts]

    nb = int(dur / BEAT) + 2
    for k in range(nb):
        t = k * BEAT; s = sec_at(t); bar, b4 = divmod(k, 4)
        root, q = PROG[s][bar % 4]; chord = TRI(root, q)
        last = t > dur - 2.5
        # 패드(모든 구간, 마디 첫 박에 한 번) — 부드러운 삼각파 화음
        if b4 == 0:
            n = int(SR * BEAT * 4)
            pad = sum(tri(NOTE(m), n) for m in chord) / 3 * env(n, a=.25, d=2.5, sus=.5)
            put(pad, t, {"sleep": .16, "confuse": .2, "tense": .14}.get(s, .1))
        # 오르골 아르페지오(졸음 · 헷갈림)
        if s in ("sleep", "confuse"):
            for j in range(2):
                m = chord[(b4 * 2 + j) % 3] + 24; f = NOTE(m) * (1 + (.03 if s == "confuse" and j else 0))
                n = int(SR * BEAT * .9); put(tri(f, n) * env(n, a=.002, d=.35), t + j * BEAT / 2, .22)
        # 16분 펄스 아르페지오(여행 · 자리뺏기 · AXON)
        if s in ("travel", "block", "axon"):
            for j in range(4):
                m = chord[j % 3] + 12 + (12 if j == 3 else 0); n = int(SR * BEAT / 4 * .8)
                put(pulse(NOTE(m), n, .25) * env(n, a=.002, d=.06), t + j * BEAT / 4, .07 if s != "axon" else .085)
        # 베이스
        if s in ("travel", "block", "axon"):
            for j in range(2):
                n = int(SR * BEAT / 2 * .85); put(tri(NOTE(root - 12), n) * env(n, a=.004, d=.18, sus=.3), t + j * BEAT / 2, .32)
        if s == "tense":
            n = int(SR * BEAT * .9); put(tri(NOTE(45), n) * env(n, a=.004, d=.25, sus=.2), t, .32)
        # 드럼
        if s in ("travel", "block", "axon"):
            for j in range(2): put(hat(int(SR * .05)), t + j * BEAT / 2, .18)
        if s in ("block", "axon") and not last:
            if b4 in (0, 2): put(kick(int(SR * .35)), t, .7)
            if b4 in (1, 3): put(snare(int(SR * .2)), t, .32)
            if s == "axon" and b4 == 3: put(hat(int(SR * .25), True), t + BEAT / 2, .14)
        if s == "tense":
            in_heart = any(a <= t < b for a, b in heart_win)
            if in_heart: pass
            else:
                if b4 == 0: put(kick(int(SR * .3)), t, .45)
                put(hat(int(SR * .02)), t + BEAT / 2, .25)
        # 리드 훅
        if s == "block":
            mot = [69, 72, 76, 74][b4]; n = int(SR * BEAT * .45); put(pulse(NOTE(mot), n, .5) * env(n, a=.003, d=.2), t, .09)
        if s == "axon" and not last:
            hook = [[72, 76, 79, 76], [74, 79, 83, 79], [72, 76, 81, 76], [72, 77, 81, 84]][bar % 4][b4]
            n = int(SR * BEAT * .5); put(pulse(NOTE(hook), n, .5) * env(n, a=.003, d=.25), t, .1)
    # 심장 컷: 박동 같은 저음 킥(화면의 0.55초 박동과 같은 시각)
    for a, b in heart_win:
        x = a + 0.15
        while x < b - 0.1: put(kick(int(SR * .3)), x, .5); put(kick(int(SR * .25)), x + .16, .3); x += 0.55
    # 마지막: C장조 화음으로 맺음
    n = int(SR * 2.2); end_t = max(0, dur - 2.3)
    put(sum(pulse(NOTE(m), n, .5) for m in (60, 64, 67, 72)) / 4 * env(n, a=.004, d=.9), end_t, .16)
    put(sum(tri(NOTE(m), n) for m in (48, 55, 60)) / 3 * env(n, a=.004, d=1.4), end_t, .3)
    # 마무리 페이드 · 정규화
    out = out[: int(SR * dur)]; fade = int(SR * .35); out[-fade:] *= np.linspace(1, 0, fade)
    out /= max(1e-6, np.abs(out).max()) / 0.8
    table = "\n".join(f"| {b:.2f}s | 컷 {n}~ | {s} |" for b, s, n in bounds)
    return out, "| 시작 | 컷 | 구간 |\n|---|---|---|\n" + table
