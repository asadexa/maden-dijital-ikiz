"""python yeralti/test_galeri.py  (beklenen değerler elle hesaplandı)"""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent))
import galeri as G

A = np.array


def yakin(a, b, pay, ne):
    assert abs(a - b) <= pay, f"{ne}: {a} beklenen {b} ± {pay}"


def test_kesit_ve_ag():
    # 100 m düz galeri + ortasından çıkan 40 m dik kol; kol ana galerinin çizgisine değiyor
    ag = G.kur([("ANA_5x5", A([[0, 0, 10.], [100, 0, 10]])), ("KOL_4x4", A([[50, 0, 10.], [50, 40, 10]]))], kaynak=(0, 0, 0))
    assert len(ag.dugum) == 4 and len(ag.kenar) == 3, (len(ag.dugum), len(ag.kenar))
    r = 2.1                                                           # 5*0.42
    yakin(ag.galeriler[0].alan, 25 - 2 * r * r * (1 - np.pi / 4), 1e-9, "kesit alanı")
    assert ag.galeriler[0].tur == "galeri" and not ag.cikis


def test_birlesik_hacim():
    # kesişen iki galeride ortak hacim iki kez sayılmaz: toplam - (kolun ana galeri içindeki 2,5 m'si)
    ag = G.kur([("ANA_5x5", A([[0, 0, 10.], [100, 0, 10]])), ("KOL_4x4", A([[50, 0, 10.], [50, 40, 10]]))], kaynak=(0, 0, 0))
    a, k = (g.alan for g in ag.galeriler)
    *_, h = G.yuzey(ag, .2, puruz=False)
    yakin(h, a * 100 + k * 37.5, .01 * a * 100, "hacim")


def test_yuzey_kapali_ve_olcu():
    ag = G.kur([("G_5x4", A([[0, 0, 0.], [30, 0, 3]]))], kaynak=(0, 0, 0))
    n, u, _ = G.yuzey(ag, .25, puruz=False)
    k = np.sort(np.vstack([u[:, [0, 1]], u[:, [1, 2]], u[:, [2, 0]]]), 1)
    assert (np.unique(k, axis=0, return_counts=True)[1] == 2).all(), "yüzey kapalı değil"
    orta = n[np.abs(n[:, 0] - 15) < .3]
    yakin(np.ptp(orta[:, 1]), 5, .05, "genişlik")
    yakin(np.ptp(orta[:, 2]), 4, .12, "yükseklik")
    yakin(orta[:, 2].min(), 1.5, .08, "taban kotu")


def test_puruzlu_kavsakta_catlak_yok():
    ag = G.kur([("R_5x5", A([[0, 0, 10.], [60, 0, 2]])), ("K_5x5", A([[30, 0, 6.], [30, 40, 6]])), ("H_D3", A([[30, 40, 6.], [30, 40, 40]]))], kaynak=(0, 0, 0))
    _, u, _ = G.yuzey(ag, .4)
    k = np.sort(np.vstack([u[:, [0, 1]], u[:, [1, 2]], u[:, [2, 0]]]), 1)
    acik = (np.unique(k, axis=0, return_counts=True)[1] == 1).sum()
    assert acik == 0, f"{acik} açık kenar"


def test_ust_uste_odalar():
    # iki kazılmış oda birleşir: ara düzlemde yüzey kalmaz, hacim iki prizmanın toplamıdır
    k = A([[0, 0, 0.], [20, 0, 0], [20, 12, 0], [0, 12, 0]])
    ag = G.kur([("G_5x5", A([[-30, 6, 0.], [0, 6, 0]])), ("R_5x5", A([[-30, 6, 0.], [-60, 6, 6]]))], [("O_KAZILDI", k, 25), ("O_KAZILDI", k + [0, 0, 25], 25)], (0, 0, 0))
    n, _, h = G.yuzey(ag, .4, puruz=False)
    ic = (n[:, 0] > 2) & (n[:, 0] < 18) & (n[:, 1] > 2) & (n[:, 1] < 10) & (n[:, 2] > 5) & (n[:, 2] < 45)
    assert not ic.any(), f"{ic.sum()} nokta odanın içinde"
    yakin(h, 20 * 12 * 50 + sum(g.olcu["hacim"] for g in ag.galeriler), .02 * h, "hacim")


def test_ornek_plan():
    c, o, _ = G.oku(Path(__file__).parent / "ornek_yeralti.dxf")
    ag = G.kur(c, o, (476807, 6772336, 0))
    assert not ag.uyari, ag.uyari
    r = [g for g in ag.galeriler if g.tur == "rampa"]
    assert len(r) == 4 and all(13 < g.olcu["egim_yuzde"] < 14.5 for g in r), [g.olcu for g in r]
    assert len(ag.cikis) == 3 and sorted(round(ag.dugum[d][2]) for d in ag.cikis) == [270, 320, 320]
    # her düğümde giren hava = çıkan hava (giriş ve fan dışında)
    net = np.zeros(len(ag.dugum))
    for (a, b, *_), q in zip(ag.kenar, ag.debi):
        net[a] -= q; net[b] += q
    dis = [d for d in ag.cikis if abs(net[d]) > 1]
    assert np.abs(np.delete(net, dis)).max() < .01 and len(dis) == 2
    yakin(abs(net[dis[0]]), 90, .01, "toplam hava")
    assert np.isfinite(ag.kacis).all()


def test_paralel_hava():
    # aynı iki uç arasında boyları 1:4 olan iki yol: R oranı 4, debi oranı 2 (dP=RQ²) -> 60/30
    ag = G.kur([("R_5x5", A([[0, 0, 100.], [0, 100, 80]])), ("K_5x5", A([[0, 100, 80.], [100, 100, 80]])),
                ("U_5x5", A([[0, 100, 80.], [0, 250, 80], [100, 250, 80], [100, 100, 80]])), ("H_D4", A([[100, 100, 80.], [100, 100, 130]]))], kaynak=(0, 0, 0))
    q = {ag.galeriler[g].katman[0]: abs(d) for (_, _, g, _), d in zip(ag.kenar, ag.debi)}
    yakin(q["K"], 60, .05, "kısa yol"); yakin(q["U"], 30, .05, "uzun yol")


def test_tek_cikis():
    ag = G.kur([("R_5x5", A([[0, 0, 100.], [0, 100, 90]])), ("G_5x5", A([[0, 100, 90.], [50, 100, 90]]))], kaynak=(0, 0, 0))
    assert ag.tek_cikis.all()
    yakin(ag.kacis.max(), np.hypot(100, 10) + 50, .01, "kaçış mesafesi")
    ag = G.kur([("R_5x5", A([[0, 0, 100.], [0, 100, 90]])), ("G_5x5", A([[0, 100, 90.], [50, 100, 90]])), ("K_D2", A([[50, 100, 90.], [50, 100, 130]]))], kaynak=(0, 0, 0))
    assert not ag.tek_cikis.any()


def test_kotsuz():
    try:
        G.kur([("A", A([[0, 0, 0.], [10, 0, 0]]))])
    except G.CizimHatasi:
        return
    assert False


if __name__ == "__main__":
    for ad, f in list(globals().items()):
        if ad.startswith("test_"):
            f(); print("geçti", ad)
