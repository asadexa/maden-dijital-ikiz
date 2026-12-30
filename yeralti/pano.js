/* yeraltı panosu, kesit ve içeride gezinti */
let yerSecim=()=>{},yerVur=()=>null,yerGec=()=>{},yerBakis=()=>bakis(false),yerTikla=()=>{},yerHud=()=>{},disDonat=()=>{};
if(Yer){const Y=Yer.Y,st=Yer.st,NG=Y.galeri.length,D3=n=>n>=1e5?hac(n):say(n)+" m³";
 const kutu=Y.kenar.reduce((b,k)=>{k.c.forEach(q=>{for(let i=0;i<3;i++){b[i]=Math.min(b[i],q[i]);b[i+3]=Math.max(b[i+3],q[i])}});return b},[1e9,1e9,1e9,-1e9,-1e9,-1e9]),ort=[(kutu[0]+kutu[3])/2,(kutu[1]+kutu[4])/2,(kutu[2]+kutu[5])/2];
 yerBakis=k=>{const w=kap.clientWidth,h=kap.clientHeight,tan=Math.tan(kam.fov*Math.PI/360),en=kutu[3]-kutu[0]+30,boy=kutu[4]-kutu[1]+30,R=(b)=>Math.max(en/(2*tan*w/h),b/(2*tan))*1.12;
  if(k==="yplan")return{x:ort[0]-MX,y:0,z:MY-ort[1],t:0,f:.0001,r:R(boy)*1.1};
  if(k==="kesit")return{x:ort[0]-MX,y:ort[2]-V.ust+8,z:MY-ort[1]-10,t:-.32,f:1.2,r:Math.max(330,R(170)*1.02)};
  return{x:ort[0]-MX,y:ort[2]-V.ust,z:MY-ort[1],t:-.45,f:1.02,r:R(boy*.7+(kutu[5]-kutu[2])*.9)*1.1}};
 if(!OCAK)$("#dosyaAd").textContent=Y.dosya;$("#yerKunye").textContent=`${Y.dosya} çiziminden üretildi.`+(Y.sahne?" Bu yeraltı planını örnek olması için biz çizdik; gerçek bir madenin projesi değildir.":" Projeye göredir; sahada doğrulanmadı.");
 const tekB=Y.kenar.filter(k=>k.tek&&k.G.tur!=="kuyu").reduce((s,k)=>s+k.L,0),enK=Math.max(...Y.kacis.filter(q=>q!==null),0),uB=Y.kenar.length;
 function yerKart(){const s=st.sec,k=$("#yerKart");if(s<0){k.innerHTML=`<dl>${satir("Galeri ve kuyu",say(Y.ozet.boy)+" m")}${satir("Açılan boşluk",D3(Y.ozet.hacim))}${Y.oda.length?satir("Kazılacak odalar",D3(Y.ozet.oda)):""}${satir("Bağımsız çıkış",Y.cikis.length)}${Y.cikis.length?satir("Çıkışa en uzak nokta",say(enK)+" m")+satir("Tek kaçış yolu olan",say(tekB)+" m"):""}</dl><p class="not" style="margin:8px 0 0">Bir galeri veya oda seçince ölçüleri burada görünür.</p>`;return}
  if(s>=NG){const o=Y.oda[s-NG];k.innerHTML=`<b>${kac(o.ad)}</b><dl>${satir("Durum",o.kazildi?"Kazılmış":"Planlanan")}${satir("Kot",say(o.alt)+"–"+say(o.ust))}${satir("Hacim",D3(o.hacim))}</dl>`;return}
  const G=Y.galeri[s],m=G.olcu,e=Y.kenar.filter(q=>q.g===s),v=Math.max(...e.map(q=>q.v)),u=e.map(q=>Yer.uzak(q)).filter(q=>q!==null);
  k.innerHTML=`<b></b><dl>${satir("Uzunluk",say(m.boy,1)+" m")}${satir("Kesit",G.tur==="kuyu"?"Ø "+say(G.en,1)+" m":say(G.en,1)+" × "+say(G.boy,1)+" m")}${satir("Kesit alanı",say(m.alan,1)+" m²")}${satir("Kazı hacmi",D3(m.hacim))}${m.egim_yuzde?satir("Eğim","%"+say(m.egim_yuzde,1)):""}${satir("En yüksek hava hızı",v<.02?"Akış yok":say(v,2)+" m/s")}${u.length?satir("Çıkışa uzaklık",say(Math.min(...u))+" m"):""}</dl>`;k.querySelector("b").textContent=G.ad}
 function yerSec(i,git){st.sec=i;Yer.boya();yerKart();setTimeout(()=>Mh.isaretle());document.querySelectorAll("#yerListe button").forEach(b=>{const a=+b.dataset.i===i;b.setAttribute("aria-pressed",a);if(a&&!git)b.closest("details").open=true});
  if(git&&kip!=="ic"&&i>=0){let p,r;if(i>=NG){const o=Y.oda[i-NG];p=[o.p.reduce((s,q)=>s+q[0],0)/o.p.length,o.p.reduce((s,q)=>s+q[1],0)/o.p.length,(o.alt+o.ust)/2];r=120}else{const c=Y.kenar.filter(k=>k.g===i).flatMap(k=>k.c);p=[0,1,2].map(j=>(Math.min(...c.map(q=>q[j]))+Math.max(...c.map(q=>q[j])))/2);r=Math.max(110,Y.galeri[i].olcu.boy*1.5)}hedef={...g,x:p[0]-MX,y:kip==="yplan"?0:p[2]-V.ust,z:MY-p[1],r:Math.min(600,r)}}}
 /* renk ve kat seçimi */
 const RK=[["tur","Tür"],...(Y.fan!==null?[["hava","Hava hızı"]]:[]),...(Y.cikis.length?[["kacis","Kaçış uzaklığı"],["tek","Tek kaçış yolu"]]:[])];
 const dugmeler=(yer,l,sec)=>l.forEach(([k,y])=>{const b=document.createElement("button");b.textContent=y;b.dataset.k=k;b.onclick=()=>sec(k);$(yer).append(b)}),isaret=(yer,k)=>document.querySelectorAll(yer+" button").forEach(b=>b.setAttribute("aria-pressed",b.dataset.k===String(k)));
 function lejantY(){const L=$("#yerLejant"),r=(c,a,b)=>`<span class="rampa">${a}<i style="background:linear-gradient(90deg,${c})"></i>${b}</span>`;
  if(st.renk==="hava")L.innerHTML=r(Yer.HAVA,"0",say(Math.min(Yer.enHiz,6),1)+" m/s")+`<span><i style="background:#a9aeac"></i>Kendiliğinden hava gitmez, fan tüpü gerekir</span>`;
  else if(st.renk==="kacis")L.innerHTML=r(Yer.KACIS,"Çıkışta",say(Yer.enUzak)+" m");
  else if(st.renk==="tek")L.innerHTML=`<span><i style="background:#c2412a"></i>Bir göçükte çıkışı kapanabilir</span><span><i style="background:#8fb3a4"></i>En az iki ayrı yol</span>`;
  else{const v=new Set(Y.galeri.map(Yer.turu));if(Y.oda.some(o=>o.kazildi))v.add("oda");if(Y.oda.some(o=>!o.kazildi))v.add("plan");L.innerHTML=[...v].map(k=>`<span><i style="background:${Yer.TR[k][1]}"></i>${Yer.TR[k][0]}</span>`).join("")}}
 function renkSec(k){st.renk=k;isaret("#renkler",k);Yer.boya();Yer.oklar(0);lejantY()}function katSec(k){st.kat=k==="null"||k===null?null:+k;isaret("#katlar",st.kat);Yer.boya();Yer.oklar(0)}
 dugmeler("#renkler",RK,renkSec);dugmeler("#katlar",[[null,"Hepsi"],...Y.kat.slice(0,12).map(k=>[k,say(k)])],katSec);
 /* liste: kat kat */
 const grup=[["Rampa ve kuyular",[]],...Y.kat.map(k=>[`${k} katı`,[]])],bul=z=>{let e=1;Y.kat.forEach((k,i)=>{if(Math.abs(k-z)<Math.abs(Y.kat[e-1]-z))e=i+1});return e};
 Y.galeri.forEach((G,i)=>{const e=Y.kenar.find(k=>k.g===i);if(e)grup[G.tur==="galeri"?bul(e.c[0][2]):0][1].push([i,G.ad,Yer.TR[Yer.turu(G)][1]])});Y.oda.forEach((o,j)=>Y.kat.length&&grup[bul(o.alt)][1].push([NG+j,o.ad,Yer.TR[o.kazildi?"oda":"plan"][1]]));
 grup.forEach(([ad,l],n)=>{if(!l.length)return;const d=document.createElement("details"),s=document.createElement("summary"),u=document.createElement("ul");s.textContent=ad;u.className="dl";d.open=n===0;d.append(s,u);l.forEach(([i,a,c])=>{const li=document.createElement("li"),b=document.createElement("button"),x=document.createElement("i"),y=document.createElement("span"),z=document.createElement("span");x.style.background=c;y.textContent=a;z.className="deger";b.dataset.i=i;b.append(x,y,z);b.onclick=()=>{if(kip==="ic")gec("yag");yerSec(i,true)};li.append(b);u.append(li)});$("#yerListe").append(d)});
 yerSecim=yerSec;Y.uyari.forEach((u,i)=>{if(!i)$("#yerUyari").innerHTML="<h2>Çizim uyarıları</h2>";const p=document.createElement("p");p.className="not";p.textContent=u;$("#yerUyari").append(p)});
 /* içeride */
 const git=[["Girişe",()=>Yer.basla()]];{
  Y.kat.slice(0,8).forEach(z=>{const d=Y.kenar.find(k=>/KAT_GIRISI/i.test(k.G.katman)&&Math.abs(k.c[0][2]-z)<1)||Y.kenar.find(k=>k.G.tur==="galeri"&&k.L>12&&Math.abs(k.c[0][2]-z)<1);if(d)git.push([`${z} katı`,()=>Yer.gitYer(d)])});
  if(Y.sahne)git.push(["Yükleme yeri",()=>{const s=Y.sahne.yukleyici;yerKoy(s[0]+1.3,s[1]-10.5,s[2],.07)}],["Sığınak",()=>yerKoy(238.7,121,220,Math.PI)],["Delici",()=>{const s=Y.sahne.sabit[0];yerKoy(s[1]+Math.sin(s[4])*10,s[2]-Math.cos(s[4])*10,s[3]+1.4,s[4]-.12)}],["Hava kuyusu",()=>yerKoy(321,109.5,220,-2.42)])}
 function yerKoy(x,y,z,yaw){const e=Yer.yer(x,y,z,.3);if(e){Object.assign(Yer.ben,{x,y,z:e.z,yaw,eg:0,k:e.k,s:e.s})}Yer.rota=null}
 git.forEach(([a,f])=>{const b=document.createElement("button");b.textContent=a;b.onclick=()=>{if(kip!=="ic")gec("ic");f();turGoster();if(Yer.kacisAc)Yer.kacisAc=true};$("#gitler").append(b)});
 const turGoster=()=>{const a=!!Yer.rota;$("#tur").setAttribute("aria-pressed",a);$("#tur").textContent=a?"Turu durdur":"Tura çık"};Yer.turDur=turGoster;
 $("#tur").onclick=()=>{if(Yer.rota)Yer.rota=null;else Yer.turBasla();turGoster();yardimKapat()};$("#kacisB").onclick=()=>{Yer.kacisAc=!Yer.kacisAc;$("#kacisB").setAttribute("aria-pressed",Yer.kacisAc)};$("#basB").onclick=()=>{Yer.basla();Yer.rota=null;turGoster();if(Yer.kacisAc)Yer.kacisAc=true};
 let yk=0;const yardimKapat=()=>{$("#yardim").hidden=true;clearTimeout(yk)};
 addEventListener("keydown",e=>{const k=e.key.toLowerCase();if(kip!=="ic"||/^(input|textarea)$/i.test(e.target.tagName))return;if(["w","a","s","d","shift","arrowup","arrowdown","arrowleft","arrowright"].includes(k)){Yer.tus[k]=1;if(k!=="shift"){e.preventDefault();yardimKapat()}}if(k==="escape")gec("yag")});
 addEventListener("keyup",e=>{delete Yer.tus[e.key.toLowerCase()]});addEventListener("blur",()=>{for(const k in Yer.tus)delete Yer.tus[k]});
 document.querySelectorAll("#pad button").forEach(b=>{const k=b.dataset.tus;b.onpointerdown=e=>{b.setPointerCapture(e.pointerId);Yer.tus[k]=1;yardimKapat()};b.onpointerup=b.onpointercancel=()=>{delete Yer.tus[k]};b.oncontextmenu=e=>e.preventDefault()});
 let hz=0;yerHud=z=>{if(z-hz<120)return;hz=z;const b=Yer.ben,c=Yer.cikisM();$("#yeri").innerHTML=`<b></b>Kot ${say(b.z,1)}${c===null?"":` · En yakın çıkış ${say(c)} m`}${Y.fan===null?"":` · ${b.k.v<.02?"Hava akışı yok":`Hava ${say(b.k.v,1)} m/s`}`}`;$("#yeri b").textContent=b.k.G.ad;Yer.harita($("#mini"))};
 /* kesit */
 const kd=new THREE.Plane(new THREE.Vector3(0,0,-1),0),kt=new THREE.Plane(new THREE.Vector3(0,0,1),0),kr2=$("#kesitY");kr2.min=Math.ceil(V.sinir[1]);kr2.max=Math.floor(V.sinir[3]);kr2.value=kesitYer;let yuz=null,cam_=null;
 function kesitCiz(){kd.constant=MY-kesitYer;kt.constant=-kd.constant;/* z<=MY-y kalsın */
  if(!Saha||!Saha.hazir)return;const xs=[-9000];for(let x=-440;x<=1040;x+=1)xs.push(x);xs.push(9000);const p=[],ix=[];xs.forEach((x,i)=>{const h=x<-440||x>1040?0:Saha.kotu(x,kesitYer);p.push(x,h,-kesitYer,x,-900,-kesitYer);if(i)ix.push(i*2-2,i*2-1,i*2,i*2-1,i*2+1,i*2)});
  if(!yuz){const n=64,d=new Uint8Array(n*4);for(let i=0;i<n;i++){const c=Saha.serit(V.ust-60+i);d.set([c.r*255,c.g*255,c.b*255,255],i*4)}const tx=new THREE.DataTexture(d,n,1);tx.magFilter=tx.minFilter=THREE.LinearFilter;tx.needsUpdate=true;
   yuz=new THREE.Mesh(new THREE.BufferGeometry(),new THREE.ShaderMaterial({side:THREE.DoubleSide,uniforms:{s:{value:tx}},vertexShader:"varying vec3 p;void main(){p=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}",fragmentShader:`varying vec3 p;uniform sampler2D s;float hs(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453);}float gr(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(hs(i),hs(i+vec2(1,0)),f.x),mix(hs(i+vec2(0,1)),hs(i+vec2(1,1)),f.x),f.y);}
void main(){float k=p.y+gr(p.xz*vec2(.012,0.))*14.-7.+gr(p.xy*vec2(.05,.12))*4.;vec3 c=texture2D(s,vec2(clamp((k+60.)/64.,.01,.99),.5)).rgb;float n=gr(p.xy*.35)*.5+gr(p.xy*vec2(.9,1.4))*.3+gr(p.xy*vec2(.04,.5))*.35;c*=.62+.5*n;float d=abs(gr(p.xy*vec2(.05,.07)+gr(p.xy*.2)*.6)-.5);c*=mix(.72,1.,smoothstep(.0,.02,d));c*=mix(.42,1.,smoothstep(-190.,-20.,p.y));gl_FragColor=vec4(c*1.35,1.);
#include <tonemapping_fragment>
#include <colorspace_fragment>
}`}));yuz.frustumCulled=false;Saha.G.add(yuz);
   cam_=new THREE.Mesh(geo,new THREE.MeshBasicMaterial({color:"#cfe6e2",transparent:true,opacity:.13,depthWrite:false,side:THREE.DoubleSide,clippingPlanes:[kt]}));dik.add(cam_);
   Saha.G.traverse(o=>{if(o.isMesh&&o!==yuz&&o!==Saha.kub)(Array.isArray(o.material)?o.material:[o.material]).forEach(m=>{m.clippingPlanes=[kd]})})}
  yuz.geometry.dispose();const G=new THREE.BufferGeometry();G.setAttribute("position",new THREE.Float32BufferAttribute(p,3));G.setIndex(ix);yuz.geometry=G;boz=true}
 kr2.oninput=()=>{kesitYer=+kr2.value;kesitCiz()};$("#gir").onclick=()=>gec("ic");
 /* rampa ağzı, fan ve kaçış kuyusu yüzeyde */
 disDonat=()=>{if(!Yer.AG||!Y.sahne)return;const A=Yer.AG,f=6.5,w=Y.galeri[A.k.g].en/2+.3,u=Saha.u;u.uDelik.value.set(A.p[0],A.p[1],A.y[0],A.y[1]);u.uDelikB.value.set(w,3.4,f+7,A.p[2]-V.ust+Y.galeri[A.k.g].boy-.1);
  const ek=(ad,x,y,z,yon)=>{const o=Yer.arac(ad,Yer.K,"");o.position.set(x,z-V.ust,-y);o.rotation.y=yon;dis_.push(o)};ek("y_agiz",A.p[0]+A.y[0]*(f-1),A.p[1]+A.y[1]*(f-1),A.p[2]+.05,Math.atan2(-A.y[0],A.y[1]));
  /* püskürtme beton alın: çelik kemerle kaya arasındaki boşluğu kapatır */
  {const G=Y.galeri[A.k.g],b=G.en/2-.12,h=G.boy-.2,r=2.2,S=new THREE.Shape([[-4.6,-1.2],[4.6,-1.2],[4.6,8.4],[-4.6,8.4]].map(q=>new THREE.Vector2(...q))),H=new THREE.Path();H.moveTo(-b,.02);H.lineTo(-b,h-r);H.absarc(-b+r,h-r,r,Math.PI,Math.PI/2,true);H.lineTo(b-r,h);H.absarc(b-r,h-r,r,Math.PI/2,0,true);H.lineTo(b,.02);H.closePath();S.holes.push(H);
   const g=new THREE.ExtrudeGeometry(S,{depth:.7,bevelEnabled:false}),n=g.attributes.position.count;g.setAttribute("ao",new THREE.BufferAttribute(new Float32Array(n).fill(.75),1));const m=new THREE.Mesh(g,mal("beton")),s0=10.0,yon=Math.atan2(-A.y[0],A.y[1]);m.position.set(A.p[0]+A.y[0]*s0,A.p[2]-V.ust-Math.max(0,s0-10)*.14,-(A.p[1]+A.y[1]*s0));m.rotation.y=yon+Math.PI;m.receiveShadow=true;Yer.K.add(m);dis_.push(m)}
  Y.cikis.forEach(d=>{const q=Y.dugum[d];if(d===Y.fan)ek("y_fan",...q,.6);else if(q[2]>A.p[2]+5)ek("y_kacis",...q,0)})};
 const dis_=[];
 yerGec=(k,once)=>{const ic=k==="ic",ks=k==="kesit",yr=k==="yag"||k==="yplan",gz=k==="gez",shz=Saha&&Saha.hazir;kap.classList.toggle("icte",ic);$("#yuru").hidden=$("#mini").hidden=!ic;$("#pad").hidden=!(ic&&Yer.kaba);$("#kesitK").hidden=!ks;$("#icGit").hidden=!ic;$("#yerArac").hidden=ic;
  Yer.icU.kis.value=ic?1:.4;Yer.icU.fener.value=ic?1:0;Yer.T.visible=yr||ks;Yer.I.visible=ic||k==="saha"||ks||gz;const yakinK=(m,r)=>{const s=m.geometry.boundingSphere;return Yer.AG&&Math.hypot(s.center.x-Yer.AG.p[0],s.center.z+Yer.AG.p[1])<r};
  Yer.I.children.forEach(o=>{const duvar=Yer.kutuG.includes(o);if(o.isLight)o.visible=ic;else o.visible=ic||((k==="saha"||gz)&&(duvar?yakinK(o,75):Yer.kamyon&&o===Yer.kamyon.o))||(ks&&Yer.kamyon&&o===Yer.kamyon.o)});
  dis_.forEach(o=>o.visible=!yr&&(OCAK&&(k==="saha"||ks||ic||gz)));Yer.kenarC.visible=Yer.ortaC.visible=yr;Yer.kenarC.material.opacity=1;if(cam_)cam_.visible=ks;if(yuz)yuz.visible=ks;
  kam.fov=ic?70:38;kam.near=ic?.12:2;kam.far=ic&&!Saha?600:16000;kam.updateProjectionMatrix();clearTimeout(yk);$("#yardim").hidden=true;
  if(ic){if(!Yer.hazir){$("#yardim").hidden=false;$("#yardim").textContent="Galeriler hazırlanıyor…"}else{if(once!=="ic"&&!Yer.ben.k)Yer.basla();if(once!=="ic"){$("#yardim").hidden=false;$("#yardim").textContent=Yer.kaba?"Bakmak için sürükleyin, yürümek için okları veya zemini kullanın.":"Bakmak için sürükleyin. Yürümek için W A S D veya ok tuşları; Shift hızlandırır. Zemine tıklayınca oraya gidilir.";yk=setTimeout(()=>$("#yardim").hidden=true,6500)}turGoster()}}
  if(ks)kesitCiz();if(!ic&&once==="ic")Yer.rota=null;setTimeout(()=>{const n=$("#not");if(ic){teknik.visible=false;sahne.background=new THREE.Color(OCAK?"#050505":"#cdd6d8");sahne.fog=null;sahne.environment=null;cz.toneMapping=THREE.ACESFilmicToneMapping;cz.toneMappingExposure=1.08;cz.localClippingEnabled=false;n.hidden=true}else if(yr&&!Saha){sahne.background=ARKA;cz.toneMapping=THREE.NoToneMapping;teknik.visible=true}boz=true},0)};
 yerTikla=i=>{if(kip==="ic"){const v=i.intersectObjects(Yer.kutuG)[0];if(v){Yer.rota=null;turGoster();Yer.hedef=[v.point.x+MX,MY-v.point.z,14];yardimKapat()}return}
  const v=yerVur(i);yerSec(v?v.no:-1)};
 /* {p:[x,y,kot], no}: planda en yakın eksen, 3B'de görünen yüzey */
 yerVur=i=>{if(kip==="yplan"){const o=i.ray.intersectPlane(new THREE.Plane(new THREE.Vector3(0,1,0),0),new THREE.Vector3());if(!o)return null;const x=o.x+MX,y=MY-o.z;let en=6,r=null;Y.kenar.forEach(k=>{if(st.kat!==null&&!k.c.some(q=>Math.abs(q[2]-st.kat)<4))return;for(let j=1;j<k.c.length;j++){const a=k.c[j-1],b=k.c[j],dx=b[0]-a[0],dy=b[1]-a[1],l=dx*dx+dy*dy||1,t=Math.max(0,Math.min(1,((x-a[0])*dx+(y-a[1])*dy)/l)),d=Math.hypot(x-a[0]-dx*t,y-a[1]-dy*t);if(d<en){en=d;r={p:[a[0]+dx*t,a[1]+dy*t,a[2]+(b[2]-a[2])*t],no:k.g}}}});return r}
  const v=i.intersectObjects([...Yer.tMesh,...Yer.planOda.filter(q=>q.m.visible).map(q=>q.m.children[0])]).find(v=>{if(v.object.userData.oda!==undefined)return true;const k=Math.round(v.object.geometry.attributes.kim.getX(v.face.a));v.k=k;const e=Y.kenar[k],z=e?[Math.min(...e.c.map(q=>q[2])),Math.max(...e.c.map(q=>q[2]))]:[Y.oda[k-uB].alt+1,Y.oda[k-uB].ust-1];return st.kat===null||z[0]<st.kat+6&&z[1]>st.kat-3});
  return v?{p:[v.point.x+MX,MY-v.point.z,v.point.y+V.ust],no:v.object.userData.oda!==undefined?NG+v.object.userData.oda:v.k>=uB?NG+v.k-uB:Y.kenar[v.k].g}:null};
 yerKart();renkSec("tur");katSec(null)}
