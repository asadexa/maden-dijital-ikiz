"""Yeraltı çiziminden (DXF, kotlu orta çizgiler) galeri ağı, ölçüler, havalandırma, kaçış ve 3B yüzey üretir.

Çizgi galerinin TABAN orta çizgisidir. Kesit katman adından okunur: "RAMPA_5.5x5.8" genişlik x yükseklik, "KUYU_D4" çap.
Öğenin türü katman adından değil eğimden bulunur: dik çizgi kuyu, eğimli çizgi rampa, yatay çizgi galeri.
Kapalı çizgi + DXF kalınlığı (thickness) üretim odasıdır; adında KAZILDI geçiyorsa boşluk olarak açılır.
"""
import logging, re
from dataclasses import dataclass, field
import numpy as np
import shapely as sh
from ezdxf import recover
from scipy import sparse
from scipy.ndimage import map_coordinates
from scipy.sparse.csgraph import connected_components, dijkstra
from scipy.sparse.linalg import spsolve

BAG = 0.5              # m, bundan yakın çizgiler birbirine bağlı sayılır
KESIT = (5.0, 5.0)     # m, çizimde kesit yazmıyorsa
KUYU_EGIM, RAMPA_EGIM = 1.0, .03      # yükseklik / yatay
ORTAK = 2 ** 14        # ızgara adımı başına yuvarlama
SURTUNME = 0.012       # Atkinson katsayısı, kg/m3 (püskürtme betonlu/tahkimatlı galeri için tipik)
ADLAR = {"RAMPA": "Rampa", "KAT_GIRISI": "Kat girişi", "TABAN_GALERISI": "Taban galerisi", "CAPRAZ": "Çapraz galeri", "CEVHER_GALERISI": "Cevher galerisi",
         "KACIS_BAGLANTISI": "Kaçış bağlantısı", "CEP_SIGINAK": "Sığınak cebi", "CEP_YUKLEME": "Yükleme cebi", "CEP_SU": "Su toplama cebi",
         "HAVA_KUYUSU": "Hava kuyusu", "KACIS_KUYUSU": "Kaçış kuyusu"}


class CizimHatasi(ValueError):
    pass


@dataclass
class Galeri:
    katman: str
    tur: str                     # rampa | galeri | kuyu
    cizgi: np.ndarray            # (n,3) yerel
    en: float
    boy: float                   # kesit yüksekliği; kuyuda çap
    ad: str = ""
    olcu: dict = field(default_factory=dict)

    @property
    def alan(self):
        return kesit_alani(self)

    @property
    def cevre(self):
        if self.tur == "kuyu":
            return np.pi * self.en
        r = kemer(self)
        return 2 * self.en + 2 * self.boy - 4 * r + np.pi * r


@dataclass
class Oda:
    poligon: sh.Polygon
    alt: float
    ust: float
    kazildi: bool
    ad: str = ""

    @property
    def hacim(self):
        return self.poligon.area * (self.ust - self.alt)


@dataclass
class Ag:
    kaynak: np.ndarray
    galeriler: list
    odalar: list
    dugum: np.ndarray            # (n,3)
    kenar: list                  # (düğüm a, düğüm b, galeri no, (k,3) çizgi)
    cikis: list                  # çıkış düğümleri
    uyari: list
    debi: np.ndarray = None      # m3/s, kenarın a->b yönünde
    kacis: np.ndarray = None     # düğümden en yakın çıkışa m
    kacis_sonraki: np.ndarray = None
    tek_cikis: np.ndarray = None # kenar: tek kaçış yolu var


def kemer(g):
    """Üst köşelerin yuvarlatma yarıçapı."""
    return min(g.en * .42, g.boy * .5)


def kesit_alani(g):
    return np.pi * g.en ** 2 / 4 if g.tur == "kuyu" else g.en * g.boy - 2 * kemer(g) ** 2 * (1 - np.pi / 4)


def _boylar(c):
    return np.linalg.norm(np.diff(c, axis=0), axis=1)


def oku(yol):
    logging.getLogger("ezdxf").setLevel(logging.ERROR)
    belge, _ = recover.readfile(yol)
    cizgi, oda, atlanan = [], [], {}
    for e in belge.modelspace():
        t, katman = e.dxftype(), e.dxf.layer
        if t == "LWPOLYLINE":
            p = [(x, y, e.dxf.elevation) for x, y in e.get_points("xy")]
            if e.closed and e.dxf.thickness:
                oda.append((katman, np.array(p, float), float(e.dxf.thickness)))
                continue
            kapali = e.closed
        elif t == "POLYLINE" and not (e.is_poly_face_mesh or e.is_polygon_mesh):
            p, kapali = [tuple(v.dxf.location) for v in e.vertices], e.is_closed
            if e.is_2d_polyline and e.dxf.elevation.z:
                p = [(x, y, e.dxf.elevation.z) for x, y, _ in p]
        elif t == "LINE":
            p, kapali = [tuple(e.dxf.start), tuple(e.dxf.end)], False
        else:
            atlanan[t] = atlanan.get(t, 0) + 1
            continue
        p = np.array(p + p[:1] if kapali else p, float)
        p = p[np.r_[True, _boylar(p) > 1e-6]]
        if len(p) > 1:
            cizgi.append((katman, p))
    if not cizgi:
        raise CizimHatasi(f"Çizimde galeri çizgisi yok (bulunanlar: {atlanan})")
    return cizgi, oda, atlanan


def _kesit(katman):
    if m := re.search(r"(\d+(?:[.,]\d+)?)\s*[xX]\s*(\d+(?:[.,]\d+)?)", katman):
        return tuple(float(q.replace(",", ".")) for q in m.groups()), katman[:m.start()]
    if m := re.search(r"(?:^|[_\s-])D(\d+(?:[.,]\d+)?)$", katman):
        return (float(m[1].replace(",", ".")),) * 2, katman[:m.start()]
    return None, katman


def _yakin(p1, q1, p2, q2):
    """İki doğru parçasının en yakın noktaları: (uzaklık, s, t)."""
    d1, d2, r = q1 - p1, q2 - p2, p1 - p2
    a, e, b, c, f = d1 @ d1, d2 @ d2, d1 @ d2, d1 @ r, d2 @ r
    n = a * e - b * b
    s = np.clip((b * f - c * e) / n, 0, 1) if n > 1e-9 * a * e else 0.0
    t = (b * s + f) / e
    if not 0 <= t <= 1:
        t = np.clip(t, 0, 1)
        s = np.clip((b * t - c) / a, 0, 1)
    return np.linalg.norm(p1 + d1 * s - p2 - d2 * t), s, t


def _agi_kur(galeriler):
    """Çizgileri değdikleri yerden bölüp düğüm/kenar listesi çıkarır."""
    par = [(i, k) for i, g in enumerate(galeriler) for k in range(len(g.cizgi) - 1)]
    kutu = sh.box(*np.array([np.r_[np.minimum(*galeriler[i].cizgi[k:k + 2, :2]) - BAG, np.maximum(*galeriler[i].cizgi[k:k + 2, :2]) + BAG] for i, k in par]).T)
    a, b = sh.STRtree(kutu).query(kutu, predicate="intersects")
    s0 = [np.r_[0, np.cumsum(_boylar(g.cizgi))] for g in galeriler]
    kes = [{0.0, float(s[-1])} for s in s0]
    for m, n in zip(a, b):
        (i, k), (j, l) = par[m], par[n]
        if m >= n or i == j:
            continue
        P, Q = galeriler[i].cizgi, galeriler[j].cizgi
        d, s, t = _yakin(P[k], P[k + 1], Q[l], Q[l + 1])
        if d < BAG:
            kes[i].add(float(s0[i][k] + s * (s0[i][k + 1] - s0[i][k])))
            kes[j].add(float(s0[j][l] + t * (s0[j][l + 1] - s0[j][l])))
    dugum, kenar = [], []

    def no(p):
        for i in range(len(dugum)):
            if np.linalg.norm(dugum[i] - p) < 2 * BAG:
                return i
        dugum.append(p)
        return len(dugum) - 1
    for i, g in enumerate(galeriler):
        nokta = lambda u: np.array([np.interp(u, s0[i], g.cizgi[:, k]) for k in range(3)])
        u = [q for n, q in enumerate(sorted(kes[i])) if n == 0 or q - sorted(kes[i])[n - 1] > BAG or q == s0[i][-1]]
        for x, y in zip(u, u[1:]):
            if y - x < 1e-6:
                continue
            ara = s0[i][(s0[i] > x + .01) & (s0[i] < y - .01)]
            c = np.array([nokta(q) for q in np.r_[x, ara, y]])
            m, n = no(c[0]), no(c[-1])
            if m != n or len(c) > 2:
                kenar.append((m, n, i, c))
    return np.array(dugum), kenar


def _hava(ag, toplam):
    """Kaçış kuyusunun kapıları kapalıyken doğal dağılım: dP = R Q|Q| ağı, doğrusallaştırıp yineleyerek."""
    debi = np.zeros(len(ag.kenar))
    tur = {d: [ag.galeriler[g] for a, b, g, _ in ag.kenar if d in (a, b)][0] for d in ag.cikis}
    giris = [d for d in ag.cikis if tur[d].tur != "kuyu"]
    kuyu = sorted((d for d in ag.cikis if tur[d].tur == "kuyu"), key=lambda d: -tur[d].en)
    if not giris or not kuyu:
        return debi
    ag.fan = kuyu[0]
    kapali = {g for a, b, g, _ in ag.kenar if set((a, b)) & set(kuyu[1:])}
    e = [i for i, k in enumerate(ag.kenar) if k[2] not in kapali]
    A, B = (np.array([ag.kenar[i][k] for i in e]) for k in (0, 1))
    R = np.array([SURTUNME * (g := ag.galeriler[ag.kenar[i][2]]).cevre * _boylar(ag.kenar[i][3]).sum() / g.alan ** 3 for i in e])
    n = len(ag.dugum)
    _, par = connected_components(sparse.coo_matrix((np.ones(len(e)), (A, B)), (n, n)), directed=False)
    if par[ag.fan] not in par[giris]:
        return debi
    q = np.full(len(e), toplam)
    giris = [d for d in giris if par[d] == par[ag.fan]]
    bagli = np.flatnonzero((par == par[ag.fan]) & ~np.isin(np.arange(n), giris))
    for tur_no in range(400):
        g = 1 / (R * np.maximum(np.abs(q), 1e-4))
        L = sparse.coo_matrix((np.r_[g, g, -g, -g], (np.r_[A, B, A, B], np.r_[A, B, B, A])), (n, n)).tocsr()
        y = np.zeros(n)
        y[ag.fan] = -toplam                                          # fan bu düğümden emer
        p = np.zeros(n)
        p[bagli] = spsolve(L[bagli][:, bagli].tocsc(), y[bagli])
        yeni = g * (p[A] - p[B])
        if np.abs(yeni - q).max() < 1e-6:
            break
        q = (q + yeni) / 2 if tur_no else yeni
    debi[e] = np.where(np.abs(q) < 1e-3, 0, q)
    return debi


def _kacis(ag):
    n = len(ag.dugum)
    m = np.array([(a, b, _boylar(c).sum()) for a, b, _, c in ag.kenar])

    def yol(maske):
        # coo aynı uçlu kenarları toplar; paralel kenarda kısa olan geçerli
        en = {}
        for a, b, w in m[maske]:
            k = (int(min(a, b)), int(max(a, b)))
            en[k] = min(w, en.get(k, np.inf))
        i, j = np.array(list(en)).T if en else (np.zeros(0, int),) * 2
        g = sparse.csr_matrix((list(en.values()), (i, j)), (n, n))
        return dijkstra(g, directed=False, indices=ag.cikis, min_only=True, return_predecessors=True)[:2]
    hepsi = np.ones(len(m), bool)
    ag.kacis, ag.kacis_sonraki = yol(hepsi)
    # tek kaçış yolu: hattın herhangi bir kenarı kapanınca en az bir ucu bütün çıkışlardan kopuyorsa
    ag.tek_cikis = np.zeros(len(m), bool)
    for k in range(len(m)):
        maske = hepsi.copy()
        maske[k] = False
        kopuk = ~np.isfinite(yol(maske)[0]) & np.isfinite(ag.kacis)
        if kopuk.any():
            ag.tek_cikis |= kopuk[m[:, 0].astype(int)] | kopuk[m[:, 1].astype(int)]


def kur(cizgiler, odalar=(), kaynak=None, toplam_hava=90.0):
    hepsi = np.vstack([c for _, c in cizgiler])
    if np.ptp(hepsi[:, 2]) < .05 and abs(hepsi[0, 2]) < .05:
        raise CizimHatasi("Çizimde kot yok: bütün çizgiler sıfır yüksekliğinde. Galeri çizgilerine taban kotu verilmeli.")
    kaynak = np.append(np.floor(hepsi[:, :2].min(0)), 0.0) if kaynak is None else np.asarray(kaynak, float)
    uyari, galeriler, kesitsiz, sayac = [], [], set(), {}
    for katman, c in cizgiler:
        c = c - kaynak
        k, kok = _kesit(katman)
        if k is None:
            kesitsiz.add(katman)
            k = KESIT
        yatay, dusey = np.linalg.norm(np.diff(c[:, :2], axis=0), axis=1).sum(), np.abs(np.diff(c[:, 2])).sum()
        tur = "kuyu" if dusey > yatay * KUYU_EGIM else "rampa" if dusey > yatay * RAMPA_EGIM else "galeri"
        if tur == "kuyu":
            k = (min(k),) * 2
        kok = kok.strip("_- ")
        ad = ADLAR.get(kok.upper(), kok.replace("_", " ").capitalize() or tur.capitalize())
        lo, hi = c[:, 2].min(), c[:, 2].max()
        ad += f" {hi:.0f}–{lo:.0f}" if hi - lo > 1 else f" {lo:.0f}"
        sayac[ad] = sayac.get(ad, 0) + 1
        g = Galeri(katman, tur, c, *k, f"{ad} / {sayac[ad]}")
        boy = float(_boylar(c).sum())
        g.olcu = {"boy": boy, "en": k[0], "yukseklik": k[1], "alan": g.alan, "hacim": g.alan * boy}
        if tur == "rampa":
            g.olcu["egim_yuzde"] = float(100 * dusey / yatay)
        galeriler.append(g)
    for g in galeriler:                       # tek olanların sonundaki numarayı kaldır
        kok = g.ad.rsplit(" / ", 1)[0]
        g.ad = kok if sayac[kok] == 1 else g.ad
    if kesitsiz:
        uyari.append(f"Kesiti yazmayan katmanlar {KESIT[0]:g}×{KESIT[1]:g} m kabul edildi: " + ", ".join(sorted(kesitsiz)))
    od, ns = [], {}
    for katman, p, h in odalar:
        q = sh.Polygon(p[:, :2] - kaynak[:2])
        if not q.is_valid:
            uyari.append(f"Kendini kesen oda çizgisi atlandı ({katman})")
            continue
        z = float(p[0, 2])
        o = Oda(q, min(z, z + h), max(z, z + h), "KAZILDI" in katman.upper())
        ns[o.alt] = ns.get(o.alt, 0) + 1
        o.ad = f"Üretim odası {o.alt:.0f} / {ns[o.alt]}"
        od.append(o)
    dugum, kenar = _agi_kur(galeriler)
    ag = Ag(kaynak, galeriler, od, dugum, kenar, [], uyari)
    ag.fan = None
    # çıkış: yalnız aşağı inen tek bir rampa/kuyunun üst ucu
    for d in range(len(dugum)):
        k = [(a, b, g, c) for a, b, g, c in kenar if d in (a, b)]
        if len(k) == 1 and galeriler[k[0][2]].tur != "galeri" and dugum[d, 2] >= k[0][3][:, 2].max() - .01:
            ag.cikis.append(d)
    _, par = connected_components(sparse.coo_matrix((np.ones(len(kenar)), ([k[0] for k in kenar], [k[1] for k in kenar])), (len(dugum),) * 2), directed=False)
    if par.max():
        uyari.append(f"Galeri ağı {par.max() + 1} ayrı parça; çizgilerin uçları birbirine değmiyor olabilir")
    if ag.cikis:
        _kacis(ag)
    else:
        uyari.append("Yüzeye çıkan rampa veya kuyu bulunamadı; kaçış ve hava hesabı yapılmadı")
        ag.kacis, ag.kacis_sonraki, ag.tek_cikis = np.full(len(dugum), np.inf), np.full(len(dugum), -9999), np.zeros(len(kenar), bool)
    ag.debi = _hava(ag, toplam_hava) if ag.cikis else np.zeros(len(kenar))
    return ag


# ---- 3B yüzey ----

def _parcalar(ag):
    """(uçlar a, b; en; boy; kemer; kuyu mu; uç payı a, b; galeri no)"""
    L = []
    for i, g in enumerate(ag.galeriler):
        c = g.cizgi
        for k in range(len(c) - 1):
            pay = [0.0, 0.0]
            for u, (j, n) in enumerate(((k - 1, k), (k, k + 1))):     # iç kırıklarda dış köşe açık kalmasın
                if 0 <= j and n < len(c) - 1:
                    a, b = c[j + 1] - c[j], c[n + 1] - c[n]
                    aci = np.arccos(np.clip(a @ b / np.linalg.norm(a) / np.linalg.norm(b), -1, 1))
                    pay[u] = g.en / 2 * np.tan(min(aci, 2.2) / 2)
            L.append((c[k], c[k + 1], g.en, g.boy, kemer(g), g.tur == "kuyu", *pay, i))
    return L


def _uzaklik(p, x):
    """Parçanın işaretli uzaklığı (içeride eksi). x: (..., 3)"""
    a, b, en, boy, r, kuyu, pa, pb, _ = p
    d = b - a
    L = np.linalg.norm(d)
    if kuyu:
        t = (x - a) @ (d / L)
        yan = np.linalg.norm(x - a - t[..., None] * (d / L), axis=-1) - en / 2
        uc = np.maximum(-t, t - L)
    else:
        Y = np.hypot(*d[:2])
        e = d[:2] / Y
        q = x[..., :2] - a[:2]
        t, l = q @ e, np.abs(q[..., 0] * -e[1] + q[..., 1] * e[0])
        h = x[..., 2] - (a[2] + np.clip(t / Y, 0, 1) * d[2])
        ust = np.minimum(h - boy / 2, 1e9)
        rr = np.where(ust > 0, r, .15)
        kx, ky = l - en / 2 + rr, np.abs(ust) - boy / 2 + rr
        yan = np.minimum(np.maximum(kx, ky), 0) + np.hypot(np.maximum(kx, 0), np.maximum(ky, 0)) - rr
        uc = np.maximum(-t - pa, t - Y - pb)
    return np.where((yan > 0) & (uc > 0), np.hypot(yan, uc), np.maximum(yan, uc))


def _gurultu(x, olcek, tohum):
    v = np.random.default_rng(tohum).uniform(-1, 1, (48, 48, 48))
    return map_coordinates(v, np.moveaxis(np.asarray(x) / olcek, -1, 0), order=1, mode="grid-wrap", prefilter=False)


def yuzey(ag, adim=.4, puruz=True, blok=32, ilerleme=None):
    """Boşluğun yüzeyi: (nokta, üçgen, hacim m3). Kesişen galeriler tek boşlukta birleşir; hacim pürüzsüz tasarımdandır."""
    from skimage.measure import marching_cubes
    P, B = _parcalar(ag), blok * adim
    isler = {}
    pay = 3 * adim + 1.6           # komşu bloklar yüzeyi etkileyen aynı parçaları görmeli, yoksa arada çatlak kalır

    def ekle(lo, hi, is_):
        i0, i1 = np.floor((lo - pay) / B).astype(int), np.floor((hi + pay) / B).astype(int)
        for i in np.ndindex(*(i1 - i0 + 1)):
            isler.setdefault(tuple(i0 + i), []).append(is_)
    for p in P:
        a, b, en, boy = p[:4]
        # uzun parçayı böl ki çapraz çizgiler boş blok doldurmasın
        n = max(1, int(np.ceil(np.linalg.norm(b - a) / B)))
        yan = np.array([en / 2 + p[6], en / 2 + p[6], 0]) if not p[5] else np.full(3, en / 2)
        for k in range(n):
            u, v = a + (b - a) * k / n, a + (b - a) * (k + 1) / n
            ekle(np.minimum(u, v) - yan - [0, 0, .3], np.maximum(u, v) + yan + [0, 0, 0 if p[5] else boy], p)
    for o in ag.odalar:
        if o.kazildi:
            x0, y0, x1, y1 = o.poligon.bounds
            ekle(np.array([x0, y0, o.alt]), np.array([x1, y1, o.ust]), o)
    if len(isler) > 60000:
        raise CizimHatasi("Galeri ağı bu ızgara için çok büyük")
    # üst üste iki kazılmış oda aynı düzlemde değer; arada sıfır kalınlıkta bir perde kalmasın
    ustu = lambda o: o.ust + 2 if any(k.kazildi and abs(k.alt - o.ust) < 1 and k.poligon.intersection(o.poligon).area > 1 for k in ag.odalar) else o.ust
    e = np.arange(blok + 1) * adim
    G = np.stack(np.meshgrid(e, e, e, indexing="ij"), -1)
    N, U, top, hac = [], [], 0, 0.0
    for sira, (b, L) in enumerate(isler.items()):
        x = G + np.array(b) * B
        ayri = {}                                         # galeri başına uzaklık
        for q in {id(q): q for q in L}.values():
            if isinstance(q, Oda):
                n = sh.points(x[:, :, 0, 0], x[:, :, 0, 1])
                yan = sh.distance(n, q.poligon.exterior) * np.where(sh.contains(q.poligon, n), -1, 1)
                z = x[..., 2]
                dik = np.maximum(q.alt - z, z - ustu(q))
                yan = np.broadcast_to(yan[..., None], z.shape)
                k, u = id(q), np.where((yan > 0) & (dik > 0), np.hypot(yan, dik), np.maximum(yan, dik))
            else:
                k, u = q[8], _uzaklik(q, x)
            ayri[k] = np.minimum(ayri[k], u) if k in ayri else u
        d = np.minimum.reduce(list(ayri.values()))
        hac += np.clip(.5 - d[:-1, :-1, :-1] / adim, 0, 1).sum() * adim ** 3
        if d.min() > 1 or d.max() < -1:                  # yüzey bu bloktan geçmiyor
            continue
        if puruz:
            h = _tabandan(L, x)
            # tabanda az, duvar ve tavanda çok; ortalaması dışa doğru (patlatmanın fazla sökmesi)
            g = np.clip((h - .15) / .8, 0, 1)
            kaya = .30 * _gurultu(x, 2.6, 1) + .20 * np.abs(_gurultu(x, 1.1, 2)) + .16 * _gurultu(x, .55, 3)
            if len(ayri) > 1:                                # kavşaktaki ince kaya kılçıkları yuvarlansın (yalnız görünüm)
                esik = np.exp(-1.2 / .4)
                d = d - g * .4 * np.log(sum(np.maximum(np.exp((d - u) / .4) - esik, 0) for u in ayri.values()) / (1 - esik))
            d = d - g * (kaya + .06) - (1 - g) * .05 * _gurultu(x, 2.2, 4)
            for q in {id(q): q for q in L}.values():
                if isinstance(q, Oda) and not any(o.kazildi and abs(o.ust - q.alt) < 1 and o.poligon.intersection(q.poligon).area > 1 for o in ag.odalar):
                    # dökülmüş cevher yığını (altı da kazılmış odada tutunacak taban yok)
                    n = sh.points(x[:, :, 0, 0], x[:, :, 0, 1])
                    ic = np.where(sh.contains(q.poligon, n), sh.distance(n, q.poligon.exterior), 0)
                    yig = q.alt + .1 + .85 * ic[..., None] + .5 * _gurultu(x, 1.5, 5) * (ic[..., None] > .5)
                    oda_ici = (ic[..., None] > .3) & (x[..., 2] < q.alt + 9) & (x[..., 2] > q.alt - 1)
                    d = np.where(oda_ici, np.maximum(d, (yig - x[..., 2]) * .75), d)
        if d.min() < 0 < d.max():
            d[np.abs(d) < 1e-4] = 1e-4
            v, f, *_ = marching_cubes(d.astype("f4"), 0.0)
            # blok sınırındaki ortak köşeler iki blokta birebir aynı tam sayıya yuvarlansın
            N.append(np.round(v.astype(float) * ORTAK).astype(np.int64) + np.array(b) * blok * ORTAK)
            U.append(f + top)
            top += len(v)
        if ilerleme and sira % 200 == 0:
            ilerleme(sira / len(isler))
    nokta, ucgen = np.vstack(N), np.vstack(U)
    nokta, ters = np.unique(nokta, axis=0, return_inverse=True)
    ucgen = ters.ravel()[ucgen]
    nokta = nokta * (adim / ORTAK)
    ucgen = ucgen[(ucgen[:, 0] != ucgen[:, 1]) & (ucgen[:, 1] != ucgen[:, 2]) & (ucgen[:, 0] != ucgen[:, 2])]
    return nokta, ucgen, hac


def _tabandan(L, x):
    """Bloktaki en yakın galerinin tabanından yükseklik."""
    en, h = np.full(x.shape[:3], 1e9), np.full(x.shape[:3], 5.0)
    for q in L:
        if isinstance(q, Oda):
            u, k = np.maximum(q.alt - x[..., 2], x[..., 2] - q.ust), x[..., 2] - q.alt
            n = sh.points(x[:, :, 0, 0], x[:, :, 0, 1])
            u = np.maximum(u, sh.distance(n, q.poligon)[..., None])
        elif q[5]:
            u, k = _uzaklik(q, x), np.full(x.shape[:3], 5.0)
        else:
            d = q[1] - q[0]
            t = np.clip((x[..., :2] - q[0][:2]) @ d[:2] / (d[:2] @ d[:2]), 0, 1)
            u, k = _uzaklik(q, x), x[..., 2] - q[0][2] - t * d[2]
        s = u < en
        en, h = np.where(s, u, en), np.where(s, k, h)
    return h
