# Açık Veri, CAD Entegrasyonu ve Pilot Planı

Tarih: 29 Aralık 2026 · [Fizibilite raporunun](fizibilite-raporu.md) devamı

Etiketler: **[D]** kaynak sayfadan/metinden doğrulandı · **[Ö]** özet veya ikincil kaynak · **[V]** bizim varsayımımız veya önerimiz

## 1. Sonuç

- **Proje çizimleriyle entegrasyon yapılabilir ve ürünün en güçlü yönü olabilir.** Türkiye'deki yeraltı işletmeleri zaten güncel, sayısal plan tutmak zorunda. Fikir: *video ikizi ile planı üst üste koyup farkları göstermek.*
- **Kendi verimiz olmadan başlanabilir.** 360° video, CAD çizimi (DXF) ve referans yörüngeyi birlikte sunan açık bir veri kümesi var: Hilti-Trimble-Oxford. Yeraltı otopark katları içeriyor, ama maden değil.
- **Hem video hem CAD planı içeren açık bir maden veri kümesi bulamadık.** Bu birleşim ancak saha pilotuyla elde edilir.
- **Tesisat doğrulaması mümkün, ama sınırlı.** "Fan tüpü planda var, videoda yok" denebilir. "Elektrik tesisatı güvenlidir" denemez.

## 2. Ürün fikri: planı gerçekle karşılaştırmak

### Yönetmelik neden bu fikri destekliyor?

*Maden İşyerlerinde İş Sağlığı ve Güvenliği Yönetmeliği* (son değişiklik 21.07.2026) [D][1]:

| Plan | Yönetmelikteki şart | Yeri |
|---|---|---|
| Yeraltı çalışma planı (imalat haritası) | **Üç boyutlu**, ölçekli, elektronik ortamda; **en geç ayda bir güncellenir** | Ek-3, 1.1–1.2 |
| Elektrik planı | Şebekeyi ve sabit cihazların yerini gösteren ölçekli, ayrıntılı ve güncel plan | Ek-1, 2.1.2 |
| Havalandırma planı | Hazırlanır, periyodik güncellenir, işyerinde bulundurulur | Ek-3, 8.3 |
| Gaz ve hava sensörleri | Merkezi izlemeye bağlı; yeri ve sayısı belirtilir (ana hava girişi, üretim bölgelerinin giriş ve dönüşleri, nefeslikler) | Ek-3, 10. bölüm |
| Tahkimat | Planlara ve yazılı talimatlara uygun yapılır | Ek-3, 7.2 |
| Çıkışlar | Birbirinden bağımsız en az iki ayrı yol | Ek-3, 2 |

MAPEG'in 4 Kasım 2025 tarihli yönergesi, kuruma sunulan sayısal haritanın **`.dxf` ve özgün formatta** verilmesini istiyor; örnek dosyalar `.dxf` ve `.ncz` [D][2]. Buradan çıkan sonuç: **ilk desteklenecek format DXF olmalı.**

Aylık güncelleme zorunluluğu, düzenli kullanım için doğal bir gerekçe sunuyor. Ancak madenlerin bunun için ödeme yapacağı henüz bir varsayım [V].

### Videodan ne doğrulanabilir?

| Kontrol | Videodan | Not |
|---|---|---|
| Galeri var mı, güzergâhı planla aynı mı? | ✅ Uygun | Ölçek ve kontrol noktası şart |
| Kesit, genişlik, yükseklik | ✅ Kaba | Hedef sapma ~10–20 cm ve üzeri [V] |
| Havalandırma tüpü, fan, kapı, baraj var mı? | ✅ Umut verici | Hava debisini **ölçmez** |
| Boru, bant, ray güzergâhı | ✅ Umut verici | Örtülen kısımlar görünmez |
| Pano, trafo, aydınlatma, sensör var mı ve yeri doğru mu? | ⚠️ Orta | Küçük nesnede yakın çekim gerekir |
| Kablo güzergâhı | ⚠️ Zor | İnce ve üst üste; yalnız "görünüyor/görünmüyor" |
| Tahkimat, kaya saplaması sayısı ve aralığı | ⚠️ Zor | Yüksek çözünürlük gerekir |
| Kaçış yolu işaretleri, yangın tüpü | ✅ Umut verici | |
| Topraklama, gerilim, kablo yükü, patlamaya karşı koruma | ❌ Hayır | Ölçüm ve yetkili uzman gerekir |
| Gaz oranı, hava debisi | ❌ Hayır | Yalnız sensör verisi eklenirse gösterilir |

Sistem **uzman kararına yardımcı olur, güvenlik onayı vermez.** Bulamadığı nesneyi "yok" değil, "bu çekimde görülmedi" diye raporlamalıdır.

### Kanıtlar

- **Ölçek belirleyici:** Yapı ve mekanik tesisat sahnelerinde yapılan bir testte, ölçeksiz girdiler bileşenlerin %11–43'ünü, ölçekli girdiler %75–93'ünü bulabildi. 360° panoramadan üretilen bileşenlerin **yalnız %9'u** referansa 20 cm'den yakındı; telefon LiDAR'ında bu oran %86 [Ö][3]. Yani ham 360° görüntü tek başına plan doğrulamaya yetmez.
- **Maden tesisatı ayırt edilebiliyor, ama LiDAR'la gösterildi:** Bir metal madeninde boru, kablo, ray ve tüplerin tek sınıfta toplandığı ayrımda IoU %76 [D][4]. Kamerayla yapılmış eşdeğer bir maden sonucu bulamadık.
- **Havalandırma modeline aktarım gösterildi:** Polonya'da 369 m'lik kömür madeni yolunda LiDAR taramasından VentSim modeli üretildi; kesit alanı farkı %5,1 [D][5].
- **2B çizimden 3B galeri üretmek mümkün:** Eksen çizgisini DXF olarak alıp kesit tipine göre 3B model kuran bir çalışma 1.671 galeriyi modelledi. Doğruluk değeri vermiyor [D][6].

## 3. CAD entegrasyonu nasıl çalışır?

```mermaid
flowchart LR
    A[2B plan: DXF/DWG] --> B[Katmanları eşle: galeri, havalandırma, elektrik]
    B --> C[Kot + kesit bilgisiyle 3B tasarım modeli]
    V[Video] --> D[Ölçekli 3B ikiz]
    C --> E[Ortak koordinatta hizala]
    D --> E
    K[Poligon / kontrol noktaları] --> E
    E --> F[Fark listesi: eksik, fazla, yeri farklı, görülmedi]
    F --> G[Uzman onayı]
    G --> H[Güncel plan: DXF]
```

| Kaynak dosya | Yaklaşım |
|---|---|
| **DXF** | İlk hedef. Açık kaynak `ezdxf` (MIT) ile okunabilir |
| **DWG** | DXF'e dışa aktarılması istenir; otomatik dönüştürücünün ticari lisansı doğrulanmadı |
| **NCZ** (Netcad) | DXF'e dışa aktarılması istenir |
| **SolidWorks** | Teknik çizim DXF/DWG, 3B model STEP veya IFC olarak alınır. SolidWorks daha çok makine ve ekipman içindir; galeri planının DXF/NCZ gelmesi beklenir [V] |
| **IFC** (BIM) | `IfcOpenShell` (LGPL-3.0) |
| **PDF veya taranmış çizim** | Kapsam dışı; elle sayısallaştırma gerekir |

**Dikkat edilecekler**

- 2B planda tavan yüksekliği ve kesit çoğu zaman bulunmaz. Bu bilgi yoksa yalnız plan görünümü (güzergâh, genişlik, nesne yeri) karşılaştırılır.
- Hizalama, planın kendisine "en iyi oturtma" ile yapılmamalı. Aksi hâlde aranan sapma hizalamada kaybolur. Madendeki **poligon noktaları** kullanılmalı.
- Fark her zaman video hatası değildir; **plan da güncel olmayabilir.**
- Çizimler tesis güvenliği açısından hassastır; şirket içi işleme burada önem kazanır.

**Caterpillar notu:** "Cat" ile Cat MineStar kastediliyorsa, herkese açık bir entegrasyon belgesi bulamadık; Caterpillar bayisiyle görüşmek gerekir.

## 4. Açık veri kümeleri

### Öncelikli

| Veri kümesi | İçerik | Bizim için rolü | Boyut | Lisans |
|---|---|---|---|---|
| **Hilti-Trimble-Oxford 2026** [7] | Insta360 çift balıkgözü video + IMU + **DXF kat planı** + referans yörünge; yeraltı UG1/UG2 katları, loş ortam | **Pilot 1: video + CAD** | Tamamı 162 GB; en küçük UG1 kaydı **3,4 GB** | CC BY-NC-SA 3.0: ticari kullanım yok |
| **MIN3D** [8] | Walim (Polonya) yeraltı tünelleri; stereo ve RGB kamera, LiDAR, IMU; **~5 mm doğruluklu lazer tarama** | **Yeraltı geometrik doğruluk** | Yeraltı kayıtları 10,8–22,5 GB | CC BY-NC-SA 4.0: ticari kullanım yok |
| **CAVERS** [9] | Karanlık mağara, el feneri, RGB-D, LiDAR, hareket yakalama | Karanlık testi; **ticari kullanıma açık** | Kayıt başına 0,5–19 GB | CC BY 4.0 |
| **LivingBIM** [10] | Tasarım BIM'i + yapılmış hâlin nokta bulutu + panorama; mekanik/elektrik odaları | **Tesisat ve tasarım karşılaştırması**; ticari kullanıma açık | 9 paket, ~15 GB | CC BY 4.0 |

Hilti UG1 çiziminin içeriğine baktık: birimi metre; duvar, kapı, kolon, merdiven ve rampa **ayrı katmanlarda** [D]. Doğrudan işlenebilir. Çizimlerin "resmî olarak hizalanmadığı" belirtiliyor, yani hizalamayı kendimiz yapacağız. Referans yörünge LiDAR-SLAM'dan geliyor; duvarlar için lazer tarama referansı yok.

### Destekleyici

| Veri kümesi | Kullanım | Sınırlılık |
|---|---|---|
| SubT-MRS [11] | Toz, duman, karanlık dayanıklılığı | Lisans sayfada belirtilmiyor |
| Luleå yeraltı [12] | Işıklı/ışıksız ve dumanlı aynı tünel | Referans yok; CC BY 4.0 |
| Şili yeraltı bakır madeni [13] | ~2 km **gerçek aktif maden**, stereo + Riegl | Ticari olmayan, türetme yasak; sunucu FTP |
| FIORD [14] | Insta360 balıkgözü fotoğraf + lazer tarama | Yeraltı ve video yok; CC BY 4.0 |
| M2TD [15] | 6,7 km tünel, kamera + LiDAR | Lisans çelişkili; yalnız Baidu bağlantısı |
| OpenTrench3D [16] | **Telefon videosundan** boru nokta bulutları, 5 sınıf | Kazı çukuru, maden değil; lisans doğrulanmalı |
| SLABIM [17] | Kamera + LiDAR + kat planı DXF | Üniversite binası; GPL-3.0 |
| Slovenya maden tüneli [18] | Maden mesh'i; "tasarım modeli" yerine kullanılabilir | Görüntü yok; CC BY 4.0 |

Kapsam dışı bıraktıklarımız: maden kuyusu veri kümesi (kamera yok), ConSLAM (yalnız akademik kullanım), FINE (istekle ve yalnız Ar-Ge; güncel sayfasına ulaşılamadı).

> **Lisans uyarısı:** Ticari olmayan veriler araştırma ve yöntem seçimi içindir. Ürün modeli eğitmek veya satış demosu yapmak için kullanılmamalı. Şirket içi değerlendirmenin "ticari olmayan" sayılıp sayılmadığı da hukukçuya sorulmalı.

## 5. Pilot planı

### Pilot 1: Masaüstü, video + CAD (hemen başlanabilir)

**Veri:** Hilti UG1'in en küçük kaydı (3,4 GB) + `floor_UG1.dxf`.

1. Videodan kamera yolu ve seyrek 3B model.
2. Ölçek: IMU veya referans yörüngenin bir bölümü.
3. DXF'le ortak koordinata getirme; hizalama ve kontrol için ayrı noktalar.
4. **Kasıtlı hata testi:** DXF kopyasında duvar ve kolonlar 10, 20 ve 50 cm kaydırılır, bazıları silinir. Sistem bunları bulabiliyor mu?

| Metrik | Geçme eşiği [V] |
|---|---|
| Hizalanan kare | ≥%90 |
| Kamera yolu hatası | ≤10 cm RMSE |
| 50 cm kaydırmayı yakalama | ≥%90 |
| 20 cm kaydırmayı yakalama | ≥%70 |
| Değiştirilmemiş öğede yanlış alarm | ≤%10 |

Kasıtlı hata testi önemli: gerçek sapmaları bilmeden de yakalama ve yanlış alarm oranını ölçmemizi sağlıyor.

**Kanıtlayacağı:** CAD karşılaştırma fikrinin çalıştığı. **Kanıtlamayacağı:** madende çalıştığı.

### Pilot 2: Masaüstü, gerçek yeraltı

MIN3D'nin en küçük yeraltı kaydı (10,8 GB). Video modeli lazer taramayla karşılaştırılır. Karanlık ve gerçek tünel dokusu burada sınanır. Kameralar düşük çözünürlüklü (en fazla 720×540), yani sonuç iyi bir 360° kameraya göre kötümser olabilir.

### Pilot 3: Saha, video + plan birlikte

| Aday saha | Neden | Doğrulanması gereken |
|---|---|---|
| **Afyon Kocatepe Üniversitesi model ocağı** [19] | Laboratuvar binasında; tahkimat, nakliye ve üretim ekipmanı var. **İlk çekim için en uygun aday** | İzin, boyut, mevcut çizim. Gerçek tünel değil |
| **Zonguldak Maden Müzesi / TTK eğitim ocağı** [20] | Gerçek ocak; 2016 tarihli haberde 800 m | **Kömür ocağı: gaz durumu ve elektronik cihaz izni**, güncel uzunluk, plan |
| **Faal metal madeni** | Asıl müşteri ortamı; güncel DXF planı bulunmalı | Gizlilik sözleşmesi, güvenlik izni, eşlik |
| **Reiche Zeche, Freiberg** [21] | Araştırma madeni; dış ortaklarla çalışıyor, galerileri sayısallaştırılmış | Maliyet, izin, yolculuk |

**Akademik ortak adayı:** Yeraltı metal madeninde lazer taramayla galeri hacmi çalışan M. V. Özdoğan ve A. H. Deliormanlı [22]. Hem referans ölçüm hem maden erişimi için değerli olabilir.

**Sahadan istenecekler:** galeri planı (DXF) ve en az iki kesit · havalandırma ve elektrik planı · poligon noktalarının koordinatları · gaz durumu ve cihaz izni · eşlik edecek yetkili · yazılı veri kullanım izni.

**Güvenlik:** Yönetmelik, yeraltı **kömür** ocaklarındaki ekipmanın patlayıcı ortam yönetmeliğine göre Grup I'in uygun kategorisinde olmasını istiyor (Ek-1, 2.1.6). Sertifikasız kamera ve ışıkla **grizulu ocağa girilmemeli**.

## 6. Destek programları

| Program | Durum | Not |
|---|---|---|
| **TÜBİTAK 1507** | 2026/2 çağrısı 25 Kasım 2026'da kapandı. Program yılda iki kez, ocak ve temmuzda açılıyor [Ö] | Yalnız KOBİ niteliğindeki **sermaye şirketleri** başvurabilir [D][23] |
| **TÜBİTAK BiGG (1812)** | 2026/2 başvuruları kapandı [Ö] | Şirketi olmayan girişimci için daha uygun yol; hisse karşılığı yatırım [24] |
| **EIT RawMaterials** | 2026 çağrıları kapandı [Ö] | Hammadde odaklı; yeni çağrı izlenmeli |

Tutar ve hisse oranları kaynaklarda çeliştiği için yazılmadı; başvuru öncesinde güncel çağrı metnine bakılmalı.

## 7. Açık kalanlar

- Kamerayla maden tesisatı tanıma doğruluğu için yayımlanmış bir değer bulunamadı.
- Madenlerin bu karşılaştırmayı bugün nasıl yaptığı ve ne kadar zaman harcadığı bilinmiyor. **İlk maden görüşmesinin ana sorusu bu olmalı.**
- Veri kümeleri indirilip test edilmedi; boyut ve lisans bilgisi sayfalarından alındı.

## Kaynaklar

1. Maden İşyerlerinde İş Sağlığı ve Güvenliği Yönetmeliği, 21.07.2026 değişikliği işlenmiş metin (resmî olmayan derleme). https://www.alomaliye.com/wp-content/uploads/2013/09/maden-is-sagligi-21-07-2026.pdf
2. MAPEG, Hâlihazır Harita ve İmalat Haritaları Yönergesi, 04.11.2025. https://www.mapeg.gov.tr/Uploads/MadenHaritaStandartlari/MapegHaritaveimalatYonerge_4.11.2025.docx
3. Wang, García de Soto (2026). *Agent2BIM.* https://arxiv.org/abs/2611.10644
4. Huang ve ark. (2026). Applied Sciences 16(6), 3042. https://www.mdpi.com/2076-3417/16/6/3042
5. Szmuk ve ark. (2025). Applied Sciences 15(21), 11723. https://www.mdpi.com/2076-3417/15/21/11723
6. Yang, Sun, Wang (2025). Processes 13(8), 2399. https://www.mdpi.com/2227-9717/13/8/2399
7. Hilti-Trimble-Oxford. https://huggingface.co/datasets/Hilti-Research/hilti-trimble-slam-challenge-2026 · https://arxiv.org/abs/2607.06464
8. MIN3D. https://github.com/3DOM-FBK/MIN3D
9. CAVERS. https://zenodo.org/records/19367714
10. LivingBIM. https://zenodo.org/records/17934615
11. SubT-MRS. https://superodometry.com/datasets
12. Luleå. https://zenodo.org/records/7913307
13. Şili yeraltı madeni. http://dataset.amtc.cl · lisans: https://repositorio.uchile.cl/handle/2250/168955
14. FIORD. https://zenodo.org/communities/fiord
15. M2TD. https://github.com/longlongzxl/M2TD
16. OpenTrench3D. https://github.com/SimonBuusJensen/OpenTrench3D
17. SLABIM. https://github.com/HKUST-Aerial-Robotics/SLABIM
18. UWB ve maden tüneli modeli. https://zenodo.org/records/18835599
19. AKÜ model ocağı haberi. https://www.sondakika.com/guncel/haber-aku-maden-muhendisligi-bolumune-yer-alti-maden-oca-16741187/
20. Zonguldak Maden Müzesi. https://www.zonguldakmadenmuzesi.com/en/visit · 800 m bilgisi: https://www.haber7.com/foto-galeri/42573-turkiyede-ki-ilk-tas-komuru-muzesi-acildi
21. BSUIN, Reiche Zeche saha tanımı (2021). https://bsuin.eu/wp-content/uploads/2022/02/A3.3_report_Site-Description-Reiche-Zeche_final.pdf
22. Özdoğan, Deliormanlı (2022). MT Bilimsel 21. https://dergipark.org.tr/tr/pub/mtb/article/1054741
23. TÜBİTAK 1507, 2026/2 çağrısı. https://tubitak.gov.tr/tr/destekler/destek/sanayi/ulusal-destek-programlari/cagri-1507-kobi-ar-ge-baslangic-destek-programi-2026-yili-2-cagrisi-acildi · süre uzatımı: https://tubitak.gov.tr/en/announcement/1507-sme-rd-start-support-programme-and-1707-sme-support-programme-order-based-rd-projects-2026-application-periods-extended
24. TÜBİTAK 1812 BiGG. https://www.tubitak.gov.tr/1812
