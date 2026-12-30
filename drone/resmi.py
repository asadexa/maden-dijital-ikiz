"""İsviçre harita kurumunun yükseklik ve hava fotoğrafı karolarını yerel koordinatta okur."""
import os
os.environ.setdefault("OPENCV_LOG_LEVEL", "ERROR")
import cv2, numpy as np
cv2.utils.logging.setLogLevel(cv2.utils.logging.LOG_LEVEL_ERROR)
from ortak import KOK, KOKEN

# Karolar 2530 ve 2531 doğu, 1167 kuzey (LV95 = LV03 + 2 000 000 / 1 000 000)
SOL, UST = 530000 - KOKEN[0], 168000 - KOKEN[1]


def yukseklik(yil):
    """0,5 m aralıklı arazi modeli; [satır, sütun], sol üst köşe (SOL, UST)."""
    return np.hstack([cv2.imread(str(KOK / f"yukseklik/swissalti3d_{yil}_{t}-1167.tif"), cv2.IMREAD_UNCHANGED)
                      for t in (2530, 2531)])


def hava(yil):
    """10 cm/piksel hava fotoğrafı."""
    return np.hstack([cv2.imread(str(KOK / f"hava/swissimage-dop10_{yil}_{t}-1167.tif")) for t in (2530, 2531)])


def piksel(xy, gsd):
    """Yerel metre -> görüntü pikseli (sütun, satır)."""
    xy = np.asarray(xy, float)
    return np.stack([(xy[..., 0] - SOL) / gsd, (UST - xy[..., 1]) / gsd], -1)


def ornekle(dem, xy):
    """Yüzeyin verilen noktalardaki kotu (çift doğrusal); dışarısı nan."""
    p = piksel(xy, .5) - .5
    c, r = np.floor(p[..., 0]).astype(int), np.floor(p[..., 1]).astype(int)
    a, b = p[..., 0] - c, p[..., 1] - r
    ic = (c >= 0) & (r >= 0) & (c < dem.shape[1] - 1) & (r < dem.shape[0] - 1)
    c, r = np.where(ic, c, 0), np.where(ic, r, 0)
    z = (dem[r, c] * (1 - a) + dem[r, c + 1] * a) * (1 - b) + (dem[r + 1, c] * (1 - a) + dem[r + 1, c + 1] * a) * b
    return np.where(ic, z, np.nan)
