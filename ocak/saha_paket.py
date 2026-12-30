"""Üretilmiş saha verisini (saha.py, dokular.py, blender/araclar.py) tek sayfaya gömülecek hâle getirir."""
import base64, io, json, zlib
from pathlib import Path
import numpy as np
from PIL import Image
import shapely as sh
import cizim, saha

DOKU = {"kaya": "rock_face_03", "sert": "basamak_yuzu", "zemin": "rocks_ground_08", "yol": "gravelly_sand"}
MODEL = ["kamyon", "tanker", "eks_alt", "eks_ust", "delici", "dozer", "pikap", "isik", "tesis", "santiye",
         *(f"kaya_{h}" for h in "abcdefgh"), "moloz_a", "moloz_b", "moloz_c", "cali_a", "cali_b", "cali_c", "agac_a", "agac_b",
         "donati_koni", "donati_levha", "donati_bariyer", "donati_lastik"]


def b64(b):
    return base64.b64encode(b).decode()


def resim(g, kalite=86):
    t = io.BytesIO()
    g.convert("RGB").save(t, "JPEG", quality=kalite, optimize=True)
    return "data:image/jpeg;base64," + b64(t.getvalue())


def yukselti(z):
    """Santimetre hassasiyetinde, satır farkı alınıp sıkıştırılmış ızgara."""
    q = np.round((z - 250) * 100).astype("u2")
    d = np.diff(q.astype("i4"), axis=1, prepend=0).astype("u2")
    s = zlib.compressobj(9, wbits=-15)
    return {"ny": z.shape[0], "nx": z.shape[1], "b": b64(s.compress(d.tobytes()) + s.flush())}


def gok():
    """Gökyüzü; güneş, sahnenin güneş yönüne (batı-güneybatı) gelecek biçimde döndürülür."""
    g = Image.open(saha.KOK / "doku/gok.jpg").convert("RGB").resize((4096, 2048), Image.Resampling.LANCZOS)
    a = np.asarray(g)
    p = np.asarray(g.resize((512, 256)), float).sum(2)[:128]
    ort = np.convolve(np.r_[p.max(0), p.max(0)], np.ones(9), "same")[256:768]
    return a, ((int(np.argmax(ort)) + 256) % 512) / 512


def asinma():
    """Makine yüzeyi: R pas ve kabarmış boya, G kir akması, B çizik (hepsi fotoğraftan, 0-1'e yayılmış)."""
    def yay(a):
        p, q = np.percentile(a, (2, 98))
        return np.clip((a - p) / (q - p), 0, 1)
    A = [np.asarray(Image.open(saha.KOK / f"doku/{f}_renk.jpg").convert("RGB").resize((1024, 1024)), float) for f in ("rusty_metal_04", "concrete_wall_006", "metal_plate_02")]
    return Image.fromarray((np.dstack([1 - yay(A[0][..., 2]), yay(A[1].sum(2)), yay(A[2].sum(2))]) * 255).astype("u1"))


def moloz(r):
    """Şev diplerine dökülmüş yığınların yeri: (x, y, yön, boy). Yol, rampa ağzı ve makine çevresi boş kalır."""
    o = cizim.kur(cizim.oku(saha.KOK / "kaynak/playpit2023.dxf")[0])
    yol = sh.union_all([g.poligon for g in o.ogeler if g.tur == "yol"]).buffer(5)
    bos = sh.union_all([yol, sh.Point(92, 128).buffer(17), sh.LineString(saha.TABAN_YOL[:, :2]).buffer(9), sh.LineString(saha.YOL[:6, :2]).buffer(13)])
    L = []
    for g in o.ogeler:
        if g.tur != "sev":
            continue
        dip = sh.union_all([sh.intersection(g.poligon.boundary, k.poligon.boundary) for k in o.ogeler if k.tur in ("basamak", "taban") and abs(k.ust - g.alt) < .1])
        for c in sh.get_parts(sh.line_merge(dip)):
            if c.geom_type != "LineString" or c.length < 12:
                continue
            for s in np.arange(5, c.length - 4, 7.0):
                if r.random() > .42:
                    continue
                s += r.uniform(-2, 2)
                a, b = (np.array(c.interpolate(q).coords[0][:2]) for q in (s - 2, s + 2))
                p, t = (a + b) / 2, (b - a) / np.linalg.norm(b - a)
                n = np.array([-t[1], t[0]])
                if not g.poligon.contains(sh.Point(p + n * 1.0)):
                    n = -n                                               # n: duvara doğru
                if not g.poligon.contains(sh.Point(p + n)) or bos.contains(sh.Point(p)):
                    continue
                q = p - n * .9
                L.append([*q.round(2).tolist(), round(float(np.arctan2(-n[0], n[1])), 3), round(float(r.uniform(.55, 1.15) * (1 if g.alt < 285 else .75)), 2)])
    return L


def paket():
    n = np.load(saha.CIKTI / "saha.npz")
    ic, dis = n["ic"].astype(float), n["dis"].astype(float)
    ny, nx = dis.shape
    k = np.minimum.outer(np.minimum(np.arange(ny), np.arange(ny)[::-1]), np.full(nx, 10 ** 6))
    k = np.minimum(k, np.minimum(np.arange(nx), np.arange(nx)[::-1])[None]) * saha.DIS_ADIM
    dis = saha.ZEMIN + (dis - saha.ZEMIN) * np.clip(k / 60, 0, 1)                 # ufka uzanan düzlükle birleşsin
    # iç ızgaranın kenarı dış ızgarayla birebir aynı olsun, arada yarık kalmasın
    a = int(saha.DIS_ADIM / saha.IC_ADIM)
    ox, oy = (int((saha.IC[i] - saha.DIS[i]) / saha.DIS_ADIM) for i in (0, 1))
    mx, my = (ic.shape[1] - 1) // a, (ic.shape[0] - 1) // a
    ax = lambda m, d: np.interp(np.arange(m * a + 1) / a, np.arange(m + 1), d)
    ic[0], ic[-1] = ax(mx, dis[oy, ox:ox + mx + 1]), ax(mx, dis[oy + my, ox:ox + mx + 1])
    ic[:, 0], ic[:, -1] = ax(my, dis[oy:oy + my + 1, ox]), ax(my, dis[oy:oy + my + 1, ox + mx])

    r = np.random.default_rng(4)
    # kaya parçaları: dip döküntüsünün üstünde
    d = n["dokuntu"]
    iy, ix = np.nonzero((d > .25) & ~n["sev"] & (n["yol_u"] > 1.5))
    s = r.choice(len(iy), 2600, replace=False, p=(d[iy, ix] ** 1.5) / (d[iy, ix] ** 1.5).sum())
    kaya = np.column_stack([saha.IC[0] + ix[s] * saha.IC_ADIM, saha.IC[1] + iy[s] * saha.IC_ADIM, .35 + r.pareto(3.2, len(s)) * .9])
    kaya[:, 2] = np.minimum(kaya[:, 2], 2.6)
    kaya = kaya[~((np.abs(kaya[:, 0] - 92) < 4.5) & (kaya[:, 1] > 108) & (kaya[:, 1] < 142))]      # yeraltı ağzı boş kalsın
    # bitkiler: uydu görüntüsünde koyu yeşil görünen, maden elinin değmediği yerler
    g = np.asarray(Image.open(saha.CIKTI / "dis_renk.jpg"), float)[::-1]
    adim = (saha.DIS[2] - saha.DIS[0]) / (g.shape[1] - 1)
    koyu = g.sum(2) < np.percentile(g.sum(2), 30)
    acik = np.asarray(Image.fromarray(n["acik"]).resize((g.shape[1], g.shape[0]))) > .08
    dolu = np.asarray(Image.fromarray((n["dokum"] | (n["stok"] >= 0))).resize((g.shape[1], g.shape[0])))
    X, Y = np.meshgrid(saha.DIS[0] + np.arange(g.shape[1]) * adim, saha.DIS[1] + np.arange(g.shape[0]) * adim)
    uygun = koyu & ~acik & ~dolu & (g[..., 1] > g[..., 0] * .82)
    for yol in (saha.YOL[11:], saha.SERVIS):
        uygun &= saha.yola_uzaklik(X, Y, yol)[0] > 19
    iy, ix = np.nonzero(uygun)
    s = r.choice(len(iy), 9000, replace=False)
    bitki = np.column_stack([X[iy[s], ix[s]], Y[iy[s], ix[s]], r.uniform(.7, 1.5, len(s))])

    J = lambda y: resim(Image.open(y), 86)
    doku, ort = {}, {}
    for ad, f in DOKU.items():
        for t in ("renk", "normal"):
            y = saha.KOK / f"doku/{f}_{t}.jpg"
            i = Image.open(y if y.exists() else y.with_suffix(".png")).convert("RGB").resize((2048 if ad == "sert" and t == "renk" else 1024,) * 2, Image.Resampling.LANCZOS)
            doku[f"{ad}_{t}"] = resim(i, 82)
            if t == "renk":
                ort[ad] = (((np.asarray(i, float) / 255) ** 2.2).mean((0, 1))).round(4).tolist()
    a, gunes = gok()
    doku |= {"ic_renk": J(saha.CIKTI / "ic_renk.jpg"), "ic_maske": J(saha.CIKTI / "ic_maske.jpg"), "dis_renk": J(saha.CIKTI / "dis_renk.jpg"),
             "asinma": resim(asinma(), 84), "uzak": J(saha.CIKTI / "uzak.jpg"), "gok": resim(Image.fromarray(a), 84)}
    P = saha.palet()
    kot = np.arange(262, 325, 2.0)
    bos = np.zeros((1, len(kot)))
    serit = np.mean([saha.tabaka(bos + q * 37, bos + q * 23, kot[None], P)[0] for q in range(12)], axis=0) * .8 + P["kum"] * .2
    v = {"ic": yukselti(ic), "dis": yukselti(dis), "aoDis": b64((np.clip(n["ao_dis"], 0, 1) * 255).astype("u1").tobytes()),
         "icKutu": saha.IC, "icAdim": saha.IC_ADIM, "disKutu": saha.DIS, "disAdim": saha.DIS_ADIM,
         "kaya": kaya.round(2).tolist(), "moloz": moloz(np.random.default_rng(12)), "bitki": bitki.round(1).tolist(), "yol": saha.YOL.tolist(), "ort": ort, "gunes": gunes,
         "serit": {"alt": 262, "adim": 2, "renk": serit.round(3).tolist()}}
    model = "\n".join((saha.KOK / f"model/{m}.js").read_text("utf-8") for m in MODEL)
    return v, doku, model
