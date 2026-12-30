# Maden Dijital İkiz

RGB veya 360° videodan ölçülebilir ve fotogerçekçi 3B maden modelleri üretmeyi hedefleyen platform.

**Durum:** Hedef saha açık ocak olduğu için ilk hedef, proje çiziminden 3B ikiz çıkarmak; bunun ilk pilotu örnek bir çizimle çalışıyor. Yeraltı video çalışması: tarafsız sınavda kamera yolu geçti (5,8 cm), plan karşılaştırması yanlış uyarı oranında kaldı (%40, hedef %10); gerçek, karanlık bir maden galerisinde pilot yapıldı. Ürün teknoloji yığını seçilmedi.

- [Fizibilite raporu](docs/fizibilite-raporu.md): karar, kanıtlar, mimari, riskler, PoC metrikleri ve yol haritası
- [Açık veri, CAD entegrasyonu ve pilot planı](docs/veri-ve-pilot-plani.md): veri kümeleri, plan–gerçek karşılaştırması, saha adayları
- [Pilot 1 sonucu](docs/pilot1-sonuc.md): video ile DXF planının karşılaştırılması
- [Açık ocak pilotu](docs/acik-ocak-pilotu.md): kotlu 2B çizimden ölçülebilir 3B ocak ve gerçekçi saha görünümü; `ocak/ikiz.html` çift tıklayınca açılır
- [Mormont drone pilotu](docs/mormont/README.md): gerçek bir ocağın 347 drone fotoğrafından 3B model, resmî kazı planıyla karşılaştırma ve seçilmiş kaynaklar
- [Birleşik maden pilotu](docs/yeralti-pilotu.md): açık ocak + altındaki yeraltı madeni
- [Mühendislik çalışma alanı](docs/calisma-alani.md): `baslat.bat` ile açılır; kendi DXF çizimini ve taramanı yükle, ölç, kesit al, denetle, raporla
- [Tanıtım filmi](film/README.md): dijital ikiz ve VR eğitim vizyonunu anlatan WebGL film
- [Tünel pilotu](docs/tunel-pilotu.md): gerçek, karanlık bir maden galerisinde deneme

## Klasörler

- `pilot1/`: otopark pilotu (video + DXF) · `tunel/`: karanlık galeri pilotu · `bulut/`: Kaggle/Modal eğitimleri
- `film/`: tanıtım filmi · `ocak/`: 3B açık ocak sayfası · `yeralti/`: çizimden 3B galeri ağı · `web/`: proje listesi ve yerel sunucu · `drone/`: drone fotoğrafından model ve plan karşılaştırması
- `data/` depoda yoktur (veri kümeleri ve ara ürünler)

## Lisans uyarısı

Sonuç görselleri Hilti-Trimble-Oxford (CC BY-NC-SA 3.0) ve MIN3D (CC BY-NC-SA 4.0) verilerinden türetildi: **ticari kullanım yok**. `ocak/` sayfası Esri uydu görüntüsü içerir; depo herkese açılmadan önce bu koşullar incelenmeli. `docs/mormont/` © swisstopo verisi ve Pix4D ile Vaud Kantonu verisinden türetilmiş sonuçlar içerir; koşulları [burada](docs/mormont/referans/KAYNAKLAR.md).
