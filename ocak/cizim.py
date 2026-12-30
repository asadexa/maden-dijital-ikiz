"""Kotlu 2B ocak çiziminden (DXF) 3B yüzey ve ocak öğeleri üretir.

Çizgiler plan görünümünde birbirini keserek kapalı yüzlere ayrılır; her yüz kendi içinde üçgenlenir.
Üçgen kenarları çizgilerin üstünden geçer, çizgiler arasında kot doğrusal kabul edilir. Öğe türü
katman adından veya renkten değil, yalnız geometriden bulunur: düz yüz basamak, dik yüz şev, yatık yüz yol.
"""
import logging
from dataclasses import dataclass, field
import numpy as np
import shapely as sh
from ezdxf import recover
from shapely.ops import polygonize_full

IZGARA = 1e-3        # m, kesişim hassasiyeti
KOT_PAYI = 0.05      # m, aynı noktadan geçen çizgiler arasında izin verilen kot farkı
YOL_EN_DIK = 20.0    # derece; bundan yatık eğimli yüz yol sayılır
KIRINTI = 1.0        # m2; bundan küçük yüz modelde kalır, öğe listesine girmez


class CizimHatasi(ValueError):
    pass


@dataclass
class Oge:
    tur: str                     # taban | basamak | sev | yol
    alt: float
    ust: float
    alan: float                  # plan alanı, m2
    poligon: sh.Polygon
    olcu: dict = field(default_factory=dict)

    @property
    def ad(self):
        kot = f"{self.alt:g}" if self.alt == self.ust else f"{self.alt:g}–{self.ust:g}"
        return {"taban": "Taban", "basamak": "Basamak", "sev": "Şev", "yol": "Yol"}[self.tur] + " " + kot


@dataclass
class Ocak:
    kaynak: np.ndarray           # yerel sıfır noktasının çizimdeki koordinatı
    cizgiler: list
    nokta: np.ndarray            # (n,3) yerel
    ucgen: np.ndarray            # (m,3)
    ucgen_oge: np.ndarray        # her üçgenin öğesi
    ogeler: list
    sinir: sh.Polygon            # ocağın dış sınırı
    uyari: list

    @property
    def ust_kot(self):
        return float(self.nokta[:, 2].max())

    @property
    def alt_kot(self):
        return float(self.nokta[:, 2].min())


def oku(yol):
    """DXF içindeki bütün çizgileri (n,3) diziler olarak verir."""
    logging.getLogger("ezdxf").setLevel(logging.ERROR)
    belge, _ = recover.readfile(yol)
    cizgi, atlanan = [], {}
    for e in belge.modelspace():
        t = e.dxftype()
        if t == "POLYLINE" and not (e.is_poly_face_mesh or e.is_polygon_mesh):
            p = [tuple(v.dxf.location) for v in e.vertices]
            z2 = e.dxf.elevation.z if e.is_2d_polyline else None
            if z2:
                p = [(x, y, z2) for x, y, _ in p]
            kapali = e.is_closed
        elif t == "LWPOLYLINE":
            p, kapali = [(x, y, e.dxf.elevation) for x, y in e.get_points("xy")], e.closed
        elif t == "LINE":
            p, kapali = [tuple(e.dxf.start), tuple(e.dxf.end)], False
        else:
            atlanan[t] = atlanan.get(t, 0) + 1
            continue
        p = np.array(p, float)
        if len(p) > 1:
            cizgi.append(np.vstack([p, p[:1]]) if kapali else p)
    if not cizgi:
        raise CizimHatasi(f"Çizimde çizgi yok (bulunanlar: {atlanan})")
    return cizgi, atlanan


def _kotlar(xy, hatlar):
    """Her noktanın kotunu üstünden geçen çizgilerden okur; çizgiler çelişirse noktayı bildirir."""
    agac = sh.STRtree(hatlar)
    nokta = sh.points(xy)
    n, h = agac.query(nokta, predicate="dwithin", distance=5 * IZGARA)
    hat = np.array(hatlar)[h]
    z = sh.get_z(sh.line_interpolate_point(hat, sh.line_locate_point(hat, nokta[n])))
    en_az, en_cok = np.full(len(xy), np.inf), np.full(len(xy), -np.inf)
    np.minimum.at(en_az, n, z)
    np.maximum.at(en_cok, n, z)
    if np.isinf(en_az).any():
        raise CizimHatasi("Kesişim noktasının üstünden geçen çizgi bulunamadı")
    return (en_az + en_cok) / 2, en_cok - en_az > KOT_PAYI


def egim(nokta, ucgen):
    """Üçgenlerin (plan alanı, eğim açısı derece)."""
    a, b, c = (nokta[ucgen[:, i]] for i in range(3))
    n = np.cross(b - a, c - a)
    return np.abs(n[:, 2]) / 2, np.degrees(np.arctan2(np.hypot(n[:, 0], n[:, 1]), np.abs(n[:, 2])))


def _ortak(a, b):
    """İki yüzün paylaştığı sınır çizgisi."""
    k = [g for g in sh.get_parts(a.boundary.intersection(b.boundary)) if g.length > 0]
    return sh.union_all(k) if k else None


def _olc(ogeler):
    """Yolun eğimini ve genişliğini, basamağın genişliğini ölçer. Şev açısı üçgenlerden gelir."""
    agac = sh.STRtree([o.poligon for o in ogeler])
    for i, o in enumerate(ogeler):
        if o.tur == "yol":
            p = np.array(o.poligon_kot)
            uclar = []
            for kot in (o.alt, o.ust):     # yolun genişliği: aynı kottaki uç kenarının boyu
                uc = np.abs(p[:, 2] - kot) < KOT_PAYI
                k = uc[:-1] & uc[1:]
                uclar.append(np.linalg.norm(np.diff(p[:, :2], axis=0)[k], axis=1).sum())
            gen = float(np.mean(uclar))
            if min(uclar) > 0:
                boy = o.alan / gen
                o.olcu |= {"genislik": gen, "boy": boy, "egim_yuzde": 100 * (o.ust - o.alt) / boy}
        elif o.tur == "basamak":
            yukari, asagi = [], []
            for j in agac.query(o.poligon):
                k = ogeler[j]
                if j == i or k.tur != "sev" or (s := _ortak(o.poligon, k.poligon)) is None:
                    continue
                (yukari if k.alt >= o.alt - KOT_PAYI else asagi).append(s)
            if yukari and asagi:
                kenar = sh.get_parts(sh.line_merge(sh.union_all(asagi)))
                orn = np.concatenate([sh.line_interpolate_point(g, np.arange(0, g.length, 1.0)) for g in kenar])
                # ortanca: basamak yola bağlandığı yerde sıfıra iner, en dar yer bu yüzden bir şey söylemez
                o.olcu["genislik"] = float(np.median(sh.distance(orn, sh.union_all(yukari))))


def kur(cizgiler):
    """Kotlu çizgilerden Ocak modelini kurar."""
    hepsi = np.vstack(cizgiler)
    if np.ptp(hepsi[:, 2]) < KOT_PAYI:
        raise CizimHatasi("Çizimde kot yok: bütün çizgiler aynı yükseklikte. Kotlar yazı olarak girilmiş olabilir.")
    kaynak = np.append(np.floor(hepsi[:, :2].min(0)), 0.0)
    cizgiler = [c - kaynak for c in cizgiler]
    hatlar = [sh.LineString(c) for c in cizgiler if len(np.unique(c[:, :2], axis=0)) > 1]
    uyari = []

    ag = sh.unary_union([sh.force_2d(h) for h in hatlar], grid_size=IZGARA)
    yuzler, kesik, acik, _ = polygonize_full(ag)
    yuzler = list(yuzler.geoms)
    if not yuzler:
        raise CizimHatasi("Çizgiler hiçbir kapalı alan oluşturmuyor")
    sarkan = kesik.length + acik.length
    if sarkan > 1:
        uyari.append(f"{sarkan:.0f} m çizgi kapalı alan oluşturmadığı için modele girmedi")

    xy = np.unique(np.round(sh.get_coordinates(yuzler), 6), axis=0)
    z, celiski = _kotlar(xy, hatlar)
    if celiski.any():
        uyari.append(f"{celiski.sum()} noktada çakışan çizgilerin kotu farklı; ortalaması alındı")
    sira = {tuple(k): i for i, k in enumerate(xy)}
    bul = lambda k: [sira[tuple(q)] for q in np.round(k, 6)]
    nokta = np.column_stack([xy, z])

    ucgen, ucgen_oge, ogeler = [], [], []
    for y in yuzler:
        t = np.array([bul(sh.get_coordinates(g)[:3]) for g in sh.constrained_delaunay_triangles(y).geoms])
        alan, aci = egim(nokta, t)
        halka = nokta[bul(sh.get_coordinates(y.exterior))]
        kot = nokta[bul(sh.get_coordinates(y)), 2]      # iç halkalar dahil: şevin dibi çoğu zaman iç sınırdadır
        if np.ptp(kot) < KOT_PAYI:
            tur = "basamak"
        else:
            tur = "yol" if np.average(aci, weights=alan) < YOL_EN_DIK else "sev"
        o = Oge(tur, round(float(kot.min()), 2), round(float(kot.max()), 2), y.area, y)
        o.poligon_kot = halka
        if tur == "sev":
            dik = aci > 1            # içbükey köşede üç ucu da aynı kota düşen üçgenler açıyı bozmasın
            o.olcu = {"aci": float(np.average(aci[dik], weights=alan[dik])), "yukseklik": o.ust - o.alt,
                      "yapay_duz_alan": float(alan[~dik].sum())}
        ucgen.append(t)
        ucgen_oge.append(np.full(len(t), len(ogeler)))
        ogeler.append(o)
    ucgen, ucgen_oge = np.vstack(ucgen), np.concatenate(ucgen_oge)
    a, b, c = (nokta[ucgen[:, i], :2] for i in range(3))
    ters = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0]) < 0
    ucgen[ters] = ucgen[ters][:, ::-1]     # yüzey normali hep yukarı baksın

    for i, o in enumerate(ogeler):          # altına inen komşusu olmayan düzlük tabandır
        if o.tur == "basamak" and not any(k.alt < o.alt - KOT_PAYI and _ortak(o.poligon, k.poligon)
                                          for j, k in enumerate(ogeler) if j != i and k.poligon.intersects(o.poligon)):
            o.tur = "taban"
    _olc(ogeler)

    sinir = sh.union_all(yuzler, grid_size=IZGARA)
    if sinir.geom_type != "Polygon" or sinir.interiors:
        uyari.append("Ocak sınırı tek parça değil; hacimler parçaların toplamıdır")
    agiz = nokta[sh.dwithin(sh.points(nokta[:, :2]), sinir.boundary, 5 * IZGARA), 2]
    if np.ptp(agiz) > 1:
        uyari.append(f"Ocak ağzı tek kotta değil ({agiz.min():.0f}–{agiz.max():.0f}); düz arazi varsayımı yüzünden "
                     "hacim olduğundan büyük çıkar, ilk arazi çizimi gerekir")
    return Ocak(kaynak, cizgiler, nokta, ucgen, ucgen_oge, ogeler, sinir, uyari)


def hacim(o, kot):
    """Verilen kottaki yatay düzlemin altında, tasarım yüzeyinin üstünde kalan hacim (tam çözüm, m3)."""
    alan, _ = egim(o.nokta, o.ucgen)
    d = np.sort(kot - o.nokta[o.ucgen, 2], axis=1)      # derinlikler, küçükten büyüğe
    kucuk, orta, buyuk = d.T
    with np.errstate(divide="ignore", invalid="ignore"):
        tek = buyuk ** 3 / (3 * (buyuk - kucuk) * (buyuk - orta))                 # yalnız bir köşe düzlemin altında
        iki = d.mean(1) - kucuk ** 3 / (3 * (orta - kucuk) * (buyuk - kucuk))     # yalnız bir köşe düzlemin üstünde
    return float((alan * np.select([kucuk >= 0, orta >= 0, buyuk > 0], [d.mean(1), iki, tek], 0.0)).sum())
