"""편집실 코멘트 4개 반영 (v5 → v6)."""
from pathlib import Path
HERE = Path(__file__).resolve().parent
p = HERE.parent / "index.html"; t = p.read_text(encoding="utf-8")


def rep(a, b):
    global t
    assert a in t, a[:70]
    t = t.replace(a, b)


# ── 코멘트 1.7초: 의자 · 다리가 보이게
rep('  px(cx - 30, 218, 60, 70, "#3a2430"); px(cx - 30, 218, 60, 3, "#5a3a48");',
    '''  // 사무용 의자: 등받이(머리 뒤까지) · 팔걸이 · 기둥 · 바퀴 다리
  px(cx - 39, 190, 78, 104, INK); px(cx - 38, 191, 76, 102, "#4a2c3a"); px(cx - 38, 191, 76, 4, "#6a4458"); px(cx - 38, 191, 5, 102, "#5a3848"); for (let y = 200; y < 290; y += 12) px(cx - 32, y, 64, 1, "#3c2230");
  px(cx - 46, 268, 10, 28, INK); px(cx - 45, 269, 8, 26, "#3a2230"); px(cx + 36, 268, 10, 28, INK); px(cx + 37, 269, 8, 26, "#3a2230");
  px(cx - 3, 330, 7, 44, INK); px(cx - 2, 330, 5, 44, "#8a8f9a"); px(cx - 2, 330, 1, 44, "#c3c8d2");
  for (const s of [-1, 1]) for (let i = 0; i < 34; i++) { px(cx + s * i, 374 + Math.floor(i / 6), 1, 4, INK); px(cx + s * i, 375 + Math.floor(i / 6), 1, 2, "#5a5f6a"); }
  for (const s of [-34, -12, 12, 34]) { ell(cx + s, 383, 4, 4, INK); ell(cx + s, 383, 3, 3, "#2a2d38"); }
  px(cx - 44, 324, 88, 8, INK); px(cx - 43, 325, 86, 6, "#4a2c3a");
  // 다리 · 신발(책상 아래로 보임)
  for (const s of [-1, 1]) { px(cx + s * 16 - 9, 330, 18, 50, INK); px(cx + s * 16 - 8, 330, 16, 50, "#2a3050"); px(cx + s * 16 - 8, 330, 4, 50, "#3a4268"); px(cx + s * 16 - 11, 378, 22, 9, INK); px(cx + s * 16 - 10, 379, 20, 7, "#e9e6dc"); px(cx + s * 16 - 10, 384, 20, 2, "#b8b4a8"); }''')
# 러그를 의자 아래로
rep('px(135 + x, 410 + y, 1, 1,', 'px(135 + x, 420 + y, 1, 1,')

# ── 코멘트 11.5초: 시냅스 부위 이름표 (spawn 컷은 길게)
rep('draw: "syn", syn: "spawn", note: SRC_SCI, caption: "오래 깨어 있으면\\n아데노신이 쌓여요" },',
    'draw: "syn", syn: "spawn", min: 4.6, note: SRC_SCI, caption: "오래 깨어 있으면\\n아데노신이 쌓여요" },')
rep('  if (ph === "spawn") {', '''  if (ph === "spawn" || ph === "seat") {
    const s0 = ph === "spawn" ? cut.dur * 0.65 : -0.6, out = ph === "seat" ? clamp(1 - (l - 1.1) / 0.2) : 1;
    if (out > 0) [[840, 470, 600, 560, "보내는 신경세포 끝"], [150, 1000, 250, 960, "시냅스 틈(아데노신이 쌓이는 곳)"], [108, 1300, 210, 1420, "수용체(아데노신이 앉는 자리)"], [820, 1660, 600, 1590, "받는 신경세포"]]
      .forEach(([x0, y0, x1, y1, s], i) => { V.globalAlpha = out; tagLabel(x0, y0, x1, y1, s, clamp((l - s0 - i * 0.18) / 0.4)); V.globalAlpha = 1; });
  }
  if (ph === "spawn") {''')

# ── 코멘트 26.4초: 3D 두근거리는 사람 (13번 컷 · 14번 컷의 3D 부분)
a = t.index('    { stage: "G", kind: "explain", mode: "3d", view: { scene: "torso", cam: [1.2, 1.4, 10.5]'); b = t.index("\n", t.index("\n", a) + 1) + 1
t = t[:a] + '''    { stage: "I", kind: "explain", mode: "3d", view: { scene: "palp", cam: [0.9, 1.3, 7.4], cam2: [0.3, 1.0, 5.2], target: [0, 0.7, 0] },
      labels: [{ at: [-0.2, 0.38, 0.62], text: "쿵쾅쿵쾅", dx: -230, dy: 260 }], note: SRC_MFDS, caption: "넘치면 심장이 빨리 뛰고\\n두근거릴 수 있어요" },
''' + t[b:]
rep('view: { scene: "torso", cam: [0.5, 1.2, 6.4], cam2: [0.2, 1.15, 3.2], target: [-0.2, 1.0, 0], focus: "heart" }, draw: "heart"',
    'view: { scene: "palp", cam: [0.3, 1.0, 5.2], cam2: [-0.1, 0.45, 1.7], target: [-0.2, 0.38, 0.6] }, draw: "heart"')
rep("// ---------- H 커피잔 ----------", (HERE / "palp.js").read_text(encoding="utf-8") + "// ---------- H 커피잔 ----------")
rep("function anim3D(cut, l, v) {\n  const T = cut.start + l;", "function anim3D(cut, l, v) {\n  const T = cut.start + l;\n  if (v.scene === \"palp\") animPalp(l, T);")
p.write_text(t, encoding="utf-8"); print("ok")
