"""Cevabı bilinen sahte ocaklarda plan karşılaştırması: python drone/test_karsilastir.py"""
import contextlib, io, unittest
import numpy as np
import resmi
from karsilastir import plana_gore, zemine_yakin

KAZI = [[-200, -100], [200, -100], [200, 100], [-200, 100]]
S = {"kazi": KAZI, "sanayi": [[300, 300], [310, 300], [310, 310]], "taban_kotu": 455.0}
SUTUN, SATIR = np.meshgrid(np.arange(4000), np.arange(2000))
X, Y = resmi.SOL + (SUTUN + .5) * .5, resmi.UST - (SATIR + .5) * .5


def olc(dogu=200, taban=460.0, ek=None):
    """500 m'lik düzlükte, doğu duvarı verilen yerde, duvarları 60 derece ocak."""
    ic = np.minimum.reduce([X + 200, dogu - X, Y + 100, 100 - Y])
    z = np.maximum(500 - np.clip(ic, 0, None) * np.tan(np.radians(60)), taban).astype(np.float32)
    if ek is not None:
        z = ek(z)
    with contextlib.redirect_stdout(io.StringIO()):
        r, dis, alt = plana_gore("deneme", z, np.ones(z.shape, bool), S)
    serit = r["sınır dışı kazı yüzü m2 (şerit içinde)"]; uzak = r["sınır dışı kazı yüzü m2 (şeridin de dışında)"]
    return serit, uzak, r["455 m altı alan m2"], r["455 m üstünde kalan hacim milyon m3"], r["en uzak taşma m"]


class Deneme(unittest.TestCase):
    def test_plana_uygun(self):
        self.assertEqual(olc()[:3], (0, 0, 0))

    def test_serit_icinde_tasma(self):
        s, u, _, _, m = olc(dogu=208)
        self.assertGreater(s, 800); self.assertEqual(u, 0); self.assertAlmostEqual(m, 8, delta=1.5)

    def test_seridi_asan_tasma(self):
        s, u, _, _, m = olc(dogu=220)
        self.assertGreater(u, 1000); self.assertAlmostEqual(m, 20, delta=1.5)

    def test_taban_fazla_kazilmis(self):
        def cukur(z):
            z[(abs(X) < 20) & (abs(Y) < 10)] = 453; return z
        self.assertAlmostEqual(olc(ek=cukur)[2], 800, delta=20)

    def test_kalan_hacim(self):
        beklenen = sum((max(500 - min(200 - abs(x), 100 - abs(y)) * np.tan(np.radians(60)), 460) - 455)
                       for x in np.arange(-199.5, 200) for y in np.arange(-99.5, 100)) / 1e6
        self.assertAlmostEqual(olc()[3], beklenen, delta=beklenen * .01)

    def test_ayri_duvar_sayilmaz(self):
        def bina(z):
            z[(X > 215) & (X < 235) & (abs(Y) < 20)] += 12; return z
        self.assertEqual(olc(ek=bina)[:2], (0, 0))

    def test_bitki_ayiklanir_dik_yuz_kalir(self):
        ref = (500 - np.clip(X, 0, 12) * np.tan(np.radians(60))).astype(np.float32)
        kaymis = (500 - np.clip(X - .5, 0, 12) * np.tan(np.radians(60))).astype(np.float32)
        agac = ref.copy(); agac[(abs(X + 50) < 3) & (abs(Y) < 3)] += 6
        self.assertTrue(zemine_yakin(kaymis, ref).all())
        self.assertGreater((abs(kaymis - ref) > .8).sum(), 1000)      # düşey fark süzgeci bunları silerdi
        self.assertEqual((~zemine_yakin(agac, ref)).sum(), 144)


if __name__ == "__main__":
    unittest.main()
