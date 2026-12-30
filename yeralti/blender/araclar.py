"""Yeraltı modelleri: blender -b --factory-startup -P yeralti/blender/araclar.py -- [ad ...] [--resim]

Ölçü metre, Z yukarı, araçların önü +Y. Çıktı data/yeralti/model/<ad>.js. Marka kopyası değildir; ölçüler
30 tonluk alçak kamyon, 10 tonluk yükleyici (LHD) ve iki kollu delici (jumbo) sınıfına göredir.
"""
import importlib.util, math, os, sys
sys.dont_write_bytecode = True
KOK = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
s = importlib.util.spec_from_file_location("ocak_araclar", os.path.join(KOK, "ocak", "blender", "araclar.py"))
A = importlib.util.module_from_spec(s)
s.loader.exec_module(A)
import bpy
import numpy as np
from ortak import ata, malzeme
kutu, levha, silindir, kiris, korkuluk, teker, dolu, ortak = A.kutu, A.levha, A.silindir, A.kiris, A.korkuluk, A.teker, A.dolu, A.ortak
ortak.CIKTI = os.path.join(KOK, "data", "yeralti", "model")
A.MAL |= {"beton": ((.42, .41, .39), .9, 0), "turuncu": ((.75, .22, .04), .5, 0), "yesil": ((.05, .35, .16), .5, 0)}


def far(x, y, z, yon=1, r=.11):
    silindir((x, y - yon * .08, z), (x, y, z), r + .03, "koyu", 12)
    silindir((x, y, z), (x, y + yon * .02, z), r, "far", 12)


def kapali_kabin(x, y, z, a, b, c):
    """Alçak, koruma çatılı kabin: köşe direkleri, camlar, koltuk gölgesi."""
    kutu(x, y, z, a, b, c * .42, "boya", .05)
    kutu(x, y, z + c * .42, a - .1, b - .1, c * .5, "cam", .02)
    for sx in (-1, 1):
        for sy in (-1, 1):
            kutu(x + sx * (a / 2 - .06), y + sy * (b / 2 - .06), z + c * .4, .12, .12, c * .55, "boya", .02)
    kutu(x, y, z + c * .92, a + .12, b + .16, .12, "boya", .04)


def kamyon():
    """10,2 x 3,0 x 2,75 m, belden kırma."""
    for x in (-1, 1):
        for y, r in ((3.0, .82), (-1.3, .82), (-3.2, .82)):
            teker(x * 1.18, y, r, .58, x)
    levha(-.95, .95, [(1.35, .75), (4.9, .85), (5.05, 1.25), (4.95, 1.75), (3.3, 1.95), (1.35, 1.9)], "boya", .05)      # motor
    kutu(0, 5.02, .62, 2.7, .28, .5, "koyu", .04)
    for i in range(6):
        kutu(-.1, 4.985, 1.12 + i * .1, 1.2, .06, .05, "koyu", 0)
    for x in (-1, 1):
        levha(x * 1.18 - .3, x * 1.18 + .3, [(2.0, 1.72), (3.95, 1.72), (4.1, 1.5), (4.15, 1.6), (3.98, 1.82), (1.95, 1.82)], "boya", .02)
        far(x * 1.05, 5.1, 1.42); far(x * .8, 5.1, 1.42)
        kiris((x * .7, 1.4, 1.0), (x * .45, .2, .95), .2, "koyu")
    kapali_kabin(-.85, 1.75, 1.05, 1.15, 1.35, 1.62)
    silindir((.9, 1.6, 1.9), (.9, 1.6, 2.35), .09, "celik")
    kutu(.75, 1.75, 1.5, .9, 1.0, .5, "koyu", .04)
    silindir((0, .7, .6), (0, .7, 1.4), .22, "celik")
    levha(-.45, .45, [(-4.2, .75), (.6, .75), (.6, 1.1), (-4.2, 1.1)], "koyu", .03)
    z = [(-5.0, 1.95), (-4.2, 1.42), (-.1, 1.42), (.62, 1.95), (.85, 2.45)]
    levha(-1.45, 1.45, z + [(y, q + .1) for y, q in reversed(z)], "kasa", 0)
    for x in (-1, 1):
        levha(x * 1.45 - .05, x * 1.45 + .05, [(-5.05, 1.9), (-4.2, 1.36), (-.05, 1.36), (.7, 1.92), (.95, 2.55), (-4.7, 2.3)], "kasa", .015)
        for y in (-3.8, -2.7, -1.6, -.5):
            kutu(x * 1.53, y, 1.4, .1, .12, .92, "kasa", .015)
    levha(-1.45, 1.45, [(.62, 1.9), (.78, 1.9), (1.0, 2.6), (.84, 2.6)], "kasa", 0)
    dolu(-1.36, 1.36, -4.5, .6, 2.05, .75, 5)
    for x in (-1, 1):
        kutu(x * 1.2, -4.45, 1.05, .3, .06, .14, "kirmizi", .01)


def yukleyici():
    """LHD: 9,6 x 2,6 x 2,4 m, kepçesi önde ve yerde."""
    for x in (-1, 1):
        for y in (1.75, -1.75):
            teker(x * .98, y, .8, .6, x)
    levha(-.9, .9, [(-4.7, .75), (-.6, .55), (-.6, 1.5), (-2.2, 1.68), (-4.75, 1.6), (-4.9, 1.2)], "boya", .06)
    kutu(0, -4.85, .6, 2.3, .22, .75, "koyu", .04)
    for x in (-1, 1):
        levha(x * .98 - .32, x * .98 + .32, [(-2.75, 1.62), (-.8, 1.62), (-.8, 1.72), (-2.8, 1.72)], "boya", .02)
        far(x * .7, -4.98, 1.4, -1); far(x * .75, .75, 1.72)
    kapali_kabin(-.75, -.75, .8, 1.0, 1.5, 1.55)
    silindir((0, -.05, .5), (0, -.05, 1.35), .2, "celik")
    levha(-.6, .6, [(.1, .6), (2.4, .55), (2.4, 1.0), (1.1, 1.55), (.1, 1.4)], "boya", .05)
    for x in (-.32, .32):
        levha(x - .1, x + .1, [(.7, 1.35), (1.6, 1.6), (3.0, .95), (3.25, .45), (3.05, .35), (2.6, .75), (1.5, 1.25), (.75, 1.05)], "boya", .03)
        silindir((x, .5, .95), (x, 1.9, 1.15), .08, "celik")
    kiris((0, 1.2, 1.7), (0, 3.0, 1.05), .16, "boya")
    c = [(4.95, .06), (3.5, .06), (3.12, .35), (3.05, .85), (3.3, 1.35)]                   # kepçe kesiti
    levha(-1.3, 1.3, c + [(y + .07, z + .06) for y, z in reversed(c)], "celik", 0)
    for x in (-1, 1):
        levha(x * 1.3 - .04, x * 1.3 + .04, [(4.9, .06), (3.5, .06), (3.1, .35), (3.05, .85), (3.3, 1.35), (3.75, 1.2)], "celik", .01)
    dolu(-1.22, 1.22, 3.25, 4.5, .35, .85, 8)
    kutu(-.75, -.75, 2.42, .16, .16, .14, "turuncu", .03)


def jumbo():
    """İki kollu galeri delicisi, ~13 m; kollar aynaya uzanmış."""
    for x in (-1, 1):
        for y in (.4, -3.0):
            teker(x * .95, y, .62, .42, x)
        kiris((x * 1.2, 1.7, .9), (x * 1.5, 1.9, .06), .16, "celik"); kutu(x * 1.5, 1.9, 0, .5, .5, .07, "celik", .02)
        kiris((x * 1.1, -4.6, .9), (x * 1.35, -4.7, .06), .16, "celik"); kutu(x * 1.35, -4.7, 0, .5, .5, .07, "celik", .02)
    levha(-.85, .85, [(-5.0, .6), (1.9, .55), (2.1, 1.0), (1.2, 1.25), (-1.0, 1.25), (-1.2, 1.75), (-4.95, 1.75), (-5.1, 1.2)], "boya", .05)
    kutu(.55, -3.0, 1.75, .8, 2.6, .35, "koyu", .04)
    silindir((-.5, -4.6, 1.15), (.5, -4.6, 1.15), .62, "koyu", 20)
    kapali_kabin(0, -.1, 1.2, 1.5, 1.3, 1.55)
    for x in (-1, 1):
        a, b, c = (x * .55, 1.9, 1.25), (x * 1.0, 4.4, 1.9 + .5 * (x > 0)), (x * 1.15, 5.2, 1.75 + .7 * (x > 0))
        kiris(a, b, .3, "boya"); kiris(b, c, .2, "celik")
        silindir((a[0], a[1], .85), ((a[0] + b[0]) / 2, 3.2, 1.45), .09, "celik")
        y1, y2, z = 3.7, 8.0, c[2] + .22
        kutu(c[0], (y1 + y2) / 2, z, .24, y2 - y1, .14, "celik", .02)
        kutu(c[0], 4.3, z + .14, .26, .85, .24, "boya", .03)
        silindir((c[0], 4.6, z + .26), (c[0], 8.15, z + .26), .03, "celik", 8)
        for q in np.linspace(0, 1, 6)[:-1]:
            silindir((x * (.4 + q * .4), 1.6 + q * 2.4, 1.5 + .35 * math.sin(q * 6)), (x * (.4 + (q + .2) * .4), 1.6 + (q + .2) * 2.4, 1.5 + .35 * math.sin((q + .2) * 6)), .05, "koyu", 6)
        far(x * .6, .62, 2.62); far(x * .8, 2.05, 1.1)


def siginak():
    """Kaçışta beklemek için taşınabilir çelik sığınak, 5,2 x 2,1 x 2,2 m; kapısı +Y ucunda."""
    kutu(0, 0, .15, 2.1, 5.2, 2.05, "turuncu", .06)
    for x in (-.8, .8):
        kutu(x, 0, 0, .25, 5.0, .16, "koyu", .02)
    for y in np.linspace(-2.2, 2.2, 7):
        kutu(0, y, .2, 2.2, .1, 2.02, "turuncu", .02)
    kutu(0, 2.62, .35, .95, .1, 1.7, "beyaz", .04)
    kutu(0, 2.68, 1.35, .3, .06, .3, "cam", .02)
    silindir((.32, 2.68, 1.1), (.32, 2.78, 1.1), .1, "celik")
    kutu(-.75, 2.63, 1.3, .32, .08, .5, "yesil", .01)
    for x in (-.6, .6):
        silindir((x, -2.7, .4), (x, -2.7, 1.8), .14, "yesil", 12)


def agiz():
    """Rampa ağzı koruması: çelik kemerler + oluklu sac, 5,5 x 5,8 m kesite göre. Tünel -Y'den +Y'ye girer; y=0 kaya yüzü."""
    W, H, r = 2.95, 6.05, 2.45
    p = [(-W, 0), (-W, H - r)] + [(-W + r - r * math.cos(a), H - r + r * math.sin(a)) for a in np.linspace(0, math.pi / 2, 7)[1:]]
    p += [(-x, z) for x, z in reversed(p)]
    for y in np.arange(-5, 5.1, 1.25):
        for a, b in zip(p, p[1:]):
            if a != b:
                kiris((a[0], y, a[1]), (b[0], y, b[1]), .2, "koyu")
    n = 40
    for a, b in zip(p, p[1:]):
        if a == b:
            continue
        d = np.array([b[0] - a[0], b[1] - a[1]]); d /= np.linalg.norm(d); q = np.array([-d[1], d[0]])
        v, f = [], []
        for i in range(n + 1):
            y, k = -5.2 + 10.4 * i / n, .13 + .035 * math.cos(i * math.pi)
            v += [(a[0] + q[0] * k, y, a[1] + q[1] * k), (b[0] + q[0] * k, y, b[1] + q[1] * k)]
        for i in range(n):
            f += [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2), (2 * i + 2, 2 * i + 3, 2 * i + 1, 2 * i)]
        A.mesh(v, f, "oluklu")
    for x in (-1, 1):
        kutu(x * (W + .2), 0, -.5, .7, 10.6, 1.1, "beton", .05)
        for y in (-7.5, -9.5):
            kutu(x * 3.3, y, -.2, .6, 1.8, 1.05, "beton", .08)
    kutu(0, -5.35, H + .25, 4.2, .12, .8, "yesil", .02)
    for x in (-1.6, 1.6):
        far(x, -5.45, H - .1, -1, .13)


def fan():
    """Hava kuyusu ağzında emici ana fan: beton bilezik, dirsek, gövde ve difüzör."""
    silindir((0, 0, -1), (0, 0, .8), 2.9, "beton", 28)
    silindir((0, 0, .8), (0, 0, 3.4), 2.1, "oluklu", 28)
    silindir((0, 0, 3.4), (0, 0, 3.7), 2.1, "oluklu", 28, .6)
    silindir((0, 0, 2.2), (0, 3.6, 2.2), 1.35, "oluklu", 24)
    silindir((0, 3.6, 2.2), (0, 6.4, 2.2), 1.6, "boya", 24)
    silindir((0, 6.4, 2.2), (0, 10.5, 2.6), 1.45, "oluklu", 24, 2.1)
    for y in (4.0, 6.0, 9.6):
        kutu(0, y, -.3, 2.4, .4, 1.3, "beton", .04)
    kutu(3.6, 4.5, 0, 2.4, 4.5, 2.6, "beyaz", .05)



def kacis():
    """Kaçış kuyusu ağzı: beton bilezik, korumalı merdiven kafesi ve levha."""
    kutu(0, 0, -.4, 3.4, 3.4, .75, "beton", .06)
    for x in (-1, 1):
        for y in (-1, 1):
            kutu(x * 1.1, y * 1.1, .3, .12, .12, 2.5, "yesil", .02)
    kutu(0, 0, 2.75, 2.7, 2.7, .1, "oluklu", .03)
    for x in (-.25, .25):
        silindir((x, .6, -1), (x, .6, 1.7), .03, "celik", 6)
    for z in np.arange(0, 1.7, .3):
        silindir((-.25, .6, z), (.25, .6, z), .02, "celik", 6)
    kutu(0, -1.18, 2.05, 1.6, .06, .6, "yesil", .01)


HEPSI = {"y_kamyon": kamyon, "y_yukleyici": yukleyici, "y_jumbo": jumbo, "y_siginak": siginak, "y_agiz": agiz, "y_fan": fan, "y_kacis": kacis}

if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    os.makedirs(ortak.CIKTI, exist_ok=True)
    for ad in [k for k in a if not k.startswith("--")] or HEPSI:
        ortak.temizle()
        HEPSI[ad]()
        bpy.context.view_layer.update()
        if "--resim" in a:
            ortak.onizle(os.path.join(ortak.CIKTI, ad + ".png"), hedef=(0, 1, 1.6), uzak=30 if ad in ("y_agiz", "y_fan") else 21, aci=(145, 18), w=640, h=420, ornek=10)
        else:
            ortak.disa_aktar(ad, ao_boy=1.4, ao_isin=8)
