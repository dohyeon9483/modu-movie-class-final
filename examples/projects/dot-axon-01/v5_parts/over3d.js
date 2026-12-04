function over3D(cut, l, t) {
  const v = cut.c.view;
  if (v.scene === "cups" && v.cups === 4 && l > 1.8) { const fl = Math.floor(t * 6) % 2; bigNum("400+", W / 2, 640, 12, fl ? "#ff5a6a" : "#ff8a96", "#a8202e"); }
  if (v.scene === "cups" && v.cups === 1) bigNum("?", W / 2 + 150, 820, 12, "#ffd84a");
  if (v.scene === "cups" && v.cups === "vary") [[260, 0], [540, 1], [830, 2]].forEach(([x, i]) => { const k = back(clamp((l - .5 - i * .2) / .25)); if (k > .05) bigNum("?mg", x, 760 + (i === 2 ? -40 : 0), Math.max(1, Math.round(7 * k)), "#ffd84a"); });
}
