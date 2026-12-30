# Mühendislik çalışma alanı

`baslat.bat` ile `http://127.0.0.1:8080` açılır. İlk açılışta gereken paketleri ve örnek çizimleri kendisi indirir; bunun için yalnız [Python 3.12](https://www.python.org/downloads/) ve internet gerekir, birkaç dakika sürer. Yalnız bu bilgisayardan erişilir; dosyalar dışarı gönderilmez.

## Ne yapar?

| Bölüm | İçerik | Çıktı |
|---|---|---|
| Projeler | DXF ve isteğe bağlı OBJ taraması yükleme, arama, silme. Projeler elle silinene kadar `data/denemeler/` altında kalır | |
| Araçlar | Nokta (N), mesafe ve eğim (M), alan (A), kesit (K); çizim köşesini yakalama; canlı koordinat | CSV |
| Kesit | Tasarım, tarama ve galeriler tek profilde; genel şev açısı; paralel kaydırma; düşey abartı | CSV, DXF |
| Hacim ve tonaj | Kot dilimine göre kazı, tonaj, kamyon seferi, kalan iş | CSV |
| Tasarım denetimi | Yol eğimi ve genişliği, şev, basamak, rampa, hava hızı, kaçış yolu | CSV |
| Tarama farkı | Tolerans içi, fazla kazı, kalan; öğe öğe döküm ve dağılım | CSV |
| Kaynak dosyalar | Projenin hangi dosyalardan oluştuğu: görevi, kaynağı, kullanım koşulu, boyutu ve SHA-256 parmak izi | CSV |
| Rapor | Görünüm, kesit, tablolar, kaynak dosyalar ve varsayımlar | Yazıcı, PDF |

Ölçümler ve sınır değerler o tarayıcıda saklanır; başka bilgisayara veya tarayıcıya taşınmaz.

## Dil

Üst çubuktaki **TR / EN** düğmesi arayüzü, hata iletilerini, raporu ve dışa aktarılan dosyaları (CSV başlıkları, ondalık işareti, DXF katman adları) değiştirir. Seçim o tarayıcıda saklanır. Verdiğiniz proje adları ve notlar çevrilmez. Belgeler ve tanıtım filmi yalnız Türkçedir.

## Yöntem ve sınırlar

- Yol genişliği (en geniş kamyon × 3,5) ve %10 eğim başlangıç değerlerinin kaynağı uygulamadaki "Kaynak dosyalar" sayfasındadır. Bütün sınırlar örnektir.
- Tarama farkı düşey ölçülür; dik şevde küçük yatay kayma büyük görünür. Hizalama yapılmaz.
- Genel şev açısı kesit düzlemindeki görünen açıdır; kesit şeve dik çizilmelidir.
- Şev duraylılığı, cevher ve dekapaj ayrımı, kazı takvimi hesaplanmaz.

## Geliştirme

- Örnek madenin ve pilotların kaynakları tek yerde durur: `web/referanslar.json`. Yeni kaynak eklenince orası güncellenir, ardından `--yenile` çalıştırılır.
- Hesaplar `ocak/hesap.js`, arayüz `ocak/muhendis.js` ve `ocak/sablon.html`.
- Arayüz değişince örnek sayfa Blender veya `data/` gerekmeden yenilenir: `python ocak/ikiz.py --yenile`. Önceden yüklenmiş projeler eski arayüzle kalır; çizimi yeniden yükleyin.
- Ekrana çıkan metin Türkçe yazılır, İngilizcesi `web/dil.js` sözlüğüne eklenir. Eksik kalanı `node web/test_dil.js` bulur.
- Testler: `node web/test_dil.js`, `node ocak/test_hesap.js`, `python web/test_sunucu.py`, `python ocak/test_cizim.py`, `python yeralti/test_galeri.py`.
