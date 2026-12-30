"""Drone modelini, planı ve değişimi tek dosyalık 3B sayfaya yazar: drone/ikiz.html"""
import base64, json, warnings
from pathlib import Path
import cv2, numpy as np
import resmi
from ortak import KOK
from karsilastir import maske, PAY
from orto import PEN

G = 1.0
b64 = lambda b: base64.b64encode(b).decode()


def tr(x, b=1):
    return f"{x:,.{b}f}".replace(",", " ").replace(".", ",")


if __name__ == "__main__":
    s = json.loads((KOK / "plan/sinir.json").read_text())
    son = json.loads((KOK / "sonuc.json").read_text(encoding="utf8"))
    n = np.load(KOK / "sonuc.npz")
    z = n["z"]
    d19, d21 = resmi.yukseklik(2019), resmi.yukseklik(2021)
    x0, x1, y0, y1 = PEN
    c0, r0 = resmi.piksel((x0, y1), .5).round().astype(int)
    w, h = int((x1 - x0) / G), int((y1 - y0) / G)
    kes = lambda a: a[r0:r0 + 2 * h, c0:c0 + 2 * w]
    kucult = lambda a: np.nanmedian(np.stack([kes(a)[i::2, j::2] for i in (0, 1) for j in (0, 1)]), 0)
    warnings.simplefilter("ignore", RuntimeWarning)       # verisiz hücreler
    with np.errstate(all="ignore"):
        zz, fark = kucult(z), kucult(z) - kucult(d21)
    kazi, sanayi = maske(s["kazi"], z.shape), maske(s["sanayi"], z.shape)
    uzak = cv2.distanceTransform((~(kazi | sanayi)).astype(np.uint8), cv2.DIST_L2, 5) * .5
    p = np.zeros(z.shape, np.uint8)
    p[~(kazi | sanayi)] = 1
    p[(uzak > 0) & (uzak <= 10)] = 2
    p[n["dis"] & (uzak <= 10 + PAY)] = 4; p[n["dis"] & (uzak > 10 + PAY)] = 3; p[n["alt"]] = 5
    pk = np.max(np.stack([kes(p)[i::2, j::2] for i in (0, 1) for j in (0, 1)]), 0)
    taban = 430.0
    zi = np.where(np.isfinite(zz), np.clip((zz - taban) * 100, 1, 65535), 0).astype("<u2")
    f = np.where(np.isfinite(fark) & kes(kazi & (abs(d19 - d21) > .3))[::2, ::2], fark, 0)
    fi = np.clip(np.round(f * 4), -127, 127).astype(np.int8)
    foto = cv2.imread(str(KOK / "orto.jpg"))
    foto = cv2.resize(foto, (4096, round(4096 * h / w)), interpolation=cv2.INTER_AREA)
    veri = dict(w=w, h=h, g=G, x0=x0, y1=y1, taban=taban, z=b64(zi.tobytes()), fark=b64(fi.tobytes()), plan=b64(pk.tobytes()),
                foto="data:image/jpeg;base64," + b64(cv2.imencode(".jpg", foto, [cv2.IMWRITE_JPEG_QUALITY, 82])[1].tobytes()),
                kazi=s["kazi"], hedef=[90, 20, 500])
    d = son["Drone 21.02.2019"]; m = son["ölçüm"]
    pano = f"""<h1>Mormont kireçtaşı ocağı</h1><p class="s">Eclépens, İsviçre. 347 drone fotoğrafı, 21 Şubat 2019. Plan: PAC 308, 1:5000, 2000.</p>
<h2>Model ne kadar doğru?</h2><dl><dt>Fotoğraf hizalaması, 9 ölçülmüş noktada yatay hata</dt><dd>{tr(m['yatay'] * 100, 0)} cm</dd><dt>Fotoğraf hizalaması, düşey hata</dt><dd>{tr(m['dusey'] * 100, 0)} cm</dd><dt>3B yüzeyin düşey hatası (resmî zemine bağlandıktan sonra; öncesi {tr(m['yuzey_ham'] * 100, 0)} cm)</dt><dd>{tr(m['yuzey'] * 100, 0)} cm</dd></dl>
<h2>Plana göre</h2><dl><dt>En düşük taban (izin: 455 m)</dt><dd>{tr(d['en düşük kot m'])} m</dd><dt>Sınırı aşan ocak yüzü, 10 m şerit içinde</dt><dd>{tr(d['sınır dışı kazı yüzü m2 (şerit içinde)'], 0)} m²</dd><dt>Şeridi de aşan ocak yüzü</dt><dd>{tr(d['sınır dışı kazı yüzü m2 (şeridin de dışında)'], 0)} m²</dd></dl>
<h2>Kazı</h2><dl><dt>2019 uçuşundan 2021 ölçümüne kazılan</dt><dd>{tr(m['kazilan'] / 1e6, 2)} milyon m³</dd></dl>
<p class="s" style="margin-top:18px">Şeridi aşan yerlerin yaklaşık yarısı yanlış uyarıdır: kuzeydoğudaki ağaçlı yamaç ve yol yarması. </p>
<p class="s">Sınırın dışında görünen yüz izinsiz kazı anlamına gelmez: eski kazı, yol yarması veya sonradan verilmiş izin olabilir. Plan 2000 tarihlidir ve taranmış paftadan yaklaşık 2 m belirsizlikle okundu.</p>
<p class="s">Döndürmek için sürükleyin, kaydırmak için Shift ile sürükleyin, yakınlaşmak için tekerleği kullanın. Yüzeye tıklayınca kot görünür.</p>"""
    t = Path("drone/sablon.html").read_text(encoding="utf8")
    three = Path("film/lib/three.min.js").read_text(encoding="utf8")
    for k, v in (("%PANO%", pano), ("%VERI%", json.dumps(veri)), ("%THREE%", three)):
        t = t.replace(k, v)
    Path("drone/ikiz.html").write_text(t, encoding="utf8")
    print("drone/ikiz.html %.1f MB" % (len(t) / 1e6))
