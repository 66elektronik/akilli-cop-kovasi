"""Eğitim veri seti toplama aracı (Raspberry Pi üzerinde çalıştırılır).

Kullanım:
    python capture_dataset.py --label metal --count 200
    python capture_dataset.py --label cam --count 200 --delay 2
    python capture_dataset.py --label kagit --count 200 --manual

Çıktı: ../training/dataset/<label>/kagit_20261226_143001_001.jpg
"""

from __future__ import annotations

import argparse
import datetime
import os
import time

import yaml

from camera import Camera

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATASET_DIR = os.path.join(BASE_DIR, "..", "training", "dataset")
VALID_LABELS = ["metal", "cam", "kagit"]


def main():
    p = argparse.ArgumentParser(description="Veri seti fotoğraf çekimi")
    p.add_argument("--label", required=True, choices=VALID_LABELS)
    p.add_argument("--count", type=int, default=100, help="Çekilecek fotoğraf sayısı")
    p.add_argument("--delay", type=float, default=3.0, help="Fotoğraflar arası saniye")
    p.add_argument("--manual", action="store_true", help="Her karede ENTER bekle")
    p.add_argument("--config", default=os.path.join(BASE_DIR, "config.yaml"))
    args = p.parse_args()

    with open(args.config, "r", encoding="utf-8") as f:
        cfg = yaml.safe_load(f)

    out_dir = os.path.join(DATASET_DIR, args.label)
    os.makedirs(out_dir, exist_ok=True)
    print(f"[VERİ] Etiket: {args.label} → {out_dir}")

    cam = Camera(cfg)
    try:
        for i in range(1, args.count + 1):
            if args.manual:
                input(f"[{i}/{args.count}] Hazır olunca ENTER...")
            else:
                print(f"[{i}/{args.count}] {args.delay}s içinde çekiliyor...")
                # Geri sayım
                for s in range(int(args.delay), 0, -1):
                    print(f"  {s}...")
                    time.sleep(1)

            img = cam.capture()
            ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            fname = os.path.join(out_dir, f"{args.label}_{ts}_{i:03d}.jpg")
            _save_jpg(img, fname)
            print(f"[KAYIT] {fname}")
    except KeyboardInterrupt:
        print("\n[VERİ] Kullanıcı durdurdu — kaydedilenler korundu.")
    finally:
        cam.release()

    total = sum(
        len(os.listdir(os.path.join(DATASET_DIR, l)))
        for l in VALID_LABELS
        if os.path.isdir(os.path.join(DATASET_DIR, l))
    )
    print(f"\n[VERİ] Toplam veri seti: {total} görüntü")


def _save_jpg(img, path):
    """RGB numpy dizisini JPG olarak kaydeder (cv2 veya PIL)."""
    try:
        import cv2
        cv2.imwrite(path, cv2.cvtColor(img, cv2.COLOR_RGB2BGR))
    except ImportError:
        from PIL import Image
        Image.fromarray(img).save(path, quality=92)


if __name__ == "__main__":
    main()