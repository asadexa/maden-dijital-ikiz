"""Hizalanmış fotoğraflardan ekran kartıyla yoğun nokta bulutu çıkarır."""
import subprocess, sys, time
from ortak import *

Y = KOK / "yogun"
BOYUT = int(os.environ.get("DRONE_BOYUT", 1824))


def kos(ad, *arg):
    t = time.time()
    with open(KOK / f"{ad}.log", "w") as f:
        subprocess.run([COLMAP, ad, *map(str, arg)], stdout=f, stderr=subprocess.STDOUT, check=True)
    print(f"{ad}: {time.time() - t:.0f} s", flush=True)


if __name__ == "__main__":
    if not (Y / "sparse").exists():
        kos("image_undistorter", "--image_path", FOTO, "--input_path", SFM / "model" / "1", "--output_path", Y,
            "--output_type", "COLMAP", "--max_image_size", BOYUT)
    # yarım kalırsa biten fotoğrafları atlayarak sürer
    kos("patch_match_stereo", "--workspace_path", Y, "--PatchMatchStereo.geom_consistency", 0,
        "--PatchMatchStereo.filter", 1, "--PatchMatchStereo.window_step", 2, "--PatchMatchStereo.num_iterations", 4,
        "--PatchMatchStereo.cache_size", 4)
    kos("stereo_fusion", "--workspace_path", Y, "--input_type", "photometric", "--output_path", Y / "nokta.ply",
        "--StereoFusion.min_num_pixels", 4, "--StereoFusion.max_reproj_error", 1.5, "--StereoFusion.cache_size", 4)
