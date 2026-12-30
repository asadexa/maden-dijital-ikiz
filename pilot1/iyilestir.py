"""Kamera kalibrasyonunu da serbest bırakan son demet dengelemesi. Plan veya referans kullanılmaz."""
import time
from pathlib import Path
import pycolmap, yorunge
from yollar import KOK as KOK_DIZIN

bagli = Path(KOK_DIZIN + "/gpu/sparse_bagli/0")          # yeniden_bagla.py yolu onardıysa ondan devam et
rec = pycolmap.Reconstruction(bagli) if bagli.exists() else yorunge.en_buyuk_model(KOK_DIZIN + "/gpu")
# Az noktaya tutunan karenin yeri güvenilmez; tek böyle kare onlarca metre hata yapabiliyor
EN_AZ_NOKTA = 40
for f in list(rec.frames.values()):
    gor = [rec.images[d.id] for d in f.data_ids]
    if f.has_pose() and sum(i.num_points3D for i in gor) < EN_AZ_NOKTA:
        print("elenen kare:", gor[0].name, sum(i.num_points3D for i in gor), "nokta")
        rec.deregister_frame(f.frame_id)


def ele(rec, piksel, aci=1.5):
    """Kameranın arkasına düşen, kötü yansıyan veya çok dar açıyla görülen noktaları atar."""
    m = pycolmap.ObservationManager(rec)
    n = m.filter_observations_with_negative_depth() + m.filter_all_points3D(piksel, aci)
    print(f"elenen gözlem {n}, kalan nokta {rec.num_points3D()}, yansıtma hatası {rec.compute_mean_reprojection_error():.3f}", flush=True)


o = pycolmap.BundleAdjustmentOptions(refine_focal_length=True, refine_principal_point=True, refine_extra_params=True,
                                     refine_sensor_from_rig=True, print_summary=False)
o.ceres.use_gpu = False
o.ceres.loss_function_type = pycolmap.LossFunctionType.CAUCHY       # kalan aykırı eşleşmeler sonucu çekmesin
t = time.time()
for i in rec.cameras: print("önce ", rec.cameras[i].params.round(4))
# Tek bozuk nokta düzeltmeyi yanıltabiliyor: ele -> düzelt döngüsü, eşik giderek daralır
for tur, (piksel, adim) in enumerate(((8, 15), (4, 20), (2, 25))):
    ele(rec, piksel)
    o.ceres.solver_options.max_num_iterations = adim
    pycolmap.bundle_adjustment(rec, o)
    print(f"tur {tur + 1}: {time.time()-t:.0f}s", flush=True)
ele(rec, 2)
for i in rec.cameras: print("sonra", rec.cameras[i].params.round(4))
c = Path(KOK_DIZIN + "/ba/sparse/0"); c.mkdir(parents=True, exist_ok=True)
rec.write(c)
yorunge.rapor(KOK_DIZIN + "/ba")
