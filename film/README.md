# Tanıtım filmi

`index.html` dosyasına çift tıklayın; internet gerekmez. 1 dk 9 sn, sesli. İlk açılış ~15 sn sürebilir.

- **Marka ve kapanış yazısı:** `js/kurgu.js` içindeki `MARKA`
- **Altyazılar ve eğitim listesi:** `js/kurgu.js` içindeki `YAZILAR` ve `KONULAR`
- **Sahneler:** `js/kurgu.js` içindeki `CEKIM`. Süre veya kesme değişirse müzik (`js/ses.js` -> `js/muzik.js`) de yeniden üretilmeli
- **Modeller:** `blender/*.py` betikleri Blender 5.3 ile `js/model/*.js` dosyalarını üretir (`isci.py`, `gozluk.py`, `cihazlar.py`, `yukleyici.py`)
- **Yüzler:** `blender/yuz.py`, MPFB 2.0.18 eklentisi (GPL) ve MakeHuman sistem varlıklarıyla (CC0) üretir; ikisi de depoda yer almaz, ayrı bir Blender profiline kurulmalıdır. Filme yalnız üretilen model ve CC0 dokular girer.
- **MP4:** `maden-dijital-ikizi.mp4` aynı filmin 1080p kaydıdır; içerik değişirse yeniden üretilmelidir

## İçerikteki iddiaların kaynağı

- Eğitim başlıkları: ABD yeni yeraltı işçisi eğitimi, [30 CFR 48.5(b)](https://www.law.cornell.edu/cfr/text/30/48.5) ile Maden İşyerlerinde İSG Yönetmeliği'nden derlendi. Türkiye'deki resmî müfredat listesi değildir.
- "Metan %1,5'i geçerse elektrik kesilir": Maden İşyerlerinde İSG Yönetmeliği, Ek-3, 10.15.
- VR eğitim, yüz yüze zorunlu eğitimin yerine geçer demiyoruz; onu tamamlar.

Görüntü ve müzik kodla üretilir, saha verisi içermez. three.js (MIT) ve Archivo (OFL) lisansları `lib/` içindedir.
