"""Kamera yolunu referans yörüngeyle hizalar ve hatasını ölçer."""
import numpy as np, pycolmap
from pathlib import Path
from yollar import KOK as KOK_DIZIN, VERI


def en_buyuk_model(kok=KOK_DIZIN + "/ba"):
    m = [pycolmap.Reconstruction(p) for p in Path(kok, "sparse").iterdir() if (p / "images.bin").exists()]
    return max(m, key=lambda r: r.num_reg_frames())


def merkezler(rec, kok=KOK_DIZIN + "/ba"):
    """cam0 merkezleri, kare sırası ve zamanı."""
    zaman = np.loadtxt(Path(KOK_DIZIN + "/zaman.txt"))
    im = sorted((int(Path(i.name).stem), i.projection_center()) for i in rec.images.values()
                if i.has_pose and i.name.startswith("cam0/"))
    n = np.array([k for k, _ in im])
    return n, zaman[n], np.array([c for _, c in im])


def referans(t, dosya=VERI + "/gt.txt"):
    g = np.loadtxt(dosya)
    ok = (t >= g[0, 0]) & (t <= g[-1, 0])
    return ok, np.stack([np.interp(t, g[:, 0], g[:, i]) for i in (1, 2, 3)], 1)


def kameralar(rec):
    """{'cam0': parametreler, ...}: yeniden oluşturmada iyileştirilmiş kalibrasyon."""
    return {i.name.split("/")[0]: rec.cameras[i.camera_id].params for i in rec.images.values()}


def sim3(x, y):
    """y ~ s R x + t (Umeyama)."""
    mx, my = x.mean(0), y.mean(0)
    U, S, Vt = np.linalg.svd((y - my).T @ (x - mx) / len(x))
    D = np.diag([1, 1, np.sign(np.linalg.det(U @ Vt))])
    R = U @ D @ Vt
    s = np.trace(np.diag(S) @ D) / ((x - mx) ** 2).sum(1).mean()
    return s, R, my - s * R @ mx


def istasyonlar(t, y, adet):
    """Yol boyunca eşit aralıklı 'kontrol istasyonu' kareleri (ölçülmüş nokta benzetimi)."""
    yol = np.r_[0, np.cumsum(np.linalg.norm(np.diff(y, axis=0), axis=1))]
    return np.unique([np.abs(yol - h).argmin() for h in np.linspace(0, yol[-1], adet)])


def kopukluk(rec):
    """En büyük kare adımının medyana oranı. Referans gerektirmez; yürüyüşte 10'u aşması yolun koptuğunu gösterir."""
    n, _, x = merkezler(rec)
    a = np.linalg.norm(np.diff(x, axis=0), axis=1) / np.diff(n)
    return float(a.max() / np.median(a)), int(n[a.argmax()])


ARALIK = 40.0      # m: kontrol istasyonları arası en çok bu kadar; üçüncü kayıt açılmadan sabitlendi


def duzeltme(adet=None, kok=KOK_DIZIN + "/ba"):
    """Kontrol istasyonlarındaki kalan hatayı yola doğrusal dağıtır.

    Dönen f(X, kare): 4 istasyonla yerleştirilmiş 'map' noktalarını, o karenin düzeltilmiş yerine taşır.
    Yalnız istasyon konumları kullanılır; plan kullanılmaz.
    """
    n, t, x = merkezler(en_buyuk_model(kok), kok)
    ok, y = referans(t)
    x, y, t, n = x[ok], y[ok], t[ok], n[ok]
    if adet is None:
        adet = max(4, int(np.ceil(np.linalg.norm(np.diff(y, axis=0), axis=1).sum() / ARALIK)) + 1)
    i4, i = istasyonlar(t, y, 4), istasyonlar(t, y, adet)
    s0, R0, b0 = sim3(x[i4], y[i4])
    s, R, b = sim3(x[i], y[i])
    z = s * x @ R.T + b
    yol = np.r_[0, np.cumsum(np.linalg.norm(np.diff(z, axis=0), axis=1))]
    kor = np.stack([np.interp(yol, yol[i], (y - z)[i, j]) for j in range(3)], 1)
    d = np.setdiff1d(np.arange(len(x)), i)
    h = np.linalg.norm((y - z - kor)[d], axis=1)
    print(f"{adet} istasyon (~{yol[-1]/(adet-1):.0f} m arayla), hata dağıtılmış: diğer karelerde RMSE "
          f"{np.sqrt((h**2).mean())*100:.1f} cm, en büyük {h.max()*100:.1f} cm")
    Path(KOK_DIZIN, "yol_hatasi.txt").write_text(f"{np.sqrt((h**2).mean())*100:.2f}")
    return lambda X, kare: s / s0 * (X - b0) @ R0 @ R.T + b + [np.interp(kare, n, kor[:, j]) for j in range(3)]


def rapor(kok=KOK_DIZIN + "/ba"):
    rec = en_buyuk_model(kok)
    n, t, x = merkezler(rec, kok)
    top = len(np.loadtxt(Path(KOK_DIZIN + "/zaman.txt")))
    ok, y = referans(t)
    x, y, t = x[ok], y[ok], t[ok]
    print(f"hizalanan kare: {len(n)}/{top} (%{100*len(n)/top:.0f})  nokta: {rec.num_points3D()}")
    s, R, b = sim3(x, y)
    h = np.linalg.norm(s * x @ R.T + b - y, axis=1)
    print(f"tüm referansla hizalı: RMSE {np.sqrt((h**2).mean())*100:.1f} cm, en büyük {h.max()*100:.1f} cm, ölçek {s:.4f}")
    son = None
    for k in (4, 6):
        i = istasyonlar(t, y, k)
        s, R, b = sim3(x[i], y[i])
        d = np.setdiff1d(np.arange(len(x)), i)
        h = np.linalg.norm(s * x[d] @ R.T + b - y[d], axis=1)
        print(f"{k} istasyon, diğer {len(d)} karede: RMSE {np.sqrt((h**2).mean())*100:.1f} cm, en büyük {h.max()*100:.1f} cm")
        if son is None:
            son = (s, R, b)
    return rec, son


if __name__ == "__main__":
    rec, _ = rapor()
    oran, kare = kopukluk(rec)
    print(f"süreklilik: en büyük adım medyanın {oran:.1f} katı (kare {kare})")
    if oran > 10:
        raise SystemExit("KAMERA YOLU KOPUK: plan karşılaştırması yapılmamalı")
