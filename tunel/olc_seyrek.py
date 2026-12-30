"""Seyrek tünel modelini lazer taramayla karşılaştırır: ölçek düzeltmesi olmadan ve düzeltmeyle."""
import sys
import numpy as np, open3d as o3d
import hizala, yol, plan_uret


def uzaklik(a, tarama):
    p, q = (o3d.geometry.PointCloud(o3d.utility.Vector3dVector(np.asarray(v, float))) for v in (a, tarama))
    return np.asarray(p.compute_point_cloud_distance(q))


if __name__ == "__main__":
    T = plan_uret.yukle()
    for ad, d in (("tek ölçek", False), ("sürüklenme düzeltilmiş", True)):
        y = yol.yukle(duzelt=d)
        X = yol.noktalar(y)
        M, f = hizala.ara(X, T)
        M, g = hizala.incelt(X, T, M)
        u = uzaklik(X @ M[:3, :3].T + M[:3, 3], T)
        print(f"{ad}: yol {np.linalg.norm(np.diff(y['C'], axis=0), axis=1).sum():.1f} m, {len(X)} nokta, kaba uyum {f:.2f}, ince uyum {g:.2f}, "
              f"uzaklık medyan {100*np.median(u):.1f} cm, %75 {100*np.percentile(u, 75):.1f}, %90 {100*np.percentile(u, 90):.1f} cm, 10 cm içinde %{100*(u < .1).mean():.0f}", flush=True)
        np.save(f"data/tunel/hiza_{int(d)}.npy", M)
