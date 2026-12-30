"""Galeri ağını web sayfasına gömülecek veriye çevirir: yüzey, pişmiş ışık, tahkimat, ölçüler."""
import base64, zlib
from pathlib import Path
import numpy as np
import open3d as o3d
from scipy.spatial import cKDTree
import galeri as G

KOK = Path(__file__).parents[1] / "data"
DOKU = {"yduvar": "quarry_wall_02", "ytaban": "rocks_ground_08"}
MODEL = ["y_kamyon", "y_yukleyici", "y_jumbo", "y_siginak", "y_agiz", "y_fan", "y_kacis"]
PARCA = 45.0             # m, ekrana sığmayan parçalar çizilmesin diye bölme boyu
EN_COK_UCGEN = 420_000

# Yalnız örnek plan için temsilî makineler (yerel koordinat; yön: kuzeyden saat yönünün tersine radyan)
ORNEK = {
    "sabit": [["y_jumbo", None, None, None, None], ["y_siginak", 240, 111.5, 245, 0], ["y_siginak", 240, 111.5, 220, 0], ["y_siginak", 240, 111.5, 195, 0],
              ["y_kamyon", 184, 106, 195, 1.5708]],
    "yukleyici": [115, 132, 220, 0, 6.5],
    # kamyon: ileri, geri manevra, ileri; son nokta ilkine döner
    "kamyon": {"giris": ["Rampa 270–245", "Rampa 245–220"], "kat": 220,
               "gir": [[196, 78], [196, 97], [194.5, 102], [190, 105.5], [184, 106]], "geri": [[184, 106], [190, 106.5], [194.5, 110], [196, 115], [196, 117.5]]},
}


def sik(a, tip):
    s = zlib.compressobj(9, wbits=-15)
    return base64.b64encode(s.compress(np.ascontiguousarray(a, tip).tobytes()) + s.flush()).decode()


def _kare(c, s):
    """Çizgi üstünde s uzaklığındaki nokta ve yatay birim yön."""
    L = np.r_[0, np.cumsum(G._boylar(c))]
    i = np.clip(np.searchsorted(L, s, "right") - 1, 0, len(c) - 2)
    t = (s - L[i]) / (L[i + 1] - L[i])
    y = c[i + 1, :2] - c[i, :2]
    return c[i] + t[:, None] * (c[i + 1] - c[i]), y / np.linalg.norm(y, axis=1, keepdims=True)


def lambalar(ag):
    p = []
    for g in ag.galeriler:
        boy = G._boylar(g.cizgi).sum()
        if g.tur == "kuyu" or "CEVHER" in g.katman.upper():
            continue
        q, y = _kare(g.cizgi, np.arange(min(5, boy / 2), boy, 15.0))
        n = np.column_stack([y[:, 1], -y[:, 0]])                         # sağ yan
        p.append(np.column_stack([q[:, :2] + n * g.en * .16, q[:, 2] + g.boy - .75, np.arctan2(-y[:, 0], y[:, 1])]))
    return np.vstack(p) if p else np.zeros((0, 4))


def bulonlar(ag, sahne):
    isin, en = [], []
    for g in ag.galeriler:
        boy = G._boylar(g.cizgi).sum()
        if g.tur == "kuyu":
            continue
        q, y = _kare(g.cizgi, np.arange(.7, boy, 1.5))
        n = np.column_stack([y[:, 1], -y[:, 0]])
        for a in np.radians([12, 47, 78, 102, 133, 168]):
            d = np.column_stack([n * np.cos(a), np.full(len(q), np.sin(a))])
            isin.append(np.hstack([q + [0, 0, g.boy * .5], d])); en.append(np.full(len(q), max(g.en, g.boy)))
    isin, en = np.vstack(isin).astype("f4"), np.concatenate(en)
    r = sahne.cast_rays(o3d.core.Tensor(isin))
    t, n = r["t_hit"].numpy(), r["primitive_normals"].numpy()
    ok = t < en * .75
    n = np.where(((n * isin[:, 3:]).sum(1) > 0)[:, None], -n, n)
    return isin[ok, :3] + isin[ok, 3:] * t[ok, None], n[ok]


def pisir(nokta, nor, sahne, lamba):
    """Köşe başına ortam gölgesi ve lambalardan gelen ışık (gölgeli)."""
    r = np.random.default_rng(2)
    p0 = nokta + nor * .06
    ao = np.zeros(len(nokta))
    N = 16
    for _ in range(N):
        d = r.normal(size=nokta.shape)
        d = nor + d / np.linalg.norm(d, axis=1, keepdims=True) * .98
        d /= np.linalg.norm(d, axis=1, keepdims=True)
        t = sahne.cast_rays(o3d.core.Tensor(np.hstack([p0, d]).astype("f4")))["t_hit"].numpy()
        ao += np.minimum(t, 2.2) / 2.2 / N
    isik = np.zeros(len(nokta))
    if len(lamba):
        cift = cKDTree(nokta).query_ball_point(lamba[:, :3] - [0, 0, .15], 19)
        i = np.concatenate([np.asarray(c, int) for c in cift])
        l = np.repeat(np.arange(len(lamba)), [len(c) for c in cift])
        v = lamba[l, :3] - [0, 0, .15] - p0[i]
        u = np.linalg.norm(v, axis=1)
        ok = (cos := (v * nor[i]).sum(1) / u) > 0
        i, v, u, cos = i[ok], v[ok], u[ok], cos[ok]
        acik = sahne.test_occlusions(o3d.core.Tensor(np.hstack([p0[i], v]).astype("f4")), tnear=0, tfar=.97).numpy()
        np.add.at(isik, i, ~acik * (.25 + .75 * cos) * np.clip(1 - u / 19, 0, 1) ** 1.5 * 7 / (u ** 2 + 3))
    return ao, isik


def _kimlik(ag, x):
    # kimlik: kenar no ya da kenar sayısı + oda no
    """(kimlik, tabandan yükseklik)"""
    en, no, h = np.full(len(x), 1e9), np.zeros(len(x), int), np.full(len(x), 4.0)
    for k, (_, _, g, c) in enumerate(ag.kenar):
        g = ag.galeriler[g]
        for a, b in zip(c, c[1:]):
            y = np.flatnonzero(((x > np.minimum(a, b) - g.en - 1) & (x < np.maximum(a, b) + max(g.en, g.boy) + 1)).all(1))
            if len(y):
                d = G._uzaklik((a, b, g.en, g.boy, G.kemer(g), g.tur == "kuyu", .5, .5, 0), x[y])
                s = d < en[y]
                en[y[s]], no[y[s]] = d[s], k
                if g.tur != "kuyu":
                    f = b - a
                    t = np.clip((x[y[s], :2] - a[:2]) @ f[:2] / max(f[:2] @ f[:2], 1e-9), 0, 1)
                    h[y[s]] = x[y[s], 2] - a[2] - t * f[2]
                else:
                    h[y[s]] = 4
    import shapely as sh
    for j, o in enumerate(ag.odalar):
        if o.kazildi:
            ic = (x[:, 2] > o.alt - .8) & (x[:, 2] < o.ust + .8)
            ic[ic] = sh.dwithin(o.poligon, sh.points(x[ic, :2]), .9)
            ic &= en > -.4
            no[ic], h[ic] = len(ag.kenar) + j, np.where(x[ic, 2] < o.alt + 7, 0, 4)
    return no, h


def paket(ag, ust, ornek=False):
    boy = sum(g.olcu["boy"] for g in ag.galeriler)
    adim = .4 if boy < 4000 else min(1.0, .4 * (boy / 4000) ** .5)
    nokta, ucgen, hacim = G.yuzey(ag, adim)
    m = o3d.geometry.TriangleMesh(o3d.utility.Vector3dVector(nokta), o3d.utility.Vector3iVector(ucgen))
    if len(ucgen) > EN_COK_UCGEN:
        m = m.simplify_quadric_decimation(EN_COK_UCGEN)
    m.compute_vertex_normals()
    nokta, ucgen, nor = np.asarray(m.vertices), np.asarray(m.triangles), np.asarray(m.vertex_normals).copy()
    sahne = o3d.t.geometry.RaycastingScene()
    sahne.add_triangles(o3d.core.Tensor(nokta.astype("f4")), o3d.core.Tensor(ucgen.astype("u4")))
    # normaller boşluğa baksın: normal yönündeki kısa adım yüzeyin içinde (boşlukta) kalmalı
    s = np.random.default_rng(0).choice(len(nokta), min(4000, len(nokta)), replace=False)
    if sahne.compute_signed_distance(o3d.core.Tensor((nokta[s] + nor[s] * .1).astype("f4"))).numpy().mean() > 0:
        nor, ucgen = -nor, ucgen[:, ::-1]
    lamba = lambalar(ag)
    ao, isik = pisir(nokta, nor, sahne, lamba)
    kimlik, h = _kimlik(ag, nokta)
    kok = nokta.min(0)
    olcek = np.ptp(nokta, axis=0).max() / 65535
    q = np.round((nokta - kok) / olcek).astype("u2")
    yan = np.column_stack([np.clip(np.round(nor * 127), -127, 127).astype("i1").view("u1"), np.round(np.clip(ao, 0, 1) * 255).astype("u1"),
                           np.round(np.sqrt(np.clip(isik, 0, 1)) * 255).astype("u1"), np.round(np.clip((h + 1) / 5, 0, 1) * 255).astype("u1")])
    hucre = np.floor(nokta[ucgen].mean(1) / PARCA).astype(int)
    _, h = np.unique(hucre, axis=0, return_inverse=True)
    h = h.ravel()
    par = []
    for k in range(h.max() + 1):
        t = ucgen[h == k]
        for t in np.array_split(t, max(1, int(np.ceil(len(t) / 60000)))):
            v, i = np.unique(t, return_inverse=True)
            i = i.reshape(-1, 3)
            i = i[np.argsort(i.min(1), kind="stable")]
            p = q[v].astype("i4")
            par.append({"n": len(v), "t": len(i), "p": sik(np.diff(p, axis=0, prepend=0).T.astype("u2"), "<u2"), "y": sik(yan[v].T, "u1"),
                        "k": sik(kimlik[v], "<u2"), "i": sik(np.diff(i.ravel().astype("i4"), prepend=0).astype("u2"), "<u2")})
    bp, bn = bulonlar(ag, sahne)
    kot = sorted({round(float(g.cizgi[0, 2])) for g in ag.galeriler if g.tur == "galeri"}, reverse=True)
    v = {
        "ozet": {"boy": boy, "hacim": hacim, "oda": sum(o.hacim for o in ag.odalar if not o.kazildi), "kazilan": sum(o.hacim for o in ag.odalar if o.kazildi)},
        "kat": kot, "uyari": ag.uyari, "kok": kok.tolist(), "olcek": olcek, "parca": par,
        "galeri": [{"ad": g.ad, "tur": g.tur, "katman": g.katman, "en": g.en, "boy": g.boy, "olcu": {k: round(d, 2) for k, d in g.olcu.items()}} for g in ag.galeriler],
        "oda": [{"ad": o.ad, "alt": o.alt, "ust": o.ust, "kazildi": o.kazildi, "hacim": round(o.hacim), "p": np.round(np.array(o.poligon.exterior.coords)[:-1], 2).tolist()} for o in ag.odalar],
        "dugum": ag.dugum.round(2).tolist(), "cikis": ag.cikis, "fan": None if ag.fan is None else int(ag.fan),
        "kacis": [round(float(d), 1) if np.isfinite(d) else None for d in ag.kacis], "sonraki": ag.kacis_sonraki.tolist(),
        "kenar": [{"a": a, "b": b, "g": g, "c": c.round(2).tolist(), "q": round(float(ag.debi[i]), 2), "tek": bool(ag.tek_cikis[i])} for i, (a, b, g, c) in enumerate(ag.kenar)],
        "lamba": lamba.round(2).tolist(), "bulonN": len(bp),
        "bulon": sik(np.round((bp - kok) / olcek).clip(0, 65535), "<u2"), "bulonY": sik(np.round(bn * 127), "i1"),
    }
    if ornek:
        son = next(g for g in ag.galeriler if g.ad.startswith("Rampa 195")).cizgi
        y = son[-1] - son[-2]
        y /= np.linalg.norm(y)
        s = {**ORNEK, "sabit": [list(q) for q in ORNEK["sabit"]]}
        s["sabit"][0] = ["y_jumbo", *(son[-1] - y * 8.6).round(2).tolist(), round(float(np.arctan2(-y[0], y[1])), 3)]
        v["sahne"] = s
    return v


def ekler():
    """(dokular, modeller) sayfaya gömülecek metinler."""
    import io
    from PIL import Image
    d = {}
    for ad, f in DOKU.items():
        for t in ("renk", "normal"):
            b = io.BytesIO()
            Image.open(KOK / f"ocak/doku/{f}_{t}.jpg").convert("RGB").resize((1024, 1024), Image.Resampling.LANCZOS).save(b, "JPEG", quality=80)
            d[f"{ad}_{t}"] = "data:image/jpeg;base64," + base64.b64encode(b.getvalue()).decode()
    return d, "\n".join((KOK / f"yeralti/model/{m}.js").read_text("utf-8") for m in MODEL)
