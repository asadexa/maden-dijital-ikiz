"""VR gözlük (iç-dış izlemeli, sert halka kayışlı) ve kumanda. Önü -Y."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ortak import *; from sdf import *; import el as EL
from mathutils import Matrix
GOR = '--gor' in sys.argv
def malz():
    return {k: malzeme(k, *v) for k, v in dict(beyaz=((.78, .77, .74), .36), siyah=((.02, .021, .024), .32), vizor=((.008, .009, .012), .06), kopuk=((.03, .03, .032), .95), kumas=((.10, .10, .11), .9), mercek=((.01, .012, .03), .03), metal=((.55, .56, .58), .28), led=((.8, 1, .85), .3, 0, 3), halka=((.03, .03, .033), .25), eldiven=((.5, .33, .14), .8), tulum=((.06, .11, .2), .85)).items()}
def cubuk(ad, nk, r, mt, res=4, kapali=False, yassi=None):
    c = bpy.data.curves.new(ad, 'CURVE'); c.dimensions = '3D'; c.bevel_depth = r; c.bevel_resolution = res; c.resolution_u = 14; s = c.splines.new('BEZIER'); s.bezier_points.add(len(nk) - 1); s.use_cyclic_u = kapali
    for b, p in zip(s.bezier_points, nk): b.co = p; b.handle_left_type = b.handle_right_type = 'AUTO'
    o = bpy.data.objects.new(ad, c); bpy.context.scene.collection.objects.link(o); c.materials.append(mt); return o
def sil(c, eks, r, h, mt, n=48, w=.0008):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=h, vertices=n, location=c); o = bpy.context.active_object; o.rotation_euler = Vector(eks).to_track_quat('Z', 'Y').to_euler(); o.data.materials.append(mt); pah(o, w); return o
def gozluk():
    m = malz(); v = .0011; mn = (-.102, -.060, -.066); P = izgara(mn, (.102, .056, .066), v); X = np.abs(P[0]); x, y, z = P
    # Ön yüzey yatayda kavisli; gövde yumuşak köşeli
    eg = y + 3.1 * x ** 2 * -1 + 1.2 * z ** 2 * -1
    def kes(a, b, n, dx=0): return ((np.abs(x) / a) ** n + (np.abs(z + dx) / b) ** n) ** (1 / n)
    bur = np.sqrt((x / .021) ** 2 + ((z + .058) / .026) ** 2)
    kabuk = np.maximum((kes(.0935, .0515, 3.6) - 1) * .050, np.maximum(-.046 - eg, y - .012)); kabuk = yk(kabuk, (kes(.0935, .0515, 3.6) - 1) * .050, .006); kabuk = yk(np.maximum((kes(.0935, .0515, 3.6) - 1) * .050, y - .012), -.046 - eg, .012); kabuk = yc(kabuk, (bur - 1) * .022, .008)
    viz = (kes(.0855, .0425, 3.4, -.001) - 1) * .042; oyuk = np.maximum(viz - .0012, eg + .0405); govde = np.maximum(kabuk, -oyuk)
    govde = np.maximum(govde, -(np.maximum(np.abs(y - .0005) - .0006, -.0014 - kabuk)))                       # panel birleşimi
    for k in range(7): govde = np.maximum(govde, -np.maximum(np.maximum(np.abs(X - .012 - k * .0052) - .0012, np.abs(y + .012 + X * X * 1.2) - .0085), .046 - z))  # üst havalandırma yarıkları
    orgu('govde', govde, mn, v, m['beyaz'], 60000, 1)
    vz = np.maximum(viz + .0002, np.maximum(-.0450 - eg, eg + .036)); vz = yk((viz + .0002), np.maximum(-.0452 - eg, eg + .036), .004); vz = np.maximum(vz, -(bur - 1) * .022 + .0006); orgu('vizor', vz, mn, v, m['vizor'], 30000, 1)
    # Yüz tarafı: iç kapak, mercekler, köpük conta
    ic = np.maximum((kes(.088, .046, 3.4) - 1) * .045, np.abs(y - .018) - .008); ic = np.maximum(ic, -(bur - .9) * .022); 
    for s in (-1, 1): ic = np.maximum(ic, -np.maximum(np.sqrt((x - s * .032) ** 2 + z ** 2) - .0245, .013 - y))
    orgu('ic', ic, mn, v, m['siyah'], 16000, 1)
    yuz = .040 - 5.2 * np.maximum(X - .012, 0) ** 2 * -1 * .75; co = np.maximum(np.abs((kes(.083, .044, 3.0) - 1) * .044) - .0070, np.maximum(.022 - y, y - yuz)); co = yk(co, y - yuz, .007); co = np.maximum(co, -(bur - 1.12) * .022) - .0008 * (gurultu(P, 260, 3) - .5); orgu('kopuk', co, mn, v, m['kopuk'], 22000, 1)
    for s in (-1, 1):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=1, segments=56, ring_count=28, location=(s * .032, .0165, 0)); o = bpy.context.active_object; o.scale = (.0225, .0050, .0225); o.data.materials.append(m['mercek']); [setattr(p, 'use_smooth', True) for p in o.data.polygons]
        bpy.ops.mesh.primitive_torus_add(major_radius=.0232, minor_radius=.0017, major_segments=64, minor_segments=12, location=(s * .032, .019, 0), rotation=(np.pi / 2, 0, 0)); bpy.context.active_object.data.materials.append(m['halka']); [setattr(p, 'use_smooth', True) for p in bpy.context.active_object.data.polygons]
    # İzleme kameraları: vizör köşelerinde 4 + ortada derinlik
    def on(xx, zz): return -.0452 + 3.1 * xx ** 2 + 1.2 * zz ** 2
    for sx in (-1, 1):
        for zz in (-.029, .030):
            xx = sx * .069; e = Vector((sx * .43, -1, .0)); p = Vector((xx, on(xx, zz), zz)); sil(p, e, .0068, .0022, m['halka'], w=.0005); sil(p + e.normalized() * .0011, e, .0052, .0010, m['mercek'], w=.0003); sil(p + e.normalized() * .0014, e, .0021, .0012, m['vizor'], w=.0003)
    for xx in (-.010, .010): sil((xx, on(xx, .001) - .0002, .001), (0, -1, 0), .0044, .0012, m['mercek'], w=.0003)
    sil((0, on(0, .001) - .0002, .001), (0, -1, 0), .0012, .0010, m['led'], 16, w=.0002)
    # Kayış: yan kollar + arka halka + üst bant
    vk = .0018; mk = (-.125, -.01, -.075); K = izgara(mk, (.125, .245, .16), vk); XK = np.abs(K[0]); yy = K[1]
    yol = np.sqrt((K[0] / .0905) ** 2 + ((yy - .112) / .122) ** 2); h = .0125 + .010 * ss(.12, .20, yy) + .004 * ss(.05, .02, yy); zc = K[2] - .004 + .020 * ss(.06, .20, yy); ban = np.maximum(np.abs((yol - 1) * .095) - .0042, np.abs(zc) - h); ban = np.maximum(ban, .010 - yy); ban = yk(ban, np.abs(zc) - h, .005)
    orgu('kol', np.maximum(ban, yy - .150), mk, vk, m['beyaz'], 14000, 1); ar = np.maximum(np.abs((yol - 1) * .095) - .0060, np.abs(zc) - h - .002); ar = yk(ar, .146 - yy, .003); orgu('ense', ar - .0006 * (gurultu(K, 300, 2) - .5), mk, vk, m['kopuk'], 12000, 1)
    ust = np.sqrt(((yy - .108) / .124) ** 2 + ((K[2] - .010) / .128) ** 2); ub = np.maximum(np.maximum(np.abs((ust - 1) * .125) - .0016, XK - .0135), .030 - K[2]); orgu('ustkayis', ub, mk, vk * 1.0, m['kumas'], 6000)
    sil((0, .236, -.014), (0, 1, .05), .0165, .013, m['siyah'], 64, .002)
    for i in range(30): a = i / 30 * 6.283; sil((np.cos(a) * .0165, .2362, -.014 + np.sin(a) * .0165), (0, 1, 0), .0011, .0115, m['siyah'], 8, .0002)
    for s in (-1, 1): sil((s * .0925, .040, .004), (s, 0, 0), .0075, .003, m['metal'], w=.0006); sil((s * .0925, .062, -.012), (s * .8, 0, -1), .006, .016, m['siyah'], w=.002)
def kumanda_nesne(m):
    v = .0010; mn = (-.034, -.070, -.075); P = izgara(mn, (.034, .040, .048), v); x, y, z = P
    sap = konik(P, (0, .010, -.058), (0, -.004, .006), .0135, .0158)[0]; bas = elips(P, (0, -.012, .020), (.0245, .0285, .0125)); d = yb(sap, bas, .014); d = np.maximum(d, z - .0275 + .25 * (y + .012)); d = np.maximum(d, -np.maximum(np.abs(z - .010 - .2 * y) - .0004, -.0009 - d)); kb = yb(d, konik(P, (0, -.034, .012), (0, -.040, .002), .0085, .0075)[0], .004)
    for k in range(9): kb = kb + .0006 * np.exp(-((z + .012 + k * .0045) / .0008) ** 2) * ss(.004, .010, y)
    g = orgu('kg', kb, mn, v, m['beyaz'], 26000, 1); U = [g]
    tet = konik(P, (0, -.037, .010), (0, -.047, -.004), .0072, .0062)[0]; U.append(orgu('kt', np.maximum(tet, -d - .0012 * 0 + .0), mn, v, m['siyah'], 6000, 1))
    nz = Vector((0, -.24, 1)).normalized(); t = lambda xx, yy: Vector((xx, yy, .0275 - .25 * (yy + .012)))
    U.append(sil(t(0, -.012) - nz * .0004, nz, .0205, .0014, m['siyah'], 64, .0004)); U.append(sil(t(-.0065, -.018) + nz * .0020, nz, .0032, .006, m['siyah'], 32)); U.append(sil(t(-.0065, -.018) + nz * .0058, nz, .0068, .0026, m['siyah'], 48, .0011)); U.append(sil(t(.008, -.006) + nz * .0008, nz, .0042, .0026, m['beyaz'], 40, .0007)); U.append(sil(t(.010, -.0175) + nz * .0008, nz, .0042, .0026, m['beyaz'], 40, .0007)); U.append(sil(t(-.006, .001) + nz * .0004, nz, .0026, .0018, m['metal'], 32, .0004)); U.append(sil(t(-.0065, -.018) + nz * .0072, nz, .0045, .0004, m['kopuk'], 32, .0002))
    # izleme halkası
    n = 40; h = [(np.sin(a) * .047, -.022 - np.cos(a) * .043, .0165 + np.cos(a) * .012 + .010 * np.sin(a) ** 2) for a in np.linspace(0, 2 * np.pi, n, endpoint=False)]; c = cubuk('halka', h, .0046, m['halka'], 6, True); U.append(c)
    for i in range(0, n, 3): p = Vector(h[i]); q = (p - Vector((0, -.022, .0165))).normalized(); U.append(sil(p + q * .0045, q, .0012, .0008, m['led'], 12, .0002))
    return U
def el_kumanda():
    """Eldivenli sağ el kumandayı tutar. Işın yönü -Y; bilek +Y tarafında."""
    m = malz(); U = kumanda_nesne(m); ve = .0014; mn = (-.080, -.075, -.115); P = izgara(mn, (.18, .085, .055), ve); o = orgu('el', EL.el_sdf(P, **EL.KUMANDA), mn, ve, m['eldiven'], 42000, 1)
    pm = (-.33, -.085, -.080); vm = .0025; PM = izgara(pm, (-.03, .085, .080), vm); k, t = konik(PM, (-.045, 0, -.002), (-.36, 0, -.006), .043, .055); g = gurultu(PM, 24, 6); gg = 1 - np.abs(2 * gurultu((PM[1] * 9, PM[2] * 9, PM[0] * 40 + g), 1, 7) - 1); k = k - .006 * gg ** 3 - .003 * (gurultu(PM, 14, 8) - .5) - .0025 * np.exp(-((PM[0] + .058) / .010) ** 4); k = np.maximum(k, PM[0] + .046); kol = orgu('kolm', k, pm, vm, m['tulum'], 20000, 1)
    # el yerel -> kumanda uzayı: sap avuçta; parmak yönü -Y, başparmak yukarı, avuç sola (-X)
    KX, KY, KZ = Vector((.10, -.93, -.35)).normalized(), Vector((-.12, .34, .93)), None; KZ = KX.cross(KY).normalized(); KY = KZ.cross(KX).normalized(); B = Matrix((KX, KY, KZ)).transposed().to_4x4(); av = B @ Vector((.078, .004, -.036)); B.translation = Vector((0, .004, -.026)) - av
    for q in (o, kol): q.matrix_world = B @ q.matrix_world
    return U
if __name__ == '__main__':
    D_ = os.path.join(KOK, 'onizleme')
    temizle(); gozluk()
    if GOR: onizle(D_ + '/gozluk_a.png', (0, .05, 0), .62, (32, 16), 70, 900, 700, ornek=24); onizle(D_ + '/gozluk_b.png', (0, .05, 0), .62, (150, 22), 70, 900, 700, ornek=24)
    else: disa_aktar('gozluk', ao_isin=20, ao_boy=.05)
    temizle(); el_kumanda()
    if GOR: onizle(D_ + '/kumanda_a.png', (0, .03, -.02), .75, (150, 32), 70, 900, 700, ornek=24); onizle(D_ + '/kumanda_b.png', (0, .0, 0), .55, (-60, 15), 70, 900, 700, ornek=24)
    else: disa_aktar('elkumanda', ao_isin=20, ao_boy=.05, ankraj=dict(isin=(0, -.046, .008)))
    # Gaz ölçer tutan sol el: cihaz orijinde, ekran -Y'ye (kullanıcıya göre arkaya) değil +Y'ye bakar -> filmde döndürülür
    temizle(); m = malz(); ve = .0014; mn = (-.080, -.075, -.115); P = izgara(mn, (.18, .095, .055), ve); o = orgu('el', EL.el_sdf(P, **EL.CIHAZ), mn, ve, m['eldiven'], 42000, 1)
    pm = (-.36, -.085, -.080); vm = .0025; PM = izgara(pm, (-.03, .085, .080), vm); k, t = konik(PM, (-.045, 0, -.002), (-.39, 0, -.006), .043, .056); g = gurultu(PM, 24, 6); gg = 1 - np.abs(2 * gurultu((PM[1] * 9, PM[2] * 9, PM[0] * 40 + g), 1, 7) - 1); k = k - .006 * gg ** 3 - .003 * (gurultu(PM, 14, 8) - .5) - .0025 * np.exp(-((PM[0] + .058) / .010) ** 4); k = np.maximum(k, PM[0] + .046); kol = orgu('kolm', k, pm, vm, m['tulum'], 20000, 1)
    if GOR:
        bpy.ops.mesh.primitive_cube_add(size=1, location=(.072, .0, -.036)); bpy.context.active_object.scale = (.060, .115, .032); bpy.context.active_object.data.materials.append(m['siyah']); onizle(D_ + '/el_a.png', (.05, 0, -.02), .75, (20, -30), 70, 900, 700, ornek=20)
    else: disa_aktar('elcihaz', ao_isin=20, ao_boy=.05)
