/* Mühendislik hesapları: kesit, genel şev açısı, tarama uyumu, ölçüm. Ekrandan bağımsızdır; test: node ocak/test_hesap.js */
const Hesap=(()=>{
/* Düşey düzlemle kesişim. p: köşe dizisi (x,y,z), idx: üçgen dizini veya null, a→b: plan doğrusu.
   al(p,i) köşeyi [x,y,z] verir. Sonuç: [s0,z0,s1,z1] parçaları, s doğru üstündeki uzaklık. */
const duzAl=(p,i)=>[p[i*3],p[i*3+1],p[i*3+2]];
function kesit(p,idx,a,b,al=duzAl){const L=Math.hypot(b[0]-a[0],b[1]-a[1]),r=[];if(!L)return r;const dx=(b[0]-a[0])/L,dy=(b[1]-a[1])/L,n=idx?idx.length:p.length/3,k=[0,0,0],u=[0,0,0];
 for(let t=0;t<n;t+=3){for(let j=0;j<3;j++){k[j]=al(p,idx?idx[t+j]:t+j);u[j]=(k[j][1]-a[1])*dx-(k[j][0]-a[0])*dy}
  if(u[0]>=0===u[1]>=0&&u[1]>=0===u[2]>=0)continue;const q=[];
  for(let j=0;j<3;j++){const m=(j+1)%3;if(u[j]>=0===u[m]>=0)continue;const f=u[j]/(u[j]-u[m]),A=k[j],B=k[m];q.push((A[0]+(B[0]-A[0])*f-a[0])*dx+(A[1]+(B[1]-A[1])*f-a[1])*dy,A[2]+(B[2]-A[2])*f)}
  let[s0,z0,s1,z1]=q;if(s0>s1)[s0,z0,s1,z1]=[s1,z1,s0,z0];if(s1<=0||s0>=L)continue;const z=s=>s1-s0<1e-9?z0:z0+(z1-z0)*(s-s0)/(s1-s0);
  r.push([Math.max(0,s0),z(Math.max(0,s0)),Math.min(L,s1),z(Math.min(L,s1))])}
 return r.sort((x,y)=>x[0]-y[0])}
/* tek değerli yüzey (tasarım, tarama) için eşit aralıklı kot dizisi; yüzey yoksa NaN */
function profil(par,L,adim){const n=Math.floor(L/adim+1e-9)+1,z=new Float64Array(n).fill(NaN);
 for(const[s0,z0,s1,z1]of par)for(let i=Math.ceil(s0/adim-1e-6);i<=s1/adim+1e-6&&i<n;i++){const h=s1-s0<1e-9?Math.max(z0,z1):z0+(z1-z0)*Math.min(1,Math.max(0,(i*adim-s0)/(s1-s0)));if(!(z[i]>=h))z[i]=h}return z}
/* taban ucundan ocak ağzına genel şev açısı; kesit üstünde ölçülür */
function genelSev(z,adim){let en=Infinity;for(const h of z)if(h<en)en=h;if(en===Infinity)return null;const i0=z.findIndex(h=>h<=en+.05);let i1=i0;z.forEach((h,i)=>{if(h<=en+.05)i1=i});
 const yan=(i,y)=>{let ust=-Infinity,yer=i;for(let j=i;j>=0&&j<z.length;j+=y)if(z[j]>ust+.05){ust=z[j];yer=j}const h=ust-en,d=Math.abs(yer-i)*adim;return h>1&&d>0?{h,d,aci:Math.atan2(h,d)*180/Math.PI,s0:i*adim,s1:yer*adim,z0:en,z1:ust}:null};
 return{sol:yan(i0,-1),sag:yan(i1,1)}}
/* iki profil arasında kazılacak ve fazla kazılmış alan (m²) */
function profilFarki(t,g,adim){let kalan=0,fazla=0;for(let i=0;i<t.length;i++){const f=g[i]-t[i];if(f>0)kalan+=f*adim;else if(f<0)fazla-=f*adim}return{kalan,fazla}}
/* yüzeyin eşit aralıklı plan ızgarasındaki en üst kotu (z) ve oradaki üçgen (t); yüzey yoksa NaN / -1 */
function izgara(p,idx,[x0,y0,x1,y1],adim){const nx=Math.ceil((x1-x0)/adim),ny=Math.ceil((y1-y0)/adim),z=new Float32Array(nx*ny).fill(NaN),u=new Int32Array(nx*ny).fill(-1),n=idx?idx.length:p.length/3;
 for(let t=0;t<n;t+=3){const[i,j,k]=[0,1,2].map(q=>(idx?idx[t+q]:t+q)*3),ax=p[i],ay=p[i+1],bx=p[j]-ax,by=p[j+1]-ay,cx=p[k]-ax,cy=p[k+1]-ay,D=bx*cy-by*cx;if(Math.abs(D)<1e-12)continue;
  const c0=Math.max(0,Math.ceil((ax+Math.min(0,bx,cx)-x0)/adim-.5)),c1=Math.min(nx-1,Math.floor((ax+Math.max(0,bx,cx)-x0)/adim-.5)),r0=Math.max(0,Math.ceil((ay+Math.min(0,by,cy)-y0)/adim-.5)),r1=Math.min(ny-1,Math.floor((ay+Math.max(0,by,cy)-y0)/adim-.5));
  for(let r=r0;r<=r1;r++)for(let c=c0;c<=c1;c++){const x=x0+(c+.5)*adim-ax,y=y0+(r+.5)*adim-ay,v=(x*cy-y*cx)/D,w=(bx*y-by*x)/D;if(v<-1e-6||w<-1e-6||v+w>1+1e-6)continue;const h=p[i+2]+v*(p[j+2]-p[i+2])+w*(p[k+2]-p[i+2]),m=r*nx+c;if(!(z[m]>=h)){z[m]=h;u[m]=t/3}}}
 return{z,u,nx,ny,adim}}
/* Taramanın (g) tasarıma (t) göre düşey farkı; aynı ızgarada. kot: artan dilim sınırları, oge: üçgen no → öğe no */
function uyum(t,g,tol,kot,oge){const A=t.adim**2,yeni=()=>({alan:0,uygun:0,kalanAlan:0,fazlaAlan:0,kalan:0,fazla:0,top:0}),r={...yeni(),tasarimAlan:0,dilim:kot.slice(1).map(()=>({kalan:0,fazla:0})),oge:new Map(),kutu:new Map()};
 for(let i=0;i<t.z.length;i++){const d=t.z[i],s=g.z[i];if(d!==d)continue;r.tasarimAlan+=A;const f=s-d;if(f!==f)continue;const o=oge(t.u[i]);let e=r.oge.get(o);if(!e)r.oge.set(o,e=yeni());
  for(const q of[r,e]){q.alan+=A;q.top+=f*A;q[f>tol?"kalanAlan":f<-tol?"fazlaAlan":"uygun"]+=A;if(f>0)q.kalan+=f*A;else q.fazla-=f*A}
  const ust=Math.max(s,d),alt=Math.min(s,d);r.dilim.forEach((b,n)=>{const v=Math.min(ust,n===kot.length-2?Infinity:kot[n+1])-Math.max(alt,n?kot[n]:-Infinity);if(v>0)b[f>0?"kalan":"fazla"]+=v*A});
  const b=Math.floor(f);r.kutu.set(b,(r.kutu.get(b)||0)+A)}
 return r}
const mesafe=(a,b)=>{const yatay=Math.hypot(b[0]-a[0],b[1]-a[1]),dz=b[2]-a[2];return{yatay,dz,egik:Math.hypot(yatay,dz),egim:yatay?100*dz/yatay:NaN,aci:Math.atan2(dz,yatay)*180/Math.PI,yon:(Math.atan2(b[0]-a[0],b[1]-a[1])*180/Math.PI+360)%360}};
function alan(p){let a=0,c=0;p.forEach((q,i)=>{const w=p[(i+1)%p.length];a+=(q[0]-p[0][0])*(w[1]-p[0][1])-(w[0]-p[0][0])*(q[1]-p[0][1]);c+=Math.hypot(w[0]-q[0],w[1]-q[1])});return{alan:Math.abs(a)/2,cevre:c,kot:p.reduce((s,q)=>s+q[2],0)/p.length}}
/* 1-2-5 dizisinden, en az x olan adım */
const adim=x=>{const u=10**Math.floor(Math.log10(x));return[1,2,5,10].map(k=>k*u).find(k=>k>=x*(1-1e-9))};
/* Excel'e uygun CSV: Türkçede noktalı virgül ve ondalık virgül, İngilizcede virgül ve nokta. Formül gibi başlayan metin zararsızlaştırılır */
const csv=(s,en=false)=>"\ufeff"+s.map(r=>r.map(h=>typeof h==="number"?(Number.isFinite(h)?String(+h.toFixed(3)).replace(".",en?".":","):""):`"${String(h??"").replace(/^[=+\-@\t\r]/,"'$&").replace(/"/g,'""')}"`).join(en?",":";")).join("\r\n");
/* R12 DXF: [{katman, kapali, nokta:[[x,y,z]]}] */
const dxf=c=>["0","SECTION","2","ENTITIES",...c.flatMap(({katman,kapali,nokta})=>["0","POLYLINE","8",katman,"66","1","10","0","20","0","30","0","70",kapali?"9":"8",...nokta.flatMap(q=>["0","VERTEX","8",katman,"10",q[0].toFixed(3),"20",q[1].toFixed(3),"30",(q[2]||0).toFixed(3),"70","32"]),"0","SEQEND","8",katman]),"0","ENDSEC","0","EOF",""].join("\r\n");
return{kesit,profil,genelSev,profilFarki,izgara,uyum,mesafe,alan,adim,csv,dxf}})();
if(typeof module!=="undefined")module.exports=Hesap;
