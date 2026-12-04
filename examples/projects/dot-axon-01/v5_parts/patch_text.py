"""도트 글자 가독성 — 짝수 배율이면 두 배 해상도 글꼴로(크기 같음, 획 촘촘), 위쪽 글자 외곽선 두껍게."""
from pathlib import Path
p = Path(__file__).resolve().parent.parent / "index.html"; t = p.read_text(encoding="utf-8")
R = [
 ('function dotText(text, x, cy, cell, color, { keyword = "", align = "center", size = 12, fam = "Galmuri11", ol = 1, shadow = 0 } = {}) {\n',
  'function dotText(text, x, cy, cell, color, { keyword = "", align = "center", size = 12, fam = "Galmuri11", ol = 1, shadow = 0 } = {}) {\n'
  '  // 가독성: 짝수 배율이면 글꼴을 두 배 해상도로 그려 획을 촘촘하게(보이는 크기는 같음). 외곽선 · 그림자 두께는 유지\n'
  '  if (cell >= 4 && cell % 2 === 0) { size *= 2; cell /= 2; ol *= 2; shadow *= 2; }\n'),
 ('for (let i = 3; i < d.length; i += 4) d[i] = d[i] >= 100 ? 255 : 0; g.putImageData(id, 0, 0);\n  const o = mk(cw, ch)',
  'for (let i = 3; i < d.length; i += 4) d[i] = d[i] >= 128 ? 255 : 0; g.putImageData(id, 0, 0);\n  const o = mk(cw, ch)'),
 ('0, 330, 6, "#ffffff", { keyword: DATA.keyword, ol: 1, shadow: 1 });', '0, 330, 6, "#ffffff", { keyword: DATA.keyword, ol: 1.5, shadow: 1 });'),
 ('for (let r = 1; r <= ol; r++) for (const [dx, dy] of', 'for (let r = 1; r <= Math.round(ol); r++) for (const [dx, dy] of'),
 ('document.fonts.load(FONT(26))]);', 'document.fonts.load(FONT(26)), document.fonts.load(FONT(24)), document.fonts.load(FONT(20)), document.fonts.load(FONT(20, "Galmuri9"))]);'),
]
for a, b in R:
    assert a in t, a[:70]
    t = t.replace(a, b)
p.write_text(t, encoding="utf-8"); print("ok")
