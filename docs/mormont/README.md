# Mormont Pilotu: Gerçek Bir Açık Ocakta Drone Modeli ile Resmî Planın Karşılaştırması

Tarih: 30 Aralık 2026 · Saha: Mormont kireçtaşı ocağı, Eclépens, İsviçre · Uçuş: 21 Şubat 2019, 347 fotoğraf

## Sonuç

**Gerçek bir ocağın drone fotoğraflarından ölçülebilir 3B model çıktı ve resmî kazı izni planıyla aynı koordinatlarda karşılaştırıldı.** Ocak, izin sınırına büyük ölçüde uyuyor; taşmaların çoğu 10 m'lik güvenlik şeridinin içinde. Uyarıların bir kısmı yanlış çıktı, bu yüzden sonuçlar şimdilik insan gözüyle kontrol edilmeli.

Etkileşimli 3B sayfa `drone/ikiz.html` dosyasıdır. İçinde drone fotoğrafları olduğu için depoya konmadı; `python drone/ikiz.py` ile üretilir.

![3B model](ikiz_ekran.jpg)

## Model ne kadar doğru?

Sınavda, sahada ölçülmüş 9 yer noktası kullanıldı. Bu noktalar modeli kurarken hiç kullanılmadı.

| Ölçü | Sonuç |
|---|---|
| Hizalanan fotoğraf | 347 / 347 |
| Fotoğraf hizalaması, yatay hata (RMS) | 3,5 cm |
| Fotoğraf hizalaması, düşey hata (RMS) | 10,7 cm |
| 3B yüzeyin düşey hatası (RMS), ham | **25,6 cm** |
| 3B yüzeyin düşey hatası (RMS), değişmemiş zemine bağlandıktan sonra | **11,1 cm** |

Ham yüzey her yerde yaklaşık 0,2–0,35 m yüksek çıktı. Bu sabit kayma (29 cm), resmî arazi modelinde 2019–2021 arasında değişmemiş düz zemine bakılarak giderildi; yer noktaları bu düzeltmede de kullanılmadı. Kaymanın nedeni tam bulunamadı. Yaklaşık 10 cm'si fotoğraf hizalamasından geliyor, kalanı yoğun yüzey adımında ekleniyor. Aşağıdaki sayılar düzeltilmiş yüzeyle hesaplandı.

## Plana göre durum

Plan (PAC 308, 1:5000, 16.06.2000 onaylı) üç kural veriyor: kazı sınırı, sınırın dışında 10 m güvenlik şeridi ve 455 m'den derine inmeme.

| Ölçü | Drone 2019 | Resmî yüzey 2019 | Resmî yüzey 2021 |
|---|---|---|---|
| Sınırı aşan dik yüz, 10 m şerit içinde | 2.904 m² | 2.926 m² | 3.178 m² |
| Şeridi de aşan dik yüz | 340 m² | 508 m² | 510 m² |
| En düşük taban | 454,6 m | 454,3 m | 454,6 m |
| 455 m'nin altındaki alan | 770 m² | 1.297 m² | 985 m² |
| 455 m üstünde kalan hacim | 11,9 milyon m³ | 12,3 milyon m³ | 11,7 milyon m³ |

![Plan karşılaştırması](plan_karsilastirma.jpg)

Altlık: 2020 hava fotoğrafı, © swisstopo. Camgöbeği: izin sınırı · sarı: şerit içinde taşma · kırmızı: şeridi de aşan · mavi: 455 m'nin altı.

**Kırmızı yerlere fotoğrafta tek tek bakıldı.** 340 m²'nin yaklaşık yarısı (178 m²) yanlış uyarı: kuzeydoğudaki ağaçlı yamaç ile bir yol yarması. Kuzeyde, çevre yolunun altındaki şerit gerçekten açılmış bir yüze benziyor. Sarı alanın da yaklaşık 300 m²'si aynı ağaçlı köşede.

**455 m'nin altı:** Taban, izin verilenden yaklaşık 40 cm aşağıda görünüyor. Üç yüzey de aynı yönü gösteriyor, ama fark ölçüm hatasının (11 cm) yalnızca birkaç katı.

> Bu sonuçlar izinsiz kazı kanıtı **değildir**. Plan 2000 tarihli; sonradan verilmiş izinler, eski kazılar ve yol çalışmaları hesaba katılmadı.

## Kazı takibi

![Kazı değişimi](kazi_degisimi.jpg)

Üstte resmî 2019 yüzeyinden drone uçuşuna, altta uçuştan resmî 2021 yüzeyine değişim. Kırmızı kazılan, mavi dolan yerler.

| Dönem | Kazılan | Dolan |
|---|---|---|
| Resmî 2019 → drone | yaklaşık 520 bin m³ | 33 bin m³ |
| Drone → resmî 2021 | yaklaşık 130 bin m³ | 17 bin m³ |

Bu sayılar yalnızca iki resmî ölçüm arasında değişmiş yerleri kapsar. Bütün ocak alınırsa güneydoğudaki ağaçlar 105 bin m³ sahte "dolgu", ardından yaklaşık 75 bin m³ sahte "kazı" üretiyor. Yani tek başına drone ile hacim takibi için ağaçları ayıklayan bir adım gerekli. Resmî ölçümlerin gün olarak tarihi bilinmediği için aylık üretim hesabı yapılmadı.

## Yolda bulunan hatalar

- **İlk model 1,3 m hatalıydı.** Eksik mercek modeli yüzeyi çanak gibi büküyordu; yer noktaları yakaladı. Mercek modeli genişletilince yatay hata 3,5 cm'ye indi.
- **Bitki süzgeci gerçek kaya yüzlerini siliyordu.** Taşma 276 m² çıkıyordu; resmî yüzeyin 2.926 m²'siyle çelişince fark edildi. Yalnızca düşey farka bakmak yerine 1 m'lik üç boyutlu tolerans kullanıldı ve test eklendi.

## Sınırlar

- Plan taranmış bir paftadan okundu; oturtma hatası 0,5 m (en çok 1,6 m), çizgi okumayla birlikte yaklaşık 2 m belirsizlik var.
- Planda basamak (şev) tasarımı yok. Bu yüzden basamak yüksekliği ve açısı denetlenmedi.
- Bitki ayıklama resmî arazi modeline dayanıyor. Böyle bir model yoksa başka yöntem gerekir. Bu yüzden drone ve resmî sütunlarının uyuşması tam bağımsız bir doğrulama değil.
- Güney duvarı gölgede; 3B sayfadaki fotoğraf mozaiğinde kareler arası ton farkları görünüyor.
- Tek saha, tek uçuş. Başka ocaklarda aynı doğruluk garanti değil.

## Yeniden çalıştırma

GTX 1060 (6 GB) ile toplam yaklaşık 3,5 saat sürdü. COLMAP (CUDA sürümü) `data/araclar/colmap404/` altında bekleniyor. Proje kökünden sırayla:

```
python drone/indir.py          # 3,4 GB indirir
python drone/hizala.py         # fotoğrafları hizalar
python drone/duzelt.py         # mercek düzeltmesi
python drone/sinav.py          # 9 noktada bağımsız sınav
python drone/yogun.py          # yoğun 3B yüzey, en uzun adım
python drone/yuzey.py
python drone/plan.py
python drone/karsilastir.py
python drone/orto.py
python drone/harita.py
python drone/ikiz.py
python drone/referans.py
python drone/test_karsilastir.py
```

`indir.py` baştan sona tek seferde denenmedi; dosyalar parça parça indirildi.

Seçilen kaynak dosyalar ve kullanım koşulları: [referans/KAYNAKLAR.md](referans/KAYNAKLAR.md)
