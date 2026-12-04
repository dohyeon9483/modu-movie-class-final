// ---------- I 카페인을 많이 마셔 두근거리는 사람 ----------
{
  const g = new THREE.Group(), man = new THREE.Group();
  const M = (c, r = .6) => new THREE.MeshStandardMaterial({ color: c, roughness: r, envMapIntensity: .5 });
  const skin = M("#e2b48a"), shirt = M("#3d5fa8", .75), hairM = M("#2a201c", .85);
  const torso = new THREE.Mesh(new THREE.CapsuleGeometry(0.6, 0.85, 8, 28), shirt); torso.position.y = 0.05; torso.scale.z = .72; man.add(torso);
  const neck = new THREE.Mesh(new THREE.CylinderGeometry(.15, .17, .26, 18), skin); neck.position.y = .86; man.add(neck);
  const head = new THREE.Mesh(new THREE.SphereGeometry(.52, 48, 36), skin); head.position.y = 1.36; head.scale.set(1, 1.06, .96); man.add(head);
  const hair = new THREE.Mesh(new THREE.SphereGeometry(.55, 48, 24, 0, Math.PI * 2, 0, Math.PI * .45), hairM); hair.position.set(0, 1.42, -.02); hair.rotation.x = -.3; man.add(hair);
  for (const s of [-1, 1]) { const ear = new THREE.Mesh(new THREE.SphereGeometry(.1, 16, 12), skin); ear.position.set(s * .51, 1.34, 0); ear.scale.set(.6, 1, .8); man.add(ear); }
  // 얼굴(불안한 표정) — 투명 판에 그린 그림
  const fc = mk(256, 256), f = fc.getContext("2d");
  f.lineCap = "round"; f.strokeStyle = "#2a1e1a"; f.lineWidth = 9;
  f.beginPath(); f.moveTo(62, 84); f.lineTo(108, 98); f.stroke(); f.beginPath(); f.moveTo(194, 84); f.lineTo(148, 98); f.stroke();
  for (const x of [86, 170]) { f.fillStyle = "#ffffff"; f.beginPath(); f.ellipse(x, 128, 22, 25, 0, 0, 6.283); f.fill(); f.strokeStyle = "#2a1e1a"; f.lineWidth = 4; f.stroke(); f.fillStyle = "#1a1210"; f.beginPath(); f.arc(x, 132, 9, 0, 6.283); f.fill(); f.fillStyle = "#fff"; f.beginPath(); f.arc(x - 3, 128, 3, 0, 6.283); f.fill(); }
  f.strokeStyle = "#7a2630"; f.lineWidth = 6; f.beginPath(); for (let x = 96; x <= 160; x += 2) f.lineTo(x, 196 + Math.sin(x * .35) * 5); f.stroke();
  f.fillStyle = "rgba(255,120,140,.45)"; f.beginPath(); f.ellipse(52, 168, 20, 10, 0, 0, 6.283); f.fill(); f.beginPath(); f.ellipse(204, 168, 20, 10, 0, 0, 6.283); f.fill();
  const ftx = new THREE.CanvasTexture(fc); ftx.colorSpace = THREE.SRGBColorSpace;
  const face = new THREE.Mesh(new THREE.PlaneGeometry(.78, .78), new THREE.MeshBasicMaterial({ map: ftx, transparent: true, depthWrite: false })); face.position.set(0, 1.33, .505); man.add(face);
  // 팔 · 손 · 손에 든 커피잔
  for (const s of [-1, 1]) {
    const arm = new THREE.Mesh(new THREE.CapsuleGeometry(.14, .62, 6, 16), shirt); arm.position.set(s * .7, .12, .18); arm.rotation.set(-.7, 0, s * .28); man.add(arm);
    const hand = new THREE.Mesh(new THREE.SphereGeometry(.13, 20, 14), skin); hand.position.set(s * .62, -.2, .55); man.add(hand);
  }
  const cer = M("#d8d2c6", .45), cof = M("#2a1608", .2);
  const mkCup = (sc) => { const c = new THREE.Group(); c.add(new THREE.Mesh(new THREE.CylinderGeometry(.2, .16, .36, 28), cer)); const top = new THREE.Mesh(new THREE.CircleGeometry(.185, 28), cof); top.rotation.x = -Math.PI / 2; top.position.y = .17; c.add(top); const h = new THREE.Mesh(new THREE.TorusGeometry(.08, .025, 10, 20), cer); h.position.x = .22; c.add(h); c.scale.setScalar(sc); return c; };
  const held = mkCup(1); held.position.set(.62, -.08, .62); man.add(held);
  // 가슴에서 뛰는 심장 + 빛
  const hm = new THREE.MeshStandardMaterial({ color: "#e83a4c", emissive: "#ff2a3a", emissiveIntensity: .4, roughness: .35 }), heart = new THREE.Group();
  [-1, 1].forEach((s) => { const b = new THREE.Mesh(new THREE.SphereGeometry(.12, 24, 16), hm); b.position.set(s * .08, .05, 0); heart.add(b); });
  const tip = new THREE.Mesh(new THREE.ConeGeometry(.19, .28, 24), hm); tip.rotation.z = Math.PI; tip.position.y = -.12; heart.add(tip);
  heart.position.set(-.2, .38, .5); man.add(heart);
  const glow = new THREE.Sprite(new THREE.SpriteMaterial({ map: dotTex, color: "#ff3a4a", transparent: true, depthWrite: false, blending: THREE.AdditiveBlending })); glow.position.set(-.2, .38, .56); man.add(glow);
  const rings = [0, 1].map(() => { const r = new THREE.Mesh(new THREE.RingGeometry(.3, .33, 48), new THREE.MeshBasicMaterial({ color: "#ff5a6a", transparent: true, depthWrite: false, side: THREE.DoubleSide })); r.position.set(-.2, .38, .58); man.add(r); return r; });
  // 땀방울
  const sweat = [0, 1, 2].map((i) => { const d = new THREE.Mesh(new THREE.SphereGeometry(.045, 12, 10), new THREE.MeshStandardMaterial({ color: "#9fe0ff", emissive: "#4ab0ff", emissiveIntensity: .5, roughness: .1 })); d.scale.set(1, 1.4, 1); man.add(d); return d; });
  // 책상 · 빈 커피잔들
  const desk = new THREE.Mesh(new THREE.BoxGeometry(3.6, .12, 1.4), M("#6e4a2e", .7)); desk.position.set(0, -.72, .9); g.add(desk);
  const deskTop = new THREE.Mesh(new THREE.BoxGeometry(3.6, .02, 1.4), M("#9a6a42", .55)); deskTop.position.set(0, -.65, .9); g.add(deskTop);
  [[-1.3, .7, 0], [-.9, 1.2, 1], [1.25, .75, 2], [1.0, 1.25, 3]].forEach(([x, z, i]) => { const c = mkCup(.9); c.position.set(x, -.48, z); c.rotation.y = i; g.add(c); });
  g.add(man, grid(), stars(300, 18, 21)); g.visible = false; scene.add(g); SC3.palp = g;
  U.palp = { man, heart, hm, glow, rings, sweat };
}
function animPalp(l, T) {
  const P = U.palp, beat = Math.max(0, Math.sin(((l - 0.15) / 0.55) * Math.PI * 2 + Math.PI / 2)) ** 6;
  P.heart.scale.setScalar(1 + beat * .45); P.hm.emissiveIntensity = .4 + beat * 1.6;
  P.glow.scale.setScalar(.6 + beat * 1.2); P.glow.material.opacity = .5 + beat * .5;
  P.rings.forEach((r, i) => { const ph = ((l / 0.55) + i * .5) % 1; r.scale.setScalar(1 + ph * 2.2); r.material.opacity = (1 - ph) * .7; });
  P.man.position.x = Math.sin(T * 65) * .012 * (0.3 + beat); P.man.rotation.z = Math.sin(T * 47) * .006 * (0.3 + beat);
  P.sweat.forEach((d, i) => { const ph = (T * .5 + i / 3) % 1, s = i === 1 ? -1 : 1; d.position.set(s * (.42 + i * .03), 1.55 - ph * .45, .3); d.visible = ph < .9; });
}
