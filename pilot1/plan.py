"""DXF planını okur ve Hilti 'map' koordinatına taşır."""
import ezdxf, numpy as np
from ezdxf import path

KATMAN = {"020 Stützen": "kolon", "010 Aussenwände": "duvar", "015 Innenwände": "duvar"}
IZDUSUM = 18   # 0,18 mm kalem: izdüşüm (ör. 150 m'lik üst kat sınırı), duvar değil. 0,35 = taşıyıcı duvar, 0,13 = görünen kaplama yüzü


def oku(dosya="data/hilti/floor_UG1.dxf"):
    """{'kolon': [Nx2 kapalı çokgen], 'duvar': [Mx2x2 çizgi parçası]} (metre, DXF koordinatı)."""
    doc = ezdxf.readfile(dosya)
    if doc.units != ezdxf.units.M:
        raise ValueError("DXF birimi metre değil")
    kolon, duvar = [], []
    for e in doc.modelspace():
        tur = KATMAN.get(e.dxf.layer)
        if not tur or e.dxftype() not in ("LINE", "LWPOLYLINE", "ARC"):
            continue
        p = np.array([(v.x, v.y) for v in path.make_path(e).flattening(0.01)])
        if tur == "kolon" and e.dxftype() == "LWPOLYLINE":
            kolon.append(p)
        elif tur == "duvar" and e.dxf.lineweight != IZDUSUM:
            duvar += [np.stack([p[i], p[i + 1]]) for i in range(len(p) - 1)
                      if np.linalg.norm(p[i + 1] - p[i]) > 0.05]
    return {"kolon": kolon, "duvar": np.array(duvar)}


# DXF -> map ötelemesi. 26 kolonun resmî PNG planındaki yerinden bulundu (kolonlar arası dağılım ~1 cm).
# Videodan hiçbir bilgi kullanılmadı; bu yüzden video-plan farkı hizalamada kaybolmaz.
OTELEME = np.array([77.01, 28.407])


def map_koordinatinda(dosya="data/hilti/floor_UG1.dxf"):
    p = oku(dosya)
    return {"kolon": [k + OTELEME for k in p["kolon"]], "duvar": p["duvar"] + OTELEME}
