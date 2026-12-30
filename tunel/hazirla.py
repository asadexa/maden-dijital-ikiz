"""MIN3D tünel kareleri: seçim, karanlık iyileştirme, düzenek (iki kamera arası sabit mesafe) ve eşleşme listesi."""
import json, shutil, sys, zipfile
from pathlib import Path
import cv2, numpy as np, yaml
from scipy.spatial.transform import Rotation

sys.path.insert(0, str(Path(__file__).parent))
VERI, KOK = Path("data/min3d/und_2"), Path("data/tunel")
GRUP = 3                              # 15 fps'den her 3 karenin en keskini


def iyi(g):
    """Yerel kontrast; geometriyi değiştirmez, yalnız öznitelik bulmayı kolaylaştırır."""
    g = cv2.cvtColor(g, cv2.COLOR_BGR2GRAY) if g.ndim == 3 else g
    g = cv2.fastNlMeansDenoising(g, None, 5, 5, 11) if g.mean() < 60 else g
    return cv2.createCLAHE(4, (8, 8)).apply(g)


def main():
    shutil.rmtree(KOK / "images", ignore_errors=True)
    for k in ("rgb", "renk", "sol", "sag"):
        (KOK / "images" / k if k != "renk" else KOK / "renk").mkdir(parents=True, exist_ok=True)
    t = []                                                    # (zaman, ad)
    f = sorted((VERI / "rgb").glob("*.png"), key=lambda p: float(p.stem))
    for i in range(0, len(f) - GRUP + 1, GRUP):
        ims = [(cv2.imread(str(p)), p) for p in f[i:i + GRUP]]
        g, p = max(ims, key=lambda q: cv2.Laplacian(cv2.GaussianBlur(q[0], (3, 3), 0), cv2.CV_64F).var())
        ad = f"{len(t):05d}.png"
        cv2.imwrite(str(KOK / "images/rgb" / ad), iyi(g)); cv2.imwrite(str(KOK / "renk" / ad), g)
        t.append((float(p.stem), f"rgb/{ad}"))
    z = {k: zipfile.ZipFile(VERI / f"und_2_stereo_{y}.zip") for k, y in (("sol", "left"), ("sag", "right"))}
    ad = {k: sorted((float(Path(n).stem), n) for n in q.namelist() if n.endswith(".png")) for k, q in z.items()}
    s, n = np.array([a for a, _ in ad["sag"]]), 0
    for a, y in ad["sol"]:
        j = np.abs(s - a).argmin()
        if abs(s[j] - a) > .003:
            continue
        for k, m in (("sol", y), ("sag", ad["sag"][j][1])):
            g = cv2.imdecode(np.frombuffer(z[k].read(m), np.uint8), 0)
            cv2.imwrite(str(KOK / "images" / k / f"{n:05d}.png"), iyi(g))
        t.append((a, f"sol/{n:05d}.png")); n += 1
    print(len(t) - n, "renkli kare,", n, "eşzamanlı ikili;", len(ad["sol"]), len(ad["sag"]))
    t.sort()
    json.dump(t, open(KOK / "zaman.json", "w"))
    c = yaml.safe_load(open("data/min3d/und_2/calibration.yaml"))
    par = lambda k: c[k]["intrinsics"] + c[k]["distortion_coeffs"]
    T = np.array(c["stereo_left"]["T_cn_cnm1"], float)        # sag -> sol
    Ti = np.linalg.inv(T)                                     # sol (referans) -> sag
    q = Rotation.from_matrix(np.linalg.svd(Ti[:3, :3])[0] @ np.linalg.svd(Ti[:3, :3])[2]).as_quat()[[3, 0, 1, 2]]
    json.dump([{"cameras": [{"image_prefix": "sol/", "ref_sensor": True},
                            {"image_prefix": "sag/", "cam_from_rig_rotation": q.tolist(), "cam_from_rig_translation": Ti[:3, 3].tolist()}]},
               {"cameras": [{"image_prefix": "rgb/", "ref_sensor": True}]}], open(KOK / "rig.json", "w"))
    json.dump({"rgb": par("rgb_usb"), "sol": par("stereo_left"), "sag": par("stereo_right")}, open(KOK / "kamera.json", "w"))
    print("iki kamera arası", round(float(np.linalg.norm(Ti[:3, 3])) * 100, 2), "cm")
    R = [(a, m) for a, m in t if m.startswith("rgb")]; S = [(a, m) for a, m in t if m.startswith("sol")]
    cift = {(R[i][1], R[i + d][1]) for i in range(len(R)) for d in (*range(1, 13), 16, 24, 32, 48) if i + d < len(R)}
    rt = np.array([a for a, _ in R])
    for i, (a, m) in enumerate(S):
        g = m.replace("sol", "sag")
        cift.add((m, g))
        for d in range(1, 5):
            if i + d < len(S):
                b = S[i + d][1]
                cift |= {(m, b), (g, b.replace("sol", "sag")), (m, b.replace("sol", "sag"))}
        for j in np.argsort(np.abs(rt - a))[:14]:
            cift |= {(m, R[j][1]), (g, R[j][1])}
    (KOK / "ciftler.txt").write_text("\n".join(f"{a} {b}" for a, b in sorted(cift)))
    print(len(cift), "çift")


if __name__ == "__main__":
    main()
