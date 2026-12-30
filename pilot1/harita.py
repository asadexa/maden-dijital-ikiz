"""Plan-video karşılaştırma haritasını çizer: python pilot1/harita.py bulut.ply cikti.png"""
import sys
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import plan, sonuc
from yollar import VERI

RENK = {"uygun": "#1a9850", "sapma": "#d73027", "belirsiz": "#f0a30a"}
x = sonuc.yukle(sys.argv[1])
P = plan.map_koordinatinda()
yol = np.loadtxt(VERI + "/gt.txt")[::10, 1:3]
uz = lambda c: np.linalg.norm(yol - c, axis=1).min()
f, a = plt.subplots(figsize=(15, 11.5))
a.scatter(x[:, 0], x[:, 1], s=.25 * x[:, 2] / 4, c="#555", lw=0)
for w in P["duvar"]:
    a.plot(*w.T, c="#9ecae1", lw=1)
for k in P["kolon"]:
    if uz(k.mean(0)) < sonuc.YAKIN:
        h, g = sonuc.kolon_karar(x, k, 40)
        a.plot(*k.T, c=RENK[h], lw=2.5)
        if h == "sapma":
            m = (k.min(0) + k.max(0)) / 2
            a.annotate(f"{np.linalg.norm(g[0])*100:.0f} cm", m, (6, 6), textcoords="offset points", c=RENK[h], weight="bold")
for w in sonuc.gorunen_duvarlar(P["duvar"], yol):
    h, g = sonuc.duvar_karar(x, w, 40)
    a.plot(*w.T, c=RENK[h], lw=3.5, solid_capstyle="butt")
    if h == "sapma":
        a.annotate(f"{abs(g[0])*100:.0f} cm", w.mean(0), (8, 0), textcoords="offset points", c=RENK[h], weight="bold")
a.plot(*yol.T, c="#6a3d9a", lw=1.2, ls="--")
a.legend(handles=[Line2D([], [], c=RENK["uygun"], lw=3, label="Planla uyumlu (15 cm içinde)"),
                  Line2D([], [], c=RENK["sapma"], lw=3, label="Sapma: kontrol edilmeli"),
                  Line2D([], [], c=RENK["belirsiz"], lw=3, label="Emin değil / görülmedi"),
                  Line2D([], [], c="#9ecae1", lw=2, label="Plandaki diğer duvarlar"),
                  Line2D([], [], c="#6a3d9a", ls="--", label="Kamera yolu"),
                  Line2D([], [], c="#555", marker=".", ls="", label="Videodan çıkan dikey yüzeyler")], loc="upper left", fontsize=11)
a.set(xlim=(37, 95), ylim=(11, 60), aspect="equal", xlabel="metre", ylabel="metre", title="Video ile DXF planının karşılaştırması (yeraltı otoparkı, Hilti UG1)")
f.tight_layout(); f.savefig(sys.argv[2], dpi=100)
