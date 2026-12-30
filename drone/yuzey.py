"""Yoğun noktaları, resmî arazi modeliyle aynı 0,5 m ızgaraya döker: yüzey (z), renk ve nokta sayısı."""
import cv2, numpy as np
from ortak import KOK
from resmi import SOL, UST

N, M, G = 2000, 4000, .5


def oku(yol):
    with open(yol, "rb") as f:
        n = 0
        for s in f:                                       # COLMAP Windows'ta \r\n yazıyor
            if s.strip() == b"end_header":
                break
            if s.startswith(b"element vertex"):
                n = int(s.split()[2])
        t = np.dtype([("p", "<f4", 3), ("n", "<f4", 3), ("c", "u1", 3)])
        return np.frombuffer(f.read(n * t.itemsize), t)


if __name__ == "__main__":
    p = oku(KOK / "yogun/nokta.ply")
    x, y, z = p["p"].T
    s, r = ((x - SOL) / G).astype(int), ((UST - y) / G).astype(int)
    ic = (s >= 0) & (s < M) & (r >= 0) & (r < N) & (z > 400) & (z < 700)
    h, z, c = r[ic] * M + s[ic], z[ic], p["c"][ic]
    o = np.lexsort((z, h)); h, z, c = h[o], z[o], c[o]
    u, bas, say = np.unique(h, return_index=True, return_counts=True)
    dsm = np.full(N * M, np.nan, np.float32); renk = np.zeros((N * M, 3), np.uint8); adet = np.zeros(N * M, np.int32)
    k = bas + say // 2                                    # hücre ortancası
    dsm[u], renk[u], adet[u] = z[k], c[k], say
    np.savez_compressed(KOK / "yuzey.npz", dsm=dsm.reshape(N, M), renk=renk.reshape(N, M, 3), adet=adet.reshape(N, M))
    print(f"{len(p)/1e6:.1f} milyon nokta, dolu hücre {len(u)*G*G/1e4:.1f} ha, hücre başına ortanca {int(np.median(say))} nokta")
