from pathlib import Path
p = Path(__file__).resolve().parent.parent / "index.html"; t = p.read_text(encoding="utf-8")
R = [
 ('view: { scene: "axon", cam: [0.2, 0.6, 8.5], cam2: [0.12, 0.2, 4.4], target: [0, 0.1, 0] }', 'view: { scene: "axon", cam: [0.2, 0.4, 9.0], cam2: [0.1, -0.3, 6.2], target: [0, -0.45, 0] }'),
 ('labels: [{ at: [0, 0.35, 0.64], text: "총 카페인 100mg", dx: 60, dy: -200 }, { at: [0, -0.98, 0.64], text: "고카페인 함유 · 355mL", dx: 60, dy: 190 }]', 'labels: [{ at: [0, -0.56, 0.64], text: "총 카페인 100mg", dx: 120, dy: -330 }, { at: [0, -1.1, 0.64], text: "고카페인 함유 · 355mL", dx: 120, dy: 170 }]'),
 ('c.position.set([-1.25, 0, 1.3][i] || 0,', 'c.position.set([-1.15, 0, 1.15][i] || 0,'),
 ('cups: "vary", cam: [0, 2.4, 11.5], cam2: [0, 1.9, 10.0]', 'cups: "vary", cam: [0, 2.4, 13.0], cam2: [0, 1.9, 11.6]'),
 ('cups: "vary", cam: [0, 1.9, 10.0], cam2: [0, 1.4, 8.6]', 'cups: "vary", cam: [0, 1.9, 11.6], cam2: [0, 1.4, 10.4]'),
 ('color: "#a9a49a", roughness: .55, metalness: 0, envMapIntensity: .35', 'color: "#8f8a82", roughness: .6, metalness: 0, envMapIntensity: .3'),
 ('[[260, 0], [540, 1], [830, 2]].forEach', '[[300, 0], [540, 1], [790, 2]].forEach'),
]
for a, b in R:
    assert a in t, a[:60]; t = t.replace(a, b)
p.write_text(t, encoding="utf-8"); print("ok")
