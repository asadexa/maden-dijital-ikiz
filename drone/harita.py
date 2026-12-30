"""Rapor görselleri: plan karşılaştırması ve kazı değişimi, 2020 hava fotoğrafı (© swisstopo) üstünde. docs/mormont/*.jpg"""
import json
import cv2, numpy as np
import resmi
from ortak import KOK
from karsilastir import maske, PAY, G
from orto import PEN

if __name__ == "__main__":
    s = json.loads((KOK / "plan/sinir.json").read_text())
    n = np.load(KOK / "sonuc.npz")
    z, d19, d21 = n["z"], resmi.yukseklik(2019), resmi.yukseklik(2021)
    x0, x1, y0, y1 = PEN
    c0, r0 = resmi.piksel((x0, y1), G).round().astype(int)
    h, w = int((y1 - y0) / G), int((x1 - x0) / G)
    kes = lambda a: a[r0:r0 + h, c0:c0 + w]
    foto = cv2.resize(resmi.hava(2020)[r0 * 5:(r0 + h) * 5, c0 * 5:(c0 + w) * 5], (w, h), interpolation=cv2.INTER_AREA)
    kazi, sanayi = maske(s["kazi"], z.shape), maske(s["sanayi"], z.shape)
    uzak = cv2.distanceTransform((~(kazi | sanayi)).astype(np.uint8), cv2.DIST_L2, 5) * G
    cizgi = lambda im, p, renk, k: cv2.polylines(im, [((np.array(p) - (x0, y1)) * (1, -1) / G).round().astype(np.int32)], True, renk, k, cv2.LINE_AA)

    a = foto.copy()
    for m, renk in ((n["dis"] & (uzak <= 10 + PAY), (0, 200, 255)), (n["dis"] & (uzak > 10 + PAY), (0, 0, 255)), (n["alt"], (255, 80, 0))):
        a[kes(m)] = renk
    cizgi(a, s["sanayi"], (200, 200, 200), 1); cizgi(a, s["kazi"], (255, 255, 0), 2)
    cv2.imwrite("docs/mormont/plan_karsilastirma.jpg", a, [cv2.IMWRITE_JPEG_QUALITY, 88])

    parca = []
    for eski, yeni in ((d19, z), (z, d21)):
        b = cv2.cvtColor(cv2.cvtColor(foto, cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR)
        q = np.where(kazi & np.isfinite(z) & (abs(d19 - d21) > .3), eski - yeni, 0)     # ağaçlar elensin
        for m, renk in ((q > .3, (0, 0, 230)), (q < -.3, (230, 120, 0))):
            g = np.clip(abs(kes(q)) / 5, .25, 1)[..., None] * kes(m)[..., None]
            b = (b * (1 - g) + np.array(renk) * g).astype(np.uint8)
        parca.append(cizgi(b.copy(), s["kazi"], (0, 220, 220), 1))
    cv2.imwrite("docs/mormont/kazi_degisimi.jpg", np.vstack(parca), [cv2.IMWRITE_JPEG_QUALITY, 85])
