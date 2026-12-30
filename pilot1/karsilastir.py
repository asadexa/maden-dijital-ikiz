"""Nokta bulutunu plandaki kolon ve duvarlarla karşılaştırır.

Her öğe için plandaki yerin çevresinde, noktaların öğe yüzeyine en iyi oturduğu kayma aranır.
Yeterli kanıt yoksa öğe "yok" değil "görülmedi" sayılır.
"""
import numpy as np

ARALIK, ADIM, BANT = 0.80, 0.02, 0.04       # arama yarıçapı, ızgara, yüzey bandı (m)


def _agirlik(nokta):
    return nokta[:, 2] if nokta.shape[1] > 2 else np.ones(len(nokta))


def kolon_ara(nokta, kolon, en_az, pay=0.05, halka=0.20):
    """(kayma, ağırlık, belirginlik) veya görülmediyse None.

    Puan: kolon izinin içindeki (+pay) ağırlık eksi çevresindeki halkanın yarısı. Yalnız iki yüzü görülen
    kolonda da, gürültüyle dolmuş kolonda da çalışır. nokta: Nx2 veya ağırlıklı Nx3.
    """
    m, yari = (kolon.min(0) + kolon.max(0)) / 2, np.ptp(kolon, 0) / 2
    R = ARALIK + yari.max() + pay + halka + 2 * ADIM
    s = (np.abs(nokta[:, :2] - m) < R).all(1)
    q, w = nokta[s, :2] - m, _agirlik(nokta)[s]
    n = int(np.ceil(R / ADIM))
    kenar = (np.arange(-n, n + 2) - .5) * ADIM                # hücre merkezleri ADIM'in katlarında
    H = np.histogram2d(q[:, 0], q[:, 1], [kenar, kenar], weights=w)[0]
    S = np.pad(H.cumsum(0).cumsum(1), ((1, 0), (1, 0)))
    g = np.arange(-round(ARALIK / ADIM), round(ARALIK / ADIM) + 1)

    def kutu(e):
        x, y = np.round((yari + e) / ADIM).astype(int)
        i, j = np.meshgrid(g + n, g + n, indexing="ij")
        return S[i + x + 1, j + y + 1] - S[i - x, j + y + 1] - S[i + x + 1, j - y] + S[i - x, j - y]

    ic = kutu(pay)
    puan = ic - .5 * (kutu(pay + halka) - ic)
    en = puan.max()
    if en <= 0:
        return None
    d = np.stack(np.meshgrid(g, g, indexing="ij"), -1) * ADIM
    tepe = np.unravel_index(puan.argmax(), puan.shape)
    yakin = np.linalg.norm(d - d[tepe], axis=2) < .15
    kayma = d[yakin & (puan >= .97 * en)].mean(0)             # düz tepenin ortası
    if ic[tepe] < en_az:
        return None
    ikinci = puan[np.linalg.norm(d - kayma, axis=2) > .30].max()
    return kayma, float(ic[tepe]), float(en / max(ikinci, .05 * en))


def duvar_ara(nokta, a, b, en_az):
    """Duvar parçasına dik kayma (m) veya None."""
    u = (b - a) / np.linalg.norm(b - a)
    v = np.array([-u[1], u[0]])
    s, k = (nokta[:, :2] - a) @ u, (nokta[:, :2] - a) @ v
    i = (s > 0) & (s < np.linalg.norm(b - a)) & (np.abs(k) < ARALIK)
    k, w = k[i], _agirlik(nokta)[i]
    if w.sum() < en_az:
        return None
    g = np.arange(-ARALIK, ARALIK + 1e-9, ADIM)
    say = np.array([w[np.abs(k - x) < BANT].sum() for x in g])
    i = say.argmax()
    return (float(g[i]), int(say[i])) if say[i] >= en_az else None
