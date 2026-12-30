"""Mormont verisini kaynağından indirir (yaklaşık 3,4 GB). Var olan dosyalar atlanır."""
import urllib.request, zipfile, re
from ortak import KOK, FOTO

G = "https://data.geo.admin.ch"
VD = "https://www.rdppf.vd.ch/ws/utilities/GetDocuments.ashx?rep=AMENAGEMENT&nom=5482_65055_"
DOSYA = {"drone/quarry.zip": "https://data.pix4d.com/misc/example_datasets/example_quarry_2.0.zip",
         "plan/pac308_plan.pdf": VD + "P01.pdf", "plan/pac308_yonetmelik.pdf": VD + "R02.pdf"}
for t in ("2530-1167", "2531-1167"):
    for y in (2019, 2021):
        n = f"swissalti3d_{y}_{t}"
        DOSYA[f"yukseklik/{n}.tif"] = f"{G}/ch.swisstopo.swissalti3d/{n}/{n}_0.5_2056_5728.tif"
    for y in (2020, 2023):
        n = f"swissimage-dop10_{y}_{t}"
        DOSYA[f"hava/{n}.tif"] = f"{G}/ch.swisstopo.swissimage-dop10/{n}/{n}_0.1_2056.tif"

if __name__ == "__main__":
    for ad, url in DOSYA.items():
        y = KOK / ad
        if not y.exists():
            y.parent.mkdir(parents=True, exist_ok=True)
            print("iniyor:", ad, flush=True)
            urllib.request.urlretrieve(url, y.with_suffix(".parca"))
            y.with_suffix(".parca").rename(y)
    # Pafta, 13680x7056 piksellik tek bir taranmış görüntü: PDF'ten olduğu gibi çıkarılır
    if not (KOK / "plan/plan.png").exists():
        import pypdfium2
        s = pypdfium2.PdfDocument(KOK / "plan/pac308_plan.pdf")[0]
        next(o for o in s.get_objects() if o.type == 3).get_bitmap().to_pil().convert("RGB").save(KOK / "plan/plan.png")
    FOTO.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(KOK / "drone/quarry.zip") as z:
        for i in z.namelist():
            h = FOTO / i.rsplit("/", 1)[-1]
            if re.search(r"/images/images/[\w-]+\.JPG$", i) and not h.exists():
                h.write_bytes(z.read(i))
            if i.endswith("example_quarry_2_images.p4d"):       # yer noktalarının fotoğraflardaki yerleri bunda
                (KOK / "drone/proje.p4d").write_bytes(z.read(i))
            if i.endswith("EPSG21781.csv"):
                (KOK / "drone/yer_noktalari.csv").write_bytes(z.read(i))
