"""MIN3D dosyalarını indirir. Sunucu kaldığı yerden devamı desteklemez ve sık koparır:
her denemenin en uzunu saklanır; yarım kalan zip/las sıralı olduğu için inen kısmı yine okunabilir."""
import os, sys, time, urllib.request
from pathlib import Path

KOK, HEDEF = "https://data.e-science.pl/83117/", Path("data/min3d")
IS = {"und_2_rgb.zip": "und_2/und_2_rgb.zip", "underground_gt": "underground_gt.las",
      "und_2_ir_left_rs.zip": "und_2/ir_left_rs.zip", "und_2_ir_right_rs.zip": "und_2/ir_right_rs.zip"}

for ad in sys.argv[1:] or IS:
    son = HEDEF / IS[ad]
    en, yeni = son.stat().st_size if son.exists() else 0, son.with_suffix(".yeni")
    for deneme in range(12):
        n, t = 0, time.time()
        try:
            with urllib.request.urlopen(KOK + ad, timeout=90) as r, open(yeni, "wb") as f:
                boy = int(r.headers["Content-Length"])
                while b := r.read(1 << 20):
                    f.write(b); n += len(b)
        except OSError as h:
            print(ad, "koptu:", str(h)[:80], flush=True)
        if n > en:
            os.replace(yeni, son); en = n
        print(f"{ad} deneme {deneme+1}: {n/1e6:.0f} / {boy/1e6:.0f} MB, {n/1e6/(time.time()-t):.2f} MB/s, en iyi {en/1e6:.0f} MB", flush=True)
        if en >= boy:
            print("TAMAM", ad, flush=True); break
        time.sleep(20)
    yeni.unlink(missing_ok=True)
