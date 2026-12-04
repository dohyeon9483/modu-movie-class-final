// ---------- F 유리 캔 속 카페인 ----------
{
  const g = new THREE.Group();
  const can = glassy(new THREE.CylinderGeometry(0.8, 0.8, 2.7, 40, 6, true), .2); can.position.y = 0.1; g.add(can);
  const metal = new THREE.MeshStandardMaterial({ color: "#c9ced8", metalness: 1, roughness: .22 });
  const lid = new THREE.Mesh(new THREE.CylinderGeometry(0.7, 0.8, 0.16, 48), metal); lid.position.y = 1.5; g.add(lid);
  const bot = new THREE.Mesh(new THREE.CylinderGeometry(0.8, 0.72, 0.12, 48), metal); bot.position.y = -1.3; g.add(bot);
  const liquid = new THREE.Mesh(new THREE.CylinderGeometry(0.74, 0.74, 2.0, 40), new THREE.MeshStandardMaterial({ color: "#2a1608", transparent: true, opacity: .35, roughness: .2, emissive: "#3a1a06", emissiveIntensity: .3 })); liquid.position.y = -0.25; g.add(liquid);
  const beans = [], r = rng(8), bm = new THREE.MeshStandardMaterial({ color: "#d8964f", emissive: "#b8601a", emissiveIntensity: .5, roughness: .4 });
  for (let i = 0; i < 26; i++) { const b = new THREE.Mesh(new THREE.IcosahedronGeometry(0.075, 1), bm); b.userData = [r() * 6.28, -1.1 + r() * 2.0, 0.15 + r() * 0.5, r()]; beans.push(b); g.add(b); }
  U.beans = beans;
  g.add(grid(), stars(300, 18, 12)); g.visible = false; scene.add(g); SC3.glasscan = g;
}
// ---------- G 투명 몸통 · 소화관 · 혈관 · 심장 · 뇌의 관문 ----------
{
  const g = new THREE.Group();
  const head = glassy(new THREE.IcosahedronGeometry(0.66, 2), .18); head.position.y = 2.5; head.scale.set(1, 1.12, 1); g.add(head);
  const body = glassy(new THREE.CapsuleGeometry(0.95, 1.9, 4, 14), .14); body.position.y = 0.45; body.scale.z = 0.7; g.add(body);
  const brain = new THREE.Mesh(lumpy(0.42, 0.05, 2), new THREE.MeshStandardMaterial({ color: "#d9809f", emissive: "#6a1e40", emissiveIntensity: .25, roughness: .55 })); brain.position.y = 2.62; brain.scale.set(1.05, .8, 1.1); g.add(brain);
  const gut = new THREE.MeshStandardMaterial({ color: "#e89a9a", emissive: "#5a2020", emissiveIntensity: .3, roughness: .5 });
  g.add(new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3([new THREE.Vector3(0, 2.1, 0.35), new THREE.Vector3(0, 1.6, 0.1), new THREE.Vector3(0.05, 1.0, 0.1), new THREE.Vector3(0.15, 0.75, 0.15)]), 30, 0.07, 10), gut));
  const sto = new THREE.Mesh(new THREE.SphereGeometry(0.4, 32, 20), gut); sto.scale.set(1.2, 0.8, 0.8); sto.position.set(0.25, 0.55, 0.15); g.add(sto);
  const pts = []; for (let i = 0; i < 9; i++) pts.push(new THREE.Vector3(Math.sin(i * 1.6) * 0.45, 0.15 - i * 0.09, 0.15));
  g.add(new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 60, 0.09, 10), gut));
  const vp = [new THREE.Vector3(0.45, -0.35, 0.2), new THREE.Vector3(0.62, 0.4, 0.2), new THREE.Vector3(0.5, 1.4, 0.1), new THREE.Vector3(0.25, 1.95, 0.05), new THREE.Vector3(0.12, 2.5, 0.1)];
  g.add(new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(vp), 60, 0.06, 10), new THREE.MeshStandardMaterial({ color: "#e0414f", emissive: "#c0182a", emissiveIntensity: .55, roughness: .4 })));
  const heart = new THREE.Mesh(new THREE.SphereGeometry(0.26, 28, 18), new THREE.MeshStandardMaterial({ color: "#ff4a5a", emissive: "#ff2a3a", emissiveIntensity: 0, roughness: .4 })); heart.position.set(-0.22, 1.15, 0.2); heart.scale.set(1, 1.15, 0.9); g.add(heart); U.heart = heart;
  const gate = new THREE.Mesh(new THREE.TorusGeometry(0.78, 0.025, 8, 80), new THREE.MeshBasicMaterial({ color: "#ffd84a", transparent: true })); gate.position.y = 2.55; gate.rotation.x = Math.PI / 2; g.add(gate); U.gate = gate;
  U.flowCurve = new THREE.CatmullRomCurve3([new THREE.Vector3(0, 2.1, 0.35), new THREE.Vector3(0, 1.6, 0.12), new THREE.Vector3(0.1, 0.9, 0.14), new THREE.Vector3(0.25, 0.55, 0.2), new THREE.Vector3(0.1, 0.05, 0.2), new THREE.Vector3(0.45, -0.3, 0.22), ...vp.slice(1).map((v) => v.clone().add(new THREE.Vector3(0, 0, 0.05))), new THREE.Vector3(0.05, 2.65, 0.1)]);
  const N = 60, fpos = new Float32Array(N * 3), fg = new THREE.BufferGeometry(); fg.setAttribute("position", new THREE.BufferAttribute(fpos, 3));
  const flow = new THREE.Points(fg, new THREE.PointsMaterial({ size: .1, map: dotTex, color: "#ffa040", transparent: true, depthWrite: false, blending: THREE.AdditiveBlending })); g.add(flow); U.flow = { fg, N, obj: flow };
  g.add(grid(), stars(400, 18, 14)); g.visible = false; scene.add(g); SC3.torso = g;
}
// ---------- H 커피잔 ----------
{
  const g = new THREE.Group(), cups = [];
  const cer = new THREE.MeshStandardMaterial({ color: "#f2efe8", roughness: .35, metalness: 0 }), cof = new THREE.MeshStandardMaterial({ color: "#3a2010", roughness: .15, emissive: "#1a0a02", emissiveIntensity: .3 });
  for (let i = 0; i < 4; i++) {
    const c = new THREE.Group();
    c.add(new THREE.Mesh(new THREE.CylinderGeometry(0.42, 0.34, 0.8, 40), cer));
    const top = new THREE.Mesh(new THREE.CircleGeometry(0.39, 40), cof); top.rotation.x = -Math.PI / 2; top.position.y = 0.36; c.add(top);
    const h = new THREE.Mesh(new THREE.TorusGeometry(0.17, 0.05, 12, 28), cer); h.position.set(0.47, 0, 0); c.add(h);
    const sau = new THREE.Mesh(new THREE.CylinderGeometry(0.62, 0.55, 0.06, 40), cer); sau.position.y = -0.42; c.add(sau);
    c.add(wire(new THREE.CylinderGeometry(0.43, 0.35, 0.82, 12, 1, true), .12));
    c.position.set(-1.65 + i * 1.1, -1.0, i % 2 ? -0.3 : 0.25); cups.push(c); g.add(c);
  }
  const steam = new THREE.Points(new THREE.BufferGeometry().setAttribute("position", new THREE.BufferAttribute(new Float32Array(160 * 3), 3)), new THREE.PointsMaterial({ size: .09, map: dotTex, color: "#e8f0ff", transparent: true, opacity: .5, depthWrite: false, blending: THREE.AdditiveBlending })); g.add(steam);
  const warn = new THREE.Mesh(new THREE.TorusGeometry(2.6, 0.04, 8, 120), new THREE.MeshBasicMaterial({ color: "#ff3a4a", transparent: true })); warn.rotation.x = Math.PI / 2; warn.position.y = -1.42; g.add(warn);
  U.cups = cups; U.steam = steam; U.warn = warn;
  g.add(grid(), stars(300, 18, 16)); g.visible = false; scene.add(g); SC3.cups = g;
}
function anim3D(cut, l, v) {
  const T = cut.start + l;
  if (v.scene === "glasscan") U.beans.forEach((b) => { const [a, y, r0, s] = b.userData, ang = a + T * (0.6 + s * .8); b.position.set(Math.cos(ang) * r0, y + Math.sin(T * 1.3 + a) * .08, Math.sin(ang) * r0); b.rotation.set(T + a, T * .7, 0); });
  if (v.scene === "torso") {
    const { fg, N, obj } = U.flow, p = fg.attributes.position; obj.visible = !!v.flow;
    for (let i = 0; i < N; i++) { const f = (T * 0.16 + i / N) % 1, q = U.flowCurve.getPointAt(f); p.setXYZ(i, q.x, q.y, q.z); } p.needsUpdate = true;
    U.gate.visible = !!v.gate; U.gate.material.opacity = .6 + .4 * Math.sin(T * 5); U.gate.scale.setScalar(1 + Math.sin(T * 3) * .03);
    const on = v.focus === "heart", beat = on ? Math.max(0, Math.sin(((l - 0.15) / 0.55) * Math.PI * 2 + Math.PI / 2)) ** 6 : 0;
    U.heart.material.emissiveIntensity = on ? .3 + beat * 1.4 : 0; U.heart.scale.set(1 + beat * .22, 1.15 + beat * .22, .9 + beat * .18);
  }
  if (v.scene === "cups") {
    U.cups.forEach((c, i) => { const show = v.cups === 4 ? clamp((l - EV.cup(i)) / 0.3) : (i === 1 ? 1 : 0); c.visible = show > 0; c.scale.setScalar(Math.max(.001, back(show))); if (v.cups === 1 && i === 1) c.position.x = 0; else c.position.x = -1.65 + i * 1.1; });
    const p = U.steam.geometry.attributes.position, r = rng(3);
    for (let i = 0; i < 160; i++) { const ci = i % 4, c = U.cups[ci], f = (T * .25 + r()) % 1, on = c.visible; p.setXYZ(i, on ? c.position.x + Math.sin(f * 9 + i) * .12 : 0, on ? -0.5 + f * 1.6 : -50, c.position.z); } p.needsUpdate = true;
    U.warn.visible = v.cups === 4 && l > 1.8; U.warn.material.opacity = .5 + .5 * (Math.floor(T * 6) % 2);
  }
}
