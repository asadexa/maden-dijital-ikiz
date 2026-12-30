"""Uzaklık alanı (SDF) ile organik modelleme: numpy + OpenVDB. Birim metre."""
import bpy, numpy as np, openvdb
F = np.float32

def izgara(mn, mx, v):
    ax = [np.arange(a, b + v, v, dtype=F) for a, b in zip(mn, mx)]
    X, Y, Z = np.meshgrid(*ax, indexing='ij', sparse=False)
    return X, Y, Z

def kis(x, a=0, b=1): return np.clip(x, a, b)
def ss(a, b, x): x = kis((x - a) / (b - a)); return x * x * (3 - 2 * x)
def yb(a, b, k):  # yumuşak birleşim
    h = kis(.5 + .5 * (b - a) / k); return b * (1 - h) + a * h - k * h * (1 - h)
def yc(a, b, k): return -yb(-a, b, k)   # a - b (yumuşak çıkarma)
def yk(a, b, k): return -yb(-a, -b, k)  # kesişim
def konik(P, a, b, r1, r2):
    """a->b arası, yarıçapı r1'den r2'ye değişen kapsül. Dönüş: uzaklık, eksen oranı t"""
    a, b = np.array(a, F), np.array(b, F); d = b - a; L2 = float(d @ d)
    t = kis(((P[0] - a[0]) * d[0] + (P[1] - a[1]) * d[1] + (P[2] - a[2]) * d[2]) / L2)
    return np.sqrt((P[0] - a[0] - t * d[0]) ** 2 + (P[1] - a[1] - t * d[1]) ** 2 + (P[2] - a[2] - t * d[2]) ** 2) - (r1 + (r2 - r1) * t), t
def elips(P, c, r):
    q = [(P[i] - c[i]) / r[i] for i in range(3)]; k0 = np.sqrt(q[0] ** 2 + q[1] ** 2 + q[2] ** 2); k1 = np.sqrt((q[0] / r[0]) ** 2 + (q[1] / r[1]) ** 2 + (q[2] / r[2]) ** 2)
    return k0 * (k0 - 1) / np.maximum(k1, 1e-6)
def kutu(P, c, h, r, R=None):
    p = [P[i] - c[i] for i in range(3)]
    if R is not None: R = np.array(R, F); p = [p[0] * R[0][i] + p[1] * R[1][i] + p[2] * R[2][i] for i in range(3)]
    q = [np.abs(p[i]) - h[i] + r for i in range(3)]
    return np.sqrt(sum(np.maximum(x, 0) ** 2 for x in q)) + np.minimum(np.maximum(np.maximum(q[0], q[1]), q[2]), 0) - r
def gurultu(P, f, tohum=0):
    rng = np.random.default_rng(tohum); T = rng.random((32, 32, 32), dtype=F); p = [P[i] * f + 100.37 for i in range(3)]; i0 = [np.floor(x).astype(np.int32) for x in p]; u = [p[i] - i0[i] for i in range(3)]; u = [x * x * (3 - 2 * x) for x in u]; i0 = [x & 31 for x in i0]; i1 = [(x + 1) & 31 for x in i0]
    def g(a, b): return T[i0[0], a, b] * (1 - u[0]) + T[i1[0], a, b] * u[0]
    return (g(i0[1], i0[2]) * (1 - u[1]) + g(i1[1], i0[2]) * u[1]) * (1 - u[2]) + (g(i0[1], i1[2]) * (1 - u[1]) + g(i1[1], i1[2]) * u[1]) * u[2]

def orgu(ad, D, mn, v, malz, ucgen=None, yumusat=0):
    g = openvdb.FloatGrid(background=float(v * 4)); g.copyFromArray(np.clip(D, -v * 4, v * 4).astype(F)); p, q = g.convertToQuads(isovalue=0.); p = np.asarray(p) * v + np.array(mn); q = np.asarray(q)
    a, b, c = p[q[:, 0]], p[q[:, 1]], p[q[:, 2]]
    if np.einsum('ij,ij->i', a, np.cross(b, c)).sum() < 0: q = q[:, ::-1]
    me = bpy.data.meshes.new(ad); me.from_pydata(p.tolist(), [], q.tolist()); me.update(); o = bpy.data.objects.new(ad, me); bpy.context.scene.collection.objects.link(o)
    for f in me.polygons: f.use_smooth = True
    if yumusat: m = o.modifiers.new('s', 'SMOOTH'); m.factor = .5; m.iterations = yumusat
    if ucgen and len(q) * 2 > ucgen: m = o.modifiers.new('d', 'DECIMATE'); m.ratio = ucgen / (len(q) * 2)
    uygula(o); o.data.materials.append(malz); return o
def uygula(o):
    dg = bpy.context.evaluated_depsgraph_get(); dg.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), depsgraph=dg); o.modifiers.clear(); e = o.data; o.data = me
    for f in me.polygons: f.use_smooth = True
    return o
