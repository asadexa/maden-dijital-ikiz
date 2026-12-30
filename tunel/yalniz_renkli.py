"""Yalnız renkli video + kontrol noktaları: kızılötesi stereo hiç kullanılmadan (ne ölçek ne derinlik) plan karşılaştırması."""
import sys
import numpy as np
sys.path.insert(0, "pilot1")
import degerlendir as D, yol


def noktalar(y, uzak=6.0, s=1.0, en_az=3):
    no = {a: i for i, a in enumerate(y["ad"])}; rec = y["rec"]; P, K = [], []
    for p in rec.points3D.values():
        g = [no[rec.images[e.image_id].name] for e in p.track.elements if rec.images[e.image_id].name in no]
        if len(g) >= en_az:
            u = np.linalg.norm(y["C0"][g] - p.xyz, axis=1)
            if u.min() * s < uzak:
                P.append(p.xyz); K.append(g[int(u.argmin())])
    return np.array(P), np.array(K)


y = yol.yukle(duzelt=False); g = np.load("data/tunel/gercek.npz"); G, s, d, k = g["G"], g["s"], g["d"], g["K"]
iyi = [np.mean(d[(s[k] >= m - 1) & (s[k] < m + 1)] < .2) > .9 for m in np.arange(1, s[-1])]
en = max((list(v) for v in np.split(np.arange(len(iyi)), np.nonzero(~np.array(iyi))[0]) if len(v) > 1), key=len)
i = np.nonzero((s >= en[1] + .5) & (s <= en[-1] + 1))[0]
par = D.plan_parcalari(G[i][::5, :2])
for n in (3, 4, 6, 9):
    ist = np.unique([i[np.abs(s[i] - q).argmin()] for q in np.linspace(s[i[0]], s[i[-1]], n)])
    # iki istasyon arası yerel ölçek de istasyonlardan gelir: her aralık kendi benzerlik dönüşümüyle, kenarlarda harmanlanır
    Y, tasi = D.dagit(y["C0"], G, s, ist, True)
    r = D.rmse(Y[np.setdiff1d(i, ist)] - G[np.setdiff1d(i, ist)])
    a, _, _ = D.rijit(y["C0"][ist], G[ist], True)
    P, kk = noktalar(y, s=a); m = (kk >= i[0]) & (kk <= i[-1])
    X = D.duvar_kesiti(tasi(P[m], kk[m]))[:, :2]
    q = [D.kayma(X, e, 6) for _, _, e in par]; v = np.array([np.nan if u is None else u for u in q]); o = ~np.isnan(v)
    f = {}
    for h in (.2, .5):
        z = []
        for (p0, p1, e), var in zip(par, o):
            if var:
                u = (p1 - p0) / np.linalg.norm(p1 - p0); w = np.array([-u[1], u[0]])
                z += [D.kayma(X, e + j * h * w, 6) for j in (1, -1)]
        f[h] = 100 * np.mean([t is not None and abs(t) > D.ESIK for t in z])
    print(f"{n} kontrol noktası (~{(s[i[-1]]-s[i[0]])/(n-1):.0f} m): yol RMSE {r[0]:.0f} cm; {len(X)} duvar noktası; görülen %{100*o.mean():.0f}, medyan fark {100*np.nanmedian(np.abs(v)):.0f} cm, "
          f"uyumlu %{100*np.nanmean(np.abs(v[o]) <= .15):.0f}; yakalama 20 cm %{f[.2]:.0f}, 50 cm %{f[.5]:.0f}", flush=True)
