"""Tünelin fotogerçekçi eğitimi için veri: bozulması giderilmiş renkli kareler, düzeltilmiş yol, başlangıç noktaları."""
import json, shutil, sys
from pathlib import Path
import cv2, numpy as np
sys.path.insert(0, "tunel")
import yol, yerlestir

KOK, W, H, F = Path("data/splat_tunel/veri"), 640, 480, 480.0
shutil.rmtree(KOK, ignore_errors=True); KOK.mkdir(parents=True)
y = yol.yukle(); p = json.load(open("data/tunel/kamera.json"))["rgb"]
K0 = np.array([[p[0], 0, p[2]], [0, p[1], p[3]], [0, 0, 1.]]); K1 = np.array([[F, 0, W / 2], [0, F, H / 2], [0, 0, 1.]])
h = cv2.initUndistortRectifyMap(K0, np.array(p[4:8]), None, K1, (W, H), cv2.CV_32FC1)
m = cv2.remap(np.full((H, W), 255, np.uint8), *h, cv2.INTER_NEAREST); cv2.imwrite(str(KOK / "maske.png"), cv2.erode(m, np.ones((5, 5), np.uint8), borderValue=255))
G = yerlestir.dik(yerlestir.yukari(y)); X = yol.noktalar(y) @ G.T; C = y["C"] @ G.T; mer = np.median(X, 0)
kare = []
for i, ad in enumerate(y["ad"]):
    n = Path(ad).stem
    cv2.imwrite(str(KOK / f"{n}.jpg"), cv2.remap(cv2.imread(f"data/tunel/renk/{n}.png"), *h, cv2.INTER_CUBIC), [cv2.IMWRITE_JPEG_QUALITY, 95])
    R = y["R"][i] @ G.T; T = np.eye(4); T[:3, :3], T[:3, 3] = R, -R @ (C[i] - mer)
    kare.append({"ad": f"{n}.jpg", "maske": "maske.png", "kare": int(n), "w2c": T.tolist()})
# Başlangıç: kızılötesi stereodan gelen yoğun yüzey (4 cm) + yalnız uzakta kalan seyrek noktalar; renk karelerden örneklenir
from scipy.spatial import cKDTree
Q = np.load("data/tunel/yogun.npy")[:, :3] @ G.T
S = X[cKDTree(Q).query(X)[0] > .15]
X = np.r_[Q, S]; boy = np.r_[np.full(len(Q), .03), np.full(len(S), .08)]
top, ag = np.zeros((len(X), 3)), np.zeros(len(X))
for j in range(0, len(kare), 4):
    T = np.array(kare[j]["w2c"]); Z = (X - mer) @ T[:3, :3].T + T[:3, 3]
    k = np.nonzero((Z[:, 2] > .4) & (Z[:, 2] < 6))[0]; z = Z[k]
    u, v = (F * z[:, 0] / z[:, 2] + W / 2).astype(int), (F * z[:, 1] / z[:, 2] + H / 2).astype(int)
    o = (u >= 0) & (u < W) & (v >= 0) & (v < H); k, u, v, z = k[o], u[o], v[o], z[o]
    g = cv2.imread(str(KOK / kare[j]["ad"]))[v, u, ::-1]; w = np.exp(-z[:, 2])
    top[k] += g * w[:, None]; ag[k] += w
ok = (ag > 0) & (np.linalg.norm(X - mer, axis=1) < 70)
np.savez_compressed(KOK / "noktalar.npz", xyz=(X[ok] - mer).astype(np.float32), rgb=(top[ok] / ag[ok][:, None]).astype(np.uint8), boy=boy[ok].astype(np.float32))
json.dump({"W": W, "H": H, "F": F, "merkez": mer.tolist(), "kareler": kare}, open(KOK / "kareler.json", "w"))
print(len(kare), "kare", ok.sum(), "nokta")
