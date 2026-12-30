/* node web/test_dil.js : kaynak koddaki Türkçe metinlerin İngilizce karşılığı var mı? Eksikleri listelemek için: --dok */
const fs=require("node:fs"),path=require("node:path"),A=require("node:assert/strict"),KOK=path.join(__dirname,"..");
const oku=y=>fs.readFileSync(path.join(KOK,y),"utf8").replace(/\r\n/g,"\n");
/* JS içindeki metinler; şablonlardaki ${...} yerine 7 konur, içindeki metinler ayrıca alınır */
function metinler(s){const r=[];let i=0,onceki="";const kod=dur=>{for(;i<s.length;){const c=s[i];if(dur&&c==="}"){i++;return}
  if(s.startsWith("//",i)){while(i<s.length&&s[i]!=="\n")i++}else if(s.startsWith("/*",i))i=s.indexOf("*/",i)+2;
  else if(c==='"'||c==="'"){let t="";for(i++;s[i]!==c;i++)t+=s[i]==="\\"?(s[++i]==="n"?"\n":s[i]):s[i];i++;r.push(t);onceki='"'}
  else if(c==="`"){let t="";for(i++;s[i]!=="`";){if(s.startsWith("${",i)){i+=2;onceki="{";kod(true);t+="7"}else if(s[i]==="\\"){t+=s[i+1]==="n"?"\n":s[i+1];i+=2}else t+=s[i++]}i++;r.push(t);onceki='"'}
  else if(c==="/"&&/[(,=:[!&|?{};>]/.test(onceki)){let k=false;for(i++;k||s[i]!=="/";i++){if(s[i]==="\\")i++;else if(s[i]==="[")k=true;else if(s[i]==="]")k=false}i++;onceki="/"}
  else if(c==="{"){i++;onceki="{";kod(true);onceki="}"}else{if(!/\s/.test(c))onceki=c;i++}}};kod(false);return r}
const html=s=>[...s.replace(/<(style|script)[\s\S]*?<\/\1>/g,"").matchAll(/>([^<]+)|(?:aria-label|title|placeholder|alt)="([^"]+)"/g)].map(m=>m[1]||m[2]);
const betik=s=>[...s.matchAll(/<script>([\s\S]*?)<\/script>/g)].map(m=>m[1]).join("\n").replace(/^%\w+%$/gm,"");
/* Python: ekrana giden iletiler */
const py=s=>[...s.replace(/"\s*\n\s+f?"/g,"").matchAll(/(?:hata=|append\(|CizimHatasi\(|oz = |bilgi =|kunye\([^"\n]*?|"rol": |"alinan": |\n +)f?"((?:[^"\\]|\\.)*)"/g)].map(m=>m[1].replace(/\{(?:[^{}]|\{[^}]*\})*\}/g,"7"));
const parca=t=>(t.includes("<")?[...html(">"+t),...[...t.matchAll(/(?:aria-label|title|placeholder|alt)="([^"]+)"/g)].map(m=>m[1])]:[t]).map(q=>q.trim()).filter(Boolean);
const TR=/[çğıöşüÇĞİÖŞÜ]/;
function hepsi(){const l=new Map(),ek=(y,d)=>d.flatMap(q=>/uniform |gl_Position|^[a-z]+="/.test(q)?[]:parca(q)).flatMap(q=>q.split("\n")).forEach(t=>{if(/[A-Za-zçğıöşüÇĞİÖŞÜ]{2}/.test(t)&&!l.has(t))l.set(t,y)});
 for(const y of["ocak/muhendis.js","ocak/gez.js","yeralti/pano.js","yeralti/yeralti.js"])ek(y,metinler(oku(y)));
 for(const y of["ocak/sablon.html","web/index.html","web/kaynaklar.html"]){ek(y,html(oku(y)));ek(y,metinler(betik(oku(y))))}
 const gez=q=>typeof q==="string"?[q]:q&&typeof q==="object"?Object.entries(q).flatMap(([k,d])=>["no","adres","resim","belge","url","sha256","indir","gorsel"].includes(k)?[]:gez(d)):[];
 ek("web/referanslar.json",gez(JSON.parse(oku("web/referanslar.json"))));for(const y of["web/sunucu.py","ocak/cizim.py","yeralti/galeri.py"])ek(y,py(oku(y)));return l}
if(process.argv.includes("--dok"))for(const[t,y]of hepsi())console.log(y.split("/").pop()+"\t"+JSON.stringify(t));
else{const D=require("./dil.js"),yer=k=>[...k.matchAll(/\{\d\}/g)].map(m=>m[0]).sort().join();D.dil("en");
 for(const S of[D.SOZLUK,D.SUNUCU])for(const[k,d]of Object.entries(S)){A.ok(d.trim(),k);A.equal(yer(k),yer(d),"değişkenler tutmuyor: "+k);A.ok(!TR.test(d),"çeviride Türkçe harf: "+d)}
 console.log("geçti sozluk_tutarli",Object.keys(D.SOZLUK).length+Object.keys(D.SUNUCU).length,"kayıt");
 /* Türkçe harfi olmayan Türkçe sözcükler de yakalanır */
 const SOZ=/\b(Kesit|Kot|kot|Hacim|Rapor|Galeri|Tarama|tarama|Alan|Nokta|Mesafe|Taban|Basamak|Yol|Rampa|Oda|oda|Kat|Dosya|Kaynak|Toplam|Kapat|Sil|Proje|Uygun|Tasar|yatay|Hepsi|Saha|Delici|Derinlik|Uzunluk|Durum|yok|ve|bir|bu)\b/,HARIC=new Set(["Türkçe","oda","#tarama"]);
 const eksik=[];for(const[t,y]of hepsi()){if(HARIC.has(t)||/\.(js|py|css)$/.test(t))continue;const c=D.cevir(t);if(TR.test(c)||SOZ.test(c))eksik.push(`${y}: ${t}  →  ${c}`)}
 A.deepEqual(eksik,[],"çevrilmemiş metin:\n"+eksik.join("\n"));console.log("geçti eksik_ceviri_yok",hepsi().size,"metin");
 for(const[t,e]of[["Kazı kotu 290: 2,1 milyon m³ kazılmış (%60)","Excavation elevation 290: 2,1 million m³ excavated (60%)"],["50 m derin ocak, 3.242.046 m³ kazı","50 m deep pit, 3,242,046 m³ excavation"],["Çapraz galeri 245 / 1","Crosscut 245 / 1"],["Rampa 3.dxf","Rampa 3.dxf"],["Kesiti yazmayan katmanlar 5×5 m kabul edildi: ANA_YOL","Layers without a cross-section were assumed to be 5×5 m: ANA_YOL"]])A.equal(D.cevir(t),e);
 D.dil("tr");A.equal(D.cevir("Kesit"),"Kesit");console.log("geçti ornek_ceviriler")}
