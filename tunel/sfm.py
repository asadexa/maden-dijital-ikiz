"""Tünelde kamera yolu. Ölçek, iki kameranın bilinen mesafesinden gelir; kontrol noktası kullanılmaz."""
import json, shutil, subprocess, sys, time
from pathlib import Path

KOK, COLMAP = Path("data/tunel"), str(Path("data/araclar/colmap404/bin/colmap.exe").resolve())
t0 = time.time()


def colmap(komut, **s):
    with open(KOK / f"{komut}.log", "w") as g:
        subprocess.run([COLMAP, komut] + [x for k, v in s.items() for x in (f"--{k.replace('__', '.')}", str(v))],
                       stdout=g, stderr=subprocess.STDOUT, check=True)
    print(f"{komut}: {time.time()-t0:.0f}s", flush=True)


def main():
    db = KOK / "db.db"
    for x in KOK.glob("db.db*"):
        x.unlink()
    for k, p in json.load(open(KOK / "kamera.json")).items():
        (KOK / "liste.txt").write_text("\n".join(f"{k}/{q.name}" for q in sorted((KOK / "images" / k).glob("*.png"))))
        colmap("feature_extractor", database_path=db, image_path=KOK / "images", image_list_path=KOK / "liste.txt",
               ImageReader__single_camera=1, ImageReader__camera_model="OPENCV", ImageReader__camera_params=",".join(map(str, p)),
               FeatureExtraction__use_gpu=1, SiftExtraction__max_num_features=5000, SiftExtraction__peak_threshold=0.004)
    colmap("rig_configurator", database_path=db, rig_config_path=KOK / "rig.json")
    colmap("matches_importer", database_path=db, match_list_path=KOK / "ciftler.txt", match_type="pairs", FeatureMatching__use_gpu=1)
    shutil.rmtree(KOK / "sparse", ignore_errors=True); (KOK / "sparse").mkdir()
    if "artimli" in sys.argv:
        colmap("mapper", database_path=db, image_path=KOK / "images", output_path=KOK / "sparse", Mapper__ba_refine_sensor_from_rig=0,
               Mapper__ba_refine_focal_length=0, Mapper__ba_refine_extra_params=0, Mapper__init_min_tri_angle=6,
               Mapper__ba_global_frames_ratio=1.3, Mapper__ba_global_points_ratio=1.3)
    else:
        colmap("global_mapper", database_path=db, image_path=KOK / "images", output_path=KOK / "sparse",
               GlobalMapper__ba_refine_focal_length=0, GlobalMapper__ba_refine_extra_params=0, GlobalMapper__ba_refine_sensor_from_rig=0)


if __name__ == "__main__":
    main()
