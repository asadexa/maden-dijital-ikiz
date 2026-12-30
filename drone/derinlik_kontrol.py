"""Biten derinlik haritalarını resmî araziyle karşılaştırır; uzun hesap sürerken kaliteyi görmek için."""
import sys
import numpy as np, pycolmap
import resmi
from ortak import *

if __name__ == "__main__":
    rec = pycolmap.Reconstruction(str(KOK / "yogun/sparse"))
    ad = {i.name: i for i in rec.images.values()}
    dem = resmi.yukseklik(2019)
    f = sorted((KOK / "yogun/stereo/depth_maps").glob("*.photometric.bin"), key=lambda p: p.stat().st_mtime)[:-1]
    print(len(f), "harita hazır")
    for y in f[::max(1, len(f) // 8)]:
        b = y.read_bytes().split(b"&", 3)
        w, h = int(b[0]), int(b[1])
        d = np.frombuffer(b[3], "<f4").reshape(h, w)[::4, ::4]
        im = ad[y.name[:-len(".photometric.bin")]]
        fx, fy, cx, cy = im.camera.params
        v, u = np.mgrid[0:h:4, 0:w:4]
        ok = d > 0
        p = np.stack([(u + .5 - cx) / fx * d, (v + .5 - cy) / fy * d, d], -1)[ok]
        T = im.cam_from_world()
        X = (p - T.translation) @ T.rotation.matrix()
        e = X[:, 2] - resmi.ornekle(dem, X[:, :2])
        e = e[np.isfinite(e)]
        print(im.name, "dolu %.0f%%, resmî yüzeye fark ortanca %+.2f m, orta yarısı %+.2f..%+.2f" % (100 * ok.mean(), np.median(e), *np.percentile(e, [25, 75])))
