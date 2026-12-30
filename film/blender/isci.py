import sys, os, time; T0_ = time.time(); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ortak import *; from sdf import *; import el as EL; from mathutils import Matrix
temizle(); HIZLI = '--hizli' in sys.argv
M_ = dict(tulum=((.06, .11, .2), .85), yelek=((.85, .22, .04), .7), eldiven=((.5, .33, .14), .8), bot=((.03, .028, .025), .6), ten=((.55, .3, .2), .5), baret=((.9, .62, .05), .3), kara=((.02, .02, .02), .5), gozluk_cam=((.1, .12, .1), .08), gozluk=((.05, .05, .05), .5), kara_bas=((.02, .02, .02), .5), maske=((.12, .13, .14), .55), filtre=((.5, .08, .2), .5), goz=((.8, .78, .74), .1), kemer=((.05, .04, .03), .7), lens=((1, .9, .7), .1), kulaklik=((.7, .05, .03), .35), halka=((.6, .6, .6), .3), metal=((.6, .6, .6), .3), sac=((.02, .015, .01), .8))
m = {k: malzeme(k, *v) for k, v in M_.items()}
# İskelet (dinlenme pozu: kollar 35° açık)
A35 = np.radians(35); KD = np.array([np.sin(A35), 0, -np.cos(A35)])
OM = np.array([.183, .012, 1.435]); DR = OM + KD * .285; BL = DR + KD * .262
KALCA = (.092, .0, .93); DIZ = (.102, -.012, .505); AYAK = (.108, .022, .10)
def govde(P, X):
    z = P[2]; n = [.80, .90, .97, 1.06, 1.16, 1.27, 1.36, 1.43, 1.48, 1.53]
    w = np.interp(z, n, [.150, .171, .172, .158, .160, .176, .184, .172, .112, .062]); d = np.interp(z, n, [.110, .124, .122, .112, .117, .127, .124, .104, .076, .058]); c = np.interp(z, n, [.0, .008, .006, .0, -.004, -.004, .006, .014, .018, .016])
    q = (np.abs(X / w) ** 2.35 + np.abs((P[1] - c) / d) ** 2.35) ** (1 / 2.35); g = (q - 1) * np.minimum(w, d) * .93
    return yk(yk(g, z - 1.505, .02), .83 - z, .05)
def kirisik(P, u, f, s, tohum):
    """Kumaş kıvrımı: u yönünde sık, dik yönde uzun, keskin sırtlı. u: eksen boyunca metre."""
    w = u + .035 * (gurultu(P, 6, tohum + 2) - .5) * 2; Q = (P[0] * f * .30 + w * f * .15, P[1] * f * .30, w * f); a = 1 - np.abs(2 * gurultu(Q, 1., tohum) - 1); b = 1 - np.abs(2 * gurultu(Q, 1.9, tohum + 1) - 1); return s * (1.25 * a ** 3 + .45 * b ** 2 - .35)
def tulum(P):
    X = np.abs(P[0]); Q = (X, P[1], P[2]); t = govde(P, X); b1, u1 = konik(Q, KALCA, DIZ, .104, .080); b2, u2 = konik(Q, DIZ, AYAK, .080, .075); b2 = np.maximum(b2, .098 - P[2] - .0)
    bacak = yb(b1, b2, .03); d = yb(t, bacak, .045)
    k1, v1 = konik(Q, OM, DR, .073, .060); k2, v2 = konik(Q, DR, BL, .060, .050); kol = yb(k1, k2, .025); om = konik(Q, (.07, .014, 1.458), OM, .062, .068)[0]; d = yb(yb(d, om, .04), kol, .038)
    n = gurultu(P, 7, 1) - .5; d = d - .010 * n - .004 * (gurultu(P, 19, 2) - .5)
    za = lambda c, w: np.exp(-((P[2] - c) / w) ** 2); bm = ss(.03, -.005, bacak); km = ss(.02, -.005, kol) * ss(.17, .20, X)
    d = d - bm * (kirisik(P, P[2], 34, .0150, 3) * (za(.505, .075) + .9 * za(.16, .07) + .55 * za(.86, .07)) + kirisik(P, P[2] + X * .9, 15, .0085, 5))
    s = (Q[0] - DR[0]) * KD[0] + (Q[2] - DR[2]) * KD[2]; d = d - km * (kirisik(P, s, 38, .0135, 7) * (np.exp(-(s / .07) ** 2) + .8 * np.exp(-((s - .2) / .05) ** 2) + .5 * np.exp(-((s + .22) / .05) ** 2)) + kirisik(P, s, 17, .0070, 8))
    # manşet ve paça dikişi, cep, yaka
    d = d - .003 * km * np.exp(-((s - .236) / .012) ** 4) - .003 * bm * np.exp(-((P[2] - .122) / .014) ** 4)
    c = np.maximum(np.abs(P[2] - .72) - .085, np.abs(P[1] + .01) - .062); d = d - .007 * bm * ss(.004, -.004, c) * ss(.12, .16, X); d = d - .004 * bm * ss(.003, -.003, np.maximum(np.abs(P[2] - .785) - .022, np.abs(P[1] + .01) - .066)) * ss(.12, .16, X)
    y = np.sqrt((P[0] / .066) ** 2 + ((P[1] - .016) / .064) ** 2); yaka = np.maximum(np.abs(y - 1) * .064 - .006, np.abs(P[2] - 1.505 - P[1] * .25) - .028); return yb(d, yaka, .012)
def yelek(P):
    X = np.abs(P[0]); Q = (X, P[1], P[2]); g = govde(P, X); om = konik(Q, (.05, .014, 1.462), (.165, .012, 1.452), .064, .062)[0]; d = yb(g, om, .04) - .0165
    d = d - .006 * (gurultu(P, 8, 21) - .5) - kirisik(P, P[2] * .8 + X * .7, 12, .0038, 23) * ss(1.46, 1.3, P[2])
    fer = np.exp(-(P[0] / .006) ** 2) * ss(-.02, -.06, P[1]); d = d - .003 * fer
    for z, h in ((1.30, .062), (1.105, .075)): # cepler
        c = np.maximum(np.abs(P[2] - z) - h * .8, np.abs(X - .088) - .050); d = d - .008 * ss(.004, -.004, c) * ss(-.03, -.07, P[1]); c = np.maximum(np.abs(P[2] - z - h * .62) - .017, np.abs(X - .088) - .054); d = d - .004 * ss(.003, -.003, c) * ss(-.03, -.07, P[1])
    s = (Q[0] - OM[0]) * KD[0] + (Q[2] - OM[2]) * KD[2]; e = np.sqrt((Q[0] - OM[0] - s * KD[0]) ** 2 + (P[1] - .012) ** 2 + (Q[2] - OM[2] - s * KD[2]) ** 2)
    d = yk(d, X - .192 + .30 * kis(1.40 - P[2], 0, .1) * 0, .008); d = yc(d, np.maximum(e - .088, -.022 - s), .010); d = yk(d, 1.005 - P[2] + .004 * np.sin(P[0] * 40), .010)
    boy = np.sqrt((P[0] / (.082)) ** 2 + ((P[1] - .012) / .084) ** 2); vy = np.maximum((X - .012 - (P[2] - 1.33) * .42), P[1] + .02); d = yc(d, np.maximum(boy - 1, 0) * .08 + np.minimum(boy - 1, 0) * .08 if False else (boy - 1) * .08, .008); return yc(d, np.maximum(vy, 1.33 - P[2]), .008)
v = .0062 if HIZLI else .0042; mn = (-.62, -.21, .06); P = izgara(mn, (.62, .21, 1.56), v)
P = [x.astype(F) for x in P]; ob = {}
ob['tulum'] = orgu('tulum', tulum(P), mn, v, m['tulum'], 52000, 1)
mn = (-.26, -.22, .96); vv = v * .8; P = izgara(mn, (.26, .21, 1.56), vv); ob['yelek'] = orgu('yelek', yelek(P), mn, vv, m['yelek'], 26000, 1)
X = np.abs(P[0]); g = govde(P, X) - .021; kemer = np.maximum(np.abs(g) - .0035, np.abs(P[2] - .985) - .024); ob['kemer'] = orgu('kemer', kemer - .001, mn, vv, m['kemer'], 6000)
# Eller
def el_ekle(ad, poz, kac):
    ve = .0021 if not HIZLI else .003; mn = (-.075, -.075, -.115); P = izgara(mn, (.20, .085, .05), ve); return orgu(ad, EL.el_sdf(P, **poz), mn, ve, m['eldiven'], kac, 1)
for i in (1, -1):
    o = el_ekle('el%d' % i, EL.RAHAT, 9000); # yerel -> dünya: X=kol yönü, Z=el sırtı dışa, Y=başparmak öne(-y)
    kx = Vector((KD[0], 0, KD[2])); kz = Vector((np.cos(A35), 0, np.sin(A35))); ky = kz.cross(kx)
    if ky.y > 0: ky = -ky
    M4 = Matrix((kx, ky, kz)).transposed().to_4x4(); M4.translation = Vector(BL) + kx * .035
    for q in o.data.vertices: p = M4 @ q.co; q.co = (p.x * i, p.y, p.z)
    if (Matrix((kx, ky, kz)).determinant() < 0) != (i < 0): o.data.flip_normals()
    ob['el%d' % i] = o
# Botlar
def bot(P):
    x = P[0]; b = kutu(P, (.0, -.045, .030), (.047, .145, .024), .022); ko = konik(P, (0, .045, .085), (0, -.115, .052), .050, .040)[0]; u = konik(P, (0, .04, .07), (0, .024, .30), .053, .060)[0]; u = np.maximum(u, P[2] - .285); d = yb(yb(b, ko, .02), u, .035); d = np.maximum(d, -P[2])
    d = d - .003 * ss(-.095, -.105, P[1]) * ss(.030, .045, P[2]) - kirisik(P, P[2] + P[1] * .8, 45, .0045, 31) * np.exp(-((P[2] - .115) / .04) ** 2) - .0025 * np.exp(-((P[2] - .275) / .010) ** 4)
    ta = kutu(P, (0, -.045, .014), (.052, .152, .014), .012); ta = np.maximum(ta, -(np.abs(((P[1] * 46) % 1) - .5) * .022 - .0035 + np.maximum(P[2] - .009, 0) * 2)); return np.minimum(d, ta)
vb = .0036 if not HIZLI else .005; mn = (-.075, -.215, -.01); P = izgara(mn, (.075, .125, .31), vb)
for i in (1, -1):
    o = orgu('bot%d' % i, bot((P[0] * i, P[1], P[2])), mn, vb, m['bot'], 9000); 
    a = np.radians(7) * i
    for q in o.data.vertices: x, y = q.co.x, q.co.y; q.co.x = x * np.cos(a) - y * np.sin(a) + AYAK[0] * i; q.co.y = x * np.sin(a) + y * np.cos(a)
    ob['bot%d' % i] = o
# Baş
def bas(P):
    X = np.abs(P[0]); Q = (X, P[1], P[2]); d = elips(P, (0, .012, 1.668), (.077, .098, .104)); d = yb(d, elips(P, (0, -.030, 1.602), (.058, .062, .062)), .035); d = yb(d, elips(P, (0, -.076, 1.560), (.024, .021, .018)), .028); d = yb(d, konik(Q, (.050, -.004, 1.585), (.022, -.066, 1.560), .017, .016)[0], .025)
    d = yb(d, elips(Q, (.044, -.062, 1.632), (.024, .024, .022)), .022); d = yb(d, konik(Q, (0, -.092, 1.684), (.046, -.074, 1.688), .013, .010)[0], .016)
    d = yc(d, elips(Q, (.031, -.103, 1.660), (.020, .017, .0135)), .012); go = np.sqrt((X - .031) ** 2 + (P[1] + .0785) ** 2 + (P[2] - 1.658) ** 2) - .0137; kap = np.maximum(go - .0016, -np.maximum(np.abs(P[2] - 1.657 + (X - .031) ** 2 * 9) - .0050, -.4) * 1. ); d = yb(d, kap, .003)
    bur = konik(P, (0, -.092, 1.668), (0, -.119, 1.628), .0085, .0125)[0]; bur = yb(bur, elips(Q, (.0125, -.106, 1.624), (.0085, .012, .0085)), .007); d = yb(d, bur, .012); d = yc(d, elips(Q, (.0068, -.111, 1.6155), (.0038, .006, .005)), .003)
    d = yb(d, elips(P, (0, -.086, 1.596), (.030, .020, .022)), .014); u = P[2] - (1.5935 - 4.5 * X ** 2 + .0012 * np.cos(X * 260)); ds = konik(Q, (0, -.1035, 1.5975), (.021, -.0945, 1.5945), .0050, .0026)[0]; da = konik(Q, (0, -.1030, 1.5880), (.019, -.0945, 1.5915), .0062, .0028)[0]; d = yb(yb(d, ds, .004), da, .004); d = d + .0022 * np.exp(-(u / .0011) ** 2) * ss(.027, .021, X) * ss(-.085, -.092, P[1])
    d = yb(d, konik(P, (0, .020, 1.47), (0, .016, 1.60), .060, .056)[0], .025); d = yb(d, elips(P, (0, -.036, 1.525), (.013, .014, .016)), .02)
    k = elips(Q, (.0815, .016, 1.642), (.0085, .0185, .031)); k = yc(k, elips(Q, (.0895, .012, 1.645), (.006, .0105, .021)), .004); d = yb(d, k, .006); return d - .0006 * (gurultu(P, 150, 41) - .5)
vh = .0019 if not HIZLI else .003; mn = (-.105, -.14, 1.455); P = izgara(mn, (.105, .125, 1.79), vh); ob['bas'] = orgu('bas', bas(P), mn, vh, m['ten'], 26000)
X = np.abs(P[0]); D = np.sqrt((X - .031) ** 2 + (P[1] + .0785) ** 2 + (P[2] - 1.658) ** 2) - .0133; ob['goz'] = orgu('goz', D, mn, vh, m['goz'], 3000)
# Saç (baretsiz sınıf sahnesi için)
Q = (X, P[1], P[2]); hd = elips(P, (0, .014, 1.671), (.0835, .1045, .1105)); hs = np.interp(P[1], [-.105, -.075, -.050, -.032, .000, .034, .060, .095], [1.742, 1.733, 1.700, 1.660, 1.668, 1.625, 1.585, 1.562]).astype(F); akis = gurultu((P[0] * 300, P[1] * 45 + P[2] * 25, P[2] * 90), 1, 61); hd = hd - .0050 * (gurultu(P, 34, 62) - .5) - .0030 * (akis - .5) - .004 * ss(1.72, 1.77, P[2]); hd = yk(hd, hs + .010 * (gurultu((P[0] * 170, P[1] * 60, P[2] * 20), 1, 63) - .5) - P[2], .005); hd = yc(hd, elips(Q, (.0835, .010, 1.642), (.012, .021, .033)), .004); ob['sac'] = orgu('sac', hd, mn, vh, m['sac'], 26000)
# Yarım yüz maskesi, gözlük, kulaklık (ayrı malzeme: sahnede açılıp kapatılabilir)
Q = (X, P[1], P[2]); yz = bas(P); ms = elips(P, (0, -.088, 1.596), (.043, .050, .044)); ms = yk(ms, -.052 - .0 - P[1] * 1 - .3 * X if False else P[1] + .052 - X * .35, .006); ms = np.maximum(ms, -yz + .0005); ms = yb(ms, konik(P, (0, -.12, 1.590), (0, -.146, 1.584), .0165, .015)[0], .008); ob['maske'] = orgu('maske', ms - .0012, mn, vh, m['maske'], 9000)
def filt(P):
    X = np.abs(P[0]); c, e = np.array([.050, -.112, 1.585]), np.array([.62, -.70, -.35]); e = e / np.linalg.norm(e); t = (X - c[0]) * e[0] + (P[1] - c[1]) * e[1] + (P[2] - c[2]) * e[2]; r = np.sqrt(np.maximum((X - c[0]) ** 2 + (P[1] - c[1]) ** 2 + (P[2] - c[2]) ** 2 - t * t, 0)); d = np.maximum(np.abs(t - .012) - .013, r - .031 + .0012 * np.sin(np.arctan2(P[2] - c[2], P[1] - c[1]) * 26)); return np.maximum(d, -np.maximum(np.maximum(.021 - t, np.abs((r * 190) % 1 - .5) / 190 - .0011), r - .026)) - .0008
mn2 = (-.12, -.185, 1.52); P2 = izgara(mn2, (.12, -.05, 1.65), vh); ob['filtre'] = orgu('filtre', filt(P2), mn2, vh, m['filtre'], 9000)
def gzl(P, ic):
    X = np.abs(P[0]); q = ((np.abs(P[0]) / .074) ** 3.2 + (np.abs(P[2] - 1.662) / .036) ** 3.2) ** (1 / 3.2); on = P[1] + .108 - 7.2 * X ** 2 * 1.35
    if ic: return np.maximum((q - .90) * .036, np.abs(on + .010) - .0016)
    return np.maximum(np.maximum((q - 1.04) * .036, -(q - .90) * .036), np.maximum(-on - .014, on - .034)) - .0015
b_ = bas(P); ob['gozluk'] = orgu('gozluk', np.maximum(gzl(P, 0), -b_), mn, vh, m['gozluk'], 8000); ob['gcam'] = orgu('gcam', gzl(P, 1), mn, vh, m['gozluk_cam'], 4000)
ka = np.maximum(np.abs(elips(P, (0, .012, 1.668), (.0805, .1015, .107))) - .0016, np.abs(P[2] - 1.662 + (P[1] + .02) * .0) - .010); ka = np.maximum(ka, -P[1] - .062); ob['gkay'] = orgu('gkay', ka, mn, vh, m['gozluk'], 5000)
mn3 = (-.135, -.05, 1.58); P3 = izgara(mn3, (.135, .08, 1.72), vh); X3 = np.abs(P3[0]); ku = elips((X3, P3[1], P3[2]), (.094, .014, 1.645), (.026, .036, .045)); ku = yk(ku, .082 - X3, .004); ku = yb(ku, np.maximum(elips((X3, P3[1], P3[2]), (.086, .014, 1.645), (.018, .040, .049)), X3 - .092), .003); ob['kulaklik'] = orgu('kulaklik', ku, mn3, vh, m['kulaklik'], 7000)
# Baret: parametrik kabuk
def baret():
    nu, nv = 144, 46; V, Fc = [], []; c = np.array([0, .012, 1.694])
    for j in range(nv + 8):
        for i in range(nu):
            f = i / nu * 2 * np.pi; s, k = np.sin(f), -np.cos(f)
            if j <= nv:
                t = (1 - j / nv) * np.pi / 2; ct, st = np.cos(t) ** .86, np.sin(t) ** .92; r = np.array([.1085 * ct * s, .1385 * ct * k, .118 * st]); x = r[0]; sol = st ** 1.2 * (1 - np.exp(-((ct) / .15) ** 2) * 0)
                kab = .0062 * np.exp(-(x / .0095) ** 4) + .0042 * (np.exp(-((abs(x) - .036) / .0062) ** 4)); kab *= np.clip((st - .22) / .3, 0, 1) ** .7; ny = r / (np.array([.1085, .1385, .118]) ** 2); ny /= np.linalg.norm(ny) + 1e-9; r = r + ny * kab
                if j > nv - 6: r[2] -= 0
            else:
                q = (j - nv) / 7; e = np.array([.1085 * s, .1385 * k, 0]); u = np.array([s / .1085, k / .1385, 0]); u /= np.linalg.norm(u); on = max(0, -k); w = .010 + .034 * on ** 3; r = e + u * w * q; r[2] = -.004 * q - .010 * on ** 2 * q ** 1.5 + .0035 * (q > .85)
            V.append(tuple(c + r)); 
    for j in range(nv + 7):
        for i in range(nu): a, b = j * nu + i, j * nu + (i + 1) % nu; Fc.append((a, a + nu, b + nu, b))
    me = bpy.data.meshes.new('baret'); me.from_pydata(V, [], Fc); o = bpy.data.objects.new('baret', me); bpy.context.scene.collection.objects.link(o); w = o.modifiers.new('w', 'WELD'); w.merge_threshold = .0003; s = o.modifiers.new('s', 'SOLIDIFY'); s.thickness = .0028; s.offset = -1; b = o.modifiers.new('b', 'BEVEL'); b.width = .0009; b.segments = 2; b.angle_limit = .7; o.data.materials.append(m['baret']); uygula(o); return o
ob['baret'] = baret()
def ekle(ad, f, mt, **k):
    f(**k); o = bpy.context.active_object; o.name = ad; ata(o, m[mt]); return o
def cubuk(ad, noktalar, r, mt, res=3):
    c = bpy.data.curves.new(ad, 'CURVE'); c.dimensions = '3D'; c.bevel_depth = r; c.bevel_resolution = res; c.resolution_u = 8; s = c.splines.new('BEZIER'); s.bezier_points.add(len(noktalar) - 1)
    for b, p in zip(s.bezier_points, noktalar): b.co = p; b.handle_left_type = b.handle_right_type = 'AUTO'
    o = bpy.data.objects.new(ad, c); bpy.context.scene.collection.objects.link(o); c.materials.append(m[mt]); uygula_egri(o); return bpy.data.objects[ad + '_m']
def uygula_egri(o):
    dg = bpy.context.evaluated_depsgraph_get(); dg.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); n = bpy.data.objects.new(o.name + '_m', me); bpy.context.scene.collection.objects.link(n); bpy.data.objects.remove(o)
    for f in me.polygons: f.use_smooth = True
# Baş lambası
LK = Vector((0, -.143, 1.752)); eg = np.radians(12); yn = Vector((0, -np.cos(eg), -np.sin(eg)))
def sil(ad, c, eks, r, h, mt, n=40, w=.0015):
    o = ekle(ad, bpy.ops.mesh.primitive_cylinder_add, mt, radius=r, depth=h, vertices=n, location=c); o.rotation_euler = Vector(eks).to_track_quat('Z', 'Y').to_euler(); pah(o, w); bpy.context.view_layer.update(); return o
bz = [sil('lg', LK, yn, .029, .030, 'kara_bas'), sil('lc', LK + yn * .017, yn, .0315, .010, 'halka'), sil('ln', LK + yn * .0215, yn, .0255, .0025, 'lens', w=.0004), sil('ld', LK + Vector((0, 0, .030)), (0, 0, 1), .006, .010, 'kara_bas')]
o = ekle('lb', bpy.ops.mesh.primitive_cube_add, 'kara_bas', size=1, location=LK + Vector((0, .024, -.004))); o.scale = (.034, .030, .040); pah(o, .004); bz.append(o)
kab = cubuk('kablo', [LK + Vector((0, .012, .024)), (.022, -.06, 1.822), (.030, .06, 1.80), (.022, .152, 1.70), (.030, .13, 1.56), (.045, .148, 1.40), (.075, .150, 1.2), (.095, .158, 1.03)], .0032, 'kara_bas'); ob['kablo'] = kab
cene = cubuk('cene', [(.094, .0, 1.70), (.080, -.018, 1.62), (.045, -.05, 1.553), (0, -.070, 1.537), (-.045, -.05, 1.553), (-.080, -.018, 1.62), (-.094, .0, 1.70)], .0026, 'kara_bas')
# Kemer donanımı
pil = ekle('pil', bpy.ops.mesh.primitive_cube_add, 'kara', size=1, location=(.095, .170, .985)); pil.scale = (.105, .046, .125); pah(pil, .014, 5); tk = ekle('toka', bpy.ops.mesh.primitive_cube_add, 'metal', size=1, location=(0, -.146, .985)); tk.scale = (.058, .008, .046); pah(tk, .003)
tel = ekle('telsiz', bpy.ops.mesh.primitive_cube_add, 'kara', size=1, location=(.092, -.168, 1.345)); tel.scale = (.052, .032, .098); pah(tel, .006, 3); ant = sil('anten', (.110, -.166, 1.435), (0, 0, 1), .0055, .095, 'kara', 16)
for q in range(5): o = ekle('tz%d' % q, bpy.ops.mesh.primitive_cube_add, 'metal', size=1, location=(.092, -.1845, 1.330 + q * .008)); o.scale = (.030, .002, .003); bz.append(o); o['b'] = 2
# Ağırlıklar
def agirlik(p):
    n = len(p); W = np.zeros((n, 17), 'f8'); x, y, z = p[:, 0], p[:, 1], p[:, 2]; X = np.abs(x); s = np.stack([X, y, z], 1) - OM; al = s @ KD; dk = np.linalg.norm(s - al[:, None] * KD, axis=1); a = ss(.105, .072, dk) * ss(-.045, .055, al); a = np.maximum(a, ss(.20, .235, X) * (z > .75))
    e = ss(.285 - .045, .285 + .045, al); h = ss(.547 - .012, .547 + .022, al); poz = x > 0
    for i, u in ((5, poz), (8, ~poz)): W[:, i] = a * (1 - e) * u; W[:, i + 1] = a * e * (1 - h) * u; W[:, i + 2] = a * e * h * u
    r = 1 - a; b = ss(.985, .845, z) * r; yan = ss(-.022, .022, x); d = ss(.565, .445, z); f = ss(.125, .085, z)
    for i, u in ((11, yan), (14, 1 - yan)): W[:, i] += b * u * (1 - d); W[:, i + 1] += b * u * d * (1 - f); W[:, i + 2] += b * u * d * f
    r = r - b; A = ss(.98, 1.08, z); B = ss(1.12, 1.25, z); C = ss(1.455, 1.51, z); D = ss(1.515, 1.565, z); W[:, 0] += r * (1 - A); W[:, 1] += r * A * (1 - B); W[:, 2] += r * B * (1 - C); W[:, 3] += r * C * (1 - D); W[:, 4] += r * D; return W
def bagla(o, k=None):
    me = o.data; p = np.empty(len(me.vertices) * 3, 'f4'); me.vertices.foreach_get('co', p); p = p.reshape(-1, 3); MM = np.array(o.matrix_world); p = p @ MM[:3, :3].T + MM[:3, 3]; W = agirlik(p) if k is None else np.eye(17)[np.full(len(p), k)]; sr = np.argsort(-W, 1)[:, :4]; w = np.take_along_axis(W, sr, 1)
    for ad, d in (('_kemik', sr), ('_agirlik', w)): a = me.attributes.new(ad, 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', d.astype('f4').ravel())
bpy.context.view_layer.update()
sb = dict(bas=None, sac=4, goz=4, maske=4, filtre=4, gozluk=4, gcam=4, gkay=4, kulaklik=4, baret=4, kemer=0, kablo=None, cene=4, pil=0, toka=0, telsiz=2, anten=2, bot1=13, **{'bot-1': 16}); 
hepsi = [o for o in bpy.context.scene.objects if o.type == 'MESH']
for o in hepsi:
    if o.modifiers: uygula(o)
    k = sb.get(o.name.replace('_m', ''), 'yok')
    if o.name.startswith('bot'): k = None
    if k == 'yok': k = None if o.name in ('tulum', 'yelek', 'el1', 'el-1') else (2 if o.get('b') == 2 else 4)
    bagla(o, k)
if '--gor' in sys.argv or HIZLI:
    if HIZLI:
        for o in hepsi:
            o.hide_render = '--sinif' in sys.argv and o.data.materials[0].name in ('maske', 'filtre', 'kulaklik', 'gozluk', 'gozluk_cam', 'baret', 'kara_bas', 'halka', 'lens')
    D_ = os.path.join(KOK, 'onizleme'); onizle(D_ + '/isci_a.png', (0, 0, .92), 4.4, (28, 8), 70, 700, 1000, ornek=24); onizle(D_ + '/isci_b.png', (0, -.02, 1.62), 1.1, (32, 4), 70, 900, 800, ornek=24)
    onizle(D_ + '/isci_c.png', (0, 0, 1.25), 2.2, (155, 12), 70, 800, 800, ornek=24)
else:
    disa_aktar('isci', hepsi, ao_isin=12, ao_boy=.22, ankraj=dict(lamba=LK + yn * .024, lamba_yon=yn, omuz=OM, dirsek=DR, bilek=BL, kalca=KALCA, diz=DIZ, ayak=AYAK, kemer_yan=(-.165, -.06, .955), agiz=(0, -.108, 1.592)))

print('SURE', round(time.time() - T0_))
