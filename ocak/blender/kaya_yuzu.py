"""Patlatılmış basamak yüzünün döşenebilir dokusu: blender -b --factory-startup -P ocak/blender/kaya_yuzu.py

12 x 12 m'lik yüz, kırık düzlemlerinden gerçek geometri olarak kurulur (eklem takımları, tabaka basamakları, delik izleri),
Cycles ile dik bakıştan renk ve ortam gölgesi çıkarılır. Çıktı: data/ocak/doku/basamak_yuzu_renk.jpg, _normal.png
"""
import os
import bpy
import numpy as np

KOK = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "data", "ocak")
BOY, N, PX = 12.0, 1024, 2048            # m, ızgara, çıktı pikseli
r = np.random.default_rng(11)


def kirik(n, hucre, oran, derin, egim, tohum):
    """Döşenebilir Voronoi hücreleri; her hücre ayrı eğimli bir kırık düzlemi. (yükseklik, hücre rengi)"""
    r = np.random.default_rng(tohum)
    k = int((BOY / hucre) ** 2 * oran)
    p = r.uniform(0, BOY, (k, 2))
    q = np.concatenate([p + [i * BOY, j * BOY] for i in (-1, 0, 1) for j in (-1, 0, 1)])
    from mathutils.kdtree import KDTree
    olc = np.array([1.0, 1 / oran])                          # düşeyde uzun bloklar
    agac = KDTree(len(q))
    for i, c in enumerate(q * olc):
        agac.insert((c[0], c[1], 0), i)
    agac.balance()
    e = (np.arange(n) + .5) * BOY / n
    X, Y = np.meshgrid(e, e)
    i = np.array([agac.find((x, y, 0))[1] for x, y in zip(X.ravel() * olc[0], Y.ravel() * olc[1])]).reshape(n, n)
    h, gx, gy, t = r.normal(0, derin, k), r.normal(0, egim, k), r.normal(0, egim * .6, k), r.uniform(0, 1, k)
    j = i % k
    return h[j] + gx[j] * (X - q[i, 0]) + gy[j] * (Y - q[i, 1]), t[j]


def yumusak(n, olcek, tohum):
    """Döşenebilir düşük frekanslı alan (Fourier)."""
    f = np.fft.fft2(np.random.default_rng(tohum).normal(size=(n, n)))
    k = np.hypot(*np.meshgrid(np.fft.fftfreq(n, BOY / n), np.fft.fftfreq(n, BOY / n)))
    g = np.fft.ifft2(f * np.exp(-(k * olcek) ** 2)).real
    return g / g.std()


h1, t1 = kirik(N, 2.6, 2.2, .24, .16, 1)
h2, t2 = kirik(N, .95, 1.8, .085, .20, 2)
h3, t3 = kirik(N, .30, 1.3, .022, .22, 3)
e = (np.arange(N) + .5) * BOY / N
X, Y = np.meshgrid(e, e)
H = h1 + h2 + h3 * (.5 + .5 * (yumusak(N, 1.5, 4) > -.2)) + .05 * yumusak(N, 2.5, 5) + .002 * yumusak(N, .04, 6)
tabaka = np.floor((Y + .25 * yumusak(N, 3, 7)) / 1.5) % 2                       # tabaka basamakları
H += .03 * tabaka
for x0 in (2.1, 6.3, 10.2):                                                      # patlatma deliği yarım izleri
    ic = np.clip(1 - ((X - x0 - .05 * np.sin(Y * np.pi / 6)) / .075) ** 2, 0, None) ** .5
    var = np.clip(yumusak(N, 1.8, int(x0 * 10)) + .3, 0, 1)
    H -= ic * .075 * var
H -= H.mean()

bpy.ops.wm.read_factory_settings(use_empty=True)
# kenarda gölge ve ışık doğru çıksın diye %12 taşan ızgara
P = N // 8
ix = np.arange(-P, N + P)
G = H[np.ix_(ix % N, ix % N)]
T = (.55 * t1 + .3 * t2 + .15 * t3)[np.ix_(ix % N, ix % N)]
M = len(ix)
xx, yy = np.meshgrid((ix + .5) * BOY / N, (ix + .5) * BOY / N)
v = np.column_stack([xx.ravel(), yy.ravel(), G.ravel()])
a = (np.arange(M - 1)[:, None] * M + np.arange(M - 1)).ravel()
f = np.column_stack([a, a + 1, a + M + 1, a + M])
d = bpy.data.meshes.new("yuz")
d.vertices.add(len(v)); d.vertices.foreach_set("co", v.ravel())
d.loops.add(f.size); d.loops.foreach_set("vertex_index", f.ravel())
d.polygons.add(len(f)); d.polygons.foreach_set("loop_start", np.arange(0, f.size, 4)); d.polygons.foreach_set("loop_total", np.full(len(f), 4))
d.update()
c = d.attributes.new("ton", "FLOAT", "POINT"); c.data.foreach_set("value", T.ravel().astype("f4"))
o = bpy.data.objects.new("yuz", d); bpy.context.collection.objects.link(o)

m = bpy.data.materials.new("kaya"); m.use_nodes = True; o.data.materials.append(m)
nt = m.node_tree; nt.nodes.clear(); D = nt.nodes.new; L = nt.links.new
geo, out, em = D("ShaderNodeNewGeometry"), D("ShaderNodeOutputMaterial"), D("ShaderNodeEmission")


def foto(ad, tekrar):
    """Fotoğraf dokusu, üç yönden izdüşüm; tekrar BOY'u tam böler, döşenebilirlik bozulmaz."""
    mp, t = D("ShaderNodeVectorMath"), D("ShaderNodeTexImage")
    mp.operation = "SCALE"; mp.inputs[3].default_value = tekrar / BOY
    t.image = bpy.data.images.load(os.path.join(KOK, "doku", ad)); t.projection = "BOX"; t.projection_blend = .25
    L(geo.outputs["Position"], mp.inputs[0]); L(mp.outputs[0], t.inputs[0])
    return t.outputs[0]


def karis(tur, a, b, k):
    x = D("ShaderNodeMix"); x.data_type = "RGBA"; x.blend_type = tur
    for s, q in ((0, k), (6, a), (7, b)):
        L(q, x.inputs[s]) if hasattr(q, "is_output") else setattr(x.inputs[s], "default_value", q)
    return x.outputs[2]


renk = karis("MIX", foto("rock_face_03_renk.jpg", 3), foto("quarry_wall_02_renk.jpg", 4), .5)
ton, rm = D("ShaderNodeAttribute"), D("ShaderNodeValToRGB"); ton.attribute_name = "ton"
L(ton.outputs["Fac"], rm.inputs[0])
rm.color_ramp.elements[0].position, rm.color_ramp.elements[1].position = .2, .8
rm.color_ramp.elements[0].color, rm.color_ramp.elements[1].color = (.62, .58, .55, 1), (1.32, 1.3, 1.26, 1)
renk = karis("MULTIPLY", renk, rm.outputs[0], .85)
# kırık kenarları açık, çatlaklar koyu
pt = D("ShaderNodeValToRGB"); L(geo.outputs["Pointiness"], pt.inputs[0])
pt.color_ramp.elements[0].position, pt.color_ramp.elements[1].position = .44, .56
pt.color_ramp.elements[0].color, pt.color_ramp.elements[1].color = (.45, .43, .42, 1), (1.45, 1.43, 1.4, 1)
renk = karis("MULTIPLY", renk, pt.outputs[0], .8)
for uz, gc in ((1.2, .75), (.25, .6)):
    ao = D("ShaderNodeAmbientOcclusion"); ao.inputs["Distance"].default_value = uz; ao.samples = 8
    renk = karis("MULTIPLY", renk, ao.outputs["Color"], gc)
L(renk, em.inputs[0]); L(em.outputs[0], out.inputs[0])

s = bpy.context.scene
k = bpy.data.cameras.new("k"); k.type = "ORTHO"; k.ortho_scale = BOY
ko = bpy.data.objects.new("k", k); s.collection.objects.link(ko); ko.location = (BOY / 2, BOY / 2, 8); s.camera = ko
s.render.engine = "CYCLES"; s.cycles.samples = 24; s.cycles.use_denoising = False; s.cycles.max_bounces = 1
try:
    pr = bpy.context.preferences.addons["cycles"].preferences
    pr.compute_device_type = "CUDA"; pr.get_devices()
    for q in pr.devices:
        q.use = q.type == "CUDA"
    s.cycles.device = "GPU"
except Exception as h:
    print("CPU", h)
s.render.resolution_x = s.render.resolution_y = PX
s.view_settings.view_transform = "Standard"
s.render.image_settings.file_format = "JPEG"; s.render.image_settings.quality = 93
s.render.filepath = os.path.join(KOK, "doku", "basamak_yuzu_renk.jpg")
bpy.ops.render.render(write_still=True)

# teğet uzayı normali: yüksekliğin türevi (y yukarı, OpenGL) + pikselden ince fotoğraf kabartması sayfada kalır
g = N / BOY
dx, dy = (np.roll(H, -1, 1) - np.roll(H, 1, 1)) * g / 2, (np.roll(H, -1, 0) - np.roll(H, 1, 0)) * g / 2
n = np.dstack([-dx, -dy, np.ones_like(dx)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
i = bpy.data.images.new("n", N, N, float_buffer=False); i.colorspace_settings.name = "Non-Color"
i.pixels.foreach_set(np.dstack([n * .5 + .5, np.ones((N, N))]).astype("f4").ravel())
i.filepath_raw = os.path.join(KOK, "doku", "basamak_yuzu_normal.png"); i.file_format = "PNG"; i.save()
print("tamam")
