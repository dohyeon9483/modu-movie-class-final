"""작은 글자(이름표 · 출처 · 안내) — 갈무리9 10px 대신 갈무리11 12px(원래 크기라 또렷함)."""
from pathlib import Path
p = Path(__file__).resolve().parent.parent / "index.html"; t = p.read_text(encoding="utf-8")
R = [
 # 이름표
 ('if (k >= 1) dotText(text, x1 > x0 ? x1 + 16 : x1 - 16 - textW(text, 10, "Galmuri9") * 4, g(y1) + 2, 4, "#e9f0ff", { align: "left", size: 10, fam: "Galmuri9" });',
  'if (k >= 1) dotText(text, x1 > x0 ? x1 + 16 : x1 - 16 - textW(text, 12) * 4, g(y1) + 2, 4, "#ffffff", { align: "left", size: 12, ol: 1.5 });'),
 # 출처 줄
 ('if (c.note) dotText(c.note, 0, 1790, 3, "#c9d0e6", { size: 10, fam: "Galmuri9" });', 'if (c.note) dotText(c.note, 0, 1790, 3, "#dde3f2", { size: 12 });'),
 # 사람마다 다를 수 있어요
 ('dotText("사람마다 다를 수 있어요", 140, 800, 3, "#e9f0ff", { align: "left", size: 10, fam: "Galmuri9" });', 'dotText("사람마다 다를 수 있어요", 140, 800, 3, "#ffffff", { align: "left", size: 12 });'),
 # 게이지 400mg · 광고 표시
 ('dotText("400mg", 816, 1262, 4, "#e9f0ff", { align: "left", size: 10, fam: "Galmuri9" });', 'dotText("400mg", 816, 1262, 4, "#ffffff", { align: "left", size: 12 });'),
 ('dotText("광고 · 가상 제품", 72, 632, 4, "#e9ecf5", { align: "left", size: 10, fam: "Galmuri9", ol: 0 });', 'dotText("광고 · 가상 제품", 72, 632, 3, "#ffffff", { align: "left", size: 12, ol: 0 });'),
 # 말풍선
 ('const s = back(k), w = (textW(text, 10, "Galmuri9") * 4 + 40) * s, h = 60 * s,', 'const s = back(k), w = (textW(text, 12) * 4 + 40) * s, h = 68 * s,'),
 ('if (s > .85) dotText(text, x + 20, y + h / 2 + 2, 4, tcol, { align: "left", size: 10, fam: "Galmuri9", ol: 0 });', 'if (s > .85) dotText(text, x + 20, y + h / 2 + 2, 4, tcol, { align: "left", size: 12, ol: 0 });'),
]
for a, b in R:
    assert a in t, a[:70]
    t = t.replace(a, b)
p.write_text(t, encoding="utf-8"); print("ok")
