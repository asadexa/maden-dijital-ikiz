// Sahne grafiği, son işleme zinciri ve ekran üstü yazılar
let rnd, sahne, kam, ISIK = {}, N = {}, ORTAM = {}, UC, cc, FW = 1280, FH = 640, OL = 1; // FW,FH: film karesi (piksel)
const S = {}; // her karede sıfırlanan görüntü durumu

// --- Son işleme: HDR + derinlik -> temas gölgesi -> hacimsel ışık/duman -> alan derinliği -> parlama -> renk ---
const SON = {};
function hacimDokusu() { // döşenebilir 3B gürültü
  const n = 48, d = new Uint8Array(n ** 3), dn = (x, y, z, f) => { x *= f / n; y *= f / n; z *= f / n; const X = Math.floor(x), Y = Math.floor(y), Z = Math.floor(z), a = x - X, b = y - Y, c = z - Z, u = a * a * (3 - 2 * a), v = b * b * (3 - 2 * b), w = c * c * (3 - 2 * c), k = (i, j, l) => karma((X + i) % f, (Y + j) % f + f * 7, (Z + l) % f + f * 3); return lerp(lerp(lerp(k(0, 0, 0), k(1, 0, 0), u), lerp(k(0, 1, 0), k(1, 1, 0), u), v), lerp(lerp(k(0, 0, 1), k(1, 0, 1), u), lerp(k(0, 1, 1), k(1, 1, 1), u), v), w); };
  for (let z = 0, i = 0; z < n; z++) for (let y = 0; y < n; y++) for (let x = 0; x < n; x++, i++) d[i] = 255 * clamp(.5 + (dn(x, y, z, 4) * .5 + dn(x, y, z, 8) * .28 + dn(x, y, z, 16) * .22 - .5) * 1.7);
  const t = new THREE.Data3DTexture(d, n, n, n); t.format = THREE.RedFormat; t.wrapS = t.wrapT = t.wrapR = THREE.RepeatWrapping; t.minFilter = t.magFilter = THREE.LinearFilter; t.unpackAlignment = 1; t.needsUpdate = true; return t;
}
function sonIslemKur() {
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 3, -1, 0, -1, 3, 0], 3));
  SON.q = new THREE.Mesh(g); SON.q.frustumCulled = false; SON.s = new THREE.Scene(); SON.s.add(SON.q); SON.k = new THREE.Camera();
  const mat = (u, f) => new THREE.ShaderMaterial({ uniforms: Object.fromEntries(Object.entries(u).map(([k, v]) => [k, v && v.ortak ? v.ortak : { value: v }])), depthTest: false, depthWrite: false, vertexShader: 'varying vec2 v; void main(){ v=position.xy*.5+.5; gl_Position=vec4(position.xy,0.,1.); }', fragmentShader: 'varying vec2 v;' + f });
  const DER = 'uniform sampler2D z;\n#define T0(s,q) textureLod(s,q,0.)\n uniform mat4 uPI; float gur(vec2 p,float k){ vec3 q=fract(vec3(p.xyx)*.1031+k*.317); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); } vec3 yerG(vec2 q){ vec4 p=uPI*vec4(vec3(q,T0(z,q).r)*2.-1.,1.); return p.xyz/p.w; }', PI_ = SON.PI = { value: new THREE.Matrix4() }, VI = SON.VI = { value: new THREE.Matrix4() }, o = x => ({ ortak: x });
  SON.ao = mat({ z: null, uPI: o(PI_), en: 2, uJ: 0 }, DER + `uniform float en,uJ; void main(){ float d0=T0(z,v).r; if(d0>.99999){ gl_FragColor=vec4(1.); return; } vec3 p=yerG(v); vec2 px=1./vec2(textureSize(z,0)); vec3 a=yerG(v+vec2(px.x,0.))-p,a2=p-yerG(v-vec2(px.x,0.)),b=yerG(v+vec2(0.,px.y))-p,b2=p-yerG(v-vec2(0.,px.y)); vec3 n=normalize(cross(abs(a.z)<abs(a2.z)?a:a2,abs(b.z)<abs(b2.z)?b:b2));
    float r=.55, R=min(.16,r*.9/-p.z), f=gur(gl_FragCoord.xy,uJ), f2=gur(gl_FragCoord.yx+71.,uJ+.4), s=0.; for(int i=0;i<14;i++){ float k=(float(i)+f)/14., t=float(i)*2.39996+f2*6.28318; vec3 q=yerG(v+vec2(cos(t),sin(t)*en)*R*k)-p; float l=length(q); s+=max(0.,dot(n,q)/max(l,1e-4)-.12)*smoothstep(r*1.6,r*.3,l); } gl_FragColor=vec4(pow(max(0.,1.-s/14.*2.1),1.25)); }`);
  SON.hacim = mat({ z: null, uPI: o(PI_), uVI: o(VI), tG: null, uGM: new THREE.Matrix4(), uG3: hacimDokusu(), uSP: new V3(), uSD: new V3(), uSC: new V3(), uSA: 0, uEP: new V3(), uED: new V3(), uEC: new V3(), uEA: 0, uNP: new V3(), uNC: new V3(), uDP: new V3(), uDC: new V3(), uLP: o(U.uLP), uLI: o(U.uLI), uLC: o(U.uLC), uSis: .02, uDum: new THREE.Vector4(0, 0, 0, 0), uAtes: new THREE.Vector4(0, 0, 0, 0), uT: 0, uJ: 0, uZem: new V3(0, -140, 0) }, DER + `precision highp sampler3D;
    uniform mat4 uVI,uGM; uniform sampler2D tG; uniform sampler3D uG3; uniform vec3 uSP,uSD,uSC,uEP,uED,uEC,uNP,uNC,uDP,uDC,uLC,uLP[${LAMBA}]; uniform float uLI[${LAMBA}],uSA,uEA,uSis,uT,uJ; uniform vec4 uDum,uAtes; uniform vec3 uZem;
    float gol(vec3 p){ vec4 q=uGM*vec4(p,1.); q.xyz/=q.w; if(q.w<0.||q.x<0.||q.x>1.||q.y<0.||q.y>1.) return 1.; vec4 c=T0(tG,q.xy); float d=dot(c,vec4(1.,1./256.,1./65536.,1./16777216.)*(255./256.)); return step(q.z-.0012,d); }
    float faz(float c){ return .22+.78*pow(max(0.,.5+.5*c),5.)*1.6; }
    vec3 kon(vec3 p,vec3 P,vec3 D,vec3 C,float A,vec3 r){ vec3 l=p-P; float d=length(l); l/=d; float c=dot(l,D); float k=smoothstep(A,mix(A,1.,.75),c); return C*k*k/(pow(d,1.7)+.12)*faz(-dot(r,l)*-1.); }
    void main(){ vec3 e=yerG(v); float L=length(e); vec3 r=normalize((uVI*vec4(e,0.)).xyz), o=(uVI*vec4(0.,0.,0.,1.)).xyz; float M=min(L,46.); float j=gur(gl_FragCoord.xy,uJ); vec3 S=vec3(0.); float T=1., s0=.0;
      const int N=34; for(int i=0;i<N;i++){ float s1=M*pow((float(i)+1.)/float(N),1.6), h=s1-s0; float s=s0+h*j; s0=s1; vec3 p=o+r*s; float y=p.y-uZem.y;
        float n=T0(uG3,p*vec3(.11,.16,.13)+vec3(uT*.012,-uT*.006,0.)).r, sg=uSis*(.35+1.3*n*n*1.6), du=0.; vec3 em=vec3(0.);
        if(uDum.z>0.){ float ic=smoothstep(uDum.x+1.,uDum.x-9.,p.x+(n-.5)*7.)*smoothstep(uDum.y-3.,uDum.y+2.,p.x); if(ic>0.){ float n2=T0(uG3,p*vec3(.30,.42,.36)+vec3(-uT*.10,-uT*.035,uT*.02)).r, tb=mix(3.7,uDum.w,clamp((uDum.x-p.x)/38.,0.,1.)); du=ic*smoothstep(tb-.7,tb+1.1,y+(n-.5)*2.4+(n2-.5)*1.5)*(.25+1.5*n2*n2*2.)*uDum.z; } }
        if(uAtes.w>0.){ vec3 q=p-uAtes.xyz; float n3=T0(uG3,vec3(q.x*.34,q.y*.24-uT*.75,q.z*.34+3.)).r, n4=T0(uG3,vec3(q.x*.9,q.y*.55-uT*1.5,q.z*.9)).r; float a=1.-length(q.xz*vec2(.40,.58))-q.y*.30+(n3-.5)*1.5+(n4-.5)*.7; a=smoothstep(.02,.65,a)*step(0.,q.y+.3); em=mix(vec3(9.,1.5,.12),vec3(16.,7.5,1.5),a*a)*a*uAtes.w; }
        float sa=sg+du; if(sa>1e-5||em.x>0.){ vec3 l=vec3(0.); if(uSC.x>0.) l+=kon(p,uSP,uSD,uSC,uSA,r)*gol(p); if(uEC.x>0.) l+=kon(p,uEP,uED,uEC,uEA,r);
          vec3 d=uNP-p; l+=uNC/(dot(d,d)+.6)*.55; d=uDP-p; l+=uDC/(dot(d,d)+.5)*.5; int k=int(clamp(floor((p.x-5.)/10.+.5),1.,${LAMBA - 2}.)); for(int q=-1;q<=1;q++){ d=uLP[k+q]-p; l+=uLC*uLI[k+q]*4.2/(dot(d,d)+.22); }
          vec3 sc=l*(sg*.17+du*.13)+em*.35; float t=exp(-sa*h*(du>0.?1.:.55)); S+=T*sc*h; T*=t; if(T<.01) break; } }
      gl_FragColor=vec4(S,T); }`);
  SON.birles = mat({ t: null, a: null, h: null, z: null, uPI: o(PI_), uAO: 1, uHac: 1, px: new THREE.Vector2() }, DER + `uniform sampler2D t,a,h; uniform float uAO,uHac; uniform vec2 px; void main(){ vec3 c=T0(t,v).rgb; float d=-yerG(v).z; vec4 H=vec4(0.); float A=0.,W=1e-5; for(int i=-2;i<=2;i++) for(int j=-2;j<=2;j++){ vec2 q=v+vec2(i,j)*px; float w=exp(-abs(-yerG(q).z-d)/(d*.03+.05))+.001; H+=T0(h,q)*w; A+=T0(a,q).r*w; W+=w; } H/=W; A/=W; c*=mix(1.,A,uAO); if(uHac>.5) c=c*H.a+H.rgb; gl_FragColor=vec4(c,1.); }`);
  SON.alan = mat({ t: null, z: null, uPI: o(PI_), uOdak: 4, uAcik: 0, en: 2 }, DER + `uniform sampler2D t; uniform float uOdak,uAcik,en; float coc(vec2 q){ float d=-yerG(q).z; return clamp(uAcik*abs(1./uOdak-1./d)*(d<uOdak?1.15:1.),0.,.016); }
    void main(){ float c0=coc(v), d0=-yerG(v).z, m=max(c0,.0); for(int i=0;i<6;i++){ float a=float(i)*1.0472; m=max(m,coc(v+vec2(cos(a),sin(a)*en)*.009)*.95); } vec3 s=T0(t,v).rgb; if(m<.0006){ gl_FragColor=vec4(s,1.); return; } s=min(s,vec3(60.)); float W=1.; for(int i=1;i<44;i++){ float k=sqrt(float(i)/44.)*m, a=float(i)*2.39996; vec2 q=v+vec2(cos(a),sin(a)*en)*k; float c=coc(q), d=-yerG(q).z; float w=smoothstep(k-.0012,k+.0004,d>d0+.05?min(c,max(c0*1.5,.0005)):c); s+=min(T0(t,q).rgb,vec3(60.))*w; W+=w; } gl_FragColor=vec4(s/W,1.); }`);
  SON.in = mat({ t: null, p: new THREE.Vector2(), ilk: 0 }, `uniform sampler2D t; uniform vec2 p; uniform float ilk; vec3 a(float x,float y){ return min(texture2D(t,v+vec2(x,y)*p).rgb,vec3(40.)); }
    float w(vec3 c){ return ilk>.5?1./(1.+max(c.r,max(c.g,c.b))):1.; } void main(){ vec3 s=vec3(0.); float T=0.; for(int i=-1;i<=1;i+=2) for(int j=-1;j<=1;j+=2){ vec3 c=a(float(i),float(j)); float k=w(c); s+=c*k; T+=k; } vec3 c=a(0.,0.); float k=w(c)*2.; s+=c*k; T+=k; gl_FragColor=vec4(s/T,1.); }`);
  SON.yuk = mat({ t: null, b: null, p: new THREE.Vector2(), k: .7 }, `uniform sampler2D t,b; uniform vec2 p; uniform float k; void main(){ vec3 s=texture2D(t,v).rgb*4.; for(int i=-1;i<=1;i+=2){ s+=texture2D(t,v+vec2(i,0)*p).rgb*2.+texture2D(t,v+vec2(0,i)*p).rgb*2.; for(int j=-1;j<=1;j+=2) s+=texture2D(t,v+vec2(i,j)*p).rgb; } gl_FragColor=vec4(mix(texture2D(b,v).rgb,s/16.,k),1.); }`);
  SON.renk = mat({ t: null, b: null, uPar: .12, uPoz: 1, uKar: 0, uBeyaz: 0, uVin: 1, uGren: 1, uT: 0, uYaziG: 0, uYaziY: 0, uAk: 0, uDoy: 1, uSav: 0, uAg: 1 }, `uniform sampler2D t,b; uniform float uPar,uPoz,uKar,uBeyaz,uVin,uGren,uT,uYaziG,uYaziY,uAk,uDoy,uSav,uAg;
    float h(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031+fract(uT*.731)); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); }
    vec3 ton(vec3 x){ return clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0.,1.); }
    void main(){ vec2 q=v, c=v-.5; if(uSav>0.){ float r=floor(v.y*90.); q.x+=(h(vec2(r,floor(uT*24.)))-.5)*.02*uSav*step(.6,h(vec2(floor(v.y*14.),floor(uT*18.)))); }
      vec2 ca=c*dot(c,c)*(.0035+.03*uSav); vec3 x=vec3(texture2D(t,q-ca).r,texture2D(t,q).g,texture2D(t,q+ca).b); vec3 B=texture2D(b,q).rgb; x=mix(x,B,uPar)+B*uPar*.12;
      x*=uPoz; float l=dot(x,vec3(.2126,.7152,.0722)); x=max(vec3(0.),mix(vec3(l),x,uDoy)); x*=mix(1.,smoothstep(1.05,.2,length(c*vec2(1.,.85))),uVin*.7);
      x=mix(x,x*.12,uYaziG*smoothstep(.62,.0,abs(v.y-uYaziY)*1.6)*(uAk>.5?1.:smoothstep(1.05,.25,v.x)));
      x=ton(x); x=mix(x,x*vec3(.95,1.0,1.06),smoothstep(.35,.0,l)*.7*uVin); x=pow(x,vec3(1./2.2)); x+=(h(gl_FragCoord.xy)-.5)*.030*uGren*(1.-.5*x.g); x=mix(x,vec3(.93,.915,.88),uBeyaz); gl_FragColor=vec4(x*(1.-uKar)*uAg,1.); }`);
  SON.renkT = SON.renk.clone(); SON.renkT.blending = THREE.CustomBlending; SON.renkT.blendSrc = SON.renkT.blendDst = THREE.OneFactor; SON.renkT.transparent = true; SON.kopya = mat({ t: null }, 'uniform sampler2D t; void main(){ gl_FragColor=vec4(texture2D(t,v).rgb,1.); }');
}
function boyutla(w, h) {
  FW = Math.round(w); FH = Math.round(h); rnd.setSize(FW, FH, false); UC.width = FW; UC.height = FH;
  const w2 = Math.max(2, Math.round(FW * OL)), h2 = Math.max(2, Math.round(FH * OL)), HF = { type: THREE.HalfFloatType, magFilter: THREE.LinearFilter, minFilter: THREE.LinearFilter }, yar = OL < .8 ? 3 : 2, hd = k => new THREE.WebGLRenderTarget(Math.max(2, Math.round(w2 / k)), Math.max(2, Math.round(h2 / k)), { ...HF, depthBuffer: false });
  for (const k of ['ana', 'ra', 'rh', 'r1', 'r2', 'kare']) { SON[k]?.depthTexture?.dispose(); SON[k]?.dispose(); } SON.b?.forEach(x => x.dispose()); SON.c?.forEach(x => x.dispose());
  SON.ana = new THREE.WebGLRenderTarget(w2, h2, { ...HF, samples: OL < .8 ? 2 : 4 }); SON.ana.depthTexture = new THREE.DepthTexture(w2, h2, THREE.UnsignedIntType); SON.ra = hd(yar); SON.rh = hd(yar); SON.r1 = hd(1); SON.r2 = hd(1); SON.kare = null; SON.b = []; SON.c = [];
  for (let i = 1; i <= 7; i++) for (const k of ['b', 'c']) SON[k].push(hd(2 ** i));
}
function gecir(m, hedef) { SON.q.material = m; rnd.setRenderTarget(hedef); rnd.render(SON.s, SON.k); }
// alt/toplam: hareket bulanıklığı için alt kare sırası (canlıda 0/1)
function goster(alt = 0, toplam = 1) {
  const P0 = kam.projectionMatrix.elements; if (toplam > 1) { P0[8] += ((alt * .7549 % 1) - .5) * 2 / FW; P0[9] += ((alt * .5698 % 1) - .5) * 2 / FH; kam.projectionMatrixInverse.copy(kam.projectionMatrix).invert(); }
  rnd.setRenderTarget(SON.ana); rnd.render(sahne, kam); const z = SON.ana.depthTexture, e = FW / FH; SON.PI.value.copy(kam.projectionMatrixInverse); SON.VI.value.copy(kam.matrixWorld); let u;
  if (S.uAO > 0) { u = SON.ao.uniforms; u.z.value = z; u.en.value = e; u.uJ.value = alt * .618; gecir(SON.ao, SON.ra); }
  if (S.hacim) {
    u = SON.hacim.uniforms; u.z.value = z; u.uJ.value = (alt * .618 + (toplam > 1 ? 0 : S.uT * 7.3)) % 1; u.uT.value = S.duT ?? S.uT; u.uSis.value = S.sis; u.uDum.value.copy(S.duman); u.uAtes.value.copy(S.ates);
    const sp = (L, a, b) => { u[a + 'P'].value.copy(L.position); u[a + 'D'].value.copy(L.target.position).sub(L.position).normalize(); u[a + 'C'].value.set(L.color.r, L.color.g, L.color.b).multiplyScalar(L.intensity * (L.hac ?? 1)); u[a + 'A'].value = Math.cos(L.angle); }; sp(ISIK.baret, 'uS'); sp(ISIK.ek, 'uE'); u.tG.value = ISIK.baret.shadow.map?.texture || null; u.uGM.value.copy(ISIK.baret.shadow.matrix);
    for (const [L, a] of [[ISIK.nokta, 'uN'], [ISIK.dolgu, 'uD']]) { u[a + 'P'].value.copy(L.position); u[a + 'C'].value.set(L.color.r, L.color.g, L.color.b).multiplyScalar(L.intensity * (L.hac ?? 1)); } gecir(SON.hacim, SON.rh);
  }
  u = SON.birles.uniforms; u.t.value = SON.ana.texture; u.a.value = SON.ra.texture; u.h.value = SON.rh.texture; u.z.value = z; u.px.value.set(1 / SON.rh.width, 1 / SON.rh.height); u.uAO.value = S.uAO; u.uHac.value = S.hacim ? 1 : 0; let o = SON.ana; if (S.uAO > 0 || S.hacim) { gecir(SON.birles, SON.r1); o = SON.r1; }
  if (S.acik > 0) { u = SON.alan.uniforms; u.t.value = o.texture; u.z.value = z; u.uOdak.value = S.odak; u.uAcik.value = S.acik; u.en.value = e; gecir(SON.alan, SON.r2); o = SON.r2; }
  const ana = o; for (let i = 0; i < 7; i++) { u = SON.in.uniforms; u.t.value = o.texture; u.p.value.set(1 / o.width, 1 / o.height); u.ilk.value = i ? 0 : 1; gecir(SON.in, SON.b[i]); o = SON.b[i]; }
  for (let i = 5; i >= 0; i--) { u = SON.yuk.uniforms; u.t.value = o.texture; u.p.value.set(1 / o.width, 1 / o.height); u.b.value = SON.b[i].texture; u.k.value = .64; gecir(SON.yuk, SON.c[i]); o = SON.c[i]; }
  const m = toplam > 1 ? SON.renkT : SON.renk; u = m.uniforms; u.t.value = ana.texture; u.b.value = o.texture; for (const k of ['uPar', 'uPoz', 'uKar', 'uBeyaz', 'uVin', 'uGren', 'uYaziG', 'uYaziY', 'uAk', 'uDoy', 'uSav']) u[k].value = S[k]; u.uT.value = S.gren ?? S.uT; u.uAg.value = 1 / toplam;
  if (toplam == 1) return gecir(m, null);
  SON.kare ||= new THREE.WebGLRenderTarget(FW, FH, { type: THREE.HalfFloatType, depthBuffer: false }); rnd.autoClear = false; if (!alt) { rnd.setRenderTarget(SON.kare); rnd.setClearColor(0, 0); rnd.clear(); } gecir(m, SON.kare); rnd.autoClear = true; if (alt == toplam - 1) { SON.kopya.uniforms.t.value = SON.kare.texture; gecir(SON.kopya, null); }
}

// --- Kurulum ---
function ortamKur() { // yansımalar için iki küçük ışık dünyası: galeri ve stüdyo
  const pm = new THREE.PMREMGenerator(rnd), yap = (zem, L) => { const s = new THREE.Scene(); s.background = new THREE.Color(...zem); for (const [x, y, z, w, h, r, g, b] of L) { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ color: new THREE.Color(r, g, b), side: THREE.DoubleSide })); m.position.set(x, y, z); m.lookAt(0, 0, 0); s.add(m); } return pm.fromScene(s, .02).texture; };
  ORTAM.galeri = yap([.035, .030, .026], [[-6, 2.4, 0, .5, 1.6, 7, 5.4, 3.6], [6, 2.6, .5, .5, 1.6, 7, 5.4, 3.6], [0, -4, 0, 12, 12, .05, .04, .03], [0, 1, 7, 3, 2, .5, .42, .34], [1, 5, -3, 6, 1, .12, .10, .08]]);
  ORTAM.studyo = yap([.42, .41, .40], [[-4, 5, 4, 5, 2.4, 5, 5, 4.9], [5, 3, 2, 1.4, 5, 3.4, 3.4, 3.5], [-5, 1, -2, .8, 5, 2.6, 2.6, 2.6], [0, -5, 0, 14, 14, .55, .54, .52], [0, 7, -4, 9, 1.2, 4, 4, 4], [2, 1, 7, 2, .6, .05, .05, .05]]);
}
function lambaDeseni() { const n = 256, c = document.createElement('canvas'); c.width = c.height = n; const x = c.getContext('2d'), I = x.createImageData(n, n); for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) { const r = Math.hypot(i - n / 2, j - n / 2) / (n / 2), a = Math.atan2(j - n / 2, i - n / 2); let v = Math.exp(-Math.pow(r / .22, 2)) * .85 + Math.exp(-Math.pow(r / .62, 2)) * .34 + .05 * Math.exp(-Math.pow((r - .47) / .05, 2)) + .03 * Math.exp(-Math.pow((r - .7) / .04, 2)); v *= 1 + .05 * Math.sin(a * 6 + r * 9) + .04 * Math.sin(a * 3 + 1); v *= ss(1, .86, r); const k = (j * n + i) * 4; I.data[k] = 255 * clamp(v); I.data[k + 1] = 255 * clamp(v * .97); I.data[k + 2] = 255 * clamp(v * (.86 + .1 * r)); I.data[k + 3] = 255; } x.putImageData(I, 0, 0); const t = new THREE.CanvasTexture(c); t.minFilter = THREE.LinearFilter; t.generateMipmaps = false; return t; }
async function sahneKur(ilerle) {
  rnd.outputColorSpace = THREE.LinearSRGBColorSpace; rnd.toneMapping = THREE.NoToneMapping; rnd.shadowMap.enabled = true; rnd.shadowMap.type = THREE.PCFSoftShadowMap; rnd.setPixelRatio(1);
  sahne = new THREE.Scene(); sahne.background = new THREE.Color(0); sahne.fog = new THREE.FogExp2(0, .01); kam = new THREE.PerspectiveCamera(45, 2, .05, 3000); const bekle = () => new Promise(r => setTimeout(r, 0));
  U.uDetay.value = detayDokusu(); ortamKur(); await ilerle(.08); await bekle();
  const kg = galeriKur(); N.kaya = new THREE.Mesh(kg, isle(new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .9, envMapIntensity: .35 }), { kaya: true })); N.kaya.receiveShadow = true; N.kaya.frustumCulled = false; sahne.add(N.kaya); await ilerle(.26); await bekle();
  const { G, D } = donanimKur(kg); N.don = G; N.D = D; sahne.add(G); await ilerle(.36); await bekle();
  const h = noktalar(); galeriOrnekle(kg, 1150000, h);
  orguOrnekle(D.tup, 60000, [.95, .5, .1], h); orguOrnekle(D.boru, 12000, [.16, .42, .75], h); orguOrnekle(D.boru2, 8000, [.6, .64, .66], h); D.kablo.forEach((k, i) => orguOrnekle(k, 5000, i == 1 ? [.6, .15, .08] : [.25, .22, .2], h)); D.bag.forEach(b => orguOrnekle(b, 2600, [.62, .36, .2], h)); D.kapi.children.slice(0, 2).forEach((b, i) => orguOrnekle(b, 9000, i ? [.8, .76, .68] : [.4, .38, .35], h));
  N.nokta = noktaNesnesi(h, noktaMalzemesi()); sahne.add(N.nokta); await ilerle(.5); await bekle();
  const yol = agKur(), a = noktalar(); agOrnekle(yol, a); N.yol = yol; N.ag = noktaNesnesi(a, noktaMalzemesi()); N.ag.material.uniforms.uTaraAc.value = 0; sahne.add(N.ag); await ilerle(.64); await bekle();
  for (const y of yol) { y.lut = []; const n = Math.ceil(y.L / 2); for (let i = 0; i <= n; i++) y.lut.push(y.c.getPointAt(i / n)); } yol.push({ ad: 'galeri', L: BOY, r: 2.6, tur: 'galeri', lut: Array.from({ length: 76 }, (_, i) => yer(i * 2, 0, 2)) });
  // Işıklar (sayısı sabit; kapalıyken şiddet 0)
  const sp = (r, a, p, golge) => { const s = new THREE.SpotLight(r, 0, 90, a, p, 1.7); sahne.add(s, s.target); if (golge) { s.castShadow = true; s.map = lambaDeseni(); s.shadow.mapSize.set(2048, 2048); s.shadow.camera.near = .12; s.shadow.bias = -.0004; s.shadow.normalBias = .012; s.shadow.radius = 2.5; } return s; };
  ISIK.baret = sp('#ffe3bf', .52, .3, true); ISIK.ek = sp('#fff0d8', .5, .7, false); ISIK.nokta = new THREE.PointLight('#ff7a2a', 0, 60, 1.8); ISIK.dolgu = new THREE.PointLight('#ffffff', 0, 30, 1.8); ISIK.gok = new THREE.HemisphereLight('#ffffff', '#8a7a66', 0); sahne.add(ISIK.nokta, ISIK.dolgu, ISIK.gok);
  // Oyuncular (Blender modelleri)
  await yuzDokuYukle(); // Ana karakter: sınıfta da (N.stajyer) madende de (N.usta) aynı kişi
  N.usta = new Isci({ tulum: '#1c324f', yelek: '#e4511a', baret: '#e0a010' }, { gozluk: 1 }); await ilerle(.72); await bekle();
  N.stajyer = new Isci({ tulum: '#1c324f', yelek: '#e4511a', baret: '#e0a010' }); N.ekip = [['#1c324f', '#e4511a', '#e0a010', { gozluk: 1, maske: 1 }], ['#2c2f33', '#c3cf2a', '#ece7dc', { gozluk: 1, kulaklik: 1 }], ['#3a2f25', '#e4511a', '#b8301a', { maske: 1, kulaklik: 1 }]].map(([t, y, b, e]) => new Isci({ tulum: t, yelek: y, baret: b }, { ...e, yuz: 'yuz_b', ten: { '#e0a010': '#f0dccb', '#ece7dc': '#d9b79c', '#b8301a': '#c49a7c' }[b] }));
  sahne.add(N.usta, N.stajyer, ...N.ekip); N.gozluk = modelKur('gozluk', M_GOZLUK()); sahne.add(N.gozluk); N.elK = modelKur('elkumanda', M_GOZLUK()); sahne.add(N.elK); await ilerle(.8); await bekle();
  N.elC = modelKur('elcihaz', M_GOZLUK()); sahne.add(N.elC); N.gaz = modelKur('gazolcer', M_CIHAZ()); sahne.add(N.gaz); N.ferdi = modelKur('kurtarici', M_CIHAZ()); N.ferdiA = modelKur('kurtarici_acik', M_CIHAZ()); sahne.add(N.ferdi, N.ferdiA); N.lhd = modelKur('yukleyici', M_YUK()); sahne.add(N.lhd);
  { const c = document.createElement('canvas'); c.width = 512; c.height = 404; N.ekran = { c, x: c.getContext('2d'), t: new THREE.CanvasTexture(c), son: '' }; N.ekran.t.anisotropy = 4; const g = N.gaz.m.ekran.geometry; g.computeBoundingBox(); const b = g.boundingBox, p = g.attributes.position, uv = new Float32Array(p.count * 2); for (let i = 0; i < p.count; i++) { uv[i * 2] = (p.getX(i) - b.min.x) / (b.max.x - b.min.x); uv[i * 2 + 1] = (p.getY(i) - b.min.y) / (b.max.y - b.min.y); } g.setAttribute('uv', new THREE.BufferAttribute(uv, 2)); N.gaz.m.ekran.material = new THREE.MeshBasicMaterial({ map: N.ekran.t, color: new THREE.Color(1.9, 1.9, 1.9) }); }
  N.isin = new THREE.Mesh(new THREE.CylinderGeometry(.0016, .0016, 1, 8).rotateX(Math.PI / 2).translate(0, 0, .5), new THREE.MeshBasicMaterial({ color: new THREE.Color(1.2, 2.6, 1.6), transparent: true, opacity: .85, depthWrite: false })); sahne.add(N.isin);
  N.halka = new THREE.Mesh(new THREE.RingGeometry(.975, 1, 128).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending })); N.halka2 = new THREE.Mesh(new THREE.CircleGeometry(.975, 128).rotateX(-Math.PI / 2), N.halka.material.clone()); sahne.add(N.halka, N.halka2);
  N.isaret = new THREE.Mesh(new THREE.TorusGeometry(.19, .006, 10, 72), new THREE.MeshBasicMaterial()); sahne.add(N.isaret);
  N.zemin = new THREE.Mesh(new THREE.CircleGeometry(120, 96).rotateX(-Math.PI / 2), M('#cfcac0', .55, 0, {}, { ters: true })); N.zemin.receiveShadow = true; N.zemin.position.copy(yer(40, 0, .02)); sahne.add(N.zemin); N.toz = tozKur(); N.par = parilti(2600); sahne.add(N.toz, N.par);
  sonIslemKur(); await ilerle(.88);
}

// Her karede varsayılana dön
function sifirla(t) {
  Object.assign(S, { t, uT: t, duT: null, uPar: .10, uPoz: 1, uKar: 0, uBeyaz: 0, uVin: 1, uGren: 1, uYaziG: 0, uYaziY: 0, uAk: 0, uDoy: 1, uSav: 0, uAO: .85, hacim: true, sis: .035, odak: 4, acik: .010, murekkep: '#f4efe4', par: 0, etiket: [], cizim: null }); (S.duman ||= new THREE.Vector4()).set(0, 0, 0, 0); (S.ates ||= new THREE.Vector4()).set(0, 0, 0, 0);
  for (const o of [N.kaya, N.don]) o.visible = true; for (const o of [N.nokta, N.ag, N.usta, N.stajyer, ...N.ekip, N.gozluk, N.elK, N.elC, N.gaz, N.ferdi, N.ferdiA, N.lhd, N.isin, N.halka, N.halka2, N.isaret, N.zemin]) o.visible = false; N.toz.visible = true;
  for (const k of [N.usta, N.stajyer, ...N.ekip]) { k.isik(0); k.kutu.visible = true; k.bak[0] = k.bak[1] = 0; k.gul = 0; k.goz_kis = 0; } U.uLI.value.fill(0); U.uLC.value.setRGB(1, .8, .55); U.uTaraR.value = -1e3; U.uKureR.value = 1e5; U.uKenar.value.setRGB(1.1, 1.9, 1.25); U.uRetro.value = 0;
  sahne.background.setRGB(0, 0, 0); sahne.fog.color.setRGB(0, 0, 0); sahne.fog.density = .012; sahne.environment = ORTAM.galeri; for (const k of ['baret', 'ek', 'nokta', 'dolgu']) { ISIK[k].intensity = 0; ISIK[k].hac = 1; } ISIK.baret.angle = .62; ISIK.baret.color.set('#ffe3bf'); ISIK.ek.angle = .5; ISIK.gok.intensity = .02; ISIK.gok.color.set('#ffffff'); ISIK.dolgu.color.set('#ffffff');
  for (const p of [N.nokta, N.ag]) { const u = p.material.uniforms; u.uYayil.value = 1e5; u.uPalet.value = 0; u.uGuc.value = 1; u.uSis.value = 0; u.uSapma.value = 0; u.uDalga.value = -1; u.uYakin.value = 0; p.userData.k = 1; } N.nokta.material.uniforms.uTaraAc.value = 1;
  U.uKir.value = 1; N.D.kapiIsik.material.color.setRGB(.02, .05, .03); N.isaret.scale.setScalar(1); const c = M_CIHAZ(); c.alarm.emissiveIntensity = 0; const z = N.toz.material.uniforms; z.uIG.value = 0; z.uAn.value = 0; z.uYog.value = 1; z.uT.value = t; ortamGuc(1);
}
function ortamGuc(g) { for (const L of Object.values(_ortak)) for (const m of Object.values(L)) if (m.isMeshStandardMaterial) m.envMapIntensity = g * (m.ilkEnv ??= m.envMapIntensity); for (const k of [N.usta, N.stajyer, ...N.ekip]) for (const o of Object.values(k.p)) o.material.envMapIntensity = g * (o.material.ilkEnv ??= o.material.envMapIntensity); }
// kx, ky: mercek kaydırma; görüntüyü yazıya yer açacak yöne iter
function kamera(p, b, fov = 45, yatis = 0, kx = 0, ky = 0) {
  kam.position.copy(p); kam.up.set(0, 1, 0); kam.lookAt(b); kam.rotateZ(yatis); const a = FW / FH; S.odak = p.distanceTo(b);
  kam.aspect = a; kam.fov = a >= 1.6 ? fov : THREE.MathUtils.radToDeg(2 * Math.atan(Math.tan(THREE.MathUtils.degToRad(fov) / 2) * Math.pow(1.6 / a, .75))); kam.updateProjectionMatrix(); kam.projectionMatrix.elements[8] -= a > 1.3 ? kx : 0; kam.projectionMatrix.elements[9] -= ky; kam.projectionMatrixInverse.copy(kam.projectionMatrix).invert(); kam.updateMatrixWorld();
}
const elSarsinti = (t, g = 1) => new V3(Math.sin(t * 1.3) + .5 * Math.sin(t * 2.9 + 1), Math.sin(t * 1.7 + 2) + .5 * Math.sin(t * 3.7), Math.sin(t * 1.1 + 4) + .4 * Math.sin(t * 3.1)).multiplyScalar(.010 * g);
function baretIsigi(p, hedef, g) { const L = ISIK.baret; L.position.copy(p); L.target.position.copy(hedef); L.intensity = g * 1.25; L.hac = .42; const u = N.toz.material.uniforms; u.uIP.value.copy(p); u.uID.value.copy(hedef).sub(p).normalize(); u.uIG.value = g * .035; U.uRI.value.copy(p); U.uRetro.value = g * .010; }
function kisiIsigi(K, g, asagi = .10) { const [p, d] = K.lambaDunya(); d.y -= asagi - .2; d.normalize(); p.addScaledVector(d, .03); baretIsigi(p, p.clone().addScaledVector(d, 8), g); K.isik(g > 0 ? 1 : 0); }
function lambalar(f) { const A = U.uLI.value, c = U.uLC.value; for (let i = 0; i < LAMBA; i++) { A[i] = f(i); const m = N.D.lamba[i]; if (m) m.material.color.copy(c).multiplyScalar(.03 + A[i] * 9), m.visible = m.position.distanceTo(U.uKureM.value) < U.uKureR.value; } }

// --- Yazılar ---
let YUKSEL = 0; // oynatma çubuğu açıkken altyazıyı yukarı alır (kare yüksekliği oranı)
const YAZI = 'Archivo, "Segoe UI", Arial, sans-serif';
const buyuk = () => Math.min(FW * .052, FH * .1);
// y: {a,b,s:[satır], alt:[küçük satır], boy, renk, orta, y}
function altyazi(t, y) {
  const g = ss(y.a, y.a + .5, t) * (1 - ss(y.b - .35, y.b, t)); if (g <= 0) return 0;
  const b = buyuk() * (y.boy || 1), or = y.orta, x0 = or ? FW / 2 : FW * .06; cc.save(); cc.textBaseline = 'alphabetic'; cc.fillStyle = y.renk || S.murekkep; if ('fontStretch' in cc) cc.fontStretch = 'semi-expanded';
  const lh = b * 1.12, ab = b * .46, al = (y.alt || []).length * ab * 1.35, alt = ((y.y ?? .9) - YUKSEL) * FH - al - (y.s.length - 1) * lh; let k = 0;
  const yaz = (s, B, Y, kal) => { cc.font = `${kal} ${B}px ${YAZI}`; if ('letterSpacing' in cc) cc.letterSpacing = -B * .016 + 'px'; let x = or ? x0 - cc.measureText(s).width / 2 : x0; for (const q of s.split(' ')) { const e = ss(y.a + k * .07, y.a + k * .07 + .5, t), c = 1 - ss(y.b - .35, y.b, t); cc.globalAlpha = e * c * (y.alfa || 1); cc.fillText(q, x, Y + (1 - e) * B * .3); x += cc.measureText(q + ' ').width; k++; } };
  y.s.forEach((s, i) => yaz(s, b, alt + i * lh, y.kalin || 550)); (y.alt || []).forEach((s, i) => yaz(s, ab, alt + (y.s.length - 1) * lh + ab * 1.5 + i * ab * 1.35, 450)); cc.restore(); return g;
}
// Dünyadaki bir noktaya bağlı etiket: p konum, dx/dy ekran kayması (kare yüksekliği oranı)
function etiket(p, s, k, { dx = .1, dy = -.12, renk = '#f4efe4', boy = 1 } = {}) {
  if (k <= .01) return; const v = p.clone().project(kam); if (v.z > 1 || Math.abs(v.x) > 1.05 || Math.abs(v.y) > 1.05) return;
  const b = Math.max(12, buyuk() * .4) * boy; cc.font = `600 ${b}px ${YAZI}`; { const w = cc.measureText(s).width * 1.12 + b * 1.4, q = (v.x * .5 + .5) * FW + dx * FH; if (dx > 0 ? q + w > FW : q - w < 0) dx = -dx; } // kenara taşarsa öbür yana aç
  const x = (v.x * .5 + .5) * FW, y = (-v.y * .5 + .5) * FH, X = x + dx * FH * ss(0, .6, k), Y = y + dy * FH * ss(0, .6, k), r = b * .32;
  cc.save(); cc.globalAlpha = clamp(k * 1.5); cc.strokeStyle = cc.fillStyle = renk; cc.lineWidth = Math.max(1, b * .07); cc.beginPath(); cc.arc(x, y, r, 0, 7); cc.stroke(); cc.beginPath(); cc.arc(x, y, r * .35, 0, 7); cc.fill();
  const a = Math.atan2(Y - y, X - x); cc.beginPath(); cc.moveTo(x + Math.cos(a) * r, y + Math.sin(a) * r); cc.lineTo(X, Y); cc.lineTo(X + Math.sign(dx) * b * .8 * ss(.4, .8, k), Y); cc.stroke();
  cc.globalAlpha = ss(.5, 1, k); cc.font = `600 ${b}px ${YAZI}`; if ('fontStretch' in cc) cc.fontStretch = 'semi-expanded'; cc.textBaseline = 'middle'; cc.textAlign = dx > 0 ? 'left' : 'right'; cc.shadowColor = 'rgba(0,0,0,.7)'; cc.shadowBlur = b * .5; cc.fillText(s, X + Math.sign(dx) * b * 1.15, Y); cc.restore();
}
