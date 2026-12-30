"""Kızılötesi stereo derinlik haritalarını düzeltilmiş kamera yolunda birleştirir -> yoğun tünel bulutu (m)."""
import sys
import numpy as np
import olcek, yol

V, UZAK, EN_AZ = 0.04, 4.0, 3                  # voksel, en uzak derinlik, aynı vokseli gören en az kare


def main(adim=2, duzelt=True, cikti="data/tunel/yogun.npy"):
    y, S = yol.yukle(duzelt=duzelt), olcek.Stereo()
    Ti = np.linalg.inv(S.T)
    v, u = np.mgrid[0:480:2, 0:640:2]
    isin = np.stack([(u - S.cx) / S.f, (v - S.cy) / S.f, np.ones(u.shape)], -1)
    par, n = [], 0
    for i in range(0, len(y["ad"]), adim):
        dt, Z = S.derinlik(y["t"][i])
        if abs(dt) > .04:
            continue
        z = Z[::2, ::2]
        # derinlik sıçramalarındaki uçuşan pikselleri at
        gx, gy = np.abs(np.gradient(z, axis=1)), np.abs(np.gradient(z, axis=0))
        ok = (z > .5) & (z < UZAK) & (gx < .06 * z) & (gy < .06 * z)
        X = isin[ok] * z[ok][:, None]
        X = X @ Ti[:3, :3].T + Ti[:3, 3]                         # renkli kamera ekseni
        W = X @ y["R"][i] + y["C"][i]                            # dünya
        par.append(np.unique(np.floor(W / V).astype(np.int32), axis=0)); n += 1
    q, say = np.unique(np.concatenate(par), axis=0, return_counts=True)
    ok = say >= EN_AZ
    np.save(cikti, np.c_[(q[ok] + .5) * V, say[ok]].astype(np.float32))
    print(n, "derinlik haritası,", ok.sum(), "yoğun nokta")


if __name__ == "__main__":
    main()
