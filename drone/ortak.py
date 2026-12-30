"""Mormont ocağı: yollar, koordinat kökeni ve Pix4D proje dosyasının okunması.

Yerel koordinat: x = doğu - 530900, y = kuzey - 167500, z = kot (CH1903 / LV03, metre).
"""
import os, re, struct
from pathlib import Path
import numpy as np

KOK = Path(os.environ.get("DRONE_KOK", "data/mormont"))
FOTO, SFM = KOK / "drone/images", KOK / "sfm"
COLMAP = str(Path("data/araclar/colmap404/bin/colmap.exe").resolve())
KOKEN = np.array([530900.0, 167500.0, 0.0])
F0, EN, BOY = 4430.0, 5472, 3648


def proje():
    """{foto: kamera konumu}, {nokta id: konum}, [(foto, nokta id, x, y)]"""
    t = (KOK / "drone/proje.p4d").read_text(encoding="utf8")
    oz = lambda s, *k: [float(re.search(rf'\b{n}="([^"]+)"', s)[1]) for n in k]
    nokta = {re.search(r'\bid="(\d+)"', g)[1]: np.array(oz(g, "x", "y", "z")) - KOKEN
             for g in re.findall(r"<GCP [^>]+>", t)}
    kam, isaret = {}, []
    for b in re.findall(r"(?s)<image path=.*?</image>", t):
        ad = re.search(r'path="[^"]*/([^"/]+)"', b)[1]
        kam[ad] = np.array(oz(re.search(r"<xyz [^>]+>", b)[0], "x", "y", "z")) - KOKEN
        for m in re.findall(r"<imageGCP [^>]+>", b):
            isaret.append((ad, re.search(r'\bid="(\d+)"', m)[1], *oz(m, "x", "y")))
    return kam, nokta, isaret
