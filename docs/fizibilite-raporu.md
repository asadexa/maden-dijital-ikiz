# Video Tabanlı Maden Dijital İkiz Platformu: Fizibilite Raporu

Tarih: 29 Aralık 2026 · Aşama: araştırma (kod yok, teknoloji yığını kilitlenmedi)

## 1. Karar özeti

**Karar: koşullu evet.** PoC'ye geçilebilir, ancak ürün vaadi "herhangi bir videodan otomatik, ölçülebilir maden" olarak kurulmamalıdır. Kanıtların desteklediği vaat şudur: *kontrollü çekim protokolü, taşınabilir ışık ve seyrek kontrol noktalarıyla çekilmiş videodan, hatası raporlanan ölçülebilir 3B model.*

| Soru | Cevap |
|---|---|
| Mevcut teknolojiyle yapılabilir mi? | Evet. 2 km'lik aktif bir madende, yalnızca kamerayla ve günlük operasyon durdurulmadan yapılmış örneği var [1]. O örnek özel bir çok-kameralı düzenek ve elle düzeltme kullandı. |
| Yalnız videoyla doğruluk? | Tek aynada videoyla ~1 cm (yalnız özetten) [9]. Yürüyerek çekilen tüketici 360° videosunda, küçük sahnelerde 5–10 cm [10]. Kilometre ölçeğinde kontrol noktasız metre düzeyi; kontrol noktalı ~10 cm, ancak bu tek bir çok-kameralı çalışmaya dayanıyor [1]. |
| Hangi mimari? | Hibrit: poz ve ölçüm için SfM + MVS, görselleştirme için aynı pozlardan eğitilen Gaussian Splatting (3DGS). Ölçüm splat üzerinden yapılmaz. |
| Kilometreye nasıl ölçeklenir? | Bölümlere ayırma, bölümleri kontrol noktaları ve çevrim kapamayla bağlayan poz grafiği, detay seviyeli (LOD) karo yayını. |
| Farklılaşma? | "360° videodan 3B" yeni değil. Savunulabilir aday alanlar: modelle birlikte doğruluk raporu, şirket içi işleme, maden koordinatı ve tasarım karşılaştırması. |
| Minimum prototip? | 50–100 m'lik, gazsız, referans ölçümü olan tek bir tünel; ardından 200 m. |

> **Güncelleme:** Ürün odağı, video ikizini madenin proje çizimleriyle (galeri, havalandırma, elektrik) karşılaştırıp farkları göstermeye kaydı. Kendi verimiz olmadığı için ilk pilot açık veriyle yapılacak. Ayrıntılar: [Açık veri, CAD entegrasyonu ve pilot planı](veri-ve-pilot-plani.md).

**En kritik üç bulgu**

1. **Tek kamera metrik ölçek vermez.** Akita Üniversitesi'nin yeraltı 3DGS çalışmasında hata, bilinen ölçülerle yapılan ölçek düzeltmesi ve geometrik ayardan önce yaklaşık 1,8 m, sonra 5,4 cm RMSE idi [Ö][2]. Ölçek için bilinen uzunluk, kontrol noktası, kalibre çoklu kamera ya da kamera + IMU birleşimi gerekir. Arşiv videolarında bilinen nesne boylarıyla yaklaşık ölçek verilebilir, fakat doğrulanabilir ölçek genellikle sağlanamaz.
2. **Sürüklenme (drift) belirleyicidir.** Profesyonel çok-kameralı düzenekte bile kontrolsüz hata 100 m'de ~9 cm, 2 km sonunda ~1,8 m oldu. Tünel boyunca kontrol noktası eklenince en büyük hata ~10 cm'ye indi [1]. Kaynak, nokta sayısını, aralığını ve bu değerin bağımsız denetim noktalarında ölçülüp ölçülmediğini belirtmiyor.
3. **Lisanslar seçenekleri daraltıyor.** DUSt3R, MASt3R, MASt3R-SLAM, VGGT-Omega ve özgün 3DGS/2DGS kodu ticari kullanıma kapalı. COLMAP'in kendisi BSD olsa da **varsayılan derlemesi** AGPL (LSD) ve ticari olmayan (SiftGPU) bileşenler içeriyor. Ticari kullanıma uygun bir zincir mümkün görünüyor, ancak özel derleme ve bağımlılık incelemesi gerektiriyor (bölüm 5).

**Kanıt etiketleri.** Rapor boyunca: **[D]** tam metinden veya resmî sayfadan doğrulandı · **[Ö]** yalnızca özet/abstract veya ikincil aktarım · **[Ü]** üretici iddiası · **[V]** bizim varsayımımız veya önerimiz, ölçülmedi. Etiketsiz ifadelerde bölüm 1, bölüm 3'teki kaynağın etiketini devralır; lisanslar depo sayfasından, rakip özellikleri üretici sayfasından alınmıştır [Ü].

## 2. Ön araştırmanın doğrulanması

| Ön araştırma ifadesi | Sonuç |
|---|---|
| Fotogrametri geometride, 3DGS görsellikte güçlü | **Büyük ölçüde doğru.** Büyük ölçekli bir karşılaştırmada SfM-MVS'nin F1 ve geri çağırma değerleri 3DGS türevlerinden yüksek; kesinlik değerleri ise benzer, yani fark esas olarak bütünlükte [D][3]. Ancak o test hava görüntüsüyle yapıldı, tünelde değil. Kısa tünelde 3DGS için <1 cm kontrol mesafesi hatası da bildirildi [Ö][4]. |
| İki yöntem ortak koordinatta birleştirilebilir | **Doğru.** İkisi aynı SfM pozlarını kullanırsa ayrıca hizalama gerekmez. |
| Mine Vision Systems FaceCapture bir video/görüntü çözümü | **Eksik.** Sistem Ouster LiDAR sensörleri de kullanıyor [Ü][5]. Doğrudan "yalnız video" rakibi değil. |
| ThingWave gerçek zamanlı ikiz | **Doğru, ama geometri üretmiyor.** RealMine3D, 2B harita, CAD veya lazer taramadan model alıyor [Ü][6]. Rakipten çok olası entegrasyon hedefi. |
| 360° kameralı İHA çalışması | Erişilebilen özet hiçbir doğruluk değeri vermiyor [Ö][7]. Doğruluk kanıtı sayılamaz. |
| Elle modellemeye gerek kalmaması | **Kısmen.** 2 km'lik maden örneğinde ilk SfM hizalaması elle düzeltme gerektirdi; bu sonuçla başlatılan ikinci hesap gerektirmedi [D][1]. Tam otomasyon kanıtlanmış değil. |

## 3. Literatür: doğruluk kanıtları

| Çalışma | Ortam ve sensör | Kontrol | Sonuç | Kanıt |
|---|---|---|---|---|
| Janiszewski 2022 [8] | 10 m sert kaya tüneli, Insta360 Pro (6 lens), **tripod**, sabit ışık, 162 görüntü | Hedefler ve lazer metre | TLS'ye göre 4,6 mm bulut mesafesi | [D] |
| Tünel aynası videogrametrisi 2024 [9] | Akıllı telefon/aksiyon kamerası, tek ayna | Bilinen mesafeler | ~3 mm kontrol mesafesi, ~1 cm bulut mesafesi, 2–6° yönelim hatası | [Ö] |
| 3DGS ile sanal tünel 2026 [4] | Aalto araştırma tüneli, iki veri kümesi | Kontrol mesafesi | <1 cm mesafe, <%2,5 RQD hatası | [Ö] |
| CupixVista bağımsız testi 2026 [10] | Laboratuvar, tarihî iç mekân ve bir deponun dışı; Ricoh Theta X ile **yürüyerek video** | TLS'ye hizalama | Kontrol noktası RMSD 50–71 mm; bulut RMSD 65–98 mm | [D] |
| İHA + 360° + 3DGS 2026 [2] | Yeraltı tüneli, yapay ışık | Sonradan ölçekleme | 1,8 m → 5,4 cm RMSE | [Ö] |
| FINE karşılaştırma seti [11] | 80 m karanlık, nemli tünel, 6 GoPro | Yalnız girişte | En büyük denetim noktası hatası: 1 kare/sn'de 13 cm, 2'de 11 cm, 4'te 89 cm. Daha çok kare daha iyi sonuç vermedi; kayan perde (rolling shutter) başlıca sınırlılık | [D] |
| Ant3D, aynı 80 m tünel [11] | 5 senkron, global perdeli balıkgözü kamera | Kısıtlı | TLS'ye göre tünel ucunda en fazla 4 cm sapma | [D] |
| **IMI Fabi talk madeni 2022** [1] | **~2 km aktif maden, ~5×5 m kesit**, 5 balıkgözü kamera, 22.690 görüntü; **gidiş-dönüş**, kavşaklarda halka, bilinen kamera baz uzunlukları | Yalnız başlangıçta 5 nokta | **~9 cm/100 m; uçta ~1,8 m** | [D] |
| Aynı veri [1] | Aynı | Tünel boyunca (sayı ve aralık belirtilmemiş) | **En büyük hata ~10 cm**; bağımsız denetim noktası olduğu belirtilmemiş | [D] |
| Mobil LiDAR, yeraltı 2022 [12] | Hovermap, yeraltı madeni | Kontrolsüz | 150 m'de 18 cm (%0,12). Başka bir taramanın ilk 240 m'sinde, çevrim kapama olmadan 1,0 m'ye kadar yatay sapma; çevrim kapama yatayda %75, düşeyde %90 azalttı | [D] |

**Yorum**

- Milimetre düzeyindeki sonuçlar kısa kesit, tripod veya kontrollü ışıkla elde edildi. Yürüyerek çekilen videoya ve kilometreye **taşınamaz**.
- Kontrolsüz mobil LiDAR da sürüklenir; kontrol noktası ve çevrim kapama her iki sensör için gereklidir. Saha ve rota farklı olduğundan [1] ile [12] doğrudan kıyaslanamaz.
- [1]'deki 9 cm/100 m, gidiş-dönüş çekilmiş ve baz uzunlukları kısıtlanmış bir düzeneğin sonucudur. Tek 360° kameradan **daha kötü** sonuç beklenmelidir.
- LiDAR'ın asıl avantajı karanlıkta çalışması ve doğrudan ölçek vermesidir.
- 360° videoyla tek geçiş çekilmiş, uzun, karanlık ve tozlu bir maden galerisinin TLS ile doğrulandığı bir çalışma **bulamadık**. PoC'nin kapatması gereken asıl boşluk budur.

### Doğruluk beklentisi ve kullanım alanı

| Senaryo | Makul hedef | Uygun iş | Uygun olmayan iş |
|---|---|---|---|
| Tek ayna veya ≤10 m kesit, iyi ışık, ölçek var, tercihen tripod | 1–2 cm [V, 8 ve 9'a dayanır] | Süreksizlik haritalama, aynadan kayıt | Milimetrik konverjans |
| 50–100 m, 360° video, iki uçta kontrol | 5–10 cm [V, 2 ve 10'a dayanır] | Sanal gezi, yaklaşık hacim, yalnız ~20 cm üzeri aşırı kazı [V] | Hassas tasarım uyumu, hakediş hacmi |
| Kilometre, düzenli kontrol | ~10 cm; bunu **çok kameralı** sistem başardı | Envanter, planlama, ilerleme | Deformasyon izleme |
| Kilometre, kontrolsüz | Metre düzeyi | Yalnız görsel gezinti | Her tür ölçüm |

Zamansal analiz için sonuç: iki model arasındaki fark, iki modelin birleşik hatasından büyük değilse "değişim" olarak raporlanmamalıdır. Desimetre düzeyindeki kazı ilerlemesi izlenebilir, milimetrik konverjans izlenemez.

## 4. Yeraltına özgü performans

- **Karanlık:** İncelenen başarılı yeraltı çalışmaları sabit veya taşınan ışık kullandı. Kamerayla hareket eden ışık, gölgeleri kareden kareye değiştirir. Bu hem eşleştirmeyi hem 3DGS'nin sabit görünüm varsayımını bozar. Tünele özel, ışığa duyarlı 3DGS çalışmaları var, ama bağımsız geometrik doğrulamaları yok [D][13].
- **Toz ve sis:** Yeraltı SubT-MRS testinde ORB-SLAM3 orta ve yoğun pusta tamamen başarısız oldu (%0 izleme). DUSt3R ve MASt3R tüm pus düzeylerinde %90'ın üzerinde izlemeyi korudu [D][14]. Test yalnız 6 seçilmiş diziyi kapsıyor. İki yöntem de ticari kullanıma kapalı; sonuç, önerdiğimiz ALIKED/LightGlue için kanıt sayılmaz ve PoC'de sınanmalıdır.
- **Tekrarlayan geometri:** Kendine benzeyen uzun galeriler, kömür madeninde LiDAR-SLAM'da bile yanlış çevrim kapamaya yol açtı [Ö][15]. Bu yüzden otomatik çevrim kapama, benzersiz kodlu hedeflerle doğrulanmalıdır.
- **Doku:** Çıplak kaya dokulu olduğundan fotogrametri için elverişlidir. Püskürtme beton, çamur, su birikintisi ve ıslak parlak yüzeyler zorludur [V].
- **Grizu:** Potansiyel patlayıcı ortamda elektronik ekipman onaylı olmalıdır (ABD'de MSHA onayı, AB'de Grup I M1/M2 kategorileri) [Ö][16]. Tüketici 360° kameraların uygun sertifikası olduğuna dair kanıt bulamadık. **PoC gazsız bir sahada yapılmalı.** Türkiye'deki güncel yükümlülükler iş güvenliği uzmanıyla ayrıca doğrulanmalıdır.

### Sensör karşılaştırması

| | RGB (telefon/aksiyon) | Tüketici 360° | Çoklu senkron kamera | LiDAR SLAM |
|---|---|---|---|---|
| Kapsama | Dar, çok geçiş gerekir | Tek yürüyüşte tam | Tek yürüyüşte tam | Tek yürüyüşte tam |
| Metrik ölçek | Yok; IMU birleşimiyle olabilir | Tek başına güvenilir değil; IMU birleşimiyle olabilir | **Var** (bilinen baz uzunluğu) | **Var** |
| Karanlık | Işık gerekir | Işık gerekir, küçük sensör gürültülü | Işık gerekir | Gerekmez |
| Görsel gerçekçilik | Yüksek | Orta: piksel tüm küreye dağılır | Yüksek | Kamera eklenmezse yok |
| Uygun rol | Ayna detayı | Hızlı koridor çekimi | Kilometre ölçeği | Referans ve üst segment |

## 5. Teknoloji karşılaştırma matrisi

### 5.1 Yöntem aileleri

| Yöntem | Geometri | Görsellik | Ölçeklenme | Platformdaki rolü |
|---|---|---|---|---|
| SfM | Yüksek | – | Bölümleyerek iyi | **Poz omurgası** |
| MVS | Yüksek | Orta | İyi, işlem yoğun | **Ölçüm katmanı** |
| Görsel(-ataletsel) SLAM | Orta, bozulmaya duyarlı | Düşük | Gerçek zamanlı | Çekim anında kapsama geri bildirimi (sonraki aşama) |
| NeRF | Orta | Yüksek | Yavaş görüntüleme | Önerilmiyor: 3DGS daha pratik [V] |
| 3DGS | Orta, gürültülü | **Çok yüksek** | LOD ile iyi | **Görsel katman** |
| İleri beslemeli YZ (VGGT vb.) | Yerelde iyi, küreselde sürüklenir | Orta | Parçalayarak km | Zor bölümlerde ilk değer ve yedek |

İleri beslemeli modellerin neden omurga olmadığı: VGGT-Long, kilometrelik KITTI dizilerinde yapılandırmaya göre çevrim kapama açıkken bile ortalama **yaklaşık 20–45 m** yörünge hatası veriyor [D][17]. Belleğe sığmayan yöntemlere göre ilerlemedir, fakat ölçüm için yetersizdir.

### 5.2 Araçlar ve lisanslar

| Araç | Lisans | Kapalı kaynak ticari ürün | Not |
|---|---|---|---|
| **COLMAP** 4.2.1 | Kendisi BSD | ⚠️ **koşullu** | Varsayılan derlemede LSD (AGPL-3.0) açık ve SiftGPU (yalnız eğitim/araştırma/kâr amacı gütmeyen) kaynakta. Ticari derlemede ikisi çıkarılmalı, ALIKED + LightGlue veya CPU SIFT kullanılmalı, CGAL incelenmeli; böyle bir derlemeyi denemedik. 4.0'da GLOMAP, ALIKED ve LightGlue; 4.1'de küresel kamera ve GPU demet dengelemesi; çoklu kamera düzeneği desteği [18] |
| **gsplat** | Apache-2.0 | ✅ | 3DGS eğitimi için ana aday |
| Nerfstudio | Apache-2.0 | ✅ | Deney ortamı |
| **SuperSplat** | MIT | ✅ | Düzenleme ve web görüntüleme |
| 3DGRUT (NVIDIA) | Apache-2.0 | ✅ | Balıkgözü ve bozulmalı kameralar için güçlü alternatif |
| LightGlue + ALIKED | Apache-2.0 / BSD-3 | ✅ | **SuperPoint ağırlıkları kısıtlı, kullanılmamalı** |
| MapAnything (`-apache` ağırlığı) | Apache-2.0 | ✅ | Metrik çıktılı ileri besleme; diğer ağırlığı ticari değil |
| Depth Anything 3 | Kod Apache-2.0 | ⚠️ modele bağlı | Base, Small, Metric-Large, Mono-Large Apache; Large ve Giant ticari değil |
| VGGT | Özel Meta lisansı | ⚠️ | Yalnız `VGGT-1B-Commercial` ağırlığı; başvuru gerekli, askerî kullanım yasak |
| stella_vslam | BSD-2 | ⚠️ yalnız ≥0.3 | 360° destekli SLAM; README'si 0.3 öncesinin GPL'li ORB-SLAM2 türevi sayılmasını öneriyor |
| AliceVision | MPL-2.0 | ✅ koşullu | Değiştirilen dosyalar açılmalı |
| OpenMVS | AGPL-3.0 | ❌ / ⚠️ | Ağ üzerinden sunulan üründe kaynak açma yükümlülüğü riski |
| LichtFeld Studio, ORB-SLAM3 | GPL-3.0 | ⚠️ | Ürüne gömülmemeli; ORB-SLAM3 için ticari lisans istenebilir |
| DUSt3R, MASt3R, MASt3R-SLAM | CC BY-NC-SA 4.0 | ❌ | Yalnız araştırma |
| VGGT-Omega | FAIR ticari olmayan | ❌ | Çıktının ticari kullanımı da yasak |
| Özgün 3DGS ve 2DGS | Inria/MPII ticari olmayan | ❌ | İzin istenebilir |
| Pi3 | Kod BSD, ağırlık CC BY-NC | ❌ | |
| RealityScan (ticari yazılım) | <1 M USD gelirde ücretsiz, üstünde koltuk başı 1.250 USD/yıl | ✅ | PoC'de karşılaştırma tabanı [19] |
| Postshot (ticari yazılım) | Ücretsiz plan ticari değil | ⚠️ | Fiyat doğrulanamadı |

Bu tablo depo sayfalarına dayanır, hukuki görüş değildir. Üründen önce ağırlıkların eğitim verisi koşulları dahil lisans incelemesi yapılmalıdır.

### 5.3 Donanım

- LOD tabanlı bir yöntem, 60 milyonun üzerinde Gaussian içeren sahneleri tek 24 GB RTX 3090'da eğitti (değerlendirme 141 GB'lık H200'de yapıldı). Milyon Gaussian başına yaklaşık 1 GB sistem belleği gerekiyor [D][20].
- 2 km'lik örnekte 22.690 görüntü vardı [1]. Bunlar 4.538 beşli çekimdir; gidiş-dönüş dahil tünel metresi başına ~2,3 çekim eder. Depolama ve eşleştirme maliyeti baştan planlanmalıdır.
- **Bu bilgisayar (GTX 1060 6 GB, 16 GB RAM) PoC için yeterli değil.** Postshot en az RTX 2060 istiyor, LichtFeld Studio da aynı nesli şart koşuyor. Küçük SfM denemeleri yapılabilir; MVS ve 3DGS için 24 GB'lık bir GPU (yerel ya da kiralık) ve 64 GB RAM öneriyoruz [V].

## 6. Rakip analizi

| Ürün | Girdi | Madene özgü | Yayımlanmış doğruluk | Bizim için anlamı |
|---|---|---|---|---|
| **Cupix** | Tüketici 360° video | Hayır, inşaat odaklı | Üretici vermiyor; bağımsız test 5–7 cm RMSD (kontrol noktası) [10] | En yakın teknik eşdeğer. "360° videodan ölçülebilir 3B" **zaten var** |
| **FaceCapture** | El cihazı, LiDAR + kamera | Evet: Deswik, Leapfrog, Vulcan, Surpac, Datamine, Micromine aktarımı | Vermiyor | Ayna haritalamada güçlü. Aktarım formatları asgari beklentiyi gösteriyor |
| **ShapeMetriX** (Rocscience) | **Telefon fotoğrafı** | Evet | "Santimetre mertebesi" [Ü][21] | Bir madende geliştirme kazılarının tamamında kullanılıyor. Ucuz kamera fikri madende yeni değil |
| **Hovermap** (Emesent) | LiDAR | Evet | ST-X için ±10 mm yeraltı, ST için ±%0,03 sürüklenme [Ü][22]; bağımsız ölçüm %0,12 [12] | Doğrulukta üst segment |
| **ThingWave** | Hazır 3B model + sensör | Evet | – | Olası ortak |
| **Postshot / RealityScan** | Foto/video | Hayır | – | Bileşen veya karşılaştırma tabanı |
| **Insta360 Spatial Capture** | 360° video → splat | Hayır | – | Kamera üreticisi görsel katmanı metalaştırıyor. İşleme üçüncü taraf bulutunda [Ö][23] |

### Farklılaşma

"Videodan fotogerçekçi 3B" tek başına savunulabilir bir fark değildir. Adaylar, gücüne göre:

1. **Doğruluk belgesi:** Her modelle birlikte bağımsız kontrol noktası hatası, belirsizlik haritası ve ölçüm başına ± değeri. İncelediğimiz görüntü tabanlı ürün sayfalarının hiçbirinde bulunmadı; bağımsız Cupix testi de "kara kutu" işlemeyi sınırlılık olarak belirtiyor [10].
2. **Şirket içi (on-premise) işleme:** Maden verisi hassastır; Cupix'in işlemesi bulutta.
3. **Plan–gerçek karşılaştırması (yeni ana odak):** Videodan çıkan modelin DXF galeri, havalandırma ve elektrik planlarıyla karşılaştırılması. Yönetmelik yeraltı planının en geç ayda bir güncellenmesini istiyor. FaceCapture de tasarımla karşılaştırma sunuyor; fark, tesisat katmanları ve yalnız kamera kullanımı olabilir [V].
4. **Kamera bağımsızlığı ve düşük giriş maliyeti:** LiDAR alamayan küçük ve orta ölçekli madenler.

Bunlar **pazar hipotezidir**. Müşteri talebi ve ödeme isteği bu araştırmada doğrulanmadı. Yeraltı madeni için video → splat → ölçüm zincirinin tamamını sunan bir ürün bulamadık; bu, olmadığını kanıtlamaz.

## 7. Önerilen sistem mimarisi

```mermaid
flowchart TD
    A[Çekim: 360°/RGB video + ışık + kodlu hedefler] --> B[Kalite kapısı: bulanıklık, pozlama, örtüşme]
    B --> C[Kare seçimi ve maskeleme: operatör, araç, su]
    C --> D[SfM: bölüm bazlı, rig kısıtlı]
    K[Kontrol noktaları ve bilinen uzunluklar] --> E
    D --> E[Poz grafiği: ölçek, çevrim kapama, maden koordinatı]
    E --> F[MVS → nokta bulutu ve mesh]
    E --> G[3DGS → görsel katman]
    F -. derinlik ve yüzey kısıtı .-> G
    F --> H[Doğruluk raporu]
    F --> I[Web görüntüleyici]
    G --> I
    H --> I
    I --> J[Sonraki aşamalar: zaman, sensör, VR]
```

**Değişmez tasarım kuralları**

- **Tek poz kaynağı:** Ölçüm ve görsel katman aynı pozlardan üretilir.
- **Ölçüm mesh/nokta bulutundan yapılır.** Kullanıcı splat'e tıklasa bile değer geometri katmanından okunur ve belirsizliğiyle gösterilir.
- **Ölçek yoksa ölçüm aracı kapalıdır.** Model "yalnız görsel" olarak etiketlenir.
- **Kontrol noktaları ikiye ayrılır:** Bir kısmı hesapta, bir kısmı yalnız denetimde kullanılır. Aksi hâlde raporlanan hata yanıltıcı olur.
- **Bileşenler değiştirilebilir:** Eşleştirici, MVS ve splat eğitimi standart dosya formatlarıyla ayrılır.

**360° görüntü işleme:** COLMAP artık küresel görüntüyü doğrudan işliyor, ancak kendi notları bunun perspektif görünümlere bölmekten genellikle daha hızlı **ama daha az doğru** olduğunu belirtiyor [18]. Başlangıç noktası perspektif bölme + rig kısıtı olmalı.

**Ölçekleme:** Kavşaklardan bölünen, örtüşen bölümler (~50–100 m [V]) bağımsız işlenir ve ortak hedeflerle bağlanır. Değişen galeri tek başına yeniden işlenebilir; bu, zamansal analizin de temelidir. Kontrol noktası sıklığı literatürde net değil ve PoC'nin ölçmesi gereken bir değişkendir.

## 8. Riskler

| # | Risk | Olasılık / etki | Önlem | Alternatif |
|---|---|---|---|---|
| 1 | Uzun galeride sürüklenme | Yüksek / yüksek | Dağıtılmış kontrol, gidiş-dönüş çekim, kavşakta halka | Çoklu kamera veya LiDAR yörüngesi |
| 2 | Metrik ölçek yok | Kesin / yüksek | Ölçek çubuğu, kodlu hedef | Kalibre stereo |
| 3 | Işık yetersiz, hareket bulanıklığı | Yüksek / yüksek | Yaygın LED, sabit pozlama, yavaş yürüyüş, kalite kapısı | Küçük bölümde fotoğraf |
| 4 | Toz, su, tekrarlı doku | Orta / yüksek | Öğrenilmiş eşleştirici, kodlu hedef, maskeleme | LiDAR |
| 5 | Grizulu sahada ekipman yasağı | Sahaya bağlı / engelleyici | Gazsız PoC sahası | Sertifikalı muhafaza |
| 6 | Lisans ihlali (COLMAP'in varsayılan derlemesi dahil) | Orta / yüksek | Bölüm 5.2 listesi, özel derleme, bağımlılık envanteri | Ticari lisans alma |
| 7 | Referans veri bulunamaması | Orta / engelleyici | TLS/total station hizmeti, üniversite ortaklığı | Yalnız ölçülmüş mesafeler (daha zayıf kanıt) |
| 8 | Ürün farkının zayıf kalması | Orta / yüksek | PoC ile paralel 5–10 maden görüşmesi | Mevcut ikiz platformuna geometri bileşeni olmak |
| 9 | Görsel gerçekçiliğin doğruluk sanılması | Yüksek / yüksek | Belirsizlik gösterimi, "yalnız görsel" etiketi | – |
| 10 | Kayan perde, video sıkıştırma, 360° birleştirme izleri | Yüksek / orta | Ham çift balıkgözü kayıt, düşük hız, yüksek bit hızı | Global perdeli kamera |
| 11 | Çekim yapanın tahkimatsız bölgede güvenliği | Sahaya bağlı / çok yüksek | Yalnız tahkimatlı alan, saha güvenlik onayı | Uzatma direği, araç veya İHA |
| 12 | Çalışan görüntüleri (KVKK) | Orta / orta | Otomatik kişi maskeleme, saklama politikası | Vardiya dışı çekim |

## 9. PoC kapsamı ve metrikler

**Saha:** Gazsız, erişimi kolay, 50–100 m tünel (P1), sonra kavşak içeren ~200 m (P2). Üniversite deneme ocağı idealdir.

**Çekim:** Bir tüketici 360° kamera + bir RGB kamera, taşınan LED ışık, kodlu hedefler. Aynı rota gidiş-dönüş ve iki bağımsız tekrar.

**Referans:** TLS bulutu ve total station ile ölçülmüş hedefler (hedef hata ≤1 cm).

**Kontrol düzeni:** P1'de her uçta en az 3 nokta hesaba girer. Aralarına yayılmış en az 8 nokta yalnız denetim için ayrılır. P2'de temel düzen 50 m'de bir kontrol istasyonudur. Bu sayılar öneridir [V].

**Karşılaştırılacak hatlar**

- A: COLMAP SfM + MVS (perspektif bölme)
- B: A + gsplat görsel katmanı
- C: RealityScan (ticari taban)
- D: İleri beslemeli ilk değer (ticari ağırlıklı model); yalnız A'nın başarısız olduğu bölümlerde

**Kapsam dışı:** VR, canlı sensör, otomatik değişim analizi, gerçek zamanlı işleme, çok kullanıcılı platform.

| Metrik | P1 geçme eşiği | P2 geçme eşiği |
|---|---|---|
| Bağımsız denetim noktası RMSE | ≤10 cm (iddialı hedef ≤5 cm) | ≤10 cm |
| 1–10 m'lik bilinen mesafelerde hata | ≤2 cm | ≤2 cm |
| Kontrolsüz uç sürüklenmesi (yalnız girişteki kontrolle) | Ölçülür, eşik yok | Ölçülür, eşik yok |
| Hizalanan kare oranı | ≥%95, tek parça | ≥%90, tek parça |
| Bütünlük (10 cm içinde model bulunan TLS yüzeyi) | ≥%90; 5 cm oranı da raporlanır | ≥%85 |
| Tekrarlanabilirlik (iki çekim arası medyan fark) | ≤3 cm | ≤5 cm |
| Görsel kalite, ayrılmış karelerde | PSNR ≥24 dB + kullanıcı değerlendirmesi | Aynı |
| Elle müdahale | Kaydedilir | ≤1 kişi-saat |
| İşleme süresi (24 GB GPU) | ≤24 saat | ≤48 saat |

Eşikler **bizim önerimizdir** [V]; bölüm 3'teki sonuçlardan türetildi. P1 eşiği, tüketici 360° videosu için yayımlanmış 5–7 cm'lik sonuçla uyumludur [10]; 5 cm hedefi bu sonucu aşmayı gerektirir. PSNR eşiği, özelleşmiş bir tünel yönteminin 24,5–27,5 dB aralığına bakılarak seçildi [13]. İlk saha müşterisinin gerçek tolerans ihtiyacıyla güncellenmelidir.

**Ek deneyler:** IMU ile ölçek kestirimini ve ham balıkgözü ile birleştirilmiş videoyu karşılaştırmak; kontrol noktası aralığını 25/50/100 m olarak seyreltip hatayı ölçmek; ışığı ve yürüyüş hızını değiştirmek; tek yön ile gidiş-dönüşü karşılaştırmak. Kontrol noktası aralığı eğrisi, saha maliyetini belirlediği için PoC'nin en değerli çıktısıdır.

## 10. Yol haritası ve geçiş kapıları

Süreler saha erişimi ve ekip belli olmadığı için verilmedi; ilerleme takvimle değil kapıyla yönetilir.

| Aşama | İçerik | Geçiş koşulu |
|---|---|---|
| **Ön pilot** | Açık veriyle masaüstü denemeleri: Hilti UG1 (video + DXF) ve MIN3D (yeraltı + lazer tarama) | [Pilot planındaki](veri-ve-pilot-plani.md) eşikler |
| **0. Hazırlık** | Saha, referans ölçüm, GPU, çekim protokolü; maden görüşmeleri | Aşağıdaki başlangıç listesi tamam |
| **1. P1** | Tek tünel, hat A–D karşılaştırması | P1 eşikleri |
| **2. P2** | 200 m, kavşak, kontrol aralığı deneyi | P2 eşikleri; ≥3 madenden somut ilgi |
| **3. MVP** | Otomatik hat, web görüntüleyici, doğruluk raporu, aktarım | Bir pilot madende dışarıdan destek olmadan kullanım |
| **4. Ölçek** | Kilometre, LOD, artımlı güncelleme | ≥1 km'de ≤10 cm denetim noktası RMSE (hedef; bağımsız noktalarla gösterilmiş örneği bulunamadı) |
| **5. İkiz** | Değişim analizi, sensör entegrasyonu, VR | Değişim eşiği ölçülmüş model hatasının üzerinde |

**Geliştirmeye başlamak için gereken koşullar**

- [ ] Gazsız test sahasına yazılı erişim
- [ ] TLS veya total station referansı
- [ ] 24 GB GPU erişimi
- [ ] Taşınabilir ışık ve kodlu hedefler
- [ ] Hedef kullanım senaryosu ve gereken tolerans (en az bir madenle görüşülerek)

**Durdurma veya yön değiştirme ölçütleri**

- P1'de RMSE 5–10 cm → devam edilir, ürün tanımı bu doğruluğa göre sınırlandırılır.
- P1'de iki çekim denemesinden sonra RMSE >10 cm → yalnız video yerine çoklu kamera ya da LiDAR yörüngesi.
- Hedef doğruluk için 25 m'den sık kontrol gerekiyorsa → saha maliyeti avantajı büyük olasılıkla kaybolur; ayna/kısa kesit ürününe daraltılır.
- Görüşülen madenler 5–10 cm'yi yetersiz buluyorsa → görsel denetim ve eğitim ürününe yönelinir.

## 11. Sınırlılıklar

- Tünel aynası videogrametrisi [9], 3DGS tünel bölümü [4] ve Akita çalışmaları [2][7] için tam metne erişilemedi.
- Ant3D'nin 80 m'lik tüneldeki yeni sürümünü inceleyen 2026 makalesine ve LiDAR destekli maden 3DGS çalışmasına ulaşılamadı; ikisi de PoC'den önce okunmalı.
- Lisans bilgilerinin bir bölümü depo etiketine dayanır. Bağımlılıkları yalnız COLMAP'te kısmen inceledik; gsplat, Nerfstudio ve diğerlerinde aynı kontrol yapılmadı.
- Kritik sonuçlar ayrı bir yapay zekâ denetçisine kontrol ettirildi ve bulguları işlendi. Bu, bir fotogrametri uzmanının veya hukukçunun incelemesi yerine geçmez.
- Türkiye mevzuatının yalnız plan ve harita hükümleri incelendi (pilot planında). Pazar büyüklüğü, fiyatlandırma ve talep incelenmedi.

## 12. Kaynakça

1. Perfetti, Elalailyi, Fassi (2022). *Portable Multi-Camera System: From Fast Tunnel Mapping to Semi-Automatic Space Decomposition and Cross-Section Extraction.* ISPRS Archives XLIII-B2. https://doi.org/10.5194/isprs-archives-XLIII-B2-2022-259-2022
2. Binala, Owada, Toriya, Adachi (2026). *UAV-Based 3D Gaussian Splatting for Rapid Reconstruction and Visualization of Underground Tunnels.* MMIJ 2026. https://pub.confit.atlas.jp/en/event/mmij2026b/presentation/2416
3. Yu ve ark. (2026). *3D Gaussian Splatting for Large-Scale 3D Reconstruction: An Evaluation and Quality Analysis.* ISPRS Annals XI-2. https://isprs-annals.copernicus.org/articles/XI-2-2026/403/2026/
4. Janiszewski ve ark. (2026). *3D Gaussian Splatting for virtual tunnel visits and remote rock mass inspections.* CRC Press. https://www.taylorfrancis.com/chapters/oa-edit/10.1201/9781042001064-183/3d-gaussian-splatting-virtual-tunnel-visits-remote-rock-mass-inspections-janiszewski-okutu-ayiku-torkan-uotinen-rinne
5. Ouster, *Mine Vision Systems* örnek çalışması. https://ouster.com/insights/case-studies/mine-vision-systems · FaceCapture: https://minevisionsystems.com/facecapture
6. ThingWave, *Digital Twin.* https://www.thingwave.com/digital-twin
7. Binala ve ark. (2024). *UAV-Based Mapping and Modeling System…* MMIJ 2024. https://pub.confit.atlas.jp/en/event/mmij2024b/presentation/3201-08-05
8. Janiszewski, Torkan, Uotinen, Rinne (2022). *Rapid Photogrammetry with a 360-Degree Camera for Tunnel Mapping.* Remote Sensing 14(21), 5494. https://www.mdpi.com/2072-4292/14/21/5494
9. *Tunnel Face Videogrammetry for Low-Cost Digitization and Discontinuity Set Orientation Measurements* (2024), Aalto. https://research.aalto.fi/fi/publications/tunnel-face-videogrammetry-for-low-cost-digitization-and-disconti/
10. Honti, Erdélyi, Funtík (2026). *Evaluation of Point Cloud Generation from 360° Videos of Indoor Spaces and Heritage Sites.* ISPRS Archives XLVIII-2/W12. https://doi.org/10.5194/isprs-archives-XLVIII-2-W12-2026-199-2026
11. Perfetti, Fassi, Vassena (2024). *Ant3D: A Fisheye Multi-Camera System to Survey Narrow Spaces.* Sensors 24(13), 4177. https://www.mdpi.com/1424-8220/24/13/4177
12. Fahle ve ark. (2022). *Analysis of SLAM-Based Lidar Data Quality Metrics for Geotechnical Underground Monitoring.* Mining, Metallurgy & Exploration 39. https://doi.org/10.1007/s42461-022-00664-3
13. Li ve ark. (2026). *DLG-GS: Dynamic Lighting-Aware Real-Time 3D Gaussian Splatting for Weak-Texture Tunnel Scenes.* Remote Sensing 18(11), 1705. https://www.mdpi.com/2072-4292/18/11/1705
14. Kumar, Deepak, Kumar (2026). *Robust Visual SLAM for UAV Navigation in GPS-Denied and Degraded Environments.* https://arxiv.org/abs/2605.03678
15. *Research on multimodal data enhanced SLAM algorithm for global mapping of underground coal mines* (2025). Scientific Reports. https://www.nature.com/articles/s41598-025-21053-y
16. NIOSH, *Comparison of U.S. Mining Industry Criteria for Intrinsically Safe Apparatus to Similar IEC-Based Standards.* https://www.cdc.gov/niosh/mining/content/comparisonofminingcriteria.html
17. Deng ve ark. (2025/2026). *VGGT-Long.* https://arxiv.org/abs/2507.16443
18. COLMAP sürüm notları. https://colmap.github.io/changelog.html
19. RealityScan lisansı. https://www.realityscan.com/en-US/license
20. *A LoD of Gaussians: Unified Training and Rendering for Ultra-Large Scale Reconstruction with External Memory.* https://arxiv.org/abs/2507.01110
21. Rocscience, Ferbasa ShapeMetriX örnek çalışması (2026). https://www.rocscience.com/learning/a-critical-discontinuity-revealed-60-less-exposure-ferbasas-shapemetrix-workflow
22. Emesent Hovermap teknik özellikleri. https://knowledge.emesent.com/docs/hovermap-specifications
23. *Insta360 X6 Spatial Capture.* https://radiancefields.com/insta360-brings-gaussian-splatting-to-the-x6-with-spatial-capture

**Depolar (lisans kaynakları):** [COLMAP](https://github.com/colmap/colmap) · [OpenMVS](https://github.com/cdcseacave/openMVS) · [VGGT](https://github.com/facebookresearch/vggt) · [VGGT-Omega](https://github.com/facebookresearch/vggt-omega) · [DUSt3R](https://github.com/naver/dust3r) · [MASt3R](https://github.com/naver/mast3r) · [MASt3R-SLAM](https://github.com/rmurai0610/MASt3R-SLAM) · [MapAnything](https://github.com/facebookresearch/map-anything) · [Depth Anything 3](https://github.com/ByteDance-Seed/Depth-Anything-3) · [Pi3](https://github.com/yyfz/Pi3) · [LightGlue](https://github.com/cvg/LightGlue) · [Nerfstudio](https://github.com/nerfstudio-project/nerfstudio) · [gsplat](https://github.com/nerfstudio-project/gsplat) · [3DGRUT](https://github.com/nv-tlabs/3dgrut) · [SuperSplat](https://github.com/playcanvas/supersplat) · [3DGS](https://github.com/graphdeco-inria/gaussian-splatting) · [2DGS](https://github.com/hbb1/2d-gaussian-splatting) · [LichtFeld Studio](https://github.com/MrNeRF/LichtFeld-Studio) · [ORB-SLAM3](https://github.com/UZ-SLAMLab/ORB_SLAM3) · [stella_vslam](https://github.com/stella-cv/stella_vslam) · [AliceVision](https://github.com/alicevision/AliceVision)
