"""İki balıkgözü kameralı düzenekle kamera yolu ve seyrek 3B model (COLMAP, ekran kartıyla).

GTX 10xx için COLMAP 4.0.4 gerekir: 4.1 ve sonrasının Windows paketleri CUDA 13 ile derlendi, bu nesli desteklemiyor.
"""
import argparse, itertools, json, shutil, subprocess, time
from pathlib import Path
import cv2, numpy as np, yaml
from scipy.spatial.transform import Rotation
import operator_maske
from yollar import KOK as KOK_DIZIN


def kalibrasyon(dosya="data/hilti/calib.yaml"):
    satir = [s for s in Path(dosya).read_text().splitlines() if not s.startswith("%YAML")]
    c = yaml.safe_load("\n".join(satir))
    return {k: (c[k]["intrinsics"] + c[k]["distortion_coeffs"], np.array(c[k]["T_cam_imu"]), c[k]["resolution"])
            for k in ("cam0", "cam1")}


def daire(par, boyut, aci):
    """90 derecenin ötesi balıkgözü modelinde tanımsız: geçerli görüş dairesi."""
    fx, fy, cx, cy, *d = par
    th = np.radians(aci)
    r = th * (1 + sum(v * th ** (2 * i + 2) for i, v in enumerate(d)))
    m = np.zeros(boyut[::-1], np.uint8)
    cv2.ellipse(m, (round(cx), round(cy)), (round(r * fx), round(r * fy)), 0, 0, 360, 255, -1)
    return m


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--colmap", default="data/araclar/colmap404/bin/colmap.exe")
    a.add_argument("--kareler", default=KOK_DIZIN + "/images")
    a.add_argument("--kok", default=KOK_DIZIN + "/gpu")
    a.add_argument("--aci", type=float, default=82, help="kullanılacak en büyük görüş açısı (derece)")
    a.add_argument("--oznitelik", type=int, default=6000)
    a.add_argument("--ortusme", type=int, default=10)
    a.add_argument("--dongu", type=int, default=6, help="uzak kareler arası eşleştirme için kare adımı")
    a = a.parse_args()
    kok, kal, t0 = Path(a.kok), kalibrasyon(), time.time()
    shutil.rmtree(kok, ignore_errors=True)
    (kok / "maske").mkdir(parents=True)
    (kok / "sparse").mkdir()
    db = kok / "db.db"

    def colmap(komut, **s):
        arg = [str(Path(a.colmap).resolve()), komut] + [x for k, v in s.items() for x in (f"--{k.replace('__', '.')}", str(v))]
        with open(kok / f"{komut}.log", "a") as g:
            subprocess.run(arg, stdout=g, stderr=subprocess.STDOUT, check=True)
        print(f"{komut}: {time.time()-t0:.0f}s", flush=True)

    adlar = sorted(p.name for p in Path(a.kareler, "cam0").glob("*.jpg"))
    for k, (par, _, boyut) in kal.items():
        m = operator_maske.maske([Path(a.kareler, k, n) for n in adlar], daire(par, boyut, a.aci))
        cv2.imwrite(str(kok / "maske" / f"{k}.png"), m)
        liste = kok / f"{k}.txt"
        liste.write_text("\n".join(f"{k}/{n}" for n in adlar))
        colmap("feature_extractor", database_path=db, image_path=a.kareler, image_list_path=liste,
               ImageReader__single_camera=1, ImageReader__camera_model="OPENCV_FISHEYE",
               ImageReader__camera_params=",".join(map(str, par)),
               ImageReader__camera_mask_path=kok / "maske" / f"{k}.png",
               FeatureExtraction__use_gpu=1, SiftExtraction__max_num_features=a.oznitelik,
               SiftExtraction__peak_threshold=0.003)
    T10 = kal["cam1"][1] @ np.linalg.inv(kal["cam0"][1])
    q = Rotation.from_matrix(T10[:3, :3]).as_quat()[[3, 0, 1, 2]]
    (kok / "rig.json").write_text(json.dumps([{"cameras": [
        {"image_prefix": "cam0/", "ref_sensor": True},
        {"image_prefix": "cam1/", "cam_from_rig_rotation": q.tolist(),
         "cam_from_rig_translation": T10[:3, 3].tolist()}]}]))
    colmap("rig_configurator", database_path=db, rig_config_path=kok / "rig.json")
    colmap("sequential_matcher", database_path=db, FeatureMatching__use_gpu=1,
           SequentialMatching__overlap=a.ortusme, SequentialMatching__quadratic_overlap=1)
    seyrek = [f"{k}/{n}" for n in adlar[::a.dongu] for k in kal]
    (kok / "ciftler.txt").write_text("\n".join(f"{x} {y}" for x, y in itertools.combinations(seyrek, 2)))
    colmap("matches_importer", database_path=db, match_list_path=kok / "ciftler.txt", match_type="pairs",
           FeatureMatching__use_gpu=1)
    colmap("global_mapper", database_path=db, image_path=a.kareler, output_path=kok / "sparse",
           **{f"GlobalMapper__ba_refine_{x}": 0 for x in ("focal_length", "extra_params", "sensor_from_rig")})


if __name__ == "__main__":
    main()
