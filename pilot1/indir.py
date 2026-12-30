"""Hilti kaydını paralel parçalarla indirir ve SHA-256 ile doğrular: python pilot1/indir.py floor_UG1 2025-06-18 run_1"""
import hashlib, os, sys, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

KOK = "https://huggingface.co/datasets/Hilti-Research/hilti-trimble-slam-challenge-2026/resolve/main/"
PARCA = 32 << 20


class Dur(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a):
        return None


def main():
    kat, gun, kosu = sys.argv[1:4]
    hedef = Path(f"data/hilti/{kat}_{gun}_{kosu}")
    hedef.mkdir(parents=True, exist_ok=True)
    urllib.request.urlretrieve(f"{KOK}groundtruth/{kat}_{gun}_{kosu}.txt", hedef / "gt.txt")
    url = f"{KOK}data/{kat}/{gun}/{kosu}/rosbag/rosbag.db3"
    try:
        b = urllib.request.build_opener(Dur).open(urllib.request.Request(url, method="HEAD")).headers
    except urllib.error.HTTPError as e:
        b = e.headers
    boy, ozet = int(b["x-linked-size"]), b["x-linked-etag"].strip('"')
    print(f"{boy/1e9:.2f} GB", flush=True)
    yol = hedef / "rosbag.db3"
    with open(yol, "wb") as f:
        f.truncate(boy)

    def al(i):
        son = min(i + PARCA, boy) - 1
        for deneme in range(6):
            try:
                d = urllib.request.urlopen(urllib.request.Request(url, headers={"Range": f"bytes={i}-{son}"}), timeout=60).read()
                if len(d) != son - i + 1:
                    raise OSError("eksik parça")
                with open(yol, "r+b") as f:
                    f.seek(i); f.write(d)
                return
            except OSError:
                if deneme == 5:
                    raise
                time.sleep(2 ** deneme)

    t = time.time()
    with ThreadPoolExecutor(8) as h:
        list(h.map(al, range(0, boy, PARCA)))
    print(f"indirildi {time.time()-t:.0f}s", flush=True)
    with open(yol, "rb") as f:
        g = hashlib.file_digest(f, "sha256").hexdigest()
    if g != ozet:
        os.remove(yol); raise SystemExit("SHA-256 tutmadı, dosya silindi")
    print("SHA-256 doğru")


if __name__ == "__main__":
    main()
