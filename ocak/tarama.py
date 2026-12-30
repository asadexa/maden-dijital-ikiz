"""Ocağın güncel taramasını (OBJ yüzeyi) tasarımla karşılaştırır.

İki yüzey aynı koordinat sisteminde olmalı; burada hizalama yapılmaz.
"""
import numpy as np
import open3d as o3d
import shapely as sh


def oku(yol, kaynak):
    n, u = [], []
    with open(yol) as f:
        for s in f:
            if s.startswith("v "):
                n.append([float(k) for k in s.split()[1:4]])
            elif s.startswith("f "):
                k = [int(p.split("/")[0]) - 1 for p in s.split()[1:]]
                u += [[k[0], k[i], k[i + 1]] for i in range(1, len(k) - 1)]
    return np.array(n) - kaynak, np.array(u)


def yukseklik(nokta, ucgen, xy):
    """Verilen plan noktalarında yüzeyin en üst kotu; yüzey yoksa NaN."""
    s = o3d.t.geometry.RaycastingScene()
    s.add_triangles(o3d.core.Tensor(nokta.astype(np.float32)), o3d.core.Tensor(ucgen.astype(np.uint32)))
    tepe = 1000.0 + nokta[:, 2].max()
    isin = np.column_stack([xy, np.full(len(xy), tepe), np.tile([0, 0, -1.0], (len(xy), 1))]).astype(np.float32)
    t = s.cast_rays(o3d.core.Tensor(isin))["t_hit"].numpy()
    return np.where(np.isfinite(t), tepe - t, np.nan)


def izgara(poligon, adim):
    """Poligonun içindeki hücre merkezleri."""
    x0, y0, x1, y1 = poligon.bounds
    g = np.stack(np.meshgrid(np.arange(x0 + adim / 2, x1, adim), np.arange(y0 + adim / 2, y1, adim)), -1).reshape(-1, 2)
    return g[sh.contains_xy(poligon, g)]


def karsilastir(ocak, nokta, ucgen, adim=0.5):
    """Ocak sınırı içinde kalan ve fazladan kazılmış hacim; yalnız taramanın gördüğü alanda."""
    g = izgara(ocak.sinir, adim)
    fark = yukseklik(nokta, ucgen, g) - yukseklik(ocak.nokta, ocak.ucgen, g)
    var = np.isfinite(fark)
    f = fark[var]
    return {"kapsama": float(var.mean()), "kalan": float(f[f > 0].sum() * adim ** 2),
            "fazla": float(-f[f < 0].sum() * adim ** 2), "fazla_alan": float((f < 0).sum() * adim ** 2)}
