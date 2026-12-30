// Dünya: prosedürel maden. Ana galeri (kaya + nokta bulutu), tüm maden ağı ve yüzey.
// Gerçek saha verisi içermez; her şey kodla üretilir. Birim: metre.
const V3 = THREE.Vector3;
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const lerp = (a, b, k) => a + (b - a) * k;
const ss = (a, b, x) => { x = clamp((x - a) / (b - a)); return x * x * (3 - 2 * x); };
const rastgele = s => () => { s |= 0; s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
const R = rastgele(20261229);

// --- Gürültü ---
const karma = (x, y, z) => { let h = Math.imul(x, 374761393) ^ Math.imul(y, 668265263) ^ Math.imul(z, 1274126177); h = Math.imul(h ^ h >>> 13, 1274126177); return ((h ^ h >>> 16) >>> 0) / 4294967296; };
function gurultu(x, y, z) {
  const X = Math.floor(x), Y = Math.floor(y), Z = Math.floor(z); x -= X; y -= Y; z -= Z;
  const u = x * x * (3 - 2 * x), v = y * y * (3 - 2 * y), w = z * z * (3 - 2 * z);
  const k = (i, j) => lerp(karma(X, Y + i, Z + j), karma(X + 1, Y + i, Z + j), u);
  return lerp(lerp(k(0, 0), k(1, 0), v), lerp(k(0, 1), k(1, 1), v), w);
}
// Patlatılmış kaya yüzeyi: Voronoi hücrelerinden eğik düzlemler
function kirik(x, y, z) {
  const X = Math.floor(x), Y = Math.floor(y), Z = Math.floor(z); let m = 9, r = 0;
  for (let i = -1; i < 2; i++) for (let j = -1; j < 2; j++) for (let k = -1; k < 2; k++) {
    const a = X + i, b = Y + j, c = Z + k, h = karma(a, b, c), g = karma(a + 57, b, c), f = karma(a, b + 91, c);
    const dx = a + h - x, dy = b + g - y, dz = c + f - z, d = dx * dx + dy * dy + dz * dz;
    if (d < m) { m = d; r = h * .55 + (dx * (g - .5) + dy * (f - .5) + dz * (h - .5)) * .9; }
  }
  return r;
}

// --- Ana galeri ekseni ---
const BOY = 150;
const eksen = new THREE.CatmullRomCurve3([[0, -140, 0], [50, -140, 6], [100, -140, -6], [150, -140, 4]].map(p => new V3(...p)));
eksen.arcLengthDivisions = 600;
const YUKARI = new V3(0, 1, 0);
const yon = s => eksen.getTangentAt(clamp(s / BOY));
// s: eksen boyunca metre, x: sağa, y: tabandan yukarı
function yer(s, x = 0, y = 0) {
  const p = eksen.getPointAt(clamp(s / BOY)), t = yon(s);
  return new V3(p.x - t.z * x, p.y + y, p.z + t.x * x);
}
// At nalı kesit: çevre uzunluğu p -> nokta + dışa normal
const W = 2.6, DUV = 2.1, CEVRE = 2 * W + 2 * DUV + Math.PI * W;
function kesit(p) {
  if (p < 2 * W) return [p - W, 0, 0, -1];
  p -= 2 * W; if (p < DUV) return [W, p, 1, 0];
  p -= DUV; if (p < Math.PI * W) { const a = p / W; return [Math.cos(a) * W, DUV + Math.sin(a) * W, Math.cos(a), Math.sin(a)]; }
  p -= Math.PI * W; return [-W, DUV - p, -1, 0];
}
const SAPMA_S = 92;

function galeriKur() {
  const NS = 1300, NP = 160, pos = new Float32Array((NS + 1) * (NP + 1) * 3), col = new Float32Array(pos.length), sap = new Float32Array(pos.length / 3), idx = [];
  let n = 0;
  for (let i = 0; i <= NS; i++) {
    const s = i / NS * BOY, e = eksen.getPointAt(i / NS), t = eksen.getTangentAt(i / NS);
    for (let j = 0; j <= NP; j++, n++) {
      const [x, y, nx, ny] = kesit((j % NP) / NP * CEVRE), wx = e.x - t.z * x, wy = e.y + y, wz = e.z + t.x * x;
      const zemin = ny < 0;
      const c = kirik(wx * .72, wy * .72, wz * .72), k = kirik(wx * 2.1 + 40, wy * 2.1, wz * 2.1), g = gurultu(wx * .3, wy * .3, wz * .3);
      let d = zemin ? gurultu(wx * .9, 3, wz * .9) * .12 + gurultu(wx * 4, 9, wz * 4) * .05 - .1 : Math.max(0, c * .55 + k * .17 + g * .25 - .12);
      // Tasarımdan bilinçli sapma: sağ omuzda aşırı kazı
      if (!zemin) { const q = Math.exp(-((s - SAPMA_S) ** 2) / 14) * ss(-.2, .7, nx) * ss(1, 2.6, y); d += q * 1.9; }
      sap[n] = zemin ? 0 : d;
      const X = x + nx * d, Y = y + ny * d;
      pos[n * 3] = e.x - t.z * X; pos[n * 3 + 1] = e.y + Y; pos[n * 3 + 2] = e.z + t.x * X;
      const dam = ss(.62, .72, gurultu(wx * .55 + wy * .9, wy * .4, wz * .55 + 7));      // cevher damarı
      const a = .62 + c * .55 + (gurultu(wx * 2, wy * 2, wz * 2) - .5) * .3;
      const kr = zemin ? [.15, .125, .1] : [lerp(.27, .30, dam), lerp(.235, .225, dam), lerp(.20, .15, dam)];
      col[n * 3] = kr[0] * a; col[n * 3 + 1] = kr[1] * a; col[n * 3 + 2] = kr[2] * a;
      if (i < NS && j < NP) { const A = n, B = n + 1, C = n + NP + 1, D = C + 1; idx.push(A, B, C, B, D, C); }
    }
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  g.setAttribute('color', new THREE.BufferAttribute(col, 3));
  g.setIndex(idx); g.computeVertexNormals();
  // Normaller galerinin içine bakmalı
  const N = g.attributes.normal, orta = 650 * (NP + 1) + 5;
  if (N.getY(orta) < 0) { for (let i = 0; i < idx.length; i += 3) { const q = idx[i]; idx[i] = idx[i + 1]; idx[i + 1] = q; } g.setIndex(idx); g.computeVertexNormals(); }
  for (let i = 0; i <= NS; i++) { const a = i * (NP + 1), b = a + NP; const v = new V3(N.getX(a) + N.getX(b), N.getY(a) + N.getY(b), N.getZ(a) + N.getZ(b)).normalize(); N.setXYZ(a, v.x, v.y, v.z); N.setXYZ(b, v.x, v.y, v.z); }
  g.userData = { NS, NP, pos, col, sap };
  return g;
}

// Döşenebilir detay dokusu: RG = eğim, B = yükseklik, A = iri leke
function detayDokusu() {
  const n = 512, h = new Float32Array(n * n), l = new Float32Array(n * n), d = new Uint8Array(n * n * 4);
  const dn = (x, y, f, z) => { // periyodik değer gürültüsü
    x *= f / n; y *= f / n; const X = Math.floor(x), Y = Math.floor(y), u = x - X, v = y - Y, U = u * u * (3 - 2 * u), V = v * v * (3 - 2 * v), k = (i, j) => karma((X + i) % f, (Y + j) % f, z);
    return lerp(lerp(k(0, 0), k(1, 0), U), lerp(k(0, 1), k(1, 1), U), V);
  };
  for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) {
    let v = 0, a = .5; for (const f of [6, 12, 24, 48, 96, 192]) { v += a * (1 - Math.abs(2 * dn(x, y, f, f) - 1)); a *= .55; }
    h[y * n + x] = v; l[y * n + x] = dn(x, y, 4, 7) * .6 + dn(x, y, 9, 8) * .4;
  }
  const H = (x, y) => h[((y + n) % n) * n + (x + n) % n];
  for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) {
    const i = (y * n + x) * 4;
    d[i] = clamp(.5 + (H(x + 1, y) - H(x - 1, y)) * 2.2) * 255; d[i + 1] = clamp(.5 + (H(x, y + 1) - H(x, y - 1)) * 2.2) * 255; d[i + 2] = clamp(H(x, y) * .75) * 255; d[i + 3] = l[y * n + x] * 255;
  }
  const t = new THREE.DataTexture(d, n, n); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; t.anisotropy = 4; t.needsUpdate = true;
  return t;
}

// --- Nokta örnekleme ---
const noktalar = () => ({ p: [], c: [], b: [], s: [] }); // konum, renk, boy, sapma
function galeriOrnekle(g, adet, N) {
  const { NS, NP, pos, col, sap } = g.userData, nor = g.attributes.normal.array, isik = new V3(.35, .8, .45).normalize();
  for (let q = 0; q < adet; q++) {
    const i = Math.floor(R() * NS), j = Math.floor(R() * NP), u = R(), v = R(), a = i * (NP + 1) + j, b = a + 1, c = a + NP + 1, d = c + 1;
    const w = [(1 - u) * (1 - v), (1 - u) * v, u * (1 - v), u * v], al = (A, k) => A[a * 3 + k] * w[0] + A[b * 3 + k] * w[1] + A[c * 3 + k] * w[2] + A[d * 3 + k] * w[3];
    N.p.push(al(pos, 0), al(pos, 1), al(pos, 2));
    const nx = al(nor, 0), ny = al(nor, 1), nz = al(nor, 2), l = .22 + 1.05 * Math.abs(nx * isik.x + ny * isik.y + nz * isik.z) + (R() - .5) * .25;
    N.c.push(al(col, 0) * 2.9 * l, al(col, 1) * 2.25 * l, al(col, 2) * 1.55 * l);
    N.b.push(.017 + R() * .010); N.s.push(sap[a]);
  }
}
function orguOrnekle(m, adet, renk, N) {
  m.updateMatrixWorld(true); const g = m.geometry, P = g.attributes.position, I = g.index, n = (I ? I.count : P.count) / 3, A = new V3(), B = new V3(), C = new V3(), alan = new Float32Array(n); let T = 0;
  const v = (k, o) => o.fromBufferAttribute(P, I ? I.getX(k) : k);
  for (let i = 0; i < n; i++) { v(i * 3, A); v(i * 3 + 1, B); v(i * 3 + 2, C); T += B.sub(A).cross(C.sub(A)).length(); alan[i] = T; }
  for (let q = 0; q < adet; q++) {
    const r = R() * T; let a = 0, b = n - 1; while (a < b) { const o = a + b >> 1; alan[o] < r ? a = o + 1 : b = o; }
    v(a * 3, A); v(a * 3 + 1, B); v(a * 3 + 2, C); let u = R(), w = R(); if (u + w > 1) { u = 1 - u; w = 1 - w; }
    const p = A.clone().addScaledVector(B.sub(A), u).addScaledVector(C.sub(A), w).applyMatrix4(m.matrixWorld), l = .7 + R() * .6;
    N.p.push(p.x, p.y, p.z); N.c.push(renk[0] * l, renk[1] * l, renk[2] * l); N.b.push(.016); N.s.push(0);
  }
}

// --- Maden ağı ---
const MERKEZ = new V3(75, -105, 0);
function agKur() {
  const yol = [], e = (ad, p, r = 2.8, tur = 'galeri') => { const c = new THREE.CatmullRomCurve3(p.map(q => new V3(...q))); yol.push({ ad, c, r, tur, L: c.getLength() }); };
  // Rampa: yüzeyden en alt kata sarmal
  const rp = [[-150, 4, 120], [-120, -2, 105]];
  for (let i = 0; i <= 40; i++) { const a = -2.2 + i / 40 * Math.PI * 7, r = 46; rp.push([-62 + Math.cos(a) * r, -8 - i / 40 * 187, 62 + Math.sin(a) * r * .8]); }
  e('rampa', rp, 3);
  for (const [k, y] of [-50, -95, -140, -185].entries()) {
    const f = k * .7;
    if (y !== -140) e('ana' + k, [[-60, y, 25], [-20, y, 6], [40, y, 10 + 8 * Math.sin(f)], [110, y, -6], [175, y, 8 * Math.cos(f)], [235, y, 4]]);
    else { e('ana2a', [[-60, y, 25], [-25, y, 4], [0, y, 0]]); e('ana2b', [[150, y, 4], [190, y, 8], [235, y, 2]]); }
    e('nakliye' + k, [[-20, y, 6], [10, y, 58], [80, y, 72], [160, y, 62], [215, y, 5]]);
    for (let i = 0; i < 6; i++) { const x = 8 + i * 33; e('kesme' + k + i, [[x, y, 8], [x + 5, y, -26], [x + 2, y, -52 - 14 * R()]], 2.3); if (i % 2 == 0) e('bag' + k + i, [[x + 14, y, 4], [x + 18, y, 36], [x + 14, y, 70]], 2.3); }
  }
  e('kuyu', [[-20, 14, 6], [-20, -100, 6], [-20, -214, 6]], 3.6, 'kuyu');
  e('nefeslik', [[215, 16, 5], [215, -90, 5], [215, -190, 5]], 2.6, 'kuyu');
  return yol;
}
const arazi = (x, z) => 14 + 46 * gurultu(x * .006 + 9, 1, z * .006 + 4) + 16 * gurultu(x * .017, 2, z * .017) - 34 * Math.exp(-((x + 60) ** 2 + (z - 60) ** 2) / 26000) + .00022 * Math.max(0, -z) ** 2;
const DERIN = [[.86, .40, .16], [.95, .62, .30], [.16, .62, .42], [.10, .42, .62], [.13, .25, .80]]; // bakır -> malakit -> azurit
function derinRenk(y) { const k = clamp(-y / 200) * 4, i = Math.min(3, Math.floor(k)), f = k - i; return DERIN[i].map((a, q) => lerp(a, DERIN[i + 1][q], f)); }

function agOrnekle(yol, N) {
  const t = new V3(), p = new V3(), s = new V3(), u = new V3();
  const ekle = (x, y, z, k, b) => { const c = derinRenk(y); N.p.push(x, y, z); N.c.push(c[0] * k, c[1] * k, c[2] * k); N.b.push(b); N.s.push(0); };
  for (const a of yol) {
    const n = Math.floor(a.L * a.r * 34);
    for (let i = 0; i < n; i++) {
      const k = R(); a.c.getPoint(k, p); a.c.getTangent(k, t);
      s.crossVectors(t, Math.abs(t.y) > .9 ? new V3(1, 0, 0) : YUKARI).normalize(); u.crossVectors(s, t).normalize();
      const o = R() * Math.PI * 2, r = a.r * (.88 + .28 * gurultu(p.x * .5 + Math.cos(o) * 2, p.y * .5 + Math.sin(o) * 2, p.z * .5));
      const X = Math.cos(o) * r, Y = Math.max(-a.r * .55, Math.sin(o) * r), l = .55 + .6 * Math.max(0, Math.sin(o)) + R() * .25;
      ekle(p.x + s.x * X + u.x * Y, p.y + s.y * X + u.y * Y, p.z + s.z * X + u.z * Y, l, .34);
    }
  }
  // Üretim panoları: kesme uçlarında düzensiz boşluklar
  for (const a of yol) if (a.ad.startsWith('kesme')) {
    const q = a.c.getPoint(1), sx = 9 + R() * 5, sy = 11 + R() * 9, sz = 12 + R() * 8;
    if (R() < .2) continue;
    for (let i = 0; i < 6500; i++) {
      const v = new V3(R() - .5, R() - .5, R() - .5), m = Math.max(Math.abs(v.x), Math.abs(v.y), Math.abs(v.z)); v.divideScalar(lerp(m * 2, v.length() * 1.75, .72));
      const f = .55 + .75 * gurultu(v.x * 4.2 + q.x, v.y * 4.2 + q.y, v.z * 4.2) + .2 * gurultu(v.x * 11 + q.x, v.y * 11, v.z * 11);
      ekle(q.x + v.x * sx * f, q.y + 8 + v.y * sy * f, q.z - 6 + v.z * sz * f, .4 + .7 * Math.max(0, v.y * .7 + v.z * .5) + R() * .2, .32);
    }
  }
  // Yüzey: eş yükselti eğrileri
  for (let i = 0; i < 900000; i++) {
    const x = -330 + R() * 800, z = -330 + R() * 620, r = Math.hypot((x - 70) / 400, (z + 20) / 310); if (r > 1) continue;
    const y = arazi(x, z), m = y / 4 - Math.floor(y / 4), ana = Math.floor(y / 4) % 5 == 0; if (m > (ana ? .1 : .045) && R() > .012) continue;
    const k = (ana ? 1 : .55) * (1 - r * r) * 1.0; N.p.push(x, y, z); N.c.push(.78 * k, .66 * k, .52 * k); N.b.push(.42); N.s.push(0);
  }
  // Kuyu kulesi
  const cizgi = (A, B, n) => { for (let i = 0; i < n; i++) { const k = R(); N.p.push(lerp(A[0], B[0], k) + (R() - .5) * .5, lerp(A[1], B[1], k) + (R() - .5) * .5, lerp(A[2], B[2], k) + (R() - .5) * .5); N.c.push(1.15, .95, .7); N.b.push(.4); N.s.push(0); } };
  const y0 = arazi(-20, 6) - 1, H = 44;
  for (const [a, b] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) { cizgi([-20 + a * 7, y0, 6 + b * 7], [-20 + a * 2.5, y0 + H, 6 + b * 2.5], 900); cizgi([-20 + a * 2.5, y0 + H, 6 + b * 2.5], [-20 - b * 2.5, y0 + H, 6 + a * 2.5], 260); }
  for (let q = 0; q < 6; q++) { const f = q / 6, g = (q + 1) / 6, w = 7 - 4.5 * f, v = 7 - 4.5 * g; for (const [a, b] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) cizgi([-20 + a * w, y0 + H * f, 6 + b * w], [-20 - b * v, y0 + H * g, 6 + a * v], 220); }
  cizgi([-22, y0 + H * .8, 6], [-54, y0, 6], 900); cizgi([-22, y0 + H * .8, 9], [-54, y0, 11], 900);
  for (const z of [4.6, 7.4]) for (let i = 0; i < 900; i++) { const a = R() * 6.283, r = R() < .75 ? 5 : R() * 5, b = R() < .75 ? a : Math.floor(a) + .3; N.p.push(-20 + Math.cos(b) * r, y0 + H + 5 + Math.sin(b) * r, z); N.c.push(1.3, 1.05, .75); N.b.push(.4); N.s.push(0); }
}
