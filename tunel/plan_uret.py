"""Lazer taramadan 2B galeri planı üretir: tabandan 1,0-1,3 m yukarıdaki duvar çizgisi, DXF olarak."""
import numpy as np, cv2, ezdxf
from scipy import ndimage as ni

H = 0.05                                        # ızgara (m)
KESIT = (1.0, 1.3)                              # tabandan yükseklik (m)


def yukle(z=(-3, 9)):
    x = np.load("data/min3d/tarama_3cm.npy")[:, :3]
    return x[(x[:, 2] > z[0]) & (x[:, 2] < z[1])]


def taban(x, o, boy):
    """Her hücre için yerel taban kotu: 0,5 m'lik karelerin alt %2'si, 2,5 m medyanla yumuşatılmış."""
    k = 10
    ij = ((x[:, :2] - o) / (H * k)).astype(int)
    b = (np.array(boy) // k) + 1
    n = ij[:, 0] * b[1] + ij[:, 1]
    s = np.lexsort((x[:, 2], n))
    u, bas, say = np.unique(n[s], return_index=True, return_counts=True)
    z = np.full(b[0] * b[1], np.nan)
    ok = say > 20
    z[u[ok]] = x[s, 2][(bas + (say * .02).astype(int))[ok]]
    z = z.reshape(b)
    d, i = ni.distance_transform_edt(np.isnan(z), return_indices=True)
    z = ni.median_filter(z[tuple(i)], 5)
    return cv2.resize(z.astype(np.float32), boy[::-1], interpolation=cv2.INTER_LINEAR)


def uret(x):
    o = x[:, :2].min(0) - 1
    boy = tuple((np.ceil((x[:, :2].max(0) + 1 - o) / H)).astype(int))
    zt = taban(x, o, boy)
    ij = ((x[:, :2] - o) / H).astype(int)
    h = x[:, 2] - zt[ij[:, 0], ij[:, 1]]
    F, S = np.zeros(boy, np.uint8), np.zeros(boy, np.uint8)
    m = np.abs(h) < .2; F[ij[m, 0], ij[m, 1]] = 1
    m = (h > KESIT[0]) & (h < KESIT[1]); S[ij[m, 0], ij[m, 1]] = 1
    kur = lambda r: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * int(r / H) + 1,) * 2)
    F = cv2.morphologyEx(F, cv2.MORPH_CLOSE, kur(.35))
    S = cv2.morphologyEx(S, cv2.MORPH_CLOSE, kur(.10))
    ic = ((cv2.dilate(F, kur(.3)) > 0) & (S == 0)).astype(np.uint8)
    ic = cv2.morphologyEx(ic, cv2.MORPH_OPEN, kur(.3))          # dar sızıntıları kes
    lab, n = ni.label(ic)
    a = np.bincount(lab.ravel()); a[0] = 0
    ic = np.isin(lab, np.nonzero(a * H * H > 15)[0]).astype(np.uint8)
    c, hi = cv2.findContours(ic, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
    P = []
    for q, w in zip(c, hi[0]):
        if cv2.contourArea(q) * H * H < .15:
            continue
        q = cv2.approxPolyDP(q, .03 / H, True)[:, 0, ::-1]      # (satır, sütun) = (x, y)
        P.append(((q + .5) * H + o, "SUTUN_ENGEL" if w[3] >= 0 and cv2.contourArea(q.astype(np.int32)) * H * H < 6 else "GALERI_DUVAR"))
    return P, ic, o


def yuzeye_otur(P, W, tur=3):
    """Maskeden gelen çizgi duvarın ~8 cm içinde kalıyordu: her noktayı, dikmesi boyunca duvar noktalarının ortancasına taşır."""
    from scipy.spatial import cKDTree
    ag, son = cKDTree(W), []
    for p, k in P:
        q = np.vstack([p, p[:1]]); u = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]
        q = np.stack([np.interp(np.arange(0, u[-1], .10), u, q[:, c]) for c in (0, 1)], 1)
        for _ in range(tur):
            t = np.roll(q, -2, 0) - np.roll(q, 2, 0); t /= np.maximum(np.linalg.norm(t, axis=1), 1e-9)[:, None]
            v = np.c_[-t[:, 1], t[:, 0]]; o = np.full(len(q), np.nan)
            for i, j in enumerate(ag.query_ball_point(q, .35)):
                d = W[j] - q[i]
                if len(d):
                    r = (d @ v[i])[np.abs(d @ t[i]) < .08]
                    if len(r) >= 5:
                        o[i] = np.median(r)
            ok = ~np.isnan(o)
            if ok.sum() < 5:
                break
            o = np.interp(np.arange(len(q)), np.nonzero(ok)[0], o[ok]) * (ni.distance_transform_edt(~ok) < 5)
            q = q + v * ni.gaussian_filter1d(ni.median_filter(o, 5, mode="wrap"), 1, mode="wrap")[:, None]
        son.append((cv2.approxPolyDP(q.astype(np.float32), .02, True)[:, 0].astype(float), k))
    return son


def main():
    x = yukle()
    P, _, _ = uret(x)
    o = x[:, :2].min(0) - 1; boy = tuple(np.ceil((x[:, :2].max(0) + 1 - o) / H).astype(int))
    zt = taban(x, o, boy); ij = ((x[:, :2] - o) / H).astype(int); h = x[:, 2] - zt[ij[:, 0], ij[:, 1]]
    P = yuzeye_otur(P, x[(h > KESIT[0]) & (h < KESIT[1]), :2])
    d = ezdxf.new("R2010"); d.units = ezdxf.units.M
    d.layers.add("GALERI_DUVAR", color=7); d.layers.add("SUTUN_ENGEL", color=1)
    for p, k in P:
        d.modelspace().add_lwpolyline(p.tolist(), close=True, dxfattribs={"layer": k})
    d.saveas("data/tunel/galeri_plani.dxf")
    print({k: sum(q == k for _, q in P) for k in ("GALERI_DUVAR", "SUTUN_ENGEL")},
          "duvar uzunluğu %.0f m" % sum(np.linalg.norm(np.diff(np.vstack([p, p[:1]]), axis=0), axis=1).sum() for p, k in P if k == "GALERI_DUVAR"))
    return P


if __name__ == "__main__":
    import sys, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    f, a = plt.subplots(figsize=(17, 16))
    for p, k in main():
        q = np.vstack([p, p[:1]]); a.plot(q[:, 0], q[:, 1], c="k" if k == "GALERI_DUVAR" else "r", lw=1)
    a.set_aspect("equal"); a.grid(alpha=.3); f.tight_layout(); f.savefig(sys.argv[1], dpi=60)
