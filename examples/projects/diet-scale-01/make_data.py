"""timeline.json(낭독 실제 시각) + scenes.json(장면 내용) → data.js(시안이 읽는 장면 목록).
장면 시작 = 그 장면 낭독 시작 − 0.25초, 끝 = 다음 장면 시작. 자막은 쉼표 · 마침표로 나눠 글자 수 비율로 시각을 준다.
    python -I -X utf8 make_data.py
"""
import json, re
from pathlib import Path
HERE = Path(__file__).resolve().parent
tl = json.load(open(HERE / "timeline.json", encoding="utf-8"))
sc = json.load(open(HERE / "scenes.json", encoding="utf-8"))["scenes"]

# 장면마다: 그림 종류(kind) · 밑그림(img) · 옛 영상 자리(V1~V3)
KIND = ["scale", "mirror", "bigq", "promise", "photo", "photo", "graph", "scale2", "layers", "compare", "glow",
        "cite1", "hanger", "hanger2", "cycle", "cite2", "sad", "tape", "checks", "ok", "squat", "squat2", "hud",
        "bridge", "bridge2", "single", "food", "calc", "warn", "summary", "ending"]
IMG = {1: "img_01", 2: "img_02", 5: "img_03", 6: "img_04", 8: "img_01", 9: "img_05", 11: "img_05", 13: "img_06", 14: "img_07",
       17: "img_08", 18: "img_09", 21: "img_10", 22: "img_11", 23: "img_11", 24: "img_12", 25: "img_13", 26: "img_14",
       27: "food", 29: "img_15", 31: "img_16"}

def chunks(text):
    parts = [p.strip() for p in re.split(r"(?<=[,.?!])\s+", text) if p.strip()]
    out = []
    for p in parts:   # 너무 긴 덩어리는 한 번 더 나눔
        if len(p) > 30 and " " in p:
            w = p.split(" "); h = len(w) // 2; out += [" ".join(w[:h]), " ".join(w[h:])]
        else: out.append(p)
    return out

L = tl["lines"]; scenes = []
for i, (s, l) in enumerate(zip(sc, L)):
    st = 0 if i == 0 else round(l["start"] - 0.25, 2)
    en = round(L[i + 1]["start"] - 0.25, 2) if i + 1 < len(L) else tl["total"]
    cs = chunks(s["caption"]); n = sum(len(c) for c in cs); t = l["start"]; subs = []
    for c in cs:
        d = (l["end"] - l["start"]) * len(c) / n; subs.append([round(t, 2), round(t + d, 2), c]); t += d
    scenes.append(dict(no=s["no"], start=st, end=en, vs=l["start"], ve=l["end"], kind=KIND[i], img=IMG.get(s["no"], ""), subs=subs))
js = "// make_data.py 가 만든다 — 손으로 고치지 말 것\nwindow.DATA = " + json.dumps(dict(total=tl["total"], scenes=scenes), ensure_ascii=False, indent=1) + ";\n"
(HERE / "data.js").write_text(js, encoding="utf-8")
print("장면", len(scenes), "· 전체", tl["total"], "초")
