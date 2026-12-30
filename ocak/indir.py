"""Örnek ocak dosyalarını indirir ve SHA-256 ile doğrular: python ocak/indir.py

Kaynak: github.com/brentbuffham/Kirra-2D (MIT, (c) 2023 Brent Buffham), sabit sürümden.
"""
import hashlib, urllib.request
from pathlib import Path

KOK = "https://raw.githubusercontent.com/brentbuffham/Kirra-2D/b1bfa6d8726c6d6d357ea2f9bf31f32618b972d2/"
HEDEF = Path(__file__).parents[1] / "data/ocak/kaynak"
DOSYA = {
    "playpit2023.dxf": "5ecd35516dc124e23ea083e75cabedc28c9aca2b7fa6d818e27576dc129e4076",
    "testpit.dxf": "c338365246f54e7b8393e9993ead31013ab4d39ad5cb852eb723d539a0e61246",
    "PlaypitSurf.obj": "3862e3b31238cd49bae9a6f3d96e7f9b25a90091cbb24e256bc5956ea574b92b",
}

if __name__ == "__main__":
    HEDEF.mkdir(parents=True, exist_ok=True)
    for ad, ozet in DOSYA.items():
        y = HEDEF / ad
        if not y.exists():
            veri = urllib.request.urlopen(KOK + "csv-samples/" + ad, timeout=60).read()
            assert hashlib.sha256(veri).hexdigest() == ozet, f"{ad}: özet tutmuyor"
            y.write_bytes(veri)
        assert hashlib.sha256(y.read_bytes()).hexdigest() == ozet, f"{ad}: diskteki dosya farklı"
        print("tamam", ad)
