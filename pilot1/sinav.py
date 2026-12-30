"""Bilinen iki kayıtta doğrular; ikisi de geçerse kodun özetini dondurup üçüncü kaydı BİR KEZ işler."""
import hashlib, os, subprocess, sys
from pathlib import Path

SINIR = 10.0
KAYIT = [("data/p1by", "data/hilti/floor_UG1_2025-06-18_run_1", "yogun"),      # yolu hazır: yoğun modelden başlar
         ("data/p1y", "data/hilti/floor_UG1_2025-12-03_run_1", "kareler")]
SINAV = ("data/p3", "data/hilti/floor_UG1_2025-12-02_run_2")
DOSYA = ["kareler", "operator_maske", "sfm", "yeniden_bagla", "iyilestir", "yorunge", "yogun", "birlestir", "sonuc",
         "karsilastir", "plan", "calistir"]
ozet = lambda: hashlib.sha256(b"".join(Path(f"pilot1/{d}.py").read_bytes() for d in DOSYA)).hexdigest()


def isle(kok, veri, ilk="kareler"):
    Path(kok).mkdir(parents=True, exist_ok=True)
    with open(f"{kok}/rapor.txt", "w", encoding="utf-8") as f:
        r = subprocess.run([sys.executable, "-u", "pilot1/calistir.py", ilk], stdout=f, stderr=subprocess.STDOUT,
                           env={**os.environ, "PILOT_KOK": kok, "PILOT_VERI": veri, "PYTHONUTF8": "1"})
    h = Path(kok, "yol_hatasi.txt")
    print(kok, "çıkış", r.returncode, "yol hatası", h.read_text() if h.exists() else "yok", "cm", flush=True)
    return r.returncode == 0 and float(h.read_text()) <= SINIR


if __name__ == "__main__":
    bas = ozet()
    if not all([isle(*k) for k in KAYIT]):
        sys.exit("BİLİNEN KAYITLARDAN BİRİ GEÇEMEDİ: üçüncü kayıt AÇILMADI")
    if ozet() != bas:
        sys.exit("kod doğrulama sırasında değişti: üçüncü kayıt AÇILMADI")
    if Path(SINAV[0]).exists():
        sys.exit("üçüncü kayıt daha önce işlenmiş")
    Path("docs/pilot1-dondurma.txt").write_text(f"SHA-256 {bas}\ndosyalar: {', '.join(DOSYA)}\n", encoding="utf-8")
    print("AYARLAR DONDU", bas[:16], flush=True)
    print("TARAFSIZ SINAV:", "yol geçti" if isle(*SINAV) else "YOL GEÇEMEDİ")
