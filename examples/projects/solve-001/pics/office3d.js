// 해결 노트 No.001 — 3D 사무실(three.js, 코드로만 그림 · 과금 없음). format-whatif-3d 스킬 규칙을 따른다.
// 쓰는 법: const s = await (await import('./pics/office3d.js')).create();  s.render(장면번호, 장면 안 시각, 장면 길이) → 캔버스(1080×1260)
// 장면 1 서류 더미 · 2 «이거 좀» · 3 «오늘까지» · 4 야근 · 5 «언제까지» · 6 메일 · 7 체크
export async function create() {
const THREE = await import("https://cdnjs.cloudflare.com/ajax/libs/three.js/0.170.0/three.module.min.js");

const W = 1080, H = 1260;
const FONT = '"Malgun Gothic","Noto Sans KR",sans-serif';
const C = { hero: "#2b59c3", heroPants: "#2b2f38", boss: "#4a4f5a", tie: "#d6453d", skin: "#f3d3b8", hair: "#2a2320",
  wall: "#efe6d8", floor: "#c9a27a", desk: "#e9dcc8", red: "#e5484d", green: "#1f8f55", paper: "#fbfaf6" };

const glCanvas = document.createElement("canvas"); glCanvas.width = W; glCanvas.height = H;
const renderer = new THREE.WebGLRenderer({ canvas: glCanvas, antialias: true, preserveDrawingBuffer: true });
renderer.setPixelRatio(1); renderer.setSize(W, H, false);
renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.0;
const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(36, W / H, 0.05, 100);

// ---------- 빛: 창문 쪽에서 들어오는 낮고 따뜻한 해 ----------
const hemi = new THREE.HemisphereLight("#f4eee6", "#8a7563", 1.1); scene.add(hemi);
const sun = new THREE.DirectionalLight("#ffd9ad", 2.4);
sun.position.set(-4, 4.2, 2.5); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048);
Object.assign(sun.shadow.camera, { left: -4, right: 4, top: 4, bottom: -4, near: .5, far: 20 }); sun.shadow.bias = -.0004; sun.shadow.normalBias = .02;
scene.add(sun);
const lamp = new THREE.PointLight("#ffbf73", 0, 3, 1.8); lamp.position.set(.72, 1.22, -.2); lamp.castShadow = true; scene.add(lamp);
const glow = new THREE.PointLight("#7fb0ff", 0, 2.5, 2); glow.position.set(0, 1.05, .2); scene.add(glow);

// ---------- 캔버스 무늬 · 글자 ----------
function canvasTex(w, h, draw) { const cv = document.createElement("canvas"); cv.width = w; cv.height = h; const g = cv.getContext("2d"); draw(g, w, h);
  const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t; }
function noise(g, w, h, n, a) { for (let i = 0; i < n; i++) { g.fillStyle = `rgba(0,0,0,${Math.random() * a})`; g.fillRect(Math.random() * w, Math.random() * h, 2, 2); } }
const floorTex = canvasTex(1024, 1024, (g, w, h) => { g.fillStyle = C.floor; g.fillRect(0, 0, w, h);
  for (let y = 0; y < h; y += 64) { g.fillStyle = `rgba(90,55,25,${.05 + Math.random() * .05})`; g.fillRect(0, y, w, 64); g.fillStyle = "rgba(60,35,15,.18)"; g.fillRect(0, y, w, 2);
    for (let x = (y / 64 % 2) * 180; x < w; x += 360) g.fillRect(x, y, 2, 64); } noise(g, w, h, 6000, .05); });
floorTex.wrapS = floorTex.wrapT = THREE.RepeatWrapping; floorTex.repeat.set(3, 3);
const wallTex = canvasTex(512, 512, (g, w, h) => { g.fillStyle = C.wall; g.fillRect(0, 0, w, h); noise(g, w, h, 5000, .035); });
const mat = (color, o = {}) => new THREE.MeshStandardMaterial(Object.assign({ color, roughness: .75 }, o));
function mesh(geo, m, x = 0, y = 0, z = 0, cast = true) { const o = new THREE.Mesh(geo, m); o.position.set(x, y, z); o.castShadow = cast; o.receiveShadow = true; return o; }
function rounded(text, { w = 900, h = 300, bg = "#fff", fg = "#111", size = 120, weight = 900, radius = 60, border = null, tail = null } = {}) {
  return canvasTex(w, h + (tail ? 70 : 0), (g) => {
    g.fillStyle = bg; g.beginPath(); g.roundRect(8, 8, w - 16, h - 16, radius); g.fill();
    if (tail) { g.beginPath(); g.moveTo(tail - 40, h - 12); g.lineTo(tail + 30, h - 12); g.lineTo(tail - 30, h + 60); g.closePath(); g.fill(); }
    if (border) { g.lineWidth = 10; g.strokeStyle = border; g.beginPath(); g.roundRect(8, 8, w - 16, h - 16, radius); g.stroke(); }
    g.fillStyle = fg; g.font = `${weight} ${size}px ${FONT}`; g.textAlign = "center"; g.textBaseline = "middle";
    const lines = String(text).split("\n"); lines.forEach((l, i) => g.fillText(l, w / 2, h / 2 + (i - (lines.length - 1) / 2) * size * 1.15 + 4)); });
}

// ---------- 방 ----------
const room = new THREE.Group(); scene.add(room);
const floor = mesh(new THREE.PlaneGeometry(14, 14), mat("#fff", { map: floorTex, roughness: .85 }), 0, 0, 0, false); floor.rotation.x = -Math.PI / 2; room.add(floor);
const wall = mesh(new THREE.PlaneGeometry(14, 6), mat("#fff", { map: wallTex }), 0, 3, -1.6, false); room.add(wall);
const base = mesh(new THREE.BoxGeometry(14, .12, .04), mat("#d8cbb6"), 0, .06, -1.58, false); room.add(base);
// 창문(낮 / 밤 하늘을 바꿔 끼움)
const skyDay = canvasTex(512, 384, (g, w, h) => { const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, "#9cc7ef"); gr.addColorStop(1, "#e7f1fa"); g.fillStyle = gr; g.fillRect(0, 0, w, h);
  g.fillStyle = "rgba(255,255,255,.85)"; [[120, 110, 60], [180, 100, 45], [380, 160, 50]].forEach(([x, y, r]) => { g.beginPath(); g.arc(x, y, r, 0, 7); g.arc(x + r, y + 10, r * .8, 0, 7); g.fill(); });
  g.fillStyle = "#b9c6d3"; for (let x = 0; x < w; x += 46) { const bh = 60 + (x * 37 % 90); g.fillRect(x, h - bh, 40, bh); } });
const skyNight = canvasTex(512, 384, (g, w, h) => { const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, "#0d1530"); gr.addColorStop(1, "#253255"); g.fillStyle = gr; g.fillRect(0, 0, w, h);
  g.fillStyle = "#fff8d8"; g.beginPath(); g.arc(400, 80, 28, 0, 7); g.fill(); g.fillStyle = "#0d1530"; g.beginPath(); g.arc(388, 72, 26, 0, 7); g.fill();
  for (let x = 0; x < w; x += 46) { const bh = 70 + (x * 37 % 110); g.fillStyle = "#141c33"; g.fillRect(x, h - bh, 40, bh);
    for (let wy = h - bh + 10; wy < h - 8; wy += 16) for (let wx = x + 6; wx < x + 36; wx += 12) if ((wx * 7 + wy * 3) % 5 < 2) { g.fillStyle = "#ffd77a"; g.fillRect(wx, wy, 6, 8); } } });
const glassMat = new THREE.MeshBasicMaterial({ map: skyDay });
const win = new THREE.Group(); win.position.set(-1.25, 1.85, -1.58); room.add(win);
win.add(mesh(new THREE.PlaneGeometry(1.5, 1.1), glassMat, 0, 0, .005, false));
const frameM = mat("#ffffff", { roughness: .5 });
[[0, .58, 1.62, .07], [0, -.58, 1.62, .07], [-.78, 0, .07, 1.2], [.78, 0, .07, 1.2], [0, 0, .04, 1.1], [0, 0, 1.5, .04]].forEach(([x, y, w, h]) => win.add(mesh(new THREE.BoxGeometry(w, h, .06), frameM, x, y, .02)));
// 벽시계(밤 장면에서 바늘이 늦은 시각)
const clockTex = (late) => canvasTex(256, 256, (g) => { g.fillStyle = "#fff"; g.beginPath(); g.arc(128, 128, 120, 0, 7); g.fill(); g.lineWidth = 12; g.strokeStyle = "#3a3f48"; g.stroke();
  g.fillStyle = "#3a3f48"; for (let i = 0; i < 12; i++) { const a = i / 12 * Math.PI * 2; g.fillRect(128 + Math.sin(a) * 96 - 4, 128 - Math.cos(a) * 96 - 4, 8, 8); }
  const hand = (a, l, wd) => { g.lineWidth = wd; g.lineCap = "round"; g.beginPath(); g.moveTo(128, 128); g.lineTo(128 + Math.sin(a) * l, 128 - Math.cos(a) * l); g.stroke(); };
  });
const clock = mesh(new THREE.CylinderGeometry(.26, .26, .05, 40), [mat("#3a3f48"), new THREE.MeshStandardMaterial({ map: clockTex(false) }), mat("#3a3f48")], .95, 2.35, -1.56, false);
clock.rotation.x = Math.PI / 2; room.add(clock);
const handM = mat("#3a3f48"), hourHand = new THREE.Group(), minHand = new THREE.Group();
hourHand.add(mesh(new THREE.BoxGeometry(.03, .12, .01), handM, 0, .05, 0, false)); minHand.add(mesh(new THREE.BoxGeometry(.02, .18, .01), handM, 0, .08, 0, false));
hourHand.position.set(.95, 2.35, -1.53); minHand.position.set(.95, 2.35, -1.525); room.add(hourHand, minHand);
function setClock(h, m) { minHand.rotation.z = -m / 60 * Math.PI * 2; hourHand.rotation.z = -((h % 12) + m / 60) / 12 * Math.PI * 2; }
// 화분
const plant = new THREE.Group(); plant.position.set(1.7, 0, -1.1); room.add(plant);
plant.add(mesh(new THREE.CylinderGeometry(.18, .14, .36, 24), mat("#d9825b"), 0, .18, 0));
[[0, .62, 0, .24], [-.13, .52, .05, .17], [.14, .55, -.03, .18], [.02, .8, .02, .15]].forEach(([x, y, z, r]) => plant.add(mesh(new THREE.IcosahedronGeometry(r, 1), mat("#5f9e5a", { flatShading: true }), x, y, z)));

// ---------- 책상 · 의자 · 모니터 ----------
const desk = new THREE.Group(); scene.add(desk);
desk.add(mesh(new THREE.BoxGeometry(1.7, .06, .85), mat(C.desk, { roughness: .6 }), 0, .75, 0));
[[-.8, -.38], [.8, -.38], [-.8, .38], [.8, .38]].forEach(([x, z]) => desk.add(mesh(new THREE.BoxGeometry(.05, .75, .05), mat("#9aa0a8", { metalness: .4, roughness: .4 }), x, .375, z)));
desk.add(mesh(new THREE.BoxGeometry(1.6, .3, .02), mat("#ded0ba"), 0, .55, -.4));
const screenMats = {};
function screenTex(kind) {
  return canvasTex(640, 400, (g, w, h) => {
    if (kind === "mail") { g.fillStyle = "#f5f7fb"; g.fillRect(0, 0, w, h); g.fillStyle = "#2b59c3"; g.fillRect(0, 0, w, 48);
      g.fillStyle = "#fff"; g.fillRect(24, 14, 120, 20); g.fillStyle = "#c9d2e3"; for (let i = 0; i < 4; i++) g.fillRect(40, 80 + i * 44, i === 0 ? 300 : 520 - i * 70, 18);
      g.fillStyle = "#1f8f55"; g.beginPath(); g.roundRect(w - 190, h - 90, 160, 60, 30); g.fill(); g.fillStyle = "#fff"; g.font = `900 30px ${FONT}`; g.textAlign = "center"; g.fillText("✓", w - 110, h - 50); }
    else if (kind === "night") { g.fillStyle = "#1c2742"; g.fillRect(0, 0, w, h); g.fillStyle = "#5f86d8"; for (let i = 0; i < 9; i++) g.fillRect(36, 40 + i * 38, 140 + (i * 97 % 400), 14); }
    else { g.fillStyle = "#eef2f8"; g.fillRect(0, 0, w, h); g.fillStyle = "#b8c4d8"; for (let i = 0; i < 7; i++) g.fillRect(36, 40 + i * 48, 160 + (i * 83 % 360), 16);
      g.fillStyle = "#2b59c3"; g.fillRect(w - 200, 40, 160, 100); }
  });
}
["doc", "mail", "night"].forEach((k) => (screenMats[k] = new THREE.MeshBasicMaterial({ map: screenTex(k) })));
const monitor = new THREE.Group(); monitor.position.set(-.5, .78, -.15); desk.add(monitor);
monitor.add(mesh(new THREE.BoxGeometry(.78, .5, .04), mat("#2a2d33", { roughness: .4 }), 0, .42, 0));
const screen = mesh(new THREE.PlaneGeometry(.72, .44), screenMats.doc, 0, .42, .021, false); monitor.add(screen);
monitor.add(mesh(new THREE.BoxGeometry(.06, .18, .04), mat("#2a2d33"), 0, .1, -.02));
monitor.add(mesh(new THREE.BoxGeometry(.28, .02, .18), mat("#2a2d33"), 0, .01, -.02));
monitor.rotation.y = Math.PI - .6;                    // 화면이 주인공 쪽(뒤)을 봄 — 카메라에서는 왼쪽에 비스듬한 뒷면
const keyboard = mesh(new THREE.BoxGeometry(.46, .02, .15), mat("#f0f0f0"), 0, .79, -.02); desk.add(keyboard);
const mug = new THREE.Group(); mug.position.set(-.55, .78, .1); desk.add(mug);
mug.add(mesh(new THREE.CylinderGeometry(.05, .045, .11, 20), mat("#ffffff", { roughness: .4 }), 0, .055, 0));
mug.add(mesh(new THREE.TorusGeometry(.03, .01, 8, 16), mat("#ffffff"), .055, .06, 0));
const deskLamp = new THREE.Group(); deskLamp.position.set(.78, .78, -.32); desk.add(deskLamp);
deskLamp.add(mesh(new THREE.CylinderGeometry(.08, .09, .02, 20), mat("#3a3f48"), 0, .01, 0));
deskLamp.add(mesh(new THREE.CylinderGeometry(.012, .012, .42, 8), mat("#3a3f48"), 0, .22, 0));
const shade = mesh(new THREE.ConeGeometry(.1, .14, 20, 1, true), mat("#3a3f48", { side: THREE.DoubleSide }), 0, .44, .05); shade.rotation.x = .5; deskLamp.add(shade);
const bulb = mesh(new THREE.SphereGeometry(.035, 12, 8), new THREE.MeshBasicMaterial({ color: "#ffe2a8" }), 0, .41, .07, false); deskLamp.add(bulb);
const chair = new THREE.Group(); chair.position.set(0, 0, -.75); scene.add(chair);
chair.add(mesh(new THREE.BoxGeometry(.5, .08, .48), mat("#30343c"), 0, .48, 0));
chair.add(mesh(new THREE.BoxGeometry(.5, .6, .07), mat("#30343c"), 0, .85, -.24));
chair.add(mesh(new THREE.CylinderGeometry(.03, .03, .44, 8), mat("#9aa0a8", { metalness: .5 }), 0, .22, 0));

// 서류 더미(살짝씩 비뚤게 — 반복처럼 보이지 않게)
function paperStack(n, seed) {
  const g = new THREE.Group(); let y = 0, s = seed;
  const r = () => ((s = (s * 9301 + 49297) % 233280) / 233280);
  for (let i = 0; i < n; i++) { const th = .018 + r() * .012;
    const p = mesh(new THREE.BoxGeometry(.3, th, .4), mat(i % 7 === 3 ? "#f3e6b8" : C.paper, { roughness: .9 }), (r() - .5) * .03, y + th / 2, (r() - .5) * .03);
    p.rotation.y = (r() - .5) * .25; g.add(p); y += th; }
  return g;
}
const stacks = new THREE.Group(); desk.add(stacks);
[[.32, .14, 30, 1], [.54, .02, 38, 2], [-.66, .2, 28, 3], [-.36, .24, 16, 4], [.36, -.2, 22, 5]].forEach(([x, z, n, sd]) => { const st = paperStack(n, sd); st.position.set(x, .78, z); stacks.add(st); });
const neat = paperStack(6, 9); neat.position.set(.45, .78, .12); desk.add(neat);
const folder = mesh(new THREE.BoxGeometry(.24, .02, .32), mat("#e9b949"), 0, 0, 0); scene.add(folder);

// ---------- 사람(알아보게 하는 부분: 눈 · 눈썹 · 입 · 넥타이 · 안경) ----------
function person({ shirt, pants, tie = null, glasses = false, hairStyle = "short" }) {
  const g = new THREE.Group(), skin = mat(C.skin, { roughness: .7 }), dark = mat("#1e2026", { roughness: .4 });
  const torso = mesh(new THREE.CapsuleGeometry(.2, .36, 6, 16), mat(shirt), 0, 1.06, 0); torso.scale.z = .75; g.add(torso);
  if (tie) { g.add(mesh(new THREE.BoxGeometry(.06, .26, .02), mat(tie), 0, 1.14, .155)); g.add(mesh(new THREE.BoxGeometry(.08, .05, .025), mat(tie), 0, 1.3, .15)); }
  g.add(mesh(new THREE.CylinderGeometry(.06, .07, .08, 12), skin, 0, 1.36, 0));
  const head = new THREE.Group(); head.position.y = 1.55; g.add(head);
  head.add(mesh(new THREE.SphereGeometry(.17, 32, 24), skin));
  const hair = mesh(new THREE.SphereGeometry(.178, 32, 16, 0, Math.PI * 2, 0, Math.PI * .5), mat(C.hair, { roughness: .9 }), 0, .015, -.01); hair.rotation.x = -.25; head.add(hair);
  const eyeG = new THREE.SphereGeometry(.022, 12, 8);
  const e1 = mesh(eyeG, dark, -.06, .01, .155, false), e2 = mesh(eyeG, dark, .06, .01, .155, false); head.add(e1, e2);
  const browG = new THREE.BoxGeometry(.06, .012, .01);
  const b1 = mesh(browG, dark, -.06, .065, .158, false), b2 = mesh(browG, dark, .06, .065, .158, false); head.add(b1, b2);
  const mouth = mesh(new THREE.TorusGeometry(.04, .009, 8, 20, Math.PI), mat("#8a3b34"), 0, -.06, .155, false); head.add(mouth);
  if (glasses) { const gm = mat("#1e2026", { metalness: .3 }); [-.06, .06].forEach((x) => { const r = mesh(new THREE.TorusGeometry(.036, .006, 8, 24), gm, x, .01, .165, false); head.add(r); });
    head.add(mesh(new THREE.BoxGeometry(.05, .006, .006), gm, 0, .015, .168, false)); }
  const armG = new THREE.CapsuleGeometry(.055, .34, 4, 10);
  const armL = new THREE.Group(), armR = new THREE.Group(); armL.position.set(-.25, 1.25, 0); armR.position.set(.25, 1.25, 0); g.add(armL, armR);
  [armL, armR].forEach((a) => { a.add(mesh(armG, mat(shirt), 0, -.2, 0)); a.add(mesh(new THREE.SphereGeometry(.055, 12, 8), skin, 0, -.42, 0)); });
  const legG = new THREE.CapsuleGeometry(.075, .42, 4, 10);
  const legL = new THREE.Group(), legR = new THREE.Group(); legL.position.set(-.1, .78, 0); legR.position.set(.1, .78, 0); g.add(legL, legR);
  [legL, legR].forEach((l) => { l.add(mesh(legG, mat(pants), 0, -.28, 0)); l.add(mesh(new THREE.BoxGeometry(.1, .06, .2), dark, 0, -.56, .05)); });
  g.userData = { head, mouth, b1, b2, armL, armR, legL, legR, e1, e2 };
  return g;
}
function face(p, mood) {         // smile · frown · worried · neutral
  const { mouth, b1, b2 } = p.userData;
  mouth.rotation.z = mood === "smile" ? Math.PI : 0; mouth.position.y = mood === "smile" ? -.045 : -.075;
  mouth.scale.set(mood === "neutral" ? .7 : 1, mood === "neutral" ? .35 : 1, 1);
  const tilt = mood === "worried" ? .35 : mood === "frown" ? -.35 : 0;
  b1.rotation.z = tilt; b2.rotation.z = -tilt; b1.position.y = b2.position.y = mood === "worried" ? .075 : .065;
}
function sit(p) { const u = p.userData; u.legL.rotation.x = u.legR.rotation.x = -Math.PI / 2; u.legL.position.y = u.legR.position.y = .55; p.position.y = -.3; }
function stand(p) { const u = p.userData; u.legL.rotation.x = u.legR.rotation.x = 0; u.legL.position.y = u.legR.position.y = .78; p.position.y = 0; }
const hero = person({ shirt: C.hero, pants: C.heroPants }); scene.add(hero);
const boss = person({ shirt: C.boss, pants: "#33363d", tie: C.tie, glasses: true }); scene.add(boss);

// ---------- 소품: 말풍선 · 큰 글자 · 체크 · 메일 봉투 ----------
function board(tex, w, h) { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ map: tex, transparent: true, toneMapped: false })); return m; }
const bubbleThis = board(rounded("이거 좀", { w: 620, h: 280, size: 120, tail: 200 }), .82, .46);
const bubbleWhen = board(rounded("언제까지 드리면\n될까요?", { w: 900, h: 360, size: 104, tail: 300, fg: "#11316e" }), 1.15, .55);
const signTex = rounded("오늘까지", { w: 1000, h: 330, size: 210, fg: "#fff", bg: C.red, radius: 70 });
const sign = new THREE.Mesh(new THREE.BoxGeometry(1.5, .5, .09), [mat(C.red), mat(C.red), mat(C.red), mat(C.red), new THREE.MeshBasicMaterial({ map: signTex, transparent: true, toneMapped: false }), mat(C.red)]);
sign.castShadow = true;
const deadlineTag = board(rounded("마감", { w: 360, h: 170, size: 100, fg: C.red, bg: "#fff", border: C.red }), .42, .2);
const check = (() => { const pts = [new THREE.Vector3(-.42, .02, 0), new THREE.Vector3(-.12, -.28, 0), new THREE.Vector3(.48, .38, 0)];
  const path = new THREE.CurvePath(); path.add(new THREE.LineCurve3(pts[0], pts[1])); path.add(new THREE.LineCurve3(pts[1], pts[2]));
  const g = new THREE.Group(); g.add(mesh(new THREE.TubeGeometry(path, 64, .085, 20, false), mat(C.green, { roughness: .35 })));
  pts.forEach((p) => g.add(mesh(new THREE.SphereGeometry(.085, 20, 12), mat(C.green, { roughness: .35 }), p.x, p.y, p.z))); return g; })();
const envelope = (() => { const g = new THREE.Group(); g.add(mesh(new THREE.BoxGeometry(.5, .32, .03), mat("#ffffff", { roughness: .6 })));
  const flapShape = new THREE.Shape(); flapShape.moveTo(-.25, .16); flapShape.lineTo(.25, .16); flapShape.lineTo(0, -.03); flapShape.closePath();
  g.add(mesh(new THREE.ShapeGeometry(flapShape), mat("#e7ecf5", { side: THREE.DoubleSide }), 0, 0, .017));
  g.add(mesh(new THREE.CircleGeometry(.04, 20), mat(C.hero), 0, -.0, .02)); return g; })();
const trail = new THREE.Group(); for (let i = 0; i < 7; i++) trail.add(mesh(new THREE.SphereGeometry(.018 + i * .003, 8, 6), new THREE.MeshBasicMaterial({ color: "#9db4e6" }), -.9 + i * .13, -.32 + i * .045, 0, false));
scene.add(bubbleThis, bubbleWhen, sign, deadlineTag, check, envelope, trail);

// ---------- 장면 설정(움직임) ----------
// 모든 장면은 (k = 장면 안 시각 초, d = 장면 길이)만으로 그린다 — 앞 프레임에 기대지 않는다(render(t) 약속).
const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
const lerp = (a, b, k) => a + (b - a) * k;
const ease = (k) => (k < .5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2);
const eo = (k) => 1 - Math.pow(1 - k, 3);
const back = (k) => { const s = 1.9; k -= 1; return k * k * ((s + 1) * k + s) + 1; };
const seg = (k, a, b) => clamp((k - a) / (b - a));
function bounce(x) { const n = 7.5625, dd = 2.75;
  if (x < 1 / dd) return n * x * x; if (x < 2 / dd) return n * (x -= 1.5 / dd) * x + .75; if (x < 2.5 / dd) return n * (x -= 2.25 / dd) * x + .9375; return n * (x -= 2.625 / dd) * x + .984375; }
const pop = (o, k, at, base = 1) => { const p = seg(k, at, at + .32); o.visible = p > 0; const s = base * Math.max(.001, back(p)); o.scale.set(s, s, s); };

const ALL = [hero, boss, bubbleThis, bubbleWhen, sign, deadlineTag, check, envelope, trail, folder, stacks, neat, deskLamp];
const tubeMesh = check.children[0], tubeCount = tubeMesh.geometry.index.count;
function day(on) {
  glassMat.map = on ? skyDay : skyNight; glassMat.needsUpdate = true;
  hemi.intensity = on ? 1.1 : .22; sun.intensity = on ? 2.4 : 0; lamp.intensity = on ? 0 : 1.3; glow.intensity = on ? 0 : .9;
  scene.background = new THREE.Color(on ? "#efe6d8" : "#1a1f2e"); bulb.material.color.set(on ? "#cfc6b3" : "#ffe2a8");
  renderer.toneMappingExposure = on ? 1.0 : 1.1;
}
// 카메라: from → to 로 장면 내내 천천히 밀고 들어감(정지 그림처럼 보이지 않게)
function cam(from, to, at, k, d, shake = 0) {
  const p = ease(clamp(k / Math.max(d, .5)));
  camera.position.set(lerp(from[0], to[0], p) + shake * Math.sin(k * 71), lerp(from[1], to[1], p) + shake * Math.cos(k * 53), lerp(from[2], to[2], p));
  camera.lookAt(...at);
}
function arm(p, side, x, z = 0) { const a = p.userData[side === "L" ? "armL" : "armR"]; a.rotation.set(x, 0, z); }
function reset() {
  ALL.forEach((o) => { o.visible = false; o.scale.set(1, 1, 1); });
  [hero, boss].forEach((p) => { stand(p); arm(p, "L", 0, 0); arm(p, "R", 0, 0); p.rotation.set(0, 0, 0); p.userData.head.rotation.set(0, 0, 0); face(p, "neutral"); });
  screen.material = screenMats.doc; monitor.rotation.y = Math.PI - .6; monitor.position.x = -.5; sign.rotation.set(0, 0, 0);
  hero.visible = true; hero.position.set(0, 0, -.62); sit(hero); hero.position.z = -.62;
  arm(hero, "L", -1.1, .15); arm(hero, "R", -1.1, -.15); day(true); deskLamp.visible = true; setClock(3, 10);
  tubeMesh.geometry.setDrawRange(0, Infinity); check.children.forEach((c) => (c.visible = true));
}
const breathe = (p, k) => { p.userData.head.position.y = 1.55 + Math.sin(k * 2.2) * .006; };

const SCENES = {
  1(k, d) { // 서류 산더미 사이의 주인공(지금은 인트로 타이틀 카드가 대신함 — 예비 장면)
    stacks.visible = true; face(hero, "worried"); hero.userData.head.rotation.y = Math.sin(k * 1.6) * .25; breathe(hero, k);
    cam([.45, 1.75, 4.1], [.2, 1.65, 3.5], [0, 1.2, -.3], k, d);
  },
  2(k, d) { // 사건: 팀장이 서류철을 건네고 «이거 좀», 주인공은 웃으며 받음 → 고개 끄덕
    neat.visible = true; boss.visible = true; boss.position.set(.82, 0, -.05); boss.rotation.y = -.9; face(boss, "smile");
    const give = eo(seg(k, .15, .75));
    arm(boss, "L", lerp(-.2, -1.35, eo(seg(k, 0, .3))), -.2);
    folder.visible = true; folder.position.set(lerp(.55, .2, give), lerp(1.12, 1.0, give), lerp(.18, .02, give)); folder.rotation.set(.2, lerp(.5, .1, give), .1);
    face(hero, "smile"); arm(hero, "R", lerp(-1.1, -1.6, give), lerp(-.15, -.35, give));
    hero.userData.head.rotation.set(Math.max(0, Math.sin((k - .8) * 9)) * .16 * (k > .8 ? 1 : 0), .35, 0); breathe(boss, k);
    bubbleThis.position.set(.62, 2.1, -.05); pop(bubbleThis, k, .1);
    cam([.05, 1.75, 4.2], [.12, 1.7, 3.7], [.2, 1.35, -.2], k, d); bubbleThis.lookAt(camera.position);
  },
  3(k, d) { // 위기: «오늘까지» 판이 위에서 떨어져 «쿵», 화면 흔들림, 팀장이 가리킴
    neat.visible = true; boss.visible = true; boss.position.set(.85, 0, -.1); boss.rotation.y = -.7; face(boss, "frown");
    arm(boss, "L", -1.5 + Math.sin(k * 7) * .08, .35); face(hero, "worried");
    hero.userData.head.rotation.y = .3 + Math.sin(k * 14) * .08 * Math.exp(-k * 2);
    sign.visible = true; const drop = bounce(clamp(k / .42)); sign.position.set(-.05, lerp(3.6, 2.05, drop), .25); sign.rotation.set(.05, .12, -.05 * drop);
    deadlineTag.position.set(-.55, 2.42, .3); pop(deadlineTag, k, .45);
    const shake = .035 * Math.exp(-Math.max(0, k - .3) * 7) * (k > .3 ? 1 : 0);
    cam([0, 1.7, 4.2], [0, 1.66, 3.85], [.05, 1.5, -.1], k, d, shake);
    deadlineTag.lookAt(camera.position); deadlineTag.rotation.z += .08;
  },
  4(k, d) { // 위기: 밤, 혼자 남아 야근 — 시계 분침이 빠르게 돌고 고개가 점점 숙여짐
    day(false); stacks.visible = true; face(hero, "frown");
    hero.userData.head.rotation.x = lerp(.05, .38, ease(clamp(k / d))); breathe(hero, k);
    monitor.rotation.y = Math.PI * .82; screen.material = screenMats.night;
    glow.intensity = .8 + .12 * Math.sin(k * 23) * Math.sin(k * 7);
    setClock(10, 30 + k / Math.max(d, .5) * 75);
    cam([-.75, 1.62, 3.9], [-.3, 1.55, 3.35], [0, 1.2, -.35], k, d);
  },
  5(k, d) { // 해결 1: 손을 들고 «언제까지 드리면 될까요?», 팀장은 끄덕
    neat.visible = true; boss.visible = true; boss.position.set(.85, 0, -.05); boss.rotation.y = -.85; face(boss, k > .9 ? "smile" : "neutral");
    arm(boss, "L", -.3, .2); boss.userData.head.rotation.x = k > .9 ? Math.max(0, Math.sin((k - .9) * 9)) * .15 : 0;
    face(hero, "smile"); arm(hero, "L", lerp(-1.1, -2.6, back(seg(k, 0, .35))), .2); hero.userData.head.rotation.y = .4;
    bubbleWhen.position.set(-.3, 2.12, -.25); pop(bubbleWhen, k, .25);
    cam([-.2, 1.75, 4.15], [-.05, 1.72, 3.7], [.1, 1.4, -.25], k, d); bubbleWhen.lookAt(camera.position);
  },
  6(k, d) { // 해결 2: 메일 한 줄 → 봉투가 화면에서 날아오름(꼬리 점들이 따라감)
    neat.visible = true; face(hero, "smile"); monitor.rotation.y = .45; monitor.position.x = -.4; screen.material = screenMats.mail;
    arm(hero, "L", -1.1 + Math.sin(k * 30) * .05 * (k < .3 ? 1 : 0), .15); arm(hero, "R", -1.1 + Math.cos(k * 30) * .05 * (k < .3 ? 1 : 0), -.15);
    const P = (p) => new THREE.Vector3(lerp(-.25, .75, p), 1.3 + Math.sin(p * Math.PI) * .55 + p * .35, lerp(.05, .35, p));
    const f = eo(seg(k, .2, 1.0)); envelope.visible = k > .2; envelope.position.copy(P(f)); envelope.rotation.set(.15, -.4 + f * .4, .25 - f * .5);
    trail.visible = k > .25; trail.position.set(0, 0, 0); trail.rotation.set(0, 0, 0);
    trail.children.forEach((c, i) => { const q = Math.max(0, f - (7 - i) * .045); c.position.copy(P(q)); c.visible = q > 0 && f < .999 + i; });
    cam([.4, 1.68, 3.6], [.3, 1.66, 3.2], [-.05, 1.35, -.2], k, d);
  },
  7(k, d) { // 한 줄: 초록 체크가 그어지고, 주인공 만세(팔을 흔듦)
    neat.visible = true; face(hero, "smile");
    const w = Math.sin(k * 9) * .18; arm(hero, "L", 0, -2.45 - w); arm(hero, "R", 0, 2.45 + w);
    check.visible = true; check.position.set(.05, 2.2, -.2); check.rotation.set(0, -.1, 0);
    const g = eo(seg(k, .05, .45)); tubeMesh.geometry.setDrawRange(0, Math.floor(tubeCount * g / 3) * 3);
    check.children[1].visible = g > 0; check.children[2].visible = g > .35; check.children[3].visible = g > .98;
    const s = 1 + .08 * Math.sin(seg(k, .45, .75) * Math.PI); check.scale.set(s, s, s);
    cam([.2, 1.72, 4.2], [.1, 1.68, 3.75], [0, 1.5, -.2], k, d); check.lookAt(camera.position);
  },
};
function render(n, k = 1, d = 2) { reset(); (SCENES[n] || SCENES[1])(k, d); renderer.render(scene, camera); return glCanvas; }
return { canvas: glCanvas, render, width: W, height: H };
}
