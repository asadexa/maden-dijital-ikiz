// Blender'dan gelen modeller: çözme, iskelet ve ters kinematik (IK) ile işçi animasyonu
const MODEL_ = {};
function modelCoz(ad) {
  if (MODEL_[ad]) return MODEL_[ad]; const J = MODEL[ad], ham = atob(J.d), B = new Uint8Array(ham.length); for (let i = 0; i < ham.length; i++) B[i] = ham.charCodeAt(i);
  const parca = J.p.map(t => {
    let b = t.b; const n = t.v, al = (T, k) => { const L = n * k * T.BYTES_PER_ELEMENT, a = new T(B.slice(b, b + L).buffer); b += L; return a; }, Q = al(Uint16Array, 4), N_ = al(Int8Array, 4), g = new THREE.BufferGeometry(), P = new Float32Array(n * 3);
    for (let i = 0; i < n; i++) for (let k = 0; k < 3; k++) P[i * 3 + k] = J.mn[k] + Q[i * 4 + k] / 65535 * J.boy[k];
    const nb = new THREE.InterleavedBuffer(N_, 4); g.setAttribute('position', new THREE.BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.InterleavedBufferAttribute(nb, 3, 0, true)); g.setAttribute('ao', new THREE.InterleavedBufferAttribute(nb, 1, 3, true));
    if (t.k) { g.setAttribute('skinIndex', new THREE.BufferAttribute(al(Uint8Array, 4), 4)); g.setAttribute('skinWeight', new THREE.BufferAttribute(al(Uint8Array, 4), 4, true)); }
    if (t.u) g.setAttribute('uv', new THREE.BufferAttribute(al(Uint16Array, 2), 2, true)); for (let i = 1; i <= (t.d || 0); i++) g.setAttribute('d' + i, new THREE.InterleavedBufferAttribute(new THREE.InterleavedBuffer(al(Int16Array, 4), 4), 3, 0, true));
    g.setIndex(new THREE.BufferAttribute(new Uint32Array(B.slice(b, b + t.i * 4).buffer), 1)); return { m: t.m, g };
  });
  delete J.d; return MODEL_[ad] = { x: J.x, parca, a: Object.fromEntries(Object.entries(J.a).map(([k, v]) => [k, new V3(...v)])) };
}
// Yüz dokuları (gömülü resimler) film başlamadan çözülür
const YUZ_DOKU = {};
async function yuzDokuYukle() { for (const ad of ['yuz_a', 'yuz_b']) { const M0 = modelCoz(ad), D = YUZ_DOKU[ad] = {}; await Promise.all(Object.entries(M0.x).map(async ([k, u]) => { const i = new Image(); i.src = u; await i.decode(); const t = new THREE.Texture(i); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; t.needsUpdate = true; D[k] = t; })); delete M0.x; } }
// Durağan model grubu. mal: malzeme adı -> THREE.Material
function modelKur(ad, mal, golge = true) {
  if (!MODEL[ad]) { console.error('model yok: ' + ad); const G = new THREE.Group(); G.a = new Proxy({}, { get: () => new V3(0, 1, 1) }); G.m = {}; return G; }
  const M0 = modelCoz(ad), G = new THREE.Group(); G.a = M0.a; G.m = {};
  for (const { m, g } of M0.parca) { const o = new THREE.Mesh(g, mal[m] || mal.varsayilan || (console.warn('malzeme yok', ad, m), new THREE.MeshStandardMaterial())); o.castShadow = golge; o.receiveShadow = true; G.add(o); G.m[m] = o; }
  return G;
}

// --- İşçi iskeleti ---
const KEMIK = (() => {
  const k = Math.PI * 35 / 180, sn = Math.sin(k), cs = Math.cos(k), O = [.183, 1.435, -.012], D = [O[0] + sn * .285, O[1] - cs * .285, -.012], B = [D[0] + sn * .262, D[1] - cs * .262, -.012], a = p => [-p[0], p[1], p[2]], K = [.092, .93, 0], Z = [.102, .505, .012], A = [.108, .10, -.022];
  return [[0, .97, 0, -1], [0, 1.06, 0, 0], [0, 1.20, 0, 1], [0, 1.48, -.015, 2], [0, 1.545, -.012, 3], [...O, 2], [...D, 5], [...B, 6], [...a(O), 2], [...a(D), 8], [...a(B), 9], [...K, 0], [...Z, 11], [...A, 12], [...a(K), 0], [...a(Z), 14], [...a(A), 15]];
})();
const R0 = KEMIK.map(k => new V3(k[0], k[1], k[2]));
const _m = new THREE.Matrix4(), _q = new THREE.Quaternion();
const taban = (d, f) => { const x = d.clone().normalize(), n = x.clone().cross(f).normalize(), y = n.clone().cross(x); return new THREE.Quaternion().setFromRotationMatrix(_m.makeBasis(x, y, n)); };
const donus = (x, y, z, s = 'YXZ') => new THREE.Quaternion().setFromEuler(new THREE.Euler(x, y, z, s));
class Isci extends THREE.Group {
  // Yüzü yerel +Z'ye bakar. +X kendi solu. sol: i=0 (kemik 5..7), sağ: i=1 (8..10)
  constructor(renk = {}, ek = {}) {
    super(); this.kemik = KEMIK.map((k, i) => { const b = new THREE.Bone(); b.position.copy(R0[i]); if (k[3] >= 0) b.position.sub(R0[k[3]]); return b; }); KEMIK.forEach((k, i) => k[3] >= 0 && this.kemik[k[3]].add(this.kemik[i])); this.add(this.kemik[0]); this.updateMatrixWorld(true);
    this.iskelet = new THREE.Skeleton(this.kemik); this.p = {}; const mal = isciMalzeme(renk);
    for (const { m, g } of modelCoz('isci').parca) { const o = new THREE.SkinnedMesh(g, mal[m]); o.bind(this.iskelet, new THREE.Matrix4()); o.frustumCulled = false; o.castShadow = true; o.receiveShadow = true; this.add(o); this.p[m] = o; }
    for (const m of ['maske', 'filtre', 'gozluk', 'gozluk_cam', 'kulaklik']) this.p[m].visible = !!(ek[m] ?? ek[m.replace('_cam', '')]); this.p.filtre.visible = !!ek.maske; this.p.gozluk_cam.castShadow = false;
    // Gerçekçi yüz: ten, göz, kaş, kirpik, saç; göz kırpma ve gülümseme tepe kaydırmasıyla
    const ya = ek.yuz || 'yuz_a', Y = modelCoz(ya); this.yuzU = { uKirp: { value: 0 }, uGul: { value: 0 }, uBak: { value: new THREE.Vector2() }, uGozM: { value: Y.a.goz } }; this.bak = [0, 0]; this.gul = 0; const ym = yuzMalzeme(YUZ_DOKU[ya], this.yuzU, ek); for (const m of ['ten', 'goz', 'sac']) { this.p[m].removeFromParent(); }
    for (const { m, g } of Y.parca) { const o = new THREE.SkinnedMesh(g, ym[m]); o.bind(this.iskelet, new THREE.Matrix4()); o.frustumCulled = false; o.castShadow = m == 'ten' || m == 'sac'; o.receiveShadow = true; this.add(o); this.p[m] = o; }
    const a = MODEL_.isci.a; this.lamba = a.lamba.clone().sub(R0[4]); this.lambaYon = a.lamba_yon.clone(); this.lens = mal.lens; this.lamba_g = 0;
    if (MODEL_.kurtarici || self.MODEL.kurtarici) { this.kutu = modelKur('kurtarici', M_CIHAZ()); this.kutu.scale.setScalar(.82); this.kutu.position.set(-.172, .945 - .97, .045); this.kutu.rotation.y = -1.25; this.kemik[0].add(this.kutu); }
    this.W = KEMIK.map(() => new THREE.Quaternion()); this.J = R0.map(v => v.clone()); this.dur();
  }
  // Gövde duruşu: kök kemik ve omurga
  govde({ y = 0, x = 0, z = 0, don = 0, one = 0, yan = 0, bel = 0, gogus = 0, basX = 0, basY = 0, basZ = 0 } = {}) {
    const W = this.W, J = this.J, B = this.kemik; J[0].copy(R0[0]).add(_v1.set(x, y, z)); W[0].copy(donus(one * .3, don, yan)); W[1].copy(W[0]).multiply(donus(one * .35, bel * .5, -yan * .5)); W[2].copy(W[1]).multiply(donus(one * .35, bel * .5 + gogus, -yan * .5)); W[3].copy(W[2]).multiply(donus(-one * .35 + basX * .4, basY * .4, basZ * .4)); W[4].copy(W[3]).multiply(donus(-one * .35 + basX * .6, basY * .6, basZ * .6));
    for (const i of [1, 2, 3, 4, 5, 8, 11, 14]) this._eklem(i); return this;
  }
  _eklem(i) { const p = KEMIK[i][3]; this.J[i].copy(R0[i]).sub(R0[p]).applyQuaternion(this.W[p]).add(this.J[p]); }
  // İki kemikli IK. i: ilk kemik, T: hedef (kök uzayı), kutup: dirsek/diz yönü, f0: dinlenmede bükülme yönü
  _ik(i, T, kutup, f0, ucQ) {
    const W = this.W, J = this.J, A = J[i], a = R0[i + 1].distanceTo(R0[i]), b = R0[i + 2].distanceTo(R0[i + 1]), v = T.clone().sub(A); let d = v.length(); d = clamp(d, Math.abs(a - b) + .02, (a + b) * .9985); v.normalize();
    const c = clamp((a * a + d * d - b * b) / (2 * a * d), -1, 1), k = kutup.clone().addScaledVector(v, -kutup.dot(v)).normalize(), E = A.clone().addScaledVector(v, a * c).addScaledVector(k, a * Math.sqrt(1 - c * c)), H = A.clone().addScaledVector(v, d), d1 = E.clone().sub(A).normalize(), d2 = H.clone().sub(E).normalize();
    const f1 = k.clone().negate().addScaledVector(d1, k.dot(d1)), q0 = taban(R0[i + 1].clone().sub(R0[i]), f0), q1 = taban(d1, f1), n = d1.clone().cross(f1).normalize(), f2 = n.clone().cross(d2), q2 = taban(d2, f2), q02 = taban(R0[i + 2].clone().sub(R0[i + 1]), f0);
    W[i].copy(q1).multiply(q0.invert()); W[i + 1].copy(q2).multiply(q02.invert()); J[i + 1].copy(E); J[i + 2].copy(H); W[i + 2].copy(ucQ || W[i + 1]);
  }
  // el: T kök uzayında bilek hedefi; q: (isteğe bağlı) elin kök uzayı dönüşü; cev: ön kol ekseninde burulma
  el(i, T, { kutup, q, bk = 0, cev = 0 } = {}) {
    const s = i ? -1 : 1; this._ik(i ? 8 : 5, T, kutup || new V3(s * .55, -.75, -.6), new V3(0, 0, 1)); const w = this.W, a = i ? 10 : 7;
    if (cev) { const e = R0[a].clone().sub(R0[a - 1]).normalize(); w[a - 1].multiply(_q.setFromAxisAngle(e, cev * .5)); w[a].copy(w[a - 1]).multiply(_q.setFromAxisAngle(e, cev * .5)); } if (bk) w[a].multiply(donus(bk, 0, 0)); if (q) w[a].copy(q); return this;
  }
  // Sol elde cihaz: c merkez, yuz ekranın baktığı yön (kök uzayı). Cihazın kök uzayındaki dönüşünü verir.
  cihazTut(c, yuz, ust = new V3(0, 1, 0), g = {}) { const P = yuz.clone().normalize(), F = ust.clone().cross(P).normalize(), T = P.clone().cross(F), a = Math.PI * 35 / 180, F0 = new V3(Math.sin(a), -Math.cos(a), 0), T0 = new V3(0, 0, 1), P0 = F0.clone().cross(T0), Q = (x, y, z) => new THREE.Quaternion().setFromRotationMatrix(_m.makeBasis(x, y, z)); const q = Q(F, T, P).multiply(Q(F0, T0, P0).invert()); this.el(0, c.clone().addScaledVector(F, -.108).addScaledVector(P, -.036), { kutup: new V3(.8, -.8, -.1), q, ...g }); return Q(T.clone().cross(P), T, P); }
  ayak(i, T, egim = 0, don = 0) { this._ik(i ? 14 : 11, T, new V3((i ? -1 : 1) * .10, 0, 1), new V3(0, 0, -1), donus(egim, don, 0)); return this; }
  uygula() { const W = this.W; this.kemik.forEach((b, i) => { const p = KEMIK[i][3]; b.quaternion.copy(W[i]); if (p >= 0) b.quaternion.premultiply(_q.copy(W[p]).invert()); }); this.kemik[0].position.copy(this.J[0]); return this; }
  dur(o = {}) { this.govde({ y: -.012, ...o }); for (const i of [0, 1]) { const s = i ? -1 : 1; this.ayak(i, new V3(s * .118, .10, -.02 + (o.adim || 0) * s), 0, s * .12); if (!o.kol) this.el(i, this.J[i ? 8 : 5].clone().add(new V3(s * .085, -.515, .085)), { kutup: new V3(s * .4, 0, -1) }); } return this.uygula(); }
  // Yürüyüş: f döngü (2 adım = 1), adim = adım boyu. Ayak basışta kaymaz.
  yuru(f, adim = .54, o = {}) {
    const S_ = .60, kos = o.kos || 0; const w = Math.PI * 2 * f, L = adim * 2 * S_; const y0 = -.036 - .03 * kos - (o.egil || 0) * .16;
    this.govde({ y: y0 + Math.cos(w * 2) * -.016, x: Math.sin(w) * -.018, don: Math.sin(w) * .07 * (adim / .54), yan: Math.sin(w) * .018, bel: -Math.sin(w) * .12 * (adim / .54), one: .05 + .10 * kos + (o.egil || 0) * .75, basX: (o.basX || 0) - (o.egil || 0) * .25, basY: o.basY || 0, z: o.z || 0 });
    for (const i of [0, 1]) {
      const s = i ? -1 : 1, c = (((f + i * .5) % 1) + 1) % 1; let z, y = 0, e = 0; if (c < S_) { const k = c / S_; z = L / 2 - L * k; const kalk = ss(.62, 1, k); y = kalk * .065; e = kalk * .62 - (1 - ss(0, .14, k)) * .26; } else { const k = (c - S_) / (1 - S_), q = k * k * (3 - 2 * k); z = -L / 2 + L * q; y = Math.sin(Math.PI * Math.pow(k, .8)) * (.085 + .06 * kos) + .065 * (1 - ss(0, .5, k)); e = lerp(.62, -.26, ss(0, .85, k)); }
      this.ayak(i, new V3(s * .098, .10 + y, z - .02), e, s * .08); if (o.kol && o.kol[i]) continue;
      const a = Math.sin(w + (i ? Math.PI : 0) + .25) * (.34 + .25 * kos) * (adim / .54) + .10, b = .10 + .22 * Math.max(0, a) + .55 * kos; const A = this.J[i ? 8 : 5]; this.el(i, A.clone().add(new V3(s * .095, -Math.cos(a) * (.525 - b * .25), Math.sin(a) * .50 + b * .28)), { kutup: new V3(s * .45, 0, -1) });
    }
    return this;
  }
  koy(s, x = 0, d = 1, y = 0) { const p = yer(s, x, y); this.position.copy(p); const t = yon(s); this.rotation.set(0, Math.atan2(t.x * d, t.z * d), 0); return this; }
  // Göz kırpma, bakış ve gülümseme; her karede çağrılır
  yuzAyar(t, k = 0) { const p = 3.1 + (k % 3) * .55, q = ((t + k * 1.37) % p), z = q < .20 ? Math.sin(q / .20 * Math.PI) : 0; this.yuzU.uKirp.value = Math.min(1, Math.max(z * 1.25, this.goz_kis || 0)); this.yuzU.uGul.value = this.gul; this.yuzU.uBak.value.set(this.bak[0], this.bak[1]); }
  isik(g) { this.lamba_g = g; this.lens.emissive.setRGB(1, .86, .66); this.lens.emissiveIntensity = 26 * g; }
  lambaDunya() { this.updateWorldMatrix(true, true); const b = this.kemik[4]; return [b.localToWorld(this.lamba.clone()), this.lambaYon.clone().transformDirection(b.matrixWorld)]; }
}
const _v1 = new V3();
