"""Drone fotoğraflarından yüzeye oturtulmuş, 15 cm/piksel düz (orto) görüntü üretir."""
import cv2, numpy as np, pycolmap
import resmi
from ortak import *

GSD = .15
PEN = (-420, 640, -330, 400)          # x0, x1, y0, y1 (yerel metre)


def doldur(z, taban):
    """Boş hücreleri resmî araziyle tamamlar (yalnız görüntü için; ölçümde kullanılmaz)."""
    return np.where(np.isfinite(z), z, taban)


if __name__ == "__main__":
    rec = pycolmap.Reconstruction(str(SFM / "model/1"))
    z = doldur(np.load(KOK / "yuzey.npz")["dsm"], resmi.yukseklik(2019))
    x0, x1, y0, y1 = PEN
    W, H = int((x1 - x0) / GSD), int((y1 - y0) / GSD)
    ims = [im for im in rec.images.values() if im.has_pose]
    C = np.array([im.projection_center() for im in ims])
    eks = np.array([im.cam_from_world().rotation.matrix()[2] for im in ims])
    par = {i: np.array(c.params) for i, c in rec.cameras.items()}
    cik = np.zeros((H, W, 3), np.uint8)
    B = 400
    # Blok başına, yere tam tepeden bakan en yakın birkaç fotoğraf; piksel başına en dik bakan seçilir
    X, Y = np.meshgrid(np.arange(x0, x1, B * GSD), np.arange(y1, y0, -B * GSD))
    is_ = {}
    for bx, by in zip(X.ravel(), Y.ravel()):
        m = np.array([bx + B * GSD / 2, by - B * GSD / 2])
        zem = resmi.ornekle(z, m[None])[0]
        yer = C[:, :2] + eks[:, :2] * ((zem - C[:, 2]) / eks[:, 2])[:, None]       # bakış ekseninin yere değdiği yer
        for k in np.argsort(np.linalg.norm(yer - m, axis=1) + .7 * np.linalg.norm(C[:, :2] - m, axis=1))[:3]:
            is_.setdefault(int(k), []).append((bx, by))
    puan = np.full((H, W), np.inf, np.float32)
    for k, bl in is_.items():
        im, T = ims[k], ims[k].cam_from_world()
        g = cv2.imread(str(FOTO / im.name)); R, t = T.rotation.matrix(), T.translation
        fx, fy, cx, cy, k1, k2, p1, p2, k3, k4, k5, k6 = par[im.camera_id]
        for bx, by in bl:
            c0, r0 = round((bx - x0) / GSD), round((y1 - by) / GSD)
            c1, r1 = min(c0 + B, W), min(r0 + B, H)
            xx, yy = np.meshgrid(x0 + (np.arange(c0, c1) + .5) * GSD, y1 - (np.arange(r0, r1) + .5) * GSD)
            zz = resmi.ornekle(z, np.stack([xx, yy], -1))
            q = np.stack([xx, yy, zz], -1) @ R.T + t
            u, v = q[..., 0] / q[..., 2], q[..., 1] / q[..., 2]; r2 = u * u + v * v; s = (1 + r2 * (k1 + r2 * (k2 + r2 * k3))) / (1 + r2 * (k4 + r2 * (k5 + r2 * k6)))
            a = fx * (u * s + 2 * p1 * u * v + p2 * (r2 + 2 * u * u)) + cx - .5
            b = fy * (v * s + p1 * (r2 + 2 * v * v) + 2 * p2 * u * v) + cy - .5
            ok = (a > 0) & (a < EN - 1) & (b > 0) & (b < BOY - 1) & (r2 < .6)
            d = np.where(ok, np.hypot(xx - C[k, 0], yy - C[k, 1]), np.inf).astype(np.float32)
            ps = puan[r0:r1, c0:c1]; sec = d < ps
            # 5472 piksellik fotoğraf çıktıdan ~4 kat ayrıntılı: örneklemeden önce yumuşat
            cik[r0:r1, c0:c1][sec] = cv2.remap(g, a.astype(np.float32), b.astype(np.float32), cv2.INTER_AREA)[sec]
            ps[sec] = d[sec]
    cv2.imwrite(str(KOK / "orto.jpg"), cik, [cv2.IMWRITE_JPEG_QUALITY, 88])
    print("orto", cik.shape, "dolu %.1f%%" % (100 * np.isfinite(puan).mean()), len(is_), "fotoğraf")
