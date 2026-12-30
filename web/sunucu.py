"""Çalışma alanı: python web/sunucu.py  ->  http://127.0.0.1:8080

Yalnız bu bilgisayardan erişilir. Yüklenen çizim bilgisayardan çıkmaz; sonuçlar data/denemeler altında durur.
"""
import hashlib, html, json, re, sys, threading, time, uuid, webbrowser
from pathlib import Path
from flask import Flask, jsonify, request, send_file, send_from_directory

KOK = Path(__file__).parents[1]
sys.path[:0] = [str(KOK / "ocak"), str(KOK / "yeralti")]
import numpy as np  # noqa: E402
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


@app.get("/kaynaklar")
def kaynaklar():
    return send_file(KOK / "web/kaynaklar.html")


@app.get("/maden")
def maden():
    y = KOK / "ocak/ikiz.html"
    return send_file(y) if y.exists() else ("Örnek maden henüz üretilmedi. docs/acik-ocak-pilotu.md içindeki komutları çalıştırın.", 404)


@app.get("/dil.js")
def dil():
    return send_file(KOK / "web/dil.js")


@app.get("/resim/<path:ad>")
def resim(ad):
    return send_from_directory(KOK / "docs", ad) if re.fullmatch(r"(mormont/)?[\w-]+\.(jpg|png)", ad) else ("", 404)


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


def proje(y):
    """Sonuç sayfasının liste bilgisi; bilgi dosyası olmayan eski sonuçlarda sayfa başlığı kullanılır."""
    b = {"ad": "", "tur": "", "dosya": "", "ozet": "", "uyari": [], "cizim": "", "kaynaklar": []}
    try:
        b |= json.loads(y.with_suffix(".json").read_text("utf-8"))
    except (OSError, ValueError):
        with y.open(encoding="utf-8") as f:
            m = re.search(r"<title>(.*?)</title>", f.read(2000))
        b["ad"] = html.unescape(m[1]) if m else y.stem
    return b | {"no": y.stem, "adres": f"/sonuc/{y.stem}", "tarih": y.stat().st_mtime}


@app.get("/projeler")
def projeler():
    l = [proje(y) for y in SONUC.glob("*.html") if re.fullmatch(r"[0-9a-f]{12}", y.stem)]
    return jsonify(sorted(l, key=lambda b: -b["tarih"]))


@app.get("/referanslar")
def referanslar():
    """Hazır projelerin ve yüklenen projelerin kaynak dosyaları."""
    yuklenen = [{"no": p["no"], "ad": p["ad"], "adres": p["adres"], "cizim": p["cizim"], "tarih": p["tarih"], "dosyalar": p["kaynaklar"]}
                for p in projeler().json]
    hazir = ikiz.referanslar()["projeler"]
    return jsonify(hazir[:1] + yuklenen + hazir[1:])


@app.post("/sil/<ad>")
def sil(ad):
    if not re.fullmatch(r"[0-9a-f]{12}", ad) or not (SONUC / f"{ad}.html").exists():
        return jsonify(hata="Proje bulunamadı."), 404
    for uz in (".html", ".json"):
        (SONUC / (ad + uz)).unlink(missing_ok=True)
    return jsonify(tamam=True)


def kucuk_cizim(cizgiler, en=96, boy=60):
    """Listede gösterilen küçük plan: SVG yol metni."""
    p = np.vstack([c[:, :2] for c in cizgiler])
    a, u = p.min(0), np.ptp(p, axis=0)
    o = min((en - 4) / max(u[0], 1e-9), (boy - 4) / max(u[1], 1e-9))
    pay = (np.array([en, boy]) - u * o) / 2
    yol = []
    for c in cizgiler:
        q = (c[:, :2] - a) * o + pay
        q[:, 1] = boy - q[:, 1]
        q = q[np.r_[True, np.abs(np.diff(np.round(q), axis=0)).any(1)]]
        if len(q) > 1:
            yol.append("M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in q))
    return "".join(yol)[:60000]


def kunye(yol, ad, rol, alinan, bilgi, aciklama=""):
    """Yüklenen dosyanın kimliği. Bilinen bir referans dosyasıysa kaynağı ve koşulu özetinden tanınır."""
    with open(yol, "rb") as f:
        oz = hashlib.file_digest(f, "sha256").hexdigest()
    r = ikiz.referanslar()
    bilinen = next((d for d in [d for p in r["projeler"] for d in p["dosyalar"]] + r["taninan"] if d.get("sha256") == oz), {})
    return {k: bilinen[k] for k in ("kaynak", "url", "kosul", "uyari") if k in bilinen} | {
        "ad": ad, "rol": rol, "alinan": alinan, "boyut": yol.stat().st_size, "sha256": oz, "bilgi": bilgi,
        **({"aciklama": aciklama} if aciklama else {})}


def kapsam(nokta):
    """Koordinat ve kot aralığı, okunur biçimde."""
    a, u = nokta.min(0), nokta.max(0)
    return f"Y {sayi(a[0])}–{sayi(u[0])} · X {sayi(a[1])}–{sayi(u[1])} · kot {sayi(a[2])}–{sayi(u[2])}"


def sayi(n):
    return f"{n:,.0f}".replace(",", ".")


def uret(yol, tur, dosya, ad, tarama=None, tarama_ad="", aciklama=""):
    uyari = []
    if tur == "yeralti":
        v, yer = ikiz.yeralti_eki(None, yol)
        v |= {"ad": ad, "dosya": dosya}
        v["yeralti"]["dosya"] = dosya
        uyari, y = v["yeralti"]["uyari"], v["yeralti"]
        oz = f"{sayi(y['ozet']['boy'])} m galeri ve kuyu, {len(y['cikis'])} çıkış"
        plan = [np.array(k["c"]) for k in y["kenar"]]
        kay = [kunye(yol, dosya, "Yeraltı planı", "Galeriler, kesitler, eğimler, hacimler ve hava dağılımı",
                     f"{len(y['galeri'])} galeri ve kuyu, {len(y['oda'])} oda · {kapsam(np.vstack(plan) + v['kaynak'])}", aciklama),
               ikiz.referanslar()["yeralti_doku"]]
    else:
        c, atlanan = cizim.oku(yol)
        o = cizim.kur(c)
        if atlanan:
            o.uyari.append("Okunmayan öğeler: " + ", ".join(f"{n} {t}" for t, n in atlanan.items()))
        v, yer = ikiz.veri(o, ad, dosya, tarama), ""
        if tarama:
            v["tarama"]["dosya"] = tarama_ad
            if v["tarama"]["ozet"]["kapsama"] < .02:
                o.uyari.append("Tarama ocak alanıyla örtüşmüyor; iki dosyanın koordinat sistemi farklı olabilir")
        plan = o.cizgiler
        kay = [kunye(yol, dosya, "Açık ocak tasarım çizimi", "Basamak, şev, yol, kot ve kazı hacmi",
                     f"{len(plan)} çizgi · {kapsam(np.vstack(plan) + o.kaynak)}", aciklama)]
        if tarama:
            t = v["tarama"]
            kay.append(kunye(tarama, tarama_ad, "Güncel saha taraması", "Tarama farkı ve kalan kazı",
                             f"{sayi(len(t['nokta']) // 8)} köşe, {sayi(len(t['ucgen']) // 16)} üçgen · tasarımın %{100 * t['ozet']['kapsama']:.0f} kadarını görüyor", aciklama))
        uyari = o.uyari
        oz = f"{o.ust_kot - o.alt_kot:.0f} m derin ocak, {sayi(v['hacim'][-1])} m³ kazı"
    v["kaynaklar"] = kay
    no = uuid.uuid4().hex[:12]
    (SONUC / f"{no}.html").write_text(ikiz.sayfa(v, yer=yer), "utf-8")
    bilgi = {"ad": ad, "tur": tur, "dosya": dosya, "tarama": tarama_ad, "ozet": oz, "uyari": uyari, "cizim": kucuk_cizim(plan), "kaynaklar": kay}
    (SONUC / f"{no}.json").write_text(json.dumps(bilgi, ensure_ascii=False), "utf-8")
    return {"adres": f"/sonuc/{no}", "ozet": oz, "uyari": uyari}


@app.post("/dene")
def dene():
    tur, f, hazir = request.form.get("tur"), request.files.get("dosya"), request.form.get("ornek")
    if tur not in ("ocak", "yeralti"):
        return jsonify(hata="Çizim türünü seçin."), 400
    gecici, tarama, tarama_ad = None, None, ""
    try:
        if hazir in ORNEK:
            if not ORNEK[hazir].exists():
                return jsonify(hata="Örnek çizim indirilmemiş. İnternet varken baslat.bat dosyasını yeniden açın."), 404
            yol, dosya = ORNEK[hazir], ORNEK[hazir].name
        elif f and f.filename.lower().endswith(".dxf"):
            dosya = Path(f.filename.replace("\\", "/")).name[:80]
            gecici = SONUC / f"{uuid.uuid4().hex}.dxf"
            f.save(gecici)
            yol = gecici
        else:
            return jsonify(hata="Yalnız .dxf dosyası açılabiliyor. DWG çizimi CAD programından DXF olarak kaydedin."), 400
        g = request.files.get("tarama")
        if g and g.filename and tur == "ocak":
            if not g.filename.lower().endswith(".obj"):
                return jsonify(hata="Tarama yalnız .obj yüzeyi olarak açılabiliyor."), 400
            tarama_ad = Path(g.filename.replace("\\", "/")).name[:80]
            tarama = SONUC / f"{uuid.uuid4().hex}.obj"
            g.save(tarama)
        ad = (request.form.get("ad") or "").strip()[:80] or Path(dosya).stem
        t = time.time()
        with sira:
            s = uret(yol, tur, dosya, ad, tarama, tarama_ad, (request.form.get("aciklama") or "").strip()[:200])
        return jsonify(s | {"sure": round(time.time() - t, 1)})
    except (cizim.CizimHatasi, galeri.CizimHatasi) as h:
        return jsonify(hata=str(h)), 422
    except Exception as h:                                        # bozuk DXF: ezdxf çok çeşitli hata verir
        app.logger.exception("çizim işlenemedi")
        return jsonify(hata=f"Çizim işlenemedi ({type(h).__name__}). Dosya bozuk veya beklenmeyen biçimde olabilir."), 422
    finally:
        for y in (gecici, tarama):
            if y:
                y.unlink(missing_ok=True)


if __name__ == "__main__":
    if "--ac" in sys.argv:
        threading.Timer(1.2, lambda: webbrowser.open("http://127.0.0.1:8080")).start()
    print("Maden sayfası: http://127.0.0.1:8080  (kapatmak için bu pencereyi kapatın)")
    app.run("127.0.0.1", 8080, threaded=True)
