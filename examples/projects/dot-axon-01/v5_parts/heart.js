function heartStage(n, l, t) {
  const beat = beatOf(l), cx = 135;
  for (let y = 0; y < DH; y++) for (let x = 0; x < DW; x++) { const d = Math.hypot((x - cx) / 135, (y - 250) / 240), v = clamp(d - .3 - beat * .15); px(x, y, 1, 1, v * 16 > BAYER[y % 4][x % 4] * 1.3 ? "#2a0810" : d < .45 ? "#5a1422" : "#45101c"); }
  for (let i = 0; i < 18; i++) { const r = rng(i * 7 + 1), x = r() * DW, y = (r() * DH + t * (8 + r() * 10)) % DH; px(x, DH - y, 1, 2, "rgba(255,120,140,.35)"); }
  // 몸(셔츠)
  for (let y = 214; y < DH; y++) { const hw = Math.min(128, 48 + (y - 214) * 1.5); px(cx - hw - 1, y, hw * 2 + 2, 1, INK); for (let x = -hw; x < hw; x++) { const u = x / hw; px(cx + x, y, 1, 1, u < -.6 ? "#5277c4" : u > .55 ? "#2c4680" : (Math.abs(x) % 23 === 0 && y > 260) ? "#36569a" : "#3d5fa8"); } }
  px(cx - 16, 214, 32, 14, "#e5b98f"); for (let i = 0; i < 12; i++) { px(cx - 22 + i, 216 + i, 2, 2, "#e9f0ff"); px(cx + 20 - i, 216 + i, 2, 2, "#e9f0ff"); }
  // 가슴 빛 + 심장
  const glowR = 34 + beat * 22;
  for (let y = -60; y <= 60; y++) for (let x = -60; x <= 60; x++) { const d = Math.hypot(x, y) / glowR; if (d < 1 && BAYER[(y + 64) % 4][(x + 64) % 4] / 16 > d) px(cx - 26 + x, 316 + y, 1, 1, "rgba(255,90,110,.45)"); }
  const S = 7 + Math.round(beat * 3), HP = [".##.##.", "#######", "#######", ".#####.", "..###..", "...#..."];
  HP.forEach((row, y) => [...row].forEach((ch, x) => { if (ch === "#") px(cx - 26 + (x - 3.5) * S - 1, 316 + (y - 3) * S - 1, S + 2, S + 2, INK); }));
  HP.forEach((row, y) => [...row].forEach((ch, x) => { if (ch === "#") px(cx - 26 + (x - 3.5) * S, 316 + (y - 3) * S, S, S, y < 2 && x < 3 ? "#ff9aa6" : y > 3 ? "#b8202e" : "#ff3a4a"); }));
  // 얼굴(불안한 표정 · 땀)
  ell(cx, 160, 45, 52, INK); shadeEllipse(cx, 160, 44, 51, ["#f6d6b4", "#e5b98f", "#bd8a60"]);
  ell(cx - 44, 166, 7, 11, "#d9a878"); ell(cx + 44, 166, 7, 11, "#c99868");
  shadeEllipse(cx, 128, 46, 28, ["#4a3a33", "#2c221e", "#1a1412"], -28, 6); for (let i = 0; i < 8; i++) px(cx - 34 + i * 9, 132, 7, 5, "#2c221e");
  px(cx - 30, 146, 18, 3, "#2a1e1a"); px(cx - 16, 143, 4, 3, "#2a1e1a"); px(cx + 12, 146, 18, 3, "#2a1e1a"); px(cx + 12, 143, 4, 3, "#2a1e1a");
  const jit = beat > .5 ? 1 : 0;
  px(cx - 27 + jit, 156, 12, 10, "#ffffff"); px(cx + 15 + jit, 156, 12, 10, "#ffffff"); px(cx - 22 + jit, 158, 5, 6, INK); px(cx + 20 + jit, 158, 5, 6, INK); px(cx - 21 + jit, 158, 2, 2, "#ffffff"); px(cx + 21 + jit, 158, 2, 2, "#ffffff");
  for (let x = -12; x <= 12; x++) px(cx + x, 186 + Math.round(Math.sin(x * .8 + t * 8) * 1.5), 1, 2, "#7a2630");
  px(cx - 32, 176, 9, 4, "#f1a3a3"); px(cx + 23, 176, 9, 4, "#f1a3a3");
  for (let s = 0; s < 3; s++) { const ph = (t * .8 + s / 3) % 1, x = cx + (s === 1 ? -50 : 46) + (s === 2 ? 6 : 0), y = 128 + ph * 40 + s * 6; px(x, y, 3, 5, "#9fe0ff"); px(x + 1, y - 2, 1, 2, "#9fe0ff"); px(x, y + 1, 1, 2, "#ffffff"); }
  // 번개(불안 · 신경과민)
  for (const [bx, s] of [[54, 1], [212, -1]]) { if (Math.floor(t * 6 + (s > 0 ? 0 : 3)) % 3 === 0) continue; [[0, 0], [6 * s, 10], [0, 12], [8 * s, 24], [2 * s, 26], [10 * s, 40]].forEach(([dx, dy], i, a) => { if (!i) return; const [x0, y0] = a[i - 1]; for (let k = 0; k <= 6; k++) { const x = bx + lerp(x0, dx, k / 6), y = 70 + lerp(y0, dy, k / 6); px(x - 1, y - 1, 4, 4, INK); px(x, y, 2, 2, "#ffd84a"); } }); }
  // 심전도 모니터
  px(150, 380, 110, 62, INK); px(152, 382, 106, 58, "#0c1a14"); for (let x = 154; x < 256; x += 8) px(x, 384, 1, 54, "#123326"); for (let y = 388; y < 438; y += 8) px(154, y, 102, 1, "#123326");
  for (let x = 0; x < 102; x++) { const ph = ((x / 102) * 2 - l / 0.55) % 1, f = ph < 0 ? ph + 1 : ph, yv = f > .45 && f < .5 ? -18 : f > .5 && f < .55 ? 12 : f > .55 && f < .6 ? -5 : 0; px(154 + x, 412 + yv, 2, 2, "#5aff9a"); }
  return beat;
}
