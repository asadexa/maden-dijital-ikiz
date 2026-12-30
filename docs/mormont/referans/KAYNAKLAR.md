# Referans takımı

3,4 GB kaynaktan seçildi. Tamamını `drone/indir.py` kaynağından indirir, bu klasörü `drone/referans.py` yeniden üretir.

**Depoda olmayanlar:** Depo herkese açık. Yeniden yayımlama izni doğrulanmayan dosyalar ⛔ ile işaretlendi ve yalnızca yerelde duruyor.

| Dosya | Ne | Kaynak |
|---|---|---|
| ⛔ `drone_1..4_*.jpg` | 347 fotoğraftan ocağın dört ayrı yerini gösteren dördü, küçültülmüş | Pix4D örnek veri kümesi "Quarry" |
| ⛔ `yer_noktalari.csv` | Sahada ölçülmüş 9 nokta (İsviçre LV03 koordinatı, metre) | aynı |
| `hava_2020.jpg`, `hava_2023.jpg` | Uçaktan çekilmiş hava fotoğrafı, ocak çevresi, küçültülmüş | swisstopo SWISSIMAGE 10 cm |
| `yukseklik_1m.npz` | 2019 ve 2021 arazi yüksekliği, 1 m aralığa seyreltilmiş | swisstopo swissALTI3D |
| ⛔ `pac308_plan.pdf` | Kazı izni planı, 1:5000, özgün dosya | Vaud Kantonu, PAC 308 |
| ⛔ `pac308_yonetmelik.pdf` | Planın kuralları, Fransızca, özgün dosya | aynı |
| `sinir.json` | Plandan okunan sınırlar, yerel koordinat (LV03 − 530900 / 167500) | bu projede üretildi |
| ⛔ `plan_sinir_kontrol.jpg` | Okunan sınırın paftayla karşılaştırması | bu projede üretildi |

Görüntüler uydu değil, uçaktan çekilmiş hava fotoğrafıdır: 10 cm'lik ayrıntı uydu görüntülerinden belirgin biçimde iyidir.

## Kullanım koşulları

- **Pix4D fotoğrafları:** "Courtesy of Pix4D / pix4d.com". Kişisel ve mesleki eğitim için sunuluyor; bu kümeyi yeniden dağıtma koşulu doğrulanmadı. [Veri sayfası](https://support.pix4d.com/hc/en-us/articles/360000235126) · [zip, 3,06 GB](https://data.pix4d.com/misc/example_datasets/example_quarry_2.0.zip)
- **swisstopo:** © swisstopo. Kaynak gösterilerek ticari kullanım dahil serbest. [Koşullar](https://www.swisstopo.admin.ch/en/terms-and-conditions)
- **Plan ve yönetmelik:** Vaud Kantonu'nun herkese açık kaydı; yeniden yayımlama koşulu doğrulanmadı. [Plan](https://www.rdppf.vd.ch/ws/utilities/GetDocuments.ashx?rep=AMENAGEMENT&nom=5482_65055_P01.pdf) · [Yönetmelik](https://www.rdppf.vd.ch/ws/utilities/GetDocuments.ashx?rep=AMENAGEMENT&nom=5482_65055_R02.pdf)

`drone/ikiz.html` de Pix4D fotoğraflarından yapılmış görüntü içerdiği için aynı nedenle depoda yok.
