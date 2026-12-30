// Nesneler: galeri donanımı, işçi, VR gözlük, yükleyici
const orgu = (g, m, x = 0, y = 0, z = 0, ust) => { const o = new THREE.Mesh(g, m); o.position.set(x, y, z); o.castShadow = o.receiveShadow = true; if (ust) ust.add(o); return o; };
const kap = (r, l) => new THREE.CapsuleGeometry(r, l, 5, 14);
const kutu = (x, y, z) => new THREE.BoxGeometry(x, y, z);
const sil = (a, b, h, n = 24) => new THREE.CylinderGeometry(a, b, h, n);
function yumusakKutu(w, h, d, r = .02) { // kenarları yuvarlatılmış kutu
  const s = new THREE.Shape(), x = w / 2 - r, y = h / 2 - r; s.absarc(x, y, r, 0, 1.571); s.absarc(-x, y, r, 1.571, 3.142); s.absarc(-x, -y, r, 3.142, 4.712); s.absarc(x, -y, r, 4.712, 6.283);
  const b = Math.min(r * .6, d * .3), g = new THREE.ExtrudeGeometry(s, { depth: d - 2 * b, bevelEnabled: true, bevelSize: b, bevelThickness: b, bevelOffset: -b, bevelSegments: 4, curveSegments: 8 }); g.translate(0, 0, -(d - 2 * b) / 2); return g;
}
const profil = (nokta, d, b = .04) => { const s = new THREE.Shape(nokta.map(p => new THREE.Vector2(...p))); const g = new THREE.ExtrudeGeometry(s, { depth: d - 2 * b, bevelEnabled: true, bevelSize: b, bevelThickness: b, bevelOffset: -b, bevelSegments: 2 }); g.translate(0, 0, -(d - 2 * b) / 2); return g; };

function donanimKur(kayaGeo) {
  const G = new THREE.Group(), tup = (x, y, r, sark, s0, s1, seg = 8) => { const p = []; for (let s = s0; s <= s1; s += 1) p.push(yer(s, x + Math.sin(s * .7) * sark * .3, y - Math.abs(Math.sin(s * Math.PI / 6)) * sark)); return new THREE.TubeGeometry(new THREE.CatmullRomCurve3(p), Math.floor((s1 - s0) * 4), r, seg); };
  const D = {};
  // Havalandırma tüpü: askı aralıklarında boğumlu
  const dg = tup(-1.42, 3.62, .4, .03, 0, 126, 22), P = dg.attributes.position, C = [];
  { const c = yer(0); for (let i = 0; i < P.count; i++) { const s = P.getX(i), o = yer(clamp(s, 0, 126), -1.42, 3.62), v = new V3().fromBufferAttribute(P, i).sub(o), k = 1 - .13 * Math.pow(Math.abs(Math.cos(s * Math.PI / 1.5)), 14); v.y *= k; v.z *= k; P.setXYZ(i, o.x + v.x, o.y + v.y, o.z + v.z); } dg.computeVertexNormals(); }
  D.tup = orgu(dg, M('#c4821c', .62, 0, { side: THREE.DoubleSide }), 0, 0, 0, G);
  D.boru = orgu(tup(2.32, 1.35, .075, 0, 0, 131, 12), M('#2c5f8a', .4, .3), 0, 0, 0, G);
  D.boru2 = orgu(tup(2.36, 1.62, .045, 0, 0, 131), M('#8d9296', .35, .8), 0, 0, 0, G);
  D.kablo = [[-2.38, 2.35], [-2.4, 2.22], [-2.42, 2.08]].map(([x, y], i) => orgu(tup(x, y, .026, .1 + i * .03, 0, 131, 6), M(['#15120f', '#7a1f14', '#15120f'][i], .6), 0, 0, 0, G));
  // Lambalar
  const lg = new THREE.CapsuleGeometry(.055, .8, 4, 10); lg.rotateZ(Math.PI / 2);
  D.lamba = []; for (let i = 0; i < LAMBA; i++) { const p = U.uLP.value[i]; if (p.x > 131) continue; const m = new THREE.Mesh(lg, isle(new THREE.MeshBasicMaterial({ color: 0 }), { muaf: true })); m.material = new THREE.MeshBasicMaterial({ color: 0 }); m.position.copy(p); m.position.y += .16; m.rotation.y = -Math.atan2(yon(p.x).z, yon(p.x).x); G.add(m); D.lamba.push(m); orgu(kutu(1.05, .06, .2), M('#3a3a38', .5, .6), p.x, p.y + .26, p.z, G).rotation.y = m.rotation.y; }
  // Kaya saplamaları
  const { NP, pos } = kayaGeo.userData, N = kayaGeo.attributes.normal, yerler = [];
  for (let s = 8; s < 131; s += 1.4) for (const f of [.5, .58, .655, .73, .81]) { const i = Math.round(s / BOY * kayaGeo.userData.NS), n = i * (NP + 1) + Math.round(f * NP); yerler.push([new V3(pos[n * 3], pos[n * 3 + 1], pos[n * 3 + 2]), yer(s, 0, 2.1)]); }
  const pl = new THREE.InstancedMesh(yumusakKutu(.17, .17, .02, .02), M('#6f665a', .38, .85), yerler.length), so = new THREE.InstancedMesh(sil(.022, .03, .16, 6).rotateX(Math.PI / 2), M('#b9aa92', .35, .9), yerler.length), O = new THREE.Object3D();
  yerler.forEach(([p, c], i) => { const d = c.clone().sub(p).normalize(); O.position.copy(p).addScaledVector(d, .05); O.lookAt(c); O.updateMatrix(); pl.setMatrixAt(i, O.matrix); O.position.addScaledVector(d, .08); O.updateMatrix(); so.setMatrixAt(i, O.matrix); });
  G.add(pl, so); D.saplama = yerler;
  // Çelik bağlar (TH tahkimat)
  D.bag = []; const cm = M('#6b4a33', .55, .7);
  for (let s = 66; s <= 86; s += 1.6) { const q = []; for (let k = 0; k <= 40; k++) { const [x, y] = kesit(2 * W + k / 40 * (CEVRE - 2 * W)); q.push(yer(s, x * .985, y)); } const g = new THREE.TubeGeometry(new THREE.CatmullRomCurve3(q), 60, .085, 5); D.bag.push(orgu(g, cm, 0, 0, 0, G)); }
  // Moloz
  const tg = new THREE.IcosahedronGeometry(1, 0), mo = new THREE.InstancedMesh(tg, M('#5a4a3a', .95), 1100);
  for (let i = 0; i < 1100; i++) { const y = (R() < .5 ? -1 : 1) * (2.5 - Math.pow(R(), 1.7) * 1.7), b = .025 + Math.pow(R(), 5) * .2; O.position.copy(yer(R() * 131, y, b * .3)); O.rotation.set(R() * 6, R() * 6, R() * 6); O.scale.set(b * (.7 + R() * .6), b * .7, b); O.updateMatrix(); mo.setMatrixAt(i, O.matrix); }
  mo.castShadow = mo.receiveShadow = true; G.add(mo);
  // Sığınma odası: galeri sonunda perde duvar ve çelik kapı
  const pe = new THREE.Group(), p0 = yer(131.5); pe.position.copy(p0); pe.rotation.y = -Math.PI / 2 - Math.atan2(yon(131.5).z, yon(131.5).x);
  orgu(kutu(7, 6.5, .4), M('#6f6b64', .9), 0, 2.6, 0, pe); orgu(yumusakKutu(1.5, 2.25, .16, .12), M('#d8d3c4', .45, .2), 0, 1.25, .22, pe);
  const tk = orgu(new THREE.TorusGeometry(.2, .025, 8, 28), M('#a02a18', .4, .4), .05, 1.25, .38, pe); orgu(sil(.03, .03, .12), tk.material, .05, 1.25, .34, pe).rotation.x = Math.PI / 2;
  for (const y of [.5, 2]) orgu(kutu(.16, .22, .08), M('#444', .4, .7), -.74, y, .32, pe);
  D.kapiIsik = new THREE.Mesh(yumusakKutu(1.7, .34, .1, .04), new THREE.MeshBasicMaterial({ color: 0 })); D.kapiIsik.position.set(0, 2.72, .26); pe.add(D.kapiIsik);
  D.kapiYazi = new THREE.Mesh(new THREE.PlaneGeometry(1.62, .3), new THREE.MeshBasicMaterial({ transparent: true, map: yaziDoku('SIĞINMA ODASI', 1024, 190) })); D.kapiYazi.position.set(0, 2.72, .33); pe.add(D.kapiYazi);
  G.add(pe); D.kapi = pe;
  // Hasır çelik: tavanı izleyen ağ
  { const V = [], T = [], hm = M('#8d8375', .5, .75), al = (s, f) => { const a = clamp(s / BOY) * kayaGeo.userData.NS, i0 = Math.min(kayaGeo.userData.NS - 1, Math.floor(a)), u = a - i0, q = f * NP, j0 = Math.min(NP - 1, Math.floor(q)), v = q - j0, w = (i, j, k) => pos[(i * (NP + 1) + j) * 3 + k], P = k => lerp(lerp(w(i0, j0, k), w(i0, j0 + 1, k), v), lerp(w(i0 + 1, j0, k), w(i0 + 1, j0 + 1, k), v), u), p = new V3(P(0), P(1), P(2)), c = yer(s, 0, 2.1); return p.add(c.sub(p).normalize().multiplyScalar(.035)); };
    const tel = pts => { const r = .0035; for (let i = 0; i < pts.length; i++) { const p = pts[i], d = (pts[i + 1] || p).clone().sub(pts[i - 1] || p).normalize(), a = d.clone().cross(YUKARI).normalize(), b = a.clone().cross(d); if (a.lengthSq() < .1) a.set(1, 0, 0); for (let k = 0; k < 3; k++) { const t = k * 2.0944; V.push(p.x + (a.x * Math.cos(t) + b.x * Math.sin(t)) * r, p.y + (a.y * Math.cos(t) + b.y * Math.sin(t)) * r, p.z + (a.z * Math.cos(t) + b.z * Math.sin(t)) * r); } if (i) { const n0 = V.length / 3 - 6; for (let k = 0; k < 3; k++) { const k2 = (k + 1) % 3; T.push(n0 + k, n0 + k2, n0 + 3 + k, n0 + k2, n0 + 3 + k2, n0 + 3 + k); } } } };
    const f0 = .46, f1 = .86; for (const [A, B] of [[6, 65], [87, 131]]) { for (let s = A; s < B; s += .15) tel(Array.from({ length: 27 }, (_, k) => al(s, lerp(f0, f1, k / 26)))); for (let k = 0; k <= 46; k++) { const q = []; for (let s = A; s <= B; s += .3) q.push(al(s, lerp(f0, f1, k / 46))); tel(q); } }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(V, 3)); g.setIndex(T); g.computeVertexNormals(); hm.side = THREE.DoubleSide; D.hasir = new THREE.Mesh(g, hm); G.add(D.hasir); }
  // Hayat hattı: halat ve yön konileri
  { const q = [], X = -2.12; for (let s = 88; s <= 131; s += .5) q.push(yer(s, X, 1.18 - .07 * Math.abs(Math.sin((s - 88) * Math.PI / 4)))); D.hat = orgu(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(q), 340, .009, 8), M('#e8e2c8', .7), 0, 0, 0, G); const km = M('#e0520e', .45), ks = M('#e9ecec', .3, 0, { emissive: '#3a4038' }), kg = sil(.018, .062, .15, 28).rotateZ(-Math.PI / 2), bg = sil(.036, .047, .035, 28).rotateZ(-Math.PI / 2); for (let s = 92; s <= 129; s += 4) { const o = orgu(kg, km, 0, 0, 0, G); o.position.copy(yer(s, X, 1.18)); o.rotation.y = -Math.atan2(yon(s).z, yon(s).x); const b = orgu(bg, ks, 0, 0, 0, G); b.position.copy(o.position); b.rotation.copy(o.rotation); } }
  G.traverse(o => { if (o.isMesh && o.material.isMeshStandardMaterial) o.receiveShadow = true; }); D.tup.castShadow = false; D.hasir.castShadow = false;
  return { G, D };
}
function yaziDoku(t, w, h) { const c = document.createElement('canvas'); c.width = w; c.height = h; const x = c.getContext('2d'); x.font = `700 ${h * .62}px Archivo, Arial, sans-serif`; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillStyle = '#04140b'; x.fillText(t, w / 2, h * .54, w * .94); const q = new THREE.CanvasTexture(c); q.anisotropy = 4; return q; }

