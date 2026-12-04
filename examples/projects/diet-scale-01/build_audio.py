"""voice_x125/line_NN.wav(원본 voice/ 를 1.25배속) 를 장면 순서로 잇고(사이 쉼 GAP초) timeline.json 에 장면별 시작·끝을 적는다. 앞뒤 무음은 잘라 낸다."""
import json, wave, struct
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
GAP, LEAD = 0.35, 0.6
lines = sorted((HERE/"voice_x125").glob("line_*.wav"))
out, tl, t, rate = [], [], LEAD, None
for i, p in enumerate(lines, 1):
    with wave.open(str(p)) as w:
        rate = w.getframerate(); ch = w.getnchannels(); sw = w.getsampwidth()
        a = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16)
    if ch == 2: a = a.reshape(-1, 2).mean(1).astype(np.int16)
    loud = np.where(np.abs(a) > 500)[0]
    if len(loud): a = a[max(0, loud[0]-int(0.05*rate)): loud[-1]+int(0.12*rate)]
    if not out: out.append(np.zeros(int(LEAD*rate), np.int16))
    d = len(a)/rate
    tl.append(dict(no=i, start=round(t, 2), end=round(t+d, 2)))
    out += [a, np.zeros(int(GAP*rate), np.int16)]
    t += d + GAP
out.append(np.zeros(int(1.5*rate), np.int16))
allv = np.concatenate(out)
with wave.open(str(HERE/"narration.wav"), "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(rate); w.writeframes(allv.tobytes())
total = round(len(allv)/rate, 2)
json.dump(dict(total=total, lines=tl), open(HERE/"timeline.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("줄", len(tl), "· 전체", total, "초 · 표본", rate)
