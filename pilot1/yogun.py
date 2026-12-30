"""Balıkgözü kareleri perspektif görünümlere böler ve ekran kartıyla yoğun nokta bulutu çıkarır.

Pozlar önce kontrol istasyonlarıyla metreye ve 'map' koordinatına taşınır; çıktı da bu koordinattadır.
"""
import argparse, shutil, subprocess, time
from pathlib import Path
import cv2, numpy as np
from scipy.spatial.transform import Rotation
import yorunge
from yollar import KOK as KOK_DIZIN

N, F = 640, 320.0                                   # 90 derece görüş
YON = {"sol": (-45, 0), "sag": (45, 0), "tavan": (0, 60)}   # kamera eksenine göre (yaw, pitch) derece


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--colmap", default="data/araclar/colmap404/bin/colmap.exe")
    a.add_argument("--kok", default=KOK_DIZIN + "/yogun")
    a.add_argument("--adim", type=int, default=3)
    a.add_argument("--yonler", default="sol,sag")
    a = a.parse_args()
    kok = Path(a.kok)
    shutil.rmtree(kok, ignore_errors=True)
    for d in ("images", "sparse", "stereo/depth_maps", "stereo/normal_maps", "stereo/consistency_graphs"):
        (kok / d).mkdir(parents=True)
    rec, (s, R, t) = yorunge.rapor()
    harita = {}
    u, v = np.meshgrid(np.arange(N) + .5, np.arange(N) + .5)
    isin = np.stack([(u - N / 2) / F, (v - N / 2) / F, np.ones_like(u)], -1)
    for k, par in yorunge.kameralar(rec).items():
        maske = cv2.imread(f"{KOK_DIZIN}/gpu/maske/{k}.png", 0)
        for y in a.yonler.split(","):
            Rv = Rotation.from_euler("YX", YON[y], degrees=True).as_matrix()   # görünümden kameraya
            d = isin @ Rv.T
            fx, fy, cx, cy, *b = par
            r = np.hypot(d[..., 0], d[..., 1])
            th = np.arctan2(r, d[..., 2])
            td = th * (1 + sum(c * th ** (2 * i + 2) for i, c in enumerate(b)))
            o = td / np.maximum(r, 1e-12)
            mx, my = (fx * d[..., 0] * o + cx).astype(np.float32), (fy * d[..., 1] * o + cy).astype(np.float32)
            harita[k, y] = Rv, mx - .5, my - .5, cv2.remap(maske, mx - .5, my - .5, cv2.INTER_NEAREST)
    g = []
    for im in rec.images.values():
        k, ad = im.name.split("/")
        if not im.has_pose or int(ad[:5]) % a.adim:
            continue
        T = im.cam_from_world()
        Rc, C = T.rotation.matrix() @ R.T, s * R @ im.projection_center() + t    # map -> kamera
        for y in a.yonler.split(","):
            Rv, mx, my, m = harita[k, y]
            yeni = f"{k}_{y}_{ad[:5]}.png"
            p = cv2.remap(cv2.imread(f"{KOK_DIZIN}/images/{im.name}"), mx, my, cv2.INTER_AREA)
            p[m == 0] = 0
            cv2.imwrite(str(kok / "images" / yeni), p)
            g.append((yeni, Rv.T @ Rc, C))
    with open(kok / "sparse/images.txt", "w") as f:
        for i, (ad, Rg, C) in enumerate(g, 1):
            q = Rotation.from_matrix(Rg).as_quat()[[3, 0, 1, 2]]
            print(i, *q, *(-Rg @ C), 1, ad, "\n", file=f)
    (kok / "sparse/cameras.txt").write_text(f"1 PINHOLE {N} {N} {F} {F} {N/2} {N/2}\n")
    (kok / "sparse/points3D.txt").write_text("")
    C, z = np.array([x[2] for x in g]), np.array([x[1][2] for x in g])
    with open(kok / "stereo/patch-match.cfg", "w") as f, open(kok / "stereo/fusion.cfg", "w") as h:
        for i, (ad, _, _) in enumerate(g):
            baz, aci = np.linalg.norm(C - C[i], axis=1), z @ z[i]
            puan = np.exp(-(np.log(np.maximum(baz, 1e-6) / .8) ** 2)) * np.clip(aci - .5, 0, None)
            puan[baz < .15] = 0
            j = np.argsort(-puan)[:8]
            j = j[puan[j] > 0]
            if len(j) >= 2:
                print(ad, ", ".join(g[n][0] for n in j), sep="\n", file=f)
                print(ad, file=h)
    print(len(g), "görünüm", flush=True)
    t0, exe = time.time(), str(Path(a.colmap).resolve())
    for ad, arg in {
        "patch_match_stereo": ["--workspace_path", kok, "--PatchMatchStereo.geom_consistency", 0,
                               "--PatchMatchStereo.depth_min", .4, "--PatchMatchStereo.depth_max", 12,
                               "--PatchMatchStereo.window_step", 2, "--PatchMatchStereo.num_iterations", 3,
                               "--PatchMatchStereo.filter", 1]
    }.items():
        with open(kok / f"{ad}.log", "w") as f:
            subprocess.run([exe, ad, *map(str, arg)], stdout=f, stderr=subprocess.STDOUT, check=True)
        print(f"{ad}: {time.time()-t0:.0f}s", flush=True)


if __name__ == "__main__":
    main()
