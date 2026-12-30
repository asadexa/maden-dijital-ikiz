"""Modele gerçek ölçüyü verir: seyrek noktaların derinliği, eşzamanlı kızılötesi stereo derinliğiyle karşılaştırılır.

Referans tarama veya kontrol noktası kullanılmaz. Kare kare oran, ölçeğin yol boyunca kayıp kaymadığını da gösterir.
"""
import json, zipfile
from pathlib import Path
import cv2, numpy as np, yaml

V = Path("data/min3d/und_2")
# Yayımlanan kalibrasyonda sabit disparite kayması: mesafeleri ~%10 kısa gösteriyordu. Taramaya bakılmadan, aynı karedeki
# yakın/uzak noktaların SfM derinliğiyle uyumundan bulundu (yeniden örneklemede 1,41-1,56 piksel).
KAYMA = 1.48


class Stereo:
    def __init__(self):
        c = yaml.safe_load(open(V / "calibration.yaml"))
        M = lambda k: np.array([[c[k]["intrinsics"][0], 0, c[k]["intrinsics"][2]], [0, c[k]["intrinsics"][1], c[k]["intrinsics"][3]], [0, 0, 1.]])
        T = lambda k: np.array(c[k]["T_cn_cnm1"], float)
        D = lambda k: np.array(c[k]["distortion_coeffs"], float)
        self.boy = (640, 480)
        Tlr = T("ir_rs_left")                                      # sag -> sol
        s = np.linalg.inv(Tlr)                                     # sol -> sag
        R1, R2, P1, P2, *_ = cv2.stereoRectify(M("ir_rs_left"), D("ir_rs_left"), M("ir_rs_right"), D("ir_rs_right"), self.boy,
                                               s[:3, :3].copy(), s[:3, 3:4].copy(), flags=cv2.CALIB_ZERO_DISPARITY, alpha=0)
        self.hl = cv2.initUndistortRectifyMap(M("ir_rs_left"), D("ir_rs_left"), R1, P1, self.boy, cv2.CV_32FC1)
        self.hr = cv2.initUndistortRectifyMap(M("ir_rs_right"), D("ir_rs_right"), R2, P2, self.boy, cv2.CV_32FC1)
        self.f, self.cx, self.cy, self.b = P1[0, 0], P1[0, 2], P1[1, 2], -P2[0, 3] / P2[0, 0]
        # rgb_usb -> sag stereo -> sol stereo -> ir sag -> ir sol -> düzeltilmiş ir sol
        self.T = np.eye(4); self.T[:3, :3] = R1
        self.T = self.T @ Tlr @ T("ir_rs_right") @ T("stereo_left") @ T("stereo_right")
        self.z = {k: zipfile.ZipFile(V / f"ir_{k}_rs.zip") for k in ("left", "right")}
        self.n = {k: {float(Path(n).stem): n for n in q.namelist() if n.endswith(".png")} for k, q in self.z.items()}
        self.t = np.array(sorted(set(self.n["left"]) & set(self.n["right"])))
        self.sg = cv2.StereoSGBM_create(0, 96, 7, 8 * 49, 32 * 49, 1, 0, 10, 100, 2, cv2.STEREO_SGBM_MODE_HH)

    def derinlik(self, t):
        """(zaman farkı, düzeltilmiş sol kamerada derinlik haritası; bilinmeyen 0)."""
        a = self.t[np.abs(self.t - t).argmin()]
        g = [cv2.remap(cv2.imdecode(np.frombuffer(self.z[k].read(self.n[k][a]), np.uint8), 0), *h, cv2.INTER_LINEAR)
             for k, h in (("left", self.hl), ("right", self.hr))]
        g = [np.clip(q.astype(np.float32) * 3, 0, 255).astype(np.uint8) for q in g]
        d = self.sg.compute(*g).astype(np.float32) / 16
        return a - t, np.where(d > 3 + KAYMA, self.f * self.b / np.maximum(d - KAYMA, .1), 0)


def oranlar(rec, adim=4):
    """[(kare, zaman, metre/model oranı, nokta sayısı)]"""
    zaman = {a: t for t, a in json.load(open("data/tunel/zaman.json"))}
    S, son = Stereo(), []
    print(f"stereo baz {S.b*100:.2f} cm")
    for im in sorted((i for i in rec.images.values() if i.has_pose and i.name.startswith("rgb")), key=lambda i: i.name)[::adim]:
        dt, Z = S.derinlik(zaman[im.name])
        if abs(dt) > .012:
            continue
        T = im.cam_from_world()
        X = np.array([rec.points3D[p.point3D_id].xyz for p in im.points2D if p.has_point3D()])
        if len(X) < 20:
            continue
        son.append((im, zaman[im.name], X @ T.rotation.matrix().T + T.translation, Z))
    # ölçek bilinmeden IR kamerasına taşınamaz (öteleme metredir): sabit nokta yinelemesi
    genel, cikti = None, []
    for tur in range(4):
        cikti = []
        for im, t, Y, Z in son:
            s = genel or np.median(Z[Z > 0]) / np.median(Y[:, 2])
            for _ in range(3 if genel is None else 2):
                q = (Y * s) @ S.T[:3, :3].T + S.T[:3, 3]
                u, v = S.f * q[:, 0] / q[:, 2] + S.cx, S.f * q[:, 1] / q[:, 2] + S.cy
                ok = (q[:, 2] > .4) & (u >= 1) & (u < 639) & (v >= 1) & (v < 479)
                z = np.zeros(len(q)); z[ok] = Z[v[ok].astype(int), u[ok].astype(int)]
                ok &= (z > .5) & (z < 6)
                if ok.sum() < 15:
                    break
                s *= np.median(z[ok] / q[ok, 2])
            else:
                r = z[ok] / q[ok, 2]
                if np.median(np.abs(r - np.median(r))) < .08:
                    cikti.append((im.name, t, s, int(ok.sum())))
        if not cikti:
            raise SystemExit("ölçek bulunamadı")
        genel = float(np.median([c[2] for c in cikti]))
    return cikti, genel


if __name__ == "__main__":
    import sys, pycolmap
    rec = pycolmap.Reconstruction(sys.argv[1])
    c, g = oranlar(rec)
    a = np.array([q[2] for q in c]) / g
    print(f"{len(c)} kare, ölçek {g:.5f}; kareden kareye dağılım (yüzde) {np.percentile(a, [5, 25, 50, 75, 95]).round(3)}")
    for k in range(0, len(c), max(1, len(c) // 20)):
        print(c[k][0], f"yerel ölçek/genel {np.median(a[k:k+max(1, len(c)//20)]):.3f}")
