// Müzik ve ses tasarımı: tamamı kodla üretilir, filmle aynı zaman çizelgesinde. Ölçü = 3 sn.
async function bestele(hz = 44100) {
  // Her ses kısa bir parçada ayrı işlenir (kuru + yankı kanalı), sonra toplanıp tek yankı ve kompresörden geçer.
  let C, out, yanki, gb; const r = rastgele(77), Q = [], hiss = new Float32Array(hz * 6).map(() => r() * 2 - 1);
  const sira = (t, sure, f) => Q.push([t, sure, f]);
  // f(baş, ...) çağrısını kuyruğa alır; n: süreyi veren fonksiyon
  const ert = (f, n) => (t, ...a) => sira(t, n(...a), b => f(b, ...a));
  const F = n => 440 * Math.pow(2, (n - 69) / 12);
  const zarf = (t, a, s, b, g) => { const q = C.createGain(); q.gain.setValueAtTime(0, t); q.gain.linearRampToValueAtTime(g, t + a); q.gain.setValueAtTime(g, t + a + s); q.gain.linearRampToValueAtTime(0, t + a + s + b); return q; };
  const bagla = (n, islak, kuru = 1, pan = 0) => { const p = C.createStereoPanner(); p.pan.value = pan; n.connect(p); if (kuru) { const k = C.createGain(); k.gain.value = kuru; p.connect(k); k.connect(out); } if (islak) { const w = C.createGain(); w.gain.value = islak; p.connect(w); w.connect(yanki); } };
  const osc = (tip, f, t, son_, hedef, det = 0) => { const o = C.createOscillator(); o.type = tip; o.frequency.setValueAtTime(f, t); o.detune.value = det; o.connect(hedef); o.start(t); o.stop(son_); return o; };
  const suz = (tip, f, q = .7) => { const b = C.createBiquadFilter(); b.type = tip; b.frequency.value = f; b.Q.value = q; return b; };
  const hisir = ert((t, sure, tip, f0, f1, q, g, a, b, islak = .4, kuru = 1, pan = 0) => { const s = C.createBufferSource(); s.buffer = gb; s.loop = true; const l = suz(tip, f0, q); l.frequency.setValueAtTime(f0, t); l.frequency.exponentialRampToValueAtTime(f1, t + sure); const z = zarf(t, a, Math.max(0, sure - a - b), b, g); s.connect(l); l.connect(z); bagla(z, islak, kuru, pan); s.start(t, r() * 4); s.stop(t + sure + .1); }, sure => sure + .2);
  const ped = ert((t, sure, no, g = .05, f0 = 300, f1 = 1400) => { g *= 1.9; for (const n of no) for (const d of [-7, 6]) { const l = suz('lowpass', f0, .6); l.frequency.setValueAtTime(f0, t); l.frequency.linearRampToValueAtTime(f1, t + sure * .8); const z = zarf(t, Math.min(1, sure * .3), sure * .55, sure * .45, g); osc('sawtooth', F(n), t, t + sure * 1.4, l, d); l.connect(z); bagla(z, .5, .7, d / 14); } }, sure => sure * 1.45);
  const tel = ert((t, n, g = .12, islak = .6, uz = 1.6, pan = 0) => { g *= 1.7; const z = C.createGain(); z.gain.setValueAtTime(0, t); z.gain.linearRampToValueAtTime(g, t + .006); z.gain.exponentialRampToValueAtTime(.0004, t + uz); osc('triangle', F(n), t, t + uz, z); const h = C.createGain(); h.gain.value = .28; osc('sine', F(n) * 2.003, t, t + uz, h); h.connect(z); bagla(z, islak, .8, pan); }, (n, g, w, uz = 1.6) => uz);
  const vur = ert((t, g = .8, f = 52, uz = 1.4) => { const z = C.createGain(); z.gain.setValueAtTime(0, t); z.gain.linearRampToValueAtTime(g, t + .005); z.gain.exponentialRampToValueAtTime(.001, t + uz); const o = osc('sine', f * 2.6, t, t + uz, z); o.frequency.exponentialRampToValueAtTime(f, t + .09); bagla(z, .25); }, (g, f, uz = 1.4) => uz);
  const bas = ert((t, sure, n, g = .2) => { g *= .36; const l = suz('lowpass', 170), z = zarf(t, .03, sure - .3, .25, g); osc('sawtooth', F(n), t, t + sure, l); osc('sine', F(n), t, t + sure, z); l.connect(z); bagla(z, .06); }, sure => sure + .1);
  const cat = (t, g = .3) => { hisir(t, .05, 'bandpass', 2300, 900, 3, g, .001, .04, .9); vur(t, g * .55, 95, .16); };
  const adim = (t, g = .1) => { hisir(t, .13, 'lowpass', 900, 220, .8, g, .006, .1, .45, 1, r() * .3 - .15); hisir(t + .05, .1, 'highpass', 2500, 4200, .6, g * .16, .01, .08, .4); };
  const damla = ert((t, g = .06) => { const z = C.createGain(); z.gain.setValueAtTime(0, t); z.gain.linearRampToValueAtTime(g, t + .003); z.gain.exponentialRampToValueAtTime(.0003, t + .14); const f = 900 + r() * 900, o = osc('sine', f, t, t + .16, z); o.frequency.exponentialRampToValueAtTime(f * 1.7, t + .1); bagla(z, 1.6, .5, r() * 1.4 - .7); }, () => .2);

  // Zemin: galerinin uğultusu
  hisir(0, 9, 'lowpass', 130, 210, .9, .30, 1.5, 1.2, .2); hisir(51, 9.4, 'lowpass', 150, 200, .9, .15, .6, 1.5, .2);
  for (const [a, b] of [[0, 9]]) sira(a, b + .4, a => { const z = zarf(a, 1.6, b - 3.2, 1.6, .075); osc('sine', F(26), a, a + b + .3, z); osc('sine', F(38), a, a + b + .3, z, 4); bagla(z, .3); });
  for (let t = .3; t < 6; t += .7 + r() * 1.3) damla(t, .08); cat(.75, .45); cat(1.13, .35); for (let t = .375; t < 6; t += .75) adim(t, .17);
  for (let t = 1.4; t < 5.6; t += 2.4) { hisir(t, 1, 'bandpass', 700, 1300, 1.1, .035, .4, .5, .2); hisir(t + 1.2, 1, 'bandpass', 1000, 450, 1.1, .045, .25, .7, .2); }
  ped(2.4, 3.6, [38, 45, 53], .028, 160, 520);
  // Tarama
  vur(6, .7, 44, 2); hisir(6, 3, 'bandpass', 260, 5200, 1.6, .16, 2.6, .35, .7); sira(6, 3.2, b => { const z = zarf(b, 2.8, .1, .2, .05), o = osc('sawtooth', F(38), b, b + 3.1, z); o.frequency.exponentialRampToValueAtTime(F(62), b + 3); bagla(z, .6, .5); });
  for (let i = 0; i < 46; i++) { const k = Math.pow(i / 46, .6); tel(6.2 + k * 2.8, [74, 77, 81, 86, 89][i % 5] + (i % 3 ? 0 : 12), .014 + k * .012, 1, .5, r() * 1.6 - .8); }

  const DM = [38, 50, 57, 62, 65], BB = [34, 50, 58, 62, 65], FA = [41, 48, 57, 60, 65], DO = [36, 48, 55, 64, 67], SOL = [43, 50, 58, 62, 67], LA = [33, 49, 57, 61, 64], RE = [38, 50, 57, 62, 66];
  const arp = (t, a, bitis, g, oct = 12) => { const d = [1, 2, 3, 4, 3, 2, 4, 3]; for (let i = 0; i < Math.round((bitis - t) / .375); i++) tel(t + i * .375, a[d[i % 8]] + oct, g * (i % 2 ? .7 : 1), .5, .9, i % 2 ? .35 : -.35); };
  const nabiz = (a, b, g) => { for (let t = a; t < b - .01; t += .75) vur(t, g, 50, .42); };
  const tikir = (a, b, g) => { for (let t = a, i = 0; t < b - .01; t += .1875, i++) hisir(t, .035, 'highpass', 7000, 9000, .6, g * [1, .35, .6, .35][i % 4], .001, .03, .12, 1, i % 2 ? .3 : -.3); };
  const gecis = t => { hisir(t - .35, .4, 'bandpass', 900, 5200, 1.8, .10, .33, .05, .6); vur(t, .55, 46, 1.1); };
  // Tüm maden
  vur(9, 1, 36, 3.2); hisir(9, 2.6, 'lowpass', 4000, 200, .7, .2, .01, 2.4, .8); [DM, BB].forEach((a, i) => { const t = 9 + i * 3; ped(t, 3, a.slice(1), .038 + i * .008, 500, 3000); bas(t, 3, a[0], .2); arp(t, a, t + 3, .05); }); [[11.25, 74], [12, 77], [13.5, 81]].forEach(([t, n]) => tel(t, n, .1, 1, 3)); hisir(13.6, 1.4, 'highpass', 500, 7000, .7, .10, 1.3, .06, .5);
  // Sınıf
  [[15, 70], [16.125, 74], [17.25, 77], [18, 69], [19.125, 72], [19.5, 77]].forEach(([t, n]) => { tel(t, n, .11, 1.1, 3.2); tel(t, n - 12, .05, 1, 3); }); ped(15, 5.6, [46, 53, 58], .014, 300, 800); for (let i = 0; i < 8; i++) tel(15.5 + i * .1, 98, .010, .4, .12); for (let i = 0; i < 5; i++) { tel(17.05 + i * .1, 86 + [0, 3, 5, 8, 12][i], .035, .7, .5); hisir(17.02 + i * .1, .09, 'bandpass', 1400, 2600, 2, .035, .01, .07, .2); } cat(19.95, .14);
  vur(21.15, .9, 38, 3); hisir(21.1, 2.8, 'bandpass', 300, 3800, 1.2, .14, 1.0, 1.4, .9); ped(21, 3, DM.slice(1), .034, 500, 2400); bas(21, 3, DM[0], .2); arp(21.375, DM, 24, .045);
  // Eğitim modülleri
  [BB, FA, DO, DM, BB, LA].forEach((a, i) => { const t = 24 + i * 3; ped(t, 3, a.slice(1), .024 + i * .002, 400, 1700); bas(t, 3, a[0], .19); arp(t, a, t + 3, .048); }); nabiz(24, 42, .42); tikir(24, 42, .042); [24, 28.5, 33, 37.5].forEach(gecis);
  for (let t = 26.25; t < 28.3; t += .3927) { tel(t, 95, .055, .5, .22); tel(t + .1, 95, .055, .5, .22); }
  cat(29.4, .22); cat(29.85, .30); hisir(30.0, .5, 'highpass', 2600, 1200, .7, .07, .02, .4, .3); for (const t of [30.4, 31.5, 32.3]) { hisir(t, .55, 'bandpass', 620, 1500, 1.6, .10, .2, .3, .25); hisir(t + .55, .5, 'bandpass', 1300, 420, 1.4, .09, .1, .35, .25); } hisir(28.5, 4.5, 'lowpass', 260, 420, .8, .10, .6, .5, .3);
  [33.4, 34.3].forEach(t => { tel(t, 86, .07, .5, .35); tel(t + .09, 93, .07, .5, .5); }); [35.4, 35.6].forEach(t => tel(t, 70, .12, .5, .3));
  hisir(37.5, 4.7, 'lowpass', 90, 260, 1.4, .60, 2, .5, .25); sira(37.5, 4.8, b => { const z = zarf(b, 2.2, 1.8, .6, .10), l = suz('lowpass', 260); osc('sawtooth', 41, b, b + 4.7, l); osc('square', 61.5, b, b + 4.7, l, 9); l.connect(z); bagla(z, .3); }); for (let t = 38.6; t < 41.6; t += .75) tel(t, 81, .035, .4, .22);
  // Yangın, donma, geri sarma
  vur(42, 1, 34, 3); for (let t = 42; t < 46.6; t += 1.5) sira(t, 1, t => { const z = zarf(t, .05, .55, .25, .03), l = suz('bandpass', 1000, 1.2), o = osc('sawtooth', 440, t, t + .95, l); o.frequency.linearRampToValueAtTime(620, t + .7); l.connect(z); bagla(z, 1, .5); }); for (let t = 42; t < 46.7; t += .75) { vur(t, .75, 46, .3); vur(t + .2, .5, 43, .3); }
  ped(42, 3.6, [38, 44, 51, 56], .038, 300, 2600); ped(43.5, 2.4, [50, 56, 63, 68], .030, 400, 3600); hisir(42, 4.8, 'lowpass', 220, 1100, .8, .32, 2, .08, .3); for (let t = 42.4; t < 46.7; t += .04 + r() * .14) hisir(t, .02, 'highpass', 2400, 3800, .7, .05 * r(), .001, .015, .3, 1, r() * 1.6 - .8); for (let t = 42; t < 46.7; t += .3) adim(t + .08, .13);
  tel(46.8, 93, .08, 1.6, 2.2); tel(46.8, 81, .06, 1.6, 2.2); hisir(48.6, 2.3, 'bandpass', 5200, 260, 1.4, .22, .4, .3, .5); sira(48.6, 2.4, b => { const z = zarf(b, .2, 1.8, .25, .06), o = osc('sawtooth', 1500, b, b + 2.3, z); o.frequency.exponentialRampToValueAtTime(70, b + 2.2); bagla(z, .5, .7); }); for (let i = 0; i < 20; i++) hisir(48.8 + 2 * Math.pow(i / 20, 1.25), .04, 'bandpass', 1900, 2600, 3, .1, .03, .008, .3);
  // İlk iş günü
  for (let i = 1; i < 13; i++) { const t = 51.55 + (i - 1) * .1875; cat(t, .30 * Math.pow(.88, i)); } vur(51, .6, 44, 1.6); [BB, FA, DO].forEach((a, i) => { const t = 51 + i * 3; ped(t, 3, a.slice(1), .038 + i * .005, 700, 2800 + i * 500); bas(t, 3, a[0], .2); arp(t, a, t + 3, .052 + i * .005); if (i) { nabiz(t, t + 3, .42); tikir(t, t + 3, .040); } });
  [[51, 74], [52.5, 77], [54, 81], [55.5, 79], [57, 76], [58.5, 79]].forEach(([t, n]) => tel(t, n, .12, 1, 3)); for (let t = 51.375; t < 54; t += .75) { adim(t, .12); adim(t + .2, .07); } tel(54.9, 86, .05, .5, .35); tel(55, 93, .05, .5, .5); hisir(56, 2, 'lowpass', 120, 330, 1.3, .5, .8, .7, .25); for (let t = 58.1; t < 60; t += .75) adim(t, .10); hisir(58.4, 1.6, 'highpass', 400, 6000, .7, .08, 1.5, .06, .5);
  // Kapanış
  vur(60, 1, 36, 4); [BB, DO, RE].forEach((a, i) => { const t = 60 + i * 3; ped(t, 3, a.slice(1), .046, 900, i == 2 ? 1500 : 3400); bas(t, 3, a[0], .21); if (i < 2) arp(t, a, t + 3, .055); }); [[60, 82], [61.5, 81], [63, 79], [64.5, 76], [66, 78], [67.2, 81]].forEach(([t, n]) => tel(t, n, .11, 1.1, 3.6)); vur(66, .8, 37, 3);

  // Parçaları işle
  const NN = Math.ceil(SURE * hz), top = [0, 1, 2, 3].map(() => new Float32Array(NN)), kova = new Map();
  for (const q of Q) { const k = q[1] > 5 ? 'u' + Math.floor(q[0] / 6) : Math.floor(q[0] / 1.5); (kova.get(k) || kova.set(k, []).get(k)).push(q); }
  const is = [...kova.values()], isle_ = async () => {
    for (let L; L = is.shift();) {
      const b0 = Math.floor(Math.min(...L.map(q => q[0])) * hz), n = Math.min(NN - b0, Math.ceil(Math.max(...L.map(q => q[0] + q[1])) * hz) - b0); C = new OfflineAudioContext(4, n, hz); C.destination.channelInterpretation = 'discrete';
      gb = C.createBuffer(1, hiss.length, hz); gb.copyToChannel(hiss, 0); const bir = C.createChannelMerger(4), bus = k => { const g = C.createGain(), a = C.createChannelSplitter(2); g.channelCount = 2; g.channelCountMode = 'explicit'; g.connect(a); a.connect(bir, 0, k); a.connect(bir, 1, k + 1); return g; };
      out = bus(0); yanki = bus(2); bir.connect(C.destination); for (const q of L) q[2](q[0] - b0 / hz);
      const s = await C.startRendering(); for (let k = 0; k < 4; k++) { const d = s.getChannelData(k), h = top[k]; for (let i = 0; i < n; i++) h[b0 + i] += d[i]; }
    }
  };
  await Promise.all([isle_(), isle_(), isle_(), isle_()]);
  // Son karışım
  const D = new OfflineAudioContext(2, NN, hz), kay = (a, h) => { const b = D.createBuffer(2, NN, hz); b.copyToChannel(top[a], 0); b.copyToChannel(top[a + 1], 1); const s = D.createBufferSource(); s.buffer = b; s.connect(h); s.start(); };
  const kom = D.createDynamicsCompressor(); kom.threshold.value = -16; kom.ratio.value = 3.2; kom.attack.value = .008; kom.release.value = .25;
  const son = D.createGain(); son.gain.setValueAtTime(.95, 0); son.gain.setValueAtTime(.95, SURE - 2.2); son.gain.linearRampToValueAtTime(0, SURE - .05); kom.connect(son); son.connect(D.destination);
  const ir = D.createBuffer(2, hz * 4, hz); for (let k = 0; k < 2; k++) { const d = ir.getChannelData(k); let l = 0; for (let i = 0; i < d.length; i++) { const x = i / d.length; l += ((r() * 2 - 1) - l) * lerp(.7, .12, x); d[i] = l * Math.pow(1 - x, 3.2); } }
  const cv = D.createConvolver(); cv.buffer = ir; cv.connect(kom); kay(0, kom); kay(2, cv);
  return D.startRendering();
}
