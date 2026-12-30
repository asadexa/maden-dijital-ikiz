"""Drone yüzeyini resmî arazi modeliyle sınar, sonra kazı izni planıyla karşılaştırır.

Plan üç şey söylüyor: kazı sınırı, sınırın dışında 10 m güvenlik şeridi, tabanın inebileceği en düşük kot (455 m).
"""
import json, sys
import cv2, numpy as np
import resmi
from ortak import KOK, proje

G = .5
PAY = 2.0           # paftanın oturtma ve çizgi okuma belirsizliği, m


def maske(p, boy):
    """Merkezi çokgenin içinde kalan hücreler. (fillPoly kenar hücrelerini de katıp alanı büyütüyordu.)"""
    q = resmi.piksel(p, G) - .5
    m = np.zeros(boy, bool)
    (c0, r0), (c1, r1) = np.maximum(np.floor(q.min(0)).astype(int), 0), np.ceil(q.max(0)).astype(int) + 1
    x = np.arange(c0, min(c1, boy[1]))
    for r in range(r0, min(r1, boy[0])):
        (xa, ya), (xb, yb) = q.T, np.roll(q, -1, 0).T
        k = (ya > r) != (yb > r)
        kes = np.sort(xa[k] + (r - ya[k]) * (xb[k] - xa[k]) / (yb[k] - ya[k]))
        m[r, c0:c0 + len(x)] = np.searchsorted(kes, x) % 2 == 1
    return m


def egim(z):
    f = cv2.GaussianBlur(z, (0, 0), 1)
    gx, gy = cv2.Sobel(f, cv2.CV_32F, 1, 0, ksize=3) / 8 / G, cv2.Sobel(f, cv2.CV_32F, 0, 1, ksize=3) / 8 / G
    return np.degrees(np.arctan(np.hypot(gx, gy)))


def buyuk(m, alan):
    """alan (m2) altındaki parçaları atar."""
    n, e, st, _ = cv2.connectedComponentsWithStats(m.astype(np.uint8))
    return np.isin(e, [i for i in range(1, n) if st[i, 4] * G * G >= alan])


def zemine_yakin(z, ref, pay=1.0):
    """Yüzeyin resmî zemine yatayda ve düşeyde pay kadar yakın yerleri; kalanı bitki örtüsüdür.
    Yalnız düşey farka bakmak dik yüzleri siler: 60 derecede 0,6 m yatay kayma 1 m kot farkı eder."""
    k = np.ones((2 * round(pay / G) + 1,) * 2, np.uint8)
    return (z > cv2.erode(ref, k) - pay) & (z < cv2.dilate(ref, k) + pay)


def noktada(z, nokta):
    """Ölçülmüş yer noktalarında yüzeyin düşey hatası (2,5 m'lik pencerenin ortancası)."""
    f = []
    for X in nokta.values():
        c, r = (resmi.piksel(X[:2], G) - .5).round().astype(int)
        f.append(np.nanmedian(z[r - 2:r + 3, c - 2:c + 3]) - X[2])
    return np.array(f)


def plana_gore(ad, z, gecerli, s):
    """Tek bir yüzeyin plana göre durumu."""
    kazi, sanayi = maske(s["kazi"], z.shape), maske(s["sanayi"], z.shape)
    uzak = cv2.distanceTransform((~(kazi | sanayi)).astype(np.uint8), cv2.DIST_L2, 5) * G
    cevre = cv2.distanceTransform((~kazi).astype(np.uint8), cv2.DIST_L2, 5) * G < 40
    dik = buyuk(cv2.morphologyEx(((egim(np.nan_to_num(z, nan=500)) > 45) & gecerli).astype(np.uint8),
                                 cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)) > 0, 25)
    # Yalnız ocağın kendi yüzleriyle birleşen dik yüzler: servis yolu yarması, bina duvarı, doğal yamaç sayılmaz
    _, e = cv2.connectedComponents(cv2.dilate((dik & cevre).astype(np.uint8), np.ones((5, 5), np.uint8)))
    icte = np.bincount(e[kazi & dik], minlength=e.max() + 1) * G * G
    icte[0] = 0
    dis = dik & cevre & (uzak > PAY) & (icte[e] > 200)
    tb = s["taban_kotu"]
    ic = kazi & gecerli
    alt = buyuk(ic & (z < tb - .3), 25)
    r = {"görülen kazı alanı %": 100 * ic.sum() / kazi.sum(),
         "sınır dışı kazı yüzü m2 (şerit içinde)": float((dis & (uzak <= 10 + PAY)).sum() * G * G),
         "sınır dışı kazı yüzü m2 (şeridin de dışında)": float((dis & (uzak > 10 + PAY)).sum() * G * G),
         "en uzak taşma m": float(np.percentile(uzak[dis], 99)) if dis.any() else 0.,
         "en düşük kot m": float(np.percentile(z[ic], .1)),
         "455 m altı alan m2": float(alt.sum() * G * G),
         "455 m üstünde kalan hacim milyon m3": float(np.clip(z[ic] - tb, 0, None).sum() * G * G / 1e6)}
    print("\n" + ad)
    for k, v in r.items():
        print(f"  {k}: {v:.2f}")
    return r, dis, alt


if __name__ == "__main__":
    s = json.loads((KOK / "plan/sinir.json").read_text())
    d19, d21 = resmi.yukseklik(2019), resmi.yukseklik(2021)
    son = {}
    for ad, z in (("Resmî 2019", d19), ("Resmî 2021", d21)):
        son[ad] = plana_gore(ad, z, np.ones(z.shape, bool), s)[0]
    if (KOK / "yuzey.npz").exists():
        z = np.load(KOK / "yuzey.npz")["dsm"]
        kazi = maske(s["kazi"], z.shape)
        dolu = np.isfinite(z)
        # Sınav: iki resmî ölçüm arasında değişmemiş, düzgün eğimli ocak yüzeyleri
        sabit = kazi & dolu & (abs(d19 - d21) < .1) & (egim(d19) < 20)
        f = (z - d21)[sabit]
        print("Resmî yüzeye fark, değişmemiş düz alan (%.1f ha): ortanca %+.3f m, yarı sapma %.3f m, %%95 %.2f m"
              % (sabit.sum() * G * G / 1e4, np.median(f), np.median(abs(f - np.median(f))) * 1.4826, np.percentile(abs(f), 95)))
        # Yoğun yüzeydeki sabit düşey kaymayı değişmemiş zemine bağla. Yer noktaları burada kullanılmaz: sınav olarak kalır
        nokta, kayma = proje()[1], float(np.median(f))
        ham, z = noktada(z, nokta), z - kayma
        bagli = noktada(z, nokta)
        rms = lambda e: float(np.sqrt((e ** 2).mean()))
        print("Yer noktalarında yüzeyin düşey hatası: ham ort %+.3f RMS %.3f m; bağlanınca ort %+.3f RMS %.3f m"
              % (ham.mean(), rms(ham), bagli.mean(), rms(bagli)))
        # Bitki örtüsü drone yüzeyinde duvar gibi görünür; ocak dışında zeminden kopuk hücreler sayılmaz
        zemin = dolu & (kazi | zemine_yakin(z, d19) | zemine_yakin(z, d21))
        son["Drone 21.02.2019"], dis, alt = plana_gore("Drone 21.02.2019", z, zemin, s)
        olcum = json.loads((KOK / "sinav.json").read_text()) | {"kayma": kayma, "yuzey_ham": rms(ham), "yuzey": rms(bagli),
                                                               "sacilma": float(np.median(abs(f - kayma)) * 1.4826)}
        for ad, eski, yeni in (("Resmî 2019 -> drone", d19, z), ("Drone -> resmî 2021", z, d21), ("Resmî 2019 -> resmî 2021", d19, d21)):
            for alan, m in (("bütün ocak", kazi & dolu), ("resmî ölçümlerde değişen yerler", kazi & dolu & (abs(d19 - d21) > .3))):
                # Drone ağaç tepesini, resmî model zemini görür: bütün ocakta ağaçlar sahte dolgu/kazı üretir
                q = np.where(m, eski - yeni, 0)
                q[abs(q) < .3] = 0
                kaz, dol = q[q > 0].sum() * G * G, -q[q < 0].sum() * G * G
                print(f"{ad}, {alan}: kazılan {kaz / 1e3:.0f} bin m3, dolan {dol / 1e3:.0f} bin m3")
            if ad.startswith("Drone"):
                olcum |= {"kazilan": float(kaz), "dolan": float(dol)}
        son["ölçüm"] = olcum
        np.savez_compressed(KOK / "sonuc.npz", dis=dis, alt=alt, z=z)
    (KOK / "sonuc.json").write_text(json.dumps(son, ensure_ascii=False, indent=1), encoding="utf8")
