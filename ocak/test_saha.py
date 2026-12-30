"""Saha süslemesinin tasarımı bozmadığını sınar: python ocak/test_saha.py (önce ocak/saha.py)"""
import base64, zlib
import numpy as np
import cizim, saha, saha_paket, tarama

N = np.load(saha.CIKTI / "saha.npz")
FARK = N["ic"] - N["tasarim"]


def test_duzlukler_tasarima_yakin():
    f = np.abs(FARK[N["icinde"] & ~N["sev"]])
    print("   ortanca %.2f m, %%95 %.2f m" % (np.median(f), np.percentile(f, 95)))
    assert np.median(f) < .2 and np.percentile(f, 95) < 1.5


def test_hacim_belirgin_degismez():
    d = np.where(N["icinde"], FARK, 0).sum() * saha.IC_ADIM ** 2
    o = cizim.kur(cizim.oku(saha.KOK / "kaynak/playpit2023.dxf")[0])
    print("   görünen yüzeyin hacim farkı %%%.2f" % (100 * d / cizim.hacim(o, 320)))
    assert abs(d) < .02 * cizim.hacim(o, 320)


def test_kamyon_yolu_tasarimdaki_rampalarda():
    o = cizim.kur(cizim.oku(saha.KOK / "kaynak/playpit2023.dxf")[0])
    y = saha.YOL[:11]
    assert np.abs(tarama.yukseklik(o.nokta, o.ucgen, y[:, :2]) - y[:, 2]).max() < .35


def test_yukselti_paketi_geri_acilir():
    z = N["ic"]
    p = saha_paket.yukselti(z)
    d = np.frombuffer(zlib.decompress(base64.b64decode(p["b"]), -15), "<u2").reshape(p["ny"], p["nx"])
    assert np.abs(np.cumsum(d, axis=1, dtype="u2") / 100 + 250 - z).max() < .006


if __name__ == "__main__":
    for ad, t in list(globals().items()):
        if ad.startswith("test_"):
            t()
            print("geçti", ad)
