"""AXON 썰 — 배경음악 · 효과음을 이 영상에 맞춰 코드로 합성하고 낭독과 섞는다(받은 음원 · 과금 없음).

    python -I projects/ssul-axon-01/make_sound.py

시각은 voice/timing.js(줄마다 낭독 시작)에서 읽는다 — 낭독을 다시 만들어도 이 파일만 다시 돌리면 맞는다.
결과(새 파일만): audio/music.wav · audio/sfx.wav · audio/mix.wav(낭독 + 음악 + 효과음, 스테레오 44.1kHz)
            audio/cues.md(효과음 시각표)

배경음악 세 구간
  A  0 ~ 카톡 전    새벽 로파이: 부드러운 건반(Am9 → Fmaj7 → Cmaj7 → Em7) · 레코드 잡음 · 낮게 깔린 드럼(1줄부터)
  B  카톡 ~ 공개 전  드럼 빠짐: 긴 패드 · 시계 초침 · 공개 직전 올라가는 소리
  C  «에너지 드링크!» ~ 끝   AXON 드롭: 120BPM 4박 킥 · 펌핑 신스 베이스 · 반짝이는 아르페지오 → 마지막 줄에서 화음 하나로 맺음
낭독이 나오는 동안 음악은 저절로 작아진다(덕킹).
"""
import json
import re
import wave
from pathlib import Path

import numpy as np
from scipy import signal

PROJ = Path(__file__).resolve().parent
SR = 44100
GAIN_DB = -0.9
rng = np.random.default_rng(11)


# ───────── 읽기 · 쓰기 ─────────
def read_wav(p):
    with wave.open(str(p)) as w:
        x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
        if w.getnchannels() == 2:
            x = x.reshape(-1, 2).mean(1)
        assert w.getframerate() == SR
    return x


def write_wav(p, x):
    x = np.clip(x, -1, 1)
    if x.ndim == 1:
        x = np.stack([x, x], 1)
    with wave.open(str(p), "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((x * 32767).astype(np.int16).tobytes())


def timing():
    t = (PROJ / "voice" / "timing.js").read_text(encoding="utf-8")
    d = json.loads(t[t.index("{"):t.rindex("}") + 1])
    return d["items"], d["duration"]


# ───────── 합성 도구 ─────────
def tt(dur):
    return np.arange(int(dur * SR)) / SR


def env(n, a=.005, d=.1, s=0., r=.05, dur=None):
    """ADSR(초). dur 가 있으면 a+d 뒤 s 로 유지하다 r 로 끝."""
    dur = dur or (a + d + r)
    t = np.arange(n) / SR
    e = np.where(t < a, t / max(a, 1e-4), 1.0)
    dd = (t - a) / max(d, 1e-4)
    e = np.where((t >= a) & (t < a + d), 1 - (1 - s) * dd, e)
    e = np.where(t >= a + d, s, e)
    rel = dur - r
    e = np.where(t >= rel, e * np.clip(1 - (t - rel) / max(r, 1e-4), 0, 1), e)
    return e


def expdec(n, tau):
    return np.exp(-np.arange(n) / SR / tau)


def lp(x, f, o=2):
    return signal.sosfilt(signal.butter(o, f, "low", fs=SR, output="sos"), x)


def hp(x, f, o=2):
    return signal.sosfilt(signal.butter(o, f, "high", fs=SR, output="sos"), x)


def bp(x, lo, hi, o=2):
    return signal.sosfilt(signal.butter(o, [lo, hi], "band", fs=SR, output="sos"), x)


def noise(n):
    return rng.standard_normal(n).astype(np.float32)


def glide(f0, f1, dur, curve=1.0):
    t = tt(dur); k = (t / dur) ** curve
    f = f0 * (f1 / f0) ** k
    return np.sin(2 * np.pi * np.cumsum(f) / SR)


def midi(m):
    return 440 * 2 ** ((m - 69) / 12)


def add(buf, x, t0, g=1.0):
    i = int(t0 * SR)
    if i >= len(buf) or i + len(x) <= 0:
        return
    if i < 0:
        x = x[-i:]; i = 0
    j = min(len(buf), i + len(x))
    buf[i:j] += x[: j - i] * g


def reverb(x, dur=1.6, mix=.25, damp=4500):
    """짧은 잔향: 감쇠하는 잡음을 컨볼루션(왼쪽 · 오른쪽 따로 — 공간감)."""
    n = int(dur * SR)
    outs = []
    for s in (1, 2):
        ir = lp(noise(n) * expdec(n, dur / 5), damp) * .08
        ir[0] = 0
        outs.append(signal.fftconvolve(x, ir)[: len(x)])
    wet = np.stack(outs, 1)
    dry = np.stack([x, x], 1)
    return dry * (1 - mix) + wet * mix * 3


def norm(x, peak=.9):
    m = np.max(np.abs(x)) or 1
    return x / m * peak


# ───────── 악기 ─────────
def keys(freqs, dur, vel=.25):
    """로파이 전자 피아노: 사인 + 2배음 + 느린 떨림, 부드러운 시작."""
    t = tt(dur); y = np.zeros_like(t)
    for f in freqs:
        det = 1 + rng.uniform(-.0015, .0015)
        y += np.sin(2 * np.pi * f * det * t) + .35 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t * 3) + .12 * np.sin(2 * np.pi * 3 * f * t) * np.exp(-t * 6)
    y *= (1 + .12 * np.sin(2 * np.pi * 4.2 * t)) * env(len(t), .02, .6, .55, .5, dur) * vel / len(freqs)
    return lp(y, 2600)


def kick_lofi(dur=.45):
    t = tt(dur)
    return (glide(110, 45, dur, .25) * np.exp(-t * 9) + .25 * lp(noise(len(t)), 900) * np.exp(-t * 60)) * .9


def snare_lofi(dur=.3):
    t = tt(dur)
    return bp(noise(len(t)), 900, 4200) * np.exp(-t * 18) * .5 + np.sin(2 * np.pi * 190 * t) * np.exp(-t * 25) * .25


def hat(dur=.06, open_=False):
    t = tt(dur if not open_ else .22)
    return hp(noise(len(t)), 7000) * np.exp(-t * (70 if not open_ else 16)) * .25


def crackle(dur):
    n = int(dur * SR); y = lp(noise(n), 2500) * .012
    idx = rng.choice(n, int(dur * 9), replace=False)
    for i in idx:
        L = min(40, n - i); y[i:i + L] += rng.uniform(.05, .18) * np.exp(-np.arange(L) / 6) * rng.choice([-1, 1])
    return hp(y, 300)


def pad(freqs, dur, vel=.2, cutoff=1400):
    t = tt(dur); y = np.zeros_like(t)
    for f in freqs:
        for d in (-.004, 0, .004):
            ph = rng.uniform(0, 1)
            y += signal.sawtooth(2 * np.pi * f * (1 + d) * t + ph * 6.28)
    y = lp(y / (3 * len(freqs)), cutoff, 2)
    return y * env(len(t), .8, .5, .9, 1.2, dur) * vel


def kick_club(dur=.4):
    t = tt(dur)
    return np.tanh(2.2 * glide(150, 48, dur, .18) * np.exp(-t * 7)) * .95 + hp(noise(len(t)), 3000) * np.exp(-t * 200) * .3


def clap(dur=.25):
    t = tt(dur); y = np.zeros_like(t)
    for k, off in enumerate((0, .011, .022)):
        i = int(off * SR); seg = bp(noise(len(t) - i), 1000, 5000) * np.exp(-np.arange(len(t) - i) / SR * (80 if k < 2 else 22))
        y[i:] += seg
    return y * .35


def saw_bass(f, dur):
    t = tt(dur)
    y = sum(signal.sawtooth(2 * np.pi * f * d * t) for d in (.996, 1.0, 1.004)) / 3 + .6 * np.sin(2 * np.pi * f / 2 * t)
    cut = 300 + 1400 * np.exp(-t * 10)                 # 필터가 닫히며 «뿡» 하는 결
    out = np.zeros_like(y); zi = None
    sos = signal.butter(2, 600, "low", fs=SR, output="sos")
    # 블록 단위로 차단 주파수를 바꿈
    B = 512
    for s in range(0, len(y), B):
        sos = signal.butter(2, float(cut[s]), "low", fs=SR, output="sos")
        if zi is None:
            zi = signal.sosfilt_zi(sos) * 0
        out[s:s + B], zi = signal.sosfilt(sos, y[s:s + B], zi=zi)
    return np.tanh(out * 1.6) * env(len(t), .004, .1, .8, .05, dur) * .5


def pluck(f, dur=.25, bright=4000):
    t = tt(dur)
    y = signal.square(2 * np.pi * f * t, .3) * .5 + np.sin(2 * np.pi * 2 * f * t) * .3
    return lp(y, bright) * np.exp(-t * 14) * .25


# ───────── 효과음(이 영상용) ─────────
def sfx_cup():          # 테이크아웃 컵이 책상에 놓이는 «톡» — 종이컵의 짧고 둥근 소리
    d = .22; t = tt(d)
    body = glide(260, 170, d, .5) * np.exp(-t * 28) * .7
    knock = lp(noise(len(t)), 1800) * np.exp(-t * 90) * .5
    thump = np.sin(2 * np.pi * 95 * t) * np.exp(-t * 22) * .4
    return lp(body + knock + thump, 3500)


def sfx_whoosh(d=.38, lo=300, hi=3500):
    n = int(d * SR); x = noise(n); out = np.zeros(n); B = 256
    for s in range(0, n, B):
        k = s / n; f = lo * (hi / lo) ** k
        out[s:s + B] = bp(x[s:s + B], f * .7, min(f * 1.5, 18000), 1)
    e = np.sin(np.pi * np.arange(n) / n) ** 1.6
    return out * e * .5


def sfx_buzz():         # 폰 진동 «징—징»
    d = .62; t = tt(d)
    on = ((t % .31) < .2).astype(float)
    on = lp(on, 60)
    y = (signal.square(2 * np.pi * 172 * t, .45) * .4 + np.sin(2 * np.pi * 344 * t) * .2) * on
    return lp(y, 1400) * .6


def sfx_blip(up=True):  # 메시지 알림: 친구 = 올라가는 두 음, 나 = 내려가는 두 음(낮게)
    notes = (midi(83), midi(88)) if up else (midi(76), midi(72))
    y = np.zeros(int(.42 * SR))
    for k, f in enumerate(notes):
        t = tt(.3); s = (np.sin(2 * np.pi * f * t) + .3 * np.sin(2 * np.pi * 2 * f * t) + .1 * np.sin(2 * np.pi * 3 * f * t)) * np.exp(-t * 16)
        add(y, s, k * .075, .5)
    return y


def sfx_deflate():      # «몰라…» — 김빠지는 미끄럼(살짝 떨림)
    d = .55; t = tt(d)
    f = 420 * (230 / 420) ** (t / d) * (1 + .03 * np.sin(2 * np.pi * 7 * t))
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) + .25 * np.sin(4 * np.pi * np.cumsum(f) / SR)
    return lp(y, 1500) * env(len(t), .02, .1, .8, .25, d) * .45


def sfx_sparkle():      # 떠오르는 커피잔 옆 작은 반짝(세 음)
    y = np.zeros(int(.6 * SR))
    for k, m in enumerate((96, 100, 103)):
        t = tt(.4); add(y, np.sin(2 * np.pi * midi(m) * t) * np.exp(-t * 12) * .3, k * .06)
    return y


def sfx_tick():
    t = tt(.03); return hp(noise(len(t)), 2500) * np.exp(-t * 300) * .4 + np.sin(2 * np.pi * 2200 * t) * np.exp(-t * 200) * .2


def sfx_riser(d):
    n = int(d * SR); t = np.arange(n) / SR
    nz = sfx_whoosh(d, 200, 9000) * (t / d) ** 2 * 1.4
    tone = glide(110, 880, d, 2.2) * (t / d) ** 2.5 * .15
    return nz + tone


def sfx_can_open():     # «칙» + 탄산이 올라오는 «쏴—»
    d = 1.1; t = tt(d); n = len(t)
    psst = bp(noise(n), 2500, 9000) * np.exp(-t * 35) * 1.0
    click = np.sin(2 * np.pi * 3100 * t) * np.exp(-t * 400) * .5
    fizz = hp(noise(n), 4500) * np.exp(-t * 3.2) * .22
    bub = np.zeros(n)
    for i in rng.choice(n - 400, 260, replace=False):
        L = 300; f = rng.uniform(2500, 6000); tl = np.arange(L) / SR
        bub[i:i + L] += np.sin(2 * np.pi * f * tl) * np.exp(-tl * 900) * rng.uniform(.05, .2) * np.exp(-i / SR * 2.5)
    return psst + click + fizz + bub


def sfx_impact(d=1.2):  # 공개 순간의 낮은 «둥» + 짧은 공기
    t = tt(d)
    sub = np.tanh(1.8 * glide(70, 32, d, .3) * np.exp(-t * 2.6))
    air = lp(noise(len(t)), 6000) * np.exp(-t * 14) * .35
    return (sub * .9 + air)


def sfx_shimmer():      # 형광 상자: 유리 같은 반짝임(높은 화음)
    d = .9; t = tt(d); y = np.zeros_like(t)
    for f in (midi(88), midi(92), midi(95), midi(100)):
        y += np.sin(2 * np.pi * f * t) * np.exp(-t * 5) + .15 * np.sin(2 * np.pi * f * 2.01 * t) * np.exp(-t * 9)
    return y / 4 * env(len(t), .01, .2, .7, .5, d) * .7


def sfx_stamp():        # 마지막 «한 캔이면 끝» — 캔을 책상에 «탁»
    d = .5; t = tt(d)
    return (bp(noise(len(t)), 600, 5000) * np.exp(-t * 45) * .7 + np.sin(2 * np.pi * 680 * t) * np.exp(-t * 30) * .3 + np.sin(2 * np.pi * 120 * t) * np.exp(-t * 18) * .5)


# ───────── 만들기 ─────────
def main():
    items, vdur = timing()
    S = [it["start"] for it in items]       # 0 = 제목, i = 글 줄 i
    END = round(vdur + 1.35, 2)             # 시안 길이(holdEnd 포함)와 맞춤
    N = int(END * SR)
    T_CHAT, T_DROP, T_LAST = S[6], S[11], S[16]

    # ═══ 배경음악 ═══
    music = np.zeros((N, 2), np.float32)
    mono = np.zeros(N, np.float32)
    # A: 로파이(76BPM)
    bpmA = 76; bA = 60 / bpmA
    chords = [[57, 60, 64, 67, 71], [53, 57, 60, 64], [48, 52, 55, 59], [52, 55, 59, 62]]   # Am9 · Fmaj7 · Cmaj7 · Em7
    t = 0.0; ci = 0
    while t < T_CHAT:
        dur = min(4 * bA, T_CHAT - t + .8)
        add(mono, keys([midi(m) for m in chords[ci % 4]], dur, .32), t)
        t += 4 * bA; ci += 1
    beat = 0; t = S[1]
    while t < T_CHAT - .05:
        sw = .06 if beat % 2 else 0
        if beat % 4 in (0, 2): add(mono, kick_lofi(), t, .55)
        if beat % 4 in (1, 3): add(mono, snare_lofi(), t, .35)
        add(mono, hat(), t + sw, .4); add(mono, hat(), t + bA / 2 + .05, .28)
        t += bA; beat += 1
    add(mono, crackle(T_CHAT + .5), 0, 1.0)
    # B: 카톡 — 드럼 빠지고 패드 + 시계 초침
    add(mono, pad([midi(45), midi(57), midi(60), midi(64)], T_DROP - T_CHAT + .3, .16, 900), T_CHAT - .3)
    t = T_CHAT + .2
    while t < T_DROP - 1.8:
        add(mono, sfx_tick(), t, .6); t += .5
    # C: AXON 드롭(120BPM)
    bC = .5; prog = [45, 41, 48, 43]                                                       # A · F · C · G (베이스)
    arp = [[69, 72, 76, 81], [65, 69, 72, 77], [67, 72, 76, 79], [67, 71, 74, 79]]
    t = T_DROP; beat = 0
    pump = np.ones(N, np.float32)
    while t < T_LAST - .02:
        bar = beat // 4
        add(mono, kick_club(), t, .75)
        k0 = int(t * SR); L = int(.42 * SR)
        pump[k0:k0 + L] = np.minimum(pump[k0:k0 + L], 1 - .75 * np.exp(-np.arange(min(L, N - k0)) / SR * 9))
        if beat % 4 in (1, 3): add(mono, clap(), t, .5)
        add(mono, hat(open_=True), t + bC / 2, .35)
        add(mono, saw_bass(midi(prog[bar % 4]), bC * .48), t + bC / 2, .55)
        add(mono, saw_bass(midi(prog[bar % 4]), bC * .45), t, .35)
        for s in range(4):                                                                   # 16분음 아르페지오(박마다 4개)
            add(mono, pluck(midi(arp[bar % 4][s % 4] + 12), .22, 5000), t + s * bC / 4, .34 if beat >= 4 else .18)
        t += bC; beat += 1
    # 끝: 화음 하나로 맺음
    add(mono, pad([midi(57), midi(64), midi(69), midi(72), midi(76)], END - T_LAST, .2, 2400), T_LAST)
    add(mono, keys([midi(m) for m in (57, 64, 69, 72, 76)], END - T_LAST, .3), T_LAST)
    # 드롭 펌핑은 드롭 구간의 패드 · 베이스에만 걸리는 느낌으로(전체에 살짝)
    mono *= np.where(np.arange(N) / SR >= T_DROP, pump, 1.0)
    mono += hp(mono, 900) * .8                          # 폰 스피커에서도 들리게 중간 · 높은 음역 보강
    music = reverb(lp(mono, 12000), 1.8, .22)
    # 끝 페이드
    fade = np.clip((END - np.arange(N) / SR) / 1.2, 0, 1)[:, None]
    music *= fade

    # ═══ 효과음 ═══
    fx = np.zeros(N, np.float32); cues = []
    def cue(t, x, g, what):
        add(fx, x, t, g); cues.append((round(t, 2), what))
    cue(.12, sfx_cup(), .7, "첫 커피잔이 놓임(제목)")
    for i in range(3):
        cue(S[1] + .15 + i * .3 + .18, sfx_cup(), .7, f"커피잔 {i + 2}잔째 «톡»")   # 컵이 내려와 닿는 순간(나온 뒤 0.18초)
    for i, what in ((2, "게이머 사진"), (3, "직장인 사진"), (4, "운동 사진"), (5, "커피잔 4잔 책상"), (11, "캔 따는 손 사진"), (14, "AXON 쥔 손"), (15, "세 가지 캔")):
        cue(S[i] - .12, sfx_whoosh(.32), .32 if i < 11 else .38, f"전환 — {what}")
    cue(S[6] - .1, sfx_whoosh(.4, 200, 2000), .3, "카톡 장면으로 전환")
    cue(S[6] + .25, sfx_buzz(), .5, "폰 진동(친구 입력 중)")
    for i, what in ((7, "친구 말풍선"), (9, "친구 말풍선"), (10, "친구 말풍선")):
        cue(S[i] + .02, sfx_blip(True), .55, what)
    cue(S[8] + .02, sfx_blip(False), .5, "내 말풍선 «몰라…»")
    cue(S[8] + .18, sfx_deflate(), .45, "김빠지는 소리")
    cue(S[8] + .3, sfx_sparkle(), .35, "커피잔 «? mg» 떠오름")
    cue(T_DROP - 1.7, sfx_riser(1.7), .5, "공개 직전 올라가는 소리")
    cue(T_DROP, sfx_impact(), .85, "공개 «둥»")
    cue(T_DROP + .05, sfx_can_open(), .75, "캔 따는 «칙 + 쏴»")
    cue(S[12] + .3, sfx_shimmer(), .45, "형광 상자 «고카페인 함유»")
    cue(S[13] + .3, sfx_shimmer(), .45, "형광 상자 «355 mL»")
    cue(S[14] + .02, sfx_impact(.8), .45, "«AXON 한 캔» 낮은 강조")
    cue(T_LAST + .05, sfx_stamp(), .6, "캔 내려놓는 «탁»(끝 줄)")
    fx_st = reverb(fx, 1.0, .15)

    # ═══ 낭독 + 덕킹 ═══
    v = read_wav(PROJ / "voice" / "all.wav"); voice = np.zeros(N, np.float32); voice[: min(N, len(v))] = v[:N]
    e = np.sqrt(np.clip(signal.convolve(voice ** 2, np.ones(int(.05 * SR)) / int(.05 * SR), "same"), 0, None))
    e = signal.sosfilt(signal.butter(1, 3, "low", fs=SR, output="sos"), (e > .02).astype(np.float32))   # 말하는 구간(부드럽게)
    duck = 1 - .3 * np.clip(e, 0, 1)                   # 말할 때 약 3dB 만 줄임(v1 은 6dB — 거의 안 들렸음)

    vr = np.sqrt(np.mean(voice[voice != 0] ** 2))
    mr = np.sqrt(np.mean(music ** 2)) or 1
    music = music / mr * vr * .62                       # 음악 ≈ 낭독보다 −4dB, 말할 때 −7dB (v1: −10 / −16 — 거의 안 들렸음)
    music *= duck[:, None]
    fx_st = fx_st / (np.max(np.abs(fx_st)) or 1) * np.max(np.abs(voice)) * 1.0
    mix = music + fx_st + voice[:, None]
    peak = np.max(np.abs(mix)); mix = np.tanh(mix / peak * 1.15) / np.tanh(1.15) * .93    # 부드러운 한계(찢어짐 방지)
    mix *= 10 ** (GAIN_DB / 20)                         # 쇼츠 기준 −14 LUFS 에 맞춤(loudcheck 로 재서 정한 값)

    out = PROJ / "audio"; out.mkdir(exist_ok=True)
    write_wav(out / "music.wav", norm(music, .8)); write_wav(out / "sfx.wav", norm(fx_st, .8)); write_wav(out / "mix.wav", mix)
    lines = ["# 효과음 시각표 (make_sound.py 가 만듦)", "", "| 시각(초) | 효과음 |", "|---|---|"] + [f"| {a:.2f} | {b} |" for a, b in sorted(cues)]
    lines += ["", f"배경음악: A 로파이 0–{T_CHAT:.2f}초 · B 카톡 {T_CHAT:.2f}–{T_DROP:.2f}초 · C AXON 드롭 {T_DROP:.2f}–{T_LAST:.2f}초 · 끝 화음 {T_LAST:.2f}–{END:.2f}초"]
    (out / "cues.md").write_text("\n".join(lines), encoding="utf-8")
    print(f"길이 {END}초 · 효과음 {len(cues)}개 → audio/mix.wav")


if __name__ == "__main__":
    main()
