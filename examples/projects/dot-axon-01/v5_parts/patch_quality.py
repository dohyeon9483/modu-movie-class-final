"""v5 다듬기 — 3D(뇌 주름 · 심장 모양 · 위/장 곡선 · 배경) + 도트(두근거림 정면 인물 · 커피 머신) + 마무리 흐름(커피 종류마다 다름 → AXON 카페인 표시 → 정확히 알고 마셔요)."""
from pathlib import Path
HERE = Path(__file__).resolve().parent
p = HERE.parent / "index.html"; t = p.read_text(encoding="utf-8")


def rep(a, b):
    global t
    assert a in t, a[:70]
    t = t.replace(a, b)


# ── 1) 3D 뇌: 주름 + 정점 색
rep('function grid() {', (HERE / "brain.js").read_text(encoding="utf-8") + 'function grid() {')
rep('const brain = new THREE.Mesh(lumpy(0.86, 0.045, 1), new THREE.MeshStandardMaterial({ color: "#d9809f", emissive: "#6a1e40", emissiveIntensity: .25, roughness: .55, metalness: .05 }));', 'const brain = new THREE.Mesh(brainGeo(0.86, 1), brainMat());')
rep('const brain = new THREE.Mesh(lumpy(0.42, 0.05, 2), new THREE.MeshStandardMaterial({ color: "#d9809f", emissive: "#6a1e40", emissiveIntensity: .25, roughness: .55 }));', 'const brain = new THREE.Mesh(brainGeo(0.42, 2), brainMat());')
# ── 2) 3D 배경 그라데이션
rep('const scene = new THREE.Scene(); scene.background = new THREE.Color("#04060c");',
    'const scene = new THREE.Scene(); scene.background = (() => { const c = mk(64, 128), g = c.getContext("2d"), r = g.createRadialGradient(32, 52, 2, 32, 64, 80); r.addColorStop(0, "#16244a"); r.addColorStop(.45, "#0a1022"); r.addColorStop(1, "#020308"); g.fillStyle = r; g.fillRect(0, 0, 64, 128); const tx = new THREE.CanvasTexture(c); tx.colorSpace = THREE.SRGBColorSpace; return tx; })();')
# ── 3) 심장 모양
rep('const heart = new THREE.Mesh(new THREE.SphereGeometry(0.26, 28, 18), new THREE.MeshStandardMaterial({ color: "#ff4a5a", emissive: "#ff2a3a", emissiveIntensity: 0, roughness: .4 })); heart.position.set(-0.22, 1.15, 0.2); heart.scale.set(1, 1.15, 0.9); g.add(heart); U.heart = heart;',
    'const hm = new THREE.MeshStandardMaterial({ color: "#e83a4c", emissive: "#ff2a3a", emissiveIntensity: 0, roughness: .35 }), heart = new THREE.Group(); [-1, 1].forEach((s) => { const b = new THREE.Mesh(new THREE.SphereGeometry(0.15, 28, 18), hm); b.position.set(s * 0.1, 0.06, 0); heart.add(b); }); const tip = new THREE.Mesh(new THREE.ConeGeometry(0.235, 0.36, 28), hm); tip.rotation.z = Math.PI; tip.position.y = -0.16; heart.add(tip); const aorta = new THREE.Mesh(new THREE.TorusGeometry(0.09, 0.035, 10, 20, Math.PI), new THREE.MeshStandardMaterial({ color: "#c02a3a", roughness: .4 })); aorta.position.set(0.02, 0.2, 0); heart.add(aorta); heart.rotation.z = 0.35; heart.position.set(-0.22, 1.15, 0.2); g.add(heart); U.heart = heart; U.heartMat = hm;')
rep('U.heart.material.emissiveIntensity = on ? .15 + beat * .7 : 0;', 'U.heartMat.emissiveIntensity = on ? .15 + beat * .7 : 0;')
# ── 4) 위(J자) · 장(촘촘한 굽이)
rep('const sto = new THREE.Mesh(new THREE.SphereGeometry(0.4, 32, 20), gut); sto.scale.set(1.2, 0.8, 0.8); sto.position.set(0.25, 0.55, 0.15); g.add(sto);',
    'g.add(new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3([new THREE.Vector3(0.12, 0.82, 0.15), new THREE.Vector3(0.38, 0.74, 0.2), new THREE.Vector3(0.48, 0.5, 0.2), new THREE.Vector3(0.3, 0.32, 0.18), new THREE.Vector3(0.02, 0.36, 0.15)]), 60, 0.16, 20), gut));')
rep('const pts = []; for (let i = 0; i < 9; i++) pts.push(new THREE.Vector3(Math.sin(i * 1.6) * 0.45, 0.15 - i * 0.09, 0.15));\n  g.add(new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 60, 0.09, 10), gut));',
    'const pts = []; for (let i = 0; i < 46; i++) pts.push(new THREE.Vector3(Math.sin(i * 0.62) * 0.4, 0.2 - i * 0.017, 0.15 + Math.cos(i * 0.62) * 0.12));\n  g.add(new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 320, 0.065, 12), gut));')
# ── 5) 숫자 무대: 커피 머신 + 김
rep('  px(0, 330, DW, 10, "#d8c8b0"); px(0, 330, DW, 2, "#f4ead8");',
    '  { const x = 186; px(x - 1, 238, 72, 93, INK); px(x, 239, 70, 91, "#3a3e4c"); px(x, 239, 8, 91, "#555a6c"); px(x + 62, 239, 8, 91, "#2a2d38"); px(x + 8, 246, 54, 16, "#1a1d26"); px(x + 12, 249, 20, 10, "#5aff9a"); px(x + 14, 251, 3, 6, "#1a5a3a"); px(x + 19, 251, 3, 6, "#1a5a3a"); px(x + 24, 251, 3, 6, "#1a5a3a"); ell(x + 50, 254, 4, 4, "#ff4a5a"); px(x + 8, 270, 54, 8, "#2a2d38"); px(x + 30, 278, 10, 10, "#c9ced8"); px(x + 33, 288, 4, 6, "#c9ced8"); px(x + 14, 312, 42, 6, "#1a1d26"); px(x + 25, 296, 20, 16, "#f2eee6"); px(x + 25, 296, 5, 16, "#ffffff"); px(x + 26, 297, 18, 3, "#5a3b28"); px(x + 8, 318, 54, 6, "#555a6c"); }\n'
    '  px(0, 330, DW, 10, "#d8c8b0"); px(0, 330, DW, 2, "#f4ead8");')
rep('function numStage(n, l, t) {\n  D.drawImage(NUMS, 0, 0);',
    'function numStage(n, l, t) {\n  D.drawImage(NUMS, 0, 0);\n  for (let s = 0; s < 8; s++) { const ph = (t * .6 + s / 8) % 1; px(221 + Math.sin(ph * 7 + s) * 4, 292 - ph * 40, 2, 2, `rgba(230,240,255,${.5 * (1 - ph)})`); }\n  if (Math.floor(t * 2) % 2) px(236, 252, 2, 2, "#ffffff");')
# ── 6) 두근거림 무대 교체
a = t.index("function heartStage(n, l, t) {"); b = t.index("const DRAW = {")
t = t[:a] + (HERE / "heart.js").read_text(encoding="utf-8") + t[b:]
# ── 7) 마무리 흐름: 컷 목록 13~18 교체
a = t.index('    { stage: "D", kind: "explain", mode: "dot", draw: "num"'); b = t.index("  ],\n};", a)
t = t[:a] + (HERE / "ending.js").read_text(encoding="utf-8") + t[b:]
# 효과음: 컷 번호가 바뀐 뒷부분
a = t.index("  add(11, 0.4, \"clink8\", .9);"); b = t.index("  window.SFX.sort", a)
t = t[:a] + (HERE / "ending_sfx.js").read_text(encoding="utf-8") + t[b:]
# 3D 위 겹쳐 그리기 · 커피잔 배치(종류마다 다른 잔)
a = t.index("function over3D(cut, l, t) {"); b = t.index("// ======", a)
t = t[:a] + (HERE / "over3d.js").read_text(encoding="utf-8") + t[b:]
rep("if (v.cups === 1 && i === 1) c.position.set(0, -1.0, 0); else c.position.set(i % 2 ? 0.62 : -0.62, -1.0, i < 2 ? -0.75 : 0.55);",
    "if (v.cups === 1 && i === 1) { c.position.set(0, -1.0, 0); c.scale.setScalar(1); } else if (v.cups === \"vary\") { const S = [.62, 1, 1.32][i] || 1; c.visible = i < 3; c.position.set([-1.25, 0, 1.3][i] || 0, -1.42 + .4 * S, 0); c.scale.set(S * back(clamp((l - .15 - i * .2) / .3)) || .001, S * (i === 2 ? 1.5 : 1) * back(clamp((l - .15 - i * .2) / .3)) || .001, S * back(clamp((l - .15 - i * .2) / .3)) || .001); } else c.position.set(i % 2 ? 0.62 : -0.62, -1.0, i < 2 ? -0.75 : 0.55);")
rep("const show = v.cups === 4 ? clamp((l - EV.cup(i)) / 0.3) : (i === 1 ? 1 : 0); c.visible = show > 0; c.scale.setScalar(Math.max(.001, back(show)));",
    "const show = v.cups === 4 ? clamp((l - EV.cup(i)) / 0.3) : v.cups === \"vary\" ? 1 : (i === 1 ? 1 : 0); c.visible = show > 0; c.scale.setScalar(Math.max(.001, back(show)));")
# AXON 캔 겉면에 총 카페인 함량
rep('g.fillText("고카페인 함유 | 355 mL", 360, 502); }', 'g.fillText("고카페인 함유 | 355 mL", 360, 502); g.font = FONT(24); g.fillStyle = "#ffd84a"; g.fillText("총 카페인 100mg", 360, 380); }')
rep("if (v.scene === \"axon\") { U.axon.rotation.y = lerp(-1.2, 0, easeOut(clamp(l / (cut.dur * .8))));", "if (v.scene === \"axon\") { U.axon.rotation.y = lerp(-1.2, -0.08, easeOut(clamp(l / (cut.dur * .8))));")
p.write_text(t, encoding="utf-8")
print("ok")
