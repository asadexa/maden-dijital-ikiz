"""Modeli doğru galeriye yerleştirir. İki galeri paralel ve düz olduğundan üst galeri (y > 3 m) elle seçildi; doğruluğu
modelde ve taramada aynı yerde görünen altı yan girişle gözle denetlendi."""
import numpy as np
import plan_uret, yerlestir, yol

T = plan_uret.yukle(); T = T[T[:, 1] > 3]
y = yol.yukle()
M, s = yerlestir.yerlestir(yol.noktalar(y)[::2], T, yerlestir.yukari(y))
np.save("data/tunel/hiza_ust.npy", M)
