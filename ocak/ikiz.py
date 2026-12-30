"""Ocak çiziminden tek dosyalık 3B ikiz üretir: python ocak/ikiz.py cizim.dxf [--tarama yuzey.obj] [--ad "Ocak adı"]"""
import argparse, base64, json
from pathlib import Path
import numpy as np
import shapely as sh
import cizim, tarama

BURASI = Path(__file__).parent
ZEMIN_PAYI = 200     # m, ocağın çevresinde çizilen düz arazi


def b64(d, tip):
    return base64.b64encode(np.ascontiguousarray(d, tip).tobytes()).decode()


def ucgenle(poligon):
    """Düz poligonun üçgen köşeleri (n*3, 2), hepsi saat yönünün tersine."""
    return np.vstack([sh.get_coordinates(g)[:3] for g in sh.orient_polygons(sh.get_parts(sh.constrained_delaunay_triangles(poligon)))])


def tarama_verisi(o, yol):
    n, u = tarama.oku(yol, o.kaynak)
    fark = n[:, 2] - tarama.yukseklik(o.nokta, o.ucgen, n[:, :2])
    kok = n.min(0)
    olcek = np.ptp(n, axis=0).max() / 65535
    return {"ozet": tarama.karsilastir(o, n, u), "kok": kok.tolist(), "olcek": olcek,
            "nokta": b64(np.round((n - kok) / olcek), "<u2"), "ucgen": b64(u, "<u4"),
            # dm cinsinden fark; -32768 tasarımın dışı
            "fark": b64(np.where(np.isfinite(fark), np.round(np.nan_to_num(fark) * 10), -32768), "<i2")}


def veri(o, ad, dosya, tarama_yolu=None):
    kotlar = np.arange(np.floor(o.alt_kot), np.ceil(o.ust_kot) + 1)
    kat = sorted({k for g in o.ogeler for k in (g.alt, g.ust)})
    v = {
        "ad": ad, "dosya": dosya, "kaynak": o.kaynak.tolist(), "alt": o.alt_kot, "ust": o.ust_kot, "uyari": o.uyari,
        "alan": o.sinir.area, "sinir": list(o.sinir.bounds),
        "nokta": b64(o.nokta, "<f4"), "ucgen": b64(o.ucgen, "<u4"), "ucgenOge": b64(o.ucgen_oge, "<u2"),
        "cizgi": [np.round(c, 2).tolist() for c in o.cizgiler],
        "oge": [{"ad": g.ad, "tur": g.tur, "alt": g.alt, "ust": g.ust, "alan": round(g.alan, 1),
                 "yer": [*sh.get_coordinates(sh.point_on_surface(g.poligon))[0].round(1).tolist(), (g.alt + g.ust) / 2],
                 "olcu": {k: round(d, 2) for k, d in g.olcu.items()}} for g in o.ogeler],
        "kirinti": cizim.KIRINTI,
        "kotlar": kotlar.tolist(), "hacim": [round(cizim.hacim(o, k)) for k in kotlar],
        "dilim": [{"alt": a, "ust": b, "hacim": round(cizim.hacim(o, b) - cizim.hacim(o, a))} for a, b in zip(kat, kat[1:])],
        "duzlem": b64(ucgenle(o.sinir), "<f4"),
        "zemin": b64(ucgenle(sh.box(*o.sinir.buffer(ZEMIN_PAYI).bounds) - o.sinir), "<f4"),
    }
    if tarama_yolu:
        v["tarama"] = tarama_verisi(o, tarama_yolu) | {"dosya": Path(tarama_yolu).name}
    return v


def saha_eki():
    import saha_paket
    v, doku, model = saha_paket.paket()
    return (f'<script id="sahaVeri" type="application/json">{json.dumps(v)}</script>\n<script>self.SAHA_DOKU={json.dumps(doku)};\n{model}</script>',
            (BURASI / "saha.js").read_text("utf-8"))


def sayfa(v, saha=("", "const Saha=null;")):
    film = BURASI.parent / "film/lib"
    s = (BURASI / "sablon.html").read_text("utf-8")
    for ad, icerik in {
        "%BASLIK%": v["ad"].replace("&", "&amp;").replace("<", "&lt;"),
        "%YAZI%": base64.b64encode((film / "archivo.woff2").read_bytes()).decode(),
        "%YAZI_EK%": base64.b64encode((film / "archivo-ext.woff2").read_bytes()).decode(),
        "%THREE%": (film / "three.min.js").read_text("utf-8"),
        "%SAHA_VERI%": saha[0],
        "%SAHA%": saha[1],
        "%VERI%": json.dumps(v, ensure_ascii=False).replace("</", "<\\/"),
    }.items():
        s = s.replace(ad, icerik)
    return s


def main():
    a = argparse.ArgumentParser(description=__doc__)
    a.add_argument("cizim")
    a.add_argument("--tarama")
    a.add_argument("--ad")
    a.add_argument("--saha", action="store_true", help="örnek ocağın gerçekçi saha görünümünü ekler (önce saha.py)")
    a.add_argument("--cikti", default=BURASI / "ikiz.html")
    a = a.parse_args()
    try:
        cizgiler, atlanan = cizim.oku(a.cizim)
        o = cizim.kur(cizgiler)
    except cizim.CizimHatasi as h:
        raise SystemExit(f"Model çıkarılamadı: {h}")
    if atlanan:
        o.uyari.append("Okunmayan öğeler: " + ", ".join(f"{n} {t}" for t, n in atlanan.items()))
    v = veri(o, a.ad or Path(a.cizim).stem, Path(a.cizim).name, a.tarama)
    Path(a.cikti).write_text(sayfa(v, saha_eki()) if a.saha else sayfa(v), "utf-8")
    for g in sorted(o.ogeler, key=lambda g: (-g.ust, g.tur)):
        if g.alan >= cizim.KIRINTI:
            print(f"{g.ad:18}{g.alan:10.0f} m2  " + "  ".join(f"{k}={d:.2f}" for k, d in g.olcu.items()))
    print(f"toplam kazı {v['hacim'][-1]:,} m3 ({o.ust_kot:g} kotundaki düz araziye göre)")
    if a.tarama:
        print("tarama", {k: round(d, 3) for k, d in v["tarama"]["ozet"].items()})
    print(*("uyarı: " + u for u in o.uyari), sep="\n")
    print("yazıldı:", a.cikti)


if __name__ == "__main__":
    main()
