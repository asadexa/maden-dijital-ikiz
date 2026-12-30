# Birleşik Maden Pilotu: Açık Ocak + Yeraltı

Tarih: 30 Aralık 2026

Örnek [açık ocağın](acik-ocak-pilotu.md) altına, ocak tabanındaki ağızdan rampayla inilen üç katlı bir yeraltı madeni eklendi. İkisi tek sayfada gezilir; ayrıca kendi DXF çizimini yükleyip deneyebileceğin yerel bir web sayfası var.

![Kesit](maden-kesit.jpg)
![Rampa](yeralti-ici.jpg)

## Çalıştırma

`baslat.bat` dosyasına çift tıkla; tarayıcıda `http://127.0.0.1:8080` açılır. Yalnız bu bilgisayardan erişilir, yüklenen çizim dışarı gönderilmez.
"Kaynaklar ve varsayımlar" sayfası, kullanılan çizim, tarama, uydu görüntüsü ve dokuları kaynak ve lisanslarıyla gösterir.
`ocak/ikiz.html` (33 MB) sunucu olmadan da çift tıklayınca açılır; o zaman yalnız çizim yükleme çalışmaz.

## Yeraltı çizimi nasıl olmalı?

- Galerinin **taban orta çizgisi**, kotlu çizgi olarak (LINE, LWPOLYLINE, POLYLINE).
- Kesit katman adının sonunda: `RAMPA_5.5x5.8` (genişlik × yükseklik), `KUYU_D4` (çap). Yoksa 5×5 m kabul edilir ve uyarı verilir.
- Üretim odası: kalınlığı (thickness) olan kapalı LWPOLYLINE; katman adında `KAZILDI` geçerse boşluk açılır.
- Tür (rampa, galeri, kuyu) katman adından değil eğimden bulunur. Uçları 0,5 m'den yakın çizgiler bağlı sayılır.

## Neler hesaplanıyor?

| Hesap | Yöntem | Denetim |
|---|---|---|
| Uzunluk, kesit, eğim | Çizgiden doğrudan | Elle hesaplanan örnekler |
| Boşluk hacmi | Galeriler tek boşlukta birleştirilir, kesişen hacim bir kez sayılır | Elle hesaplanan kesişimle %1 içinde |
| Çıkışa uzaklık | Ağda en kısa yol | Elle hesaplanan örnek |
| Tek kaçış yolu | Her bölüm sırayla kapatılıp çıkışa ulaşılıyor mu bakılır | İki örnek |
| Hava dağılımı | ΔP = R·Q², fan 90 m³/s; kaçış kuyusunun kapıları kapalı | Paralel iki yolda bilinen 60/30 oranı; her düğümde giren = çıkan |

Testler: `python yeralti/test_galeri.py` (9 test).

Hava hesabı eğitim amaçlıdır: sürtünme katsayısı varsayımdır (0,012); regülatör, kapı, yardımcı fan ve doğal çekiş yoktur. Kaçış analizi de resmî bir güvenlik değerlendirmesi değildir.

## Gerçek ve temsilî

- **Yeraltı planı bizim çizimimiz** (`yeralti/plan.py` → `yeralti/ornek_yeralti.dxf`). İki kısa aramada açık kaynak, kotlu bir yeraltı proje çizimi bulunamadı. Ara katlı uzun delik yöntemine göre kuruldu: %14,3 rampa, 245/220/195 katları, hava ve kaçış kuyusu. Hiçbir gerçek madenin projesi değildir.
- Kaya pürüzü, tahkimat, lambalar, borular, levhalar ve makineler temsilîdir; ölçüleri etkilemez.
- Yeraltı görünümünde videodan çıkarılan [tünel modeli](tunel-pilotu.md) kullanılmadı.

## Yeniden üretme

```
blender -b --factory-startup -P ocak/blender/modeller/yeralti.py
python yeralti/plan.py
python ocak/ikiz.py data/ocak/kaynak/playpit2023.dxf --tarama data/ocak/kaynak/PlaypitSurf.obj --ad "Örnek Maden" --saha --yeralti yeralti/ornek_yeralti.dxf
```

Önce açık ocak pilotundaki veri adımları çalıştırılmış olmalı. Python paketleri `requirements.txt` içindedir. Yüklenen çizimlerde kullanılan iki kaya dokusu `yeralti/doku/` içinde hazırdır.

## Sınırlar

- Yüklenen çizimde gerçekçi arazi ve makineler yoktur; ocak teknik görünümde, yeraltı kaya görünümüyle açılır.
- Aynı anda tek çizim (ocak veya yeraltı) yüklenebilir.
- DWG okunmaz. Gerçek bir maden projesiyle ve gerçek telefonda denenmedi.
