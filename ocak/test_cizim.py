"""Çizimden 3B üretimin sınaması: python ocak/test_cizim.py (önce ocak/indir.py)"""
import numpy as np
import shapely as sh
import cizim as C, tarama
from indir import HEDEF


def kare(yari, kot, m=100.0):
    return np.array([[m - yari, m - yari, kot], [m + yari, m - yari, kot], [m + yari, m + yari, kot],
                     [m - yari, m + yari, kot], [m - yari, m - yari, kot]], float)


def kesik_piramit(a, b, h):      # a, b: alt ve üst kare kenarı
    return h * (a * a + a * b + b * b) / 3


BASIT = [kare(20, 0), kare(25, 10), kare(31, 10), kare(36, 20)]     # iki basamaklı kare ocak


def test_elle_hesaplanan_hacim():
    o = C.kur(BASIT)
    alt, ust = kesik_piramit(40, 50, 10), kesik_piramit(62, 72, 10)
    assert abs(C.hacim(o, 10) - alt) < 1e-3
    assert abs(C.hacim(o, 20) - (alt + ust)) < 1e-3
    assert C.hacim(o, 0) == 0 and abs(C.hacim(o, 5) - kesik_piramit(40, 45, 5)) < 1e-3
    assert sorted(g.ad for g in o.ogeler) == ["Basamak 10", "Taban 0", "Şev 0–10", "Şev 10–20"]
    b = {g.ad: g.olcu for g in o.ogeler}
    assert abs(b["Basamak 10"]["genislik"] - 6) < 1e-3
    assert abs(b["Şev 0–10"]["aci"] - np.degrees(np.arctan2(10, 5))) < 1e-3


def test_kaydirma_ve_sira_sonucu_degistirmez():
    v = C.hacim(C.kur(BASIT), 20)
    assert abs(C.hacim(C.kur([c + [477000, 4500000, 0] for c in BASIT[::-1]]), 20) - v) < .05


def test_kotsuz_ve_bozuk_cizim_durur():
    for c in ([k * [1, 1, 0] for k in BASIT], [np.array([[0, 0, 0], [5, 5, 1.0]])]):
        try:
            C.kur(c)
        except C.CizimHatasi:
            continue
        raise AssertionError("hata bekleniyordu")


def test_celisen_kot_bildirilir():
    o = C.kur(BASIT + [np.array([[60, 100, 3], [140, 100, 3.0]])])
    assert any("kotu farklı" in u for u in o.uyari), o.uyari


def test_egik_ocak_agzi_bildirilir():
    egik = kare(36, 20)
    egik[1:3, 2] = 26
    assert any("tek kotta değil" in u for u in C.kur(BASIT[:3] + [egik]).uyari)
    assert not C.kur(BASIT).uyari


def ornek(ad="playpit2023"):
    return C.kur(C.oku(HEDEF / f"{ad}.dxf")[0])


def test_ornek_ocak_yuzeyi_kusursuz():
    o = ornek()
    assert not o.uyari
    # her iç kenarı tam iki üçgen, dış kenarı bir üçgen kullanır; delik ve üst üste binme yok
    k = np.sort(np.vstack([o.ucgen[:, [0, 1]], o.ucgen[:, [1, 2]], o.ucgen[:, [2, 0]]]), axis=1)
    kenar, adet = np.unique(k, axis=0, return_counts=True)
    assert adet.max() == 2
    dis = kenar[adet == 1]
    assert abs(np.linalg.norm(np.diff(o.nokta[dis][:, :, :2], axis=1), axis=2).sum() - o.sinir.length) < .01
    assert np.ptp(o.nokta[dis.ravel(), 2]) < .01           # sınır tek kotta: düz arazi varsayımı tutarlı
    assert abs(C.egim(o.nokta, o.ucgen)[0].sum() - o.sinir.area) < .01


def test_yuzey_cizgilerin_ustunde():
    """Çizimdeki her çizgi boyunca yüzeyin kotu çizginin kotuna eşit olmalı."""
    o = ornek()
    p = np.vstack([sh.get_coordinates(sh.segmentize(sh.LineString(c), 1.0), include_z=True) for c in o.cizgiler])
    p = p[sh.contains_xy(o.sinir.buffer(-.01), p[:, :2])]
    f = np.abs(tarama.yukseklik(o.nokta, o.ucgen, p[:, :2]) - p[:, 2])
    assert len(p) > 5000 and np.nanmax(f) < .05, (len(p), np.nanmax(f))


def test_hacim_bagimsiz_yontemle_tutar():
    """Tam çözüm, 0,5 m ızgara ve ortalama alan yöntemi birbirini tutmalı."""
    o = ornek()
    g = tarama.izgara(o.sinir, .5)
    z = tarama.yukseklik(o.nokta, o.ucgen, g)
    for h in (275, 290, 303.7, 320):
        assert abs(np.clip(h - z, 0, None).sum() * .25 / C.hacim(o, h) - 1) < .002, h
    a = [(z < h).mean() * o.sinir.area for h in np.arange(270.5, 320)]
    assert abs(sum(a) / C.hacim(o, 320) - 1) < .002


def test_renksiz_katmansiz_cizim_ayni_ocagi_verir():
    a, b = ornek(), ornek("testpit")
    assert abs(C.hacim(a, 320) - C.hacim(b, 320)) < 1
    assert sorted((g.ad, round(g.alan)) for g in a.ogeler) == sorted((g.ad, round(g.alan)) for g in b.ogeler)


def test_tarama_farki_bilinen_kaymayi_bulur():
    """Tasarımın kendisi 2 m yükseltilip tarama diye verilirse kalan hacim 2 m x alan olmalı."""
    o = ornek()
    s = tarama.karsilastir(o, o.nokta + [0, 0, 2], o.ucgen, 1.0)
    assert abs(s["kalan"] / (2 * o.sinir.area) - 1) < .002 and s["fazla"] == 0 and s["kapsama"] > .999
    s = tarama.karsilastir(o, o.nokta - [0, 0, 1], o.ucgen, 1.0)
    assert abs(s["fazla"] / o.sinir.area - 1) < .002 and s["kalan"] == 0


if __name__ == "__main__":
    for ad, t in list(globals().items()):
        if ad.startswith("test_"):
            t()
            print("geçti", ad)
