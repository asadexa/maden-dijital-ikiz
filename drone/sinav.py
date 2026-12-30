"""Hizalanmış modelin yer noktalarındaki hatası. Noktalar hizalamada kullanılmadı: bağımsız sınav."""
import json, sys
import numpy as np, pycolmap
from ortak import *


def ucgenle(rec, isaret):
    im = {i.name: i for i in rec.images.values() if i.has_pose}
    son = {}
    for n in {i[1] for i in isaret}:
        A, b, gor = [], [], []
        for ad, k, x, y in isaret:
            if k == n and ad in im:
                T = im[ad].cam_from_world()
                d = T.rotation.matrix().T @ np.append(im[ad].camera.cam_from_img(np.array([x, y])), 1)
                d /= np.linalg.norm(d); P = np.eye(3) - np.outer(d, d)
                A.append(P); b.append(P @ im[ad].projection_center()); gor.append((ad, x, y))
        if len(A) < 3:
            continue
        X = np.linalg.solve(sum(A), sum(b))
        e = [np.linalg.norm(im[a].camera.img_from_cam(im[a].cam_from_world() * X) - (x, y)) for a, x, y in gor]
        son[n] = X, len(A), float(np.median(e))
    return son


if __name__ == "__main__":
    rec = pycolmap.Reconstruction(str(SFM / "model" / (sys.argv[1] if len(sys.argv) > 1 else "1")))
    kam, nokta, isaret = proje()
    print(rec.summary())
    d = np.array([im.projection_center() - kam[im.name] for im in rec.images.values() if im.has_pose])
    print("kamera konumu farkı ortanca %.3f m, en çok %.3f m" % (np.median(np.linalg.norm(d, axis=1)), np.linalg.norm(d, axis=1).max()))
    F = []
    for n, (X, k, e) in sorted(ucgenle(rec, isaret).items(), key=lambda t: int(t[0])):
        f = X - nokta[n]; F.append(f)
        print(f"nokta {n}: {k} foto, dx {f[0]:+.3f} dy {f[1]:+.3f} dz {f[2]:+.3f} m, iz düşüm {e:.2f} px")
    F = np.array(F)
    print("RMS yatay %.3f m, düşey %.3f m; ortalama" % (np.sqrt((F[:, :2]**2).sum(1).mean()), np.sqrt((F[:, 2]**2).mean())), F.mean(0).round(3))
    (KOK / "sinav.json").write_text(json.dumps({"yatay": float(np.sqrt((F[:, :2]**2).sum(1).mean())),
                                                "dusey": float(np.sqrt((F[:, 2]**2).mean())), "nokta": len(F)}))
