// 사람(책상 앞, 의자에 앉음) — 디더링 없이 깔끔한 두 단계 명암 + 외곽선
function flatEll(cx, cy, rx, ry, base, shade, ox = 3, oy = 3) {
  for (let y = -ry; y <= ry; y++) for (let x = -rx; x <= rx; x++) {
    if ((x / rx) ** 2 + (y / ry) ** 2 > 1) continue;
    const inner = ((x + ox) / rx) ** 2 + ((y + oy) / ry) ** 2 <= 1;   // 왼쪽 위로 비킨 타원 밖 = 그늘
    px(cx + x, cy + y, 1, 1, inner ? base : shade);
  }
}
function person(t, l, calm) {
  const cx = 110, bob = Math.round(Math.sin(l * 1.7) * .8), hy = 204 + bob;
  // 의자: 등받이 · 팔걸이 · 기둥 · 바퀴
  px(cx - 37, 196, 74, 98, INK); px(cx - 36, 197, 72, 96, "#4a2c3a"); px(cx - 36, 197, 72, 4, "#6a4458"); px(cx - 36, 197, 5, 96, "#5a3848"); for (let y = 206; y < 290; y += 12) px(cx - 30, y, 60, 1, "#3c2230");
  px(cx - 44, 270, 10, 26, INK); px(cx - 43, 271, 8, 24, "#3a2230"); px(cx + 34, 270, 10, 26, INK); px(cx + 35, 271, 8, 24, "#3a2230");
  px(cx - 3, 330, 7, 44, INK); px(cx - 2, 330, 5, 44, "#8a8f9a"); px(cx - 2, 330, 1, 44, "#c3c8d2");
  for (const s of [-1, 1]) for (let i = 0; i < 34; i++) { px(cx + s * i, 374 + Math.floor(i / 6), 1, 4, INK); px(cx + s * i, 375 + Math.floor(i / 6), 1, 2, "#5a5f6a"); }
  for (const s of [-34, -12, 12, 34]) { ell(cx + s, 383, 4, 4, INK); ell(cx + s, 383, 3, 3, "#2a2d38"); }
  px(cx - 44, 324, 88, 8, INK); px(cx - 43, 325, 86, 6, "#4a2c3a");
  for (const s of [-1, 1]) { px(cx + s * 15 - 9, 330, 18, 50, INK); px(cx + s * 15 - 8, 330, 16, 50, "#2a3050"); px(cx + s * 15 - 8, 330, 4, 50, "#3a4268"); px(cx + s * 15 - 11, 378, 22, 9, INK); px(cx + s * 15 - 10, 379, 20, 7, "#e9e6dc"); px(cx + s * 15 - 10, 384, 20, 2, "#b8b4a8"); }
  // 몸(후드티) — 둥근 어깨
  for (let y = 232; y <= 300; y++) {
    const hw = Math.round(y < 244 ? 16 + Math.sqrt(Math.max(0, 144 - (244 - y) ** 2)) * 1.0 : 28 + Math.min(4, (y - 244) / 10));
    px(cx - hw - 1, y + bob, hw * 2 + 2, 1, INK);
    px(cx - hw, y + bob, hw * 2, 1, "#4a6cc0"); px(cx - hw, y + bob, 6, 1, "#6a8ad8"); px(cx + hw - 8, y + bob, 8, 1, "#34509a");
  }
  // 후드 목둘레 · 끈
  for (let i = 0; i < 9; i++) { px(cx - 13 + i, 233 + i + bob, 3, 2, "#34509a"); px(cx + 11 - i, 233 + i + bob, 3, 2, "#34509a"); }
  px(cx - 6, 244 + bob, 2, 14, "#e9e6dc"); px(cx + 5, 244 + bob, 2, 14, "#e9e6dc");
  px(cx - 12, 272 + bob, 24, 12, "#3e5eae"); px(cx - 12, 272 + bob, 24, 1, "#34509a");
  // 책상 위 팔(소매) · 손
  for (const s of [-1, 1]) {
    const x0 = s < 0 ? cx - 62 : cx + 26;
    px(x0 - 1, 286, 38, 14, INK); px(x0, 287, 36, 12, "#4a6cc0"); px(x0, 287, 36, 3, "#6a8ad8"); px(x0, 296, 36, 3, "#34509a");
    const hx = s < 0 ? cx - 66 : cx + 66; ell(hx, 293, 6, 5, INK); flatEll(hx, 293, 5, 4, "#f2c9a0", "#d9a77c", 1, 1);
  }
  // 목 · 머리
  px(cx - 6, 226 + bob, 12, 8, "#d9a77c");
  ell(cx, hy, 25, 23, INK); flatEll(cx, hy, 24, 22, "#f6cfa6", "#e0ae82");
  ell(cx - 24, hy + 3, 4, 6, INK); flatEll(cx - 24, hy + 3, 3, 5, "#f6cfa6", "#e0ae82", 1, 1); ell(cx + 24, hy + 3, 4, 6, INK); flatEll(cx + 24, hy + 3, 3, 5, "#e0ae82", "#c99468", 1, 1);
  // 머리카락: 둥근 덮개 + 굵은 앞머리 덩어리
  for (let y = -26; y <= -4; y++) for (let x = -27; x <= 27; x++) { if ((x / 27) ** 2 + ((y + 4) / 24) ** 2 > 1) continue; px(cx + x, hy + y, 1, 1, x < -12 && y < -14 ? "#4a3528" : "#2e211b"); }
  for (let i = 0; i < 6; i++) { const x = cx - 24 + i * 9, h = [9, 12, 8, 11, 9, 7][i]; for (let k = 0; k < h; k++) px(x + Math.floor(k / 3), hy - 6 + k, 9 - Math.floor(k * 9 / h), 1, "#2e211b"); }
  px(cx - 25, hy - 6, 3, 12, "#2e211b"); px(cx + 22, hy - 6, 3, 12, "#2e211b");
  px(cx - 16, hy - 20, 10, 2, "#6a4e3c"); px(cx - 12, hy - 22, 6, 2, "#6a4e3c");
  // 볼
  px(cx - 18, hy + 9, 6, 3, "#f29a9a"); px(cx + 12, hy + 9, 6, 3, "#f29a9a");
  if (calm) {
    // 차분: 뜬 눈 · 작은 미소
    for (const ex of [cx - 11, cx + 8]) { px(ex - 1, hy + 1, 6, 7, INK); px(ex, hy + 2, 4, 5, "#2a1e1a"); px(ex, hy + 2, 2, 2, "#ffffff"); }
    px(cx - 4, hy + 13, 8, 2, "#8a3040"); px(cx - 5, hy + 12, 1, 1, "#8a3040"); px(cx + 4, hy + 12, 1, 1, "#8a3040");
  } else {
    const yawn = Math.max(0, Math.sin(clamp(l / 1.8) * Math.PI));
    // 감은 눈 «︶»
    for (const ex of [cx - 13, cx + 6]) { px(ex, hy + 3, 2, 2, INK); px(ex + 2, hy + 5, 3, 2, INK); px(ex + 5, hy + 3, 2, 2, INK); }
    if (yawn > .35) { px(cx - 15, hy + 7, 2, 3, "#9fe0ff"); px(cx - 15, hy + 7, 1, 1, "#ffffff"); }
    // 하품하는 입(크게 벌림)
    const mh = Math.max(2, Math.round(2 + yawn * 9)), mw = Math.max(3, Math.round(3 + yawn * 3));
    ell(cx, hy + 14, mw + 1, Math.ceil(mh / 2) + 1, INK); ell(cx, hy + 14, mw, Math.ceil(mh / 2), "#6a1c28");
    if (mh > 5) { px(cx - mw + 2, hy + 14 - Math.ceil(mh / 2) + 1, mw * 2 - 3, 1, "#ffffff"); ell(cx, hy + 14 + Math.floor(mh / 4), Math.max(1, mw - 2), Math.max(1, Math.floor(mh / 4)), "#e46a7a"); }
  }
}
