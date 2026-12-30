"""Kamera yolunu metreye çevirir ve ölçek sürüklenmesini stereo derinlikle düzeltir (tarama kullanılmaz)."""
import json
from pathlib import Path
import numpy as np, pycolmap
from scipy.ndimage import median_filter, gaussian_filter1d
import olcek

KOK = Path("data/tunel")


def yukle(model="data/tunel/sparse/0", duzelt=True, taze=False):
    """{'ad', 't', 'R' (dünya->kamera), 'C' (m), 's' (metre/model, kare başına), 'rec'}"""
    rec = pycolmap.Reconstruction(model)
    im = sorted((i for i in rec.images.values() if i.has_pose and i.name.startswith("rgb")), key=lambda i: i.name)
    zaman = {a: t for t, a in json.load(open(KOK / "zaman.json"))}
    ad = [i.name for i in im]
    t = np.array([zaman[a] for a in ad])
    o = Path(model) / "olcek.json"
    if taze or not o.exists():
        c, g = olcek.oranlar(rec, 2)
        json.dump({"genel": g, "kare": [(q[1], q[2], q[3]) for q in c]}, open(o, "w"))
    o = json.load(open(o))
    k = np.array(o["kare"])
    if duzelt:
        s = np.exp(np.interp(t, k[:, 0], gaussian_filter1d(median_filter(np.log(k[:, 1]), 15, mode="nearest"), 5)))
    else:
        s = np.full(len(t), o["genel"])
    C = np.array([i.projection_center() for i in im])
    d = np.diff(C, axis=0) * ((s[1:] + s[:-1]) / 2)[:, None]
    return {"ad": ad, "t": t, "R": np.array([i.cam_from_world().rotation.matrix() for i in im]),
            "C": np.r_[np.zeros((1, 3)), np.cumsum(d, 0)], "C0": C, "s": s, "rec": rec}


def noktalar(y, en_az=4, uzak=8.0):
    """Seyrek noktalar (m): her nokta, onu en yakından gören karenin ölçeği ve konumuyla yerleştirilir."""
    no = {a: i for i, a in enumerate(y["ad"])}
    rec, son = y["rec"], []
    for p in rec.points3D.values():
        g = [no[rec.images[e.image_id].name] for e in p.track.elements if rec.images[e.image_id].name in no]
        if len(g) < en_az:
            continue
        u = np.linalg.norm(y["C0"][g] - p.xyz, axis=1)
        i = g[int(u.argmin())]
        if u.min() * y["s"][i] < uzak:
            son.append(y["C"][i] + y["s"][i] * (p.xyz - y["C0"][i]))
    return np.array(son)
