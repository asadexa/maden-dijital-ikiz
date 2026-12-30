# Tünel Pilotu: Karanlık Maden Galerisinde Video ile Plan Karşılaştırması

Tarih: 30 Aralık 2026 · Veri: MIN3D *Underground 2*, Walim (Polonya) yeraltı galerileri (CC BY-NC-SA 4.0, ticari kullanım yok)

## Sonuç

**Yöntem gerçek, karanlık bir maden galerisinde çalışıyor, ama henüz bütün hedefleri karşılamıyor.** Robotun kendi ışığıyla çektiği 209 saniyelik kayıtta 1.029 karenin tamamı tek parça hâlinde yerine oturdu. Ölçümler, taramanın güvenilir olduğu 40 m'lik bölümde yapıldı.

| Ölçüt | Hedef | Kızılötesi stereo + renkli video, 3 kontrol noktası | Yalnız renkli video, 4 kontrol noktası |
|---|---|---|---|
| Kamera yolu hatası (RMSE) | ≤10 cm | 11,2 cm ❌ | 10,5–11 cm ❌ |
| Planla farkın medyanı | – | 6 cm | 10 cm |
| 20 cm'lik plan hatasını yakalama | ≥%70 | %73 ✅ | %68 ❌ |
| 50 cm'lik plan hatasını yakalama | ≥%90 | %95 ✅ | %94 ✅ |
| Yanlış alarm (>15 cm) | ≤%10 | %25 ❌ | %31 ❌ |
| Görülen duvar parçası | – | %73 | %70 |

![Tünel haritası](tunel-harita.png)

**Neden önemli:** Sağdaki sütun, 640×480 çözünürlüklü sıradan bir renkli kameranın sonucu. Yaklaşık 13 m'de bir kontrol noktasıyla, daha pahalı donanıma yakın sonuç verdi. Telefon veya aksiyon kamerasıyla saha pilotu denemeye değer.

Kontrol noktası kullanılmadan, stereo ölçekle yol hatası 12,2 cm RMSE idi (en iyi oturtma ile).

## Fotogerçekçi görünüm

Eğitimde kullanılmayan karelerde **30,9 dB** PSNR (karanlık sahnede düz renk bile ~22-24 dB alır, bu yüzden otoparkla doğrudan kıyaslanamaz). Kablolar, elektrik kutuları ve acil çıkış levhası seçiliyor. Her çiftte sol: gerçek kare, sağ: model (gösterim için parlaklaştırıldı).

![Fotogerçekçi tünel](tunel-fotogercekci.jpg)

İlk deneme çöktü: ışık kamerayla hareket ettiği için sahne eğitimde silikleşti. Eğitime ölçülmüş yoğun yüzeyden (828 bin nokta) başlamak ve nokta ekleme/silmeyi kapatmak sorunu çözdü. Görünüm hâlâ yumuşak; görsel kalite ölçüm doğruluğu anlamına gelmez.

## Boşluk tamamlama

Ölçülmüş duvar parçaları bilerek silindi, iki uçtan tahmin edildi ve lazer taramayla karşılaştırıldı:

| Boşluk | Deneme | Medyan hata | %90 |
|---|---|---|---|
| 0,5 m | 169 | 10 cm | 23 cm |
| 1 m | 99 | 9 cm | 23 cm |
| 2 m | 36 | 9 cm | 19 cm |
| 4 m | 9 | 13 cm | 33 cm |
| *Ölçülen yerler (karşılaştırma için)* | – | *11 cm* | *54 cm* |

- 2 m'ye kadar tahminin hatası, ölçümünkinden büyük değil. Bu yüzden sınır 2 m. Haritada tahminler ayrı renkte.
- **Sınır:** Denemeler zaten iyi görülen, düzgün yerlerde yapıldı; gerçek boşluklarda hata daha büyük olabilir. Haritada 10–12. metrede bir tahmin, planda duvar olmayan bir oda girişinin önünü kapatıyor. **Tahmin edilen yerler plan doğrulamada kullanılmamalı.**

## Öğrenilenler

1. **Tek kamera, tek yönlü galeride ölçeği kaydırıyor.** Yaklaşık 80 m'de ölçek 1,10'dan 0,76'ya düştü. Kontrol noktası veya stereo kamera şart.
2. **Kalibrasyona körü körüne güvenilmemeli.** Yayımlanan kızılötesi stereo kalibrasyonunda 1,48 piksellik sabit kayma vardı ve mesafeleri ~%10 kısaltıyordu. Lazer taramaya bakmadan, kameranın kendi verisinden bulunup düzeltildi.
3. **Düz galeriler birbirine benziyor.** Model taramanın tamamında arandığında otomatik yöntem **yanlış galeriyi seçti**. Doğru galeri elle seçildi ve altı yan girişle doğrulandı. Sahada her galeride en az birkaç numaralı hedef olmalı.
4. **Sayı tek başına yetmiyor.** Yanlış galeriye oturan model bile "medyan 16 cm" uyum gösteriyordu; hata ancak harita çizilince görüldü.
5. **Plan çizimi de hata kaynağı.** Üretilen ilk plan, kendi taramasına göre 8 cm içerideydi ve yanlış alarmı %38 gösteriyordu. Plan duvar yüzeyine oturtulunca (yalnız tarama kullanılarak) %25'e indi.

## Bu sonucun sınırları

- **Plan, gerçek bir proje çizimi değil;** aynı galerinin lazer taramasından üretildi. Bu yüzden tüm sapma uyarıları yanlış alarm sayılabiliyor. Gerçek çizimlerde ek hatalar olacaktır.
- **Tarafsız bir sınav değil.** Yöntem bu kayda bakılarak geliştirildi. Sapma eşiği (15 cm) otoparktan değişmeden alındı.
- **Referans yol, taramaya esnek oturtmayla kestirildi;** bağımsız ölçülmüş bir yörünge yok. Düz bölümlerde galeri boyunca birkaç cm–dm belirsizlik içerebilir.
- Kontrol noktaları benzetimdir: referans yoldan alınan kamera konumları kullanıldı.
- Lazer taramanın %6'sı indirilemedi (sunucu bağlantısı kopuyor). Galerinin çıkış bölümü bu yüzden ölçülemedi.
- Toz, su ve duman yoktu; tek bir galeri denendi.
- Kablo ve elektrik kutuları görüntülerde görünüyor, ama otomatik tanıma denenmedi.

## Saha pilotu için çekim kuralları

- 10–15 m'de bir **numaralı hedef** (kodlu işaret); her galeride en az 3.
- Mümkünse **gidiş-dönüş** çekim; köşelerde yavaş dönüş.
- Yan duvarları gören geniş açı; sabit pozlama, dağınık ışık.
- Jiroskop/ivmeölçer kaydı ve ham dosya saklansın.
- Yalnız gazsız ve tahkimatlı alanda, yetkili eşliğinde.
