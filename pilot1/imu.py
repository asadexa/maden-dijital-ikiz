"""Jiroskop verisini kayıttan çıkarır ve kayan perde (rolling shutter) düzeltmesini hesaplar.

Kamera görüntüyü üstten alta 31 ms'de okur; dönerken her satır farklı yöne bakar. Her satırın yönü,
jiroskopla karenin orta satırının anına taşınır.
"""
import sqlite3, struct
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation
from yollar import VERI

OKUMA = 0.03105122184753418          # s, Hilti rs_config.yaml (top_to_bottom)
KAYMA = -0.0065688                   # s, kalibrasyondaki timeshift_cam_imu


def cikar(bag, hedef):
    db = sqlite3.connect(f"file:{bag}?mode=ro", uri=True)
    konu = dict(db.execute("select name,id from topics"))["/imu/data_raw"]
    s = []
    for (d,) in db.execute("select data from messages where topic_id=? order by timestamp", (konu,)):
        sn, ns, n = struct.unpack_from("<iII", d, 4)
        p = 12 + n
        p += -p % 8
        s.append((sn + ns * 1e-9, *struct.unpack_from("<3d", d, 4 + p + 13 * 8)))
    np.save(hedef, np.array(s))


def yukle():
    """[t, wx, wy, wz] (rad/s). İlk kullanımda kayıttan çıkarılıp saklanır."""
    y = Path(VERI, "imu.npy")
    if not y.exists():
        cikar(Path(VERI, "rosbag.db3"), y)
    return np.load(y)


class Duzeltici:
    """t anında çekilen karede, v satırındaki ışını orta satırın anındaki kamera yönüne taşır."""

    def __init__(self, isaret=1.0):
        g = yukle()
        self.t, self.isaret = g[:, 0], isaret
        dt = np.diff(g[:, 0])[:, None]
        self.teta = np.r_[np.zeros((1, 3)), np.cumsum(dt * (g[1:, 1:] + g[:-1, 1:]) / 2, 0)]

    def donus(self, t, satir, H, R_kam_imu):
        """satir: (N,) -> (N,3) dönme vektörü (kamera ekseninde, küçük açı; 31 ms içinde eksen sabit sayılır)."""
        orta = t + KAYMA
        a = np.stack([np.interp(orta + (satir / H - .5) * OKUMA, self.t, self.teta[:, k]) -
                      np.interp(orta, self.t, self.teta[:, k]) for k in range(3)], -1)
        return self.isaret * a @ R_kam_imu.T

    def isin(self, d, t, satir, H, R_kam_imu):
        return Rotation.from_rotvec(self.donus(t, satir, H, R_kam_imu)).apply(d)


if __name__ == "__main__":
    print(yukle().shape)
