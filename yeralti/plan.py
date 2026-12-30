"""Örnek ocağın altına temsilî bir yeraltı projesi çizer: python yeralti/plan.py -> yeralti/ornek_yeralti.dxf

Açık kaynak bir yeraltı çizimi bulunamadığı için bu plan bizim çizimimizdir; hiçbir gerçek madenin projesi değildir.
Yöntem ara katlı uzun delik: ocak tabanındaki ağızdan %14,3 eğimli rampa, 25 m arayla üç kat (245, 220, 195).
Çizgiler galeri TABANININ orta çizgisidir. Kesit katman adındadır: 5.5x5.8 = genişlik x yükseklik, D4 = çap (m).
"""
import math
from pathlib import Path
import ezdxf
import numpy as np

KAYNAK = (476807.0, 6772336.0)          # örnek ocağın yerel sıfırı
HEDEF = Path(__file__).parent / "ornek_yeralti.dxf"
KATLAR = (245, 220, 195)
AGIZ, YARICAP, SARMAL = (92, 130), 25.0, (168.0, 78.0, 28.0)      # rampa ağzı; ilk dönüş; sarmalın merkezi ve yarıçapı
TABAN_Y, CEVHER_Y, BATI, DOGU = 122, 150, 105, 305
KAZILAN = {220: (105, 125, 285), 195: (285,)}                     # kazılmış odaların batı kenarı


def rampa():
    """Yatay iz (x, y) ve her noktanın ağızdan uzaklığı."""
    x0, y0 = AGIZ
    xc, yc, r = SARMAL
    yb = yc - r                                                    # sarmala teğet girilen doğru
    p = [(x0, y0), (x0, y0 - 10)]
    p += [(x0 + YARICAP - YARICAP * math.cos(a), yb + YARICAP - YARICAP * math.sin(a)) for a in (math.pi / 2 * i / 12 for i in range(13))]
    p += [(xc + r * math.cos(a), yc + r * math.sin(a)) for a in (-math.pi / 2 + math.tau * i / 48 for i in range(12 + 48 * 2 + 14))]
    a = -math.pi / 2 + math.tau * (12 + 48 * 2 + 13) / 48              # son 20 m düz: delicinin çalıştığı ayna
    p.append((p[-1][0] - 20 * math.sin(a), p[-1][1] + 20 * math.cos(a)))
    s = [0.0]
    for a, b in zip(p, p[1:]):
        s.append(s[-1] + math.dist(a, b))
    return p, s


def ciz():
    d = ezdxf.new("R2010", units=6)
    m = d.modelspace()

    def hat(katman, *p):
        if katman not in d.layers:
            d.layers.add(katman, color={"RAMPA": 5, "KAT": 4, "TABAN": 3, "CAPRAZ": 2, "CEVHER": 1, "HAVA": 6, "KACIS": 30}.get(katman.split("_")[0], 8))
        m.add_polyline3d([(x + KAYNAK[0], y + KAYNAK[1], z) for x, y, z in p], dxfattribs={"layer": katman})

    p, s = rampa()
    kat_i = [2 + 12 + 1 + 12 + 48 * k for k in range(3)]            # sarmalın doğu noktası: kat girişleri
    egim = (270 - KATLAR[0]) / (s[kat_i[0]] - s[1])
    dugum = [(0, 270), (s[1], 270)] + [(s[i], k) for i, k in zip(kat_i, KATLAR)]
    dugum.append((s[-1], KATLAR[-1] - egim * (s[-1] - s[kat_i[-1]])))
    iz = [(x, y, float(np.interp(u, *zip(*dugum)))) for (x, y), u in zip(p, s)]
    sin = [0] + kat_i + [len(iz) - 1]
    for a, b in zip(sin, sin[1:]):
        hat("RAMPA_5.5x5.8", *iz[a:b + 1])

    xg, yg = SARMAL[0] + SARMAL[2], SARMAL[1]
    for k in KATLAR:
        hat("KAT_GIRISI_5x5", (xg, yg, k), (xg, TABAN_Y, k))
        hat("TABAN_GALERISI_5x5", (100, TABAN_Y, k), (305, TABAN_Y, k), (318, 114, k), (330, 100, k))
        for x in (115, 155, 215, 255, 295):
            hat("CAPRAZ_5x5", (x, TABAN_Y, k), (x, CEVHER_Y, k))
        hat("CEVHER_GALERISI_5x5", (BATI, CEVHER_Y, k), (DOGU, CEVHER_Y, k))
        hat("KACIS_BAGLANTISI_3.5x3.5", (xg, 92, k), (225, 92, k), (225, 72, k))
        hat("CEP_SIGINAK_5x4", (240, TABAN_Y, k), (240, 108, k))
        hat("CEP_YUKLEME_5x5", (xg, 106, k), (180, 106, k))
    hat("CEP_SU_4x4", (140, TABAN_Y, 195), (140, 106, 195))
    hat("HAVA_KUYUSU_D4", (330, 100, 195), (330, 100, 320))
    hat("KACIS_KUYUSU_D1.8", (225, 72, 195), (225, 72, 320))
    for k in KATLAR[1:]:                                            # odalar: kapalı taban çizgisi + yükseklik (thickness)
        for x in range(BATI, DOGU, 20):
            kat = "URETIM_ODASI_" + ("KAZILDI" if x in KAZILAN[k] else "PLAN")
            if kat not in d.layers:
                d.layers.add(kat, color=1 if "KAZ" in kat else 9)
            q = [(x, CEVHER_Y - 6), (x + 20, CEVHER_Y - 6), (x + 20, CEVHER_Y + 6), (x, CEVHER_Y + 6)]
            m.add_lwpolyline([(a + KAYNAK[0], b + KAYNAK[1]) for a, b in q], close=True, dxfattribs={"layer": kat, "elevation": k, "thickness": 25})
    d.saveas(HEDEF)
    return HEDEF


if __name__ == "__main__":
    print("yazıldı:", ciz())
