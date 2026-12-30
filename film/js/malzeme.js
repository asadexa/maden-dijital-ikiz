// Malzemeler ve gölgelendiriciler. Tüm nesneler aynı ışık ve "kaya/nokta" geçişini paylaşır.
const LAMBA = 16;
const U = {
  uLP: { value: Array.from({ length: LAMBA }, (_, i) => yer(5 + i * 10, 0, 4.15)) },
  uLI: { value: new Float32Array(LAMBA) }, uLC: { value: new THREE.Color(1, .8, .55) },
  uTaraM: { value: 0 }, uTaraR: { value: 0 },                 // tarama: |x-M|<R içi noktaya döner
  uKureM: { value: new V3() }, uKureR: { value: 1e5 },        // küre: yalnız içi görünür (sınıf -> maden)
  uKenar: { value: new THREE.Color(1.2, 2.2, 1.6) }, uDetay: { value: null }, uRI: { value: new V3() }, uRK: { value: new V3() }, uRetro: { value: 0 }, uKir: { value: 1 },
};
const ISIK_GLSL = `
uniform vec3 uLP[${LAMBA}]; uniform float uLI[${LAMBA}]; uniform vec3 uLC;
uniform float uTaraM,uTaraR,uKureR; uniform vec3 uKureM,uKenar; varying vec3 vW;
float kes(){ return min(abs(vW.x-uTaraM)-uTaraR, uKureR-distance(vW,uKureM)); }`;
// Yüzey türleri: [renk, pürüz, normal]. vR dinlenme pozundaki konum; desenler figürle birlikte hareket eder.
const UCGEN = `vec3 u3=pow(abs(normalize(vWN)),vec3(4.)); u3/=u3.x+u3.y+u3.z;
#define UC(f) (texture2D(uDetay,vR.zy*(f))*u3.x+texture2D(uDetay,vR.xz*(f))*u3.y+texture2D(uDetay,vR.xy*(f))*u3.z)
vec4 d1=UC(2.3), d2=UC(9.), d3=UC(38.);`;
const DOKU_N = k => `{ vec2 e_=(d2.rg-.5)*${k[0]}+(d3.rg-.5)*${k[1]}; vec3 t_=normalize(cross(normal,vec3(.31,.95,.07))), b_=cross(normal,t_); normal=normalize(normal-t_*e_.x-b_*e_.y); }`;
const TUR = {
  yelek: [`{ float y=vR.y, x=abs(vR.x); float b=smoothstep(.0265,.025,abs(y-1.052)); b=max(b,smoothstep(.0265,.025,abs(y-1.222))); b=max(b,smoothstep(.0265,.025,abs(x-.118))*step(1.222,y)*step(y,1.50)); float k=max(smoothstep(.040,.0385,abs(y-1.052)),smoothstep(.040,.0385,abs(y-1.222))); k=max(k,smoothstep(.040,.0385,abs(x-.118))*step(1.222,y));
    bant_=b; float kir=smoothstep(.35,.8,d1.a)*.35+smoothstep(.5,.9,d2.b)*.2; diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.62,.72,.05),(k-b)*.9); diffuseColor.rgb=mix(diffuseColor.rgb*(.82+.3*d3.b),vec3(.12,.095,.07),kir*(1.-b*.5)); diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.46,.48,.48)*(.8+.3*d2.b),b); }`, 'roughnessFactor=mix(roughnessFactor,.34,bant_);', DOKU_N(['.35', '.30*(1.-bant_)'])],
  tulum: [`{ float x=abs(vR.x), y=vR.y; float s=(x-.3465)*.5736-(y-1.2015)*.8192; float b=smoothstep(.0245,.023,abs(y-.300))*step(x,.3); b=max(b,smoothstep(.0225,.021,abs(s-.115))*step(.30,x)*step(.9,y)); bant_=b;
    float kir=smoothstep(.55,.05,y)*.75*(.4+.8*d1.a)+smoothstep(.45,.85,d1.a)*.30; diffuseColor.rgb*=.72+.5*d3.b; diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.13,.10,.072),clamp(kir,0.,.85)*(1.-b*.4)); diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.46,.48,.48)*(.8+.3*d2.b),b); }`, 'roughnessFactor=mix(roughnessFactor,.34,bant_);', DOKU_N(['.30', '.55*(1.-bant_)'])],
  deri: [`{ float sk=smoothstep(1.625,1.585,vR.y)*smoothstep(-.02,.03,vR.z)*smoothstep(1.51,1.55,vR.y); diffuseColor.rgb*=.86+.22*d2.b; diffuseColor.rgb=mix(diffuseColor.rgb,diffuseColor.rgb*vec3(1.10,.82,.78),smoothstep(.4,.7,d1.a)*.5); diffuseColor.rgb*=mix(vec3(1.),vec3(.58,.55,.55)*(.8+.4*d3.b),sk*.8); float kr=smoothstep(.55,.85,d1.b)*.45; diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.10,.08,.065),kr*.6); }`, 'roughnessFactor*=.85+.3*d3.b;', DOKU_N(['.10', '.16'])],
  yuz: [`{ if(vR.y<1.505&&length(vec2(vR.x,vR.z+.013))>.061) discard; float sk=smoothstep(1.615,1.580,vR.y)*smoothstep(.0,.045,vR.z)*smoothstep(1.500,1.535,vR.y); float kr=smoothstep(.42,.78,d1.b*.6+d2.a*.5); diffuseColor.rgb*=mix(vec3(1.),vec3(.80,.78,.78),sk*(.35+.65*d3.b)); diffuseColor.rgb=mix(diffuseColor.rgb,diffuseColor.rgb*vec3(.42,.37,.33),kr*uKir*.75); }`, 'roughnessFactor*=.86+.28*d3.b;', DOKU_N(['.05', '.13'])],
  goz: [`{ vec2 e=vec2(abs(vR.x)-.0305,vR.y-1.6568); float r=length(e); diffuseColor.rgb=mix(diffuseColor.rgb*vec3(.92,.86,.82),mix(vec3(.11,.055,.025),vec3(.23,.13,.06),smoothstep(.0028,.0050,r)),smoothstep(.0062,.0056,r)*step(0.,vR.z)); diffuseColor.rgb*=smoothstep(.0020,.0027,r)*.97+.03; diffuseColor.rgb*=1.-.3*smoothstep(.001,.007,e.y); }`, '', ''],
  sac: [`diffuseColor.rgb*=.55+.9*texture2D(uDetay,vec2(vR.x*26.,vR.z*3.+vR.y*2.)).b;`, '', DOKU_N(['.25', '.5'])],
  eldiven: [`{ diffuseColor.rgb*=.62+.55*d3.b; diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.10,.08,.06),smoothstep(.35,.85,d2.b)*.40+smoothstep(.45,.8,d1.a)*.3); }`, 'roughnessFactor*=.8+.3*d2.b;', DOKU_N(['.40', '.45'])],
  boya: [`{ float a=smoothstep(.70,.80,d2.b)*smoothstep(.45,.7,d1.a); diffuseColor.rgb*=.85+.2*d1.a; diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.10,.085,.07),a*.75+smoothstep(.45,.95,d1.b)*.35); }`, 'roughnessFactor=mix(roughnessFactor,.85,smoothstep(.4,.9,d1.b)*.6);', DOKU_N(['.06', '.05'])],
  plastik: ['', 'roughnessFactor*=.92+.16*d2.b;', DOKU_N(['0.', '.035'])],
  lastik: [`diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.13,.105,.08),smoothstep(.3,.8,d1.a)*.6+d2.b*.15);`, '', DOKU_N(['.15', '.2'])],
};
// Bir MeshStandardMaterial'a galeri lambalarını ve geçişleri ekler
// tur: kaya | yelek | tulum | deri | kumas | boya ... ; ao: tepe verisinde ortam gölgesi var
function isle(m, { kaya = false, ters = false, muaf = false, tur = '', ao = false, yuz = null, goz = false } = {}) {
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, U, yuz || {});
    if (yuz) s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nuniform float uKirp,uGul; uniform vec2 uBak; uniform vec3 uGozM; ' + (goz ? '' : 'attribute vec3 d1,d2;'))
      .replace('#include <begin_vertex>', '#include <begin_vertex>\n' + (goz ? 'vec3 gm_=vec3(sign(position.x)*uGozM.x,uGozM.yz), g_=transformed-gm_; float c1=cos(uBak.x),s1=sin(uBak.x),c2=cos(uBak.y),s2=sin(uBak.y); g_=vec3(g_.x,c2*g_.y+s2*g_.z,-s2*g_.y+c2*g_.z); g_=vec3(c1*g_.x+s1*g_.z,g_.y,-s1*g_.x+c1*g_.z); transformed=gm_+g_;' : 'transformed+=(d1*uKirp+d2*uGul)*.04;'));
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vW; varying vec3 vWN;')
      .replace('#include <project_vertex>', `#include <project_vertex>
      vec4 w_=vec4(transformed,1.);
      #ifdef USE_INSTANCING
        w_=instanceMatrix*w_;
      #endif
      vW=(modelMatrix*w_).xyz; vWN=normal; vR=position; ${ao ? 'vAO=ao;' : ''}`).replace('#include <common>', `#include <common>\nvarying vec3 vR; ${ao ? 'attribute float ao; varying float vAO;' : ''}`);
    let f = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vWN,vR; ' + (ao ? 'varying float vAO;' : '') + ISIK_GLSL + '\nuniform sampler2D uDetay; uniform vec3 uRI,uRK; uniform float uRetro,uKir; float bant_=0.;')
      .replace('#include <clipping_planes_fragment>', muaf ? '' : ters ? 'float k_=-kes(); if(k_<0.) discard;' : 'float k_=kes(); if(k_<0.) discard;')
      .replace('#include <emissivemap_fragment>', muaf ? '' : '#include <emissivemap_fragment>\n totalEmissiveRadiance+=uKenar*(exp(-k_*9.)+.12*exp(-k_*1.2));')
      .replace('#include <lights_fragment_end>', `
      { int n=int(clamp(floor((vW.x-5.)/10.+.5),1.,${LAMBA - 2}.)); IncidentLight il;
        for(int i=-1;i<=1;i++){ float g=uLI[n+i]; if(g>.001){ vec3 d=uLP[n+i]-vW; float q=dot(d,d); il.direction=normalize((viewMatrix*vec4(d,0.)).xyz);
          il.color=uLC*g*9./(q+.35)*(1.-smoothstep(90.,230.,q)); il.visible=true;
          RE_Direct(il,geometryPosition,geometryNormal,geometryViewDir,geometryClearcoatNormal,material,reflectedLight); } } }
      ${ao ? 'reflectedLight.indirectDiffuse*=vAO*vAO; reflectedLight.indirectSpecular*=vAO; reflectedLight.directDiffuse*=mix(.55,1.,vAO); reflectedLight.directSpecular*=mix(.3,1.,vAO);' : ''}
      ${tur == 'yuz' ? 'float fr_=pow(1.-saturate(dot(geometryNormal,geometryViewDir)),2.5); reflectedLight.directDiffuse*=vec3(1.)+fr_*vec3(.55,.14,.05); reflectedLight.indirectDiffuse*=vec3(1.10,.98,.94);' : ''}
      ${tur == 'yelek' || tur == 'tulum' ? 'if(bant_>0.){ vec3 l_=normalize(uRI-vW), c_=normalize(cameraPosition-vW); float r_=pow(max(dot(l_,c_),0.),24.); reflectedLight.directDiffuse+=bant_*vec3(.9,.95,1.)*uRetro*(r_*1.6+.05)*(.75+.25*sin(vR.x*2600.)*sin(vR.y*2600.)); }' : ''}
      #include <lights_fragment_end>`);
    if (TUR[tur]) f = f.replace('#include <color_fragment>', '#include <color_fragment>\n' + UCGEN + TUR[tur][0]).replace('#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\n' + TUR[tur][1]).replace('#include <normal_fragment_maps>', '#include <normal_fragment_maps>\n' + TUR[tur][2]);
    if (kaya) f = f.replace('#include <color_fragment>', `#include <color_fragment>
      vec3 nw=normalize(vWN), b3=pow(abs(nw),vec3(3.)); b3/=b3.x+b3.y+b3.z;
      vec4 tx=texture2D(uDetay,vW.zy*.42), ty=texture2D(uDetay,vW.xz*.42), tz=texture2D(uDetay,vW.xy*.42);
      vec4 ux=texture2D(uDetay,vW.zy*1.9), uy=texture2D(uDetay,vW.xz*1.9), uz=texture2D(uDetay,vW.xy*1.9);
      float yuk=tx.b*b3.x+ty.b*b3.y+tz.b*b3.z, ince=ux.b*b3.x+uy.b*b3.y+uz.b*b3.z;
      vec3 eg=vec3(0.,tx.g-.5,tx.r-.5)*b3.x+vec3(ty.r-.5,0.,ty.g-.5)*b3.y+vec3(tz.r-.5,tz.g-.5,0.)*b3.z;
      eg+=.55*(vec3(0.,ux.g-.5,ux.r-.5)*b3.x+vec3(uy.r-.5,0.,uy.g-.5)*b3.y+vec3(uz.r-.5,uz.g-.5,0.)*b3.z);
      float leke=texture2D(uDetay,vW.xz*.045).a, zem=smoothstep(.6,.9,nw.y);
      float su=zem*smoothstep(.52,.6,leke), nem=max(su,(1.-zem)*smoothstep(.5,.75,texture2D(uDetay,vec2(vW.x*.06,vW.y*.02)).a)*.55);
      diffuseColor.rgb*=(.45+.85*yuk)*(.6+.6*ince)*mix(1.,.45,nem);`)
      .replace('#include <roughnessmap_fragment>', 'float roughnessFactor=mix(mix(.92,.42,nem),.07,su);')
      .replace('#include <normal_fragment_maps>', 'normal=normalize((viewMatrix*vec4(normalize(mix(nw-eg*2.1,vec3(0.,1.,0.)-eg*.03,su)),0.)).xyz);');
    s.fragmentShader = f;
  };
  m.customProgramCacheKey = () => 'm' + kaya + ters + muaf + tur + ao + !!yuz + goz;
  return m;
}
let MUAF = false; // oyuncular kurulurken true: taramadan ve küreden etkilenmezler
const M = (renk, ruf = .7, met = 0, ek = {}, sec = { muaf: MUAF }) => isle(new THREE.MeshStandardMaterial({ color: renk, roughness: ruf, metalness: met, ...ek }), sec);

// Nokta bulutu
function noktaMalzemesi() {
  return new THREE.ShaderMaterial({
    uniforms: { ...Object.fromEntries(Object.entries({ uBoy: 900, uYayil: 1e5, uPalet: 0, uGuc: 1, uSis: 0, uSapma: 0, uYakin: 0, uTaraAc: 1, uT: 0, uDalga: -1 }).map(([k, v]) => [k, { value: v }])), uMerkez: { value: new V3() }, uTaraM: U.uTaraM, uTaraR: U.uTaraR, uKenar: U.uKenar },
    vertexShader: `attribute vec3 renk; attribute vec2 oz; uniform float uBoy,uYayil,uPalet,uGuc,uSis,uSapma,uTaraM,uTaraR,uTaraAc,uT,uDalga,uYakin; uniform vec3 uMerkez,uKenar; varying vec3 vC;
    vec3 derin(float y){ float k=clamp(-y/200.,0.,1.)*4.; vec3 a=vec3(.86,.40,.16),b=vec3(.95,.62,.30),c=vec3(.16,.62,.42),d=vec3(.10,.42,.62),e=vec3(.13,.25,.80);
      return k<1.?mix(a,b,k):k<2.?mix(b,c,k-1.):k<3.?mix(c,d,k-2.):mix(d,e,k-3.); }
    void main(){
      vec3 p=position; float u=distance(p,uMerkez), kenar=0.;
      bool yok=u>uYayil;
      if(uTaraAc>.5){ float t=uTaraR-abs(p.x-uTaraM); if(t<0.) yok=true; kenar=exp(-max(t,0.)*.9);
        float s=exp(-max(t,0.)*1.6); p+=(fract(sin(p*91.7+p.yzx*37.3)*4375.5)-.5)*s*.5; }
      float on=exp(-max(uYayil-u,0.)/(6.+uYayil*.05));
      vec4 mv=modelViewMatrix*vec4(p,1.); gl_Position=projectionMatrix*mv;
      float px=oz.x*uBoy/max(.05,-mv.z), k=1.; if(px<1.4){ k=max(.12,px/1.4); px=1.4; } gl_PointSize=min(px,14.); if(uYakin>0.){ k*=smoothstep(uYakin*.25,uYakin,-mv.z); gl_PointSize=min(gl_PointSize,4.); if(k<.03) yok=true; }
      vec3 c=mix(renk,derin(p.y)*(.35+1.1*dot(renk,vec3(.4))),uPalet);
      c=mix(c*(uSapma>0.?mix(1.,.55,uSapma):1.),vec3(3.2,.42,.10),uSapma*smoothstep(.72,1.35,oz.y));
      c+=uKenar*(kenar*1.2+(uYayil<9e4?on*.07:0.));
      if(uDalga>0.){ float w=exp(-abs(u-uDalga)/9.); c+=uKenar*w*.5; }
      vC=c*k*uGuc*exp(-uSis*-mv.z); if(yok) gl_Position=vec4(2.,2.,2.,1.);
    }`,
    fragmentShader: `varying vec3 vC; void main(){ vec2 q=gl_PointCoord-.5; if(dot(q,q)>.25) discard; gl_FragColor=vec4(vC,1.); }`,
  });
}
function noktaNesnesi(N, mat) {
  const g = new THREE.BufferGeometry(), oz = new Float32Array(N.b.length * 2);
  for (let i = 0; i < N.b.length; i++) { oz[i * 2] = N.b[i]; oz[i * 2 + 1] = N.s[i]; }
  g.setAttribute('position', new THREE.Float32BufferAttribute(N.p, 3)); g.setAttribute('renk', new THREE.Float32BufferAttribute(N.c, 3)); g.setAttribute('oz', new THREE.BufferAttribute(oz, 2));
  const o = new THREE.Points(g, mat); o.frustumCulled = false; return o;
}

// Yumuşak ışık noktaları (lamba haleleri, akış, ekip). Konum/renk/boy her karede yazılır.
function parilti(n) {
  const g = new THREE.BufferGeometry(); for (const [k, b] of [['position', 3], ['renk', 3], ['boy', 1]]) g.setAttribute(k, new THREE.BufferAttribute(new Float32Array(n * b), b).setUsage(THREE.DynamicDrawUsage));
  const o = new THREE.Points(g, new THREE.ShaderMaterial({
    uniforms: { uBoy: { value: 900 } }, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
    vertexShader: 'attribute vec3 renk; attribute float boy; uniform float uBoy; varying vec3 vC; void main(){ vC=renk; vec4 m=modelViewMatrix*vec4(position,1.); gl_Position=projectionMatrix*m; gl_PointSize=clamp(boy*uBoy/max(.1,-m.z),0.,700.); if(boy<=0.) gl_Position=vec4(2.); }',
    fragmentShader: 'varying vec3 vC; void main(){ float d=length(gl_PointCoord-.5)*2.; float a=max(0.,1.-d); gl_FragColor=vec4(vC*(a*a*a+.6*smoothstep(.22,.1,d)),1.); }'
  })); o.frustumCulled = false; o.userData.n = n;
  o.yaz = (i, p, r, gg, b, s) => { const a = g.attributes; a.position.setXYZ(i, p.x, p.y, p.z); a.renk.setXYZ(i, r, gg, b); a.boy.setX(i, s); };
  o.bitir = k => { g.setDrawRange(0, k); for (const a in g.attributes) g.attributes[a].needsUpdate = true; };
  return o;
}
// Havadaki toz: kamera çevresinde sarmalanan parçacıklar, baret ışığında parlar
function tozKur() {
  const n = 5200, p = []; for (let i = 0; i < n; i++) p.push(R(), R(), R());
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3));
  const o = new THREE.Points(g, new THREE.ShaderMaterial({
    uniforms: { uT: { value: 0 }, uBoy: { value: 900 }, uK: { value: new V3() }, uIP: { value: new V3() }, uID: { value: new V3(1, 0, 0) }, uIG: { value: 0 }, uAn: { value: 0 }, uYog: { value: 1 } },
    transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
    vertexShader: `uniform float uT,uBoy,uIG,uAn,uYog; uniform vec3 uK,uIP,uID; varying float vA; void main(){
      vec3 b=vec3(13.,5.,7.), q=position*b+vec3(uT*.12,sin(uT*.3+position.x*40.)*.15-uT*.03,cos(uT*.23+position.z*50.)*.2);
      vec3 w=mod(q-uK+b*.5,b)+uK-b*.5; vec4 m=viewMatrix*vec4(w,1.); gl_Position=projectionMatrix*m; float z=-m.z;
      vec3 d=w-uIP; float r=length(d), c=smoothstep(.86,.985,dot(d/r,uID));
      vA=.6*uYog*(uAn+uIG*c/(1.+r*r*.12))*smoothstep(.25,.9,z)*smoothstep(6.5,3.,z)*(.3+.7*fract(position.x*77.)); float q_=(.0022+.0035*fract(position.y*31.))*uBoy/z; gl_PointSize=clamp(q_+uBoy*.0035*abs(1./3.2-1./z),1.,16.); vA*=min(1.,q_*q_)/max(1.,gl_PointSize*gl_PointSize*.12); }`,
    fragmentShader: 'varying float vA; void main(){ float d=length(gl_PointCoord-.5)*2.; gl_FragColor=vec4(vec3(1.,.86,.68)*vA*smoothstep(1.,.35,d),1.); }'
  })); o.frustumCulled = false; return o;
}
// --- Model malzemeleri (Blender malzeme adları -> film) ---
const MS = (renk, ruf, met = 0, tur = 'plastik', ek = {}) => isle(new THREE.MeshStandardMaterial({ color: renk, roughness: ruf, metalness: met, ...ek }), { muaf: true, tur, ao: true });
const _ortak = {}; const birKez = (ad, f) => _ortak[ad] ||= f();
function isciMalzeme({ tulum = '#1d3350', yelek = '#e8541a', baret = '#e3a712', ten = '#b07a58' } = {}) {
  return { tulum: MS(tulum, .9, 0, 'tulum'), yelek: MS(yelek, .72, 0, 'yelek'), baret: MS(baret, .30, 0, 'boya'), ten: MS(ten, .52, 0, 'deri'), lens: MS('#cfd6d8', .12, 0, '', { emissive: '#000' }),
    ...birKez('isci', () => ({ eldiven: MS('#8a5f2c', .82, 0, 'eldiven'), bot: MS('#1b1613', .58, 0, 'lastik'), kara: MS('#131313', .5), gozluk: MS('#0e0e0f', .45), gozluk_cam: MS('#0b1210', .06, 0, '', { transparent: true, opacity: .55, envMapIntensity: 2 }), maske: MS('#23282b', .55), filtre: MS('#7d1f3f', .6), kara_bas: MS('#131313', .5), halka: MS('#a9abad', .3, .9), goz: MS('#b9b2a8', .16, 0, 'goz'), kemer: MS('#1a1511', .7, 0, 'lastik'), kulaklik: MS('#a3180e', .32), metal: MS('#a9abad', .3, .9), sac: MS('#0b0705', .55, 0, 'sac') })) };
}
function yuzMalzeme(D, yuz, { ten = '#e2bfa4' } = {}) {
  const Y = (k, ruf, tur, ek = {}, op = {}) => isle(new THREE.MeshStandardMaterial({ map: D[k], roughness: ruf, ...ek }), { muaf: true, ao: true, tur, yuz, ...op }), alfa = { alphaTest: .32, alphaToCoverage: true, side: THREE.DoubleSide };
  return { ten: Y('ten', .54, 'yuz', { color: ten, bumpMap: D.ten, bumpScale: .55 }), goz: Y('goz', .07, '', { alphaTest: .5, color: '#d8d2ca', envMapIntensity: 1.3 }, { goz: true }), kas: Y('kas', .8, '', { ...alfa, alphaTest: .22 }), kirpik: Y('kirpik', .8, '', { ...alfa, color: '#3a2a20' }), sac: isle(new THREE.MeshStandardMaterial({ map: D.sac, roughness: .92, color: '#7d6c5e', envMapIntensity: .25, bumpMap: D.sac, bumpScale: 1.6, ...alfa, alphaTest: .36 }), { muaf: true, ao: true }) };
}
const M_GOZLUK = () => birKez('gozluk', () => ({ beyaz: MS('#dcd9d2', .34), siyah: MS('#0c0d0f', .4), vizor: MS('#030406', .045, 0, '', { envMapIntensity: 1.7 }), kopuk: MS('#141416', .95, 0, 'eldiven'), kumas: MS('#2a2a2d', .9, 0, 'eldiven'), mercek: MS('#04060f', .03, 0, '', { envMapIntensity: 2 }), metal: MS('#a7a9ac', .25, 1), led: MS('#dfffe6', .3, 0, '', { emissive: '#bfffd0', emissiveIntensity: .8 }), halka: MS('#101012', .22), eldiven: MS('#8a5f2c', .82, 0, 'eldiven'), tulum: MS('#1d3350', .9, 0, 'eldiven') }));
const M_CIHAZ = () => birKez('cihaz', () => ({ kap: MS('#8f979a', .38, .55, 'boya'), celik: MS('#b3b6b8', .28, 1), kaucuk: MS('#141415', .7, 0, 'lastik'), turuncu: MS('#e2500c', .5), cam: MS('#0c1a14', .06), etiket: MS('#c9c4b4', .5), torba: MS('#a8a595', .5, 0, 'plastik'), klips: MS('#e8e4da', .4), govde: MS('#c98a10', .42), alarm: MS('#5a0b08', .25, 0, '', { emissive: '#ff1a08', emissiveIntensity: 0 }), dugme: MS('#2a2c2e', .55), izgara: MS('#3a3d40', .4, .7), ekran: new THREE.MeshBasicMaterial({ color: '#ffffff' }) }));
const M_YUK = () => birKez('yuk', () => ({ boya: MS('#d08a0a', .42, 0, 'boya'), boya_koyu: MS('#2b2a29', .55, 0, 'boya'), celik: MS('#a4a6a8', .3, 1), asinmis: MS('#7d766d', .42, .85, 'boya'), lastik: MS('#141311', .9, 0, 'lastik'), kara: MS('#121212', .7), hortum: MS('#0e0e0e', .55), reflektor: MS('#c8451a', .35), far: MS('#fff6e2', .2, 0, '', { emissive: '#fff0d2', emissiveIntensity: 0 }), tepe: MS('#ff9a1e', .3, 0, '', { emissive: '#ff8a10', emissiveIntensity: 0 }) }));
