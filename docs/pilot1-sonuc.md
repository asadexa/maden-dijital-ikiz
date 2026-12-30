# Pilot 1 Sonucu: Video ile DXF Planının Karşılaştırılması

Tarih: 29 Aralık 2026 · Veri: Hilti-Trimble-Oxford 2026, `floor_UG1_2025-12-03_run_1` (CC BY-NC-SA 3.0, ticari kullanım yok)

## Sonuç

**Kamera yolu hiç görülmemiş bir kayıtta da çalışıyor (5,8 cm); plan karşılaştırması ise hâlâ çok fazla yanlış uyarı veriyor (%40).** İlk tarafsız sınav başarısızdı, düzeltmelerden sonraki ikincisi kısmen geçti ([aşağıda](#ikinci-tarafsız-sınav-kısmen-geçti)). Aşağıdaki tablo yalnız ilk kayda aittir. Yeraltı otoparkında 119 m'lik bir yürüyüşün 360° videosu, DXF planıyla aynı koordinatta üst üste getirilebildi. Beş ölçütün dördü geçildi.

| Ölçüt | Hedef | Sonuç | |
|---|---|---|---|
| Hizalanan kare | ≥%90 | %100 (415/415) | ✅ |
| Kamera yolu hatası (4 kontrol noktası, ~40 m arayla) | ≤10 cm RMSE | 4,0 cm; en büyük 7,2 cm | ✅ |
| 50 cm kaydırmayı yakalama | ≥%90 | kolon %100, duvar %98 | ✅ |
| 20 cm kaydırmayı yakalama | ≥%70 | kolon %78, duvar %72 | ✅ |
| Değiştirilmemiş planda sapma alarmı | ≤%10 | **%20** (karar verilen 40 öğenin 8'i) | ❌ |

![Karşılaştırma haritası](pilot1-harita.png)

- Yola 8 m'den yakın 45 öğe: 32 uyumlu, 8 sapma, 5 emin değil.
- 10 cm'lik kaydırmaların yalnız %32–51'i yakalandı. Eşik 15 cm olduğu için bu beklenir: **bugünkü yöntem 10 cm'lik hataları güvenilir biçimde bulamaz.**
- Var olmayan yerlere konan 40 uydurma kolonun hiçbirine "uygun" denmedi. Ancak 16'sında yakındaki bir nesne kolon sanılıp "sapma" denildi.
- Planda olmayan nesneler de modele çıktı: araçlar ve düzenli aralıklı direkler. Videoda geçici ahşap destekler görünüyor.

## Öğrenilenler

1. **Kalibrasyon en büyük hata kaynağıydı.** Veriyle gelen kalibrasyon sabit tutulunca hata 13,1 cm oldu. Videonun kendisiyle iyileştirilince 4,0 cm'ye indi. Bu adımda ne plan ne referans yörünge kullanıldı.
2. **Kontrol noktası sıklığı, kalibrasyon kötüyse kurtarıcı.** İyileştirmeden önce, hata istasyonlar arasında dağıtılınca: 40 m arayla 13,1 cm, 24 m'de 9,8 cm, 17 m'de 8,5 cm, 11 m'de 5,2 cm.
3. **Çizimdeki her çizgi duvar değil.** 0,18 mm kalemle çizilmiş 150 m'lik bir izdüşüm çizgisi duvar sanılıyordu. Sahada katman ve kalem eşlemesi madenle birlikte yapılmalı.
4. **Yanlış hizalama, inşaat hatası gibi görünür.** İlk hesapta doğu duvarı 0'dan 46 cm'ye büyüyen bir "sapma" gösterdi; tamamı kamera sürüklenmesiydi. Kontrol noktası olmadan sapma raporu verilmemeli.

## Tarafsız sınav: başarısız

Aynı katın `2025-06-18_run_1` kaydı, hiçbir ayar değiştirilmeden işlendi (30 Aralık 2026). Kodun değişmediği, ilk kaydın sonucu birebir yeniden üretilerek doğrulandı.

| Ölçüt | Hedef | Sonuç |
|---|---|---|
| Hizalanan kare | ≥%90 | %100, **ama yol kopuk; bu ölçüt tek başına yanıltıcı** |
| Kamera yolu hatası | ≤10 cm | ❌ Tüm referansla hizalansa bile 17,6 m |
| Plan karşılaştırması | – | Geçersiz (67 öğenin 4'ü "uyumlu") |

**Neden:** Yol 50 karelik parçaların çoğunda 1–5 cm doğrulukta, ancak birkaç yerde parçalar farklı ölçeklerle birleşmiş (ilk kopma 91. karede). En zayıf eşleşmeler hızlı dönüşlerde ve düz beyaz yüzeylerin önünde. Ayrıca operatör maskesi ilk kayda göre elle çizilmişti; bu kayıtta operatörün başı diğer kamerada görünüyor. Bu ikisinin kopmadaki payı ayrı ayrı ölçülmedi.

**Alınan önlem:** Referans gerektirmeyen bir süreklilik denetimi eklendi. İki kareden diğerine adım, medyanın 10 katını aşarsa işlem durur ve plan karşılaştırması yapılmaz.

### Yapılan düzeltmeler (bu kayıt artık "bilinen" kayıttır)

| Adım | Yol | Hata, 4 kontrol noktası (~74 m arayla) |
|---|---|---|
| İlk hâli | kopuk | metrelerce |
| Eski kareler + yeniden bağlama + kalibrasyon düzeltmesi | kesintisiz | 30,9 cm |
| Aynısı + bozuk 3B noktaların elenmesi | kesintisiz | 15,7 cm |
| Otomatik operatör maskesi + dönüşlerde sık kare + eleme | kesintisiz, yeniden bağlama gerekmedi | 16,4 cm |
| Aynısı, ~37 m arayla 7 nokta, hata yola dağıtılmış | kesintisiz | **8,2 cm** |

- **Kural değişikliği, üçüncü kayıt açılmadan yapıldı:** Sabit 4 nokta yerine en fazla 40 m'de bir kontrol noktası. Bu kayıt 222 m, ilki 119 m olduğu için sabit sayı adil bir karşılaştırma vermiyordu. Aynı kuralla ilk kayıt 4,1 cm.
- **Reddedilen hipotez, kayan perde (rolling shutter):** Yayımlanan 31 ms okuma süresi ve jiroskopla satır satır düzeltme denendi. Kalan hata azalmadı, arttı (60 derece/s üzerinde 3,6'dan 9,5 açı dakikasına). Modelin kareler arası dönüşü jiroskopla zaten 0,15 derece içinde uyumlu. Test, elenmiş gözlemlerle yapıldığı için kesin değildir; düzeltme kullanılmadı.

## İkinci tarafsız sınav: kısmen geçti

Kod donduruldu ([parmak izi](pilot1-dondurma.txt), sınavdan sonra yeniden doğrulandı) ve hiç açılmamış `2025-12-02_run_2` kaydı **bir kez** işlendi. [Tam çıktı](pilot1-sinav-rapor.txt).

| Ölçüt | Hedef | Bilinen kayıtlar (1 / 2) | **Tarafsız sınav** | |
|---|---|---|---|---|
| Hizalanan kare | ≥%90 | %100 / %100 | %98 (940/961) | ✅ |
| Yol hatası, ~40 m'de bir kontrol noktası | ≤10 cm | 3,5 / 8,2 cm | **5,8 cm** | ✅ |
| Yol hatası, toplam 4 kontrol noktası | ≤10 cm | 3,5 / 16,4 cm | 9,7 cm | ✅ |
| 20 cm kaydırmayı yakalama (kolon / duvar) | ≥%70 | 75/84 · 83/83 | %78 / %76 | ✅ |
| 50 cm kaydırmayı yakalama (kolon / duvar) | ≥%90 | 100/98 · 100/86 | %97 / **%85** | ⚠️ duvarda kaldı |
| Değiştirilmemiş planda sapma uyarısı | ≤%10 | %14 / %24 | **%40** (82 kararın 33'ü) | ❌ |

![Sınav haritası](pilot1-sinav-harita.png)

- **Kamera yolu genelleşti:** Yol 18 parçaya kopmuştu; yöntem parçaları kendisi birleştirdi.
- **Plan karşılaştırması henüz güvenilir değil:** 92 öğenin 49'u uyumlu, 33'ü sapma uyarısı, 10'u belirsiz. Bu hâliyle bir mühendise çok fazla gereksiz uyarı verir.
- **Olası neden (haritadan gözlem, henüz sınanmadı):** Uyarıların önemli kısmı odaların çevresinde ve duvar kalınlığı kadar (20-44 cm). Kamera bu kayıtta duvarların iki yanından da geçti; hangi yüzün göründüğünü seçen kural yanlış yüzü seçiyor olabilir.
- Bu kayıt artık "bilinen" sayılır. Düzeltme sonrası yeni bir tarafsız sınav için başka bir kayıt gerekir.

## Bu sonucun sınırları

- **Burası maden değil.** Aydınlatılmış, düz zeminli, temiz bir otopark.
- **Yöntem bu kayda bakılarak geliştirildi.** Çizgi seçimi, puanlama, belirginlik sınırı ve operatör maskesi bu veride ayarlandı. 15 cm eşiği baştan sabitti.
- **Kontrol noktaları benzetimdir:** Referans yörüngeden alınan kamera konumlarıdır, sahada ölçülmüş hedefler değil. Referansın kendisi de LiDAR-SLAM'dır ve birkaç cm hata içerebilir.
- 8 sapmanın kaçının gerçek fark olduğu bilinmiyor; lazer tarama referansı yok. Bir kısmının önünde eşya olabilir.
- Tesisat (havalandırma, kablo tavası) karşılaştırılmadı, çünkü DXF'te bu katmanlar yok.

## Süreler (GTX 1060 6 GB)

| Adım | Süre |
|---|---|
| Kare seçimi | 30 sn |
| Öznitelik + eşleştirme | ~12 dk |
| Kamera yolu | ~11,5 dk |
| Kalibrasyon iyileştirme | ~2 dk |
| Yoğun derinlik (556 görünüm) | ~14 dk |
| Birleştirme ve karşılaştırma | <1 dk |

## Yeniden çalıştırma

```
python pilot1/kareler.py
python pilot1/sfm.py
python pilot1/iyilestir.py
python pilot1/yogun.py
python pilot1/birlestir.py 4
python pilot1/sonuc.py data/pilot1/yogun/bulut_4.ply
python pilot1/harita.py data/pilot1/yogun/bulut_4.ply docs/pilot1-harita.png
```

COLMAP 4.0.4 (CUDA 12) kullanıldı. Araştırma içindir: SIFT-GPU bileşeni ticari kullanıma kapalıdır, üründe değiştirilmesi gerekir.
