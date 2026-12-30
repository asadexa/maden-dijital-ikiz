"""Tünel ölçümleri: yol hatası, kontrol noktalarının etkisi, planla karşılaştırma, kasıtlı hata ve boşluk tamamlama."""
import json, sys
from pathlib import Path
import numpy as np, ezdxf
sys.path.insert(0, "pilot1")
import karsilastir as K                               # otoparkta dondurulan karşılaştırma kodu, değiştirilmeden
import plan_uret, yol

ESIK, PARCA = .15, 1.5                                 # otoparkla aynı sapma eşiği; duvar parçası boyu (m)


def rijit(x, y, olcekli=False):
    mx, my = x.mean(0), y.mean(0)
    U, D, V = np.linalg.svd((y - my).T @ (x - mx))
    F = np.diag([1, 1, np.sign(np.linalg.det(U @ V))]); R = U @ F @ V
    s = (D * np.diag(F)).sum() / ((x - mx) ** 2).sum() if olcekli else 1.
    return s, R, my - s * R @ mx


def dagit(C, G, s, ist, olcekli=False):
    """İstasyonlara oturt, kalan hatayı yola doğrusal dağıt -> (yeni konumlar, noktaları taşıyan f(X, kare))."""
    a, R, b = rijit(C[ist], G[ist], olcekli)
    kal = G[ist] - (a * C[ist] @ R.T + b)
    kor = np.stack([np.interp(s, s[ist], kal[:, k]) for k in range(3)], 1)
    return a * C @ R.T + b + kor, lambda X, i: a * X @ R.T + b + kor[i]


def rmse(e):
    return 100 * np.sqrt((e ** 2).sum(1).mean()), 100 * np.linalg.norm(e, axis=1).max()


def yol_hatasi():
    g = np.load("data/tunel/gercek.npz"); G, s, d, k = g["G"], g["s"], g["d"], g["K"]
    # taramanın gerçekten kapsadığı kesintisiz bölüm: 2 m'lik pencerede noktaların %90'ı yüzeye 20 cm'den yakın (referans ancak orada güvenilir)
    iyi = [np.mean(d[(s[k] >= m - 1) & (s[k] < m + 1)] < .2) > .9 for m in np.arange(1, s[-1])]
    en = max((list(v) for v in np.split(np.arange(len(iyi)), np.nonzero(~np.array(iyi))[0]) if len(v) > 1), key=len)
    m = (s >= en[1] + .5) & (s <= en[-1] + 1)
    i = np.nonzero(m)[0]
    print(f"taramanın kapsadığı bölüm: {s[i[0]]:.0f}-{s[i[-1]]:.0f} m ({s[i[-1]]-s[i[0]]:.0f} m, {len(i)} kare)")
    y1, y0 = yol.yukle(), yol.yukle(duzelt=False)
    son = {}
    for ad, C, ol in (("stereo ölçekli", y1["C"], False), ("tek kamera, ölçek düzeltmesiz", y0["C"], True)):
        a, R, b = rijit(C[i], G[i], ol)
        r = rmse(a * C[i] @ R.T + b - G[i]); print(f"{ad}: en iyi oturtma, kontrol noktasız: RMSE {r[0]:.1f} cm, en büyük {r[1]:.1f} cm")
        for ara in (40, 20, 10):
            n = max(3, int(np.ceil((s[i[-1]] - s[i[0]]) / ara)) + 1)
            ist = np.unique([i[np.abs(s[i] - q).argmin()] for q in np.linspace(s[i[0]], s[i[-1]], n)])
            Y, _ = dagit(C, G, s, ist, ol)
            q = np.setdiff1d(i, ist); r = rmse(Y[q] - G[q])
            print(f"   {len(ist)} kontrol noktası (~{(s[i[-1]]-s[i[0]])/(n-1):.0f} m arayla): RMSE {r[0]:.1f} cm, en büyük {r[1]:.1f} cm")
            son[ad, ara] = ist
    return y1, G, s, i, son["stereo ölçekli", 40]


def duvar_kesiti(X):
    """Tabandan 1,0-1,3 m yukarıdaki dikey yüzey noktaları (planın çizildiği yükseklik)."""
    o = X[:, :2].min(0) - 1
    boy = tuple(np.ceil((X[:, :2].max(0) + 1 - o) / plan_uret.H).astype(int))
    z = plan_uret.taban(X, o, boy); ij = ((X[:, :2] - o) / plan_uret.H).astype(int)
    h = X[:, 2] - z[ij[:, 0], ij[:, 1]]
    return X[(h > .95) & (h < 1.35)]


def plan_parcalari(yolG):
    """Plandaki galeri duvarlarını ~1,5 m'lik düz parçalara böler; kamera yolundan 4 m içindekiler."""
    P = []
    for e in ezdxf.readfile("data/tunel/galeri_plani.dxf").modelspace():
        if e.dxf.layer != "GALERI_DUVAR":
            continue
        p = np.array([q[:2] for q in e.get_points()]); p = np.vstack([p, p[:1]])
        u = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
        q = np.stack([np.interp(np.arange(0, u[-1], PARCA), u, p[:, k]) for k in (0, 1)], 1)
        ince = np.stack([np.interp(np.arange(0, u[-1], .05), u, p[:, k]) for k in (0, 1)], 1)
        n = int(PARCA / .05)
        for j, (a, b) in enumerate(zip(q[:-1], q[1:])):
            if np.linalg.norm(yolG - (a + b) / 2, axis=1).min() < 3.5 and np.linalg.norm(b - a) > .8 * PARCA:
                P.append((a, b, ince[j * n:(j + 1) * n + 1]))
    return P


def kayma(x, egri, en_az=12):
    """Kıvrımlı duvar parçasının video noktalarına dik kayması: noktaların planın gerçek eğrisine işaretli uzaklığı."""
    t = np.gradient(egri, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]
    a, b = egri[0], egri[-1]; u = (b - a) / np.linalg.norm(b - a); v = np.array([-u[1], u[0]])
    m = (np.abs(x - (a + b) / 2) < 2).all(1); q = x[m]
    s = (q - a) @ u; k = (q - a) @ v
    e = np.interp(s, (egri - a) @ u, (egri - a) @ v)
    r = (k - e)[(s > 0) & (s < np.linalg.norm(b - a)) & (np.abs(k - e) < K.ARALIK)]
    if len(r) < en_az:
        return None
    g = np.arange(-K.ARALIK, K.ARALIK + 1e-9, K.ADIM)
    say = np.array([(np.abs(r - c) < K.BANT).sum() for c in g])
    return float(g[say.argmax()]) if say.max() >= en_az / 2 else None


def main():
    y, G, s, i, ist = yol_hatasi()
    # Modeli yalnız kontrol istasyonlarıyla yerleştir (esnek oturtma kullanılmaz)
    from esnek import noktalar
    P, k = noktalar(y)
    _, tasi = dagit(y["C"], G, s, ist)
    m = (k >= i[0]) & (k <= i[-1])
    X = duvar_kesiti(tasi(P[m], k[m]))
    X = np.unique(np.round(X[:, :2] / .02).astype(int), axis=0) * .02
    par = plan_parcalari(G[i][::5, :2])
    kk = [kayma(X, e) for _, _, e in par]
    gor = [(p, q) for p, q in zip(par, kk) if q is not None]
    a = np.abs([q for _, q in gor]) * 100
    print(f"\nPLAN KARŞILAŞTIRMASI ({len(ist)} kontrol noktası): {len(par)} duvar parçası, görülen {len(gor)} (%{100*len(gor)/len(par):.0f})")
    print(f"fark medyan {np.median(a):.0f} cm, %90 {np.percentile(a, 90):.0f} cm; planla uyumlu (<=15 cm) %{100*(a <= 15).mean():.0f} -> yanlış alarm %{100*(a > 15).mean():.0f}")
    for d in (.10, .20, .30, .50):
        r = []
        for (p0, p1, e), _ in gor:
            u = (p1 - p0) / np.linalg.norm(p1 - p0); v = np.array([-u[1], u[0]])
            r += [kayma(X, e + yon * d * v) for yon in (1, -1)]
        print(f"  {d*100:.0f} cm kaydırıldı: yakalanan %{100*np.mean([q is not None and abs(q) > ESIK for q in r]):.0f}, 'uygun' denen %{100*np.mean([q is not None and abs(q) <= ESIK for q in r]):.0f}, emin değil %{100*np.mean([q is None for q in r]):.0f}")
    np.savez("data/tunel/sonuc.npz", X=X, kayma=np.array([np.nan if q is None else q for q in kk]), a=np.array([p[0] for p in par]), b=np.array([p[1] for p in par]), yol=G[i][:, :2], ist=G[ist][:, :2])


if __name__ == "__main__":
    main()
