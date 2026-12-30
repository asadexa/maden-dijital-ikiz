"""Kayan perde düzeltmesinin yönünü ve etkisini gerçek veride sınar (referans yörünge kullanılmaz).

Mevcut modelde her görüntü için 3B noktaların beklenen ve gözlenen yönleri karşılaştırılır. Kareyi en iyi
oturtan küçük dönme çıkarıldıktan sonra kalan açısal hata, düzeltmesiz / doğru / ters yönde ölçülür.
"""
import numpy as np
import yorunge
from imu import Duzeltici
from sfm import kalibrasyon
from yollar import KOK

rec = yorunge.en_buyuk_model(KOK + "/ba")
zaman = np.loadtxt(KOK + "/zaman.txt")
R_ki = {k: v[1][:3, :3] for k, v in kalibrasyon().items()}
D = {ad: Duzeltici(i) for ad, i in (("dogru", 1.), ("ters", -1.), ("yok", 0.))}
g = D["dogru"]
sat = []
for im in rec.images.values():
    if not im.has_pose:
        continue
    k, no = im.name[:4], int(im.name[5:10])
    p2 = [p for p in im.points2D if p.has_point3D()]
    if len(p2) < 60:
        continue
    cam = rec.cameras[im.camera_id]
    uv = np.array([p.xy for p in p2])
    n = cam.cam_from_img(uv)
    d = np.c_[n, np.ones(len(n))]; d /= np.linalg.norm(d, axis=1)[:, None]
    X = np.array([rec.points3D[p.point3D_id].xyz for p in p2])
    T = im.cam_from_world()
    b = X @ T.rotation.matrix().T + T.translation
    b /= np.linalg.norm(b, axis=1)[:, None]
    hiz = np.degrees(np.linalg.norm(g.donus(zaman[no], np.array([0., cam.height]), cam.height, R_ki[k])[1] * 2)) / .031
    s = []
    for ad in ("yok", "dogru", "ters"):
        q = D[ad].isin(d, zaman[no], uv[:, 1], cam.height, R_ki[k])
        for _ in range(4):                                  # en iyi küçük dönmeyi çıkar (aykırılara dayanıklı)
            r = q - b
            w = 1 / np.maximum(np.linalg.norm(r, axis=1), 1e-3)
            S = np.zeros((len(q), 3, 3))
            S[:, 0, 1], S[:, 0, 2], S[:, 1, 2] = -q[:, 2], q[:, 1], -q[:, 0]
            S -= S.transpose(0, 2, 1)
            A = (-S * w[:, None, None]).reshape(-1, 3)
            t = np.linalg.lstsq(A, (-r * w[:, None]).ravel(), rcond=None)[0]
            from scipy.spatial.transform import Rotation
            q = Rotation.from_rotvec(t).apply(q)
        s.append(np.degrees(np.median(np.linalg.norm(q - b, axis=1))) * 60)
    sat.append((hiz, *s))
S = np.array(sat)
print("görüntü", len(S), " medyan kalan hata (açı dakikası; 1 piksel ~7,4')")
print("dönüş hızı      adet   düzeltmesiz   doğru   ters")
for a, b in ((0, 10), (10, 30), (30, 60), (60, 999)):
    m = (S[:, 0] >= a) & (S[:, 0] < b)
    if m.any():
        print(f"{a:3}-{b:3} der/s  {m.sum():5}   " + "   ".join(f"{v:7.2f}" for v in np.median(S[m, 1:], 0)))
