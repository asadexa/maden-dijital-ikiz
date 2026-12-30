"""Modeli taramada bulur: yerçekimiyle düzle, plan görünümünde tüm açı ve konumları FFT ile dene, en iyi adayları ICP'yle yarıştır."""
import sys
import cv2, numpy as np, open3d as o3d
from scipy.signal import fftconvolve
from scipy.spatial.transform import Rotation
import hizala, olcek, plan_uret, yol

H = 0.20


def yukari(y):
    """Modeldeki yukarı yönü: ivmeölçer (RealSense, IR sol kamerayla aynı eksenler) + kare yönelimleri."""
    a = np.loadtxt("data/min3d/und_2/und_2_imu_rs.csv", delimiter=",", skiprows=1)
    Rr = olcek.Stereo().T[:3, :3]                                        # renkli -> IR sol
    son = [(Rr.T @ a[(a[:, 0] > t - .5) & (a[:, 0] < t + .5), 1:4].mean(0)) @ R for t, R in zip(y["t"][::10], y["R"][::10])]
    g = np.median(son, 0)
    return g / np.linalg.norm(g)


def dik(u):
    """u'yu +z yapan dönme."""
    return Rotation.align_vectors([[0, 0, 1.]], [u])[0].as_matrix()


def izgara(p, o, b):
    G = np.zeros(b, np.float32)
    ij = ((p - o) / H).astype(int)
    ok = ((ij >= 0) & (ij < b)).all(1)
    np.add.at(G, tuple(ij[ok].T), 1)
    return np.minimum(G, 3) / 3


def adaylar(X, T, adet=6):
    """X: düzlenmiş model, T: tarama. Taban ve tavan dışındaki yükseklik kuşağı (duvarlar) kullanılır."""
    kus = lambda p: p[(p[:, 2] > np.percentile(p[:, 2], 25)) & (p[:, 2] < np.percentile(p[:, 2], 75)), :2]
    # taramada kot değişken: yerel tabandan 0,5-1,6 m
    o = T[:, :2].min(0) - 1
    boy = tuple(np.ceil((T[:, :2].max(0) + 1 - o) / plan_uret.H).astype(int))
    zt = plan_uret.taban(T, o, boy); ij = ((T[:, :2] - o) / plan_uret.H).astype(int); h = T[:, 2] - zt[ij[:, 0], ij[:, 1]]
    W = T[(h > .5) & (h < 1.6), :2]
    A = izgara(W, o, tuple(np.ceil((T[:, :2].max(0) - o) / H).astype(int) + 2))
    A = cv2.GaussianBlur(A, (0, 0), 1.5)
    m = kus(X); m = m - m.mean(0)
    son = []
    for d in np.arange(0, 360, 1.5):
        c, s = np.cos(np.radians(d)), np.sin(np.radians(d))
        q = m @ np.array([[c, s], [-s, c]])
        qo = q.min(0) - H
        B = izgara(q, qo, tuple(np.ceil((q.max(0) - qo) / H).astype(int) + 2))
        K = fftconvolve(A, B[::-1, ::-1], mode="full") / np.sqrt((B ** 2).sum())
        for _ in range(3):
            i = np.unravel_index(K.argmax(), K.shape)
            son.append((float(K[i]), d, (np.array(i) - np.array(B.shape) + 1) * H + o - qo))
            K[max(0, i[0] - 25):i[0] + 25, max(0, i[1] - 25):i[1] + 25] = 0
    son.sort(key=lambda v: -v[0])
    sec = []
    for p, d, t in son:
        if all(np.linalg.norm(t - v[2]) > 4 or abs((d - v[1] + 180) % 360 - 180) > 10 for v in sec):
            sec.append((p, d, t))
        if len(sec) == adet:
            break
    return sec, kus(X).mean(0)


def yerlestir(X, T, U, yaz=True):
    """X (m, model ekseni) -> tarama. En iyi 4x4 ve adayların puanları."""
    G = np.eye(4); G[:3, :3] = dik(U)
    Y = X @ G[:3, :3].T
    sec, mer = adaylar(Y, T)
    kd = o3d.geometry.PointCloud(o3d.utility.Vector3dVector(T.astype(float))).voxel_down_sample(.06)
    son = []
    for p, d, t in sec:
        A = np.eye(4); A[:3, :3] = Rotation.from_euler("z", d, degrees=True).as_matrix()
        A[:2, 3] = t - A[:2, :2] @ mer
        Q = Y @ A[:3, :3].T + A[:3, 3]
        n = T
        A[2, 3] = np.percentile(n[(np.abs(n[:, :2] - Q[:, :2].mean(0)) < 6).all(1), 2], 30) - np.percentile(Q[:, 2], 30)
        M, _ = hizala.incelt(X, T, A @ G)
        u = np.asarray(o3d.geometry.PointCloud(o3d.utility.Vector3dVector((X @ M[:3, :3].T + M[:3, 3])[::3])).compute_point_cloud_distance(kd))
        egim = np.degrees(np.arccos(np.clip((M[:3, :3] @ U)[2], -1, 1)))
        son.append((float((u < .2).mean()), float(np.median(u)), d, egim, M))
        if yaz:
            print(f"  aday açı {d:5.1f} plan puanı {p:.2f} -> 20 cm içinde %{100*son[-1][0]:.0f}, medyan {100*son[-1][1]:.0f} cm, eğim {egim:.1f}°, başlangıç {(M @ [0, 0, 0, 1])[:2].round(0)}", flush=True)
    son.sort(key=lambda v: -v[0])
    return son[0][4], son


if __name__ == "__main__":
    T = plan_uret.yukle()
    y = yol.yukle()
    U = yukari(y); print("yukarı", U.round(3))
    X = yol.noktalar(y)
    M, _ = yerlestir(X, T, U)
    np.save("data/tunel/hiza.npy", M)
