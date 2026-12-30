"""Tünel modelini lazer taramaya yerleştirir ve ölçer.

Ölçek modelden (iki kamera mesafesi) gelir; hizalama yalnız dönme + öteleme (6 serbestlik) ile yapılır. Böylece
ölçek hatası gizlenmez. Başlangıç konumu, tarama içinde aranır (FPFH + RANSAC), sonra ICP ile inceltilir.
"""
import numpy as np, open3d as o3d

R = o3d.pipelines.registration


def bulut(x, v):
    p = o3d.geometry.PointCloud(o3d.utility.Vector3dVector(np.asarray(x, float))).voxel_down_sample(v)
    p.estimate_normals(o3d.geometry.KDTreeSearchParamHybrid(v * 3, 40))
    return p


def ara(model, tarama, v=0.4, olcekli=False, deneme=4):
    """Kaba hizalama: en iyi 4x4 ve uyum oranı."""
    a, b = bulut(model, v), bulut(tarama, v)
    f = [R.compute_fpfh_feature(p, o3d.geometry.KDTreeSearchParamHybrid(v * 6, 120)) for p in (a, b)]
    en = None
    for i in range(deneme):
        o3d.utility.random.seed(i)
        r = R.registration_ransac_based_on_feature_matching(
            a, b, *f, True, v * 1.5, R.TransformationEstimationPointToPoint(olcekli), 4,
            [R.CorrespondenceCheckerBasedOnEdgeLength(.85), R.CorrespondenceCheckerBasedOnDistance(v * 1.5)],
            R.RANSACConvergenceCriteria(2_000_000, .999))
        if en is None or r.fitness > en.fitness:
            en = r
    return en.transformation, en.fitness


def incelt(model, tarama, T, olcekli=False):
    for v, d in ((.2, .8), (.1, .4), (.06, .2)):
        a, b = bulut(model, v), bulut(tarama, v)
        e = R.TransformationEstimationPointToPoint(True) if olcekli else R.TransformationEstimationPointToPlane(R.TukeyLoss(d / 2))
        r = R.registration_icp(a, b, d, T, e, R.ICPConvergenceCriteria(max_iteration=80))
        T = r.transformation
    return T, r.fitness
