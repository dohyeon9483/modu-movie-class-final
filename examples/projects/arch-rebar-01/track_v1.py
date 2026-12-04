"""밑바탕 영상(clips/base_360_v2.mp4)에서 코드 효과를 붙일 자리를 프레임마다 찾아 track.json 으로 저장한다.
  - crack : 7.2–9.0초, 보 앞면의 금(어두운 가는 선) → 윤곽 다각형(1080×1920 좌표)
  - rebar : 9.0–13.0초, 보 속 철근 두 줄의 높이(y)와 좌우 끝(x)
  - ball  : 쇠공 중심 · 반지름(밝은 원)
  - beam  : 2.7–6.2초, 보 윗면 · 아랫면 높이(가운데 · 좌 · 우)
확인용 그림: anchors/track_*.png
실행: python track.py
"""
import json
from pathlib import Path
import cv2
import numpy as np

HERE = Path(__file__).parent
cap = cv2.VideoCapture(str(HERE / "clips/base_360_v2.mp4"))
FPS = cap.get(cv2.CAP_PROP_FPS) or 24
frames = []
while True:
    ok, f = cap.read()
    if not ok: break
    frames.append(f)
H0, W0 = frames[0].shape[:2]          # 640 × 360
SX, SY = 1080 / W0, 1920 / H0
out = {"fps": FPS, "w": 1080, "h": 1920, "crack": {}, "rebar": {}, "ball": {}, "beam": {}}
dbg = {}

def gray(f): return cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)

# ---------- 금 ----------
for i, f in enumerate(frames):
    t = i / FPS
    if not (7.2 <= t <= 9.0): continue
    g = gray(f)
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))
    bh = cv2.morphologyEx(g, cv2.MORPH_BLACKHAT, k)          # 밝은 바탕의 어두운 가는 선
    m = (bh > 28).astype(np.uint8) * 255
    roi = np.zeros_like(m); roi[int(H0 * .14):int(H0 * .70), int(W0 * .20):int(W0 * .82)] = 255
    # 보 앞면(밝은 콘크리트)만: 주변이 밝은 곳
    bright = (cv2.blur(g, (15, 15)) > 45).astype(np.uint8) * 255   # 보 앞면 + 아랫면(회색)
    m = cv2.bitwise_and(m, roi); m = cv2.bitwise_and(m, bright)
    gb = cv2.medianBlur(g, 5)   # 쇠공(반사 속 어두운 무늬)은 빼기
    cc = cv2.HoughCircles(gb, cv2.HOUGH_GRADIENT, dp=1.2, minDist=200, param1=90, param2=28, minRadius=30, maxRadius=110)
    if cc is not None:
        bx, by, br = cc[0][0]; cv2.circle(m, (int(bx), int(by)), int(br * 1.12), 0, -1)
    n, lab, st, _ = cv2.connectedComponentsWithStats(m, 8)
    keep = np.zeros_like(m)
    for j in range(1, n):
        x, y, w, h, a = st[j]
        if (a >= 150 or (a >= 12 and max(w, h) >= 10 and max(w, h) / max(1, min(w, h)) >= 1.6)) and not (h <= 3 and w >= 40):   # 거푸집 줄(긴 수평선)도 버림   # 구멍(동그란 점)은 버림
            keep[lab == j] = 255
    cs, _ = cv2.findContours(keep, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    polys = [[[round(float(p[0][0]) * SX, 1), round(float(p[0][1]) * SY, 1)] for p in c] for c in cs if len(c) >= 3]
    out["crack"][str(i)] = polys
    dbg.setdefault("crack", []).append((t, f, keep))

# ---------- 철근 ----------
for i, f in enumerate(frames):
    t = i / FPS
    if not (8.95 <= t <= 15.0): continue
    g = gray(f).astype(np.float32)
    band = g[int(H0 * .40):int(H0 * .66), int(W0 * .19):int(W0 * .33)]   # 쇠공 옆(공이 가리지 않는 곳)
    prof = band.mean(axis=1)
    sm = cv2.GaussianBlur(prof.reshape(-1, 1), (1, 5), 0).ravel()
    # 밝은 보 면 안의 어두운 줄 = 극소값. 주변보다 6 이상 어두운 것 중 가장 깊은 두 개
    cand = []
    for y in range(2, len(sm) - 2):
        if sm[y] < sm[y - 1] and sm[y] <= sm[y + 1]:
            depth = min(sm[max(0, y - 6):y].max(), sm[y + 1:y + 7].max()) - sm[y]
            if depth > 6: cand.append((depth, y))
    cand.sort(reverse=True)
    ys = sorted(y for _, y in cand[:2])
    if len(ys) == 2 and 2 <= ys[1] - ys[0] <= 14:
        y0 = int(H0 * .40)
        rows = [y0 + y for y in ys]
        # 좌우 끝: 그 줄에서 보 면(밝음)이 끝나는 곳 — 기둥 안쪽 가장자리
        r = g[rows[0] - 4, :]
        thr = r[int(W0 * .45):int(W0 * .55)].mean() - 25
        xl = int(W0 * .5); xr = int(W0 * .5)
        while xl > 2 and g[rows[0] - 4, xl] > thr: xl -= 1
        while xr < W0 - 3 and g[rows[0] - 4, xr] > thr: xr += 1
        # 보 윗면(앞): 철근 위로 올라가며 밝은 면이 끝나는 곳
        colp = g[:, int(W0 * .19):int(W0 * .33)].mean(axis=1); tp = rows[0] - 4
        while tp > int(H0 * .30) and colp[tp - 1] > 110: tp -= 1
        out["rebar"][str(i)] = {"y": [round(y * SY, 1) for y in rows], "x": [round(xl * SX, 1), round(xr * SX, 1)], "top": round(tp * SY, 1)}

# ---------- 쇠공 ----------
for i, f in enumerate(frames):
    t = i / FPS
    g = cv2.medianBlur(gray(f), 5)
    cs = cv2.HoughCircles(g, cv2.HOUGH_GRADIENT, dp=1.2, minDist=200, param1=90, param2=28, minRadius=12, maxRadius=110)
    if cs is not None:
        x, y, r = cs[0][0]
        if g[int(min(H0 - 1, y)), int(min(W0 - 1, x))] > 60:
            out["ball"][str(i)] = [round(float(x) * SX, 1), round(float(y) * SY, 1), round(float(r) * SX, 1)]

# ---------- 보 윗면 · 아랫면(휨 · 카메라 내려감 구간) ----------
for i, f in enumerate(frames):
    t = i / FPS
    if not (1.4 <= t <= 6.3 or 9.0 <= t <= 15.0): continue
    g = gray(f).astype(np.float32)
    sob = cv2.Sobel(cv2.GaussianBlur(g, (5, 5), 0), cv2.CV_32F, 0, 1, ksize=3)
    res = {}
    for name, xf in ((("l", .22), ("m", .5), ("r", .78)) if t < 7 else (("l", .25), ("m", .5), ("r", .75))):
        x = int(W0 * xf); col = sob[:, x - 4:x + 5].mean(axis=1)
        lo, hi = int(H0 * .25), int(H0 * .80)
        seg = col[lo:hi]
        # 윗면: 어두움→밝음(아래로 갈수록 밝아짐, +) / 아랫면: 밝음→어두움(-)
        top = lo + int(np.argmax(seg)); bot_s = col[top + 8:hi]
        bot = top + 8 + int(np.argmin(bot_s)) if len(bot_s) else top + 30
        res[name] = [round(top * SY, 1), round(bot * SY, 1)]
    out["beam"][str(i)] = res

# ---------- 시간으로 매끄럽게(앞뒤 2프레임 가운데 값) ----------
def smooth(d, key=None):
    ks = sorted(d, key=int)
    for j, k in enumerate(ks):
        win = [d[ks[m]] for m in range(max(0, j - 2), min(len(ks), j + 3)) if abs(int(ks[m]) - int(k)) <= 3]
        if key is None:
            d[k] = [float(np.median([w[q] for w in win])) for q in range(len(d[k]))]
        else:
            d[k] = {n: [float(np.median([w[n][q] for w in win])) for q in range(2)] for n in d[k]}
smooth(out["ball"]); smooth(out["beam"], key=True)
for k, v in out["beam"].items():   # 가운데 윗면은 쇠공에 가려 틀리기 쉬움 → 아랫면 - 양끝 두께
    th = ((v["l"][1] - v["l"][0]) + (v["r"][1] - v["r"][0])) / 2
    v["m"][0] = v["m"][1] - th
(HERE / "track.json").write_text(json.dumps(out, ensure_ascii=False), encoding="utf-8")

# ---------- 확인용 그림 ----------
def save(name, items):
    tiles = []
    for t, f, extra in items:
        v = f.copy()
        if extra is not None:
            v[extra > 0] = (0, 0, 255)
        cv2.putText(v, f"{t:.2f}", (6, 22), cv2.FONT_HERSHEY_SIMPLEX, .7, (0, 255, 255), 2)
        tiles.append(v)
    if tiles: (HERE / f"anchors/track_{name}.png").write_bytes(cv2.imencode(".png", np.hstack(tiles))[1].tobytes())  # 한글 경로라 imwrite 대신

cr = dbg.get("crack", [])
save("crack", cr[::max(1, len(cr) // 6)][:7])
reb = []
for i in range(int(9.2 * FPS), int(13.2 * FPS), int(.6 * FPS)):
    v = frames[i].copy(); r = out["rebar"].get(str(i))
    if r:
        for y in r["y"]: cv2.line(v, (int(r["x"][0] / SX), int(y / SY)), (int(r["x"][1] / SX), int(y / SY)), (0, 0, 255), 1)
    b = out["ball"].get(str(i))
    if b: cv2.circle(v, (int(b[0] / SX), int(b[1] / SY)), int(b[2] / SX), (0, 255, 0), 1)
    reb.append((i / FPS, v, None))
save("rebar", reb)
bm = []
for i in range(int(1.5 * FPS), int(6.3 * FPS), int(.7 * FPS)):
    v = frames[i].copy(); r = out["beam"].get(str(i))
    if r:
        for name, xf in (("l", .22), ("m", .5), ("r", .78)):
            x = int(W0 * xf); top, bot = r[name]
            cv2.circle(v, (x, int(top / SY)), 4, (0, 255, 0), -1); cv2.circle(v, (x, int(bot / SY)), 4, (0, 0, 255), -1)
    b = out["ball"].get(str(i))
    if b: cv2.circle(v, (int(b[0] / SX), int(b[1] / SY)), int(b[2] / SX), (255, 255, 0), 1)
    bm.append((i / FPS, v, None))
save("beam", bm)
print("frames", len(frames), "| crack", len(out["crack"]), "| rebar", len(out["rebar"]), "| ball", len(out["ball"]), "| beam", len(out["beam"]))
