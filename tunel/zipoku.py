"""Yarım inmiş zip dosyasındaki tam dosyaları çıkarır (merkezi dizin gerekmez)."""
import struct, sys, zlib
from pathlib import Path


def cikar(zipyolu, hedef, sec=lambda i: True):
    hedef = Path(hedef); hedef.mkdir(parents=True, exist_ok=True)
    n = bozuk = 0
    with open(zipyolu, "rb") as f:
        while True:
            h = f.read(30)
            if len(h) < 30 or h[:4] != b"PK\x03\x04":
                break
            _, bayrak, yontem, _, _, crc, sik, acik, na, ne = struct.unpack("<HHHHHIIIHH", h[4:])
            ad, ek = f.read(na).decode("utf8", "replace"), f.read(ne)
            if bayrak & 8:
                raise SystemExit("veri tanımlayıcılı zip desteklenmiyor")
            if 0xFFFFFFFF in (sik, acik):                      # zip64
                p = 0
                while p + 4 <= len(ek):
                    k, b = struct.unpack_from("<HH", ek, p)
                    if k == 1:
                        v = struct.unpack_from(f"<{b//8}Q", ek, p + 4)
                        acik, sik = v[0], v[1]
                    p += 4 + b
            d = f.read(sik)
            if len(d) < sik:
                break
            if ad.endswith("/"):
                continue
            if sec(n):
                v = d if yontem == 0 else zlib.decompress(d, -15)
                if zlib.crc32(v) != crc:
                    bozuk += 1
                else:
                    (hedef / Path(ad).name).write_bytes(v)
            n += 1
    return n, bozuk


if __name__ == "__main__":
    print(cikar(sys.argv[1], sys.argv[2]))
