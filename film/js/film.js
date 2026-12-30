// Oynatıcı, serbest gezinti ve kayıt kipi
{
  const $ = i => document.getElementById(i), sorgu = new URLSearchParams(location.search), KAYIT = sorgu.has('kayit'), kutu_ = $('kare');
  let T = 0, calisiyor = false, son = 0, muzik = null, ses = null, AC = null, kazanc = null, sesli = true, bitti, t0 = 0, kip = 'afis', gorulen = 0, kirli = true;
  const bekle = ms => new Promise(r => setTimeout(r, ms));
  const ilerle = async k => { $('dolu').style.width = k * 100 + '%'; await bekle(0); };

  function yerlestir() {
    const w = innerWidth, h = innerHeight, a = kip == 'gez' ? w / h : clamp(w / h, .8, 2.2), W_ = Math.min(w, h * a), H_ = W_ / a, d = Math.min(devicePixelRatio || 1, 2, 1920 / W_);
    kutu_.style.width = W_ + 'px'; kutu_.style.height = H_ + 'px'; boyutla(W_ * d, H_ * d); kirli = true;
  }
  // --- Ses ---
  function sesDur() { if (ses) { try { ses.stop(); } catch { } ses = null; } }
  function sesCal() { sesDur(); if (!muzik || !AC) return; ses = AC.createBufferSource(); ses.buffer = muzik; ses.connect(kazanc); ses.start(0, Math.min(T, SURE - .01)); t0 = AC.currentTime - T; }
  function oynat() { if (!AC) try { AC = new AudioContext(); kazanc = AC.createGain(); kazanc.connect(AC.destination); } catch { } AC?.resume(); if (kazanc) kazanc.gain.value = sesli ? 1 : 0; if (T >= SURE - .05) T = 0; kip = 'film'; calisiyor = true; sesCal(); son = performance.now(); arayuz(); }
  function durdur() { calisiyor = false; sesDur(); arayuz(); }
  function git(t) { T = clamp(t, 0, SURE); kirli = true; if (calisiyor) sesCal(); arayuz(); }
  function arayuz() {
    document.body.dataset.kip = kip; $('oynat').textContent = calisiyor ? 'Duraklat' : T >= SURE - .05 ? 'Baştan izle' : 'Oynat'; $('ses').textContent = sesli ? 'Sesi kapat' : 'Sesi aç'; $('ses').setAttribute('aria-pressed', sesli);
  }
  // --- Serbest gezinti ---
  const G = { s: 20, x: 0, yaw: 0, pitch: 0, hiz: 0, tus: {}, bulut: 0, hedef: 0 }, DURAK = [
    [34, -1.42, 3.62, 'Havalandırma tüpü', 'Yırtık, ezik ve sarkmayı tanıma'], [53, .9, 4.5, 'Tavan saplaması', 'Gevşek plaka ve kavlak kontrolü'], [74, 0, 4.4, 'Çelik bağ', 'Tahkimat aralığını plana göre okuma'], [SAPMA_S, 2.6, 3.6, 'Plandan sapma', 'Kesit, proje çiziminden geniş'], [104, .4, .9, 'Yükleyici', 'Kör nokta ve yaklaşma mesafesi'], [129, 0, 1.5, 'Sığınma odası', 'Kapıyı bulma ve içeri girme sırası']];
  function gezKare(dt, t) {
    const k = G.tus, ile = (k.w || k.arrowup ? 1 : 0) - (k.s || k.arrowdown ? 1 : 0), yan = (k.d || k.arrowright ? 1 : 0) - (k.a || k.arrowleft ? 1 : 0), c = Math.cos(G.yaw), n = Math.sin(G.yaw), v = k.shift ? 6 : 3;
    G.hiz = lerp(G.hiz, ile || yan ? 1 : 0, 1 - Math.exp(-dt * 8)); G.s = clamp(G.s + (ile * c - yan * n) * v * dt, 5, 128); G.x = clamp(G.x + (ile * n + yan * c) * v * dt, -1.7, 1.7); if (Math.abs(G.s - 104) < 5.2 && Math.abs(G.x) < .1) G.x = lerp(G.x, -1.7, dt); G.bulut = lerp(G.bulut, G.hedef, 1 - Math.exp(-dt * 1.6));
    sifirla(t); const on = Math.abs(G.s - 104) < 4.8; if (on) G.x = Math.min(G.x, -1.25); ortam(1.15); const p = yer(G.s, G.x, 1.68 + Math.sin(t * 9) * .018 * G.hiz), f = yon(G.s), a = Math.atan2(f.z, f.x) + G.yaw, d = new V3(Math.cos(a) * Math.cos(G.pitch), Math.sin(G.pitch), Math.sin(a) * Math.cos(G.pitch));
    kamera(p, p.clone().add(d), 62); baretIsigi(p.clone().add(new V3(0, .15, 0)), p.clone().addScaledVector(d, 6), 34); N.D.kapiIsik.material.color.setRGB(.25, 2.4, .9);
    lhdKoy(104, .75); M_YUK().far.emissiveIntensity = 6; M_YUK().tepe.emissiveIntensity = 1; S.acik = .003; S.odak = 5; S.sis = .03; ISIK.baret.hac = .05;
    if (G.bulut > .003) { N.nokta.visible = true; U.uTaraM.value = p.x; U.uTaraR.value = Math.pow(G.bulut, 2) * 130; N.nokta.material.uniforms.uGuc.value = .75; N.nokta.material.uniforms.uSis.value = .02; }
    let yakin = null; for (const q of DURAK) { const m = Math.abs(q[0] - G.s); etiket_(yer(q[0], q[1], q[2]), q[3], ss(17, 11, m), { dx: .07, dy: .09 }); if (m < 8 && (!yakin || m < Math.abs(yakin[0] - G.s))) yakin = q; }
    $('durak').textContent = yakin ? yakin[3] + ': ' + yakin[4].toLocaleLowerCase('tr') + '.' : 'Galeri boyunca ilerleyin; eğitim noktaları yolda işaretli.';
    bitirKare(t, false);
  }
  function gez() { durdur(); kip = 'gez'; arayuz(); yerlestir(); kutu_.focus(); }
  function filme() { kip = 'film'; arayuz(); yerlestir(); }

  // --- Uyarlanır çözünürlük: düşük kare hızında çizim çözünürlüğünü azaltır ---
  let say = 0, top = 0;
  function uyarla(dt) { if (dt > .25) return; top += dt; if (++say < 45) return; const o = top / say; say = top = 0; if (o > 1 / 34 && OL > .45) { OL = Math.max(.45, OL * .82); boyutla(FW, FH); } }
  function dongu(n) {
    requestAnimationFrame(dongu); const dt = Math.min(.1, (n - son) / 1000), ham = (n - son) / 1000; son = n;
    if (kip == 'gez') { gezKare(dt, n / 1000); uyarla(ham); return; }
    if (kip == 'afis') { sifirla(53); const v = 53.1 + Math.sin(n / 5200) * .5; CEKIM.find(q => q[0] == 51)[2](v); S.uT = n / 1000; if (kam.aspect > 1.3) kam.projectionMatrix.elements[8] -= .22; S.uYaziG = .75; S.uYaziY = .15; bitirKare(53, false); return; }
    { const h = kutu_.clientHeight, y = document.body.classList.contains('uyanik') ? Math.max(0, $('film').offsetHeight + 24 - (innerHeight - h) / 2 - h * .09) / h : 0; if (Math.abs(y - YUKSEL) > .0005) { YUKSEL = lerp(YUKSEL, y, 1 - Math.exp(-dt * 12)); kirli = true; } }
    if (calisiyor) { T = ses ? AC.currentTime - t0 : T + dt; if (T >= SURE) { T = SURE; durdur(); } uyarla(ham); } else if (!kirli) return;
    kirli = false; kareCiz(T); $('cizgi').value = T; $('cizgi').style.setProperty('--k', T / SURE * 100 + '%'); const b = BOLUM.filter(q => q[0] <= T).at(-1); if ($('bolum').textContent != b[1]) $('bolum').textContent = b[1];
  }
  async function basla() {
    try {
      const tuval = $('gl'), gl = { canvas: tuval, antialias: false, alpha: false, powerPreference: 'high-performance', preserveDrawingBuffer: KAYIT }; rnd = new THREE.WebGLRenderer(gl); UC = $('yazi'); cc = UC.getContext('2d');
      await Promise.all([document.fonts.load('500 40px Archivo', 'Aağış'), document.fonts.load('600 40px Archivo', 'Aağış'), document.fonts.load('700 40px Archivo', 'Aağış')]).catch(() => { });
      await sahneKur(ilerle);
      if (KAYIT) { OL = 1; boyutla(+sorgu.get('w') || 1920, +sorgu.get('h') || 872); window.HAZIR = true; return; }
      yerlestir(); bitti = (async () => { const h = atob(MUZIK), b = new Uint8Array(h.length); for (let i = 0; i < h.length; i++) b[i] = h.charCodeAt(i); muzik = await new OfflineAudioContext(2, 1, 44100).decodeAudioData(b.buffer); })().catch(e => console.warn('müzik', e));
      const olc = performance.now(); for (const t of [3, 8, 13, 17, 23, 26, 29, 31, 35, 40, 43, 46, 52, 55, 57, 59, 65]) { kareCiz(t); await ilerle(.88 + t / 65 * .12); } console.info('derleme ms', Math.round(performance.now() - olc), 'toplam', Math.round(performance.now())); await ilerle(1);
      document.body.classList.add('hazir'); arayuz(); requestAnimationFrame(n => { son = n; dongu(n); });
    } catch (e) { console.error(e); $('durum').textContent = 'Film açılamadı. Tarayıcıda WebGL 2 ve donanım hızlandırma açık olmalı.'; }
  }
  // --- Olaylar ---
  $('basla').onclick = async () => { const b = $('basla'); if (b.disabled) return; try { AC = new AudioContext(); kazanc = AC.createGain(); kazanc.connect(AC.destination); AC.resume(); } catch { } if (!muzik) { b.disabled = true; b.textContent = 'Müzik hazırlanıyor'; await bitti; b.disabled = false; b.textContent = 'Filmi başlat'; } T = 0; oynat(); }; $('oynat').onclick = () => calisiyor ? durdur() : oynat(); $('ses').onclick = () => { sesli = !sesli; if (kazanc) kazanc.gain.value = sesli ? 1 : 0; arayuz(); };
  $('gez').onclick = $('gez2').onclick = gez; $('filme').onclick = filme; $('gorunum').onclick = () => { G.hedef = G.hedef ? 0 : 1; $('gorunum').textContent = G.hedef ? 'Kaya görünümü' : 'Nokta bulutu görünümü'; };
  $('tam').onclick = () => { (document.fullscreenElement ? document.exitFullscreen() : document.documentElement.requestFullscreen())?.catch?.(() => { }); };
  $('cizgi').oninput = e => git(+e.target.value); $('cizgi').max = SURE;
  const uyan = () => { document.body.classList.add('uyanik'); clearTimeout(gorulen); gorulen = setTimeout(() => document.body.classList.remove('uyanik'), 2200); };
  addEventListener('pointermove', uyan); addEventListener('pointerdown', uyan); addEventListener('focusin', uyan); addEventListener('resize', () => { if (!KAYIT && document.body.classList.contains('hazir')) yerlestir(); });
  addEventListener('keydown', e => {
    uyan(); const k = e.key.toLowerCase(); if (kip == 'gez') { G.tus[k] = 1; if (k.startsWith('arrow')) e.preventDefault(); if (k == 'escape') filme(); return; }
    if (kip == 'afis' && (k == ' ' || k == 'enter') && e.target.tagName != 'BUTTON') { e.preventDefault(); $('basla').click(); } if (kip != 'film') return; if (k == ' ' && e.target.tagName != 'BUTTON') { e.preventDefault(); calisiyor ? durdur() : oynat(); } if (e.target.id != 'cizgi') { if (k == 'arrowright') git(T + 5); if (k == 'arrowleft') git(T - 5); } if (k == 'f') $('tam').click(); if (k == 'm') $('ses').click();
  });
  addEventListener('keyup', e => { G.tus[e.key.toLowerCase()] = 0; }); addEventListener('blur', () => G.tus = {});
  let surukle = null; kutu_.addEventListener('pointerdown', e => { if (kip == 'gez') { surukle = [e.clientX, e.clientY]; kutu_.setPointerCapture(e.pointerId); } else if (kip == 'film') calisiyor ? durdur() : oynat(); });
  kutu_.addEventListener('pointermove', e => { if (!surukle) return; G.yaw -= (e.clientX - surukle[0]) * .0036; G.pitch = clamp(G.pitch + (e.clientY - surukle[1]) * .003, -1.1, 1.1); surukle = [e.clientX, e.clientY]; }); for (const o of ['pointerup', 'pointercancel']) kutu_.addEventListener(o, () => surukle = null);
  for (const [i, k] of [['ileri', 'w'], ['geri', 's']]) { $(i).onpointerdown = () => G.tus[k] = 1; for (const o of ['onpointerup', 'onpointerleave', 'onpointercancel']) $(i)[o] = () => G.tus[k] = 0; }
  document.addEventListener('visibilitychange', () => { if (document.hidden && calisiyor) durdur(); });
  basla();
}
