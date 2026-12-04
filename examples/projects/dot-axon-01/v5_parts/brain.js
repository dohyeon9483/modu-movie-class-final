function brainGeo(r, seed) {
  const g = new THREE.SphereGeometry(r, 128, 96), p = g.attributes.position, v = new THREE.Vector3(), col = new Float32Array(p.count * 3), lo = new THREE.Color("#6a2444"), hi = new THREE.Color("#f6b2cf"), c = new THREE.Color();
  for (let i = 0; i < p.count; i++) {
    v.fromBufferAttribute(p, i); const n = v.clone().normalize();
    let d = 1 + .05 * Math.sin(n.x * 14 + seed) * Math.sin(n.y * 17) * Math.sin(n.z * 12 + seed) + .035 * Math.sin(n.x * 31 + n.y * 27 + n.z * 9) + .03 * Math.abs(Math.sin(n.y * 38 + n.x * 9 + n.z * 13));
    if (Math.abs(n.x) < .05) d -= .07 * (1 - Math.abs(n.x) / .05);
    v.copy(n.multiplyScalar(r * d)); p.setXYZ(i, v.x, v.y, v.z); c.copy(lo).lerp(hi, clamp((d - .93) / .13)); col.set([c.r, c.g, c.b], i * 3);
  }
  g.setAttribute("color", new THREE.BufferAttribute(col, 3)); g.computeVertexNormals(); return g;
}
const brainMat = () => new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .5, metalness: .05, emissive: "#3a0c22", emissiveIntensity: .25, envMapIntensity: .5 });
