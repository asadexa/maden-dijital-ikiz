"""Saha modelleri: blender -b -P ocak/blender/araclar.py -- [ad ...] [--resim]

Ölçü metre, Z yukarı, araçların önü +Y. Çıktı data/ocak/model/<ad>.js (film/blender/ortak.py biçimi).
Belirli bir markanın kopyası değildir; ölçüler 100 tonluk kamyon ve 120 tonluk ekskavatör sınıfına göredir.
"""
import math, os, sys
sys.dont_write_bytecode = True
BURASI = os.path.dirname(os.path.abspath(__file__))
KOK = os.path.join(BURASI, "..", "..")
sys.path.insert(0, os.path.join(KOK, "film", "blender"))
import bpy
import bmesh
import numpy as np
from mathutils import Vector, noise
import ortak
from ortak import malzeme, ata, pah
ortak.CIKTI = os.path.join(KOK, "data", "ocak", "model")

MAL = {"boya": ((.80, .46, .05), .5, 0), "beyaz": ((.78, .77, .73), .5, 0), "koyu": ((.07, .075, .08), .6, .2), "celik": ((.33, .33, .32), .45, .7),
       "lastik": ((.028, .028, .03), .9, 0), "cam": ((.03, .05, .06), .08, .3), "kasa": ((.52, .33, .08), .65, .1), "yuk": ((.30, .28, .26), .95, 0),
       "far": ((1, .93, .75), .2, 0), "kirmizi": ((.55, .05, .03), .5, 0), "oluklu": ((.62, .64, .63), .55, .4), "bant": ((.05, .05, .05), .9, 0),
       "yaprak": ((.16, .19, .10), .95, 0), "dal": ((.20, .14, .10), .95, 0), "tas": ((.5, .48, .45), .95, 0)}


def mesh(v, f, m, w=0):
    d = bpy.data.meshes.new(m)
    d.from_pydata([tuple(p) for p in v], [], f)
    d.update()
    o = bpy.data.objects.new(m, d)
    bpy.context.collection.objects.link(o)
    ata(o, malzeme(m, *MAL[m]))
    return pah(o, w, 1) if w else o


def kutu(x, y, z, a, b, c, m="boya", w=.03, don=None):
    """Merkez x, y; taban z."""
    a, b = a / 2, b / 2
    o = mesh([(sx * a, sy * b, k) for k in (0, c) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))],
             [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], m, min(w, a * .4, b * .4, c * .3))
    o.location = (x, y, z)
    if don:
        o.rotation_euler = don
    return o


def levha(x1, x2, yz, m="boya", w=.03):
    """yz düzleminde kesit, x boyunca kalınlık."""
    n = len(yz)
    if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(yz, yz[1:] + yz[:1])) < 0:
        yz = yz[::-1]
    return mesh([(x, y, z) for x in (x1, x2) for y, z in yz],
                [tuple(reversed(range(n))), tuple(range(n, 2 * n))] + [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)], m, w)


def silindir(a, b, r, m="celik", n=14, r2=None, w=0):
    a, b = Vector(a), Vector(b)
    h, r2 = (b - a).length / 2, r if r2 is None else r2
    v = [(q * math.cos(math.tau * i / n), q * math.sin(math.tau * i / n), z) for z, q in ((-h, r), (h, r2)) for i in range(n)]
    o = mesh(v, [tuple(reversed(range(n))), tuple(range(n, 2 * n))] + [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)], m, w)
    for p in list(o.data.polygons)[2:]:
        p.use_smooth = True
    o.location = (a + b) / 2
    o.rotation_euler = (b - a).to_track_quat("Z", "Y").to_euler()
    return o


def kiris(a, b, g, m="celik"):
    a, b = Vector(a), Vector(b)
    o = kutu(0, 0, 0, g, g, (b - a).length, m, 0)
    for v in o.data.vertices:
        v.co.z -= (b - a).length / 2
    o.location = (a + b) / 2
    o.rotation_euler = (b - a).to_track_quat("Z", "Y").to_euler()
    return o


def korkuluk(noktalar, h=1.0, m="koyu", g=.05):
    for a, b in zip(noktalar[:-1], noktalar[1:]):
        for k in (h, h * .5):
            silindir((a[0], a[1], a[2] + k), (b[0], b[1], b[2] + k), g / 2, m, 5)
    for p in noktalar:
        silindir(p, (p[0], p[1], p[2] + h), g / 2, m, 5)


def teker(x, y, r, g, yan):
    """Kaya lastiği: yanaklı kesit, derin tırnaklar, jant."""
    n = 40
    kesit = [(-g / 2, r * .56), (-g / 2, r * .86), (-g * .40, r * .97), (g * .40, r * .97), (g / 2, r * .86), (g / 2, r * .56)]
    k = len(kesit)
    v = [(x + a, y + q * math.sin(math.tau * i / n), r + q * math.cos(math.tau * i / n)) for i in range(n) for a, q in kesit]
    o = mesh(v, [(i * k + j, ((i + 1) % n) * k + j, ((i + 1) % n) * k + j + 1, i * k + j + 1) for i in range(n) for j in range(k - 1)], "lastik")
    for p in o.data.polygons:
        p.use_smooth = True
    for i in range(26):
        a = math.tau * i / 26
        for s in (-1, 1):
            b = a + s * .06
            t = kutu(0, 0, 0, g * .42, r * .13, r * .055, "lastik", 0)
            t.location = (x + s * g * .25, y + r * .955 * math.sin(b), r + r * .955 * math.cos(b))
            t.rotation_euler = (-b, 0, s * .25)
    silindir((x - g * .3, y, r), (x + g * .32 * yan, y, r), r * .57, "boya", 24)
    silindir((x + g * .32 * yan, y, r), (x + g * .46 * yan, y, r), r * .27, "boya", 16)
    for i in range(10):
        a = math.tau * i / 10
        silindir((x + g * .32 * yan, y + r * .42 * math.sin(a), r + r * .42 * math.cos(a)), (x + g * .37 * yan, y + r * .42 * math.sin(a), r + r * .42 * math.cos(a)), r * .03, "celik", 6)


def palet(x, y1, y2, h, g):
    """Palet: yuvarlak uçlu gövde, pabuçlar, makaralar."""
    r = h / 2
    yol = [(y1 + r - r * math.sin(a), r - r * math.cos(a)) for a in np.linspace(0, math.pi, 9)] + \
          [(y2 - r + r * math.sin(a), r + r * math.cos(a)) for a in np.linspace(0, math.pi, 9)]
    levha(x - g * .36, x + g * .36, [(y1 + r + (y - y1 - r) * .97, r + (z - r) * .82) for y, z in yol], "koyu", 0)
    p = yol + yol[:1]
    L = np.r_[0, np.cumsum([math.dist(a, b) for a, b in zip(p[:-1], p[1:])])]
    for s in np.arange(0, L[-1], .34):
        i = min(np.searchsorted(L, s, "right") - 1, len(p) - 2)
        t = (s - L[i]) / (L[i + 1] - L[i])
        y, z = (p[i][k] + t * (p[i + 1][k] - p[i][k]) for k in (0, 1))
        a = math.atan2(p[i + 1][1] - p[i][1], p[i + 1][0] - p[i][0])
        o = kutu(0, 0, -.05, g, .30, .10, "celik", 0)
        o.location, o.rotation_euler = (x, y, z), (a, 0, 0)
    for y in np.linspace(y1 + r * 1.9, y2 - r * 1.9, 6):
        silindir((x - g * .42, y, r * .62), (x + g * .42, y, r * .62), r * .34, "koyu", 12)


def kabin(x, y, z, a, b, c, m="boya"):
    kutu(x, y, z, a, b, c * .36, m)
    kutu(x, y, z + c * .36, a * .95, b * .95, c * .52, "cam", .02)
    for sx in (-1, 1):
        for sy in (-1, 1):
            kutu(x + sx * a * .46, y + sy * b * .46, z + c * .3, a * .09, b * .09, c * .62, m, .01)
    kutu(x, y, z + c * .88, a * 1.08, b * 1.1, c * .12, m)


def dolu(x1, x2, y1, y2, z, h, tohum=0, m="yuk"):
    """Kasadaki kaya yığını."""
    n = 17
    v = []
    for j in range(n):
        for i in range(n):
            u, w = i / (n - 1) * 2 - 1, j / (n - 1) * 2 - 1
            t = max(0, 1 - max(abs(u), abs(w)) ** 2.6)
            v.append((x1 + (u + 1) / 2 * (x2 - x1), y1 + (w + 1) / 2 * (y2 - y1), z + h * t + .32 * t * noise.noise(Vector((u * 4, w * 4, tohum))) + .22 * t * noise.noise(Vector((u * 11, w * 11, tohum)))))
    return mesh(v, [(j * n + i, j * n + i + 1, j * n + n + i + 1, j * n + n + i) for j in range(n - 1) for i in range(n - 1)], m)


# --- modeller ---
def sasi():
    for x in (-.75, .75):
        kutu(x, -.3, 1.15, .42, 8.6, .75, "koyu")
    for y, r, g in ((2.75, 1.38, .82),):
        for s in (-1, 1):
            teker(s * 2.08, y, r, g, s)
    for s in (-1, 1):
        teker(s * 2.22, -1.95, 1.38, .76, s)
        teker(s * 1.36, -1.95, 1.38, .76, s)
    silindir((-2, -1.95, 1.38), (2, -1.95, 1.38), .5, "koyu", 14)
    silindir((-1.8, 2.75, 1.38), (1.8, 2.75, 1.38), .24, "koyu", 10)
    levha(-1.15, 1.15, [(2.0, 1.5), (4.62, 1.5), (4.72, 1.75), (4.62, 3.02), (2.0, 3.02)], "boya", .06)
    kutu(0, 4.68, 1.72, 1.9, .10, 1.2, "koyu")
    for i in range(9):
        kutu(-.84 + i * .21, 4.75, 1.78, .05, .06, 1.08, "celik", 0)
    kutu(0, 4.62, .98, 4.2, .34, .52, "boya", .06)
    for s in (-1, 1):
        for k in (0, .36):
            kutu(s * (1.42 + k), 4.80, 1.12, .28, .06, .24, "far", .01)
        levha(s * 2.05 - .62, s * 2.05 + .62, [(1.05, 2.72), (1.35, 3.02), (4.55, 3.02), (4.7, 2.75), (4.55, 2.9), (1.4, 2.9)], "boya", .02)
        silindir((s * .95, .2, 1.5), (s * .95, -.5, 2.85), .17, "celik", 10)
        kutu(s * 1.75, .65, 1.25, .95, 1.6, 1.15, "koyu", .1)
    kutu(0, 3.35, 3.02, 5.3, 2.75, .12, "koyu", .02)
    kabin(-1.45, 3.05, 3.14, 1.75, 1.75, 1.75)
    kutu(1.5, 3.1, 3.14, 1.5, 1.5, 1.05, "boya", .06)
    silindir((.35, 2.3, 3.1), (.35, 2.3, 4.3), .11, "koyu", 10)
    korkuluk([(-2.6, 2.0, 3.14), (-2.6, 4.68, 3.14), (-.9, 4.68, 3.14), (.9, 4.68, 3.14), (2.6, 4.68, 3.14), (2.6, 2.0, 3.14)])
    for s in (-1, 1):       # merdiven
        for k in range(7):
            kutu(s * 1.15, 4.92 - k * .02, 1.05 + k * .3, .62, .1, .05, "koyu", 0)
        for q in (-.32, .32):
            silindir((s * 1.15 + q, 4.95, .9), (s * 1.15 + q, 4.78, 3.9), .03, "koyu", 5)


def kamyon():
    sasi()
    g = 2.72
    zemin = [(-4.55, 3.42), (-3.9, 3.0), (.55, 2.9), (1.55, 3.05), (2.05, 4.75)]      # lastiklerin (2,76 m) üstünde
    levha(-g, g, zemin + [(y, z + .12) if i < 4 else (y - .14, z) for i, (y, z) in reversed(list(enumerate(zemin)))], "kasa", 0)
    for s in (-1, 1):
        levha(s * g - .07, s * g + .07, [(-4.6, 3.35), (-3.9, 2.93), (.6, 2.83), (1.6, 2.98), (2.15, 4.85), (-4.2, 4.35)], "kasa", .02)
        kutu(s * g, -1.05, 4.38, .26, 6.5, .2, "kasa", .03, (math.radians(4.4), 0, 0))
        for i, y in enumerate(np.linspace(-3.6, 1.2, 7)):
            kutu(s * (g + .14), y, 2.9, .18, .17, 1.5, "kasa", .02)
    levha(-2.75, 2.75, [(1.95, 4.72), (4.75, 5.12), (4.75, 5.26), (1.9, 4.9)], "kasa", .02)       # kabin siperi
    for x in np.linspace(-2.3, 2.3, 6):
        levha(x - .07, x + .07, [(2.1, 4.74), (4.6, 5.10), (4.6, 4.98), (2.1, 4.5)], "kasa", 0)
    dolu(-2.6, 2.6, -4.1, 1.85, 3.9, 1.65, 3)


def tanker():
    sasi()
    silindir((0, -4.3, 3.35), (0, 1.7, 3.35), 1.55, "beyaz", 26)
    for y in (-3.6, -1.3, 1.0):
        silindir((0, y - .06, 3.35), (0, y + .06, 3.35), 1.6, "koyu", 26)
        kutu(0, y, 1.7, 2.2, .3, .7, "koyu")
    kutu(0, -1.3, 4.86, .9, 5.2, .08, "koyu", 0)
    korkuluk([(-.5, -3.8, 4.92), (-.5, 1.2, 4.92)], .7)
    for x in (-1.5, 0, 1.5):
        kutu(x, -4.6, 1.5, .4, .3, .3, "koyu")


def eks_alt():
    for s in (-1, 1):
        palet(s * 2.15, -3.3, 3.3, 1.35, .82)
    kutu(0, 0, .75, 3.6, 2.6, .62, "koyu", .1)
    silindir((0, 0, 1.3), (0, 0, 1.75), 1.45, "koyu", 28)


def eks_ust():
    """Dönen üst gövde ve bom; sıfır noktası dönme ekseni."""
    kutu(0, -1.1, 1.75, 4.6, 6.2, .42, "koyu", .06)
    levha(-2.3, 2.3, [(-4.9, 2.1), (-1.2, 2.1), (-1.2, 4.05), (-4.6, 4.05), (-5.0, 3.6)], "boya", .12)
    kutu(0, -4.95, 1.8, 4.7, .8, 1.6, "koyu", .18)
    kutu(1.6, .5, 2.15, 1.35, 3.0, 1.35, "boya", .08)
    kabin(-1.55, 1.05, 2.45, 1.45, 2.3, 2.35)
    kutu(-1.55, 1.0, 2.15, 1.5, 2.4, .3, "koyu")
    for i in range(7):
        kutu(2.33, -4.3 + i * .42, 2.5, .05, .28, 1.1, "koyu", 0)
    silindir((.9, -3.4, 4.0), (.9, -3.4, 4.9), .14, "koyu", 10)
    korkuluk([(-2.2, -1.3, 4.05), (-2.2, -4.5, 4.05), (2.2, -4.5, 4.05), (2.2, -1.3, 4.05)], .9)
    A, B, C, D = (1.55, 2.75), (5.3, 7.1), (8.9, 6.1), (8.0, 1.9)          # bom dibi, dirsek, bom ucu, kol ucu
    levha(-.42, .42, [(1.2, 2.5), (1.9, 2.5), (5.75, 6.1), (9.05, 5.85), (9.1, 6.35), (5.3, 7.55), (4.75, 7.35)], "boya", .05)
    levha(-.33, .33, [(8.55, 6.0), (9.05, 7.7), (9.55, 7.5), (9.35, 5.7), (8.3, 1.75), (7.8, 1.8)], "boya", .05)
    for s in (-1, 1):
        silindir((s * .62, 2.5, 2.5), (s * .62, 3.6, 4.0), .19, "celik", 12)
        silindir((s * .62, 3.6, 4.0), (s * .62, 4.7, 5.6), .11, "celik", 10)
    silindir((0, 5.6, 7.65), (0, 7.5, 7.95), .17, "celik", 12)
    silindir((0, 7.5, 7.95), (0, 9.2, 7.65), .10, "celik", 10)
    silindir((0, 9.75, 6.3), (0, 9.2, 4.0), .14, "celik", 10)
    silindir((0, 9.2, 4.0), (0, 8.75, 2.4), .08, "celik", 8)
    kepce = [(8.5, 2.1), (7.55, 2.0), (6.55, 1.25), (6.25, .3), (6.75, -.45), (7.7, -.75), (8.0, -.55)]
    for s in (-1, 1):
        levha(s * 1.2 - .06, s * 1.2 + .06, kepce, "celik", .02)
    for (y1, z1), (y2, z2) in zip(kepce[1:-1], kepce[2:]):
        levha(-1.2, 1.2, [(y1, z1), (y2, z2), (y2 + .08, z2 + .1), (y1 + .1, z1 - .02)], "celik", 0)
    for i in range(5):
        kutu(-1 + i * .5, 8.2, -.72, .2, .6, .16, "koyu", .03)
    dolu(-1.1, 1.1, 6.6, 8.3, .55, .75, 8)


def delici():
    for s in (-1, 1):
        palet(s * 1.75, -2.9, 2.9, 1.15, .65)
    kutu(0, -.5, 1.15, 3.4, 8.2, .5, "koyu", .06)
    kutu(.2, -2.6, 1.65, 3.0, 3.8, 2.0, "boya", .1)
    for i in range(6):
        kutu(1.73, -4.1 + i * .55, 1.95, .05, .35, 1.3, "koyu", 0)
    kabin(-1.0, 2.3, 1.65, 1.4, 1.9, 2.3)
    for s in (-1, 1):
        for y in (-4.2, 4.0):
            silindir((s * 1.5, y, .1), (s * 1.5, y, 2.4), .16, "celik", 10)
            silindir((s * 1.5, y, 0), (s * 1.5, y, .14), .45, "koyu", 12)
    a, h = .48, 14.5                    # kafes kule
    for sx in (-1, 1):
        for sy in (-1, 1):
            kiris((.9 + sx * a, 3.9 + sy * a, .7), (.9 + sx * a, 3.9 + sy * a, h), .13, "boya")
    for i in range(9):
        z, dz = .8 + i * 1.5, 1.5
        for sy in (-1, 1):
            kiris((.9 - a, 3.9 + sy * a, z), (.9 + a, 3.9 + sy * a, z + dz), .07, "boya")
        for sx in (-1, 1):
            kiris((.9 + sx * a, 3.9 - a, z), (.9 + sx * a, 3.9 + a, z + dz), .07, "boya")
    kutu(.9, 3.9, h, 1.25, 1.25, .5, "boya", .04)
    silindir((.9, 3.9, 0), (.9, 3.9, 9.5), .13, "celik", 10)
    kutu(.9, 3.9, 9.3, .7, .7, 1.1, "koyu", .05)
    kiris((.9, .6, 3.4), (.9, 3.5, 8.0), .2, "celik")
    kutu(.9, 3.9, .15, 1.7, 1.4, .8, "lastik", .02)


def dozer():
    for s in (-1, 1):
        palet(s * 1.35, -2.4, 2.3, 1.45, .7)
    levha(-1.0, 1.0, [(-2.3, .8), (2.4, .8), (2.6, 1.2), (2.5, 2.35), (.4, 2.5), (.4, 2.0), (-2.3, 2.0)], "boya", .08)
    kutu(0, 2.58, 1.1, 1.6, .1, 1.1, "koyu")
    kabin(0, -.5, 2.0, 1.9, 1.7, 1.75)
    silindir((.5, 1.4, 2.4), (.5, 1.4, 3.5), .09, "koyu", 8)
    kesit = [(3.5 + .32 * math.cos(a), 1.0 + 1.05 * math.sin(a)) for a in np.linspace(-1.35, 1.35, 7)]
    for (y1, z1), (y2, z2) in zip(kesit[:-1], kesit[1:]):
        levha(-2.4, 2.4, [(4.05 - (y1 - 3.5), z1), (4.05 - (y2 - 3.5), z2), (3.93 - (y2 - 3.5), z2), (3.93 - (y1 - 3.5), z1)], "boya", 0)
    for s in (-1, 1):
        kiris((s * 1.95, -.2, .7), (s * 1.95, 3.7, .55), .28, "boya")
        silindir((s * .7, 2.5, 2.1), (s * .7, 3.7, .9), .09, "celik", 8)
        levha(s * 2.4 - .04, s * 2.4 + .04, [(3.6, .0), (4.25, .05), (4.2, 1.9), (3.7, 1.8)], "boya", 0)
    kutu(0, -3.1, .9, 1.7, .5, .7, "boya", .05)
    levha(-.12, .12, [(-3.4, 2.0), (-3.0, 2.0), (-3.0, .5), (-3.5, .1), (-3.4, .7)], "celik", .02)


def pikap():
    for s in (-1, 1):
        for y in (1.65, -1.55):
            silindir((s * .68, y, .4), (s * .95, y, .4), .4, "lastik", 18)
            silindir((s * .94, y, .4), (s * .97, y, .4), .22, "celik", 12)
    levha(-.92, .92, [(-2.6, .5), (2.55, .5), (2.62, .95), (2.35, 1.12), (1.15, 1.2), (-2.6, 1.15)], "beyaz", .06)
    levha(-.82, .82, [(1.2, 1.15), (.55, 1.82), (-.85, 1.85), (-1.0, 1.15)], "cam", .04)
    levha(-.78, .78, [(.5, 1.8), (-.85, 1.83), (-.85, 1.89), (.45, 1.88)], "beyaz", .02)
    kutu(0, -1.8, 1.1, 1.55, 1.4, .08, "koyu", 0)
    kutu(0, -.2, 1.9, 1.0, .25, .12, "far")
    silindir((.8, -1.0, 1.1), (.8, -1.0, 4.2), .02, "koyu", 5)      # güvenlik bayrağı
    levha(.78, .82, [(-1.0, 3.8), (-1.0, 4.2), (-1.5, 4.0)], "kirmizi", 0)
    for s in (-1, 1):
        kutu(s * .65, 2.56, .75, .35, .08, .18, "far", .01)


def isik():
    kutu(0, 0, .5, 1.5, 2.4, 1.1, "boya", .06)
    for s in (-1, 1):
        silindir((s * .8, 0, .35), (s * 1.0, 0, .35), .35, "lastik", 14)
        kiris((0, s * .6, .35), (0, s * 2.2, .1), .1)
    silindir((0, -.6, 1.6), (0, -.6, 9), .08, "celik", 8)
    for s in (-.7, -.25, .25, .7):
        kutu(s, -.6, 8.9, .36, .16, .36, "far", .02, (-.35, 0, 0))
    kiris((-.95, -.6, 8.95), (.95, -.6, 8.95), .07)


def bant(a, b, g=1.5):
    """Taşıyıcı bant: kafes köprü, ayaklar."""
    a, b = Vector(a), Vector(b)
    y = (b - a).normalized()
    s = Vector((-y.y, y.x, 0)).normalized()
    o = kutu(0, 0, 0, g, (b - a).length, .16, "bant", 0)
    o.matrix_world = __import__("mathutils").Matrix.Translation((a + b) / 2) @ __import__("mathutils").Matrix((s, y, s.cross(y))).transposed().to_4x4()
    n = max(2, int((b - a).length / 3))
    for q in (-1, 1):
        alt, ust = Vector((0, 0, -1.0)), Vector((0, 0, .25))
        for d in (alt, ust):
            kiris(a + s * q * g * .55 + d, b + s * q * g * .55 + d, .12, "celik")
        for i in range(n):
            p, r = a.lerp(b, i / n), a.lerp(b, (i + 1) / n)
            kiris(p + s * q * g * .55 + (alt if i % 2 else ust), r + s * q * g * .55 + (ust if i % 2 else alt), .07, "celik")
    for t in np.linspace(.25, .85, max(2, int((b - a).length / 16))):
        p = a.lerp(b, t)
        if p.z > 3:
            for q in (-1, 1):
                kiris((p.x + s.x * q * 1.5, p.y + s.y * q * 1.5, 0), p + s * q * .8 + Vector((0, 0, -1)), .2, "celik")


def tesis():
    """Kırıcı, elek binası ve stok bantları; sıfır noktası (520, -225), stoklar saha.py'deki yerlerinde."""
    kutu(0, 0, 0, 13, 10, 5.5, "oluklu", .1)
    for sx in (-1, 1):
        levha(sx * 5 - .15, sx * 5 + .15, [(-4.5, 5.5), (4.5, 5.5), (6.5, 9.5), (-6.5, 9.5)], "boya", .03)
        kutu(sx * 9, 7, 0, 5, 1, 5.4, "koyu", .1)
    for sy in (-1, 1):
        levha(-5, 5, [(sy * 4.4, 5.5), (sy * 4.6, 5.5), (sy * 6.6, 9.5), (sy * 6.4, 9.5)], "boya", 0)
    dolu(-4.9, 4.9, -5.8, 5.8, 7.2, 1.5, 5)
    korkuluk([(-6.3, -4.8, 5.5), (-6.3, 4.8, 5.5)], 1.1)
    kutu(-30, -4, 9, 9, 9, 9, "oluklu", .1)
    for sx in (-1, 1):
        for sy in (-1, 1):
            kiris((-30 + sx * 4, -4 + sy * 4, 0), (-30 + sx * 4, -4 + sy * 4, 9.2), .4, "celik")
        kiris((-30 + sx * 4, -8, .5), (-30 + sx * 4, 0, 9), .2, "celik")
    kutu(-30, -4, 18, 9.8, 9.8, .4, "koyu", .02)
    kutu(-24, 3, 9, 3, 5, .15, "koyu", 0)
    korkuluk([(-22.6, .6, 9.1), (-22.6, 5.4, 9.1), (-25.4, 5.4, 9.1)], 1.1)
    bant((-5, 0, 2.5), (-27, -3, 17.5))
    bant((-33, -6, 10.5), (-63, -36.5, 15.5))
    bant((-33, -1, 10.5), (-110, -7, 12.6))
    bant((-28, -9, 10.5), (-20.5, -85, 13.6))
    for x, y in ((14, -8), (20, -8)):
        kutu(x, y, .3, 2.5, 6, 2.6, "beyaz", .04)


def santiye():
    """Atölye, konteyner ofisler, yakıt tankları, aydınlatma."""
    levha(-14, 14, [(-9, 0), (-9, 7), (0, 10), (9, 7), (9, 0)], "oluklu", .05)
    for x in (-8.5, 0, 8.5):
        kutu(x, 9.03, 0, 6, .1, 5.6, "koyu", 0)
    for i in range(5):
        x = -26 - (i % 3) * 7.5
        kutu(x, 4 - (i // 3) * 13, .35, 6.1, 2.45, 2.6, "beyaz", .04)
        for q in (-1.6, 1.4):
            kutu(x + q, 5.24 - (i // 3) * 13, 1.3, 1.1, .06, .9, "cam", 0)
    for i in range(3):
        silindir((24 + i * 5.2, -5, 0), (24 + i * 5.2, -5, 6), 2.1, "beyaz", 24, w=.05)
    kutu(29.2, -5, 0, 17, 7, .5, "koyu", 0)
    for i in range(6):
        kutu(-40 + i * 7, -26, 0, 6.1, 2.45, 2.6, ("kirmizi", "boya", "oluklu")[i % 3], .04)
    for x, y in ((-18, 15), (20, 15), (42, -10)):
        silindir((x, y, 0), (x, y, 12), .12, "celik", 8)
        kutu(x, y, 11.8, 1.6, .3, .3, "far")


def kaya(tohum):
    """Rastgele noktaların dış kabuğu: köşeli, düz yüzlü patlatma taşı."""
    r = np.random.default_rng(tohum)
    n = r.normal(size=(15, 3))
    n = n / np.linalg.norm(n, axis=1, keepdims=True) * r.uniform(.38, .55, (15, 1)) * [1.2, .95, .75]
    b = bmesh.new()
    for p in n:
        b.verts.new(p + [0, 0, .2])
    s = bmesh.ops.convex_hull(b, input=b.verts)
    bmesh.ops.delete(b, geom=[g for g in s["geom_interior"] if isinstance(g, bmesh.types.BMVert)], context="VERTS")
    d = bpy.data.meshes.new("tas")
    b.to_mesh(d)
    o = bpy.data.objects.new("tas", d)
    bpy.context.collection.objects.link(o)
    ata(o, malzeme("tas", *MAL["tas"]))


def cali(tohum, boy):
    r = np.random.default_rng(tohum)
    for i in range(3 if boy > 2 else 0):
        a = i * 2.1 + r.uniform(0, 1)
        silindir((0, 0, -.2), (math.cos(a) * boy * .22, math.sin(a) * boy * .22, boy * .6), .07, "dal", 5, .04)
    for i in range(4):
        a, q = r.uniform(0, math.tau), r.uniform(.05, .42) * boy
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=1)
        o = bpy.context.object
        s = boy * r.uniform(.24, .36)
        k = boy * (r.uniform(.55, .85) if boy > 2 else r.uniform(.2, .55))
        for v in o.data.vertices:
            p = v.co.copy()
            v.co = (p * (1 + .55 * noise.noise(p * 2.3 + Vector((i, tohum, 0))) + .35 * noise.noise(p * 6 + Vector((i, tohum, 3))))) * s
            v.co.z *= .72
        for p in o.data.polygons:
            p.use_smooth = True
        o.location = (math.cos(a) * q, math.sin(a) * q, k)
        ata(o, malzeme("yaprak", *MAL["yaprak"]))


HEPSI = {"kamyon": kamyon, "tanker": tanker, "eks_alt": eks_alt, "eks_ust": eks_ust, "delici": delici, "dozer": dozer, "pikap": pikap,
         "isik": isik, "tesis": tesis, "santiye": santiye, "kaya_a": lambda: kaya(1), "kaya_b": lambda: kaya(5), "kaya_c": lambda: kaya(9),
         "cali_a": lambda: cali(1, 2.1), "cali_b": lambda: cali(2, 1.7), "agac": lambda: cali(3, 4.2)}

if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    resim = "--resim" in a
    for ad in [k for k in a if not k.startswith("--")] or HEPSI:
        ortak.temizle()
        HEPSI[ad]()
        bpy.context.view_layer.update()
        buyuk = ad in ("tesis", "santiye")
        if resim:
            boy = {"tesis": 95, "santiye": 85, "pikap": 12, "delici": 42, "eks_ust": 32}.get(ad, 24)
            ortak.onizle(os.path.join(ortak.CIKTI, ad + ".png"), hedef=(-40 if ad == "tesis" else 0, 0, 2.5), uzak=boy, aci=(145, 18), w=720, h=480, ornek=12)
        else:
            ortak.disa_aktar(ad, ao=ad[:4] not in ("kaya",), ao_boy=6 if buyuk else 1.6, ao_isin=8)
