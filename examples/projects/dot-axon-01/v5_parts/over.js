function overDot(cut, l, t) {
  const c = cut.c, ph = c.syn, d = c.draw;
  if (d === "roomYawn") { const p = (t * .55) % 1, q = (t * .55 + .5) % 1; dotText("Z", 560 + p * 80, 740 - p * 150, 6, "#c8a8ff", { align: "left" }); dotText("z", 520 + q * 50, 800 - q * 100, 4, "#c8a8ff", { align: "left" }); }
  if (ph === "spawn") { const cnt = [...Array(18).keys()].filter((i) => l >= EV.spawn(i) + 0.2).length; if (cnt) { const pop = l - (EV.spawn(cnt - 1) + 0.2) < .12 ? 1.15 : 1; bigNum(`×${cnt}`, 870, 690, Math.round(12 * pop), "#d8b8ff", "#8a5ad8"); } }
  if (ph === "seat") SEATS.forEach(([sx, sy], i) => bubble(sx, sy - 14, "Zzz", clamp((l - EV.seat(i) - 0.45) / 0.2), "#efe6ff", "#5a3aa8"));
  if (ph === "cafIn") { const s = dotStart(cut); SEATS.forEach(([sx, sy]) => bubble(sx, sy - 14, "Zzz", 1, "#efe6ff", "#5a3aa8")); bigNum(`${Math.floor(30 * clamp((l - s) / 1.0))}분`, 300, 690, 11); if (l > s + 1.0) dotText("사람마다 다를 수 있어요", 140, 800, 3, "#e9f0ff", { align: "left", size: 10, fam: "Galmuri9" }); }
  if (ph === "block") {
    SEATS.forEach(([sx, sy], i) => { if (l < EV.block(i) + 0.15) bubble(sx, sy - 14, "Zzz", 1, "#efe6ff", "#5a3aa8"); });
    bubble(SEATS[0][0] + 14, 222, "비켜!", clamp((l - 0.1) / 0.15) * (l < 1.3 ? 1 : 0), "#ffd84a");
    bubble(KNOCK[1][0], KNOCK[1][1] - 12, "?!", clamp((l - EV.block(1) - 0.5) / 0.15) * (l < 2.3 ? 1 : 0), "#ffffff");
  }
  if (ph === "masked") { const s = back(clamp(l / 0.3)); pixBox(W / 2 - 330 * s, 1520, 660 * s, 120, "#1c1634", "#b07cff"); if (s > .9) dotText("아데노신 ×18 그대로", 0, 1582, 5, "#dcc0ff"); }
  if (d === "num") { const v = Math.round(400 * easeOut(clamp(l / 1.6))); bigNum(`${v}mg`, W / 2, 900, v >= 400 ? 14 : 13); gauge(v / 400, false, t); }
  if (d === "heart" && beatOf(l) > .4) dotText("두근", 760, 1140, 5, "#ff9aa6", { align: "left" });
}
// 3D 위에 겹쳐 그리는 것
function over3D(cut, l, t) {
  const v = cut.c.view;
  if (v.scene === "cups" && v.cups === 4 && l > 1.8) { const fl = Math.floor(t * 6) % 2; bigNum("400+", W / 2, 840, 12, fl ? "#ff5a6a" : "#ff8a96", "#a8202e"); }
  if (v.scene === "cups" && v.cups === 1) bigNum("?", W / 2 + 150, 820, 12, "#ffd84a");
}
