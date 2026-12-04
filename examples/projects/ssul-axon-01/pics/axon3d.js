// AXON 썰 — 3D 장면 v2 (three.js, 코드로만 그림 · 과금 없음)
// 제품 결에 맞춤: 검정 무광 + AXON 블루 · 레드, 캔의 «신경 가지» 무늬가 벽에서 은은히 빛남, 반사(환경광) · 빛 번짐(블룸).
// 불러 쓰는 페이지에 importmap 이 있어야 한다:
//   {"imports":{"three":"https://cdn.jsdelivr.net/npm/three@0.170.0/build/three.module.js","three/addons/":"https://cdn.jsdelivr.net/npm/three@0.170.0/examples/jsm/"}}
// 쓰는 법: const S = await (await import('./pics/axon3d.js')).create();
//   S.render('cups', { k, from, to })   커피잔이 from 개에서 to 개까지 차례로 늘어남(k = 그 줄 안 시각, 초)
//   S.render('chat', { k, step })       대각선(/)으로 나눈 카톡 장면. step: typing · ask · dunno · guess · better
// 돌려주는 것: 캔버스(1080×1050)
import * as THREE from "three";
import { RoomEnvironment } from "three/addons/environments/RoomEnvironment.js";
import { EffectComposer } from "three/addons/postprocessing/EffectComposer.js";
import { RenderPass } from "three/addons/postprocessing/RenderPass.js";
import { UnrealBloomPass } from "three/addons/postprocessing/UnrealBloomPass.js";
import { OutputPass } from "three/addons/postprocessing/OutputPass.js";

export async function create() {
const W = 1080, H = 1050;
const FONT = '"Noto Sans KR","Malgun Gothic",sans-serif';
const BLUE = "#2f5bff", BLUE2 = "#6f95ff", RED = "#ff3048";
const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v));
const back = k => { k = clamp(k); const s = 1.7; return 1 + (s + 1) * Math.pow(k - 1, 3) + s * Math.pow(k - 1, 2); };
const eo = k => 1 - Math.pow(1 - clamp(k), 3);

const gl = document.createElement("canvas"); gl.width = W; gl.height = H;
const renderer = new THREE.WebGLRenderer({ canvas: gl, antialias: true, preserveDrawingBuffer: true });
renderer.setPixelRatio(1); renderer.setSize(W, H, false);
renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = .95;
const pmrem = new THREE.PMREMGenerator(renderer);
const envMap = pmrem.fromScene(new RoomEnvironment(), .04).texture;
const composer = new EffectComposer(renderer); composer.setPixelRatio(1); composer.setSize(W, H);
const rp = new RenderPass(new THREE.Scene(), new THREE.PerspectiveCamera()); composer.addPass(rp);
const bloom = new UnrealBloomPass(new THREE.Vector2(W, H), .22, .3, .93); composer.addPass(bloom);
composer.addPass(new OutputPass());
function shoot(scene, cam) { rp.scene = scene; rp.camera = cam; composer.render(); }

const out = document.createElement("canvas"); out.width = W; out.height = H; const o2 = out.getContext("2d");
const tmp = document.createElement("canvas"); tmp.width = W; tmp.height = H; const t2 = tmp.getContext("2d");

function canvasTex(w, h, draw, srgb = true) { const cv = document.createElement("canvas"); cv.width = w; cv.height = h; draw(cv.getContext("2d"), w, h);
  const t = new THREE.CanvasTexture(cv); if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t; }
let seed = 7; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
function noise(g, w, h, n, a) { for (let i = 0; i < n; i++) { g.fillStyle = `rgba(255,255,255,${rnd() * a})`; g.fillRect(rnd() * w, rnd() * h, 1.5, 1.5); } }
const phys = (color, o = {}) => new THREE.MeshPhysicalMaterial(Object.assign({ color, roughness: .6, envMap, envMapIntensity: .6 }, o));
function mesh(geo, m, x = 0, y = 0, z = 0, cast = true) { const o = new THREE.Mesh(geo, m); o.position.set(x, y, z); o.castShadow = cast; o.receiveShadow = true; return o; }

// AXON 캔의 «신경 가지» 무늬 — 가운데 점에서 가지가 뻗어 나간다(빛나는 선)
function neuron(g, cx, cy, len, ang, depth, col, wdt) {
  if (depth <= 0 || len < 4) return;
  const ex = cx + Math.cos(ang) * len, ey = cy + Math.sin(ang) * len;
  const mx = (cx + ex) / 2 + (rnd() - .5) * len * .35, my = (cy + ey) / 2 + (rnd() - .5) * len * .35;
  g.strokeStyle = col; g.lineWidth = wdt; g.lineCap = "round"; g.beginPath(); g.moveTo(cx, cy); g.quadraticCurveTo(mx, my, ex, ey); g.stroke();
  const n = 2 + (rnd() < .35 ? 1 : 0);
  for (let i = 0; i < n; i++) neuron(g, ex, ey, len * (.62 + rnd() * .18), ang + (rnd() - .5) * 1.3, depth - 1, col, Math.max(.8, wdt * .68));
}
function neuronTex(col, { bg = "#000", cx = .5, cy = .5, arms = 9, len = 190, depth = 6, w = 2048, h = 2048, glowDot = false } = {}) {
  return canvasTex(w, h, (g) => { g.fillStyle = bg; g.fillRect(0, 0, w, h);
    g.shadowColor = col; g.shadowBlur = 0;
    for (let i = 0; i < arms; i++) neuron(g, cx * w, cy * h, len * (.8 + rnd() * .4), i / arms * Math.PI * 2 + rnd() * .4, depth, col, 2.2);
    if (glowDot) { g.fillStyle = col; g.beginPath(); g.arc(cx * w, cy * h, 18, 0, 7); g.fill(); } });
}

// ───────── 공통 무대: 검정 스튜디오 + 뒤 벽의 신경 무늬(빛남) + 반사되는 바닥/책상 ─────────
function stage(accent, { wallY = 1.6, wallZ = -1.4, wallW = 7, wallH = 4.4, glow = .9 } = {}) {
  const s = new THREE.Scene(); s.background = new THREE.Color("#050608"); s.environment = envMap;
  s.fog = new THREE.Fog("#050608", 4, 9);
  const nt = neuronTex(accent, { arms: 12, len: 300, depth: 8 });
  const wall = mesh(new THREE.PlaneGeometry(wallW, wallH), new THREE.MeshStandardMaterial({ color: "#07080b", roughness: .95, emissive: "#ffffff", emissiveMap: nt, emissiveIntensity: glow }), 0, wallY, wallZ, false);
  s.add(wall);
  s.add(new THREE.HemisphereLight("#c9d4ff", "#0a0a0e", .55));
  return { s, wall };
}

// ═════════ 장면 1: 커피잔이 늘어나는 책상 ═════════
const C1 = stage(BLUE, { wallY: 1.5, wallZ: -1.6, glow: .1 });
const cups = C1.s;
const cupCam = new THREE.PerspectiveCamera(30, W / H, .05, 50);
const desk = mesh(new THREE.BoxGeometry(3.2, .05, 1.6), phys("#2a2019", { roughness: .45, clearcoat: .5, clearcoatRoughness: .3, envMapIntensity: .25 }), 0, .75, -.1); cups.add(desk);
{ const key = new THREE.SpotLight("#ffe2c4", 7, 6, .55, .8, 1.6); key.position.set(.8, 2.1, .9); key.target.position.set(0, .8, 0); key.castShadow = true; key.shadow.mapSize.set(2048, 2048); key.shadow.bias = -.0003; cups.add(key, key.target);
  const rimB = new THREE.SpotLight(BLUE2, 6, 6, .6, .8, 1.4); rimB.position.set(-1.3, 1.5, -.9); rimB.target.position.set(0, .9, 0); cups.add(rimB, rimB.target);
  const fill = new THREE.PointLight("#ffffff", .25, 3, 1.5); fill.position.set(-.6, 1.0, .9); cups.add(fill); }
// 테이크아웃 컵 — 흰 컵 · 크라프트 슬리브 · 검정 뚜껑(실제 컵처럼 살짝 광택)
const sleeveTex = canvasTex(512, 128, (g, w, h) => { g.fillStyle = "#a8743f"; g.fillRect(0, 0, w, h); for (let i = 0; i < 4000; i++) { g.fillStyle = `rgba(60,35,15,${rnd() * .18})`; g.fillRect(rnd() * w, rnd() * h, 2, 2); }
  g.fillStyle = "rgba(255,255,255,.08)"; for (let x = 0; x < w; x += 6) g.fillRect(x, 0, 2, h); });
const cupBodyM = phys("#e9e5dc", { roughness: .5, clearcoat: .3, clearcoatRoughness: .4, envMapIntensity: .3 });
const lidM = phys("#141416", { roughness: .3, clearcoat: .8 });
function makeCup() {
  const g = new THREE.Group();
  const prof = [[.0, 0], [.05, 0], [.053, .004], [.069, .236], [.073, .24]].map(([x, y]) => new THREE.Vector2(x, y));
  g.add(mesh(new THREE.LatheGeometry(prof, 48), cupBodyM));
  g.add(mesh(new THREE.CylinderGeometry(.0655, .0585, .085, 48, 1, true), phys("#fff", { map: sleeveTex, roughness: .9, side: THREE.DoubleSide }), 0, .13, 0));
  const lid = [[0, .238], [.076, .238], [.078, .25], [.07, .256], [.062, .272], [.0, .274]].map(([x, y]) => new THREE.Vector2(x, y));
  g.add(mesh(new THREE.LatheGeometry(lid, 48), lidM));
  g.add(mesh(new THREE.BoxGeometry(.026, .006, .012), phys("#000", { roughness: .4 }), .034, .274, 0));
  return g;
}
const CUP_POS = [[-.11, .2], [.15, .24], [-.37, .05], [.4, .08]];
const cupObjs = CUP_POS.map(([x, z], i) => { const c = makeCup(); c.position.set(x, .775, z); c.rotation.y = i * 1.7; cups.add(c); return c; });
// 김(가는 연기) — 잔이 다 놓인 뒤 은은하게
const steamTex = canvasTex(128, 256, (g, w, h) => { const gr = g.createLinearGradient(0, h, 0, 0); gr.addColorStop(0, "rgba(255,255,255,.0)"); gr.addColorStop(.3, "rgba(255,255,255,.35)"); gr.addColorStop(1, "rgba(255,255,255,0)");
  g.strokeStyle = gr; g.lineWidth = 18; g.lineCap = "round"; g.filter = "blur(6px)"; g.beginPath(); g.moveTo(64, h); g.bezierCurveTo(20, h * .7, 110, h * .4, 60, 0); g.stroke(); });
const steams = cupObjs.map(c => { const sp = new THREE.Sprite(new THREE.SpriteMaterial({ map: steamTex, transparent: true, depthWrite: false, opacity: 0 })); sp.scale.set(.09, .2, 1); sp.position.set(c.position.x, .78 + .38, c.position.z); cups.add(sp); return sp; });

// ═════════ 장면 2: 카톡 — 대각선(/)으로 나눈 두 사람 ═════════
// 캐릭터: 검정 후드(제품 사진의 사람들처럼) + 맛 색 포인트(나 = 블루, 친구 = 레드). 매끈한 인형 결, 얼굴은 단순하게.
function makeChar({ accent, hair = "#16120f", skin = "#f1cdb0" }) {
  const g = new THREE.Group();
  const hood = phys("#15161b", { roughness: .85, sheen: 1, sheenColor: new THREE.Color("#3a3f50"), sheenRoughness: .6 });
  const skinM = phys(skin, { roughness: .55, sheen: .6, sheenColor: new THREE.Color("#ffb8a0") });
  const torso = mesh(new THREE.CapsuleGeometry(.36, .3, 10, 32), hood, 0, .5, 0); torso.scale.set(1.05, 1, .74); g.add(torso);
  const hoodBack = mesh(new THREE.TorusGeometry(.2, .085, 16, 40), hood, 0, .92, -.04); hoodBack.rotation.x = -.15; g.add(hoodBack);
  // 후드 끈(맛 색)
  [-.06, .06].forEach(x => g.add(mesh(new THREE.CylinderGeometry(.009, .009, .2, 8), phys(accent, { emissive: accent, emissiveIntensity: .25, roughness: .4 }), x, .78, .25)));
  g.add(mesh(new THREE.CylinderGeometry(.06, .07, .12, 24), skinM, 0, .96, .02));          // 목
  const head = new THREE.Group(); head.position.set(0, 1.22, .03); g.add(head);
  const skull = mesh(new THREE.SphereGeometry(.26, 48, 32), skinM); skull.scale.set(.95, 1.04, .98); head.add(skull);
  const hairM = phys(hair, { roughness: .55, sheen: 1, sheenColor: new THREE.Color("#4a4a58") });
  const cap = mesh(new THREE.SphereGeometry(.272, 48, 24, 0, Math.PI * 2, 0, Math.PI * .5), hairM, 0, .03, -.02); cap.rotation.x = -.32; cap.scale.set(1, 1.02, 1.04); head.add(cap);
  const fringe = mesh(new THREE.SphereGeometry(.2, 32, 16, 0, Math.PI * 2, 0, Math.PI * .35), hairM, 0, .14, .1); fringe.rotation.x = .9; fringe.scale.set(1.3, .6, 1); head.add(fringe);
  [-.25, .25].forEach(x => head.add(mesh(new THREE.SphereGeometry(.045, 16, 12), skinM, x, 0, 0, false)));
  const eyeM = phys("#0b0b0d", { roughness: .15, clearcoat: 1 });
  const eyes = [-.085, .085].map(x => { const e = mesh(new THREE.SphereGeometry(.028, 20, 16), eyeM, x, .015, .232, false); e.scale.set(1, 1.2, .5); head.add(e); return e; });
  const brows = [-.09, .09].map(x => { const b = mesh(new THREE.CapsuleGeometry(.008, .06, 4, 8), hairM, x, .095, .24, false); b.rotation.z = Math.PI / 2; head.add(b); return b; });
  const mouthM = phys("#6a2525", { roughness: .5 });
  const mouths = {
    flat: (() => { const m = mesh(new THREE.CapsuleGeometry(.008, .05, 4, 8), mouthM, 0, -.1, .245, false); m.rotation.z = Math.PI / 2; return m; })(),
    smile: (() => { const m = mesh(new THREE.TorusGeometry(.045, .01, 8, 24, Math.PI), mouthM, 0, -.08, .24, false); m.rotation.z = Math.PI; return m; })(),
    frown: mesh(new THREE.TorusGeometry(.035, .01, 8, 24, Math.PI), mouthM, 0, -.125, .238, false),
    o: mesh(new THREE.TorusGeometry(.02, .009, 8, 20), mouthM, 0, -.105, .245, false),
  };
  Object.values(mouths).forEach(m => head.add(m));
  // 팔 → 가슴 앞 폰(두 손으로 쥠)
  [-1, 1].forEach(s => { const up = mesh(new THREE.CapsuleGeometry(.09, .26, 8, 16), hood, s * .33, .52, .12); up.rotation.set(-.9, 0, s * .5); g.add(up);
    const fo = mesh(new THREE.CapsuleGeometry(.08, .16, 8, 16), hood, s * .17, .56, .36); fo.rotation.set(-1.4, 0, s * 1.1); g.add(fo);
    g.add(mesh(new THREE.SphereGeometry(.062, 20, 14), skinM, s * .085, .6, .46)); });
  const phone = new THREE.Group(); phone.position.set(0, .68, .47); phone.rotation.x = -.7; g.add(phone);
  phone.add(mesh(new THREE.BoxGeometry(.15, .3, .016), phys("#0a0a0c", { metalness: .6, roughness: .25, clearcoat: 1 }), 0, 0, 0));
  const scrTex = canvasTex(150, 300, (c, w, h) => { const gr = c.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, "#1a2340"); gr.addColorStop(1, "#0d1326"); c.fillStyle = gr; c.fillRect(0, 0, w, h);
    c.fillStyle = accent; c.beginPath(); c.roundRect(14, 60, 90, 34, 14); c.fill(); c.fillStyle = "#e8ecff"; c.beginPath(); c.roundRect(48, 110, 88, 34, 14); c.fill(); c.fillStyle = accent; c.beginPath(); c.roundRect(14, 160, 70, 34, 14); c.fill(); });
  phone.add(mesh(new THREE.PlaneGeometry(.138, .285), new THREE.MeshBasicMaterial({ map: scrTex }), 0, 0, .0085, false));
  const pl = new THREE.PointLight("#a8bfff", .3, 1.1, 1.6); pl.position.set(0, .05, .14); phone.add(pl);
  head.rotation.x = .3;
  function face(kind) {
    Object.entries(mouths).forEach(([k, m]) => m.visible = k === ({ smile: "smile", dunno: "frown", o: "o" }[kind] || "flat"));
    brows[0].rotation.z = Math.PI / 2 + (kind === "dunno" ? -.45 : kind === "smile" ? .15 : 0); brows[1].rotation.z = Math.PI / 2 + (kind === "dunno" ? .15 : kind === "smile" ? -.15 : 0);
    brows[0].position.y = kind === "dunno" ? .125 : .095; eyes.forEach(e => e.scale.y = kind === "smile" ? .5 : 1.2);
  }
  return { g, head, phone, face };
}
// «몰라» 순간: 물음표 대신 내 머리 위에 커피잔이 떠서 천천히 돌고, «? mg» 표가 붙는다
function makeQ() { const g = new THREE.Group();
  const cup = makeCup(); cup.scale.setScalar(1.3); cup.position.y = -.17; g.add(cup);
  const tagTex = canvasTex(512, 200, (c, w, h) => { c.fillStyle = "rgba(255,255,255,.96)"; c.beginPath(); c.roundRect(6, 6, w - 12, h - 12, 44); c.fill();
    c.fillStyle = "#111"; c.font = `900 118px ${FONT}`; c.textAlign = "center"; c.textBaseline = "middle"; c.fillText("? mg", w / 2, h / 2 + 6); });
  const tag = new THREE.Sprite(new THREE.SpriteMaterial({ map: tagTex, transparent: true, depthWrite: false })); tag.scale.set(.3, .117, 1); tag.position.set(.24, .16, .06); g.add(tag);
  const l = new THREE.PointLight("#ffffff", .25, 1.2, 1.6); l.position.set(0, .05, .3); g.add(l);
  g.userData = { tag, cup }; return g; }

function person(accent) {
  const st = stage(accent, { wallY: 1.4, wallZ: -1.9, glow: .1 });
  const key = new THREE.SpotLight("#ffe6cc", 8, 8, .6, .8, 1.5); key.position.set(1.2, 2.4, 2.6); key.target.position.set(0, 1.0, 0); key.castShadow = true; key.shadow.mapSize.set(1024, 1024); st.s.add(key, key.target);
  const rimA = new THREE.SpotLight(accent, 6, 6, .6, .8, 1.3); rimA.position.set(-1.4, 1.9, -.9); rimA.target.position.set(0, 1.0, 0); st.s.add(rimA, rimA.target);
  const rimB = new THREE.SpotLight("#ffffff", 2, 6, .6, .8, 1.3); rimB.position.set(1.5, 1.4, -1.0); rimB.target.position.set(0, .9, 0); st.s.add(rimB, rimB.target);
  const c = makeChar({ accent }); st.s.add(c.g); return { ...st, c };
}
const F = person(RED), M = person(BLUE);
const q = makeQ(); q.position.set(-.62, 1.22, .25); M.s.add(q);
const chatCam = new THREE.PerspectiveCamera(28, W / H, .05, 50);

const DY0 = .80 * H, DY1 = .20 * H;   // 대각선: 왼쪽 아래 → 오른쪽 위. 위왼쪽 = 친구, 아래오른쪽 = 나
function bubble(g, text, x, y, { bg, fg, right = false, name, nameBg }) {
  g.font = `800 50px ${FONT}`; const tw = g.measureText(text).width, bw = tw + 72, bh = 98, bx = right ? x - bw : x;
  g.save(); g.shadowColor = "rgba(0,0,0,.6)"; g.shadowBlur = 30; g.shadowOffsetY = 10; g.fillStyle = bg; g.beginPath(); g.roundRect(bx, y, bw, bh, 44); g.fill();
  g.beginPath(); if (right) { g.moveTo(bx + bw - 44, y + bh - 8); g.lineTo(bx + bw + 10, y + bh + 20); g.lineTo(bx + bw - 76, y + bh - 8); } else { g.moveTo(bx + 44, y + bh - 8); g.lineTo(bx - 10, y + bh + 20); g.lineTo(bx + 76, y + bh - 8); } g.fill(); g.restore();
  g.fillStyle = fg; g.textBaseline = "middle"; g.textAlign = "left"; g.fillText(text, bx + 36, y + bh / 2 + 2);
  if (name) { g.font = `900 32px ${FONT}`; const nw = g.measureText(name).width + 34, nx = right ? bx + bw - nw : bx; g.fillStyle = nameBg; g.beginPath(); g.roundRect(nx, y - 54, nw, 44, 22); g.fill();
    g.fillStyle = "#fff"; g.textAlign = "center"; g.fillText(name, nx + nw / 2, y - 31); }
}
function typing(g, x, y, k) { g.save(); g.shadowColor = "rgba(0,0,0,.6)"; g.shadowBlur = 30; g.fillStyle = "#23252e"; g.beginPath(); g.roundRect(x, y, 200, 98, 44); g.fill(); g.restore();
  for (let i = 0; i < 3; i++) { const b = Math.max(0, Math.sin(k * 7 - i * .9)); g.fillStyle = `rgba(255,255,255,${.4 + .6 * b})`; g.beginPath(); g.arc(x + 58 + i * 42, y + 49 - 9 * b, 13, 0, 7); g.fill(); }
  g.font = `900 32px ${FONT}`; g.fillStyle = RED; g.beginPath(); g.roundRect(x, y - 54, 90, 44, 22); g.fill(); g.fillStyle = "#fff"; g.textAlign = "center"; g.textBaseline = "middle"; g.fillText("친구", x + 45, y - 31); }

const STEPS = {
  typing: { f: null, m: null, ff: "ask", mf: "o", typing: true },
  ask:    { f: "카페인 몇 mg인지 알아?", m: null, ff: "ask", mf: "o" },
  dunno:  { f: "카페인 몇 mg인지 알아?", m: "몰라…", ff: "ask", mf: "dunno", q: true },
  guess:  { f: "다 감으로 마시는 거야", m: "몰라…", ff: "smile", mf: "dunno" },
  better: { f: "더 확실한 방법 있어", m: null, ff: "smile", mf: "o" },
};
function renderChat(st, k) {
  const S = STEPS[st] || STEPS.ask;
  F.c.face(S.ff); M.c.face(S.mf);
  F.c.g.rotation.y = .3 + .015 * Math.sin(k * 2); M.c.g.rotation.y = -.3 - .015 * Math.sin(k * 2 + 1);
  M.c.phone.position.x = st === "typing" ? .006 * Math.sin(k * 70) * (k % .6 < .3 ? 1 : 0) : 0;
  q.visible = !!S.q; if (S.q) { const s = back(clamp((k - .12) / .35)); q.scale.setScalar(Math.max(.001, s)); q.userData.cup.rotation.y = k * 1.2; q.position.y = 1.22 + .02 * Math.sin(k * 3); }
  
  // 친구(위왼쪽에 보이게: 카메라를 오른쪽 아래로) → 나(아래오른쪽)
  chatCam.position.set(.72, 1.02, 4.6); chatCam.lookAt(.72, 1.02, 0); shoot(F.s, chatCam); t2.clearRect(0, 0, W, H); t2.drawImage(gl, 0, 0);
  o2.clearRect(0, 0, W, H);
  o2.save(); o2.beginPath(); o2.moveTo(0, 0); o2.lineTo(W, 0); o2.lineTo(W, DY1); o2.lineTo(0, DY0); o2.closePath(); o2.clip(); o2.drawImage(tmp, 0, 0); o2.restore();
  chatCam.position.set(-.78, 1.45, 4.6); chatCam.lookAt(-.78, 1.45, 0); shoot(M.s, chatCam);
  o2.save(); o2.beginPath(); o2.moveTo(0, DY0); o2.lineTo(W, DY1); o2.lineTo(W, H); o2.lineTo(0, H); o2.closePath(); o2.clip(); o2.drawImage(gl, 0, 0); o2.restore();
  // 빛나는 대각선(레드 → 블루 그러데이션)
  const gr = o2.createLinearGradient(0, DY0, W, DY1); gr.addColorStop(0, "#ffffff"); gr.addColorStop(1, "#ffffff");
  o2.save(); o2.strokeStyle = gr; o2.lineWidth = 6; o2.shadowColor = "rgba(0,0,0,.6)"; o2.shadowBlur = 12; o2.beginPath(); o2.moveTo(-10, DY0 + 4); o2.lineTo(W + 10, DY1 - 4); o2.stroke(); o2.restore();
  const pop = (a, fn) => { const s = back(clamp(a / .28)); o2.save(); o2.globalAlpha = clamp(a / .12); o2.translate(0, (1 - s) * 30); fn(); o2.restore(); };
  if (S.typing) typing(o2, 70, 250, k);
  if (S.f) pop(st === "ask" || st === "guess" || st === "better" ? k : 9, () => bubble(o2, S.f, 70, 250, { bg: "#ffffff", fg: "#111", name: "친구", nameBg: RED }));
  if (S.m) pop(st === "dunno" ? k : 9, () => bubble(o2, S.m, W - 330, H - 250, { bg: BLUE, fg: "#fff", right: true, name: "나", nameBg: "#1b2a66" }));
  return out;
}

function renderCups(o) {
  const { k = 9, from = 4, to = 4, gap = .32, at = .1 } = o;
  let allIn = 1;
  cupObjs.forEach((c, i) => {
    let s = 0;
    if (i < from) s = 1; else if (i < to) { const kk = (k - at - (i - from) * gap) / .3; s = back(kk); if (kk < 1) allIn = 0; }
    c.visible = s > .001; c.scale.setScalar(Math.max(.001, s)); c.position.y = .775 + (1 - clamp(s)) * .14;
  });
  steams.forEach((sp, i) => { sp.visible = cupObjs[i].visible; sp.material.opacity = cupObjs[i].visible ? .5 * (.6 + .4 * Math.sin(k * 2 + i)) : 0; sp.position.y = .78 + .38 + .02 * Math.sin(k * 1.5 + i); });
  
  cupCam.position.set(.05 * Math.sin(k * .4), 1.42, 1.95 - .05 * clamp(k / 3)); cupCam.lookAt(0, .9, .05);
  shoot(cups, cupCam); o2.clearRect(0, 0, W, H); o2.drawImage(gl, 0, 0); return out;
}

return { W, H, render(kind, o = {}) { return kind === "chat" ? renderChat(o.step, o.k ?? 9) : renderCups(o); } };
}
