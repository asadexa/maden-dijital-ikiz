"""Saha görünümünün dokularını Poly Haven'dan (CC0) indirir: python ocak/dokular.py"""
import json, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HEDEF = Path(__file__).parents[1] / "data/ocak/doku"
DOKU = ["rock_face_03", "quarry_wall_02", "marble_cliff_05", "cliff_side", "dry_ground_rocks", "rocks_ground_02",
        "rocks_ground_08", "dirt_aerial_02", "gravelly_sand", "aerial_ground_rock"]
MAKINE = ["rusty_metal_04", "concrete_wall_006", "metal_plate_02"]          # makine yüzeyi: pas, kir akması, çizik
GOK = "qwantani_afternoon_puresky"


def al(url, veri=False):
    r = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "research-script"}), timeout=60).read()
    return json.loads(r) if veri else r


def indir(is_):
    ad, url = is_
    y = HEDEF / ad
    if not y.exists():
        y.write_bytes(al(url))
    return f"{ad} {y.stat().st_size // 1024} KB"


if __name__ == "__main__":
    HEDEF.mkdir(parents=True, exist_ok=True)
    isler = []
    for d in DOKU:
        f = al(f"https://api.polyhaven.com/files/{d}", True)
        isler += [(f"{d}_{k}.jpg", f[t]["2k"]["jpg"]["url"]) for k, t in (("renk", "Diffuse"), ("normal", "nor_gl"))]
    for d in MAKINE:
        isler.append((f"{d}_renk.jpg", al(f"https://api.polyhaven.com/files/{d}", True)["Diffuse"]["1k"]["jpg"]["url"]))
    f = al(f"https://api.polyhaven.com/files/{GOK}", True)
    isler += [("gok.hdr", f["hdri"]["2k"]["hdr"]["url"]), ("gok.jpg", f["tonemapped"]["url"])]
    with ThreadPoolExecutor(8) as p:
        print(*p.map(indir, isler), sep="\n")
