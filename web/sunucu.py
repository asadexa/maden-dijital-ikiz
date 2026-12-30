"""Deneme sayfası: python web/sunucu.py  ->  http://127.0.0.1:8080

Yalnız bu bilgisayardan erişilir. Yüklenen çizim bilgisayardan çıkmaz; sonuçlar data/denemeler altında durur.
"""
import re, sys, threading, time, uuid, webbrowser
from pathlib import Path
from flask import Flask, jsonify, request, send_file, send_from_directory

KOK = Path(__file__).parents[1]
sys.path[:0] = [str(KOK / "ocak"), str(KOK / "yeralti")]
import cizim, galeri, ikiz  # noqa: E402

SONUC = KOK / "data/denemeler"
SONUC.mkdir(parents=True, exist_ok=True)
ORNEK = {"ocak": KOK / "data/ocak/kaynak/playpit2023.dxf", "ocak2": KOK / "data/ocak/kaynak/testpit.dxf", "yeralti": KOK / "yeralti/ornek_yeralti.dxf"}
app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 40 * 2 ** 20
sira = threading.Lock()                  # hesap belleği çok kullanır; aynı anda tek çizim


@app.before_request
def yalniz_yerel():
    # başka bir sitenin bu sunucuya istek göndermesini engeller
    if request.host.split(":")[0] not in ("127.0.0.1", "localhost"):
        return "Yalnız yerel kullanım", 403
    k = request.headers.get("Origin")
    if request.method == "POST" and k and k != f"http://{request.host}":
        return "Yalnız yerel kullanım", 403


@app.get("/")
def ana():
    return send_file(KOK / "web/index.html")


@app.get("/maden")
def maden():
    y = KOK / "ocak/ikiz.html"
    return send_file(y) if y.exists() else ("Örnek maden henüz üretilmedi. docs/acik-ocak-pilotu.md içindeki komutları çalıştırın.", 404)


@app.get("/resim/<ad>")
def resim(ad):
    return send_from_directory(KOK / "docs", ad) if re.fullmatch(r"[\w-]+\.(jpg|png)", ad) else ("", 404)


@app.get("/kaynak/<ad>")
def kaynak(ad):
    return send_from_directory(KOK / "docs/kaynak", ad) if re.fullmatch(r"[\w-]+\.(jpg|png)", ad) else ("", 404)


@app.get("/yazi/<ad>")
def yazi(ad):
    return send_from_directory(KOK / "film/lib", ad) if ad in ("archivo.woff2", "archivo-ext.woff2") else ("", 404)


@app.get("/ornek/<ad>.dxf")
def ornek(ad):
    y = ORNEK.get(ad)
    return send_file(y, as_attachment=True, download_name=y.name) if y and y.exists() else ("", 404)


@app.get("/sonuc/<ad>")
def sonuc(ad):
    return send_from_directory(SONUC, f"{ad}.html") if re.fullmatch(r"[0-9a-f]{12}", ad) else ("", 404)


def sayi(n):
    return f"{n:,.0f}".replace(",", ".")


def uret(yol, tur, ad):
    uyari = []
    if tur == "yeralti":
        v, yer = ikiz.yeralti_eki(None, yol)
        v |= {"ad": ad, "dosya": ad}
        v["yeralti"]["dosya"] = ad
        uyari, y = v["yeralti"]["uyari"], v["yeralti"]
        oz = f"{sayi(y['ozet']['boy'])} m galeri ve kuyu, {len(y['cikis'])} çıkış"
    else:
        c, atlanan = cizim.oku(yol)
        o = cizim.kur(c)
        if atlanan:
            o.uyari.append("Okunmayan öğeler: " + ", ".join(f"{n} {t}" for t, n in atlanan.items()))
        v, yer = ikiz.veri(o, ad, ad), ""
        uyari = o.uyari
        oz = f"{o.ust_kot - o.alt_kot:.0f} m derin ocak, {sayi(v['hacim'][-1])} m³ kazı"
    for eski in sorted(SONUC.glob("*.html"), key=lambda y: y.stat().st_mtime)[:-20]:      # son 20 sonuç yeter
        eski.unlink()
    no = uuid.uuid4().hex[:12]
    (SONUC / f"{no}.html").write_text(ikiz.sayfa(v, yer=yer), "utf-8")
    return {"adres": f"/sonuc/{no}", "ozet": oz, "uyari": uyari}


@app.post("/dene")
def dene():
    tur, f, hazir = request.form.get("tur"), request.files.get("dosya"), request.form.get("ornek")
    if tur not in ("ocak", "yeralti"):
        return jsonify(hata="Çizim türünü seçin."), 400
    gecici = None
    try:
        if hazir in ORNEK:
            yol, ad = ORNEK[hazir], ORNEK[hazir].name
        elif f and f.filename.lower().endswith(".dxf"):
            ad = Path(f.filename.replace("\\", "/")).name[:80]
            gecici = SONUC / f"{uuid.uuid4().hex}.dxf"
            f.save(gecici)
            yol = gecici
        else:
            return jsonify(hata="Yalnız .dxf dosyası açılabiliyor. DWG çizimi CAD programından DXF olarak kaydedin."), 400
        t = time.time()
        with sira:
            s = uret(yol, tur, ad)
        return jsonify(s | {"sure": round(time.time() - t, 1)})
    except (cizim.CizimHatasi, galeri.CizimHatasi) as h:
        return jsonify(hata=str(h)), 422
    except Exception as h:                                        # bozuk DXF: ezdxf çok çeşitli hata verir
        app.logger.exception("çizim işlenemedi")
        return jsonify(hata=f"Çizim işlenemedi ({type(h).__name__}). Dosya bozuk veya beklenmeyen biçimde olabilir."), 422
    finally:
        if gecici:
            gecici.unlink(missing_ok=True)


if __name__ == "__main__":
    if "--ac" in sys.argv:
        threading.Timer(1.2, lambda: webbrowser.open("http://127.0.0.1:8080")).start()
    print("Maden sayfası: http://127.0.0.1:8080  (kapatmak için bu pencereyi kapatın)")
    app.run("127.0.0.1", 8080, threaded=True)
