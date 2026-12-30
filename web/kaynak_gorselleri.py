""""Kaynaklar ve varsayımlar" sayfasının görsellerini gerçek girdi dosyalarından üretir -> docs/kaynak/"""
import sys
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image, ImageDraw
KOK = Path(__file__).parents[1]
sys.path[:0] = [str(KOK / "ocak"), str(KOK / "yeralti")]
import cizim, galeri, saha, tarama  # noqa: E402

V, C = KOK / "data/ocak", KOK / "docs/kaynak"
C.mkdir(parents=True, exist_ok=True)


def sekil(ad, ciz):
    f = plt.figure(figsize=(12, 7.5), facecolor="#f5f7f6")
    a = f.add_axes([.02, .02, .96, .96]); a.set_aspect("equal"); a.axis("off")
    ciz(a)
    f.savefig(C / ad, dpi=100); plt.close(f)


o = cizim.kur(cizim.oku(V / "kaynak/playpit2023.dxf")[0])


def ocak(a):
    for c in o.cizgiler:
        a.plot(*c[:, :2].T, c="#1d2726", lw=1.1)
    for s, k in enumerate(sorted({round(float(c[0, 2])) for c in o.cizgiler if np.ptp(c[:, 2]) < .05})):
        n = max((c for c in o.cizgiler if np.ptp(c[:, 2]) < .05 and round(float(c[0, 2])) == k), key=len)
        t = np.pi * (1.0 + .5 * s / 5)
        i = np.argmax(n[:, 0] * np.cos(t) + n[:, 1] * np.sin(t))
        a.text(*n[i, :2], str(k), fontsize=13, weight="bold", color="#a63a16", bbox=dict(fc="#f5f7f6", ec="none", pad=1.5), ha="center", va="center")


def yer(a):
    c, oda, _ = galeri.oku(KOK / "yeralti/ornek_yeralti.dxf")
    for c_ in o.cizgiler:
        a.plot(*c_[:, :2].T, c="#b9c2bf", lw=.7)
    for ad, p, _ in oda:
        q = p[:, :2] - o.kaynak[:2]
        a.fill(*q.T, fc="#e8a07e" if "KAZILDI" in ad else "#f3dca8", ec="#9a6410", lw=.6)
    R = {"RAMPA": "#2f6690", "HAVA": "#7458a6", "KACIS": "#2c8a57", "CEVHER": "#b5502b"}
    for ad, p in c:
        q = p[:, :2] - o.kaynak[:2]
        r = R.get(ad.split("_")[0], "#6b5a35")
        a.plot(*q.T, c=r, lw=2, marker="o" if np.ptp(q) < 1 else None, ms=12)
    a.set(xlim=(60, 350), ylim=(20, 201))


def scan(a):
    n, u = tarama.oku(V / "kaynak/PlaypitSurf.obj", o.kaynak)
    k = np.cross(n[u[:, 1]] - n[u[:, 0]], n[u[:, 2]] - n[u[:, 0]])
    k /= np.linalg.norm(k, axis=1, keepdims=True) + 1e-9
    k *= np.sign(k[:, 2:]) + (k[:, 2:] == 0)
    a.tripcolor(n[:, 0], n[:, 1], u, facecolors=np.clip(k @ np.array([-.55, .45, .7]), 0, 1), cmap="copper", vmin=-.1, vmax=1.05, edgecolors="none", rasterized=True)


sekil("ocak-cizimi.png", ocak)
sekil("ocak-taramasi.jpg", scan)
sekil("yeralti-plani.png", yer)

# uydu: renklerin ölçüldüğü noktalar saha.palet() ile aynı
g = Image.open(V / "uydu/ocak.jpg").convert("RGB")
c, P = ImageDraw.Draw(g), saha.palet()
for i, (ad, (x, y)) in enumerate({"kizil": (508, 983), "yol": (1065, 520), "kum": (1850, 720), "taban": (1620, 2080), "kahve": (1230, 700), "koyu": (1950, 330)}.items()):
    c.ellipse([x - 40, y - 40, x + 40, y + 40], outline="white", width=9)
    c.rectangle([60 + i * 210, 2200, 250 + i * 210, 2380], fill=tuple(int(q * 255) for q in P[ad]), outline="white", width=8)
g.resize((1200, 976), Image.Resampling.LANCZOS).save(C / "uydu-ocak.jpg", quality=86)
Image.open(V / "uydu/cevre.jpg").convert("RGB").resize((1200, 976), Image.Resampling.LANCZOS).save(C / "uydu-cevre.jpg", quality=84)

k = Image.new("RGB", (1200, 750))
for i, ad in enumerate(["rock_face_03", "quarry_wall_02", "rocks_ground_08", "gravelly_sand", "rusty_metal_04", "concrete_wall_006", "metal_plate_02"]):
    k.paste(Image.open(V / f"doku/{ad}_renk.jpg").convert("RGB").resize((300, 375)), (i % 4 * 300, i // 4 * 375))
k.paste(Image.open(V / "doku/gok.jpg").convert("RGB").resize((750, 375)).crop((225, 0, 525, 375)), (900, 375))
k.save(C / "dokular.jpg", quality=84)
Image.open(V / "doku/basamak_yuzu_renk.jpg").resize((1200, 1200)).crop((0, 200, 1200, 950)).save(C / "basamak-yuzu.jpg", quality=86)

m = [("ocak", a) for a in ("kamyon", "eks_ust", "dozer", "delici", "tesis", "agac_a")] + [("yeralti", a) for a in ("y_kamyon", "y_yukleyici", "y_jumbo")]
if all((KOK / f"data/{d}/model/{a}.png").exists() for d, a in m):
    k = Image.new("RGB", (1200, 750))
    for i, (d, a) in enumerate(m):
        r = Image.open(KOK / f"data/{d}/model/{a}.png").convert("RGB")
        k.paste(r.resize((400, 250)), (i % 3 * 400, i // 3 * 250))
    k.save(C / "modeller.jpg", quality=86)
print(*sorted(p.name for p in C.iterdir()))
