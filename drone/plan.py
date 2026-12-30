"""Taranmış PAC 308 paftasını koordinata oturtur, kazı bölgesini (A ve B) çokgene çevirir.

Çıktı: plan/sinir.json (yerel koordinat) ve plan/kontrol.jpg (sınırın pafta üstünde çizimi).
"""
import json
import cv2, numpy as np
from ortak import KOK, KOKEN

X0, X1, Y0, Y1 = 5800, 9200, 4000, 6300        # ocağın paftadaki penceresi


# B bölgesinin kazı sınırı (kalın siyah çizgi). Aynı renkteki tarla alanına bitişik olduğu için
# renkten ayrılamıyor; 50 piksellik ızgara üstünde büyütülmüş görüntüden elle okundu (yaklaşık ±3 piksel).
B_KUZEY = [(6426, 4865), (6415, 4840), (6420, 4810), (6437, 4790), (6502, 4747), (6565, 4697), (6650, 4597),
           (6705, 4540), (6725, 4505), (6740, 4462), (6775, 4422), (6810, 4400), (6850, 4396), (6900, 4407),
           (6935, 4437), (6952, 4460), (6985, 4512), (7035, 4585), (7075, 4655), (7110, 4700), (7150, 4745),
           (7194, 4786), (7250, 4828), (7300, 4860), (7400, 4918), (7444, 4939), (7505, 4955), (7561, 4968), (7772, 4968)]
B_DOGU = [(7700, 5055), (7650, 5110), (7560, 5135), (7450, 5130), (7410, 5140), (7390, 5180), (7383, 5300), (7375, 5440)]
B_GUNEY = [(7350, 5479), (7247, 5424), (7102, 5348), (6950, 5269), (6860, 5221), (6750, 5152), (6605, 5041), (6502, 4948)]


def oturt(g):
    """Paftanın içinden geçen koordinat çizgilerinden piksel -> metre dönüşümü (2x3) ve artıklar."""
    P = []
    for e, x0 in ((531000, 7447), (532000, 9828)):
        for y in range(2500, 6500, 200):
            p = g[y:y + 200, x0 - 9:x0 + 10]
            k = int(np.median(p, 0).argmin())
            if (p[:, k] < 200).mean() > .9:
                P.append((1, x0 - 9 + k, y + 100, e))
    for n, y0 in ((168000, 3942), (167000, 6302)):
        for x in range(6200, 11000, 200):
            p = g[y0 - 9:y0 + 10, x:x + 200]
            k = int(np.median(p, 1).argmin())
            if (p[k] < 200).mean() > .9:
                P.append((0, x + 100, y0 - 9 + k, n))
    P = np.array(P, float)
    M, art = [], []
    for tur in (1, 0):
        s = P[P[:, 0] == tur]
        A = np.c_[s[:, 1:3], np.ones(len(s))]
        c = np.linalg.lstsq(A, s[:, 3], rcond=None)[0]
        M.append(c); art += list(A @ c - s[:, 3])
    return np.array(M), np.array(art)


def bolge(c, tohumlar, sicak):
    """Tarama çizgileri birleştirilmiş, verilen noktaları içeren tek parça bölge."""
    m = cv2.morphologyEx(sicak.astype(np.uint8), cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (19, 19)))
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (25, 25)))
    _, e = cv2.connectedComponents(m)
    s = np.isin(e, [e[y - Y0, x - X0] for x, y in tohumlar if e[y - Y0, x - X0]]).astype(np.uint8)
    s = cv2.morphologyEx(np.pad(s, 60), cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (31, 31)))[60:-60, 60:-60]
    k, _ = cv2.findContours(s, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    k = max(k, key=cv2.contourArea)
    return cv2.approxPolyDP(k, 2.5, True)[:, 0] + [X0, Y0]


if __name__ == "__main__":
    im = cv2.imread(str(KOK / "plan/plan.png"))
    M, art = oturt(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY))
    print("artık RMS %.2f m, en çok %.2f m, %d ölçüm" % (np.sqrt((art**2).mean()), abs(art).max(), len(art)))
    c = im[Y0:Y1, X0:X1].astype(int)
    B, G, R = c[..., 0], c[..., 1], c[..., 2]
    B_ = np.array(B_KUZEY + B_DOGU + B_GUNEY)
    a = bolge(c, [(7900, 5500), (7700, 5300), (8200, 5700), (8200, 5050)], (R > B + 45) & (R > G + 12) & (G > B + 15))
    m = np.zeros(c.shape[:2], np.uint8)
    cv2.fillPoly(m, [a - [X0, Y0]], 1)
    x = np.arange(X0, X1)
    ust = np.interp(x, *np.array(B_KUZEY[-9:]).T)
    m[(np.arange(Y0, Y1)[:, None] < ust[None]) & (x < 7772)[None]] = 0
    m[:, x < 7350] = 0
    cv2.fillPoly(m, [B_ - [X0, Y0]], 0)
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((15, 15), np.uint8))
    tek = lambda m: max(cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0], key=cv2.contourArea)
    A_ = cv2.approxPolyDP(tek(m), 2, True)[:, 0] + [X0, Y0]
    cv2.fillPoly(m, [B_ - [X0, Y0]], 1)
    m = cv2.morphologyEx(np.pad(m, 20), cv2.MORPH_CLOSE, np.ones((15, 15), np.uint8))[20:-20, 20:-20]
    hepsi = {"A": A_, "B": B_, "kazi": cv2.approxPolyDP(tek(m), 2, True)[:, 0] + [X0, Y0],
             "sanayi": bolge(c, [(8400, 5350)], (R > G + 25) & (B > G + 5))}
    cik = {"kaynak": "PAC 308 du Mormont, 1:5000, 16.06.2000", "taban_kotu": 455.0, "guvenlik_seridi": 10.0}
    kon = im[Y0:Y1, X0:X1].copy()
    for (ad, p), r in zip(hepsi.items(), ((255, 0, 0), (0, 0, 255), (255, 0, 255), (0, 0, 0))):
        d = np.c_[p, np.ones(len(p))] @ M.T - KOKEN[:2]
        cik[ad] = np.round(d, 2).tolist()
        print(ad, len(p), "köşe, %.2f ha" % (cv2.contourArea(d.astype(np.float32)) / 1e4))
        cv2.polylines(kon, [(p - [X0, Y0]).astype(np.int32)], True, r, 5)
    (KOK / "plan/sinir.json").write_text(json.dumps(cik))
    cv2.imwrite(str(KOK / "plan/kontrol.jpg"), cv2.resize(kon, None, fx=.45, fy=.45, interpolation=cv2.INTER_AREA))
