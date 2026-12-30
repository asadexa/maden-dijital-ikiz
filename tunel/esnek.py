"""Tünel modelini taramaya bütün hâlde, hafif esneyerek oturtur ve kameranın gerçek yolunu kestirir (yalnız ÖLÇÜM için).

Yol boyunca DUGUM metrede bir düğüm vardır; komşu düğümler az farklı hareket edebilir (uzunlukta ~%3, dönmede ~1,5 derece).
Kısa parçaları tek tek oturtmak düz tünelde ileri-geri kayıyordu; süreklilik ve yan girişler bunu engeller.
"""
import json, sys
import numpy as np, scipy.sparse as sp
from scipy.sparse.linalg import spsolve
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation
import hizala, olcek, plan_uret, yol
from yogun_stereo import UZAK

DUGUM, SIG_BOY, SIG_ACI = 4.0, .03, np.radians(1.5)


def noktalar(y, adim=2):
    """Kare kare derinlik noktaları (model metresi) ve ait oldukları kare. Derinlikler bir kez hesaplanıp saklanır."""
    from pathlib import Path
    sak = Path("data/tunel/derinlik_noktalari.npz")
    if not sak.exists():
        S = olcek.Stereo(); Ti = np.linalg.inv(S.T)
        v, u = np.mgrid[0:480:6, 0:640:6]; P, K = [], []
        for i in range(0, len(y["ad"]), adim):
            dt, Z = S.derinlik(y["t"][i])
            if abs(dt) > .04:
                continue
            z = Z[::6, ::6]
            ok = (z > .5) & (z < UZAK)
            P.append(np.stack([(u[ok] - S.cx) / S.f * z[ok], (v[ok] - S.cy) / S.f * z[ok], z[ok]], 1) @ Ti[:3, :3].T + Ti[:3, 3])
            K.append(np.full(ok.sum(), i))
        np.savez(sak, P=np.concatenate(P).astype(np.float32), K=np.concatenate(K))
    q = np.load(sak); P, K = q["P"], q["K"]
    return np.einsum("nij,ni->nj", y["R"][K], P) + y["C"][K], K


class Esnek:
    def __init__(self, C, M):
        self.s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]
        n = int(np.ceil(self.s[-1] / DUGUM)) + 1
        self.d = np.linspace(0, self.s[-1], n)
        self.mer = np.stack([np.interp(self.d, self.s, (C @ M[:3, :3].T + M[:3, 3])[:, k]) for k in range(3)], 1)
        self.R, self.t = np.tile(np.eye(3), (n, 1, 1)), np.zeros((n, 3))
        self.M = M

    def agirlik(self, kare):
        q = self.s[kare] / (self.d[1] - self.d[0])
        a = np.clip(q.astype(int), 0, len(self.d) - 2)
        return a, q - a

    def uygula(self, X, kare):
        Y = X @ self.M[:3, :3].T + self.M[:3, 3]
        a, w = self.agirlik(kare)
        T = lambda k: np.einsum("nij,nj->ni", self.R[k], Y - self.mer[k]) + self.mer[k] + self.t[k]
        return T(a) * (1 - w)[:, None] + T(a + 1) * w[:, None]

    def adim(self, X, kare, agac, hedef, normal, esik):
        Y = self.uygula(X, kare)
        d, j = agac.query(Y, distance_upper_bound=esik, workers=6)
        ok = np.isfinite(d)
        Y, j, (a, w) = Y[ok], j[ok], [q[ok] for q in self.agirlik(kare)]
        nn = normal[j]
        r = ((hedef[j] - Y) * nn).sum(1)
        g = np.sqrt(np.clip(1 - (r / esik) ** 2, 0, 1)) / .03 / np.sqrt(len(r) / 3000)   # en çok ~3000 bağımsız ölçüm say
        S, B, D, bas = [], [], [], 0
        ek = lambda i, c, v: (S.append(i), B.append(c), D.append(v))
        sat = np.arange(len(r))
        for k, wk in ((a, 1 - w), (a + 1, w)):
            J = np.c_[nn, np.cross(Y - self.mer[k] - self.t[k], nn)] * (wk * g)[:, None]
            for c in range(6):
                ek(sat, k * 6 + c, J[:, c])
        b = [r * g]; bas = len(r)
        L = self.d[1] - self.d[0]
        for i in range(len(self.d) - 1):                                              # komşu düğüm sürekliliği
            o = (self.mer[i] + self.mer[i + 1]) / 2
            f = lambda k: self.R[k] @ (o - self.mer[k]) + self.t[k] + self.mer[k]
            e = f(i) - f(i + 1)
            q = Rotation.from_matrix(self.R[i] @ self.R[i + 1].T).as_rotvec()
            for c in range(3):
                for k, isr in ((i, 1), (i + 1, -1)):
                    v = f(k) - self.mer[k] - self.t[k]
                    K = np.array([[0, v[2], -v[1]], [-v[2], 0, v[0]], [v[1], -v[0], 0]])
                    ek([bas + c], [k * 6 + c], [isr / (SIG_BOY * L)])
                    ek([bas + c] * 3, [k * 6 + 3, k * 6 + 4, k * 6 + 5], isr * K[c] / (SIG_BOY * L))
                    ek([bas + 3 + c], [k * 6 + 3 + c], [isr / SIG_ACI])
            b.append(np.r_[-e / (SIG_BOY * L), -q / SIG_ACI]); bas += 6
        A = sp.csr_matrix((np.concatenate([np.asarray(v, float) for v in D]), (np.concatenate(S), np.concatenate(B))), (bas, len(self.d) * 6))
        x = spsolve((A.T @ A + 1e-6 * sp.eye(A.shape[1])).tocsc(), A.T @ np.concatenate(b)).reshape(-1, 6)
        for k in range(len(self.d)):
            self.R[k] = Rotation.from_rotvec(x[k, 3:]).as_matrix() @ self.R[k]; self.t[k] += x[k, :3]
        return ok.mean(), np.median(d[ok]), np.abs(x[:, :3]).max()


def oturt(P, K, C, M, T, yaz=True, siralama=((1.5, 12), (.8, 12), (.4, 12), (.2, 12))):
    b = hizala.bulut(T, .05); hedef, normal = np.asarray(b.points), np.asarray(b.normals); agac = cKDTree(hedef)
    E = Esnek(C, M)
    for esik, tur in siralama:
        for _ in range(tur):
            u, m, h = E.adim(P, K, agac, hedef, normal, esik)
            if h < .002:
                break
        if yaz:
            print(f"eşik {esik}: eşleşen %{100*u:.0f}, medyan {100*m:.1f} cm", flush=True)
    d, _ = agac.query(E.uygula(P, K), workers=6)
    return E, d


if __name__ == "__main__":
    T = plan_uret.yukle(); T = T[T[:, 1] > 3]
    y = yol.yukle(); M = np.load("data/tunel/hiza_ust.npy")
    P, K = noktalar(y); r = np.random.default_rng(0).random(len(P)) < 80000 / len(P); P, K = P[r], K[r]
    E, d = oturt(P, K, y["C"], M, T)
    i = np.arange(len(y["C"])); G = E.uygula(y["C"], i)
    np.savez("data/tunel/gercek.npz", G=G, C=y["C"], s=E.s, d=d.astype(np.float32), K=K)
    for a in range(0, int(E.s[-1]), 5):
        q = (E.s[K] >= a) & (E.s[K] < a + 5); k = np.abs(E.s - a).argmin()
        B = M[:3, :3] @ y["C"][k] + M[:3, 3]
        print(f"{a:3} m: 20 cm içinde %{100*(d[q]<.2).mean():3.0f}, medyan {100*np.median(d[q]):5.1f} cm, düzeltme {(G[k]-B).round(2)}")
