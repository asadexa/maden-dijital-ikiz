"""MIN3D lazer taramasını (yarım inmiş olabilir) okuyup seyrelterek saklar."""
import os, struct
from pathlib import Path
import numpy as np, open3d as o3d

LAS, CIKTI = Path("data/min3d/underground_gt.las"), Path("data/min3d/tarama_3cm.npy")


def main(voksel=0.03):
    b = open(LAS, "rb").read(375)
    bas, kayit = struct.unpack_from("<I", b, 96)[0], struct.unpack_from("<H", b, 105)[0]
    top, (sx, sy, sz, ox, oy, oz) = struct.unpack_from("<Q", b, 247)[0], struct.unpack_from("<6d", b, 131)
    n = min(top, (os.path.getsize(LAS) - bas) // kayit)
    print(f"{n/1e6:.1f} / {top/1e6:.1f} milyon nokta okunabiliyor (%{100*n/top:.0f})")
    tip = np.dtype({"names": ["x", "y", "z", "i"], "formats": ["<i4", "<i4", "<i4", "<u2"], "offsets": [0, 4, 8, 12], "itemsize": kayit})
    m = np.memmap(LAS, tip, "r", bas, (n,))
    par = []
    for s in range(0, n, 10_000_000):
        q = m[s:s + 10_000_000]
        x = np.stack([q["x"] * sx + ox, q["y"] * sy + oy, q["z"] * sz + oz], 1)
        i = q["i"].astype(float) / 65535
        p = o3d.geometry.PointCloud(o3d.utility.Vector3dVector(x))
        p.colors = o3d.utility.Vector3dVector(np.repeat(i[:, None], 3, 1))
        p = p.voxel_down_sample(voksel)
        par.append(np.c_[np.asarray(p.points), np.asarray(p.colors)[:, 0]])
    x = np.concatenate(par)
    p = o3d.geometry.PointCloud(o3d.utility.Vector3dVector(x[:, :3])); p.colors = o3d.utility.Vector3dVector(np.repeat(x[:, 3:], 3, 1))
    p = p.voxel_down_sample(voksel)
    x = np.c_[np.asarray(p.points), np.asarray(p.colors)[:, 0]].astype(np.float32)
    np.save(CIKTI, x)
    print(len(x), "nokta", x[:, :3].min(0).round(1), x[:, :3].max(0).round(1))


if __name__ == "__main__":
    main()
