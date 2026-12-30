"""Boşluk tamamlama ve güvenilirliği. Galeri, yol boyunca sol/sağ duvar uzaklığı olarak ifade edilir.

Etiketler: olculdu (videodan) / tahmin (iki yanı ölçülmüş kısa boşluk, içi enterpolasyon) / gorulmedi (kanıt yok).
Tahminin hatası, ölçülmüş yerler bilerek silinip lazer taramayla karşılaştırılarak bulunur.
"""
import json, sys
import numpy as np
sys.path.insert(0, "pilot1")
import degerlendir as D, plan_uret, yol
from esnek import noktalar

ADIM, EN_UZUN = .10, 2.0                        # m: örnekleme; 2 m'ye kadar tahmin hatası ölçüm hatasını aşmadı


def profil(W, Y, t, uzak=3.0):
    """Yol noktaları Y (N,2), birim teğet t -> (N,2) sol/sağ duvar uzaklığı; duvar yoksa NaN."""
    v = np.c_[-t[:, 1], t[:, 0]]; w = np.full((len(Y), 2), np.nan)
    for i in range(len(Y)):
        d = W - Y[i]
        d = d[np.abs(d @ t[i]) < .08]
        y = d @ v[i]
        for k, s in ((0, 1), (1, -1)):
            q = y[(y * s > .3) & (y * s < uzak)] * s
            if len(q) >= 4:
                q = np.sort(q); w[i, k] = np.median(q[q < q[len(q) // 10] + .25])
    return w


def bosluklar(m):
    """Ölçülmüş iki uç arasındaki NaN aralıkları [(baş, son)]."""
    b = np.isnan(m).astype(int); d = np.diff(np.r_[0, b, 0])
    return [(a, z) for a, z in zip(np.nonzero(d == 1)[0], np.nonzero(d == -1)[0]) if a > 0 and z < len(m)]


def doldur(w, en_uzun=EN_UZUN):
    """(dolu profil, etiket 0 ölçüldü / 1 tahmin / 2 görülmedi). Uçları çok farklı boşluk (yan giriş) doldurulmaz."""
    son, et = w.copy(), np.where(np.isnan(w), 2, 0)
    for k in range(w.shape[1]):
        for a, z in bosluklar(w[:, k]):
            u0, u1 = np.nanmedian(w[max(0, a - 5):a, k]), np.nanmedian(w[z:z + 5, k])
            if (z - a) * ADIM <= en_uzun and abs(u1 - u0) < .5:
                son[a:z, k] = np.interp(np.arange(a, z), [a - 1, z], [u0, u1]); et[a:z, k] = 1
    return son, et


def main():
    y, G, s, i, ist = D.yol_hatasi()
    P, k = noktalar(y); _, tasi = D.dagit(y["C"], G, s, ist)
    m = (k >= i[0]) & (k <= i[-1]); C, _ = D.dagit(y["C"], G, s, ist)
    W = D.duvar_kesiti(tasi(P[m], k[m]))[:, :2]
    T = plan_uret.yukle(); R = D.duvar_kesiti(T[T[:, 1] > 3])[:, :2]
    q = np.arange(s[i[0]], s[i[-1]], ADIM)
    ara = lambda A: np.stack([np.interp(q, s, np.convolve(np.pad(A[:, c], 12, "edge"), np.ones(25) / 25, "valid")) for c in (0, 1)], 1)
    Yc, Yg = ara(C), ara(G)
    tg = lambda A: (lambda t: t / np.linalg.norm(t, axis=1)[:, None])(np.gradient(A, axis=0))
    w, r = profil(W, Yc, tg(Yc)), profil(R, Yg, tg(Yg))
    e = np.abs(w - r)[~np.isnan(w) & ~np.isnan(r)] * 100
    print(f"\nölçülen duvar uzaklığı, taramaya göre: medyan fark {np.median(e):.0f} cm, %90 {np.percentile(e, 90):.0f} cm")
    gen = np.abs(w.sum(1) - r.sum(1)); gen = gen[~np.isnan(gen)] * 100
    print(f"galeri genişliği: medyan fark {np.median(gen):.0f} cm, %90 {np.percentile(gen, 90):.0f} cm (ortalama genişlik {np.nanmean(r.sum(1)):.1f} m)")
    print("\nTAHMİN SINAVI (ölçülmüş yerler silinip dolduruldu, taramayla karşılaştırıldı)")
    kal = {}
    for boy in (.5, 1., 2., 4.):
        n, h, red = int(boy / ADIM), [], 0
        for c in (0, 1):
            for a in range(6, len(q) - n - 6, max(2, n // 3)):
                if np.isnan(w[a - 5:a + n + 5, c]).mean() > .1 or np.isnan(r[a:a + n, c]).any():
                    continue
                x = w.copy(); x[a:a + n, c] = np.nan
                d, et = doldur(x, boy + .3)
                if (et[a:a + n, c] != 1).any():
                    red += 1; continue
                h.append(np.abs(d[a:a + n, c] - r[a:a + n, c]))
        if h:
            h = np.concatenate(h) * 100; kal[boy] = (float(np.median(h)), float(np.percentile(h, 90)))
            print(f"  {boy:.1f} m boşluk: {len(h)//n} deneme, medyan hata {kal[boy][0]:.0f} cm, %90 {kal[boy][1]:.0f} cm; tahmin reddedildi {red}")
    d, et = doldur(w)
    print("\nduvarın %{:.0f}'i ölçüldü, %{:.0f}'i tahmin edildi, %{:.0f}'i görülmedi (yan girişler dahil)".format(*[100 * (et == c).mean() for c in (0, 1, 2)]))
    v = tg(Yc); v = np.c_[-v[:, 1], v[:, 0]]
    np.savez("data/tunel/tamam.npz", sol=Yc + v * d[:, :1], sag=Yc - v * d[:, 1:], et=et, Y=Yc, W=np.unique((W / .02).round(), axis=0) * .02, R=R)
    json.dump(kal, open("data/tunel/tahmin_hatasi.json", "w"))


if __name__ == "__main__":
    main()
