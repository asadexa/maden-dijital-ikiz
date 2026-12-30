"""Kamerayı taşıyan kişiyi ve ekipmanı otomatik bulur.

Kişi kamerayla birlikte hareket ettiği için görüntüde hep aynı yerdedir: sahne değişirken o bölgenin
kenar yapısı değişmez. Her pikselde, yönlü gradyanın zaman ortalamasının büyüklüğü, gradyan büyüklüğünün
ortalamasına bölünür. Sahnede oran 0'a, kamerayla birlikte hareket eden cisimde 1'e yaklaşır.
"""
import sys
from pathlib import Path
import cv2, numpy as np

CEKIRDEK, ESIK = 0.58, 0.42       # çekirdek: kesin sabit; eşik: çekirdeğe bağlı büyüme sınırı


def oran(dosyalar, adet=120):
    sec = [dosyalar[i] for i in np.unique(np.linspace(0, len(dosyalar) - 1, adet).astype(int))]
    top = 0
    for d in sec:
        g = cv2.imread(str(d), cv2.IMREAD_REDUCED_GRAYSCALE_4).astype(np.float32)
        g = cv2.GaussianBlur(np.log1p(g), (0, 0), 1.5)
        x, y = cv2.Sobel(g, cv2.CV_32F, 1, 0), cv2.Sobel(g, cv2.CV_32F, 0, 1)
        m = np.hypot(x, y)
        w = 1 / np.maximum(m, .05)                       # güçlü tek bir kenar ortalamayı ele geçirmesin
        top = top + np.stack([x * w, y * w, m * w])
    k = lambda a: cv2.GaussianBlur(a, (0, 0), 3)
    return np.sqrt(k(top[0] ** 2 + top[1] ** 2)) / np.maximum(k(top[2]), 1e-3)


def maske(dosyalar, daire):
    """255 = kullanılacak piksel. daire: geçerli görüş dairesi (tam çözünürlük)."""
    r = oran(dosyalar)
    ic = cv2.resize(daire, r.shape[::-1], interpolation=cv2.INTER_NEAREST) > 0
    ic = cv2.erode(ic.astype(np.uint8), np.ones((9, 9))) > 0      # daire kenarı da sabittir, sayma
    s = ((r > ESIK) & ic).astype(np.uint8)
    s = cv2.morphologyEx(s, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (21, 21)))
    kenar = ic & (cv2.erode(ic.astype(np.uint8), np.ones((15, 15))) == 0)
    n, lab, ist, _ = cv2.connectedComponentsWithStats(s)
    kisi = np.zeros_like(s)
    for i in range(1, n):
        p = lab == i
        # kişi/ekipman kareye her zaman kenardan girer ve kesin sabit bir çekirdeği vardır
        if ist[i, cv2.CC_STAT_AREA] > .003 * ic.sum() and (p & (r > CEKIRDEK)).sum() > 60 and (p & kenar).any():
            c, _ = cv2.findContours(p.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            cv2.drawContours(kisi, [cv2.convexHull(np.vstack(c))], -1, 1, -1)
    kisi = cv2.dilate(kisi, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (33, 33)))   # baş oynar: ~64 piksel pay
    return np.where(cv2.resize(kisi, daire.shape[::-1], interpolation=cv2.INTER_NEAREST) > 0, 0, daire).astype(np.uint8)


if __name__ == "__main__":      # gözle denetim: python operator_maske.py cikti.jpg kayit1 [kayit2 ...]
    sys.path.insert(0, str(Path(__file__).parent))
    sat = []
    for kok in sys.argv[2:]:
        for k in ("cam0", "cam1"):
            d = sorted(Path(kok, "images", k).glob("*.jpg"))
            daire = np.zeros((1440, 1472), np.uint8); cv2.circle(daire, (731, 720), 665, 255, -1)
            m, r = maske(d, daire), oran(d)
            i = cv2.imread(str(d[len(d) // 3])); i[m == 0] = i[m == 0] // 3 + np.array([0, 0, 120], np.uint8)
            h = cv2.applyColorMap((np.clip(r, 0, 1) * 255).astype(np.uint8), cv2.COLORMAP_TURBO)
            sat.append(np.vstack([cv2.resize(i, (368, 360)), h]))
            print(kok, k, f"maskelenen %{100*(1-(m>0).sum()/(daire>0).sum()):.0f}")
    cv2.imwrite(sys.argv[1], np.hstack(sat))
