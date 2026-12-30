/* node ocak/test_hesap.js : hesap.js'i elle bilinen şekillerle ve örnek madenin verisiyle sınar */
const A=require("node:assert/strict"),fs=require("node:fs"),path=require("node:path"),H=require("./hesap.js");
const yakin=(a,b,p,m)=>A.ok(Math.abs(a-b)<=p,`${m||""} ${a} ≠ ${b}`);
/* kare ocak: taban 40 m (kot 0), ağız 60 m (kot 20); her yan 10 m yatay, 20 m düşey */
const T=[[-20,-20,0],[20,-20,0],[20,20,0],[-20,20,0]],U=[[-30,-30,20],[30,-30,20],[30,30,20],[-30,30,20]],D=(a,b,c,d)=>[a,b,c,a,c,d].flat();
const ocak=Float32Array.from([...D(...T),...[0,1,2,3].flatMap(i=>D(U[i],U[(i+1)%4],T[(i+1)%4],T[i]))]);
const T_={
 kesit_ve_sev(){const par=H.kesit(ocak,null,[-40,3],[40,3]),z=H.profil(par,80,.5);A.ok(Number.isNaN(z[0])&&Number.isNaN(z[160]));yakin(z[80],0,1e-5);yakin(z[20],20,1e-4);yakin(z[30],10,1e-4);
  const s=H.genelSev(z,.5);for(const y of[s.sol,s.sag]){yakin(y.aci,Math.atan2(20,10)*180/Math.PI,.01);yakin(y.h,20,1e-4)}},
 capraz_kesit(){const z=H.profil(H.kesit(ocak,null,[-30,-30],[30,30]),Math.hypot(60,60),.1);yakin(H.genelSev(z,.1).sol.aci,Math.atan2(20,Math.SQRT2*10)*180/Math.PI,.5)},
 profil_farki(){const r=H.profilFarki([0,0,0,0],[1,-2,NaN,3],.5);yakin(r.kalan,2,1e-9);yakin(r.fazla,1,1e-9)},
 izgara(){const g=H.izgara(ocak,null,[-40,-40,40,40],1),al=(x,y)=>(y+40)*80+x+40;yakin(g.z[al(5,5)],0,1e-5);yakin(g.z[al(24,0)],9,1e-4);A.equal(g.u[al(35,0)],-1);A.ok(g.u[al(5,5)]<2)},
 uyum(){/* 10×20 m düzlük, kot 10: yarısında 2 m kazılacak, yarısı 1 m fazla kazılmış */
  const k=(x,z)=>D([x,0,z],[x+10,0,z],[x+10,10,z],[x,10,z]),g=p=>H.izgara(p,null,[0,0,20,10],.5),t=g([...k(0,10),...k(10,10)]),s=g([...k(0,12),...k(10,9)]),r=H.uyum(t,s,.5,[0,11,20],q=>q<2?0:1);
  yakin(r.alan,200,1e-9);yakin(r.kalan,200,1e-3);yakin(r.fazla,100,1e-3);yakin(r.dilim[0].kalan,100,1e-3);yakin(r.dilim[1].kalan,100,1e-3);yakin(r.dilim[0].fazla,100,1e-3);yakin(r.oge.get(1).fazla,100,1e-3);A.equal(r.oge.get(0).fazla,0);A.equal(H.uyum(t,s,2,[0,20],()=>0).uygun,200)},
 olcum(){const m=H.mesafe([0,0,0],[30,40,5]);yakin(m.yatay,50,1e-9);yakin(m.egim,10,1e-9);yakin(m.yon,36.87,.01);const a=H.alan([[0,0,1],[10,0,1],[10,5,1],[0,5,1]]);yakin(a.alan,50,1e-9);yakin(a.cevre,30,1e-9)},
 cikti(){A.deepEqual([3,7,.13,100].map(H.adim),[5,10,.2,100]);A.equal(H.csv([["a",1.5],["=1+1",NaN]]),'\ufeff"a";1,5\r\n"\'=1+1";');A.equal(H.csv([["a",1.5]],true),'\ufeff"a",1.5');A.match(H.dxf([{katman:"K",nokta:[[1,2,3]]}]),/POLYLINE[\s\S]*\r\n1\.000\r\n[\s\S]*EOF/)},
 sayfa_betikleri_derlenir(){/* betikler aynı kapsamı paylaşır; ad çakışması da burada yakalanır */
  const s=fs.readFileSync(path.join(__dirname,"ikiz.html"),"utf8").replace(/\r\n/g,"\n"),b=[...s.matchAll(/<script>\n([\s\S]*?)<\/script>/g)].map(m=>m[1]).filter(t=>/^"use strict"|const\{cevir/m.test(t));A.equal(b.length,2);require("node:vm").compileFunction(b.join("\n"))},
 ornek_maden(){const s=fs.readFileSync(path.join(__dirname,"ikiz.html"),"utf8"),i=s.indexOf('type="application/json">',s.indexOf('id="veri"'))+24,V=JSON.parse(s.slice(i,s.indexOf("</script>",i))),coz=(b,K)=>{const d=Buffer.from(b,"base64");return new K(d.buffer.slice(d.byteOffset,d.byteOffset+d.length))};
  const N=coz(V.nokta,Float32Array),I=coz(V.ucgen,Uint32Array),q=coz(V.tarama.nokta,Uint16Array),p=Float32Array.from(q,(k,n)=>k*V.tarama.olcek+V.tarama.kok[n%3]),d=Float32Array.from([...I].flatMap(k=>[N[k*3],N[k*3+1],N[k*3+2]])),O=coz(V.ucgenOge,Uint16Array);
  const kot=[V.dilim[0].alt,...V.dilim.map(k=>k.ust)],r=H.uyum(H.izgara(d,null,V.sinir,.5),H.izgara(p,coz(V.tarama.ucgen,Uint32Array),V.sinir,.5),.5,kot,t=>O[t]),o=V.tarama.ozet;
  console.log("   kalan",Math.round(r.kalan),"/",Math.round(o.kalan)," fazla",Math.round(r.fazla),"/",Math.round(o.fazla));
  A.ok(Math.abs(r.kalan/o.kalan-1)<.02);A.ok(Math.abs(r.fazla/o.fazla-1)<.05);yakin(r.dilim.reduce((s,k)=>s+k.kalan-k.fazla,0),r.kalan-r.fazla,2);
  /* paralel kesitlerden hacim, tasarımın tam hacmiyle tutmalı */
  let h=0;for(let y=V.sinir[1]+1;y<V.sinir[3];y+=2)for(const z of H.profil(H.kesit(N,I,[V.sinir[0]-5,y],[V.sinir[2]+5,y]),V.sinir[2]-V.sinir[0]+10,1))if(z<V.ust)h+=(V.ust-z)*2;
  console.log("   kesitten hacim",Math.round(h),"/",V.hacim.at(-1));A.ok(Math.abs(h/V.hacim.at(-1)-1)<.005)}};
for(const[ad,t]of Object.entries(T_)){t();console.log("geçti",ad)}
