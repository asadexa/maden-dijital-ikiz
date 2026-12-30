"""Bir kaydı baştan sona, sabit ayarlarla işler: PILOT_KOK=... PILOT_VERI=... python pilot1/calistir.py [ilk_adim]"""
import subprocess, sys, time
from yollar import KOK

ADIMLAR = [["kareler"], ["sfm"], ["yeniden_bagla"], ["iyilestir"], ["yorunge"], ["yogun"], ["birlestir"],
           ["sonuc", f"{KOK}/yogun/bulut.ply"]]
bas = [a[0] for a in ADIMLAR].index(sys.argv[1]) if len(sys.argv) > 1 else 0
t = time.time()
for ad, *arg in ADIMLAR[bas:]:
    print(f"\n=== {ad} ({time.time()-t:.0f}s)", flush=True)
    r = subprocess.run([sys.executable, "-u", f"pilot1/{ad}.py", *arg], capture_output=True, text=True, encoding="utf-8")
    print("\n".join(s for s in (r.stdout + r.stderr).split("\n") if not s.startswith(("I2026", "W2026", "E2026"))), flush=True)
    if r.returncode:
        sys.exit(f"{ad} durdu")
print(f"toplam {time.time()-t:.0f}s")
