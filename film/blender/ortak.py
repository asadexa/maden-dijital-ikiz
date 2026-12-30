"""Blender -> film model hattı. Her model betiği bunu içe aktarır.
Çıktı: ../js/model/<ad>.js (tepe verisi, base64). Blender Z-yukarı, film Y-yukarı.
Tepe başına: konum u16x3 + boş u16, normal i8x3 + ortam gölgesi (AO) i8, [kemik u8x4, ağırlık u8x4]."""
import bpy, math, os, base64, json
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
KOK = os.path.dirname(os.path.abspath(__file__))
CIKTI = os.path.join(KOK, '..', 'js', 'model')


def temizle():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def malzeme(ad, renk=(.5, .5, .5), ruf=.5, met=0., isima=0.):
    m = bpy.data.materials.get(ad)
    if m:
        return m
    m = bpy.data.materials.new(ad)
    m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*renk, 1)
    b.inputs['Roughness'].default_value = ruf
    b.inputs['Metallic'].default_value = met
    if isima:
        b.inputs['Emission Color'].default_value = (*renk, 1)
        b.inputs['Emission Strength'].default_value = isima
    return m


def ata(o, m):
    o.data.materials.clear()
    o.data.materials.append(malzeme(m) if isinstance(m, str) else m)
    return o


def pah(o, w=.004, s=3, aci=35):
    """Kenar pahı + ağırlıklı normal: ışığı yakalayan gerçek kenarlar."""
    b = o.modifiers.new('pah', 'BEVEL')
    b.width = w
    b.segments = s
    b.limit_method = 'ANGLE'
    b.angle_limit = math.radians(aci)
    for p in o.data.polygons:
        p.use_smooth = True
    n = o.modifiers.new('n', 'WEIGHTED_NORMAL')
    n.keep_sharp = True
    n.weight = 80
    return o


def _govde(objs):
    dg = bpy.context.evaluated_depsgraph_get()
    dg.update()
    g = {}
    for o in objs:
        if o.type not in ('MESH', 'CURVE', 'FONT', 'SURFACE', 'META'):
            continue
        e = o.evaluated_get(dg)
        me = e.to_mesh()
        if me is None or not me.polygons:
            continue
        me.calc_loop_triangles()
        M = np.array(o.matrix_world)
        N3 = np.linalg.inv(M[:3, :3]).T
        nv, nl, nt = len(me.vertices), len(me.loops), len(me.loop_triangles)
        co = np.empty(nv * 3, 'f4')
        me.vertices.foreach_get('co', co)
        co = co.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]
        nr = np.empty(nl * 3, 'f4')
        me.corner_normals.foreach_get('vector', nr)
        nr = nr.reshape(-1, 3) @ N3.T
        nr /= np.linalg.norm(nr, axis=1, keepdims=True) + 1e-9
        lv = np.empty(nl, 'i4')
        me.loops.foreach_get('vertex_index', lv)
        tl = np.empty(nt * 3, 'i4')
        me.loop_triangles.foreach_get('loops', tl)
        tm = np.empty(nt, 'i4')
        me.loop_triangles.foreach_get('material_index', tm)
        tl = tl.reshape(-1, 3)
        if np.linalg.det(M[:3, :3]) < 0:
            tl = tl[:, ::-1]
        ek = None
        if '_kemik' in me.attributes:
            a = np.empty(nv * 4, 'f4')
            me.attributes['_kemik'].data.foreach_get('color', a)
            w = np.empty(nv * 4, 'f4')
            me.attributes['_agirlik'].data.foreach_get('color', w)
            ek = np.hstack([a.reshape(-1, 4), w.reshape(-1, 4)])
        for k in np.unique(tm):
            ad = me.materials[k].name if len(me.materials) else 'varsayilan'
            T = tl[tm == k].ravel()
            g.setdefault(ad, []).append((co[lv[T]], nr[T], None if ek is None else ek[lv[T]]))
        e.to_mesh_clear()
    return g


def disa_aktar(ad, objs=None, ao=True, ao_boy=.35, ao_isin=40, ankraj=None):
    """ankraj: {isim: (x, y, z)} Blender koordinatında bağlantı noktaları."""
    g = _govde(list(objs or bpy.context.scene.objects))
    parca, veri, top = [], b'', 0
    tum = np.concatenate([np.concatenate([x[0] for x in v]) for v in g.values()])
    mn, mx = tum.min(0), tum.max(0)
    boy = np.maximum(mx - mn, 1e-6)
    bvh = BVHTree.FromPolygons([Vector(p) for p in tum], [(i, i + 1, i + 2) for i in range(0, len(tum), 3)]) if ao else None
    rng = np.random.default_rng(3)
    yon = rng.normal(size=(ao_isin, 3))
    yon /= np.linalg.norm(yon, axis=1, keepdims=True)
    for m, L in g.items():
        p = np.concatenate([x[0] for x in L])
        n = np.concatenate([x[1] for x in L])
        s = np.concatenate([x[2] for x in L]) if L[0][2] is not None else None
        q = np.round((p - mn) / boy * 65535).astype('u2')
        nq = np.clip(np.round(n * 127), -127, 127).astype('i1')
        an = np.ascontiguousarray(np.hstack([q.astype('i4'), nq.astype('i4')]))
        _, ilk, ters = np.unique(an, axis=0, return_index=True, return_inverse=True)
        ters = ters.ravel()
        A = np.full(len(ilk), 127, 'i1')
        if ao:
            for i, j in enumerate(ilk):
                c, nn, h = p[j], n[j], 0.
                d = yon + nn * 1.02
                o = Vector(c + nn * .0015)
                for k in range(ao_isin):
                    r = bvh.ray_cast(o, Vector(d[k]), ao_boy)
                    if r[0] is not None:
                        h += 1 - r[3] / ao_boy
                A[i] = int(127 * (1 - h / ao_isin))
        # film koordinatı: x, z, -y
        Q = np.zeros((len(ilk), 4), 'u2')
        Q[:, 0], Q[:, 1], Q[:, 2] = q[ilk][:, 0], q[ilk][:, 2], 65535 - q[ilk][:, 1]
        B = np.zeros((len(ilk), 4), 'i1')
        B[:, 0], B[:, 1], B[:, 2], B[:, 3] = nq[ilk][:, 0], nq[ilk][:, 2], -nq[ilk][:, 1], A
        t = {'m': m, 'v': len(ilk), 'i': len(ters), 'b': len(veri)}
        veri += Q.tobytes() + B.tobytes()
        if s is not None:
            t['k'] = 1
            w = s[ilk][:, 4:]
            w = np.round(w / np.maximum(w.sum(1, keepdims=True), 1e-6) * 255).astype('i4')
            w[:, 0] += 255 - w.sum(1)
            veri += np.round(s[ilk][:, :4]).astype('u1').tobytes() + np.clip(w, 0, 255).astype('u1').tobytes()
        veri += ters.astype('u4').tobytes()
        parca.append(t)
        top += len(ters) // 3
    J = {'p': parca, 'mn': [float(mn[0]), float(mn[2]), float(-mx[1])], 'boy': [float(boy[0]), float(boy[2]), float(boy[1])],
         'a': {k: [round(v[0], 5), round(v[2], 5), round(-v[1], 5)] for k, v in (ankraj or {}).items()}}
    os.makedirs(CIKTI, exist_ok=True)
    with open(os.path.join(CIKTI, ad + '.js'), 'w', encoding='utf8', newline='\n') as f:
        f.write(f'(self.MODEL||={{}}).{ad}={json.dumps(J, separators=(",", ":"))};MODEL.{ad}.d="{base64.b64encode(veri).decode()}";\n')
    print(f'MODEL {ad}: {top} üçgen, {len(veri) // 1024} KB, malzemeler: {[p["m"] for p in parca]}')


def onizle(dosya, hedef=(0, 0, 0), uzak=2., aci=(25, 20), odak=60, w=1100, h=800, ornek=32):
    """Cycles ile stüdyo önizlemesi (png). aci: (yatay, dikey) derece; 0 yatay = önden (-Y)."""
    sc = bpy.context.scene
    t = Vector(hedef)
    a, b = map(math.radians, aci)
    p = t + Vector((math.sin(a) * math.cos(b), -math.cos(a) * math.cos(b), math.sin(b))) * uzak
    cd = bpy.data.cameras.new('k')
    c = bpy.data.objects.new('k', cd)
    sc.collection.objects.link(c)
    c.location = p
    c.rotation_euler = (t - p).to_track_quat('-Z', 'Y').to_euler()
    cd.lens = odak
    cd.clip_start = .005
    sc.camera = c
    ek = [c]
    for (x, y, z, e, s) in [(-1.2, -1.1, 1.5, 60, 1.1), (1.6, -.4, .7, 25, .8), (.3, 1.6, 1.4, 70, 1.)]:
        l = bpy.data.lights.new('l', 'AREA')
        l.energy = e * uzak * uzak * .35
        l.size = s * uzak * .6
        o = bpy.data.objects.new('l', l)
        sc.collection.objects.link(o)
        o.location = t + Vector((x, y, z)) * uzak * .8
        o.rotation_euler = (t - o.location).to_track_quat('-Z', 'Y').to_euler()
        ek.append(o)
    W = sc.world or bpy.data.worlds.new('w')
    sc.world = W
    W.use_nodes = True
    bg = W.node_tree.nodes.get('Background')
    if bg:
        bg.inputs[0].default_value = (.32, .33, .35, 1)
        bg.inputs[1].default_value = .5
    sc.render.engine = 'CYCLES'
    sc.cycles.samples = ornek
    sc.cycles.use_denoising = True
    try:
        pr = bpy.context.preferences.addons['cycles'].preferences
        pr.compute_device_type = 'CUDA'
        pr.get_devices()
        for d in pr.devices:
            d.use = d.type == 'CUDA'
        sc.cycles.device = 'GPU'
    except Exception as e:
        print('CPU', e)
    sc.render.resolution_x, sc.render.resolution_y = w, h
    sc.view_settings.view_transform = 'AgX'
    sc.render.filepath = os.path.abspath(dosya)
    bpy.ops.render.render(write_still=True)
    for o in ek:
        bpy.data.objects.remove(o)
