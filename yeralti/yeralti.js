/* Yeraltı görünümleri: teknik ağ ve içeride yürüyüş. Ölçüler çizimden gelir; kaya pürüzü, ışık, makineler temsilidir. */
const Yer=(()=>{if(!V.yeralti)return null;
const Y=V.yeralti,KN=Y.kenar.length,kaba=matchMedia("(pointer:coarse)").matches,v3=(x,y,z)=>new THREE.Vector3(x,z-V.ust,-y),D=self.YER_DOKU||{};
const K=new THREE.Group(),T=new THREE.Group(),I=new THREE.Group();K.position.set(-MX,0,MY);K.add(T,I);sahne.add(K);I.visible=T.visible=false;
const boyu=c=>{let s=0;for(let i=1;i<c.length;i++)s+=Math.hypot(c[i][0]-c[i-1][0],c[i][1]-c[i-1][1],c[i][2]-c[i-1][2]);return s};
Y.kenar.forEach(k=>{k.L=boyu(k.c);k.G=Y.galeri[k.g];k.v=Math.abs(k.q)/k.G.olcu.alan});
const kuyuMu=k=>k.G.tur==="kuyu";
/* rampa ağzı: konum ve içeri bakan yatay yön */
const agizD=Y.cikis.find(d=>Y.kenar.some(k=>(k.a===d||k.b===d)&&!kuyuMu(k))),AG=agizD===undefined?null:(()=>{const k=Y.kenar.find(k=>k.a===agizD||k.b===agizD),c=k.a===agizD?k.c:[...k.c].reverse(),dx=c[1][0]-c[0][0],dy=c[1][1]-c[0][1],l=Math.hypot(dx,dy);return{p:c[0],y:[dx/l,dy/l],k,yuz:Y.sahne?9.2:.6}})();

/* ---- renkler: her kenar/oda için bir piksel ---- */
const PW=256,PH=Math.ceil((KN+Y.oda.length)/PW),pal=new Uint8Array(PW*PH*4),pt=new THREE.DataTexture(pal,PW,PH);pt.needsUpdate=true;
const TR={rampa:["Rampa","#3f7096"],galeri:["Galeri","#b99a5f"],cevher:["Cevher galerisi","#b5502b"],kuyu:["Hava kuyusu","#7458a6"],kacis:["Kaçış yolu","#2c8a57"],oda:["Kazılmış oda","#8d3d24"],plan:["Kazılacak oda","#e0a03c"]};
const turu=g=>/KACIS/i.test(g.katman)?"kacis":/CEVHER/i.test(g.katman)?"cevher":g.tur;
const st={renk:"tur",kat:null,sec:-1};
const rampa=(d,t)=>{t=Math.max(0,Math.min(1,t))*(d.length-1);const i=Math.min(d.length-2,t|0);return new THREE.Color(d[i]).lerp(new THREE.Color(d[i+1]),t-i)};
const HAVA=["#d9d4c4","#7db7c4","#2b7fa8","#123f73"],KACIS=["#2c8a57","#e3c65a","#c2412a"],enUzak=Math.max(1,...Y.kacis.filter(q=>q!==null)),enHiz=Math.max(1,...Y.kenar.filter(k=>!kuyuMu(k)).map(k=>k.v));
const uzak=k=>{const a=Y.kacis[k.a],b=Y.kacis[k.b];return a===null&&b===null?null:Math.min(a??1e9,b??1e9)+k.L/4};
function katta(z0,z1){if(st.kat===null)return true;return z0<st.kat+6&&z1>st.kat-3}
const kz=k=>[Math.min(...k.c.map(q=>q[2])),Math.max(...k.c.map(q=>q[2]))];
function boya(){const yaz=(i,c,a)=>{pal[i*4]=c.r*255;pal[i*4+1]=c.g*255;pal[i*4+2]=c.b*255;pal[i*4+3]=a};const c=new THREE.Color();THREE.ColorManagement.enabled=false;
 Y.kenar.forEach((k,i)=>{const g=k.G;if(st.renk==="hava")c.copy(k.v<.02?new THREE.Color("#a9aeac"):rampa(HAVA,Math.sqrt(k.v/Math.min(enHiz,6))));else if(st.renk==="kacis"){const u=uzak(k);c.copy(u===null?new THREE.Color("#777"):rampa(KACIS,u/enUzak))}else if(st.renk==="tek")c.set(k.tek?"#c2412a":"#8fb3a4");else c.set(TR[turu(g)][1]);
  if(st.sec===k.g)c.set("#ff7a1a");yaz(i,c,katta(...kz(k))?255:0)});
 Y.oda.forEach((o,j)=>{c.set(st.sec===Y.galeri.length+j?"#ff7a1a":st.renk==="tur"?TR.oda[1]:"#b9b3a8");yaz(KN+j,c,katta(o.alt+1,o.ust-1)?255:0)});THREE.ColorManagement.enabled=true;pt.needsUpdate=true;
 planOda.forEach(({m,o,j})=>{m.visible=katta(o.alt+1,o.ust-1);m.children[0].material=st.sec===Y.galeri.length+j?odaS:odaM});boz=true}

/* ---- malzemeler ---- */
const agizU={value:AG?new THREE.Vector4(AG.p[0],AG.p[1],AG.y[0],AG.y[1]):new THREE.Vector4(0,0,1,0)},agizK={value:AG?new THREE.Vector2(AG.yuz,AG.p[2]-V.ust):new THREE.Vector2(-1e6,0)};
const BAS=`attribute vec4 is;attribute float kim;varying vec3 vP,vN;varying vec4 vI;flat varying float vK,vS;void main(){vP=position;vN=normal;vI=is;vK=kim;vS=is.z;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`;
const KIRP=`uniform vec4 agiz;uniform vec2 agizK;float ag(){vec2 q=vec2(vP.x,-vP.z)-agiz.xy;float s=dot(q,agiz.zw);if((s<agizK.x&&vI.w>.29||s<agizK.x-6.8)&&abs(vP.y-agizK.y)<9.&&dot(q,q)<220.)discard;return s;}`;
const teknikM=new THREE.ShaderMaterial({side:THREE.DoubleSide,uniforms:{pal:{value:pt},agiz:agizU,agizK},vertexShader:BAS,fragmentShader:`uniform sampler2D pal;varying vec3 vP,vN;varying vec4 vI;flat varying float vK;${KIRP}
void main(){int k=int(vK+.5);vec4 c=texelFetch(pal,ivec2(k%${PW},k/${PW}),0);if(c.a<.5)discard;vec3 n=-normalize(vN);float l=.62+.3*dot(n,normalize(vec3(-.45,.8,.4)))+.12*n.y;gl_FragColor=vec4(pow(c.rgb,vec3(2.2))*l*mix(.8,1.,vI.x),1.);
#include <colorspace_fragment>
}`});
const icU={agiz:agizU,agizK,td:{value:null},tdn:{value:null},tt:{value:null},ttn:{value:null},kafa:{value:new THREE.Vector3()},kafaY:{value:new THREE.Vector3(0,0,-1)},arac:{value:[0,1,2,3].map(()=>new THREE.Vector4(0,-1e4,0,0))},aracY:{value:[0,1,2,3].map(()=>new THREE.Vector3(0,0,1))},gun:{value:AG?1:0},fener:{value:1},kis:{value:1}};
const icM=new THREE.ShaderMaterial({side:THREE.FrontSide,uniforms:icU,vertexShader:BAS,fragmentShader:`uniform sampler2D td,tdn,tt,ttn;uniform vec3 kafa,kafaY,aracY[4];uniform vec4 arac[4];uniform float gun,fener,kis;varying vec3 vP,vN;varying vec4 vI;flat varying float vK,vS;${KIRP}
float hs(vec3 p){return fract(sin(dot(p,vec3(12.9898,78.233,37.719)))*43758.5453);}
float gr(vec3 p){vec3 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(mix(hs(i),hs(i+vec3(1,0,0)),f.x),mix(hs(i+vec3(0,1,0)),hs(i+vec3(1,1,0)),f.x),f.y),mix(mix(hs(i+vec3(0,0,1)),hs(i+vec3(1,0,1)),f.x),mix(hs(i+vec3(0,1,1)),hs(i+vec3(1,1,1)),f.x),f.y),f.z);}
float cz(float x){float w=fwidth(x),f=abs(fract(x)-.5);return smoothstep(.5-.035-w,.5-.015,f)*clamp(1.-w*3.,0.,1.);}
vec3 nrm(sampler2D t,vec2 q){return texture2D(t,q).xyz*2.-1.;}
void main(){float s=ag();vec3 N=normalize(vN),w=pow(abs(N),vec3(4.));w/=w.x+w.y+w.z;float cev=step(.9,vS),bet=step(.3,vS)*(1.-cev),yk=vI.w*5.-1.,ay=max(smoothstep(.80,.95,N.y),(1.-smoothstep(.10,.55,yk+.45*(gr(vP*1.3)-.5)))*smoothstep(-.2,.2,N.y));
 vec2 qx=vec2(-vP.z,vP.y)/3.2,qy=vec2(vP.x,-vP.z)/3.2,qz=vec2(vP.x,vP.y)/3.2;
 vec3 kd=texture2D(td,qx).rgb*w.x+texture2D(td,qy).rgb*w.y+texture2D(td,qz).rgb*w.z;float lu=dot(kd,vec3(.33));
 vec3 n1=nrm(tdn,qx),n2=nrm(tdn,qy),n3=nrm(tdn,qz),kn=vec3(0.,n1.y,-n1.x)*w.x+vec3(n2.x,0.,-n2.y)*w.y+vec3(n3.x,n3.y,0.)*w.z;
 float b1=gr(vP*.35),b2=gr(vP*1.7+7.);
 vec3 kaya=mix(vec3(.30,.31,.32),vec3(.36,.32,.27),b1)*(.35+1.9*lu);
 float da=abs(fract(dot(vP,vec3(.10,.42,.30))+gr(vP*.45)*.55+b2*.10)-.5);kaya=mix(kaya,vec3(.62,.58,.50)*(.6+.9*lu),cev*smoothstep(.07,.015,da)*smoothstep(.38,.62,gr(vP*.6+3.))*.75);kaya=mix(kaya,kaya*vec3(1.18,.92,.68),cev*.8);
 vec3 beton=vec3(.40,.395,.38)*(.72+.3*b2+.35*lu);float be=bet*(1.-ay)*smoothstep(.18,.34,b1+.12);
 vec3 A=mix(kaya,beton,be);
 vec2 qt=vec2(vP.x,-vP.z);vec3 td2=mix(texture2D(tt,qt/2.6).rgb,texture2D(tt,qt.yx/7.3).rgb,.4),t3=nrm(ttn,qt/2.6);float su=smoothstep(.62,.74,gr(vec3(qt*.22,2.)))*ay*(1.-cev*.7);
 vec3 zem=vec3(.30,.27,.235)*(.35+1.7*dot(td2,vec3(.33)))*mix(1.,.42,su);A=mix(A,zem,ay);
 /* tavan ve yan duvarda çelik hasır */
 float ust=smoothstep(.9,1.5,yk)*(1.-ay)*(1.-cev*.35),dm=length(vP-kafa);vec2 hq=N.y<-.6?qt:abs(N.x)>abs(N.z)?vec2(-vP.z,vP.y):vec2(vP.x,vP.y);float ha=max(cz(hq.x*10.),cz(hq.y*10.))*ust*smoothstep(16.,5.,dm);A=mix(A,vec3(.17,.165,.16),ha*.62);A*=mix(.62,1.,smoothstep(.2,1.7,yk+b1));
 vec3 n=normalize(N+mix(mix(kn,kn*.35,be),vec3(t3.x,0.,-t3.y)*(1.-su),ay)*.95);float isl=mix(.10+.25*smoothstep(.55,.8,b2),1.,su);
 float ao=vI.x;vec3 L=vec3(.0105,.0115,.013)*ao,S=vec3(0.),E=normalize(kafa-vP);
 float pis=vI.y*vI.y;L+=vec3(1.,.80,.55)*pis*1.05*(.55+.45*clamp(dot(n,N)*1.6-.6,0.,1.));
 vec3 d=vP-kafa;float r=length(d);d/=r;float a=dot(d,kafaY),sp=(smoothstep(.80,.97,a)*1.+smoothstep(.2,.95,a)*.16+.03)*fener,sn=max(0.,dot(n,-d)),at=17./(r*r+13.);
 L+=vec3(1.,.96,.88)*sp*at*sn;S+=vec3(1.)*sp*at*pow(sn,70.)*isl*1.6;
 for(int i=0;i<4;i++){if(arac[i].w<.5)continue;vec3 q=vP-arac[i].xyz;float l=length(q);if(l>60.)continue;q/=l;float c=smoothstep(.72,.96,dot(q,aracY[i])),k=c*60./(l*l+20.)*max(0.,dot(n,-q));L+=vec3(1.,.93,.8)*k;S+=vec3(1.,.93,.8)*c*30./(l*l+20.)*pow(max(0.,dot(normalize(E-q),n)),50.)*isl;}
 L+=gun*vec3(1.,.95,.88)*.85*exp(-max(s-agizK.x,0.)/6.5)*step(abs(vP.y-agizK.y),14.)*(.35+.65*clamp(dot(n.xz,vec2(-agiz.z,agiz.w))*.5+.5+n.y*.3,0.,1.))*smoothstep(400.,300.,dot(vec2(vP.x,-vP.z)-agiz.xy,vec2(vP.x,-vP.z)-agiz.xy))*ao;
 vec3 C=A*L+S*.22;float si=1.-exp(-r*.011);C=mix(C,vec3(.020,.0185,.016)+vec3(.05,.043,.032)*pis,si);
 gl_FragColor=vec4(C*2.1*kis,1.);
#include <tonemapping_fragment>
#include <colorspace_fragment>
}`});

/* ---- teknik görünüm: odalar, oklar, yazılar ---- */
const odaM=new THREE.MeshBasicMaterial({color:TR.plan[1],transparent:true,opacity:.26,depthWrite:false,side:THREE.DoubleSide}),odaS=new THREE.MeshBasicMaterial({color:"#ff7a1a",transparent:true,opacity:.6,depthWrite:false,side:THREE.DoubleSide}),odaC=new THREE.LineBasicMaterial({color:"#9a6410",transparent:true,opacity:.8}),planOda=[];
Y.oda.forEach((o,j)=>{if(o.kazildi)return;const g=new THREE.ExtrudeGeometry(new THREE.Shape(o.p.map(q=>new THREE.Vector2(...q))),{depth:o.ust-o.alt-5.4,bevelEnabled:false});g.rotateX(-Math.PI/2);g.translate(0,o.alt+5.2-V.ust,0);
 const m=new THREE.Group(),a=new THREE.Mesh(g,odaM);a.userData.oda=j;m.add(a,new THREE.LineSegments(new THREE.EdgesGeometry(g),odaC));T.add(m);planOda.push({m,o,j})});
/* çizimdeki çizgiler: 2B görünümde galeri kenarları ve orta çizgi */
const cp2=[],op=[];Y.kenar.forEach(k=>{const w=k.G.en/2;for(let i=1;i<k.c.length;i++){const a=k.c[i-1],b=k.c[i],l=Math.hypot(b[0]-a[0],b[1]-a[1])||1,nx=(b[1]-a[1])/l*w,ny=-(b[0]-a[0])/l*w;const A=v3(...a),B=v3(...b);op.push(...A,...B);if(!kuyuMu(k))for(const s of[-1,1])cp2.push(A.x+nx*s,A.y,A.z-ny*s,B.x+nx*s,B.y,B.z-ny*s)}
 if(kuyuMu(k)){const c=k.c[0];for(let i=0;i<24;i++)for(const q of[i,i+1]){const f=q/24*Math.PI*2;cp2.push(c[0]+Math.cos(f)*w,c[2]-V.ust,-c[1]+Math.sin(f)*w)}}});
const cizgiG=(p,m)=>{const g=new THREE.BufferGeometry();g.setAttribute("position",new THREE.Float32BufferAttribute(p,3));const l=new THREE.LineSegments(g,m);l.frustumCulled=false;T.add(l);return l};
const kenarC=cizgiG(cp2,new THREE.LineBasicMaterial({color:"#22302f"})),ortaC=cizgiG(op,new THREE.LineBasicMaterial({color:"#a63a16"}));
const okS=[];Y.kenar.forEach(k=>{if(k.v>.02)for(let s=7;s<k.L;s+=16)okS.push([k,s])});const okG=new THREE.ConeGeometry(1.5,5,10).rotateX(Math.PI/2),ok=new THREE.InstancedMesh(okG,new THREE.MeshBasicMaterial({color:"#0d2f52",depthTest:false,transparent:true}),Math.max(1,okS.length));ok.renderOrder=5;ok.frustumCulled=false;T.add(ok);
function noktaK(k,s,u=new THREE.Vector3()){const c=k.c;s=Math.max(0,Math.min(k.L-1e-4,s));for(let i=1;i<c.length;i++){const a=c[i-1],b=c[i],l=Math.hypot(b[0]-a[0],b[1]-a[1],b[2]-a[2]);if(s<=l||i===c.length-1){const t=Math.min(1,s/l);return u.set(a[0]+(b[0]-a[0])*t,a[2]+(b[2]-a[2])*t-V.ust,-(a[1]+(b[1]-a[1])*t))}s-=l}}
const _m=new THREE.Object3D(),_p=new THREE.Vector3(),_q=new THREE.Vector3();
function oklar(t){ok.visible=st.renk==="hava";if(!ok.visible)return;okS.forEach(([k,s],i)=>{const y=Math.sign(k.q),u=((s+y*t*Math.min(9,2+k.v*2))%k.L+k.L)%k.L;noktaK(k,u,_p);noktaK(k,Math.min(k.L,Math.max(0,u+y*2)),_q);if(_q.distanceTo(_p)<.3){noktaK(k,Math.max(0,Math.min(k.L,u-y*2)),_q);_q.sub(_p).negate().add(_p)}const h=kuyuMu(k)?0:k.G.boy/2;_m.position.copy(_p);_m.position.y+=h;_q.y+=h;_m.lookAt(_q);const b=katta(...kz(k))?.55+.3*Math.sqrt(k.v):0;_m.scale.setScalar(b);_m.updateMatrix();ok.setMatrixAt(i,_m.matrix)});ok.instanceMatrix.needsUpdate=true}
/* yazılar */
const yazi=[];{const ek=(m,p,kat)=>{const d=document.createElement("span");d.className="kot";d.textContent=m;d.hidden=true;kap.append(d);yazi.push({d,p:v3(...p),kat})};
 Y.kat.forEach(k=>{const g=Y.kenar.filter(e=>e.G.tur==="galeri"&&Math.abs(e.c[0][2]-k)<1);let en=null;g.forEach(e=>e.c.forEach(q=>{if(!en||q[0]<en[0])en=q}));if(en)ek(`${k} katı`,en,k)});
 Y.cikis.forEach(d=>{const k=Y.kenar.find(k=>k.a===d||k.b===d);ek(!kuyuMu(k)?"Rampa ağzı":d===Y.fan?"Hava kuyusu":"Kaçış kuyusu",Y.dugum[d])})}
function etiketle(a,w,h){const dolu=[];yazi.forEach(e=>{e.d.hidden=!a||(st.kat!==null&&e.kat!==undefined&&e.kat!==st.kat);if(e.d.hidden)return;_p.copy(e.p);K.localToWorld(_p);_p.project(kam);const x=(_p.x+1)/2*w,y=(1-_p.y)/2*h;if(_p.z>1||dolu.some(q=>Math.abs(q[0]-x)<84&&Math.abs(q[1]-y)<20)){e.d.hidden=true;return}dolu.push([x,y]);e.d.style.transform=`translate(${x}px,${y}px) translate(-50%,-140%)`})}

/* ---- yüzeyi çöz ---- */
const sis=async(b,T_)=>new T_(await new Response(new Blob([ham(b)]).stream().pipeThrough(new DecompressionStream("deflate-raw"))).arrayBuffer());
const kutuG=[],tMesh=[];let hazir=false;
async function dokuY(ad,r){const i=new Image();i.src=D[ad];await i.decode();const t=new THREE.Texture(i);if(r)t.colorSpace=THREE.SRGBColorSpace;t.wrapS=t.wrapT=THREE.RepeatWrapping;t.anisotropy=kaba?4:8;t.needsUpdate=true;return t}
async function yukle(){const o=Y.olcek,[kx,ky,kz0]=Y.kok;
 const cevK=new Uint8Array(KN+Y.oda.length),betK=new Uint8Array(KN+Y.oda.length);Y.kenar.forEach((k,i)=>{if(turu(k.G)==="cevher")cevK[i]=255;if(k.G.tur==="rampa"||/KAT_GIRISI/i.test(k.G.katman))betK[i]=255});Y.oda.forEach((_,j)=>cevK[KN+j]=255);
 await Promise.all([["td","yduvar_renk",1],["tdn","yduvar_normal",0],["tt","ytaban_renk",1],["ttn","ytaban_normal",0]].map(async([u,a,r])=>icU[u].value=await dokuY(a,r)).concat(Y.parca.map(async P=>{
  const[p,y,k,i]=await Promise.all([sis(P.p,Uint16Array),sis(P.y,Uint8Array),sis(P.k,Uint16Array),sis(P.i,Uint16Array)]),n=P.n,f=new Float32Array(n*3),nr=new Int8Array(n*4),is=new Uint8Array(n*4),ki=new Float32Array(n),s=new Int8Array(y.buffer);
  let a=0,b=0,c=0;for(let j=0;j<n;j++){a=(a+p[j])&65535;b=(b+p[n+j])&65535;c=(c+p[2*n+j])&65535;f[j*3]=a*o+kx;f[j*3+1]=c*o+kz0-V.ust;f[j*3+2]=-(b*o+ky);nr[j*4]=s[j];nr[j*4+1]=s[2*n+j];nr[j*4+2]=-s[n+j];is[j*4]=y[3*n+j];is[j*4+1]=y[4*n+j];is[j*4+2]=cevK[k[j]]?255:betK[k[j]]?128:0;is[j*4+3]=y[5*n+j];ki[j]=k[j]}
  let t=0;for(let j=0;j<i.length;j++){t=(t+i[j])&65535;i[j]=t}
  const g=new THREE.BufferGeometry();g.setAttribute("position",new THREE.BufferAttribute(f,3));g.setAttribute("normal",new THREE.BufferAttribute(nr,4,true));g.setAttribute("is",new THREE.BufferAttribute(is,4,true));g.setAttribute("kim",new THREE.BufferAttribute(ki,1));g.setIndex(new THREE.BufferAttribute(i,1));g.computeBoundingSphere();
  const m=new THREE.Mesh(g,teknikM);T.add(m);tMesh.push(m);const q=new THREE.Mesh(g,icM);I.add(q);kutuG.push(q)})));
 await donat();boya();hazir=true;boz=true}

/* ---- içerideki donanım ---- */
const lam=Y.lamba.map(([x,y,z])=>v3(x,y,z)),nokI=[],hareket=[];let fen,fenH,yan=[];
async function donat(){const M=new THREE.Matrix4(),q=new THREE.Quaternion(),e=new THREE.Euler(),bir=new THREE.Vector3(1,1,1);
 const ins=(g,m,n)=>{const i=new THREE.InstancedMesh(g,m,n);i.frustumCulled=false;I.add(i);return i};
 if(lam.length){const a=ins(new THREE.BoxGeometry(.16,.09,1.25),new THREE.MeshBasicMaterial({color:new THREE.Color(3.2,2.7,1.95)}),lam.length),b=ins(new THREE.BoxGeometry(.24,.08,1.35),mal("koyu","y"),lam.length),c=ins(new THREE.BoxGeometry(.03,.5,.03),mal("koyu","y"),lam.length);Y.lamba.forEach((l,i)=>{q.setFromEuler(e.set(0,l[3],0));a.setMatrixAt(i,M.compose(lam[i],q,bir));b.setMatrixAt(i,M.compose(_p.copy(lam[i]).setY(lam[i].y+.075),q,bir));c.setMatrixAt(i,M.compose(_p.setY(lam[i].y+.35),q,bir))})}
 /* bulon plakaları */
 const B=await sis(Y.bulon,Uint16Array),Bn=await sis(Y.bulonY,Int8Array),n=Y.bulonN;if(n){const pg=new THREE.BoxGeometry(.15,.016,.15),bm=new THREE.MeshStandardMaterial({color:"#8f8c86",roughness:.55,metalness:.35,envMapIntensity:0}),L=[];for(let i=0;i<n;i++)L.push(i);const yk=new THREE.Vector3(0,1,0),bol={};L.forEach(i=>{const x=B[i*3]*Y.olcek+Y.kok[0],y=B[i*3+1]*Y.olcek+Y.kok[1],z=B[i*3+2]*Y.olcek+Y.kok[2],k=Math.floor(x/50)+","+Math.floor(y/50)+","+Math.floor(z/25);(bol[k]||=[]).push([v3(x,y,z),new THREE.Vector3(Bn[i*3],Bn[i*3+2],-Bn[i*3+1]).normalize()])});
  for(const k in bol){const im=new THREE.InstancedMesh(pg,bm,bol[k].length);bol[k].forEach(([p,nn],i)=>im.setMatrixAt(i,M.compose(p.addScaledVector(nn,.02),q.setFromUnitVectors(yk,nn),bir)));im.computeBoundingSphere();I.add(im)}}
 /* havalandırma tüpü, borular, kablo: rampa ve uzun galeriler */
 const tup=new THREE.MeshStandardMaterial({color:"#b98a2f",roughness:.75,envMapIntensity:0}),boru=mal("celik","y"),mavi=new THREE.MeshStandardMaterial({color:"#2f5d78",roughness:.6,envMapIntensity:0}),kablo=mal("lastik","y");
 const grup={};Y.kenar.forEach(k=>(grup[k.g]||=[]).push(k));
 const hat=(c,ya,yu,r,m,adim,kat)=>{const P=[];let s=0;const L=boyu(c);const N=Math.max(2,Math.round(L/adim));for(let i=0;i<=N;i++){const o={c,L};noktaK(o,L*i/N,_p);noktaK(o,Math.min(L,L*i/N+.4),_q);if(_q.distanceTo(_p)<.05){noktaK(o,L*i/N-.4,_q);_q.sub(_p).negate().add(_p)}const dx=_q.x-_p.x,dz=_q.z-_p.z,l=Math.hypot(dx,dz)||1;P.push(new THREE.Vector3(_p.x-dz/l*ya,_p.y+yu+(kat&&i%2?-.05:0),_p.z+dx/l*ya))}
  const t=new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(P,false,"centripetal"),N*(kat?2:1),r,kat?14:6),m);I.add(t);return t};
 for(const g in grup){const G=Y.galeri[g];if(G.tur==="kuyu"||G.olcu.boy<35||turu(G)!=="rampa"&&turu(G)!=="galeri"||/CAPRAZ/i.test(G.katman))continue;const c=grup[g].flatMap((k,i)=>i?k.c.slice(1):k.c),w=G.en,b=G.boy;
  if(w>=4.5){hat(c,-w*.24,b-1.05,.48,tup,2.5,true)}hat(c,w*.33,b-1.35,.055,boru,3);hat(c,w*.355,b-1.55,.04,mavi,3);hat(c,w*.30,b-1.1,.03,kablo,3)}
 levhalar();
 if(Y.sahne){for(const[ad,x,y,z,yon]of Y.sahne.sabit){const o=arac(ad);o.position.copy(v3(x,y,z+.02));o.rotation.y=yon}
  const[x,y,z,yon,s]=Y.sahne.yukleyici,o=arac("y_yukleyici");hareket.push(t=>{const f=(t/24)%1,u=f<.35?f/.35:f<.5?1:f<.85?1-(f-.5)/.35:0,k=u*u*(3-2*u);o.position.copy(v3(x-Math.sin(yon)*s*k,y+Math.cos(yon)*s*k,z+.02));o.rotation.y=yon;isikAyar(0,o,3.0,1.5)});[[295,142,220],[115,143,220]].forEach(([x,y,z],i)=>{icU.arac.value[2+i].set(x,z+4-V.ust,-y,1);icU.aracY.value[2+i].set(0,.12,-1).normalize()});kamyonKur();
  }
 fen=new THREE.SpotLight("#fff4e0",55,60,.5,.6,1.7);fenH=new THREE.Object3D();I.add(fen,fenH);fen.target=fenH;I.add(new THREE.HemisphereLight("#cfd6dd","#8a7a64",.38));for(let i=0;i<3;i++){const l=new THREE.PointLight("#ffd9a0",16,17,1.6);I.add(l);yan.push(l)}}
function arac(ad,h=I,yer="y"){const o=new THREE.Group();for(const{m,g}of kalip(ad)){const k=new THREE.Mesh(g,m==="far"&&yer?new THREE.MeshBasicMaterial({color:new THREE.Color(5,4.6,3.8)}):mal(m,yer));k.castShadow=k.receiveShadow=!yer;k.name=m;o.add(k)}o.rotation.order="YXZ";if(yer&&ad!=="y_siginak"){const g=new THREE.Mesh(golgeG,golgeM);g.position.set(0,.13,0);o.add(g)}h.add(o);return o}
const golgeG=new THREE.PlaneGeometry(4.4,11.5).rotateX(-Math.PI/2),golgeM=(()=>{const c=document.createElement("canvas");c.width=c.height=64;const x=c.getContext("2d"),i=x.createImageData(64,64);for(let j=0;j<4096;j++){const a=Math.abs(j%64-31.5)/31.5,b=Math.abs((j>>6)-31.5)/31.5;i.data[j*4+3]=235*Math.min(1,(1-a)*3)*Math.min(1,(1-b)*5)}x.putImageData(i,0,0);return new THREE.MeshBasicMaterial({map:new THREE.CanvasTexture(c),transparent:true,depthWrite:false,polygonOffset:true,polygonOffsetFactor:-2})})();
function isikAyar(i,o,on,yu){const s=Math.sin(o.rotation.y),c=Math.cos(o.rotation.y);icU.arac.value[i].set(o.position.x-s*on,o.position.y+yu,o.position.z-c*on,1);icU.aracY.value[i].set(-s,-.12,-c).normalize()}
/* kaçış ve kat levhaları */
function levha(yaz,p,yonV,w,h,zem,sag){const c=document.createElement("canvas");c.width=512;c.height=Math.round(512*h/w);const x=c.getContext("2d");x.fillStyle=zem;x.fillRect(0,0,512,c.height);x.strokeStyle="#fff";x.lineWidth=10;x.strokeRect(14,14,484,c.height-28);x.fillStyle="#fff";x.textAlign="center";x.textBaseline="middle";const L=yaz.split("\n").map(cevir);L.forEach((s,i)=>{x.font=`700 ${L.length>1&&i?74:sag===undefined?118:96}px Archivo,Arial`;x.fillText(s,256,c.height*(i+1)/(L.length+1)+(L.length>1?(i?14:-6):6))});
 const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=8;const m=new THREE.Mesh(new THREE.PlaneGeometry(w,h),new THREE.MeshStandardMaterial({map:t,emissiveMap:t,emissive:"#ffffff",emissiveIntensity:.28,roughness:.5,envMapIntensity:0,side:THREE.DoubleSide}));m.position.copy(p);m.lookAt(_q.copy(p).add(yonV));I.add(m)}
function levhalar(){Y.kenar.forEach(k=>{if(kuyuMu(k)||k.L<18||turu(k.G)==="cevher"&&k.L<30)return;const a=Y.kacis[k.a],b=Y.kacis[k.b];if(a===null||b===null)return;const adet=Math.max(1,Math.round(k.L/55));for(let i=0;i<adet;i++){const s=k.L*(i+.5)/adet,ka=a+s,kb=b+k.L-s,geri=ka<kb;noktaK(k,s,_p);const p=_p.clone();noktaK(k,Math.min(k.L,s+1),_q);const y=_q.sub(p).setY(0).normalize(),sag=new THREE.Vector3(-y.z,0,y.x);p.addScaledVector(sag,k.G.en/2-.28);p.y+=1.95;
  /* duvara sırtı dönük bakan için ileri (y) solda mı sağda mı: levha -sag yönüne bakar */
  levha(`${geri?"→":"←"} ÇIKIŞ\n${Math.round(Math.min(ka,kb))} m`,p,sag.clone().negate(),1.15,.62,"#12703f",1)}});
 Y.kenar.forEach(k=>{if(!/KAT_GIRISI/i.test(k.G.katman))return;const c=k.c,ra=Y.kenar.some(e=>e.G.tur==="rampa"&&(e.a===k.a||e.b===k.a));if(!ra)return;noktaK(k,4.5,_p);const p=_p.clone();noktaK(k,5.5,_q);const y=_q.sub(p).setY(0).normalize();p.y+=k.G.boy-1.35;levha(`KAT ${Math.round(c[0][2])}`,p,y.clone().negate(),1.7,.62,"#1d3f66")})}

/* ---- kamyon turu ---- */
let kam_=null;
function kamyonKur(){const S=Y.sahne.kamyon,r=S.giris.flatMap(ad=>Y.kenar.filter(k=>k.G.ad===ad)).flatMap((k,i)=>i?k.c.slice(1):k.c),z=S.kat,iki=l=>l.map(([x,y])=>[x,y,z]);
 const giris=[[108,139,270],[104,134,270],[97,133.5,270],[92.6,131,270],...r.slice(1),...iki(S.gir.slice(1))],cikis=[...iki([...S.geri].slice(-1)),...[...r].reverse().slice(0,-1),[92,132,270],[92,138,270],[95,144,270],[101,146.5,270],[107,144,270],[108,139,270]];
 const eg=p=>{const c=new THREE.CatmullRomCurve3(p.map(q=>v3(...q)),false,"centripetal");c.arcLengthDivisions=1500;return{c,L:c.getLength()}};
 const a=[{...eg(giris),y:1,h:4.6},{bek:9},{...eg(iki(S.geri)),y:-1,h:1.6},{bek:2},{...eg(cikis),y:1,h:4.2},{bek:4}];let t=0;a.forEach(s=>{s.t=t;t+=s.bek||s.L/s.h});const o=arac("y_kamyon");kam_={o,a,T:t,z:t*.06,yuk:o.children.find(c=>c.name==="yuk")}}
function kamyonSur(dt,ben){const k=kam_;if(!k)return;const on=_q.set(-Math.sin(k.o.rotation.y),0,-Math.cos(k.o.rotation.y)),dur=ben&&(()=>{const d=_p.copy(ben).sub(k.o.position),f=d.dot(on)*(k.yon||1);return Math.abs(d.y)<3.5&&f>-2&&f<17&&Math.abs(d.x*on.z-d.z*on.x)<3.6})();k.dur=dur;if(!dur)k.z=(k.z+dt)%k.T;
 let i=k.a.length-1;while(k.a[i].t>k.z)i--;const s=k.a[i],h=s.bek?k.a[i-1]:s,u=s.bek?h.L:Math.min(h.L,(k.z-s.t)*s.h),al=x=>h.c.getPointAt(Math.max(0,Math.min(1,x/h.L)));k.yon=h.y;const b=al(u-2.4),f=al(u+2.4),m=al(u);let dx=(f.x-b.x)*h.y,dy=(f.y-b.y)*h.y,dz=(f.z-b.z)*h.y;k.o.position.copy(m);k.o.position.y+=.03;k.o.rotation.y=Math.atan2(-dx,-dz);k.o.rotation.x=Math.atan2(dy,Math.hypot(dx,dz));k.yuk.visible=i>=(k.a.length-2)?true:i>1||(i===1&&k.z-s.t>5);if(i===5||i===0)k.yuk.visible=false;isikAyar(1,k.o,5.3,1.45)}

/* ---- yürüyüş ---- */
const ben={x:0,y:0,z:0,yaw:0,eg:0,k:null,s:0},tus={};let hedefN=null,rota=null,kacisC=null,kacisAc=false;const GOZ=1.7;
const yurunur=Y.kenar.filter(k=>!kuyuMu(k)),odaK=Y.oda.filter(o=>o.kazildi).map(o=>{const x=o.p.map(q=>q[0]),y=o.p.map(q=>q[1]);return[Math.min(...x)-1.6,Math.min(...y)-1.2,Math.max(...x)+1.6,Math.max(...y)+1.2,o.alt-2,o.ust+2]});
function yer(x,y,z,pay=.75){if(odaK.some(o=>x>o[0]&&x<o[2]&&y>o[1]&&y<o[3]&&z>o[4]&&z<o[5]))return null;let en=null,ed=1e9;for(const k of yurunur){let s0=0;const w=k.G.en/2-pay;for(let i=1;i<k.c.length;i++){const a=k.c[i-1],b=k.c[i],dx=b[0]-a[0],dy=b[1]-a[1],l2=dx*dx+dy*dy,l=Math.sqrt(l2);if(l<1e-6)continue;const t=Math.max(0,Math.min(1,((x-a[0])*dx+(y-a[1])*dy)/l2)),d=Math.hypot(x-a[0]-dx*t,y-a[1]-dy*t),zz=a[2]+(b[2]-a[2])*t;if(d<=w&&Math.abs(zz-z)<1.6&&d<ed){ed=d;en={k,s:s0+t*l,z:zz}}s0+=l}}return en}
function koy(x,y,z,yaw,eg=0){const e=yer(x,y,z,.1);Object.assign(ben,{x,y,z:e?e.z:z,yaw,eg,k:e?e.k:yurunur[0],s:e?e.s:0});boz=true}
function komsu(){const o=Y.dugum.map(()=>[]);yurunur.forEach(k=>{if(odaK.some(b=>{const m=k.c[k.c.length>>1],p=k.c[0],q=k.c[k.c.length-1],mx=(p[0]+q[0])/2,my=(p[1]+q[1])/2;return k.c.length===2&&mx>b[0]&&mx<b[2]&&my>b[1]&&my<b[3]&&m[2]>b[4]&&m[2]<b[5]}))return;o[k.a].push([k.b,k]);o[k.b].push([k.a,k])});return o}
const KO=komsu();
function yolBul(a){const d=Y.dugum.map(()=>1e9),on=[],s=new Set([a]);d[a]=0;while(s.size){let u=-1;s.forEach(q=>{if(u<0||d[q]<d[u])u=q});s.delete(u);for(const[v,k]of KO[u])if(d[u]+k.L<d[v]-1e-6){d[v]=d[u]+k.L;on[v]=[u,k];s.add(v)}}return{d,git:b=>{const c=[];while(b!==a&&on[b]){const[u,k]=on[b];c.unshift(...(k.a===u?k.c:[...k.c].reverse()));b=u}return c.filter((q,i)=>!i||Math.hypot(q[0]-c[i-1][0],q[1]-c[i-1][1],q[2]-c[i-1][2])>.05)}}}
const basD=AG?agizD:Y.kenar[0].a,basY=yolBul(basD);
function basla(){const c=basY.git(basY.d.reduce((e,q,i)=>q<1e9&&q>basY.d[e]?i:e,basD)),k={c,L:boyu(c)};const s=AG?AG.yuz+9:2;noktaK(k,s,_p);noktaK(k,s+3,_q);koy(_p.x,-_p.z,_p.y+V.ust,Math.atan2(-(_q.x-_p.x),-(_q.z-_p.z)),-.04)}
const odada=q=>odaK.some(o=>q[0]>o[0]&&q[0]<o[2]&&q[1]>o[1]&&q[1]<o[3]&&q[2]>o[4]&&q[2]<o[5]);
/* tur: ağızdan, önü boş bir kazılmış odanın kenarına */
function turBasla(){const uzakD=basY.d.reduce((e,q,i)=>q<1e9&&q>basY.d[e]?i:e,basD),yk=Y.sahne&&Y.sahne.yukleyici;let h=uzakD,m=null,en=1e9;
 Y.oda.forEach(o=>{if(!o.kazildi)return;const x=o.p.map(q=>q[0]),y=o.p.map(q=>q[1]),c=[(Math.min(...x)+Math.max(...x))/2,(Math.min(...y)+Math.max(...y))/2,o.alt];if(yk&&Math.abs(o.alt-yk[2])<1&&Math.abs(c[0]-yk[0])<25)return;
  Y.dugum.forEach((q,i)=>{const d=Math.hypot(q[0]-c[0],q[1]-c[1]);if(Math.abs(q[2]-o.alt)<1&&basY.d[i]<1e9&&!odada(q)&&d<40&&basY.d[i]+d<en){en=basY.d[i]+d;h=i;m=c}})});
 const c=basY.git(h);if(m){const s=c[c.length-1],l=Math.hypot(m[0]-s[0],m[1]-s[1]);let u=0;while(u<l&&yer(s[0]+(m[0]-s[0])*(u+.5)/l,s[1]+(m[1]-s[1])*(u+.5)/l,s[2]))u+=.5;if(u>1)c.push([s[0]+(m[0]-s[0])*u/l,s[1]+(m[1]-s[1])*u/l,s[2]])}
 rota={c,L:boyu(c),s:AG?AG.yuz+3:0};hedefN=null}
function gitYer(k){const d=k.a,L=Math.min(k.L*.5,12),s=k.a===d?L:k.L-L;noktaK(k,s,_p);noktaK(k,k.a===d?s+1:s-1,_q);koy(_p.x,-_p.z,_p.y+V.ust,Math.atan2(-(_q.x-_p.x),-(_q.z-_p.z)),0);rota=hedefN=null}
function yuru(dt){const h=(tus.shift?8:3.2)*dt;let ix=0,iz=0;if(tus.w||tus.arrowup)iz+=1;if(tus.s||tus.arrowdown)iz-=1;if(tus.d)ix+=1;if(tus.a)ix-=1;if(tus.arrowleft)ben.yaw+=1.7*dt;if(tus.arrowright)ben.yaw-=1.7*dt;let oyna=tus.arrowleft||tus.arrowright;
 if(ix||iz){rota=hedefN=null;turDur()}
 if(rota){rota.s+=5.2*dt;const k=rota;noktaK(k,k.s,_p);ben.x=_p.x;ben.y=-_p.z;ben.z=_p.y+V.ust;const e=yer(ben.x,ben.y,ben.z,.05);if(e){ben.k=e.k;ben.s=e.s}noktaK(k,Math.min(k.L-.01,k.s+9),_q);const kal=k.L-k.s;if(kal>1){const hy=Math.atan2(-(_q.x-_p.x),-(_q.z-_p.z));let f=((hy-ben.yaw+Math.PI)%(2*Math.PI)+2*Math.PI)%(2*Math.PI)-Math.PI;ben.yaw+=f*Math.min(1,dt*2.2);const he=Math.max(-.2,Math.min(.2,Math.atan2(_q.y-_p.y,9)))-.03;ben.eg+=(he-ben.eg)*Math.min(1,dt*2)}if(kal<=.2){rota=null;turDur()}return true}
 let vx=0,vy=0;const s=Math.sin(ben.yaw),c=Math.cos(ben.yaw);if(ix||iz){const l=Math.hypot(ix,iz);vx=(-s*iz+c*ix)/l*h;vy=(c*iz+s*ix)/l*h}
 else if(hedefN){const dx=hedefN[0]-ben.x,dy=hedefN[1]-ben.y,l=Math.hypot(dx,dy);if(l<.4||(hedefN[2]-=dt)<0)hedefN=null;else{vx=dx/l*Math.min(l,dt*5);vy=dy/l*Math.min(l,dt*5)}}
 if(vx||vy){let e=yer(ben.x+vx,ben.y+vy,ben.z);if(e){ben.x+=vx;ben.y+=vy}else if(e=yer(ben.x+vx,ben.y,ben.z))ben.x+=vx;else if(e=yer(ben.x,ben.y+vy,ben.z))ben.y+=vy;
  if(!e){/* eğik duvarda kayma: orta çizgiye doğru it */const o=noktaK(ben.k,ben.s,_p),dx=o.x-ben.x,dy=-o.z-ben.y,l=Math.hypot(dx,dy)||1,p=Math.hypot(vx,vy)*.6;e=yer(ben.x+vx*.5+dx/l*p,ben.y+vy*.5+dy/l*p,ben.z);if(e){ben.x+=vx*.5+dx/l*p;ben.y+=vy*.5+dy/l*p}else hedefN=null}
  if(e){ben.k=e.k;ben.s=e.s;ben.z+=(e.z-ben.z)*Math.min(1,dt*12)}oyna=true}
 return oyna}
const cikisM=()=>{const k=ben.k,a=Y.kacis[k.a],b=Y.kacis[k.b];return a===null&&b===null?null:Math.min((a??1e9)+ben.s,(b??1e9)+k.L-ben.s)};
/* kaçış çizgisi */
function kacisCiz(){if(kacisC){I.remove(kacisC);kacisC.geometry.dispose();kacisC=null}if(!kacisAc)return;const k=ben.k,a=(Y.kacis[k.a]??1e9)+ben.s,b=(Y.kacis[k.b]??1e9)+k.L-ben.s;if(Math.min(a,b)>1e8)return;let d=a<b?k.a:k.b;const P=[v3(ben.x,ben.y,ben.z)];const parca=(k,s0,s1)=>{const n=Math.max(1,Math.ceil(Math.abs(s1-s0)/3));for(let i=1;i<=n;i++)P.push(noktaK(k,s0+(s1-s0)*i/n).clone())};parca(k,ben.s,a<b?0:k.L);for(let i=0;i<999&&Y.sonraki[d]>=0;i++){const n=Y.sonraki[d],e=Y.kenar.filter(e=>e.a===d&&e.b===n||e.a===n&&e.b===d).sort((p,q)=>p.L-q.L)[0];if(!e)break;parca(e,e.a===d?0:e.L,e.a===d?e.L:0);d=n}
 P.forEach(p=>p.y+=.25);kacisC=new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(P,false,"centripetal"),P.length*2,.07,5),new THREE.MeshBasicMaterial({color:new THREE.Color(.03,.75,.22)}));kacisC.frustumCulled=false;I.add(kacisC)}
let turDur=()=>{},sonK=null;
/* agizda: dışarısı görünsün mü */
const disari=()=>AG&&Math.hypot(ben.x-AG.p[0],ben.y-AG.p[1])<75&&Math.abs(ben.z-AG.p[2])<12;
function icKare(t,dt){const oy=yuru(dt);hareket.forEach(f=>f(t));kamyonSur(dt,_v.set(ben.x,ben.z-V.ust,-ben.y));
 kam.position.set(ben.x-MX,ben.z-V.ust+GOZ,MY-ben.y);const cy=Math.cos(ben.eg);kam.lookAt(kam.position.x-Math.sin(ben.yaw)*cy,kam.position.y+Math.sin(ben.eg),kam.position.z-Math.cos(ben.yaw)*cy);
 icU.kafa.value.set(ben.x,ben.z-V.ust+GOZ+.12,-ben.y);icU.kafaY.value.set(-Math.sin(ben.yaw)*cy,Math.sin(ben.eg)-.03,-Math.cos(ben.yaw)*cy).normalize();fen.position.copy(icU.kafa.value);fenH.position.copy(fen.position).addScaledVector(icU.kafaY.value,5);
 const p=fen.position,e=lam.map((l,i)=>[l.distanceToSquared(p),i]).sort((a,b)=>a[0]-b[0]);yan.forEach((l,i)=>{l.visible=!!e[i];if(e[i])l.position.copy(lam[e[i][1]])});
 if(kacisAc&&(sonK!==ben.k)){sonK=ben.k;kacisCiz()}
 return oy}
const _v=new THREE.Vector3();
/* saha görünümünde ve kesitte dışarıdan görünen hareket */
function disKare(t,dt){hareket.forEach(f=>f(t));kamyonSur(dt)}

/* küçük harita */
function harita(c){const x=c.getContext("2d"),r=devicePixelRatio||1,w=c.clientWidth,h=c.clientHeight;if(c.width!==w*r|0){c.width=w*r;c.height=h*r}x.setTransform(r,0,0,r,0,0);x.clearRect(0,0,w,h);const o=.62,X=q=>w/2+(q[0]-ben.x)*o,Z=q=>h/2-(q[1]-ben.y)*o;x.lineCap="round";
 for(const y of[0,1])Y.kenar.forEach(k=>{const[a,b]=kz(k),bu=a<ben.z+4&&b>ben.z-4;if(+bu!==y)return;x.strokeStyle=bu?"#e9efec":"rgba(233,239,236,.16)";x.lineWidth=bu?3.2:1.5;x.beginPath();k.c.forEach((q,i)=>i?x.lineTo(X(q),Z(q)):x.moveTo(X(q),Z(q)));x.stroke()});
 if(kam_){const p=kam_.o.position,bu=Math.abs(p.y+V.ust-ben.z)<4;x.fillStyle=bu?"#f0b53a":"rgba(240,181,58,.35)";x.fillRect(X([p.x])-3,Z([0,-p.z])-3,6,6)}
 x.save();x.translate(w/2,h/2);x.rotate(-ben.yaw);x.fillStyle="#ff7a1a";x.beginPath();x.moveTo(0,-8);x.lineTo(5.5,6);x.lineTo(0,3);x.lineTo(-5.5,6);x.fill();x.restore()}

return{Y,K,T,I,AG,st,TR,HAVA,KACIS,enUzak,enHiz,turu,uzak,boya,oklar,etiketle,yukle,tMesh,planOda,kenarC,ortaC,teknikM,ben,tus,yer,basla,turBasla,gitYer,icKare,disKare,disari,cikisM,harita,arac,kutuG,icU,kaba,
 get hazir(){return hazir},get rota(){return rota},set rota(q){rota=q},set hedef(q){hedefN=q},set turDur(f){turDur=f},get kacisAc(){return kacisAc},set kacisAc(a){kacisAc=a;sonK=null;kacisCiz()},get kamyon(){return kam_}}})();
