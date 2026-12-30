"""Gaussian Splatting eğitimi için perspektif görünümler + pozlar + başlangıç noktaları hazırlar."""
import json, shutil, sys
from pathlib import Path
import cv2, numpy as np
from scipy.spatial.transform import Rotation

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "pilot1"))
import yorunge                      # noqa: E402

N, F = 640, 320.0
YON = {"sol": (-45, 0), "sag": (45, 0), "ust": (0, 55), "alt": (0, -55)}
KOK = Path("data/splat/veri")


def main(adim=2):
    shutil.rmtree(KOK, ignore_errors=True)
    KOK.mkdir(parents=True)
    rec, (s, R, t) = yorunge.rapor()
    u, v = np.meshgrid(np.arange(N) + .5, np.arange(N) + .5)
    isin = np.stack([(u - N / 2) / F, (v - N / 2) / F, np.ones_like(u)], -1)
    harita = {}
    for k, par in yorunge.kameralar(rec).items():
        maske = cv2.imread(f"data/pilot1/gpu/maske/{k}.png", 0)
        fx, fy, cx, cy, *b = par
        for y, aci in YON.items():
            Rv = Rotation.from_euler("YX", aci, degrees=True).as_matrix()
            d = isin @ Rv.T
            r = np.hypot(d[..., 0], d[..., 1])
            th = np.arctan2(r, d[..., 2])
            o = th * (1 + sum(c * th ** (2 * i + 2) for i, c in enumerate(b))) / np.maximum(r, 1e-12)
            mx = (fx * d[..., 0] * o + cx - .5).astype(np.float32)
            my = (fy * d[..., 1] * o + cy - .5).astype(np.float32)
            m = cv2.remap(maske, mx, my, cv2.INTER_NEAREST)
            m = cv2.erode(m, np.ones((9, 9), np.uint8), borderValue=255)
            harita[k, y] = Rv, mx, my
            cv2.imwrite(str(KOK / f"maske_{k}_{y}.png"), m)
    X = np.array([p.xyz for p in rec.points3D.values() if p.track.length() >= 3]) * s @ R.T + t
    renk = np.array([p.color for p in rec.points3D.values() if p.track.length() >= 3])
    merkez = np.median(X, 0)
    kare = []
    for im in sorted(rec.images.values(), key=lambda i: i.name):
        k, ad = im.name.split("/")
        no = int(ad[:5])
        if not im.has_pose or no % adim:
            continue
        Rc = im.cam_from_world().rotation.matrix() @ R.T
        C = s * R @ im.projection_center() + t - merkez
        g = cv2.imread(f"data/pilot1/images/{im.name}")
        for y in YON:
            Rv, mx, my = harita[k, y]
            yeni = f"{k}_{y}_{no:05d}.jpg"
            cv2.imwrite(str(KOK / yeni), cv2.remap(g, mx, my, cv2.INTER_AREA), [cv2.IMWRITE_JPEG_QUALITY, 93])
            W = np.eye(4)
            W[:3, :3], W[:3, 3] = Rv.T @ Rc, -Rv.T @ Rc @ C
            kare.append({"ad": yeni, "maske": f"maske_{k}_{y}.png", "kare": no, "w2c": W.tolist()})
    ok = np.linalg.norm(X - merkez, axis=1) < 80
    np.savez_compressed(KOK / "noktalar.npz", xyz=(X[ok] - merkez).astype(np.float32), rgb=renk[ok].astype(np.uint8))
    (KOK / "kareler.json").write_text(json.dumps({"N": N, "F": F, "merkez": merkez.tolist(), "kareler": kare}))
    print(len(kare), "görünüm", ok.sum(), "nokta")


if __name__ == "__main__":
    main()
