# Açık Ocak Pilotu: 2B Çizimden 3B İkiz

Tarih: 30 Aralık 2026 · Veri: [Kirra-2D](https://github.com/brentbuffham/Kirra-2D) deposundaki `playpit2023.dxf` (MIT, © 2023 Brent Buffham)

## Sonuç

**Kotlu bir ocak çiziminden, başka veri olmadan, ölçülebilir 3B ikiz çıkıyor.** `ocak/ikiz.html` dosyasına çift tıklayın; internet gerekmez.

![Örnek ocak](acik-ocak-pilotu.png)

Çizimde yalnız 15 çizgi var. Katman adı, renk veya ayar verilmeden, sadece geometriden okunanlar:

| Ölçü | Bulunan |
|---|---|
| Derinlik | 50 m, 10 m'lik 5 dilim (320–270) |
| Şev açısı | 65° |
| Basamak genişliği | 6 m (310 ve 300 kotları), 12 m (290) |
| Yol | 25 m geniş, %9,4–10,0 eğim, 5 parça |
| Toplam kazı | 3,24 milyon m³ |

## Neye güvenilir, neye güvenilmez?

**Sınandı** (`ocak/test_cizim.py`, 10 test):

- Yüzey, çizimdeki her çizginin üstünden geçiyor (en büyük fark < 5 cm); delik veya üst üste binme yok.
- Hacim, elle hesaplanan basit bir ocakta birebir; örnek ocakta iki ayrı yöntemle %0,2 içinde aynı.
- Aynı ocağın renksiz ve katman adları anlamsız ikinci çizimi (`testpit.dxf`) aynı sonucu veriyor.
- Kotsuz çizimde model üretilmiyor; kotu çelişen çizgiler ve eğik ocak ağzı uyarıyla bildiriliyor.

**Bilinmesi gerekenler:**

- **Bu gerçek bir maden projesi değil**, bir yazılımın örnek çizimi. Çok temiz; sahadan gelen dosya daha dağınık olacaktır.
- **İlk arazi çizimde yok.** 320 kotunda düz arazi varsayıldı; toplam kazı buna bağlı.
- Kazı kaydırıcısı ocağı kat kat, yukarıdan aşağıya iner. Gerçek iş programı değildir.
- Cevher/dekapaj ayrımı yok; bunun için jeolojik model veya kesit gerekir.
- Model şev güvenliği hakkında bir şey söylemez.

## Saha görünümü

![Saha görünümü](acik-ocak-saha.jpg)

Aynı kare, proje çizgileriyle:

![Proje çizgileri](acik-ocak-saha-cizgi.jpg)

Sahada yürürken:

![Yürüyüş](acik-ocak-yuruyus.jpg)

Tabandan yakın plan:

![Yakın plan](acik-ocak-saha-yakin.jpg)

"Sahada gez" sekmesinde ocakta yürünür (W A S D, zemine tıklama, "Araçla tur"); dik şevler, seddeler ve makineler engeldir, yeraltı ağzından içeri kesintisiz girilir. "Saha" sekmesi aynı ocağı çalışan bir maden gibi gösterir. Tıklama, kazı kaydırıcısı ve proje çizgileri burada da çalışır.

| Gerçek veriden | Temsili |
|---|---|
| Ocağın biçimi, basamaklar, yollar, kotlar: çizimden | Kaya kırıkları, dip döküntüsü, emniyet seddeleri |
| Kaya ve toprak renkleri: gerçek bir ocağın uydu görüntüsünden ölçüldü | Hangi kayanın hangi kotta olduğu (jeoloji verisi yok) |
| Çevredeki çalılık: uydu görüntüsü | Döküm sahası, kırıcı, şantiye, dış yollar |
| Yakın plan doku: gerçek yüzey taramaları (Poly Haven) | Kamyon, ekskavatör, delici ve hareketleri |

- Süsleme ölçüleri değiştirmez: tıklama kartı, liste ve hacimler hep tasarım yüzeyinden hesaplanır.
- Basamak ve tabanlarda görünen yüzey tasarımdan ortanca **0,10 m**, noktaların %95'inde en çok **0,93 m** ayrılır (döküntü, sedde ve yığınlar yüzünden).
- Makine, tesis, taş ve bitki modellerini Codex (gpt-6.3-astra) Blender'da yaptı; betikler `ocak/blender/modeller/` altında. Şev yüzünün dokusu Blender'da kırık bloklardan kuruldu (`kaya_yuzu.py`); makinelerin pas, kir ve çizikleri fotoğraf dokusundan gelir.
- Kamyon ve ekskavatör belirli bir markanın kopyası değildir; ölçüler yaklaşık 100 ve 120 tonluk sınıfa göredir.

**Çizim nerede?** Koordinatlar UTM 50. güney diliminde okunursa Batı Avustralya'da gerçek bir açık ocağın içine düşüyor. Örnek tasarım bugünkü ocağın üstüne bindiği için o noktanın görüntüsü serilmedi; renkler oradan ölçüldü, çevre için ocağın batısındaki çalılık kullanıldı.

## Tarama karşılaştırması

Aynı depoda, aynı koordinatlarda, kazısı süren bir sahanın yüzey taraması (`PlaypitSurf.obj`) vardı. "Fark" görünümü bunu tasarımla karşılaştırır: ocağın %71'ini görüyor; o alanda 1,77 milyon m³ kazılacak, 32 bin m³ tasarımın altına inilmiş görünüyor.

Tarama, uydu görüntüsündeki gerçek ocağın eski bir hâline benziyor. **Çizimin o ocak için yapılmış gerçek bir proje olduğu doğrulanmadı**; adı ("playpit") alıştırma olduğunu düşündürüyor. Bu bölüm yöntemi gösterir, sonuç olarak kullanılmamalı.

## Kendi çiziminizle

```
python ocak/ikiz.py cizim.dxf --ad "Ocağın adı"
python ocak/ikiz.py cizim.dxf --tarama guncel.obj --ad "Ocağın adı"
```

Çizim DXF olmalı, çizgiler kotlu olmalı ve kapalı alanlar oluşturmalı. Açık uçlu eş yükselti eğrileri şu an modele girmez, uzunlukları uyarı olarak yazılır. Kotu yalnız yazı olarak verilmiş çizimler henüz desteklenmiyor. İkisi de gerçek dosya görülünce ele alınmalı.

Sınamak için `python ocak/test_cizim.py`; saha görünümü üretildiyse ayrıca `python ocak/test_saha.py`.

Örnek ocağı saha görünümüyle baştan üretmek için:

```
python ocak/indir.py                                  # çizim ve tarama
python ocak/dokular.py                                # yakın plan dokular ve gökyüzü
python ocak/uydu.py                                   # uydu görüntüsü
blender -b --factory-startup -P ocak/blender/kaya_yuzu.py  # basamak yüzü dokusu
blender -b --factory-startup -P ocak/blender/modeller/kamyon.py   # kazi.py, tesis.py, doga.py, yeralti.py de aynı
python ocak/saha.py                                   # arazi (2–4 dk)
python ocak/ikiz.py data/ocak/kaynak/playpit2023.dxf --tarama data/ocak/kaynak/PlaypitSurf.obj --ad "Örnek Açık Ocak" --saha
```

Saha görünümü bu örnek ocağa özgüdür: kamyon yolu ve makinelerin yerleri `saha.py` ile `saha.js` içinde elle verildi. Başka bir çizimde `--saha` kullanılmaz.

## Kaynaklar

- Çizim ve tarama: [Kirra-2D](https://github.com/brentbuffham/Kirra-2D), MIT
- Dokular ve gökyüzü: [Poly Haven](https://polyhaven.com), CC0
- Uydu görüntüsü: Esri World Imagery. Açık lisanslı değildir; çalışma yerelde kaldığı için kullanıldı, yayımlanacaksa koşullarına bakılmalı
- Görüntüleyici: three.js, MIT
