"""Kopuk kamera yolunu onarır (referans ve plan kullanmaz).

Kopma: ardışık iki kare grubunun ortak gördüğü 3B nokta EN_AZ'dan azsa parçaların ölçeği birbirine bağlı
değildir. En uzun sağlam parça tutulur, diğer kareler yerlerinden çıkarılıp COLMAP'in artımlı yöntemiyle
bu parçaya tek tek yeniden bağlanır; her kare mevcut 3B noktalara göre yerleştiği için ölçek korunur.
"""
import collections, shutil, sys, time
from pathlib import Path
import numpy as np, pycolmap
import yorunge
from yollar import KOK

PENCERE, EN_AZ = 4, 30


def parcalar(rec):
    gor = collections.defaultdict(set)
    for im in rec.images.values():
        if im.has_pose:
            gor[int(im.name[5:10])] |= {p.point3D_id for p in im.points2D if p.has_point3D()}
    n = sorted(gor)
    kes = [0]
    for i in range(1, len(n)):
        once = set().union(*(gor[k] for k in n[max(0, i - PENCERE):i]))
        sonra = set().union(*(gor[k] for k in n[i:i + PENCERE]))
        if len(once & sonra) < EN_AZ:
            kes.append(i)
    return [n[a:b] for a, b in zip(kes, kes[1:] + [len(n)])]


def main():
    kok = Path(KOK, "gpu")
    rec = yorunge.en_buyuk_model(kok)
    p = parcalar(rec)
    print("sağlam parçalar:", [(a[0], a[-1]) for a in p], flush=True)
    if len(p) == 1 and yorunge.kopukluk(rec)[0] < 10:
        print("yol sağlam, onarım gerekmiyor")
        return
    tut = set(max(p, key=len))
    for f in list(rec.frames.values()):
        no = {int(rec.images[d.id].name[5:10]) for d in f.data_ids}
        if f.has_pose() and not (no & tut):
            rec.deregister_frame(f.frame_id)
    gir, cik = kok / "parca", kok / "bagli"
    for d in (gir, cik):
        shutil.rmtree(d, ignore_errors=True); d.mkdir()
    rec.write(gir)
    print(rec.num_reg_frames(), "kareden başlanıyor", flush=True)
    o = pycolmap.IncrementalPipelineOptions(ba_refine_focal_length=False, ba_refine_extra_params=False,
                                            ba_refine_sensor_from_rig=False, multiple_models=False, random_seed=0,
                                            ba_global_frames_ratio=1.3, ba_global_points_ratio=1.3, extract_colors=False)
    o.mapper.abs_pose_refine_focal_length = o.mapper.abs_pose_refine_extra_params = False
    t = time.time()
    shutil.copy(kok / "db.db", kok / "db_bagla.db")          # COLMAP sürümü farklı: özgün veritabanına dokunma
    m = pycolmap.incremental_mapping(kok / "db_bagla.db", KOK + "/images", cik, o, input_path=gir)
    rec = max(m.values(), key=lambda r: r.num_reg_frames())
    print(f"{rec.num_reg_frames()} kare bağlı, {time.time()-t:.0f}s; parçalar:", [(a[0], a[-1]) for a in parcalar(rec)])
    hedef = kok / "sparse_bagli"
    shutil.rmtree(hedef, ignore_errors=True); (hedef / "0").mkdir(parents=True)
    rec.write(hedef / "0")


if __name__ == "__main__":
    main()
