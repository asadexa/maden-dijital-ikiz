"""Sunucunun sınaması: python web/test_sunucu.py (önce ocak/indir.py). Sonuçlar geçici klasöre yazılır."""
import io
import tempfile
from pathlib import Path
import sunucu

GECICI = tempfile.TemporaryDirectory()
sunucu.SONUC = Path(GECICI.name)
C = sunucu.app.test_client()
DXF = sunucu.ORNEK["ocak"]
OBJ = DXF.with_name("PlaypitSurf.obj")


def gonder(**k):
    return C.post("/dene", data=k, content_type="multipart/form-data")


def test_sayfalar():
    for y in ("/", "/dil.js", "/kaynaklar", "/maden", "/projeler"):
        assert C.get(y).status_code == 200, y


def test_taramali_proje_listelenir_ve_silinir():
    r = gonder(tur="ocak", ad="<b>Kuzey</b> ocağı", aciklama="<i>Aralık</i> haritası", dosya=(io.BytesIO(DXF.read_bytes()), "proje.dxf"), tarama=(io.BytesIO(OBJ.read_bytes()), "nisan.obj"))
    assert r.status_code == 200, r.json
    p = C.get("/projeler").json[0]
    assert (p["ad"], p["dosya"], p["tarama"], p["uyari"]) == ("<b>Kuzey</b> ocağı", "proje.dxf", "nisan.obj", []) and p["cizim"].startswith("M")
    cizim, tar = p["kaynaklar"]
    assert (cizim["ad"], cizim["boyut"], cizim["aciklama"]) == ("proje.dxf", DXF.stat().st_size, "<i>Aralık</i> haritası")
    assert "Kirra" in cizim["kaynak"] and "Kirra" in tar["kaynak"], "bilinen dosya adı değişse de özetinden tanınmalı"
    assert cizim["bilgi"].startswith("15 çizgi") and "kot 270–320" in cizim["bilgi"] and "%71" in tar["bilgi"]
    assert [q["no"] for q in C.get("/referanslar").json][:2] == ["ornek", p["no"]]
    s = C.get(p["adres"]).get_data(as_text=True)
    assert cizim["sha256"] in s and "<i>Aralık" not in s
    assert "<b>Kuzey" not in s and '"kapsama"' in s
    assert not [y for y in sunucu.SONUC.iterdir() if y.suffix in (".dxf", ".obj")]
    assert C.post("/sil/" + p["no"], headers={"Origin": "http://kotu.example"}).status_code == 403
    assert C.post("/sil/" + p["no"]).status_code == 200 and C.get("/projeler").json == [] and not list(sunucu.SONUC.iterdir())
    assert C.post("/sil/" + p["no"]).status_code == 404


def test_uzaktaki_tarama_uyarir():
    obj = b"v 0 0 1\nv 10 0 1\nv 0 10 1\nf 1 2 3\n"
    r = gonder(tur="ocak", dosya=(io.BytesIO(DXF.read_bytes()), "p.dxf"), tarama=(io.BytesIO(obj), "uzak.obj"))
    assert r.status_code == 200 and any("örtüşmüyor" in u for u in r.json["uyari"]), r.json


def test_yanlis_dosya_reddedilir():
    d = lambda: (io.BytesIO(DXF.read_bytes()), "p.dxf")
    assert gonder(tur="ocak", dosya=(io.BytesIO(b"x"), "p.dwg")).status_code == 400
    assert gonder(tur="ocak", dosya=d(), tarama=(io.BytesIO(b"x"), "t.las")).status_code == 400
    assert gonder(tur="ocak", dosya=d(), tarama=(io.BytesIO(b"bos"), "t.obj")).status_code == 422
    assert gonder(tur="ocak", dosya=(io.BytesIO(b"bozuk"), "p.dxf")).status_code == 422


def test_yeralti_data_klasoru_olmadan_calisir():
    import paket
    kok, paket.KOK = paket.KOK, Path(GECICI.name) / "yok"
    try:
        assert gonder(tur="yeralti", ornek="yeralti").status_code == 200
    finally:
        paket.KOK = kok


def test_kaynak_kaydi_dosyalarla_tutar():
    import hashlib
    for p in sunucu.ikiz.referanslar()["projeler"]:
        for q in p["dosyalar"]:
            assert q["ad"] and q["rol"] and q["alinan"] and q["kaynak"], q
            for y in filter(None, (q.get("gorsel"), q.get("indir"))):
                assert C.get(y).status_code == 200, y
            if q.get("indir"):
                b = C.get(q["indir"]).data
                assert (len(b), hashlib.sha256(b).hexdigest()) == (q["boyut"], q["sha256"]), q["ad"]
        assert "resim" not in p or C.get(p["resim"]).status_code == 200


def test_bilinmeyen_dosya_kullanicinin_sayilir():
    b = DXF.read_bytes().replace(b"\r\n", b"\n") + b"999\nfarkli\n"
    r = gonder(tur="ocak", dosya=(io.BytesIO(b), "benim.dxf"))
    k = next(p for p in C.get("/projeler").json if p["adres"] == r.json["adres"])["kaynaklar"][0]
    assert "kaynak" not in k and "aciklama" not in k


def test_eksik_ornek_aciklanir():
    eski, sunucu.ORNEK["ocak2"] = sunucu.ORNEK["ocak2"], Path("yok.dxf")
    try:
        r = gonder(tur="ocak", ornek="ocak2")
        assert r.status_code == 404 and "baslat.bat" in r.json["hata"]
    finally:
        sunucu.ORNEK["ocak2"] = eski


def test_eski_sonuc_listede_kalir():
    (sunucu.SONUC / "0123456789ab.html").write_text("<title>A &amp; B</title>", "utf-8")
    assert "A & B" in [p["ad"] for p in C.get("/projeler").json]


if __name__ == "__main__":
    for ad, t in list(globals().items()):
        if ad.startswith("test_"):
            t()
            print("geçti", ad)
