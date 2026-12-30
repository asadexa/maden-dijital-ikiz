"""Fotoğrafları eşleştirir ve kameraları, uçağın ölçtüğü konumları kullanarak hizalar."""
import subprocess, sys, time
import numpy as np, pycolmap
from ortak import *


def kos(ad, *arg):
    t = time.time()
    with open(SFM / f"{ad}.log", "w") as f:
        subprocess.run([COLMAP, ad, *map(str, arg)], stdout=f, stderr=subprocess.STDOUT, check=True)
    print(f"{ad}: {time.time() - t:.0f} s", flush=True)


def main():
    SFM.mkdir(exist_ok=True)
    db = SFM / "db.db"
    kam, _, _ = proje()
    adlar = sorted(kam)
    if not db.exists():
        kos("feature_extractor", "--database_path", db, "--image_path", FOTO, "--ImageReader.single_camera", 1,
            "--ImageReader.camera_model", "OPENCV", "--ImageReader.camera_params",
            f"{F0},{F0},{EN/2},{BOY/2},0,0,0,0", "--FeatureExtraction.max_image_size", 2736)
        K = np.array([kam[a] for a in adlar])
        cift = set()
        for i, k in enumerate(K):
            for j in np.argsort(np.linalg.norm(K - k, axis=1))[1:41]:
                cift.add((min(i, j), max(i, j)))
        (SFM / "cift.txt").write_text("\n".join(f"{adlar[i]} {adlar[j]}" for i, j in sorted(cift)))
        print(len(cift), "çift")
        kos("matches_importer", "--database_path", db, "--match_list_path", SFM / "cift.txt")
    with pycolmap.Database.open(str(db)) as d:
        d.clear_pose_priors()
        for im in d.read_all_images():
            p = pycolmap.PosePrior(position=kam[im.name], position_covariance=np.diag([.03**2, .03**2, .05**2]),
                                   coordinate_system=pycolmap.PosePriorCoordinateSystem.CARTESIAN)
            p.corr_data_id = im.data_id
            d.write_pose_prior(p)
    (SFM / "model").mkdir(exist_ok=True)
    kos("pose_prior_mapper", "--database_path", db, "--image_path", FOTO, "--output_path", SFM / "model",
        "--use_robust_loss_on_prior_position", 1, "--Mapper.ba_global_frames_ratio", 1.3,
        "--Mapper.ba_global_points_ratio", 1.3)


if __name__ == "__main__":
    main()
