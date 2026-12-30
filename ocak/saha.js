/* Gerçekçi saha görünümü. Yükseklikler tasarımdan gelir; kaya kırıkları, renkler, makineler temsilidir. */
const Saha=(()=>{
const S=JSON.parse(document.getElementById("sahaVeri").textContent),D=self.SAHA_DOKU,kaba=matchMedia("(pointer:coarse)").matches,LIN=c=>new THREE.Color().setRGB(...c,THREE.SRGBColorSpace);
const G=new THREE.Group();G.visible=false;G.position.set(-MX,0,MY);
const GUNES=new THREE.Vector3(-.66,.60,.46).normalize(),SIS=new THREE.Color("#c3cbd1");
const u={uKot:{value:-1e4},uKes:{value:new THREE.Color()},uKesAcik:{value:0}};
const ham=s=>Uint8Array.from(atob(s),c=>c.charCodeAt(0));
async function coz2(o){const r=new Response(new Blob([ham(o.b)]).stream().pipeThrough(new DecompressionStream("deflate-raw"))),q=new Uint16Array(await r.arrayBuffer()),z=new Float32Array(q.length);
 for(let y=0,i=0;y<o.ny;y++){let t=0;for(let x=0;x<o.nx;x++,i++){t=(t+q[i])&65535;z[i]=t/100+250-V.ust}}return z}
async function doku(ad,renkli,tekrar){const i=new Image();i.src=D[ad];await i.decode();const t=new THREE.Texture(i);if(renkli)t.colorSpace=THREE.SRGBColorSpace;t.wrapS=t.wrapT=tekrar||THREE.RepeatWrapping;t.anisotropy=kaba?4:8;t.needsUpdate=true;delete D[ad];return t}
let zi,zd;
function kotu(x,y){const[a,b,c,d]=S.icKutu,ic=x>a&&x<c&&y>b&&y<d,k=ic?S.icKutu:S.disKutu,h=ic?S.icAdim:S.disAdim,z=ic?zi:zd,nx=ic?S.ic.nx:S.dis.nx,ny=ic?S.ic.ny:S.dis.ny;
 const fx=Math.min(nx-1.001,Math.max(0,(x-k[0])/h)),fy=Math.min(ny-1.001,Math.max(0,(y-k[1])/h)),i=fx|0,j=fy|0,s=fx-i,t=fy-j,o=j*nx+i;
 return Math.max((z[o]*(1-s)+z[o+1]*s)*(1-t)+(z[o+nx]*(1-s)+z[o+nx+1]*s)*t,u.uKot.value)}
function ag(z,nx,ny,kutu,h,adim,bosluk,ao){const X=Math.floor((nx-1)/adim)+1,Y=Math.floor((ny-1)/adim)+1,p=new Float32Array(X*Y*3),n=new Int8Array(X*Y*4),I=[];
 for(let j=0,k=0;j<Y;j++)for(let i=0;i<X;i++,k++){const x=i*adim,y=j*adim,o=y*nx+x;p[k*3]=kutu[0]+x*h;p[k*3+1]=z[o];p[k*3+2]=-(kutu[1]+y*h);
  const dx=(z[o+(x<nx-1?1:0)]-z[o-(x?1:0)])/(h*((x<nx-1)+(x>0))),dy=(z[o+(y<ny-1?nx:0)]-z[o-(y?nx:0)])/(h*((y<ny-1)+(y>0))),l=127/Math.hypot(dx,1,dy);n[k*4]=-dx*l;n[k*4+1]=l;n[k*4+2]=dy*l;n[k*4+3]=ao?ao[o]/2:127}
 const idx=new Uint32Array((X-1)*(Y-1)*6);let m=0;for(let j=0;j<Y-1;j++)for(let i=0;i<X-1;i++){if(bosluk&&i>=bosluk[0]&&i<bosluk[2]&&j>=bosluk[1]&&j<bosluk[3])continue;const a=j*X+i,b=a+1,c=a+X,d=c+1;
  if(Math.abs(p[a*3+1]-p[d*3+1])<Math.abs(p[b*3+1]-p[c*3+1])){idx.set([a,b,d,a,d,c],m)}else idx.set([a,b,c,b,d,c],m);m+=6}
 const g=new THREE.BufferGeometry(),nb=new THREE.InterleavedBuffer(n,4);g.setAttribute("position",new THREE.BufferAttribute(p,3));g.setAttribute("normal",new THREE.InterleavedBufferAttribute(nb,3,0,true));g.setAttribute("aoT",new THREE.InterleavedBufferAttribute(nb,1,3,true));g.setIndex(new THREE.BufferAttribute(idx.subarray(0,m),1));return g}
const KES_T=`#include <begin_vertex>
 vH=position.y;if(position.y<uKot)transformed.y=uKot;`;
function arazi(T,ic){const m=new THREE.MeshStandardMaterial({roughness:.96,metalness:0,envMapIntensity:.5}),k=ic?S.icKutu:S.disKutu;
 m.onBeforeCompile=s=>{Object.assign(s.uniforms,u,{tRenk:{value:ic?T.ic_renk:T.dis_renk},tMaske:{value:T.ic_maske},tKaya:{value:T.kaya_renk},tKayaN:{value:T.kaya_normal},tSert:{value:T.sert_renk},tSertN:{value:T.sert_normal},tZemin:{value:T.zemin_renk},tZeminN:{value:T.zemin_normal},tYol:{value:T.yol_renk},tYolN:{value:T.yol_normal},
   uKutu:{value:new THREE.Vector4(...k)},oKaya:{value:new THREE.Vector3(...S.ort.kaya)},oSert:{value:new THREE.Vector3(...S.ort.sert)},oZemin:{value:new THREE.Vector3(...S.ort.zemin)},oYol:{value:new THREE.Vector3(...S.ort.yol)}});
  s.vertexShader=s.vertexShader.replace("#include <common>","#include <common>\nuniform float uKot;attribute float aoT;varying float vH,vAo;varying vec3 vP,vN;").replace("#include <beginnormal_vertex>","#include <beginnormal_vertex>\n if(position.y<uKot)objectNormal=vec3(0.,1.,0.);vN=objectNormal;vAo=aoT;").replace("#include <begin_vertex>",KES_T+"\n vP=transformed;");
  s.fragmentShader=s.fragmentShader.replace("#include <common>",`#include <common>
uniform float uKot,uKesAcik;uniform vec3 uKes,oKaya,oSert,oZemin,oYol;uniform vec4 uKutu;uniform sampler2D tRenk,tMaske,tKaya,tKayaN,tSert,tSertN,tZemin,tZeminN,tYol,tYolN;varying float vH,vAo;varying vec3 vP,vN;
float hs(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453);}
float gr(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(hs(i),hs(i+vec2(1,0)),f.x),mix(hs(i+vec2(0,1)),hs(i+vec2(1,1)),f.x),f.y);}
vec3 dt(sampler2D t,vec2 q,vec3 o){return mix(texture2D(t,q).rgb,texture2D(t,q.yx*.23+.37).rgb,.42)/o;}
vec3 dn(sampler2D t,vec2 q){return (texture2D(t,q).xyz*2.-1.)+(texture2D(t,q*.21+.13).xyz*2.-1.)*.8;}
float gAo,gKaya,gKes;vec3 gN;`).replace("#include <map_fragment>",`
 vec3 N0=normalize(vN);vec2 P2=vec2(vP.x,-vP.z),q=(P2-uKutu.xy)/(uKutu.zw-uKutu.xy);
 gKes=smoothstep(-.02,.06,uKot-vH);vec3 A=texture2D(tRenk,q).rgb;gAo=vAo;float sert=0.,gev=0.;
 ${ic?"vec3 M=texture2D(tMaske,q).rgb;sert=M.r;gev=M.g;gAo=M.b;":""}
 float bn=gr(P2*.035)*.6+gr(P2*.13)*.4;
 A=mix(A,uKes*(.72+.55*bn),gKes);sert*=1.-gKes;gev=max(gev,gKes*.6);gAo=mix(gAo,mix(.72,1.,smoothstep(0.,14.,-vP.y+0.)*0.+.8),gKes);
 gKaya=smoothstep(.16,.42,1.-N0.y);float dy=vP.y+${V.ust.toFixed(1)},tz=smoothstep(288.,300.,dy+6.*bn);
 vec3 w=pow(abs(N0),vec3(3.));w/=w.x+w.y+w.z;vec2 qx=vec2(-vP.z,vP.y)/8.5,qz=vec2(vP.x,vP.y)/8.5,qy=P2/8.5;
 vec3 kd=vec3(1.),kn=vec3(0.);
 if(gKaya>.01){vec3 a1=dt(tKaya,qx,oKaya)*w.x+dt(tKaya,qz,oKaya)*w.z+dt(tKaya,qy,oKaya)*w.y,a2=dt(tSert,qx*1.3,oSert)*w.x+dt(tSert,qz*1.3,oSert)*w.z+dt(tSert,qy*1.3,oSert)*w.y;kd=mix(a2,a1,tz);
  vec3 n1=mix(dn(tSertN,qx*1.3),dn(tKayaN,qx),tz),n2=mix(dn(tSertN,qz*1.3),dn(tKayaN,qz),tz),n3=dn(tKayaN,qy);
  kn=(vec3(0.,n1.y,-n1.x))*w.x+vec3(n2.x,n2.y,0.)*w.z+vec3(n3.x,0.,-n3.y)*w.y;}
 sert*=1.-gKaya;vec3 zd=dt(tZemin,P2/6.,oZemin),zn3=dn(tZeminN,P2/6.);vec3 zn=vec3(zn3.x,0.,-zn3.y);
 if(sert>.01){vec3 yd=dt(tYol,P2/5.,oYol),y3=dn(tYolN,P2/5.);zd=mix(zd,mix(vec3(1.),yd,.55),sert);zn=mix(zn,vec3(y3.x,0.,-y3.y)*.4,sert);}
 float uz=smoothstep(900.,200.,length(vViewPosition));
 vec3 dd=mix(zd,kd,gKaya);dd=mix(vec3(dot(dd,vec3(.33))),dd,.45);A*=mix(vec3(1.),dd,mix(.35,${ic?"1.":".85"},uz));
 gN=normalize(N0+mix(zn*${ic?"(.55+.5*gev)":".6"},kn*1.15,gKaya)*mix(.35,1.,uz));
 diffuseColor.rgb=A;`)
  .replace("#include <normal_fragment_maps>","normal=normalize((viewMatrix*vec4(gN,0.)).xyz);")
  .replace("#include <aomap_fragment>","float aoo=clamp(gAo,0.,1.);reflectedLight.indirectDiffuse*=aoo*aoo;reflectedLight.indirectSpecular*=aoo;reflectedLight.directDiffuse*=mix(.72,1.,smoothstep(.15,.75,aoo));")};
 m.customProgramCacheKey=()=>"arazi"+ic;return m}

/* makineler */
const R={boya:["#d39220",.55,.1],beyaz:["#dcdad3",.55,0],koyu:["#2b2d2e",.7,.2],celik:["#8b8a86",.5,.6],lastik:["#232323",.95,0],cam:["#141c20",.08,.2],kasa:["#b07c24",.7,.1],yuk:["#6d675f",1,0],far:["#fff3d2",.3,0],kirmizi:["#a33a28",.6,0],oluklu:["#b9bdba",.6,.2],bant:["#1c1c1c",.95,0],yaprak:["#59603c",1,0],dal:["#5a4636",1,0],tas:["#8d857a",1,0]},MAL={};
function mal(ad){if(MAL[ad])return MAL[ad];const[c,r,m]=R[ad],k=new THREE.MeshStandardMaterial({color:c,roughness:r,metalness:m,envMapIntensity:.8,side:ad==="yaprak"?THREE.DoubleSide:THREE.FrontSide});const dogal=ad==="yaprak"||ad==="tas"||ad==="dal";
 k.onBeforeCompile=s=>{s.vertexShader=s.vertexShader.replace("#include <common>","#include <common>\nattribute float ao;varying float vA;varying vec3 vL,vNL;").replace("#include <begin_vertex>","#include <begin_vertex>\nvA=ao;vL=position;vNL=normal;");
  s.fragmentShader=s.fragmentShader.replace("#include <common>",`#include <common>
varying float vA;varying vec3 vL,vNL;float hs(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453);}float gr(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(hs(i),hs(i+vec2(1,0)),f.x),mix(hs(i+vec2(0,1)),hs(i+vec2(1,1)),f.x),f.y);}`)
  .replace("#include <color_fragment>",`#include <color_fragment>
 float bg=gr(vL.xz*1.7+vL.y)*.6+gr(vL.zy*5.+vL.x*3.)*.4;${ad==="yaprak"?`float uz=length(vViewPosition),l1=gr(vL.xz*13.+vL.y*9.)*.5+gr(vL.zy*21.+vL.x*17.)*.5,ke=abs(dot(normalize(vNormal),normalize(vViewPosition)));if(l1<mix(.30+.22*(1.-ke),0.,smoothstep(90.,260.,uz)))discard;diffuseColor.rgb*=(.45+1.1*l1)*(.62+.38*smoothstep(-.6,.7,vNL.y));`:dogal?"diffuseColor.rgb*=.72+.6*bg;":`float tz=clamp(smoothstep(2.6,.2,vL.y)*.75+max(0.,vNL.y)*.35-.25+.5*bg*.9,0.,.8);diffuseColor.rgb=mix(diffuseColor.rgb*(.8+.3*bg),vec3(.36,.24,.16),tz${ad==="cam"||ad==="far"?"*.35":""});`}
 diffuseColor.rgb*=mix(.35,1.,vA);`).replace("#include <aomap_fragment>","reflectedLight.indirectDiffuse*=vA;reflectedLight.indirectSpecular*=vA;")};
 k.customProgramCacheKey=()=>"mal"+(ad==="yaprak"?3:dogal?1:ad==="cam"||ad==="far"?2:0);return MAL[ad]=k}
const KAL={};function kalip(ad){if(KAL[ad])return KAL[ad];const J=MODEL[ad],B=ham(J.d);const r=J.p.map(t=>{let b=t.b;const al=(T,k)=>{const L=t.v*k*T.BYTES_PER_ELEMENT,a=new T(B.slice(b,b+L).buffer);b+=L;return a},q=al(Uint16Array,4),n=al(Int8Array,4),p=new Float32Array(t.v*3);
  for(let i=0;i<t.v;i++)for(let k=0;k<3;k++)p[i*3+k]=J.mn[k]+q[i*4+k]/65535*J.boy[k];const g=new THREE.BufferGeometry(),nb=new THREE.InterleavedBuffer(n,4);
  g.setAttribute("position",new THREE.BufferAttribute(p,3));g.setAttribute("normal",new THREE.InterleavedBufferAttribute(nb,3,0,true));g.setAttribute("ao",new THREE.InterleavedBufferAttribute(nb,1,3,true));g.setIndex(new THREE.BufferAttribute(new Uint32Array(B.slice(b,b+t.i*4).buffer),1));return{m:t.m,g}});delete J.d;return KAL[ad]=r}
function kur(ad,x,y,yon=0){const o=new THREE.Group();for(const{m,g}of kalip(ad)){const k=new THREE.Mesh(g,mal(m));k.castShadow=m!=="far";k.receiveShadow=true;k.name=m;o.add(k)}o.rotation.order="YXZ";G.add(o);if(x!==undefined)koy(o,x,y,yon);return o}
/* yon: kuzeyden saat yönünün tersine radyan; araç burnu +kuzey */
function koy(o,x,y,yon,uz=2.2){const s=Math.sin(yon),c=Math.cos(yon),o1=kotu(x-s*uz,y+c*uz),a=kotu(x+s*uz,y-c*uz);o.position.set(x,(o1+a)/2,-y);o.rotation.y=yon;o.rotation.x=Math.atan2(o1-a,2*uz)}
function sac(ad,L,renk,golge){const M=new THREE.Matrix4(),q=new THREE.Quaternion(),e=new THREE.Euler(),c=new THREE.Color();return kalip(ad).map(({m,g})=>{const I=new THREE.InstancedMesh(g,mal(m),L.length);L.forEach(([x,y,b],i)=>{const r=Math.sin(x*12.9+y*78.2)*43758.5,f=r-Math.floor(r);e.set(ad[0]==="k"?f*.7:0,f*6.28,ad[0]==="k"?f*.5:0);M.compose(new THREE.Vector3(x,kotu(x,y)-.05,-y),q.setFromEuler(e),new THREE.Vector3(b,b*(.8+.4*f),b));I.setMatrixAt(i,M);I.setColorAt(i,renk(x,y,f,c))});I.castShadow=golge;I.receiveShadow=true;I.frustumCulled=false;G.add(I);return I})}

/* kamyon yolu: iki şerit, uçlarda dönüş */
let egri,BOY;const HIZ=8.5,YUKLE=14,BOSALT=7,YARI=5.6;
function yolKur(){egri=new THREE.CatmullRomCurve3(S.yol.map(([x,y])=>new THREE.Vector3(x,0,-y)),false,"centripetal");egri.arcLengthDivisions=1200;BOY=egri.getLength()}
const _a=new THREE.Vector3(),_b=new THREE.Vector3();
function yer(s){const L=2*BOY;s=((s%L)+L)%L;const git=s<BOY,k=git?s:L-s,uc=Math.min(k,BOY-k),R=10,yan=(git?1:-1)*(YARI+(R-YARI)*Math.max(0,1-uc/42))*Math.min(1,Math.sqrt(Math.max(0,1-(1-Math.min(1,uc/R))**2)));
 egri.getPointAt(Math.min(1,Math.max(0,k/BOY)),_a);egri.getTangentAt(Math.min(1,Math.max(0,k/BOY)),_b);return[_a.x-_b.z*yan,-_a.z-_b.x*yan]}
const filo=[];let TUR;
function filoKur(){TUR=2*BOY/HIZ+YUKLE+BOSALT;for(let i=0;i<6;i++){const su=i===3,o=kur(su?"tanker":"kamyon");filo.push({o,su,faz:i*TUR/6+37,yuk:o.children.find(c=>c.name==="yuk")})}}
function sur(t){for(const f of filo){let z=(t+f.faz)%TUR,s,hiz=1,dolu=true;const g=BOY/HIZ;if(z<YUKLE){s=0;hiz=0;dolu=z>YUKLE*.6}else if((z-=YUKLE)<g)s=z*HIZ;else if((z-=g)<BOSALT){s=BOY;hiz=0;dolu=z<3}else{s=BOY+(z-BOSALT)*HIZ;dolu=false}
  const a=yer(s),b=yer(s+1.2),yon=Math.atan2(-(b[0]-a[0]),b[1]-a[1]);koy(f.o,a[0],a[1],yon);if(f.yuk)f.yuk.visible=dolu;f.hiz=hiz;f.p=a;f.yon=yon}}

/* toz */
const TN=260,tp=new Float32Array(TN*3),ta=new Float32Array(TN*2),tv=[];let ti=0,toz;
function tozKur(){const g=new THREE.BufferGeometry();g.setAttribute("position",new THREE.BufferAttribute(tp,3));g.setAttribute("a",new THREE.BufferAttribute(ta,2));
 toz=new THREE.Points(g,new THREE.ShaderMaterial({transparent:true,depthWrite:false,uniforms:{h:{value:800},c:{value:new THREE.Color("#c9a887")}},vertexShader:"attribute vec2 a;uniform float h;varying float v;void main(){v=a.y;vec4 p=modelViewMatrix*vec4(position,1.);gl_Position=projectionMatrix*p;gl_PointSize=min(400.,a.x*h/-p.z);}",fragmentShader:"uniform vec3 c;varying float v;void main(){float d=length(gl_PointCoord-.5)*2.;gl_FragColor=vec4(c,v*pow(max(0.,1.-d),1.6));\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n}"}));toz.frustumCulled=false;G.add(toz);for(let i=0;i<TN;i++)tv.push({y:9,o:1})}
function tozAt(x,y,z,b,o){const k=tv[ti];tp.set([x+(Math.random()-.5)*3,z+.8,-y+(Math.random()-.5)*3],ti*3);k.y=0;k.o=4+Math.random()*3;k.b=b;k.s=o;ti=(ti+1)%TN}
let tb=0;function tozYur(dt){tb+=dt;if(tb>.16){tb=0;for(const f of filo)if(f.hiz&&!f.su){const s=Math.sin(f.yon),c=Math.cos(f.yon);tozAt(f.p[0]+s*4.5,f.p[1]-c*4.5,f.o.position.y,3.2,.20)}}
 for(let i=0;i<TN;i++){const k=tv[i];k.y+=dt;const q=k.y/k.o;if(q>=1){ta[i*2+1]=0;continue}tp[i*3]+=dt*1.1;tp[i*3+1]+=dt*.55*(1-q);ta[i*2]=k.b*(1+3.2*q);ta[i*2+1]=k.s*Math.min(1,q*8)*(1-q)}
 toz.geometry.attributes.position.needsUpdate=toz.geometry.attributes.a.needsUpdate=true}

let isik,su,eks=[],kesikKaya=[],hazir=false;
const golgeKam=new THREE.MeshDepthMaterial({depthPacking:THREE.RGBADepthPacking});golgeKam.onBeforeCompile=s=>{Object.assign(s.uniforms,u);s.vertexShader=s.vertexShader.replace("#include <common>","#include <common>\nuniform float uKot;").replace("#include <begin_vertex>","#include <begin_vertex>\nif(position.y<uKot)transformed.y=uKot;")};
async function yukle(){[zi,zd]=await Promise.all([coz2(S.ic),coz2(S.dis)]);
 const T={};await Promise.all(["kaya","sert","zemin","yol"].flatMap(a=>[doku(a+"_renk",true).then(t=>T[a+"_renk"]=t),doku(a+"_normal",false).then(t=>T[a+"_normal"]=t)]).concat(["ic_renk","dis_renk"].map(a=>doku(a,true,THREE.ClampToEdgeWrapping).then(t=>T[a]=t)),doku("ic_maske",false,THREE.ClampToEdgeWrapping).then(t=>T.ic_maske=t),doku("uzak",true,THREE.MirroredRepeatWrapping).then(t=>T.uzak=t),doku("gok",true).then(t=>T.gok=t)));
 const ic=new THREE.Mesh(ag(zi,S.ic.nx,S.ic.ny,S.icKutu,S.icAdim,kaba?2:1),arazi(T,true));ic.receiveShadow=true;ic.frustumCulled=false;G.add(ic);
 const h=S.disAdim,bs=[(S.icKutu[0]-S.disKutu[0])/h,(S.icKutu[1]-S.disKutu[1])/h,(S.icKutu[2]-S.disKutu[0])/h,(S.icKutu[3]-S.disKutu[1])/h],dk=kaba?2:1,gd=ag(zd,S.dis.nx,S.dis.ny,S.disKutu,h,dk,bs.map(q=>q/dk),ham(S.aoDis)),dis=new THREE.Mesh(gd,arazi(T,false));dis.receiveShadow=true;dis.castShadow=true;G.add(dis);
 const gk=new THREE.Mesh(ag(zi,S.ic.nx,S.ic.ny,S.icKutu,S.icAdim,3),new THREE.MeshBasicMaterial({colorWrite:false,depthWrite:false}));gk.castShadow=true;gk.customDepthMaterial=golgeKam;gk.frustumCulled=false;G.add(gk);
 /* ufka uzanan düzlük: aynı uydu görüntüsü, kenarda aynalanarak sürer */
 const[a,b,c,d]=S.disKutu,K=9000,sh=new THREE.Shape([[-K,-K],[K,-K],[K,K],[-K,K]].map(q=>new THREE.Vector2(q[0]+(a+c)/2,q[1]+(b+d)/2)));sh.holes.push(new THREE.Path([[a,b],[c,b],[c,d],[a,d]].map(q=>new THREE.Vector2(...q))));
 const ug=new THREE.ShapeGeometry(sh),uv=ug.attributes.uv,up=ug.attributes.position;for(let i=0;i<uv.count;i++)uv.setXY(i,(up.getX(i)-a)/(c-a),(up.getY(i)-b)/(d-b));ug.rotateX(-Math.PI/2);const uz=new THREE.Mesh(ug,new THREE.MeshStandardMaterial({map:T.uzak,color:new THREE.Color(1.24,1.24,1.24),roughness:1,envMapIntensity:.5}));G.add(uz);
 /* gökyüzü: güneş sahnedeki ışığın yönünde */
 const kub=new THREE.Mesh(new THREE.SphereGeometry(7000,48,24).scale(-1,1,1),new THREE.MeshBasicMaterial({map:T.gok,fog:false,depthWrite:false}));const az=Math.atan2(GUNES.z,GUNES.x);kub.rotation.y=-az+Math.PI+S.gunes*2*Math.PI;kub.renderOrder=-1;G.add(kub);Saha.kub=kub;
 const pm=new THREE.PMREMGenerator(cz);T.gok.mapping=THREE.EquirectangularReflectionMapping;Saha.cevre=pm.fromEquirectangular(T.gok).texture;T.gok.mapping=THREE.UVMapping;
 isik=new THREE.DirectionalLight("#ffe8c6",4.9);isik.castShadow=true;isik.shadow.mapSize.set(kaba?2048:4096,kaba?2048:4096);const sc=isik.shadow.camera;sc.left=-345;sc.right=345;sc.top=230;sc.bottom=-230;sc.near=10;sc.far=1200;isik.shadow.bias=-.0006;isik.shadow.normalBias=.35;isik.target.position.set(300,-20,-157);isik.position.copy(isik.target.position).addScaledVector(GUNES,560);G.add(isik,isik.target);G.add(new THREE.HemisphereLight("#c4d6ec","#a08068",1.5));
 /* bitki ve taşlar */
 const B=S.bitki.filter((_,i)=>!kaba||i%3===0),y1=(x,y,f,c)=>c.setHSL(.15+.06*f,.16+.10*f,.50+.24*f);sac("cali_a",B.filter((_,i)=>i%5<2),y1,false);sac("cali_b",B.filter((_,i)=>i%5===2||i%5===3),y1,false);sac("agac",B.filter((_,i)=>i%5===4),y1,true);
 const serit=k=>{const r=S.serit,i=Math.max(0,Math.min(r.renk.length-1,Math.round((k-r.alt)/r.adim)));return LIN(r.renk[i])};Saha.serit=serit;
 const t1=(x,y,f,c)=>c.copy(serit(kotu(x,y)+V.ust+3)).multiplyScalar(2.0*(.7+.6*f));["a","b","c"].forEach((k,j)=>sac("kaya_"+k,S.kaya.filter((_,i)=>i%3===j),t1,true));
 /* patlatma deliği dizisi */
 const dl=[];for(let j=0;j<5;j++)for(let i=0;i<9;i++)dl.push([436+i*6.2+(j%2)*3.1,196+j*5.4]);const kg=new THREE.ConeGeometry(.75,.5,9),km=new THREE.InstancedMesh(kg,new THREE.MeshStandardMaterial({color:"#8f867c",roughness:1}),dl.length),mm=new THREE.Matrix4();dl.forEach(([x,y],i)=>km.setMatrixAt(i,mm.makeTranslation(x,kotu(x,y)+.2,-y)));km.castShadow=km.receiveShadow=true;G.add(km);
 /* su birikintisi */
 su=new THREE.Mesh(new THREE.CircleGeometry(1,48).rotateX(-Math.PI/2),new THREE.MeshStandardMaterial({color:"#4a4a3a",roughness:.12,metalness:0,envMapIntensity:.7}));su.scale.set(18.5,1,12);su.position.set(84,V.alt-V.ust-.75,-160);su.receiveShadow=true;G.add(su);
 yolKur();filoKur();tozKur();
 const kz=(x,y,yon,p,t)=>{const al=kur("eks_alt",x,y,yon),us=kur("eks_ust",x,y,yon);us.rotation.x=0;eks.push({al,us,x,y,p,t})};kz(133,213,.3,-1.0,1.25);kz(396,252,1.4,.0,2.5);
 Saha.sabit=[[kur("kamyon"),383,240,1.25],[kur("delici"),462,213,2.8],[kur("dozer"),842,285,-.9],[kur("pikap"),150,172,1.9],[kur("pikap"),350,205,.6],[kur("pikap"),-120,125,.2],[kur("pikap"),-126,125,.1],[kur("dozer"),178,212,.6],[kur("isik"),106,212,.7],[kur("isik"),420,238,-.6],[kur("tanker"),-108,178,3.1],[kur("kamyon"),-206,88,1.57],[kur("kamyon"),-206,100,1.57]];
 const ts=kur("tesis",520,-225),sn=kur("santiye",-160,160);ts.rotation.x=sn.rotation.x=0;
 sahne.add(G);dizi(0);hazir=true}
let sonKot=null;
function dizi(t){for(const[o,x,y,a]of Saha.sabit)koy(o,x,y,a);for(const e of eks){const z=kotu(e.x,e.y);e.al.position.y=e.us.position.y=z;const f=(t/26)%1,k=f<.3?0:f<.45?(f-.3)/.15:f<.6?1:f<.8?1-(f-.6)/.2:0,q=k*k*(3-2*k);e.us.rotation.y=e.p+(e.t-e.p)*q}}
function kare2(t,dt,kot){const k=kot<=V.alt?-1e4:kot-V.ust;if(k!==sonKot){sonKot=k;u.uKot.value=k;u.uKes.value.copy(Saha.serit(kot)).multiplyScalar(1.02)}su.visible=kot<=V.alt+.2;sur(t);dizi(t);tozYur(dt);toz.material.uniforms.h.value=cz.domElement.height/(2*Math.tan(kam.fov*Math.PI/360))}
return{G,yukle,kare:kare2,kotu,get hazir(){return hazir},SIS}})();
