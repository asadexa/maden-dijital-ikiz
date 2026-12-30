"""Saha görünümünün çevre arazisi için uydu görüntüsü indirir: python ocak/uydu.py

Kaynak: Esri World Imagery (yerel kullanım; yayımlanırsa Esri'nin kullanım koşullarına bakılmalı).
Örnek çizimin koordinatları UTM 50G'de Batı Avustralya'da gerçek bir açık ocağa düşüyor; görüntü,
o ocağın yanındaki el değmemiş çalılıktan alınır ve ocağın çevresine serilir.
"""
import io, math, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np
from PIL import Image

HEDEF = Path(__file__).parents[1] / "data/ocak/uydu"
DILIM = 50


def enlem_boylam(dogu, kuzey):
    """UTM güney yarımküre (GRS80) → derece."""
    a, f, k = 6378137, 1 / 298.257222101, .9996
    e2 = f * (2 - f)
    ep, x, m = e2 / (1 - e2), dogu - 5e5, (kuzey - 1e7) / k
    mu = m / (a * (1 - e2 / 4 - 3 * e2 ** 2 / 64 - 5 * e2 ** 3 / 256))
    e1 = (1 - math.sqrt(1 - e2)) / (1 + math.sqrt(1 - e2))
    p = mu + (3 * e1 / 2 - 27 * e1 ** 3 / 32) * math.sin(2 * mu) + (21 * e1 ** 2 / 16 - 55 * e1 ** 4 / 32) * math.sin(4 * mu)
    c, t = ep * math.cos(p) ** 2, math.tan(p) ** 2
    n, r = a / math.sqrt(1 - e2 * math.sin(p) ** 2), a * (1 - e2) / (1 - e2 * math.sin(p) ** 2) ** 1.5
    d = x / (n * k)
    enlem = p - n * math.tan(p) / r * (d * d / 2 - (5 + 3 * t + 10 * c - 4 * c * c - 9 * ep) * d ** 4 / 24)
    return math.degrees(enlem), math.degrees((d - (1 + 2 * t + c) * d ** 3 / 6) / math.cos(p)) + DILIM * 6 - 183


def karo(z, x, y):
    u = f"https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}"
    r = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "research-script"}), timeout=30).read()
    return Image.open(io.BytesIO(r)).convert("RGB")


def al(dogu, kuzey, en, boy, piksel=.5, z=18):
    """Kuzeyi yukarıda, UTM ızgarasına oturmuş görüntü (piksel: metre)."""
    n = 2 ** z * 256
    def yer(e, k):
        la, lo = enlem_boylam(e, k)
        return (lo + 180) / 360 * n, (1 - math.asinh(math.tan(math.radians(la))) / math.pi) / 2 * n
    k = [yer(dogu + sx * en / 2, kuzey + sy * boy / 2) for sx, sy in ((-1, 1), (1, 1), (1, -1), (-1, -1))]
    k = np.array(k)
    x0, y0 = (k.min(0) // 256).astype(int)
    x1, y1 = (k.max(0) // 256).astype(int)
    is_ = [(x, y) for x in range(x0, x1 + 1) for y in range(y0, y1 + 1)]
    tuval = Image.new("RGB", ((x1 - x0 + 1) * 256, (y1 - y0 + 1) * 256))
    with ThreadPoolExecutor(12) as p:
        for (x, y), g in zip(is_, p.map(lambda q: karo(z, *q), is_)):
            tuval.paste(g, ((x - x0) * 256, (y - y0) * 256))
    k = k - [x0 * 256, y0 * 256]
    return tuval.transform((round(en / piksel), round(boy / piksel)), Image.Transform.QUAD,
                           [*k[0], *k[3], *k[2], *k[1]], Image.Resampling.BICUBIC)


if __name__ == "__main__":
    HEDEF.mkdir(parents=True, exist_ok=True)
    al(475250, 6773250, 1500, 1220).save(HEDEF / "cevre.jpg", quality=93)
    al(477100, 6772450, 1500, 1220).save(HEDEF / "ocak.jpg", quality=93)
    print("tamam")
