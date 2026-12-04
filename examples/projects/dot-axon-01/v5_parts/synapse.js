function synapse(cut, l, t) {
  const ph = cut.c.syn;
  D.drawImage(SYN, 0, 0);
  { const r = rng(17); for (let i = 0; i < 24; i++) { const x = (r() * DW + t * 4) % DW, y = 200 + r() * 125 + Math.sin(t + i) * 2; px(x, y, 1, 1, "rgba(200,180,255,.35)"); } }
  const bob = (i) => Math.round(Math.sin(t * 2.2 + ADE[i][2]) * 1.5);
  const late = ph === "masked";
  const seated = (i) => i < 5 && (ph === "seat" ? l > EV.seat(i) + 0.3 : ph === "cafIn" ? true : ph === "block" ? l < EV.block(i) + 0.15 : false);
  for (let i = 0; i < 18; i++) {
    let [x, y] = ADE[i], face = late ? "tired" : "sleepy", sq = 0;
    if (ph === "spawn") { const s = EV.spawn(i); if (l < s) continue; const k = clamp((l - s) / 0.25); y = lerp(196, y, easeOut(k)); sq = k >= 1 ? Math.max(0, 1 - (l - s - 0.25) / 0.15) : 0; }
    if (i < 5) {
      const [sx, sy] = SEATS[i];
      if (ph === "seat") { const s = EV.seat(i), k = clamp((l - s) / 0.3); x = lerp(x, sx, ease(k)); y = lerp(y, sy, ease(k)) - Math.sin(k * Math.PI) * 18; if (k >= 1) sq = Math.max(0, 1 - (l - s - 0.3) / 0.15); }
      else if (ph === "cafIn") { x = sx; y = sy; }
      else if (ph === "block") { const s = EV.block(i) + 0.15, k = clamp((l - s) / 0.45); if (l < s) { x = sx; y = sy; } else { x = lerp(sx, KNOCK[i][0], k); y = lerp(sy, KNOCK[i][1], k) - Math.sin(k * Math.PI) * 30; face = k < 1 ? "shock" : "sleepy"; } }
      else if (late) { x = KNOCK[i][0]; y = KNOCK[i][1]; }
    }
    blob(x, y + (seated(i) ? 0 : bob(i)), "ade", face, { sq, sweat: late });
  }
  if (ph === "cafIn" || ph === "block" || late) for (let i = 0; i < 5; i++) {
    const [sx, sy] = SEATS[i]; let y = 200, face = "awake", sq = 0;
    if (ph === "cafIn") { const s = EV.cafIn(i), k = clamp((l - s) / 0.35); if (l < s) continue; y = lerp(-12, 236 - (i % 2) * 14, easeOut(k)); }
    else if (ph === "block") { const s = EV.block(i), k = clamp((l - s) / 0.2); y = lerp(236 - (i % 2) * 14, sy, ease(k)); if (k >= 1) { sq = Math.max(0, 1 - (l - s - 0.2) / 0.15); face = "happy"; } }
    else { y = sy; face = "happy"; }
    blob(sx, y + (ph === "cafIn" ? Math.round(Math.sin(t * 3 + i)) : 0), "caf", face, { sq });
  }
  if (ph === "seat" || ph === "cafIn") { const k0 = ph === "seat" ? clamp((l - 1.2) / 0.3) : 1; if (k0 > 0) SEATS.forEach(([sx]) => { for (let w = 0; w < 3; w++) { const p = (t * .9 + w / 3) % 1, r = 6 + p * 40; for (let a = 0.25; a < Math.PI - 0.25; a += 0.06) if (BAYER[Math.round(a * 20) % 4][w] < 10 * (1 - p)) px(sx + Math.cos(a) * r, 358 + Math.sin(a) * r * .7, 2, 1, "#c89cff"); } }); }
}
