"""Pilot 1 ölçümleri: gerçek fark, 'görüldü' oranı ve kasıtlı hata testi.

python pilot1/sonuc.py [bulut.ply]   (dosya verilmezse seyrek noktalar kullanılır)
"""
import sys
import numpy as np
from shapely import STRtree, LineString
import karsilastir as K, plan, yorunge
from yollar import VERI

Z = (0.4, 2.0)          # taban ve tavan dışında kalan yükseklik (m)
YAKIN = 8.0             # kamera yoluna en çok bu kadar uzak öğeler değerlendirilir (m)
ESIK = 0.15             # bundan büyük fark 'plandan sapma' sayılır; sonuçlar görülmeden sabitlendi
BELIRGIN = 1.3          # en iyi yerin, uzaktaki ikinci en iyi yere üstünlüğü bundan azsa 'emin değil'


def yukle(ply=None):
    if ply:
        import open3d as o3d
        x = np.asarray(o3d.io.read_point_cloud(ply).points)
    else:
        rec, (s, R, b) = yorunge.rapor()
        x = np.array([p.xyz for p in rec.points3D.values() if p.track.length() >= 4]) * s @ R.T + b
        return x[(x[:, 2] > Z[0]) & (x[:, 2] < Z[1]), :2]
    # 3 cm'lik her plan hücresi, dolu olan 10 cm'lik yükseklik dilimi sayısıyla ağırlanır: dikey yüzeyler öne çıkar
    x = x[(x[:, 2] > Z[0]) & (x[:, 2] < Z[1])]
    h = np.unique(np.c_[np.floor(x[:, :2] / .03), np.floor(x[:, 2] / .10)].astype(int), axis=0)
    c, n = np.unique(h[:, :2], axis=0, return_counts=True)
    ok = n >= 3
    return np.c_[(c[ok] + .5) * .03, n[ok]]


def gorunen_duvarlar(duvar, yol):
    """Yola bakan yüzler: en yakın yol noktasıyla arasında başka duvar çizgisi olmayan, >=1 m parçalar."""
    agac = STRtree([LineString(w) for w in duvar])
    sec = []
    for i, w in enumerate(duvar):
        if np.linalg.norm(w[1] - w[0]) < 1.0:
            continue
        m = w.mean(0)
        u = np.linalg.norm(yol - m, axis=1)
        if u.min() > YAKIN:
            continue
        p = yol[u.argmin()]
        ara = LineString([p, p + (m - p) * (1 - 0.02 / max(u.min(), .02))])
        if all(j == i for j in agac.query(ara, predicate="intersects")):
            sec.append(w)
    return sec


def karar(kayma, belirgin=None):
    if kayma is None or (belirgin is not None and belirgin < BELIRGIN):
        return "belirsiz"
    return "sapma" if np.linalg.norm(kayma) > ESIK else "uygun"


def kolon_karar(x, k, en_az):
    g = K.kolon_ara(x, k, en_az)
    return ("belirsiz", None) if g is None else (karar(g[0], g[2]), g)


def duvar_karar(x, w, en_az):
    g = K.duvar_ara(x, w[0], w[1], en_az)
    return ("belirsiz", None) if g is None else (karar(g[0]), g)


def ozet(ad, kararlar):
    n = len(kararlar)
    s = {k: kararlar.count(k) for k in ("uygun", "sapma", "belirsiz")}
    print(f"{ad}: {n} öğe -> uygun {s['uygun']}, sapma {s['sapma']}, görülmedi/emin değil {s['belirsiz']}")
    return s


def main():
    x = yukle(*sys.argv[1:2])
    en_az = 40 if len(sys.argv) > 1 else 15
    P = plan.map_koordinatinda()
    yol = np.loadtxt(VERI + "/gt.txt")[::10, 1:3]
    uz = lambda c: np.linalg.norm(yol - c, axis=1).min()
    kol = [k for k in P["kolon"] if uz(k.mean(0)) < YAKIN]
    duv = gorunen_duvarlar(P["duvar"], yol)
    print(f"{len(x)} nokta, eşik {ESIK*100:.0f} cm\n\nDEĞİŞTİRİLMEMİŞ PLAN")
    kk = [kolon_karar(x, k, en_az) for k in kol]
    dk = [duvar_karar(x, w, en_az) for w in duv]
    for k, (h, g) in zip(kol, kk):
        m = (k.min(0) + k.max(0)) / 2
        print(f"  kolon ({m[0]:5.1f},{m[1]:5.1f}) yola {uz(m):3.1f} m: {h:8}" + ("" if g is None else
              f" fark {np.linalg.norm(g[0])*100:3.0f} cm ({g[0][0]*100:+.0f},{g[0][1]*100:+.0f}) nokta {g[1]} belirginlik {g[2]:.2f}"))
    for w, (h, g) in zip(duv, dk):
        m = w.mean(0)
        print(f"  duvar ({m[0]:5.1f},{m[1]:5.1f}) boy {np.linalg.norm(w[1]-w[0]):4.1f} m yola {uz(m):3.1f} m: {h:8}"
              + ("" if g is None else f" fark {g[0]*100:+3.0f} cm nokta {g[1]}"))
    ozet("kolon", [h for h, _ in kk])
    ozet("duvar", [h for h, _ in dk])

    print("\nKASITLI HATA TESTİ (plan kopyasında öğeler kaydırılır; payda, görülebilen öğelerdir)")
    for d in (.10, .20, .50):
        a = np.arange(8) * np.pi / 4
        s = [kolon_karar(x, k + d * np.array([np.cos(t), np.sin(t)]), en_az)[0]
             for k, (h, _) in zip(kol, kk) if h != "belirsiz" for t in a]
        r = []
        for w, (h, _) in zip(duv, dk):
            if h != "belirsiz":
                u = (w[1] - w[0]) / np.linalg.norm(w[1] - w[0])
                r += [duvar_karar(x, w + yon * d * np.array([-u[1], u[0]]), en_az)[0] for yon in (1, -1)]
        for ad, l in (("kolon", s), ("duvar", r)):
            if l:
                print(f"  {ad} {d*100:.0f} cm kaydırıldı: yakalanan %{100*l.count('sapma')/len(l):.0f}, "
                      f"'uygun' denen %{100*l.count('uygun')/len(l):.0f}, emin değil %{100*l.count('belirsiz')/len(l):.0f}  ({len(l)} deneme)")

    # Planda olup gerçekte olmayan öğe: yol yakınında, gerçek öğelerden uzak yerlere uydurma kolon
    rng, sahte = np.random.default_rng(0), []
    gk = np.array([k.mean(0) for k in P["kolon"]])
    L = STRtree([LineString(w) for w in P["duvar"]])
    kutu = np.array([[-.2, -.25], [.2, -.25], [.2, .25], [-.2, .25], [-.2, -.25]])
    while len(sahte) < 40:
        c = yol[rng.integers(len(yol))] + rng.uniform(-3, 3, 2)
        if uz(c) > 1 and np.linalg.norm(gk - c, axis=1).min() > 1.5 and L.query_nearest(LineString([c, c + .01]), return_distance=True)[1][0] > 1.2:
            sahte.append(kutu + c)
    s = [kolon_karar(x, k, en_az)[0] for k in sahte]
    print(f"  uydurma {len(s)} kolon: yanlışlıkla 'uygun' denen {s.count('uygun')}, sapma {s.count('sapma')}, görülmedi/emin değil {s.count('belirsiz')}")


if __name__ == "__main__":
    main()
