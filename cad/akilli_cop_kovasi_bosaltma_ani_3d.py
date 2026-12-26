"""
Akıllı Çöp Kovası — Aktif Boşaltma Anı (Tilt = 65° Eğik + Pan = -65° Metal Kutusu) Kinematik Doğrulama Modeli
"""
import os
import runpy

os.environ["AKILLI_KOVA_POSE"] = "dump"
os.environ["AKILLI_KOVA_EXPORT_PARTS"] = "0"

ns = runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), "akilli_cop_kovasi_3d.py"))
result = ns["result"]
