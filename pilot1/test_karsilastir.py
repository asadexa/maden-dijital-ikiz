"""Sonucu bilinen yapay noktalarla karşılaştırma kodunun sınaması: python pilot1/test_karsilastir.py"""
import numpy as np
import karsilastir as K

KOLON = np.array([[0, 0], [.4, 0], [.4, .5], [0, .5], [0, 0]], float) + 10


def yuzey(kolon, kayma, n, gurultu, rng, yuzler=(0, 1)):
    """Kolonun yalnız kameraya bakan yüzlerinden gürültülü noktalar."""
    p = np.vstack([np.linspace(kolon[i], kolon[i + 1], 200) for i in yuzler])
    return p[rng.integers(len(p), size=n)] + kayma + rng.normal(0, gurultu, (n, 2))


def test_kolon_kaymasi():
    rng = np.random.default_rng(0)
    for kayma in ([0, 0], [.1, 0], [0, -.2], [.35, .35], [-.5, 0]):
        cevre = rng.uniform(8, 12, (60, 2))
        d, n, _ = K.kolon_ara(np.vstack([yuzey(KOLON, kayma, 150, .015, rng), cevre]), KOLON, 20)
        assert np.linalg.norm(d - kayma) < .05, (kayma, d)


def test_kolon_yok():
    rng = np.random.default_rng(1)
    assert K.kolon_ara(rng.uniform(8, 12, (60, 2)), KOLON, 20) is None
    assert K.kolon_ara(np.empty((0, 2)), KOLON, 20) is None


def test_duvar():
    rng = np.random.default_rng(2)
    a, b = np.array([0., 0]), np.array([3., 4])
    v = np.array([-.8, .6])
    for k in (0, .1, -.5):
        p = a + rng.uniform(0, 1, (200, 1)) * (b - a) + v * k + rng.normal(0, .015, (200, 2))
        assert abs(K.duvar_ara(p, a, b, 20)[0] - k) < .04
    assert K.duvar_ara(np.empty((0, 2)), a, b, 20) is None


if __name__ == "__main__":
    for ad, f in list(globals().items()):
        if ad.startswith("test_"):
            f(); print("geçti", ad)
