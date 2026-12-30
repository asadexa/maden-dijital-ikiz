"""GitHub'a konacak küçük referans takımını seçer: docs/mormont/referans/"""
import shutil
from pathlib import Path
import cv2, numpy as np
import resmi
from ortak import KOK, FOTO, proje
from orto import PEN

C = Path("docs/mormont/referans")


def jpg(ad, im, en=None, k=85):
    if en and im.shape[1] > en:
        im = cv2.resize(im, (en, round(im.shape[0] * en / im.shape[1])), interpolation=cv2.INTER_AREA)
    cv2.imwrite(str(C / ad), im, [cv2.IMWRITE_JPEG_QUALITY, k])


if __name__ == "__main__":
    C.mkdir(parents=True, exist_ok=True)
    for a in ("plan/pac308_plan.pdf", "plan/pac308_yonetmelik.pdf", "plan/sinir.json", "drone/yer_noktalari.csv"):
        shutil.copy(KOK / a, C / Path(a).name)
    jpg("plan_sinir_kontrol.jpg", cv2.imread(str(KOK / "plan/kontrol.jpg")))
    x0, x1, y0, y1 = PEN
    a, b = resmi.piksel([(x0, y1), (x1, y0)], .1).astype(int)
    for y in (2020, 2023):
        jpg(f"hava_{y}.jpg", resmi.hava(y)[a[1]:b[1], a[0]:b[0]], 3600)
    a, b = resmi.piksel([(x0, y1), (x1, y0)], .5).astype(int)
    np.savez_compressed(C / "yukseklik_1m.npz", x0=x0, y1=y1, aralik=1.0,
                        **{f"y{y}": np.round(resmi.yukseklik(y)[a[1]:b[1]:2, a[0]:b[0]:2], 2).astype(np.float32) for y in (2019, 2021)})
    # Ocağın dört ayrı yerine en yakın bakan drone fotoğrafları
    kam, _, _ = proje()
    ad = list(kam); K = np.array([kam[i][:2] for i in ad])
    for k, h in enumerate(((-250, 130), (-60, 60), (130, 0), (400, -120)), 1):
        f = ad[int(np.linalg.norm(K - h, axis=1).argmin())]
        jpg(f"drone_{k}_{Path(f).stem}.jpg", cv2.imread(str(FOTO / f)), 2736, 82)
    print("%.1f MB" % (sum(f.stat().st_size for f in C.iterdir()) / 1e6))
