"""Hizalamayı tam mercek modeliyle (k3 ve görüntü merkezi dahil) yeniden çözer.

İlk hizalamada mercek modeli eksikti; model çanak gibi bükülüyor, uçağın ölçtüğü konumlardan 1 m sapıyordu.
Yer noktaları burada da kullanılmaz.
"""
import time
import numpy as np, pycolmap
from ortak import *


def coz(rec, kam, std, kayip):
    o = pycolmap.BundleAdjustmentOptions()
    o.refine_focal_length = o.refine_principal_point = o.refine_extra_params = True
    o.ceres.solver_options.max_num_iterations = 60
    o.ceres.loss_function_type = pycolmap.LossFunctionType.CAUCHY
    o.ceres.loss_function_scale = 1.0
    o.print_summary = False
    p = pycolmap.PosePriorBundleAdjustmentOptions()
    if kayip:
        p.ceres.prior_position_loss_function_type = pycolmap.LossFunctionType.CAUCHY
        p.ceres.prior_position_loss_scale = 2.5
    c = pycolmap.BundleAdjustmentConfig()
    pr = []
    for im in rec.images.values():
        if im.has_pose:
            c.add_image(im.image_id)
            q = pycolmap.PosePrior(position=kam[im.name], position_covariance=np.diag(np.square(std)),
                                   coordinate_system=pycolmap.PosePriorCoordinateSystem.CARTESIAN)
            q.corr_data_id = im.data_id; q.pose_prior_id = im.image_id
            pr.append(q)
    b = pycolmap.create_pose_prior_bundle_adjuster(o, p, c, pr, rec)
    s = b.solve()
    return s


def fark(rec, kam):
    d = np.array([im.projection_center() - kam[im.name] for im in rec.images.values()])
    return "kamera farkı std (x y z): %s m" % d.std(0).round(3)


if __name__ == "__main__":
    kam, _, _ = proje()
    rec = pycolmap.Reconstruction(str(SFM / "model/0"))
    c = rec.cameras[1]
    fx, fy, cx, cy, k1, k2, p1, p2 = c.params
    rec.cameras[1].model = pycolmap.CameraModelId.FULL_OPENCV
    rec.cameras[1].params = [fx, fy, cx, cy, k1, k2, p1, p2, 0, 0, 0, 0]
    for std, k in (((.1, .1, .15), False), ((.03, .03, .05), False), ((.03, .03, .05), True)):
        t = time.time(); coz(rec, kam, std, k)
        rec.update_point_3d_errors()
        kotu = [i for i, p in rec.points3D.items() if p.error > 2.5]
        for i in kotu:
            rec.delete_point3D(i)
        print("%.0f s, %d nokta atıldı, iz düşüm %.2f px," % (time.time() - t, len(kotu), rec.compute_mean_reprojection_error()), fark(rec, kam), flush=True)
    print(rec.cameras[1].params_info, np.round(rec.cameras[1].params, 5))
    (SFM / "model/1").mkdir(exist_ok=True)
    rec.write(str(SFM / "model/1"))
