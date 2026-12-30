// Kurgu: zamanın saf fonksiyonu. 80 vuruş/dk, bir ölçü 3 sn; kesmeler vuruş başında.
const MARKA = { ad: 'Maden Dijital İkizi', slogan: 'Önce ikizinde öğrenin, sonra madene inin.', alt: 'Dijital ikiz ve VR işçi eğitimi', not: 'Vizyon filmi. Görüntüler temsilidir.' };
const SURE = 69;
const BOLUM = [[0, 'İlk iş günü'], [6, 'Dijital ikiz'], [15, 'Eğitim konuları'], [24, 'Gaz ölçümü'], [28.5, 'Ferdi kurtarıcı'], [33, 'Tavan ve tahkimat'], [37.5, 'İş makineleri'], [42, 'Yangın ve kaçış'], [51, 'Madende'], [60, 'Kapanış']];
const YAZILAR = [
  { a: .9, b: 5.8, s: ['Bir madenci, madeni', 'ilk iş gününde tanımamalı.'] },
  { a: 6.3, b: 9.2, s: ['Önce madeninizi', 'tarıyoruz.'] },
  { a: 11.6, b: 14.9, s: ['Ortaya dijital ikizi', 'çıkıyor.'] },
  { a: 21.5, b: 23.9, s: ['Kendi madeninizin', 'içinde eğitim.'] },
  { a: 24.2, b: 28.4, s: ['Gaz ölçümü'], alt: ['Metan %1,5’i geçerse elektrik kesilir.', 'Alarmı ilk kez burada duyar.'] },
  { a: 28.7, b: 32.9, s: ['Ferdi kurtarıcı'], alt: ['Takma sırasını dumanın içinde,', 'elleriyle öğrenir.'] },
  { a: 33.2, b: 37.4, s: ['Tavan ve tahkimat'], alt: ['Gevşek saplamayı', 'gözüyle ayırt eder.'] },
  { a: 37.7, b: 41.9, s: ['İş makineleri'], alt: ['Kör noktada durmamayı,', 'yol vermeyi öğrenir.'] },
  { a: 42.2, b: 46.6, s: ['Yangın ve kaçış'], alt: ['Hayat hattını izler,', 'sığınma odasını bulur.'] },
  { a: 47.0, b: 48.7, s: ['Kimse yaralanmaz.'] },
  { a: 48.9, b: 50.9, s: ['Başa alır, yeniden dener.'] },
  { a: 51.3, b: 53.9, s: ['Şimdi ilk iş günü.'] },
  { a: 54.1, b: 55.9, s: ['Gazı ölçüyor.'] },
  { a: 56.1, b: 57.9, s: ['Makineye yol veriyor.'] },
  { a: 58.1, b: 59.9, s: ['Çıkışı biliyor.'] },
];
// Eğitim başlıkları: 30 CFR 48.5(b) ile Maden İşyerlerinde İSG Yönetmeliği'nden derlendi. vr: uygulama isteyen
const KONULAR = [['Haklar ve sorumluluklar', 0], ['Sağlık, toz ve gürültü', 0], ['İlk yardım', 0], ['Gaz ölçümü', 1], ['Ferdi kurtarıcı', 1], ['Tavan ve tahkimat', 1], ['İş makineleri', 1], ['Yangın ve kaçış', 1]];
const etiket_ = (...a) => S.etiket.push(a);
function yolda(ad, k) { const y = N.yol.find(q => q.ad == ad), n = y.lut.length - 1, f = clamp(k) * n, i = Math.min(n - 1, Math.floor(f)); return y.lut[i].clone().lerp(y.lut[i + 1], f - i); }
function ortam(g, gok = .10) { lambalar(() => g); ISIK.gok.intensity = gok; }
const kok = (K, p) => K.worldToLocal(p.clone()); // dünya -> işçinin kök uzayı
function baslik(K, v) { for (const m of ['baret', 'kara_bas', 'halka', 'lens']) K.p[m].visible = v; K.p.sac.visible = true; }
// Gözlüğü işçinin başına (ya da k<1 ise ellerine) yerleştir
const GOZ_YER = new V3(0, .112, .137);
function ekranYaz(ch4, al) {
  const E = N.ekran, a = ch4.toFixed(1) + al; if (E.son == a) return; E.son = a; const x = E.x; x.fillStyle = al ? '#8a0f04' : '#0a140d'; x.fillRect(0, 0, 512, 404); x.fillStyle = al ? '#ffffff' : '#a9f2b6'; x.font = `600 46px ${YAZI}`; x.textBaseline = 'alphabetic'; x.textAlign = 'left'; x.fillText('CH₄  %', 28, 62); x.font = `700 190px ${YAZI}`; x.fillText(ch4.toFixed(1).replace('.', ','), 22, 226);
  x.font = `600 40px ${YAZI}`; x.fillRect(0, 262, 512, 4); [['O₂', '20,8'], ['CO', '3'], ['H₂S', '0']].forEach(([p, q], i) => { x.fillText(p, 28 + i * 165, 316); x.fillText(q, 28 + i * 165, 372); }); if (al) { x.font = `700 52px ${YAZI}`; x.textAlign = 'right'; x.fillText('ALARM', 486, 66); } E.t.needsUpdate = true;
}
const _M = new THREE.Matrix4();
function gazElde(p, bak, ust = YUKARI, g = 1) { // birinci şahıs: sol elde gaz ölçer; ekran bak noktasına döner
  const n = bak.clone().sub(p).normalize(), x = ust.clone().cross(n).normalize(), u = n.clone().cross(x); N.gaz.visible = true; N.gaz.position.copy(p); N.gaz.quaternion.setFromRotationMatrix(_M.makeBasis(x, u, n)); N.gaz.scale.setScalar(g);
  const E = N.elC; E.visible = true; const X = x.clone(), Y = n.clone().negate(), Z = u.clone().negate(); // aynalı (sol) el
  _M.makeBasis(X, Y, Z); const o = new V3(.072, -.036, 0).applyMatrix4(_M); _M.setPosition(p.clone().sub(o)); E.matrixAutoUpdate = false; E.matrix.copy(_M); E.matrixWorldNeedsUpdate = true;
}
function kumandaElde(hedef, t) {
  const K = N.elK, o = new V3(.215, -.205, -.60).add(new V3(Math.sin(t * 1.1), Math.sin(t * 1.6), 0).multiplyScalar(.005)).applyMatrix4(kam.matrixWorld); K.visible = N.isin.visible = true; K.position.copy(o); K.lookAt(hedef); K.updateMatrixWorld(true); const a = K.localToWorld(K.a.isin.clone()); N.isin.position.copy(a); N.isin.lookAt(hedef); N.isin.scale.set(1, 1, a.distanceTo(hedef));
}
function lhdKoy(s, x, yn = -1) { const L = N.lhd, t = yon(s); L.visible = true; L.position.copy(yer(s, x, .04)); L.rotation.set(0, Math.atan2(t.x * yn, t.z * yn), 0); L.updateMatrixWorld(true); return L; }
function lhdIsik(g, t) { const L = N.lhd, m = M_YUK(), a = L.localToWorld(L.a.far_sol.clone()), b = L.localToWorld(L.a.far_sag.clone()), d = new V3(0, -.13, 1).transformDirection(L.matrixWorld), o = a.clone().lerp(b, .5).addScaledVector(d, .4); m.far.emissiveIntensity = 26 * g; const y = Math.pow(Math.max(0, Math.sin(t * 7)), 3); m.tepe.emissiveIntensity = 14 * y * g; ISIK.ek.color.set('#fff0d8'); ISIK.ek.position.copy(o); ISIK.ek.target.position.copy(o).addScaledVector(d, 9); ISIK.ek.intensity = 210 * g; ISIK.ek.angle = .55; ISIK.ek.hac = .55; ISIK.nokta.color.set('#ff9a28'); ISIK.nokta.position.copy(L.localToWorld(L.a.tepe.clone().add(new V3(0, .3, 0)))); ISIK.nokta.intensity = 26 * y * g; for (const p of [a, b]) N.par.yaz(S.par++, p.addScaledVector(d, .1), 1.1 * g, .95 * g, .72 * g, 1.5); }
const AD = .54, HIZ = AD / .75, faz = t => t / 1.5; // adım boyu, yürüme hızı, döngü

const CEKIM = [
  // 1. İlk iş günü: karanlık, tek ışık
  [0, 6, t => {
    const K = N.usta, s = 13.5 + t * HIZ; K.visible = true; K.koy(s, .1); baslik(K, true); K.yuru(faz(t), AD, { basY: Math.sin(t * .9 + .3) * .42, basX: -.10 + Math.sin(t * .7) * .12 }).uygula();
    const k = t < .75 ? 0 : t < 1.15 ? (Math.sin(t * 83) > .1 ? .7 : .05) : 1; kisiIsigi(K, 95 * k, .10); ISIK.baret.hac = .75; const e = ss(0, 6, t);
    kamera(yer(s + lerp(3.5, 2.35, e), lerp(-1.15, -.72, e), lerp(1.25, 1.5, e)).add(elSarsinti(t)), yer(s, lerp(.35, .22, e), lerp(1.32, 1.50, e)), 40, 0, .16); S.acik = .016; S.odak = lerp(3.6, 2.35, e); S.sis = .05;
    ISIK.dolgu.color.set('#8fa8c0'); ISIK.dolgu.position.copy(yer(s + 1.8, -1.6, 2.6)); ISIK.dolgu.intensity = 9; ISIK.dolgu.hac = .06; ISIK.gok.intensity = .07; S.uPoz = 1.3; ortamGuc(.22); S.uKar = Math.max(1 - ss(0, .5, t), ss(5.8, 6, t));
  }],
  // 2. Tarama: kaya noktaya dönüşür
  [6, 9, t => {
    const u = t - 6, s = 25 + u * 1.1; const p = yer(s, -.15, 1.6).add(elSarsinti(t)); kamera(p, yer(s + 8, .15 + Math.sin(t) * .3, 1.75), 50); baretIsigi(p.clone().add(new V3(.1, .25, 0)), yer(s + 8, .1, 1.6), 60); ISIK.baret.hac = .12; ISIK.gok.intensity = .06; const R_ = Math.pow(u / 3, 2.3) * 105; U.uTaraM.value = s - 1; U.uTaraR.value = R_; N.nokta.visible = true; N.nokta.material.uniforms.uGuc.value = .8; N.nokta.material.uniforms.uSis.value = .02; S.sis = .045 * (1 - ss(.8, 2.4, u)); N.toz.material.uniforms.uYog.value = 1 - ss(.6, 2, u); S.uAO = .85 * (1 - ss(1, 2.5, u)); S.acik = .006; S.uKar = 1 - ss(0, .2, u);
  }],
  // 3. Galeriden dışarı, tüm madene
  [9, 15, t => {
    const u = t - 9, k = u / 6, e = ss(0, .9, k); N.kaya.visible = N.don.visible = N.toz.visible = false; S.hacim = false; S.uAO = 0; S.acik = 0; N.nokta.visible = N.ag.visible = true; U.uTaraR.value = 1e4;
    const d = 2.6 * Math.exp(Math.pow(e, .85) * Math.log(480 / 2.6)), y = new V3(-1, .02, -.12).lerp(new V3(-.42, .24, .88), ss(.05, .72, k)).normalize(), h = yer(31, .1, 1.6).lerp(new V3(46, -84, 0), ss(.25, .88, k)); kamera(h.clone().addScaledVector(y, d), h.clone().add(new V3(4 * (1 - e), 0, 0)), lerp(50, 36, e), 0, .3 * ss(.3, .85, k), -.02);
    const A = N.ag.material.uniforms, B = N.nokta.material.uniforms; A.uMerkez.value.copy(yer(33)); A.uYayil.value = 20 + Math.pow(ss(.10, .75, k), 1.6) * 560 + Math.max(0, k - .72) * 4000; A.uYakin.value = 90; B.uPalet.value = ss(.3, .7, k); B.uGuc.value = lerp(.8, 1, e); N.nokta.userData.k = lerp(1, 12, ss(.3, .75, k)); if (u > 2.5) akis(t, ss(2.5, 4.5, u) * .8); S.uPar = .14; S.uBeyaz = ss(5.7, 6, u);
  }],
  // 4. Sınıf: eğitim konuları, gözlük takılır, maden kurulur
  [15, 24, t => {
    const u = t - 15, K = N.stajyer, s = 40; K.visible = true; N.kaya.visible = N.don.visible = u > 6.05; K.koy(s, 0); baslik(K, false); K.kutu.visible = false; const G_ = N.gozluk; G_.visible = true; G_.m.kumas.visible = true;
    const tak = ss(3.2, 5.0, u), ind = ss(5.2, 6.2, u); K.govde({ y: -.012 + Math.sin(t * 1.7) * .002, basX: lerp(.42, .02, ss(3.4, 4.8, u)) - .14 * ss(6.6, 8, u), basY: lerp(-.10, 0, tak) + Math.sin(Math.max(0, u - 6.6) * .9) * .4, gogus: .02 * Math.sin(t * .8) }); for (const i of [0, 1]) K.ayak(i, new V3((i ? -1 : 1) * .125, .10, i ? -.03 : .03), 0, (i ? -1 : 1) * .14);
    U.uKir.value = 0; K.bak[1] = lerp(-.30, 0, ss(3.4, 4.6, u)); K.bak[0] = -.06; const kb = K.J[4], bas = GOZ_YER.clone().applyQuaternion(K.W[4]).add(kb), el0 = new V3(.0, 1.17 + Math.sin(t * 1.3) * .003, .315), gp = el0.clone().lerp(bas, tak); gp.z += Math.sin(tak * Math.PI) * .075; const gq = donus(lerp(.62, 0, tak), lerp(.16, 0, tak) + Math.sin(u * .9) * .05 * (1 - tak), 0).slerp(K.W[4], tak * tak);
    for (const i of [0, 1]) { const x = i ? -1 : 1, tut = new V3(x * .118, -.018, -.035).applyQuaternion(gq).add(gp), bil = tut.clone().add(new V3(x * .055, -.085, -.050).lerp(new V3(x * .030, -.128, .035), tak)), yan = K.J[i ? 8 : 5].clone().add(new V3(x * .10, -.40, .27)); const T_ = bil.lerp(yan, ind); K.el(i, T_, { kutup: new V3(x * .75, -.75, -.25).lerp(new V3(x * .55, -.80, .10), tak * (1 - ind)), cev: lerp(x * -.9, x * -.2, ind) }); } K.uygula();
    K.updateMatrixWorld(true); G_.position.copy(gp).applyMatrix4(K.matrixWorld); G_.quaternion.copy(K.quaternion).multiply(gq); G_.scale.setScalar(1.05);
    const R_ = u < 6.1 ? 0 : Math.pow((u - 6.1) / 2.5, 2.3) * 40, g = ss(6.1, 8.4, u); U.uKureM.value.copy(yer(s, 0, 1.2)); U.uKureR.value = R_ > 110 ? 1e5 : R_; const pale = .70 * (1 - ss(7.3, 8.8, u)); sahne.background.setRGB(pale, pale * .97, pale * .92); sahne.fog.color.copy(sahne.background); sahne.fog.density = lerp(.03, .012, g); N.zemin.visible = u < 8.9; sahne.environment = u < 7 ? ORTAM.studyo : ORTAM.galeri; ortamGuc(u < 7 ? .34 : 1); U.uKenar.value.multiplyScalar(.45);
    ISIK.gok.intensity = lerp(.80, .10, ss(6.1, 7.8, u)); ISIK.baret.color.set('#fff4e4'); ISIK.baret.angle = .62; ISIK.baret.position.copy(yer(s + 2.6, -2.6, 4.6)); ISIK.baret.target.position.copy(yer(s, 0, 1.2)); ISIK.baret.intensity = 105 * (1 - ss(6.2, 7.6, u)); ISIK.dolgu.color.set('#cfe0ff'); ISIK.dolgu.position.copy(yer(s - 1.4, 1.5, 2.3)); ISIK.dolgu.intensity = lerp(4, 1.5, g); N.toz.visible = u > 8; lambalar(() => 1.15 * g); S.hacim = u > 7; S.sis = .03 * ss(7, 8.6, u); S.uVin = lerp(.2, 1, g); S.uGren = lerp(.55, 1, g); S.uPar = lerp(.05, .10, g); S.uAO = .8;
    if (u < 5.4) { const k = ss(0, 5.4, u); kamera(yer(s + lerp(1.42, 1.06, k), lerp(-.60, -.46, k), lerp(1.52, 1.61, k)), yer(s, 0, lerp(1.43, 1.565, k)), 33, 0, .46); S.acik = .012; S.odak = lerp(1.36, 1.02, k); } else { const k = ss(5.4, 9, u); kamera(yer(s - lerp(2.6, 4.6, k), lerp(-.7, -1.15, k), lerp(1.45, 1.6, k)).add(elSarsinti(t, .5)), yer(s + 2, lerp(.2, .15, k), lerp(1.35, 1.65, k)), 44, 0, .20); S.acik = .008; S.odak = lerp(2.7, 4.8, k); }
    S.uBeyaz = 1 - ss(0, .4, u); S.cizim = u < 5.6 ? () => konuListesi(u) : null; S.murekkep = u < 5.6 ? '#1b1712' : '#f4efe4';
  }],
  // 5. Gaz ölçümü (birinci şahıs)
  [24, 28.5, t => {
    const u = t - 24, k = ss(0, 1.7, u), s = 47 + u * .10, p = yer(s, .0, 1.62).add(elSarsinti(t)); ortam(.95); const al = u > 2.25, ch = clamp(lerp(.3, 1.6, ss(.5, 2.3, u)), 0, 1.6) + (u > 2.6 ? .1 * ss(2.6, 4, u) : 0); kamera(p, yer(s + 4, .10, lerp(2.0, 2.55, k)), 44, 0, .0, .0);
    const o = new V3(.040 + Math.sin(t * .9) * .003, lerp(-.24, .012, k) + Math.sin(t * 1.3) * .003, -.36).applyMatrix4(kam.matrixWorld), dik = new V3(-.05, 1, -.16).transformDirection(kam.matrixWorld); gazElde(o, p, dik); ekranYaz(ch, al && Math.sin(t * 16) > -.4); const f = al ? Math.max(0, Math.sin(t * 16)) : 0; M_CIHAZ().alarm.emissiveIntensity = 16 * f; ISIK.nokta.color.set('#ff2a10'); ISIK.nokta.position.copy(o).add(new V3(0, .10, 0)); ISIK.nokta.intensity = 1.5 * f; ISIK.nokta.hac = 1.6;
    if (al) { const w = ss(2.25, 2.9, u); U.uLC.value.lerp(new THREE.Color(1, .25, .12), w * .75); lambalar(i => .95 * (1 - w * .72)); } ISIK.dolgu.position.copy(p).add(new V3(0, .25, 0)); ISIK.dolgu.color.set('#ffe9cf'); ISIK.dolgu.intensity = 1.3; ISIK.dolgu.hac = 0; S.odak = .345; S.acik = .0046; S.sis = .05;
  }],
  // 6. Ferdi kurtarıcı: duman içinde takma sırası
  [28.5, 33, t => {
    const u = t - 28.5, K = N.usta, s = 108; K.visible = true; baslik(K, true); K.p.gozluk.visible = K.p.gozluk_cam.visible = true; K.koy(s, .1); K.kutu.visible = u < .5; const al = ss(.25, .85, u), ac = u > 1.35, tk = ss(1.35, 2.05, u);
    K.govde({ y: -.05, one: .22, basX: lerp(.30, .0, tk) + .05, basY: -.05 }); for (const i of [0, 1]) K.ayak(i, new V3((i ? -1 : 1) * .14, .10, i ? -.12 : .12), i ? .15 : 0, (i ? -1 : 1) * .15);
    const agiz = new V3(0, 1.592, .108).sub(R0[4]).applyQuaternion(K.W[4]).add(K.J[4]), gogus = new V3(0, 1.20, .31), kap = new V3(-.17, .97, .08).lerp(gogus, al); let L, Rr;
    if (!ac) { N.ferdi.visible = u > .5; const c = K.localToWorld(kap.clone()); N.ferdi.position.copy(c); N.ferdi.quaternion.copy(K.quaternion).multiply(donus(-.25, .1, 0)); L = kap.clone().add(new V3(.125, -.02, -.02)); Rr = kap.clone().add(new V3(-.125, lerp(-.02, .10, ss(.95, 1.3, u)), -.02)); }
    else { N.ferdiA.visible = true; klipsYeri(); const a = agiz.clone().add(new V3(0, 0, .002).lerp(new V3(0, -.20, .14), 1 - tk)); N.ferdiA.position.copy(K.localToWorld(a.clone())); N.ferdiA.quaternion.copy(K.quaternion).multiply(donus(lerp(-.2, .02, tk), 0, 0)); const kls = ss(2.1, 2.6, u) * (1 - ss(3.0, 3.4, u)); L = a.clone().add(new V3(.135, -.31, .10)); Rr = a.clone().add(new V3(-.05, -.045, .06)).lerp(agiz.clone().add(new V3(-.045, .010, .055)), kls).lerp(a.clone().add(new V3(-.135, -.31, .10)), ss(3.1, 3.6, u)); }
    K.el(0, L.add(new V3(.035, -.05, -.06)), { kutup: new V3(.8, -.7, -.3), cev: -1.0 }); K.el(1, Rr.add(new V3(-.035, -.05, -.06)), { kutup: new V3(-.8, -.7, -.3), cev: 1.0 }); K.uygula(); kisiIsigi(K, 60, .10);
    const k = u / 4.5; kamera(yer(s + lerp(1.75, 1.42, k), lerp(-.62, -.50, k), lerp(1.50, 1.56, k)).add(elSarsinti(t, .7)), yer(s, .04, lerp(1.36, 1.43, k)), 38, 0, .26); S.odak = lerp(1.7, 1.4, k); S.acik = .010; U.uLC.value.setRGB(1, .30, .14); lambalar(i => .35 + .5 * Math.pow(.5 + .5 * Math.sin(t * 4.19 - i), 2)); S.duman.set(140, 60, .42, 2.0); S.sis = .05; ISIK.ek.color.set('#ffd9b0'); ISIK.ek.position.copy(yer(s + 1.7, -1.5, 2.3)); ISIK.ek.target.position.copy(yer(s, 0, 1.35)); ISIK.ek.intensity = 34; ISIK.ek.angle = .6; ISIK.ek.hac = .10; ISIK.dolgu.color.set('#ff5a30'); ISIK.dolgu.position.copy(yer(s - 1.3, 1.2, 2.2)); ISIK.dolgu.intensity = 9; ISIK.dolgu.hac = .35; ISIK.gok.intensity = .06;
    S.cizim = () => adimlar([['Kapağı aç', .9], ['Ağızlığı tak', 1.9], ['Burnu kapat', 2.5], ['Sakin nefes al', 3.4]], u);
  }],
  // 7. Tavan ve tahkimat (birinci şahıs, kumanda)
  [33, 37.5, t => {
    const u = t - 33; ortam(1.05); const p = yer(47.6 + u * .12, .1, 1.62).add(elSarsinti(t)), Y = N.D.saplama, b = i => Y[i][0], ba = Math.round((52.8 - 8) / 1.4) * 5, h = [b(ba + 11), b(ba + 7), b(ba + 1)], z = ss(.8, 1.25, u) + ss(1.75, 2.3, u), hd = z < 1 ? h[0].clone().lerp(h[1], z) : h[1].clone().lerp(h[2], z - 1);
    kamera(p, yer(53, .55, 3.25).lerp(hd, .3), 46); kumandaElde(hd, t); baretIsigi(p.clone().add(new V3(0, .22, 0)), hd, 9); ISIK.baret.hac = .25; N.isaret.visible = true; N.isaret.position.copy(hd).lerp(p, .05); N.isaret.lookAt(p); const kotu = ss(2.3, 2.6, u); N.isaret.scale.setScalar(1 + .10 * Math.sin(t * 9) * kotu); N.isaret.material.color.setRGB(lerp(.6, 3.6, kotu), lerp(2.4, .7, kotu), lerp(1.1, .2, kotu)); ISIK.dolgu.position.copy(p).add(new V3(.2, .1, 0)); ISIK.dolgu.color.set('#ffe9cf'); ISIK.dolgu.intensity = 1.0; ISIK.dolgu.hac = 0; S.odak = p.distanceTo(hd); S.acik = .006; S.sis = .04;
    [['Sağlam', .35, '#bdf0c8'], ['Sağlam', 1.25, '#bdf0c8'], ['Gevşek', 2.4, '#ff9a6a']].forEach(([a, z0, r], i) => etiket_(h[i], a, ss(z0, z0 + .4, u), { dx: [-.1, -.1, .12][i], dy: [.1, -.1, .1][i], renk: r }));
  }],
  // 8. İş makineleri: yükleyici ve yaklaşma sınırı
  [37.5, 42, t => {
    const u = t - 37.5, x = lerp(100, 82.5, ss(-.45, 1, u / 4.5)), K = N.stajyer; ortam(.55, .07); K.visible = true; baslik(K, true); const k = ss(1.0, 2.2, u); K.koy(74.6, lerp(.15, -1.45, k)); K.rotation.y -= lerp(0, .5, k) * Math.sin(k * Math.PI * .5 + .4); if (k > 0 && k < 1) K.yuru(u * .9, .32, { basY: .1 }).uygula(); else K.dur({ basY: k * .30, adim: .06 });
    lhdKoy(x, .3); lhdIsik(1, t); const r = 6.4, g = ss(.5, 1.2, u); N.halka.visible = N.halka2.visible = true; for (const h of [N.halka, N.halka2]) { h.position.copy(yer(x - 1.2, .15, .17)); h.scale.set(r, 1, 2.3); } N.halka.material.color.setRGB(3.2 * g, .95 * g, .25 * g); N.halka2.material.color.setRGB(.20 * g, .04 * g, .010 * g);
    kamera(yer(70.4 + u * .10, .8, 1.55).add(elSarsinti(t, 1 + u * .3)), yer(77.5, -.12, 1.42), 46, 0, 0, .08); S.odak = 5.2; S.acik = .012; S.sis = .055; etiket_(yer(x - 7.4, .9, .2), 'Yaklaşma sınırı', ss(1.2, 1.9, u) * (1 - ss(3.7, 4.1, u)), { dx: .05, dy: -.50, renk: '#ffb48a' }); ISIK.dolgu.color.set('#ffe2c0'); ISIK.dolgu.position.copy(yer(72, -.6, 2.6)); ISIK.dolgu.intensity = 3; ISIK.dolgu.hac = .2;
  }],
  // 9. Yangın ve kaçış: donar ve geri sarılır
  [42, 51, t => {
    const u = t - 42, Z = 6.2, sc = Z / 4.8, z = u < 4.8 ? u * sc : u < 6.7 ? Z : Z * (1 - ss(6.7, 8.8, u)), don = ss(4.7, 4.95, u) * (1 - ss(8.5, 9, u)), sar = ss(6.7, 6.95, u) * (1 - ss(8.5, 8.8, u)), K = N.stajyer; K.visible = true; baslik(K, true); S.duT = z;
    U.uLC.value.setRGB(1, .20, .08); lambalar(i => .15 + .95 * Math.pow(.5 + .5 * Math.sin(z * 4.19 - i * 1.1), 3)); ISIK.gok.intensity = .05; const at = 66; S.ates.set(...yer(at, .1, 0).toArray(), ss(0, .8, z)); S.duman.set(72 + z * 12, at - 1, .75, 1.6); S.sis = .035; ISIK.nokta.color.set('#ff6a1c'); ISIK.nokta.position.copy(yer(at + 2.5, 0, 1.7)); ISIK.nokta.intensity = ss(0, 1, z) * (240 + 60 * Math.sin(z * 23) + 40 * Math.sin(z * 37)); ISIK.nokta.hac = .5; N.D.kapiIsik.material.color.setRGB(.25, 2.6, 1.0); ISIK.dolgu.color.set('#50ffa0'); ISIK.dolgu.position.copy(yer(129.4, 0, 2.6)); ISIK.dolgu.intensity = 30; N.toz.material.uniforms.uT.value = z;
    const kes = 2.3; if (z < kes) { const s = 88 + z * 1.75; K.koy(s, -.5); K.yuru(z * 1.75 / (.66 * 2), .66, { kos: .5, egil: .28, basY: Math.sin(z * 3) * .2 }).uygula(); kamera(yer(96.5 + z * 1.1, .75, 1.45).add(elSarsinti(z * 2, 2.2)), yer(s - 3.5, -.02, 1.42), 40, 0, .10, .06); ISIK.ek.color.set('#ffc8a0'); ISIK.ek.position.copy(yer(97 + z * 1.1, 1.4, 2.3)); ISIK.ek.target.position.copy(yer(s, -.3, 1.1)); ISIK.ek.intensity = 26; ISIK.ek.hac = .15; S.odak = 6; S.acik = .012; }
    else { const w = z - kes, s = 113.5 + w * 1.55; K.koy(s, -1.62); const hk = w * 1.55 / 4, tut = kok(K, yer(s + .30, -2.10, 1.17)); K.yuru(z * 1.55 / (.58 * 2), .58, { kos: .25, egil: .42, basX: -.1, kol: { 1: 1 } }); for (const i of [0, 1]) { const x = i ? -1 : 1; if (tut.x * x > 0) K.el(i, tut.clone().add(new V3(-x * .05, .03, -.08)), { kutup: new V3(x * .6, -.8, -.2) }); else K.el(i, K.J[i ? 8 : 5].clone().add(new V3(x * .10, -.36, .30 + .06 * Math.sin(z * 8))), {}); } K.uygula(); kisiIsigi(K, 60, .08); ISIK.baret.hac = .30; kamera(yer(s - 3.0, .35, 1.42).add(elSarsinti(z * 2, 1.8)), yer(s + 3.2, -.80, 1.38), 44, 0, .06, .05); ISIK.ek.color.set('#ffd2b0'); ISIK.ek.position.copy(yer(s - 2.6, .6, 2.2)); ISIK.ek.target.position.copy(yer(s + .4, -1.6, 1.0)); ISIK.ek.intensity = 22; ISIK.ek.hac = .12; S.odak = 3.6; S.acik = .012; }
    S.uDoy = 1 - .94 * don * (1 - sar * .4); S.uSav = sar; S.uPoz = 1.1 + .3 * don; S.uKar = Math.max(1 - ss(0, .15, u), ss(8.7, 9, u));
  }],
  // 10a. İlk iş günü, bu kez hazır: lambalar sırayla yanar
  [51, 54, t => {
    const u = t - 51; ekipYuru(t, 15.5 + u * HIZ); lambalar(i => { const a = .55 + (i - 1) * .1875; if (u < a) return 0; const w = u - a; return 1.5 * (w < .2 ? (Math.sin(w * 90) > 0 ? .9 : .25) : 1); }); ISIK.gok.intensity = .03 + .10 * ss(.8, 2.4, u); const k = u / 3; kamera(yer(19.5 + u * HIZ + lerp(.6, -.5, k), lerp(-1.25, -.9, k), lerp(1.05, 1.55, k)).add(elSarsinti(t, .6)), yer(15.5 + u * HIZ, lerp(.25, .1, k), 1.42), 40, 0, .14, .03); S.odak = lerp(4.6, 3.6, k); S.acik = .010; S.sis = .035; S.uKar = 1 - ss(0, .35, u);
  }],
  // 10b. Gazı ölçer
  [54, 56, t => {
    const u = t - 54, K = N.usta, E = N.ekip[1], s = 47; ortam(1.0); K.visible = E.visible = true; baslik(K, true); baslik(E, true); K.p.gozluk.visible = K.p.gozluk_cam.visible = true; K.koy(s, .1); K.govde({ y: -.012, basX: -.10, one: -.02 }); for (const i of [0, 1]) K.ayak(i, new V3((i ? -1 : 1) * .13, .10, i ? -.06 : .06), 0, (i ? -1 : 1) * .14);
    const g = new V3(.03, lerp(1.45, 1.66, ss(0, .7, u)), .37), gq = K.cihazTut(g, new V3(-.10, .02, -1)); K.el(1, K.J[8].clone().add(new V3(-.10, -.50, .10))); K.uygula(); K.updateMatrixWorld(true); N.gaz.visible = true; N.gaz.position.copy(K.localToWorld(g.clone())); N.gaz.quaternion.copy(K.quaternion).multiply(gq); N.gaz.scale.setScalar(1); ekranYaz(.2, false);
    E.koy(s + .7, 1.25); E.rotation.y -= 1.2; E.dur({ basY: .15, basX: 0 }); kisiIsigi(K, 7, .04); ISIK.baret.hac = 1.1; E.isik(1); kamera(yer(s - .62 + u * .04, .66, 1.80).add(elSarsinti(t, .5)), yer(s + .42, .06, 1.60), 40, 0, .14); S.odak = 1.12; S.acik = .014; S.sis = .045; ISIK.dolgu.color.set('#ffe4c4'); ISIK.dolgu.position.copy(yer(s + 1.6, -1.6, 2.4)); ISIK.dolgu.intensity = 5; ISIK.dolgu.hac = .15;
  }],
  // 10c. Makineye yol verir
  [56, 58, t => {
    const u = t - 56, K = N.usta, E = N.ekip[1], x = lerp(43, 35.5, u / 2); ortam(1.35, .16); S.uPoz = 1.15; K.visible = E.visible = true; baslik(K, true); K.p.gozluk.visible = K.p.gozluk_cam.visible = true; K.koy(34.2, -1.75); K.rotation.y -= 1.0; const el = new V3(-.42, 1.22 + .02 * Math.sin(t * 6), .22); K.govde({ y: -.012, basY: .55 }); for (const i of [0, 1]) K.ayak(i, new V3((i ? -1 : 1) * .13, .10, 0), 0, (i ? -1 : 1) * .14); K.el(1, el, { kutup: new V3(-.5, -.8, -.2) }); K.el(0, K.J[5].clone().add(new V3(.09, -.51, .09))); K.uygula(); E.koy(32.9, -1.80); E.rotation.y -= .9; E.dur({ basY: .5 }); K.isik(1); E.isik(1);
    lhdKoy(x, .75); lhdIsik(.8, t); kamera(yer(30.6, -.25, 1.5).add(elSarsinti(t, 1.6)), yer(35.5, -.62, 1.38), 46, 0, 0, .05); S.odak = 3.6; S.acik = .012; S.sis = .055; ISIK.dolgu.color.set('#ffe4c4'); ISIK.dolgu.position.copy(yer(31.6, -.6, 2.5)); ISIK.dolgu.intensity = 5; ISIK.dolgu.hac = .15;
  }],
  // 10d. Çıkışı bilir: hayat hattı ve sığınma odası
  [58, 60, t => {
    const u = t - 58, K = N.usta, s = 121.5 + u * HIZ; ortam(1.0); N.D.kapiIsik.material.color.setRGB(.25, 2.4, .9); K.visible = true; baslik(K, true); K.p.gozluk.visible = K.p.gozluk_cam.visible = true; K.koy(s, -1.55); K.yuru(faz(t), AD, { kol: { 0: 0, 1: 1 }, basX: -.02 }); const tut = kok(K, yer(s + .28, -2.10, 1.20)), i = tut.x > 0 ? 0 : 1, x = i ? -1 : 1; K.el(i, tut.add(new V3(-x * .05, .04, -.08)), { kutup: new V3(x * .6, -.8, -.2) }); if (i == 0) K.el(1, K.J[8].clone().add(new V3(-.10, -.50, .10))); K.uygula(); kisiIsigi(K, 55, .08); ISIK.dolgu.color.set('#50ffa0'); ISIK.dolgu.position.copy(yer(129.6, 0, 2.6)); ISIK.dolgu.intensity = 14; kamera(yer(s - 2.7, .1, 1.5).add(elSarsinti(t, .8)), yer(s + 3, -.85, 1.40), 42, 0, .10, .02); S.odak = 3.1; S.acik = .012; S.sis = .04; S.uBeyaz = 0; S.uKar = ss(1.8, 2, u);
  }],
  // 11. Kapanış
  [60, 69.01, t => {
    const u = t - 60, k = u / 9; N.kaya.visible = N.don.visible = N.toz.visible = false; S.hacim = false; S.uAO = 0; S.acik = 0; N.nokta.visible = N.ag.visible = true; U.uTaraR.value = 1e4; const a = lerp(-.62, -.30, k), m = new V3(74, -78, 0), r = lerp(480, 660, ss(0, 1, k)); kamera(new V3(m.x + Math.sin(a) * r, lerp(20, 62, k), m.z + Math.cos(a) * r), m, 38, 0, 0, .37 * ss(.05, .36, k));
    const son = ss(.12, .4, k); for (const p of [N.nokta, N.ag]) p.material.uniforms.uGuc.value = lerp(1.05, .62, son); N.nokta.material.uniforms.uPalet.value = 1; N.nokta.userData.k = 12; const A = N.ag.material.uniforms; A.uYakin.value = 60; A.uMerkez.value.copy(yer(33)); A.uDalga.value = u * 90; akis(t, .7); S.uKar = Math.max(1 - ss(0, .5, u), ss(8.2, 9, u)); S.uPar = .14; S.kapanis = true;
  }],
];
// Burun klipsini (tel ve yastıklarıyla) sarkık yerinden burnun üstüne taşır
function klipsYeri() {
  const k = N.ferdiA.m.klips; if (!k || k.userData.ok) return; k.userData.ok = 1; k.geometry.computeBoundingBox(); const B = k.geometry.boundingBox.clone(), c = B.getCenter(new V3()), g = new V3(0, .036, -.004).sub(c); B.expandByScalar(.011);
  for (const m of Object.values(N.ferdiA.m)) { const p = m.geometry.attributes.position, v = new V3(); for (let i = 0; i < p.count; i++) if (B.containsPoint(v.fromBufferAttribute(p, i)) && (m == k || v.distanceTo(c) < .026)) p.setXYZ(i, v.x + g.x, v.y + g.y, v.z + g.z); p.needsUpdate = true; }
}
function ekipYuru(t, s0) {
  const D = [[N.usta, 0, -.35, 0], [N.ekip[0], -1.2, .75, .27], [N.ekip[1], -2.1, -.75, .61], [N.ekip[2], -3.1, .45, .4]]; for (const [K, ds, x, f] of D) { K.visible = true; baslik(K, true); K.koy(s0 + ds, x); K.yuru(faz(t) + f, AD, { basY: Math.sin(t * .7 + f * 9) * .22 }).uygula(); K.isik(1); } N.usta.p.gozluk.visible = N.usta.p.gozluk_cam.visible = true; N.usta.gul = 1; kisiIsigi(N.usta, 80, .10); ISIK.dolgu.color.set('#ffe4c4'); ISIK.dolgu.position.copy(yer(s0 + 1.9, -.9, 2.1)); ISIK.dolgu.intensity = 7; ISIK.dolgu.hac = .05;
}
// Sınıf duvarındaki konu listesi: uygulama isteyenler öne çıkar
function konuListesi(u) {
  const b = Math.min(FW * .030, FH * .053), x = FW * .06, y0 = FH * .15, c = 1 - ss(5.0, 5.5, u), ay = ss(1.9, 2.5, u); cc.save(); cc.textBaseline = 'alphabetic'; if ('fontStretch' in cc) cc.fontStretch = 'semi-expanded'; cc.fillStyle = '#1b1712';
  cc.font = `600 ${b * 1.28}px ${YAZI}`; cc.globalAlpha = ss(.1, .6, u) * c; cc.fillText('Bir madencinin eğitimi', x, y0); KONULAR.forEach(([s, vr], i) => {
    const e = ss(.45 + i * .10, .95 + i * .10, u), Y = y0 + b * (2.0 + i * 1.42), g = vr ? ay : 0; cc.globalAlpha = e * c * (vr ? 1 : lerp(1, .38, ay)); cc.font = `${vr ? 600 : 450} ${b}px ${YAZI}`; if (g > 0) { const w = cc.measureText(s).width + b * .7, k = ss(2.0 + i * .10, 2.5 + i * .10, u); cc.fillStyle = '#d3e04a'; cc.fillRect(x - b * .35, Y - b * .92, w * k, b * 1.26); } cc.fillStyle = '#1b1712'; cc.fillText(s, x, Y + (1 - e) * b * .3);
  }); const k = ss(3.0, 3.6, u); cc.globalAlpha = k * c; cc.font = `450 ${b * .82}px ${YAZI}`; cc.fillText('Uygulama isteyen beşi gözlükle öğretilir.', x, y0 + b * (2.0 + 8 * 1.42 + .25)); cc.restore();
}
function adimlar(L, u) { // sağ üstte işaretlenen adımlar
  const b = Math.max(12, buyuk() * .42), x = FW * .06, y0 = FH * .16; cc.save(); cc.textBaseline = 'middle'; if ('fontStretch' in cc) cc.fontStretch = 'semi-expanded'; L.forEach(([s, a], i) => { const e = ss(.1 + i * .08, .5 + i * .08, u) * (1 - ss(4.1, 4.4, u)), k = ss(a, a + .25, u), y = y0 + i * b * 1.9; cc.globalAlpha = e * lerp(.55, 1, k); cc.strokeStyle = cc.fillStyle = k > .5 ? '#dcec6a' : '#f4efe4'; cc.lineWidth = b * .10; cc.beginPath(); cc.arc(x + b * .5, y, b * .5, 0, 7); cc.stroke(); if (k > 0) { cc.beginPath(); cc.moveTo(x + b * .26, y); cc.lineTo(x + b * .44, y + b * .20 * k); if (k > .5) cc.lineTo(x + b * lerp(.44, .76, (k - .5) * 2), y + b * lerp(.20, -.20, (k - .5) * 2)); cc.stroke(); } cc.fillStyle = '#f4efe4'; cc.font = `600 ${b}px ${YAZI}`; cc.shadowColor = 'rgba(0,0,0,.7)'; cc.shadowBlur = b * .5; cc.fillText(s, x + b * 1.4, y); cc.shadowBlur = 0; }); cc.restore();
}
const AR = rastgele(5), AKIS = Array.from({ length: 1500 }, () => [AR(), AR(), AR(), AR(), AR()]);
function akis(t, g) {
  const Y = N.yol, L = Y.reduce((a, y) => a + y.L, 0), p = new V3();
  AKIS.forEach(([a, b, c, d, e], i) => {
    let q = a * L, y; for (y of Y) { if (q < y.L) break; q -= y.L; } const kisi = i % 50 == 0 && y.tur == 'galeri', mak = i % 170 == 7 && y.tur == 'galeri', v = kisi ? 1.2 : mak ? 5 : 13;
    const s = (q + t * v) % y.L, n = y.lut.length - 1, f = s / y.L * n, k = Math.min(n - 1, Math.floor(f)); p.copy(y.lut[k]).lerp(y.lut[k + 1], f - k); p.y += (b - .5) * 2.4; p.z += (c - .5) * 2.4; const u = Math.min(1, s / 8, (y.L - s) / 8);
    kisi ? N.par.yaz(S.par++, p, 1.9 * g, 2.2 * g, .45 * g, 9) : mak ? N.par.yaz(S.par++, p, 2.4 * g, 1.0 * g, .2 * g, 11) : N.par.yaz(S.par++, p, .55 * g * u, .8 * g * u, .85 * g * u, 3.4);
  });
}

// alt/toplam: hareket bulanıklığı alt kareleri
function kareCiz(t, { yazi = true, alt = 0, toplam = 1, gren = null } = {}) {
  t = clamp(t, 0, SURE); sifirla(t); S.gren = gren; S.kapanis = false; const c = CEKIM.find(q => t >= q[0] && t < q[1]) || CEKIM.at(-1); c[2](t); bitirKare(t, yazi, alt, toplam);
}
function bitirKare(t, yazi, alt = 0, toplam = 1) {
  const px = FH * OL / (2 * Math.tan(THREE.MathUtils.degToRad(kam.fov) / 2)); for (const p of [N.nokta, N.ag, N.par, N.toz]) p.material.uniforms.uBoy.value = px * (p.userData.k || 1); N.toz.material.uniforms.uK.value.copy(kam.position); N.par.bitir(S.par); let g = 0;
  if (!alt) { cc.clearRect(0, 0, FW, FH); if (yazi) for (const y of YAZILAR) { const q = altyazi(t, y); if (S.murekkep == '#f4efe4') g = Math.max(g, q); } S.etiket.forEach(a => etiket(...a)); if (S.cizim) S.cizim(); S.golge = g; } else g = S.golge; S.uYaziG = g * .72; S.uYaziY = .12;
  if (S.kapanis && yazi) { const u = t - 60, s = 1 - ss(8.2, 9, u); if (!alt) { altyazi(t, { a: 61.2, b: 70, s: [MARKA.ad], orta: 1, y: .8, boy: Math.min(1.5, FW / FH), kalin: 600, alfa: s }); altyazi(t, { a: 62.2, b: 70, s: [MARKA.slogan], orta: 1, y: .885, boy: .56, alfa: s }); altyazi(t, { a: 63.2, b: 70, s: [MARKA.alt + '.  ' + MARKA.not], orta: 1, y: .955, boy: .28, alfa: .75 * s }); } S.uYaziG = ss(1.2, 2.4, u) * .8; S.uYaziY = .1; S.uAk = 1; }
  [N.usta, N.stajyer, ...N.ekip].forEach((K, i) => K.visible && K.yuzAyar(S.duT ?? t, i < 2 ? 0 : i)); goster(alt, toplam);
}
