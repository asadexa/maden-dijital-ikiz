"""Hangi kaydın işlendiği. Başka kayıt için PILOT_KOK ve PILOT_VERI ortam değişkenleri verilir."""
import os

KOK = os.environ.get("PILOT_KOK", "data/pilot1")        # ara ürünler
VERI = os.environ.get("PILOT_VERI", "data/hilti")       # rosbag.db3 ve gt.txt
