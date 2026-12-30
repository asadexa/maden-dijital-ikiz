"""Tünel sonuç haritası: ölçülen / tahmin edilen / görülmeyen duvarlar ve plandan sapmalar."""
import sys
import numpy as np, ezdxf
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

t, r = np.load("data/tunel/tamam.npz"), np.load("data/tunel/sonuc.npz")
Y = r["yol"]; a = -np.arctan2(*(Y[-1] - Y[0])[::-1]); c, s = np.cos(a), np.sin(a)
D = lambda p: (np.asarray(p) - Y[0]) @ np.array([[c, s], [-s, c]])
f, ax = plt.subplots(2, 1, figsize=(20, 11.5))
for x in ax:
    for e in ezdxf.readfile("data/tunel/galeri_plani.dxf").modelspace():
        p = np.array([q[:2] for q in e.get_points()]); p = D(np.vstack([p, p[:1]]))
        x.plot(*p.T, c="#9ecae1" if e.dxf.layer == "GALERI_DUVAR" else "#ddd", lw=1.5, zorder=1)
    x.plot(*D(Y).T, c="#6a3d9a", lw=1, ls="--"); x.plot(*D(r["ist"]).T, "^", c="#6a3d9a", ms=9)
    x.set(xlim=(-1, D(Y)[:, 0].max() + 2), ylim=(-6, 6), aspect="equal", ylabel="metre")
ax[0].scatter(*D(t["W"]).T, s=.6, c="#888", lw=0)
RENK = {0: "#1a9850", 1: "#f0a30a"}
for k, ad in enumerate(("sol", "sag")):
    p, e = D(t[ad]), t["et"][:, k]
    for j in range(len(p) - 1):
        q = max(e[j], e[j + 1])
        if q < 2 and np.linalg.norm(p[j + 1] - p[j]) < .6:
            ax[0].plot(*p[j:j + 2].T, c=RENK[q], lw=3)
ax[0].set_title("Karanlık maden tüneli: videodan çıkan duvarlar (MIN3D, Walim)")
ax[0].legend(handles=[Line2D([], [], c=RENK[0], lw=3, label="Ölçüldü"), Line2D([], [], c=RENK[1], lw=3, label="Tahmin edildi (2 m'ye kadar boşluk, hata ~10 cm)"),
                      Line2D([], [], c="#9ecae1", lw=2, label="Plan (DXF)"), Line2D([], [], c="#6a3d9a", ls="--", marker="^", label="Kamera yolu ve kontrol noktaları")], loc="lower left", ncol=4)
for p, q, h in zip(D(r["a"]), D(r["b"]), r["kayma"]):
    x = "#bbb" if np.isnan(h) else ("#1a9850" if abs(h) <= .15 else "#d73027")
    ax[1].plot([p[0], q[0]], [p[1], q[1]], c=x, lw=4, zorder=3)
    if not np.isnan(h) and abs(h) > .15:
        ax[1].annotate(f"{abs(h)*100:.0f}", (p + q) / 2, (0, 8), textcoords="offset points", c=x, weight="bold", ha="center")
ax[1].set_title("Planla karşılaştırma (sayılar cm)"); ax[1].set_xlabel("metre")
ax[1].legend(handles=[Line2D([], [], c="#1a9850", lw=3, label="Planla uyumlu (15 cm içinde)"), Line2D([], [], c="#d73027", lw=3, label="Sapma uyarısı"),
                      Line2D([], [], c="#bbb", lw=3, label="Görülmedi")], loc="lower left", ncol=3)
f.tight_layout(); f.savefig(sys.argv[1], dpi=85)
