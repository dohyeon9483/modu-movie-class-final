"""소리 파일에서 «음계 밖 음»이 얼마나 섞였는지 숫자로 본다(귀 대신 쓰는 점검, 정답은 아님).

    python check_harmony.py audio.wav audio_v1.wav

0.25초마다 스펙트럼의 뚜렷한 봉우리(주변보다 12dB 이상 큰 것, 90–4000Hz)만 골라 음 이름으로 바꾸고,
A 단조 음계(A B C D E F G) 밖 음(C# D# F# G# A#)의 에너지 비율을 낸다. 잡음(틱 · 바람 소리)은 봉우리가 아니라서 거의 안 잡힌다.
또 «그 마디 화음 구성음»에 맞는 비율도 낸다(make_sound.py 의 마디 표 기준).
"""
import sys

import numpy as np
from scipy.io import wavfile
from scipy.signal import find_peaks

SCALE = {9, 11, 0, 2, 4, 5, 7}
NAMES = "C C# D D# E F F# G G# A A# B".split()
BARS = ["Am", "F", "C", "G", "Am", "F", "C", "G", "Am", "F", "C", "G", "Am", "F", "C", "F", "C", "C"]
CHORD = {"Am": {9, 0, 4}, "F": {5, 9, 0}, "C": {0, 4, 7}, "G": {7, 11, 2}}


def analyse(path):
    sr, y = wavfile.read(path)
    y = y.astype(float)
    if y.ndim == 2:
        y = y.mean(1)
    y /= np.max(np.abs(y)) + 1e-9
    win = int(0.25 * sr)
    out_e = in_e = ch_e = 0.0
    worst = []
    hann = np.hanning(win)
    freqs = np.fft.rfftfreq(win, 1 / sr)
    band = (freqs > 90) & (freqs < 4000)
    for i in range(0, len(y) - win, win):
        t = i / sr
        spec = np.abs(np.fft.rfft(y[i:i + win] * hann))
        db = 20 * np.log10(spec + 1e-9)
        med = np.median(db[band])
        pk, _ = find_peaks(db, prominence=12)
        pk = [p for p in pk if band[p] and db[p] > med + 20]
        o = n = c = 0.0
        bad = {}
        bar = BARS[min(len(BARS) - 1, int(t // 2))] if t < 31 else "C"
        for p in pk:
            m = 69 + 12 * np.log2(freqs[p] / 440)
            pc = int(round(m)) % 12
            e = spec[p] ** 2
            if pc in SCALE:
                n += e
            else:
                o += e
                bad[NAMES[pc]] = bad.get(NAMES[pc], 0) + e
            if pc in CHORD[bar]:
                c += e
        out_e += o
        in_e += n
        ch_e += c
        if o + n > 0 and o / (o + n) > 0.25:
            worst.append((t, o / (o + n), max(bad, key=bad.get)))
    tot = out_e + in_e
    return out_e / tot, ch_e / tot, worst


for path in sys.argv[1:]:
    o, c, worst = analyse(path)
    print(f"{path}: 음계 밖 에너지 {o * 100:.1f}% · 그 마디 화음 구성음 {c * 100:.1f}% · 음계 밖이 25% 넘는 0.25초 칸 {len(worst)}개")
    for t, r, nm in worst[:8]:
        print(f"    {t:5.2f}초  {r * 100:4.0f}%  (가장 큰 음계 밖 음: {nm})")
