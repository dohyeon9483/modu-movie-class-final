// 시냅스 무대(C)의 줄거리 — 단계(syn)마다. 같은 시각을 효과음에도 쓴다
// ======================================================================
const SEATS = [0, 1, 2, 3, 4].map((i) => [27 + i * 54, 318]);
const ADE = (() => { const r = rng(42), a = []; for (let i = 0; i < 18; i++) a.push([18 + ((i * 37) % 234) + (r() - .5) * 8, 214 + r() * 80, r() * 6.28]); return a; })();
const KNOCK = (() => { const r = rng(7); return SEATS.map(([x], i) => [clamp(x + (i % 2 ? 26 : -26) + (r() - .5) * 10, 16, 254), 210 + r() * 30]); })();
const synCut = (p) => CUTS.find((c) => c.c.syn === p);
const dotStart = (cut) => (cut.mode === "to-dot" ? cut.dur * 0.55 : 0);   // to-dot 컷은 도트가 다 켜진 뒤부터
const EV = {
  spawn: (i) => synCut("spawn").dur * 0.5 + i * 0.075,
  seat: (i) => 0.15 + i * 0.18,
  cafIn: (i) => dotStart(synCut("cafIn")) + 0.35 + i * 0.1,
  block: (i) => 0.2 + i * 0.28,
  cup: (i) => 0.2 + i * 0.4,
};
window.SFX = [];
{
  const add = (n, l, name, gain = 1) => window.SFX.push({ t: +(cutN(n).start + l).toFixed(3), name, gain, cut: n });
  const at = (p) => synCut(p).n;
  CUTS.forEach((cut, i) => {
    const p = CUTS[i - 1];
    if (p && p.stage !== cut.stage && cut.mode !== "to-dot") add(cut.n, 0, cut.mode === "3d" ? "whoosh" : "swipe8", cut.mode === "3d" ? .55 : .5);
    if (cut.mode === "to-dot") add(cut.n, cut.dur * 0.3, "swipe8", .7);
    if (!cut.c.noAuto && cut.kind === "question") add(cut.n, 0.05, "q8");
    if (!cut.c.noAuto && cut.kind === "conclusion") add(cut.n, 0.03, "ex8");
    (cut.c.labels || []).forEach((_, j) => add(cut.n, 0.9 + j * 0.25, "tag", .7));
  });
  add(1, 0.2, "yawn8"); add(1, 1.0, "blip8", .6); add(1, 1.33, "blip8", .6);
  add(2, 0.6, "rise", .7);
  for (let i = 0; i < 18; i++) add(at("spawn"), EV.spawn(i) + 0.2, "tick8", .5);
  for (let i = 0; i < 5; i++) add(at("seat"), EV.seat(i) + 0.3, "land8", .8); add(at("seat"), 1.3, "down8", .8);
  add(5, 0.3, "fizz8", 1);
  add(6, 0.3, "gulp8", 1);
  add(7, cutN(7).dur * 0.7, "ppyong", .8);
  { const c = synCut("cafIn"), s = dotStart(c); for (let i = 0; i < 10; i++) add(c.n, s + 0.1 * i, "tick8", .45); add(c.n, s + 1.0, "ding", .7); for (let i = 0; i < 5; i++) add(c.n, EV.cafIn(i) + 0.3, "land8", .5); }
  for (let i = 0; i < 5; i++) { add(at("block"), EV.block(i) + 0.18, "lock8", .9); add(at("block"), EV.block(i) + 0.2, "pop", .6); }
  add(11, 0.4, "clink8", .9);
  for (let i = 0; i < 12; i++) add(12, 1.6 * (1 - Math.pow(1 - i / 12, 0.5)), "tick8", .5); add(12, 1.65, "ding", .8);
  for (let i = 0; i < 4; i++) add(13, EV.cup(i) + 0.15, "clink8", .8); add(13, 1.85, "warn8", 1);
  for (let b = 0.15; b < cutN(14).dur - 0.1; b += 0.55) add(14, b, "heart8", .9);
  for (let b = 0.15; b < cutN(15).dur - 0.2; b += 0.55) add(15, b, "heart8", .6);
  add(16, 0.7, "check", .9);
  add(17, 0.2, "fizz8", 1);
  add(18, 0.15, "jingle8", 1); add(18, cutN(18).dur - 0.5, "swipe8", .5);
  window.SFX.sort((a, b) => a.t - b.t);
}

