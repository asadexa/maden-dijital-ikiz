"""ROS 2 bag içinden (sqlite) iki balıkgözü kameranın karelerini seçip diske yazar.

Yeni kare, son kareden beri 1/fps saniye geçince veya kamera --donus derece dönünce alınır (jiroskop).
Adaylar arasından en keskini seçilir; iki kameradan aynı anın kareleri alınır.
"""
import argparse, shutil, sqlite3, struct
from pathlib import Path
import cv2, numpy as np
from yollar import KOK as KOK_DIZIN, VERI


def coz(blob):
    """sensor_msgs/CompressedImage (CDR, little endian) -> (zaman, jpeg baytları)."""
    sn, ns, n = struct.unpack_from("<iII", blob, 4)
    p = 12 + n                                  # frame_id
    p += -p % 4
    n, = struct.unpack_from("<I", blob, 4 + p); p += 4 + n   # format
    p += -p % 4
    n, = struct.unpack_from("<I", blob, 4 + p); p += 4
    return sn + ns * 1e-9, blob[4 + p:4 + p + n]


def jiroskop(db, konu):
    """(zaman, saniyelik dönme hızı) -- sensor_msgs/Imu, 200 Hz'e seyreltilmiş."""
    t, w = [], []
    for i, (d,) in enumerate(db.execute("select data from messages where topic_id=? order by timestamp", (konu["/imu/data_raw"],))):
        if i % 5:
            continue
        sn, ns, n = struct.unpack_from("<iII", d, 4)
        p = 12 + n
        p += -p % 8                                  # float64 hizası
        w.append(np.linalg.norm(struct.unpack_from("<3d", d, 4 + p + 13 * 8)))   # yönelim(4) + kovaryans(9)
        t.append(sn + ns * 1e-9)
    return np.array(t), np.array(w)


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--bag", default=VERI + "/rosbag.db3")
    a.add_argument("--cikti", default=KOK_DIZIN + "/images")
    a.add_argument("--fps", type=float, default=3)
    a.add_argument("--donus", type=float, default=7)
    a = a.parse_args()
    db = sqlite3.connect(f"file:{a.bag}?mode=ro", uri=True)
    konu = dict(db.execute("select name,id from topics"))
    ids = [[r[0] for r in db.execute("select id from messages where topic_id=? order by timestamp",
            (konu[f"/cam{k}/image_raw/compressed"],))] for k in (0, 1)]
    oku = lambda k, j: coz(db.execute("select data from messages where id=?", (ids[k][j],)).fetchone()[0])
    n = min(map(len, ids))
    t0, t1 = oku(0, 0)[0], oku(0, n - 1)[0]
    T = np.linspace(t0, t1, n)                       # 30 fps sabit; kesin zaman seçilen kareden okunur
    ti, w = jiroskop(db, konu)
    aci = np.degrees(np.interp(T, ti, np.r_[0, np.cumsum(np.diff(ti) * (w[1:] + w[:-1]) / 2)]))
    print(f"dönüş hızı: medyan {np.median(np.degrees(w)):.0f}, en büyük {np.degrees(w).max():.0f} derece/s")
    sec, son = [2], 2
    for j in range(3, n - 2):
        if T[j] - T[son] >= 1 / a.fps - 1e-3 or (aci[j] - aci[son] >= a.donus and j - son >= 2):
            sec.append(j); son = j
    if Path(a.cikti).exists():
        shutil.rmtree(a.cikti)
    for k in (0, 1):
        (Path(a.cikti) / f"cam{k}").mkdir(parents=True)
    zamanlar, once = [], -1
    for s, j in enumerate(sec):
        bosluk = min(j - sec[s - 1] if s else 9, sec[s + 1] - j if s + 1 < len(sec) else 9)
        r = 2 if bosluk >= 6 else (1 if bosluk >= 3 else 0)
        aday = []
        for q in range(max(j - r, once + 1), j + r + 1, 2 if r == 2 else 1):
            t, d = oku(0, q)
            g = cv2.imdecode(np.frombuffer(d, np.uint8), cv2.IMREAD_REDUCED_GRAYSCALE_4)
            aday.append((cv2.Laplacian(g, cv2.CV_64F).var(), q, t, d))
        _, q, t, d0 = max(aday)
        once = q
        tb, d1 = oku(1, q)
        if abs(tb - t) > 0.005:
            raise SystemExit(f"kameralar eşzamanlı değil: {t} {tb}")
        for k, d in enumerate((d0, d1)):
            (Path(a.cikti) / f"cam{k}" / f"{len(zamanlar):05d}.jpg").write_bytes(d)
        zamanlar.append(t)
    np.savetxt(Path(a.cikti).parent / "zaman.txt", zamanlar, fmt="%.6f")
    print(len(zamanlar), "kare çifti;", sum(np.diff(zamanlar) < .28), "tanesi dönüş nedeniyle sık")


if __name__ == "__main__":
    main()
