/* açık ocakta yürüyüş: zemin saha yükseklik modelinden; dik şev, sedde ve makineler engeldir */
const Gez=(()=>{if(!Saha)return null;
const TUS=Yer?Yer.tus:{},b={x:0,y:0,yaw:0,eg:0,z:0,var:false};let hedefN=null,tur=null,saat=0,once=null;const GOZ=1.75;
/* gidilecek yerler: x, y, bakış (kuzeyden saat yönünün tersine), eğim */
const YER={"Ocak tabanı":[150,193,1.1,.02],"Ekskavatör":[372,262,-2.1,.02],...(Yer&&Yer.AG?{"Yeraltı ağzı":[96,152,2.95,.02]}:{}),"Delici":[446,206,-1.2,.1],"Ocak kenarı":[356,322.5,2.6,-.18],"Rampa":[455,113,.85,-.08],"Kırıcı":[560,-196,2.1,.06],"Döküm sahası":[790,232,-1.5,.0],"Şantiye":[-124,128,.95,.04]};
const filo=()=>Saha.filo.filter(f=>f.p);
const kut=[[-176,149,-144,171],[506,-233,534,-217],[484,-235,497,-222]],yk=(x,y)=>Saha.kotu(x,y)+V.ust;
const makine=()=>[...Saha.sabit.map(([o,x,y])=>[x,y,3.4]),[133,213,4.2],[396,252,4.2],...filo().map(f=>[f.p[0],f.p[1],3.9])];
/* bir adım atılabilir mi: 1,1 m içindeki yükselme/alçalma 40 dereceyi geçmesin */
function olur(x,y,nx,ny){const[a,c,d,e]=Saha.kutu;if(nx<a+25||nx>d-25||ny<c+25||ny>e-25)return false;const l=Math.hypot(nx-x,ny-y)||1e-6,ux=(nx-x)/l,uy=(ny-y)/l,z=yk(x,y);if(Math.abs(yk(x+ux*1.1,y+uy*1.1)-z)>.95||Math.abs(yk(nx,ny)-z)>Math.max(.5,l*1.1))return false;
 if(kut.some(k=>nx>k[0]&&nx<k[2]&&ny>k[1]&&ny<k[3]))return false;return!makine().some(m=>{const u=Math.hypot(nx-m[0],ny-m[1]);return u<m[2]&&u<Math.hypot(x-m[0],y-m[1])})}
function git(ad){const[x,y,yaw,eg]=YER[ad];Object.assign(b,{x,y,yaw,eg,z:yk(x,y),var:true});hedefN=tur=null;boz=true}
/* araçla tur: ocak tabanından döküm sahasına nakliye yolu */
function turBasla(){tur=tur?null:{s:0}}
function yuru(dt){const h=(TUS.shift?11:3.6)*dt;let ix=0,iz=0;if(TUS.w||TUS.arrowup)iz++;if(TUS.s||TUS.arrowdown)iz--;if(TUS.d)ix++;if(TUS.a)ix--;if(TUS.arrowleft)b.yaw+=1.7*dt;if(TUS.arrowright)b.yaw-=1.7*dt;if(ix||iz)hedefN=tur=null;
 if(tur){tur.s+=11*dt;const L=Saha.yolBoy(),p=Saha.yolNokta(Math.min(L-1,tur.s)),q=Saha.yolNokta(Math.min(L-.5,tur.s+16));if(tur.s>=L-18){tur=null;return}b.x=p[0];b.y=p[1];const hy=Math.atan2(-(q[0]-p[0]),q[1]-p[1]);let f=((hy-b.yaw+Math.PI)%6.28319+6.28319)%6.28319-Math.PI;b.yaw+=f*Math.min(1,dt*1.6);b.eg+=(-.06-b.eg)*Math.min(1,dt);const z=yk(b.x,b.y)+1.6;b.z+=(z-b.z)*Math.min(1,dt*5);return}
 let vx=0,vy=0;const s=Math.sin(b.yaw),c=Math.cos(b.yaw);if(ix||iz){const l=Math.hypot(ix,iz);vx=(-s*iz+c*ix)/l*h;vy=(c*iz+s*ix)/l*h}else if(hedefN){const dx=hedefN[0]-b.x,dy=hedefN[1]-b.y,l=Math.hypot(dx,dy);if(l<.5||(hedefN[2]-=dt)<0)hedefN=null;else{const k=Math.min(l,dt*7);vx=dx/l*k;vy=dy/l*k}}
 if(vx||vy){const n=[[vx,vy],[vx*.7-vy*.7,vy*.7+vx*.7],[vx*.7+vy*.7,vy*.7-vx*.7]].find(q=>olur(b.x,b.y,b.x+q[0],b.y+q[1]));if(n){b.x+=n[0];b.y+=n[1]}else hedefN=null}
 b.z+=(yk(b.x,b.y)-b.z)*Math.min(1,dt*10)}
const _i=new THREE.Raycaster(),_a=new THREE.Vector3(0,-1,0);
function nerede(){const o=new THREE.Vector3(b.x-MX,50,MY-b.y);_i.set(o,_a);const v=_i.intersectObject(tasarim)[0];return v?V.oge[UO[v.faceIndex]]:null}
/* yaklaşan kamyon durur */
function yolVer(){return filo().some(f=>{const dx=b.x-f.p[0],dy=b.y-f.p[1],on=-Math.sin(f.yon)*dx+Math.cos(f.yon)*dy,yan=Math.cos(f.yon)*dx+Math.sin(f.yon)*dy;return!tur&&f.hiz&&on>0&&on<22&&Math.abs(yan)<4.6})}
function kare(dt){yuru(dt);const cy=Math.cos(b.eg);kam.position.set(b.x-MX,b.z-V.ust+GOZ,MY-b.y);kam.lookAt(kam.position.x-Math.sin(b.yaw)*cy,kam.position.y+Math.sin(b.eg),kam.position.z-Math.cos(b.yaw)*cy);
 if(Yer&&Yer.AG&&Yer.hazir&&!tur){const A=Yer.AG,dx=b.x-A.p[0],dy=b.y-A.p[1],s=dx*A.y[0]+dy*A.y[1],yan=Math.abs(dx*A.y[1]-dy*A.y[0]);if(s>.2&&s<8&&yan<2.3&&Math.abs(b.z-A.p[2])<4){const e=Yer.yer(A.p[0]+A.y[0]*Math.max(s,1.5),A.p[1]+A.y[1]*Math.max(s,1.5),A.p[2],.1);if(e){Object.assign(Yer.ben,{x:A.p[0]+A.y[0]*Math.max(s,1.5),y:A.p[1]+A.y[1]*Math.max(s,1.5),z:e.z,yaw:b.yaw,eg:b.eg,k:e.k,s:e.s});gec("ic");$("#yardim").hidden=true}}}}
/* yeraltından dışarı: ağza varınca ileri yürüyen sahaya çıkar */
function icten(){if(!Yer.AG||Yer.rota||!Saha.hazir)return;const A=Yer.AG,e=Yer.ben,dx=e.x-A.p[0],dy=e.y-A.p[1],s=dx*A.y[0]+dy*A.y[1],disa=-(-Math.sin(e.yaw)*A.y[0]+Math.cos(e.yaw)*A.y[1]);if(s<.9&&Math.hypot(dx,dy)<4&&disa>0&&(TUS.w||TUS.arrowup)){Object.assign(b,{x:A.p[0]-A.y[0]*1.2+dx-s*A.y[0],y:A.p[1]-A.y[1]*1.2+dy-s*A.y[1],yaw:e.yaw,eg:e.eg,var:true});b.z=yk(b.x,b.y);hedefN=tur=null;gec("gez");$("#yardim").hidden=true}}
function harita(c){const x=c.getContext("2d"),r=devicePixelRatio||1,w=c.clientWidth,h=c.clientHeight;if(c.width!==w*r|0){c.width=w*r;c.height=h*r}x.setTransform(r,0,0,r,0,0);x.clearRect(0,0,w,h);const o=.42,X=q=>w/2+(q[0]-b.x)*o,Z=q=>h/2-(q[1]-b.y)*o;x.lineWidth=1;x.strokeStyle="rgba(233,239,236,.75)";V.cizgi.forEach(c=>{x.beginPath();c.forEach((q,i)=>i?x.lineTo(X(q),Z(q)):x.moveTo(X(q),Z(q)));x.stroke()});x.fillStyle="#f0b53a";filo().forEach(f=>x.fillRect(X(f.p)-2.5,Z(f.p)-2.5,5,5));if(Yer&&Yer.AG){x.fillStyle="#6fb4e0";x.beginPath();x.arc(X(Yer.AG.p),Z(Yer.AG.p),4,0,7);x.fill()}
 x.save();x.translate(w/2,h/2);x.rotate(-b.yaw);x.fillStyle="#ff7a1a";x.beginPath();x.moveTo(0,-8);x.lineTo(5.5,6);x.lineTo(0,3);x.lineTo(-5.5,6);x.fill();x.restore()}
let hz=0;function hud(z){if(z-hz<150)return;hz=z;const o=nerede(),k=$("#yeri");k.innerHTML=`<b></b>Kot ${say(b.z,1)} · ${o?"Ocak ağzından "+say(V.ust-b.z)+" m aşağıda":"Ocak dışında"}`;k.querySelector("b").textContent=o?o.ad:"Saha";const t=!!tur;$("#gezTur").setAttribute("aria-pressed",t);$("#gezTur").textContent=t?"Turu durdur":"Araçla tur";harita($("#mini"))}
addEventListener("keydown",e=>{const k=e.key.toLowerCase();if(kip!=="gez"||/^(input|textarea)$/i.test(e.target.tagName))return;if(["w","a","s","d","shift","arrowup","arrowdown","arrowleft","arrowright"].includes(k)){TUS[k]=1;if(k!=="shift"){e.preventDefault();$("#yardim").hidden=true}}if(k==="escape")gec("saha")});
if(!Yer){addEventListener("keyup",e=>{delete TUS[e.key.toLowerCase()]});addEventListener("blur",()=>{for(const k in TUS)delete TUS[k]})}
for(const ad in YER){const d=document.createElement("button");d.textContent=ad;d.onclick=()=>{if(kip!=="gez")gec("gez");git(ad)};$("#gezGitler").append(d)}
$("#gezTur").onclick=()=>{turBasla();$("#yardim").hidden=true};$("#gezGir").onclick=()=>git("Yeraltı ağzı");if(!Yer||!Yer.AG)$("#gezGir").hidden=true;
return{b,git,kare,hud,icten,yolVer,YER,set hedef(q){hedefN=q;tur=null},get tur(){return tur},olur}})();
