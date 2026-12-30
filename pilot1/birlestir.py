"""Derinlik haritalarını tek nokta bulutunda birleştirir.

COLMAP'in stereo_fusion adımı komşu görünümleri seyrek noktalardan bulur; bizim modelde seyrek nokta
yazılmadığı için boş sonuç veriyordu. Burada komşular patch-match.cfg'den alınır: bir nokta, en az
EN_AZ komşu görünüm aynı yüzeyi aynı yerde görüyorsa tutulur.
"""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import sys
import numpy as np
from scipy.spatial.transform import Rotation
import yorunge
from yollar import KOK as KOK_DIZIN

KOK, N, F = Path(KOK_DIZIN + "/yogun"), 640, 320.0
EN_AZ, BAGIL, PIKSEL = 2, 0.02, 1.5


def harita(ad, tur="depth_maps"):
    b = (KOK / "stereo" / tur / f"{ad}.photometric.bin").read_bytes()
    w, h, c = map(int, b[:40].split(b"&")[:3])
    bas = len(f"{w}&{h}&{c}&")
    return np.frombuffer(b, np.float32, offset=bas).reshape(c, h, w)


def main():
    adet = int(sys.argv[1]) if len(sys.argv) > 1 else None
    tasi = yorunge.duzeltme(adet)
    poz = {}
    for s in (KOK / "sparse/images.txt").read_text().split("\n"):
        p = s.split()
        if len(p) == 10:
            q = np.array(p[1:5], float)
            poz[p[9]] = Rotation.from_quat(q[[1, 2, 3, 0]]).as_matrix(), np.array(p[5:8], float)
    c = (KOK / "stereo/patch-match.cfg").read_text().split("\n")
    komsu = {c[i]: c[i + 1].split(", ") for i in range(0, len(c) - 1, 2)}
    D = {a: harita(a)[0] for a in komsu if (KOK / f"stereo/depth_maps/{a}.photometric.bin").exists()}
    v, u = np.mgrid[0:N:2, 0:N:2]

    def isle(ad):
        d = D[ad][v, u]
        m = d > 0
        uu, vv, z = u[m] + .5, v[m] + .5, d[m]
        R, t = poz[ad]
        X = (np.stack([(uu - N / 2) / F * z, (vv - N / 2) / F * z, z], 1) - t) @ R      # map koordinatı
        say = np.zeros(len(X), int)
        for k in komsu[ad]:
            if k not in D:
                continue
            R2, t2 = poz[k]
            Y = X @ R2.T + t2
            ok = Y[:, 2] > .2
            zz = np.where(ok, Y[:, 2], 1)
            a, b = F * Y[:, 0] / zz + N / 2, F * Y[:, 1] / zz + N / 2
            ok &= (a >= 0) & (a < N) & (b >= 0) & (b < N)
            i = np.nonzero(ok)[0]
            ia, ib = a[i].astype(int), b[i].astype(int)
            z2 = D[k][ib, ia]
            # komşunun derinliğini geri izdüşür: hem derinlik hem piksel tutmalı
            W = (np.stack([(ia + .5 - N / 2) / F * z2, (ib + .5 - N / 2) / F * z2, z2], 1) - t2) @ R2
            G = W @ R.T + t
            g = np.maximum(G[:, 2], .1)
            e = np.hypot(F * G[:, 0] / g + N / 2 - uu[i], F * G[:, 1] / g + N / 2 - vv[i])
            say[i] += (z2 > 0) & (np.abs(z2 - Y[i, 2]) < BAGIL * Y[i, 2]) & (e < PIKSEL)
        return tasi(X[say >= EN_AZ], int(ad[-9:-4])).astype(np.float32)

    with ThreadPoolExecutor(8) as h:
        X = np.concatenate(list(h.map(isle, D)))
    print(len(X), "tutarlı nokta", len(D), "görünümden")
    import open3d as o3d
    p = o3d.geometry.PointCloud(o3d.utility.Vector3dVector(X.astype(float))).voxel_down_sample(0.02)
    print(len(p.points), "nokta (2 cm seyreltme)")
    o3d.io.write_point_cloud(str(KOK / (f"bulut_{adet}.ply" if adet else "bulut.ply")), p)


if __name__ == "__main__":
    main()
