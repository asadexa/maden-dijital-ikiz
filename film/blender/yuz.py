"""Gerçekçi yüzler: MPFB (MakeHuman) eklentisiyle üretilir, js/model/yuz_*.js olarak yazılır.
Gerekli: MPFB 2.0.18 ve makehuman_system_assets_cc0 (CC0) kurulu bir Blender profili (BLENDER_USER_RESOURCES).
Çalıştırma: blender -b -P yuz.py -- <geçici klasör>   (dokular oraya png olarak yazılır, ffmpeg ile sıkıştırılıp gömülür)"""
import bpy, os, sys, json, base64, subprocess
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
KOK = os.path.dirname(os.path.abspath(__file__)); CIKTI = os.path.join(KOK, '..', 'js', 'model'); GEC = sys.argv[sys.argv.index('--') + 1]
from bl_ext.user_default.mpfb.services.humanservice import HumanService as H
from bl_ext.user_default.mpfb.services.targetservice import TargetService as T
from bl_ext.user_default.mpfb.services.clothesservice import ClothesService as C
from bl_ext.user_default.mpfb.services.locationservice import LocationService as L
D = L.get_user_data(); HD = L.get_mpfb_data('targets')
def ss(a, b, x): x = np.clip((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)
def oku(o):
    dg = bpy.context.evaluated_depsgraph_get(); dg.update(); e = o.evaluated_get(dg); m = e.to_mesh(); M = np.array(o.matrix_world); n = len(m.vertices); p = np.empty(n * 3, 'f4'); m.vertices.foreach_get('co', p); p = p.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]; r = dict(p=p); m.calc_loop_triangles()
    nl = len(m.loops); a = np.empty(nl * 3, 'f4'); m.corner_normals.foreach_get('vector', a); r['n'] = a.reshape(-1, 3); a = np.empty(nl, 'i4'); m.loops.foreach_get('vertex_index', a); r['lv'] = a; a = np.empty(nl * 2, 'f4'); m.uv_layers[0].data.foreach_get('uv', a); r['uv'] = a.reshape(-1, 2); a = np.empty(len(m.loop_triangles) * 3, 'i4'); m.loop_triangles.foreach_get('loops', a); r['t'] = a.reshape(-1, 3); e.to_mesh_clear(); return r
def doku(kaynak, ad, kutu, boy, alfa):
    x0, y0, x1, y1 = kutu; g = os.path.join(GEC, ad + ('.webp' if alfa else '.jpg')); f = f'crop=iw*{x1 - x0:.5f}:ih*{y1 - y0:.5f}:iw*{x0:.5f}:ih*{1 - y1:.5f},scale={boy}:{boy}:flags=lanczos'
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', kaynak, '-vf', f] + (['-c:v', 'libwebp', '-quality', '86', '-pix_fmt', 'yuva420p'] if alfa else ['-q:v', '3']) + [g], check=True); b = open(g, 'rb').read(); print('  doku', ad, len(b) // 1024, 'KB'); return ('data:image/webp;base64,' if alfa else 'data:image/jpeg;base64,') + base64.b64encode(b).decode()
def yuz(ad, makro, deri, sac, kas, goz, hedefler=()):
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    b = H.create_human(mask_helpers=True, detailed_helpers=True, extra_vertex_groups=True, feet_on_ground=True, scale=.1, macro_detail_dict=makro)
    for h, k in hedefler: T.load_target(b, os.path.join(HD, h + '.target.gz'), weight=k, name=h.split('/')[-1])
    par = {}
    for tip, k, yol in (('Eyes', 'goz', 'eyes/high-poly/high-poly'), ('Eyebrows', 'kas', f'eyebrows/{kas}/{kas}'), ('Eyelashes', 'kirpik', 'eyelashes/eyelashes02/eyelashes02'), ('Hair', 'sac', f'hair/{sac}/{sac}')):
        q = set(bpy.data.objects); H.add_mhclo_asset(os.path.join(D, yol + '.mhclo'), b, asset_type=tip, subdiv_levels=0, material_type='MAKESKIN'); par[k] = (set(bpy.data.objects) - q).pop()
    par['ten'] = b; bd = b.modifiers.new('alt', 'SUBSURF'); bd.levels = bd.render_levels = 1
    if ad == 'yuz_a': par['sac'].modifiers.new('alt', 'SUBSURF').levels = 1
    temel = {k: oku(o) for k, o in par.items()}
    # Göz merkezleri mevcut baret ve gözlüğe oturacak şekilde taşınır
    e = temel['goz']['p']; sag = e[e[:, 0] > 0]; oc = np.array([(sag[:, 0].min() + sag[:, 0].max()) / 2, (sag[:, 1].min() + sag[:, 1].max()) / 2, (sag[:, 2].min() + sag[:, 2].max()) / 2]); s = .0310 / oc[0]; s = float(np.clip(s, .97, 1.03)); kay = np.array([0, -.0790 - oc[1] * s, 1.6575 - oc[2] * s]); don = lambda p: p * s + kay; gm = don(oc); print(ad, 'ölçek', round(s, 3), 'göz', gm.round(4))
    delta = {}
    for d, L_ in (('kirp', [('eye-left-closure', 1.), ('eye-right-closure', 1.)]), ('gul', [('mouth-corner-puller', .55), ('eye-left-slit', .18), ('eye-right-slit', .18)])):
        for h, k in L_: T.load_target(b, os.path.join(HD, 'expression/units/caucasian/' + h + '.target.gz'), weight=k, name=d + h)
        for k in ('kirpik', 'kas'): C.fit_clothes_to_human(par[k], b)
        for k in ('ten', 'kirpik', 'kas'): delta[k, d] = (oku(par[k])['p'] - temel[k]['p']) * s
        for h, k in L_: b.data.shape_keys.key_blocks[d + h].value = 0.
        for k in ('kirpik', 'kas'): C.fit_clothes_to_human(par[k], b)
    kay_ = {'ten': deri, 'goz': f'eyes/materials/{goz}_eye.png', 'kas': f'eyebrows/{kas}/{kas}.png', 'kirpik': 'eyelashes/eyelashes02/eyelashes02.png', 'sac': f'hair/{sac}/{sac}_diffuse.png'}
    tum = []; veri = b''; parca = []; tex = {}
    for k in ('ten', 'goz', 'kas', 'kirpik', 'sac'):
        r = temel[k]; p = don(r['p']); t = r['t']; q = p[r['lv'][t]]
        if k == 'ten': o = q.mean(1); t = t[(o[:, 2] > 1.425) & (np.abs(o[:, 0]) < .125) & (o[:, 1] > -.16)]
        r['P'] = p; r['T'] = t; tum.append(p[r['lv'][t]].reshape(-1, 3))
    A = np.concatenate(tum); mn, mx = A.min(0), A.max(0); boy = mx - mn; ka = np.concatenate([tum[0], tum[4]]); bvh = BVHTree.FromPolygons([Vector(x) for x in ka], [(i, i + 1, i + 2) for i in range(0, len(ka), 3)]); rng = np.random.default_rng(3); yon = rng.normal(size=(24, 3)); yon /= np.linalg.norm(yon, axis=1, keepdims=True)
    for k in ('ten', 'goz', 'kas', 'kirpik', 'sac'):
        r = temel[k]; T_ = r['T'].ravel(); vi = r['lv'][T_]; P = r['P'][vi]; Nn = r['n'][T_]; uv = r['uv'][T_].copy(); ku = (max(0, uv[:, 0].min() - .004), max(0, uv[:, 1].min() - .004), min(1, uv[:, 0].max() + .004), min(1, uv[:, 1].max() + .004)); uv = (uv - ku[:2]) / (np.array(ku[2:]) - ku[:2])
        tex[k] = doku(os.path.join(D, kay_[k]), f'{ad}_{k}', ku, {'ten': 2048, 'goz': 512, 'kas': 512, 'kirpik': 512, 'sac': 1024}[k], k != 'ten')
        qp = np.round((P - mn) / boy * 65535).astype('i8'); qn = np.clip(np.round(Nn * 127), -127, 127).astype('i8'); qu = np.clip(np.round(uv * 65535), 0, 65535).astype('i8'); an = np.ascontiguousarray(np.hstack([qp, qn, qu])); _, ilk, ters = np.unique(an, axis=0, return_index=True, return_inverse=True); ters = ters.ravel(); n = len(ilk); ao = np.full(n, 127, 'i1')
        if k in ('ten', 'sac'):
            for i, j in enumerate(ilk):
                h = 0.
                for dd in yon + Nn[j] * 1.02:
                    c = bvh.ray_cast(Vector(P[j] + Nn[j] * .001), Vector(dd), .06)
                    if c[0] is not None: h += 1 - c[3] / .06
                ao[i] = int(127 * (1 - .8 * h / 24))
        Q = np.zeros((n, 4), 'u2'); Q[:, 0], Q[:, 1], Q[:, 2] = qp[ilk][:, 0], qp[ilk][:, 2], 65535 - qp[ilk][:, 1]; B = np.zeros((n, 4), 'i1'); B[:, 0], B[:, 1], B[:, 2], B[:, 3] = qn[ilk][:, 0], qn[ilk][:, 2], -qn[ilk][:, 1], ao
        z = P[ilk][:, 2]; W = np.zeros((n, 4)); C1 = ss(1.455, 1.51, z); D1 = ss(1.515, 1.565, z) if k == 'ten' else np.ones(n); C1 = C1 if k == 'ten' else np.ones(n); W[:, 0] = C1 * D1; W[:, 1] = C1 * (1 - D1); W[:, 2] = 1 - C1; w = np.round(W * 255).astype('i4'); w[:, 0] += 255 - w.sum(1); K = np.tile(np.array([4, 3, 2, 0], 'u1'), (n, 1))
        t = {'m': k, 'v': n, 'i': len(ters), 'b': len(veri), 'k': 1, 'u': 1}; veri += Q.tobytes() + B.tobytes() + K.tobytes() + np.clip(w, 0, 255).astype('u1').tobytes() + qu[ilk].astype('u2').tobytes()
        if (k, 'kirp') in delta:
            t['d'] = 2
            for d in ('kirp', 'gul'): x = delta[k, d][vi][ilk] / .04 * 32767; X = np.zeros((n, 4), 'i2'); X[:, 0], X[:, 1], X[:, 2] = np.clip(x[:, 0], -32767, 32767), np.clip(x[:, 2], -32767, 32767), np.clip(-x[:, 1], -32767, 32767); veri += X.tobytes()
        veri += ters.astype('u4').tobytes(); parca.append(t); print('  ', k, len(ters) // 3, 'üçgen')
    J = {'p': parca, 'mn': [float(mn[0]), float(mn[2]), float(-mx[1])], 'boy': [float(boy[0]), float(boy[2]), float(boy[1])], 'a': {'goz': [float(gm[0]), float(gm[2]), float(-gm[1])]}, 'x': tex}
    with open(os.path.join(CIKTI, ad + '.js'), 'w', encoding='utf8', newline='\n') as f: f.write(f'(self.MODEL||={{}}).{ad}={json.dumps(J, separators=(",", ":"))};MODEL.{ad}.d="{base64.b64encode(veri).decode()}";\n')
    print('MODEL', ad, os.path.getsize(os.path.join(CIKTI, ad + '.js')) // 1024, 'KB')
IRK = dict(asian=.10, caucasian=.90, african=0.)
yuz('yuz_a', dict(gender=1., age=.48, muscle=.60, weight=.52, proportions=.6, height=.55, cupsize=.5, firmness=.5, race=IRK), 'skins/young_caucasian_male/young_lightskinned_male_diffuse.png', 'short02', 'eyebrow001', 'brown')
yuz('yuz_b', dict(gender=1., age=.70, muscle=.62, weight=.62, proportions=.45, height=.55, cupsize=.5, firmness=.5, race=dict(asian=.12, caucasian=.80, african=.08)), 'skins/middleage_caucasian_male/middleage_lightskinned_male_diffuse.png', 'short04', 'eyebrow003', 'brown')
