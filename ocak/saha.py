"""Ocak modelinin çevresine gerçekçi maden sahası üretir: python ocak/saha.py → data/ocak/saha/

Ölçüler hep tasarımdan gelir; buradaki her şey görünüştür. Kaya kırıkları, dip döküntüsü, yol
seddesi, döküm sahası ve araziyi kaplayan renkler temsilidir. Renk paleti uydu görüntüsünden ölçülür.
"""
import time
import warnings
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np
import shapely as sh
from PIL import Image
from scipy import ndimage as nd
from scipy.spatial import cKDTree
import cizim, tarama

KOK = Path(__file__).parents[1] / "data/ocak"
CIKTI = KOK / "saha"
IC, IC_ADIM = (-30.0, -30.0, 621.0, 345.0), 0.5        # ocak ve hemen çevresi
DIS, DIS_ADIM = (-450.0, -450.0, 1050.0, 770.0), 1.5
ZEMIN = 320.0
HAVUZ = ThreadPoolExecutor(12)
U = {}                                                 # uzaklık alanları, main içinde dolar
SEV = np.tan(np.radians(36))                           # dökülmüş malzemenin duruş açısı

# Kamyon yolu: ocak tabanı → rampalar → ağız → döküm sahası (x, y, kot). Rampa noktaları çizimdeki yol uçlarının ortası.
YOL = np.array([[118, 200, 270], [101, 176, 270], [102, 146, 270], [117.3, 136.3, 270], [216.9, 150.4, 280], [314.6, 175.5, 290],
                [331.6, 177, 291.4], [348.5, 174.7, 293], [362.7, 169.5, 294.4], [416.9, 142.5, 300], [493.3, 75.7, 310],
                [568.5, 9.7, 320], [610, -27, 320], [655, -52, 320], [705, -48, 320], [738, -10, 320], [745, 40, 322], [748, 165, 332],
                [752, 200, 332], [775, 240, 332], [820, 262, 332]], float)
SERVIS = np.array([[655, -52, 320], [620, -110, 320], [560, -170, 320], [520, -215, 321.5]], float)
DOKUM = np.array([[772, 20], [900, 0], [990, 70], [1010, 250], [960, 400], [850, 440], [775, 380], [764, 200]], float)
TABAN_YOL = np.array([[222, 156, 280], [250, 178, 280], [300, 214, 280], [350, 238, 280], [392, 247, 280], [455, 236, 280]], float)
STOK = [(455, -262, 13, "koyu"), (408, -232, 10, "acik"), (500, -312, 11, "kizil"), (560, -300, 8, "koyu")]


def ornekle(d, yer, **k):
    """map_coordinates'in satırları çekirdeklere bölünmüş hâli."""
    yer = [np.asarray(q, "f4") for q in yer]
    if yer[0].size < 1e5:
        return nd.map_coordinates(d, yer, **k)
    parca = np.array_split(np.arange(yer[0].shape[0]), 24)
    return np.concatenate(list(HAVUZ.map(lambda p: nd.map_coordinates(d, [q[p[0]:p[-1] + 1] for q in yer], **k), parca)))


def gurultu(x, y, olcek, tohum, oktav=1):
    """Yumuşak rastgele alan, yaklaşık -1..1."""
    t, g = 0.0, 1.0
    for o in range(oktav):
        kafes = np.random.default_rng(tohum + o).uniform(-1, 1, (128, 128)).astype("f4")
        t = t + g * ornekle(kafes, [y / olcek * 2 ** o, x / olcek * 2 ** o], order=3, mode="grid-wrap")
        g *= .5
    return t * 1.3


def uzaklik(poligon):
    """Poligona işaretli uzaklık (içeride eksi) veren işlev; bütün saha için bir kez 1 m ızgarada hesaplanır."""
    X, Y = np.meshgrid(np.arange(DIS[0] - 5, DIS[2] + 6), np.arange(DIS[1] - 5, DIS[3] + 6))
    ic = sh.contains_xy(poligon, X, Y)
    a = nd.gaussian_filter((nd.distance_transform_edt(~ic) - nd.distance_transform_edt(ic)).astype("f4"), 1.2)     # piksel dişleri görünmesin
    return lambda x, y: ornekle(a, [y - DIS[1] + 5, x - DIS[0] + 5], order=1, mode="nearest")


def yigin(x, y, aralik, boy, tohum):
    """Kamyonla yan yana dökülmüş yığınlar."""
    r = np.random.default_rng(tohum)
    gx, gy = np.meshgrid(np.arange(x.min() - 9, x.max() + 9, aralik), np.arange(y.min() - 9, y.max() + 9, aralik))
    n = np.column_stack([gx.ravel(), gy.ravel()]) + r.uniform(-.25, .25, (gx.size, 2)) * aralik
    d, i = cKDTree(n).query(np.column_stack([x.ravel(), y.ravel()]), workers=-1)
    h = boy * r.uniform(.75, 1.15, len(n))[i]
    return np.maximum(0, h * (1 - (d / (aralik * .72)) ** 2)).reshape(x.shape), i.reshape(x.shape)


def blok(x, y, boy, tohum, yatik=1.0):
    """Kırık kaya blokları: her hücreye bir rastgele değer, kenarları keskin (-1..1)."""
    r = np.random.default_rng(tohum)
    gx, gy = np.meshgrid(np.arange(x.min() - 3 * boy, x.max() + 3 * boy, boy), np.arange(y.min() - 3 * boy, y.max() + 3 * boy, boy * yatik))
    n = np.column_stack([gx.ravel(), gy.ravel() / yatik]) + r.uniform(-.45, .45, (gx.size, 2)) * boy
    _, i = cKDTree(n).query(np.column_stack([x.ravel(), y.ravel() / yatik]), workers=-1)
    return r.uniform(-1, 1, (len(n), 2))[i].reshape(*x.shape, 2)


def yola_uzaklik(x, y, yol):
    """(uzaklık, yolun kotu, yanal konum, yol boyunca konum)"""
    en, kot, yan, boyu, bas = np.full(x.shape, 1e9), np.zeros(x.shape), np.zeros(x.shape), np.zeros(x.shape), 0.0
    for a, b in zip(yol[:-1], yol[1:]):
        v = b[:2] - a[:2]
        u = np.linalg.norm(v)
        t = np.clip(((x - a[0]) * v[0] + (y - a[1]) * v[1]) / u ** 2, 0, 1)
        dx, dy = x - a[0] - t * v[0], y - a[1] - t * v[1]
        d = np.hypot(dx, dy)
        k = d < en
        en = np.where(k, d, en)
        kot = np.where(k, a[2] + t * (b[2] - a[2]), kot)
        yan = np.where(k, (v[0] * dy - v[1] * dx) / u, yan)
        boyu = np.where(k, bas + t * u, boyu)
        bas += u
    return en, kot, yan, boyu


def palet():
    """Gerçek ocağın uydu görüntüsünden ortanca renkler (0-1, sRGB)."""
    g = np.asarray(Image.open(KOK / "uydu/ocak.jpg"), float) / 255
    al = lambda x, y, r=25: np.median(g[y - r:y + r, x - r:x + r].reshape(-1, 3), axis=0)
    return {"kizil": al(508, 983), "yol": al(1065, 520), "kum": al(1850, 720), "taban": al(1620, 2080),
            "kahve": al(1230, 700), "koyu": al(1950, 330)}


def cevre_kot(x, y):
    """Ocak dışındaki arazi: hafif dalgalı düzlük, yollar, döküm sahası, stoklar."""
    agiz = np.maximum(0, U["agiz"](x, y))
    dalga = 2.6 * gurultu(x, y, 260, 1, 2) + .25 * gurultu(x, y, 17, 5, 2)
    z = ZEMIN + dalga * np.clip((agiz - 14) / 90, 0, 1)
    # döküm: iki kat, kenarı dalgalı
    ic = -U["dokum"](x, y) + 5 * gurultu(x, y, 38, 21, 2) + .8 * gurultu(x, y, 5, 25, 2)
    dokum = ZEMIN + np.clip(ic * SEV, 0, 12) + np.clip((ic - 62) * SEV, 0, 12)
    h, hid = yigin(x, y, 7.5, 2.3, 7)
    ust = np.clip((ic - 62) * SEV - 12.5, 0, 2) / 2 + np.clip(ic * SEV - 14, 0, 2) / 2 * (ic < 50) * (gurultu(x, y, 90, 31) > .1)
    ust = np.clip(ust, 0, 1) * (np.hypot(x - 820, y - 262) > 34)
    dokum = dokum + h * ust
    for yol, en in ((YOL[11:], 14.0), (SERVIS, 11.0)):
        u, kot, _, _ = yola_uzaklik(x, y, yol)
        dolgu = kot - np.maximum(0, u - en) * SEV
        k = np.clip((en + 9 - u) / 9, 0, 1) * (kot < ZEMIN + 2.1)
        z = z * (1 - k) + kot * k
        z = np.maximum(z, dolgu)
        # yolun geçtiği yerde döküm kesilir
        dokum = np.where(u < en, np.minimum(dokum, kot), np.minimum(dokum, kot + np.maximum(0, u - en) * SEV * 1.4))
        if en > 12:
            sedde = 1.1 * np.exp(-((u - en + 1.2) / 1.0) ** 2) * (.8 + .3 * gurultu(x, y, 6, 9)) * (agiz > 6)
            z, dokum = z + sedde * (dokum < z + 1), dokum
    z = np.maximum(z, dokum)
    stok = np.full(x.shape, -1)
    for i, (sx, sy, b, _) in enumerate(STOK):
        k = ZEMIN + b - np.hypot(np.hypot(x - sx, (y - sy) * 1.12), 1.5) * SEV * (1 + .04 * gurultu(x, y, 9, 40 + i))
        stok = np.where(k > z, i, stok)
        z = np.maximum(z, k)
    pad = np.clip(1 - np.maximum(0, U["pad"](x, y) + 9 * gurultu(x, y, 45, 27, 2)) / 25, 0, 1)
    z = np.where(stok < 0, z * (1 - pad) + np.maximum(ZEMIN + .3, np.where(z > ZEMIN + 3, z, 0)) * pad, z)
    return z, {"dokum": (dokum > ZEMIN + .4) & (z <= dokum + .5), "yigin": hid, "yigin_var": ust > .3, "stok": stok, "pad": pad, "agiz": agiz}


def sure(ad, t=[time.time()]):
    print(f"  {ad}: {time.time() - t[0]:.0f} sn", flush=True)
    t[0] = time.time()


def ic_kot(o, x, y):
    """Ocağın içi: tasarım yüzeyi + yalnız görünüş için kaya ayrıntısı."""
    yol_u = np.maximum(0, U["yol"](x, y))            # rampa parçaları arasındaki küçük üçgenler de yol
    sakin = np.clip((yol_u - .5) / 6, .12, 1)                              # yol kenarı düzgün kalsın
    kirik = np.clip(gurultu(x, y, 34, 51), 0, 1) ** 2
    gen = (.75 + .9 * kirik) * sakin
    b1, b2, b3 = blok(x, y, 5.5, 61), blok(x, y, 2.6, 71), blok(x, y, 1.3, 81)
    dx, dy = (gen * (.55 * b1[..., i] + .55 * b2[..., i] + .4 * b3[..., i] + .45 * gurultu(x, y, 21, 91 + 7 * i, 2)) for i in (0, 1))
    tas = lambda a, b: tarama.yukseklik(o.nokta, o.ucgen, np.column_stack([a.ravel(), b.ravel()])).reshape(x.shape)
    ham = tas(x, y)
    # beş örneğin ortalaması: eğik kenarlarda ızgara dişleri oluşmasın
    with np.errstate(all="ignore"), warnings.catch_warnings():
        warnings.simplefilter("ignore")          # ocak dışında bütün örnekler boş
        z = np.nanmean([tas(x + dx + a, y + dy + b) for a, b in ((0, 0), (.3, .12), (-.12, .3), (-.3, -.12), (.12, -.3))], axis=0)
    ic = np.isfinite(ham)
    z = np.where(np.isfinite(z), z, ZEMIN)
    z = z

    sev = np.zeros(x.shape, bool)
    for g in o.ogeler:
        if g.tur == "sev":
            sev |= sh.contains_xy(g.poligon, x, y)
    # rampa yanları düz ve eğik: ızgara dişlerini yumuşat
    k = np.clip((7 - yol_u) / 2.5, 0, 1)
    z = z * (1 - k) + nd.gaussian_filter(z, 1.4) * k
    # yatay çatlaklar boyunca küçük basamaklar
    kat = (z + .9 * gurultu(x, y, 14, 95, 2) + .5 * b1[..., 0]) / 2.3
    z = z + np.where(sev, 1.5 * (np.clip((kat % 1) * 2.4 - .7, 0, 1) - kat % 1) * sakin, 0)
    d, (iy, ix) = nd.distance_transform_edt(~sev, return_indices=True)
    d *= IC_ADIM
    # en yakın şevin 2,5 m ötesi bizden yüksekse dipteyiz, alçaksa uçtayız
    gy, gx = np.mgrid[:x.shape[0], :x.shape[1]]
    vy, vx = iy - gy, ix - gx
    b = np.maximum(np.hypot(vx, vy), 1e-6)
    k = 2.5 / IC_ADIM / b
    oy = np.clip(np.round(iy + vy * k).astype(int), 0, x.shape[0] - 1)
    ox = np.clip(np.round(ix + vx * k).astype(int), 0, x.shape[1] - 1)
    ham0 = np.where(ic, ham, ZEMIN)
    duvar_ustte = ic & ~sev & (ham0[oy, ox] > ham0 + .5)
    kenarda = ic & ~sev & ~duvar_ustte
    dip_h = np.clip(.5 + 1.1 * gurultu(x, y, 13, 101, 2) + 1.6 * kirik, 0, 3)
    dokuntu = np.where(duvar_ustte, np.maximum(0, dip_h - d * SEV), 0) * np.clip(yol_u / 3, 0, 1)
    z = z + dokuntu * (1 + .35 * gurultu(x, y, 1.6, 111))
    # emniyet seddesi: yolun boşluğa bakan kenarı, basamak ucu ve ocak ağzı
    yolda = yol_u < .3
    z = z + np.where(kenarda & yolda, 1.15 * np.exp(-((d - 1.5) / .8) ** 2), 0)
    z = z + np.where(kenarda & ~yolda & (yol_u > 2), .55 * np.exp(-((d - 1.4) / .7) ** 2) * np.clip(.4 + gurultu(x, y, 11, 121), 0, 1), 0)
    agiz_u = np.maximum(0, U["agiz"](x, y))
    z = z + np.where(~ic & (np.hypot(x - 568.5, y - 9.7) > 17), 1.2 * np.exp(-((agiz_u - 3.2) / 1.0) ** 2) * (.8 + .3 * gurultu(x, y, 5, 131)), 0)
    # tabanlarda ince pürüz, kazı önünde patlatılmış yığın, su toplama çukuru
    duz = ic & ~sev & ~yolda
    puruz = (.16 * gurultu(x, y, 5, 141, 3) + .10 * np.abs(gurultu(x, y, 1.3, 151))) * np.clip(yol_u / 8, .15, 1)
    z = z + np.where(duz, puruz, 0)
    for (mx, my, a, b, h, don) in ((152, 228, 25, 11, 4.2, .35), (392, 268, 44, 10, 4.6, 0.0)):
        c, s = np.cos(don), np.sin(don)
        u, v = ((x - mx) * c + (y - my) * s) / a, (-(x - mx) * s + (y - my) * c) / b
        r = np.hypot(u, v)
        z = z + np.where(duz, np.clip(1.25 - 1.25 * r, 0, 1) * h * (1 + .22 * gurultu(x, y, 4, 161, 3)), 0)
    su = np.hypot((x - 84) / 17, (y - 160) / 11) + .16 * gurultu(x, y, 9, 171, 2)
    z = z - np.where(duz, np.clip((1.05 - su) * 3.2, 0, 1.6), 0)
    return z, {"ic": ic, "sev": sev, "yol_u": yol_u, "dokuntu": dokuntu, "d": d, "kenarda": kenarda, "agiz_u": agiz_u, "su": su, "kirik": kirik}


def golge(z, adim, menzil=55, yon=16):
    """Gökyüzünün ne kadarı görünüyor (1 açık, 0 kapalı)."""
    t = np.zeros(z.shape, "f4")
    P = 40
    zz = np.pad(z.astype("f4"), P + 24, mode="edge")
    Q = P + 24
    adimlar = np.unique(np.round(np.geomspace(1, menzil / adim, 9)).astype(int))
    for a in np.arange(yon) * 2 * np.pi / yon:
        ufuk = np.zeros(z.shape, "f4")
        for s in adimlar:
            i, j = int(round(np.sin(a) * s)), int(round(np.cos(a) * s))
            if abs(i) > Q or abs(j) > Q or (i == 0 and j == 0):
                continue
            k = zz[Q + i:Q + i + z.shape[0], Q + j:Q + j + z.shape[1]]
            ufuk = np.maximum(ufuk, (k - z) / (np.hypot(i, j) * adim))
        t += 1 - ufuk / np.sqrt(1 + ufuk ** 2)
    return t / yon


def tabaka(x, y, z, P):
    """Kaya rengi: üstte kızıl toprak, altta ayrışmış kum rengi, dipte taze koyu kaya; eğik damarlar."""
    kot = z + 3.2 * gurultu(x, y, 70, 201, 2) + .12 * (x * .55 - y * .3) * .15
    renk = np.zeros((*x.shape, 3))
    dur = [(268, P["taban"] * .92), (284, P["taban"] * 1.05), (293, P["koyu"] * .5 + P["kahve"] * .55), (302, P["kahve"] * .55 + P["yol"] * .42),
           (311, P["yol"] * .75 + P["kizil"] * .2), (316, P["kizil"] * .95), (324, P["kizil"] * 1.02)]
    for c in range(3):
        renk[..., c] = np.interp(kot, [d[0] for d in dur], [d[1][c] for d in dur])
    damar = gurultu(x * .8 + y * .55 + z * 1.4, x * .1 - y * .14, 11, 211, 3)
    renk *= (1 + .17 * damar)[..., None]
    pas = np.clip(gurultu(x + z * 1.2, y, 42, 221, 3) - .35, 0, 1) * np.clip((z - 276) / 12, 0, 1)
    return renk * (1 - pas[..., None] * .55) + P["kizil"] * 1.02 * pas[..., None] * .55


def kar(renk, hedef, k):
    return renk * (1 - k[..., None]) + np.asarray(hedef) * k[..., None]


def yol_boya(renk, x, y, u, yan, boyu, en, P):
    """Sıkışmış açık renkli yol, koyu (sulanmış) şeritler ve tekerlek izleri."""
    renk = kar(renk, P["yol"] * 1.03, np.clip((en + 1.5 - u) / 3, 0, 1) * .88)
    kivrim = yan + 1.1 * gurultu(boyu, yan * 0, 46, 301, 2)
    ic = np.clip((en - 1 - u) / 2, 0, 1)
    for serit in (-6, 6):
        renk = renk * (1 - (.20 * np.exp(-((kivrim - serit) / 3.1) ** 2) * ic * (.75 + .5 * gurultu(x, y, 30, 311)))[..., None])
        for t in (-2.1, 2.1):
            iz = np.exp(-((kivrim - serit - t + .5 * gurultu(boyu, yan * 0 + serit, 19, 321)) / .55) ** 2)
            renk = renk * (1 - (.17 * iz * ic * np.clip(.7 + gurultu(boyu, yan, 23, 331), 0, 1.3))[..., None])
    return renk


def ic_renk(x, y, z, m, P):
    r = tabaka(x, y, z, P)
    # düzlükler tozla açılır, basamak ucunda açık renkli döküntü şeritleri
    duz = m["ic"] & ~m["sev"]
    toz = np.where(duz, .34 + .20 * gurultu(x, y, 24, 401, 3), 0)
    r = kar(r, P["kum"] * .9, np.clip(toz, 0, .6))
    akma = np.clip(gurultu(x * 1.0, y * 1.0, 3.2, 411, 2) - .1, 0, 1) * m["sev"] * .38
    r = kar(r, P["kum"], akma)
    r = r * (1 - (.22 * np.clip(m["dokuntu"], 0, 1))[..., None] * (1 + gurultu(x, y, 2, 421)[..., None]))
    beyaz = np.clip(gurultu(x, y, 9, 431, 4) - .95, 0, .35) * duz
    r = kar(r, [.78, .75, .70], beyaz)
    # tabanda kamyonların dolaştığı yerler
    u, _, yan, boyu = yola_uzaklik(x, y, TABAN_YOL)
    k = (duz & (z < 284) & (z > 276) & (u < 13))
    r = np.where(k[..., None], yol_boya(r, x, y, u + 2, yan, boyu, 11, P) * .5 + r * .5, r)
    u, _, yan, boyu = yola_uzaklik(x, y, YOL)
    for g_u, yy in ((m["yol_u"], YOL),):
        r = np.where((m["ic"] & (g_u < 1.2))[..., None], yol_boya(r, x, y, np.maximum(0, g_u * 11), yan, boyu, 11, P), r)
    alt = m["ic"] & (z < 272) & (m["yol_u"] >= 1.2)
    r = np.where(alt[..., None], yol_boya(r, x, y, u + 2, yan, boyu, 10, P) * .4 + r * .6, r)
    islak = np.clip((1.55 - m["su"]) * 2, 0, 1) * duz
    r = r * (1 - .45 * islak[..., None])
    return r


def cevre_resmi():
    """Uydu görüntüsü; içindeki kamp ve platform, yandaki çalılıkla kapatılır."""
    g = np.asarray(Image.open(KOK / "uydu/cevre.jpg"), "f4").copy()
    for x0, y0, x1, y1, kx, ky in ((790, 185, 1090, 432, 300, 0), (1070, 175, 1360, 350, 650, 160)):
        x0, y0, x1, y1 = (2 * q for q in (x0, y0, x1, y1))
        m = np.zeros(g.shape[:2], "f4")
        m[y0:y1, x0:x1] = 1
        m = np.clip(nd.gaussian_filter(m, 14) * 1.6 - .3, 0, 1)[..., None]
        g = g * (1 - m) + np.roll(g, (2 * ky, 2 * kx), (0, 1)) * m
    return Image.fromarray(g.astype("u1"))


def dis_renk(x, y, z, m, P):
    """Uydu görüntüsü + maden elinin değdiği yerler."""
    g = np.asarray(cevre_resmi(), "f4")[::-1] / 255
    yer = [(y - DIS[1]) / (DIS[3] - DIS[1]) * (g.shape[0] - 1), (x - DIS[0]) / (DIS[2] - DIS[0]) * (g.shape[1] - 1)]
    r = np.stack([ornekle(g[..., c], yer, order=1, mode="nearest") for c in range(3)], -1) * 1.12
    acik = np.clip(1 - (m["agiz"] - 26 - 16 * gurultu(x, y, 55, 601, 3)) / 9, 0, 1)
    acik = np.maximum(acik, np.clip(m["pad"] * 2 + .3 * gurultu(x, y, 20, 611), 0, 1))
    alan = np.maximum(0, U["alan"](x, y))
    acik = np.maximum(acik, np.clip(1 - (alan - 8 * gurultu(x, y, 30, 621)) / 8, 0, 1))
    r = kar(r, P["kizil"], acik * .93) * (1 + (acik * .13 * gurultu(x, y, 14, 631, 3))[..., None])
    kaya = tabaka(x, y, 280 + 34 * (.5 + .5 * gurultu(x, y, 120, 641, 2)), P)
    ton = np.random.default_rng(9).uniform(.8, 1.18, m["yigin"].max() + 1)[m["yigin"]]
    r = np.where(m["dokum"][..., None], kaya * np.where(m["yigin_var"], ton, 1)[..., None] * 1.05, r)
    for i, (_, _, _, ad) in enumerate(STOK):
        r = np.where((m["stok"] == i)[..., None], {"koyu": P["koyu"], "acik": P["kum"], "kizil": P["kizil"]}[ad] * (1 + .1 * gurultu(x, y, 4, 650, 2))[..., None], r)
    for yol, en in ((YOL[11:], 14.0), (SERVIS, 11.0)):
        u, _, yan, boyu = yola_uzaklik(x, y, yol)
        r = np.where(((u < en + 2) & (m["stok"] < 0))[..., None], yol_boya(r, x, y, u, yan, boyu, en, P), r)
    return r, acik


def izgara(kutu, adim):
    x0, y0, x1, y1 = kutu
    return np.meshgrid(np.arange(x0, x1 + adim / 2, adim), np.arange(y0, y1 + adim / 2, adim))


def yaz(ad, r, kalite=90):
    """Satırlar güneyden kuzeye; resim kuzeyi yukarıda saklanır."""
    Image.fromarray((np.clip(r, 0, 1) * 255).astype("u1")[::-1]).save(CIKTI / ad, quality=kalite, subsampling=0)


def main():
    global SINIR
    CIKTI.mkdir(parents=True, exist_ok=True)
    o = cizim.kur(cizim.oku(KOK / "kaynak/playpit2023.dxf")[0])
    SINIR = o.sinir
    P = palet()
    print({k: (v * 255).round().astype(int).tolist() for k, v in P.items()})

    for ad, p in {"agiz": SINIR, "yol": sh.union_all([g.poligon for g in o.ogeler if g.tur == "yol"]).buffer(7).buffer(-7), "dokum": sh.Polygon(DOKUM), "pad": sh.box(395, -330, 640, -200), "alan": sh.box(-235, 60, -90, 235)}.items():
        U[ad] = uzaklik(p)

    x, y = izgara(IC, IC_ADIM)
    zi, m = ic_kot(o, x, y)
    zd, md = cevre_kot(x, y)
    zi = np.where(m["ic"], zi, zd + zi - ZEMIN)
    sure("ocak içi")
    dx, dy = izgara(DIS, DIS_ADIM)
    zo, mo = cevre_kot(dx, dy)

    # ne kadar oynadık? tasarımla fark, ocak içinde
    ham = tarama.yukseklik(o.nokta, o.ucgen, np.column_stack([x.ravel(), y.ravel()])).reshape(x.shape)
    fark = np.abs(zi - ham)[m["ic"] & ~m["sev"]]
    print("düzlüklerde süslemenin tasarımdan sapması: ortanca %.2f m, %%95 %.2f m" % (np.median(fark), np.percentile(fark, 95)))

    ao = golge(zi, IC_ADIM)
    kb = [nd.zoom(q.astype("f4"), 2, order=1) for q in (x, y, zi)]
    mb = {k: (nd.zoom(v.astype("f4"), 2, order=1) > .5) if v.dtype == bool else nd.zoom(v.astype("f4"), 2, order=1) for k, v in m.items()}
    _, mk = cevre_kot(kb[0], kb[1])
    disi, _ = dis_renk(*kb, mk, P)
    yaz("ic_renk.jpg", np.where(mb["ic"][..., None], ic_renk(*kb, mb, P), disi))
    sert = np.clip(1.2 - m["yol_u"], 0, 1) * m["ic"]
    u, *_ = yola_uzaklik(x, y, YOL[11:])
    sert = np.maximum(sert, np.clip((15 - u) / 2, 0, 1) * ~m["ic"])
    gevsek = np.clip(m["dokuntu"] * 1.5 + (~m["ic"]) * .15, 0, 1)
    yaz("ic_maske.jpg", np.stack([sert, gevsek, ao], -1), 88)

    sure("ocak rengi")
    bx, by = izgara(DIS, 0.75)
    bz, bm = cevre_kot(bx, by)
    r, acik = dis_renk(bx, by, bz, bm, P)
    yaz("dis_renk.jpg", r, 88)
    ao_d = golge(zo, DIS_ADIM)
    np.savez_compressed(CIKTI / "saha.npz", ic=zi.astype("f4"), dis=zo.astype("f4"), ao_dis=ao_d, tasarim=ham.astype("f4"),
                        acik=acik[::4, ::4].astype("f4"), dokum=bm["dokum"][::4, ::4], stok=bm["stok"][::4, ::4], dokuntu=m["dokuntu"].astype("f4"),
                        icinde=m["ic"], sev=m["sev"], yol_u=m["yol_u"].astype("f4"))
    sure("çevre")
    # kuşbakışı önizleme
    gy, gx = np.gradient(zo, DIS_ADIM)
    isik = np.clip((.55 + (gx * .6 - gy * .45)) / np.sqrt(1 + gx ** 2 + gy ** 2), .1, 1.3)
    k = np.asarray(Image.open(CIKTI / "dis_renk.jpg").resize((zo.shape[1], zo.shape[0])), float) / 255 * isik[::-1][..., None] * 1.6
    s = 1 / DIS_ADIM
    gy, gx = np.gradient(zi, IC_ADIM)
    isik = np.clip((.55 + (gx * .6 - gy * .45)) / np.sqrt(1 + gx ** 2 + gy ** 2), .05, 1.3) * (.35 + .65 * ao)
    c = np.asarray(Image.open(CIKTI / "ic_renk.jpg").resize((x.shape[1], x.shape[0])), float) / 255 * isik[::-1][..., None] * 1.6
    Image.fromarray((np.clip(c, 0, 1) * 255).astype("u1")).save(CIKTI / "onizle_ic.png")
    c = Image.fromarray((np.clip(c, 0, 1) * 255).astype("u1")).resize((int((IC[2] - IC[0]) * s), int((IC[3] - IC[1]) * s)))
    k = Image.fromarray((np.clip(k, 0, 1) * 255).astype("u1"))
    k.paste(c, (int((IC[0] - DIS[0]) * s), int((DIS[3] - IC[3]) * s)))
    k.save(CIKTI / "onizle.png")
    yaz("uzak.jpg", np.asarray(cevre_resmi().resize((1500, 1220), Image.Resampling.LANCZOS), float)[::-1] / 255, 82)


if __name__ == "__main__":
    main()
