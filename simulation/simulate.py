"""PC'de donanumsuz simülasyon — tam pipeline testi.

Raspberry Pi olmadan classify + servo + log zincirini test eder.
Kullanım:
    python simulate.py --images test_gorselleri/            # eğitilen modelle
    python simulate.py --images test_gorselleri/ --no-model # model yok, rastgele demo
    python simulate.py --images foto1.jpg foto2.jpg

Test görüntüleri: raspi/capture_dataset.py ile çektiğiniz klasörleri
veyla PC'nizde herhangi bir klasör kullanabilirsiniz.
"""

from __future__ import annotations

import argparse
import datetime
import glob
import os
import random
import sys

import numpy as np

# raspi/ klasöründeki modülleri kullan (aynı kod, farklı donanım)
RASPI_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "raspi")
sys.path.insert(0, os.path.normpath(RASPI_DIR))

from servo_control import ServoController  # noqa: E402

VALID_EXTS = ("*.jpg", "*.jpeg", "*.png", "*.bmp", "*.webp")


def load_image_rgb(path: str) -> np.ndarray:
    """Görüntü dosyasını RGB numpy dizisi olarak yükler (cv2 veya PIL)."""
    try:
        import cv2
        img = cv2.imread(path)
        if img is None:
            raise FileNotFoundError(f"Görüntü okunamadı: {path}")
        return cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    except ImportError:
        from PIL import Image
        return np.array(Image.open(path).convert("RGB"))


class RandomClassifier:
    """Model yokken pipeline'ı göstermek için rastgele sınıflandırıcı."""

    LABELS = ["cam", "kagit", "metal"]

    def __init__(self, threshold=0.6):
        self.labels = self.LABELS
        self.threshold = threshold

    def predict(self, _img):
        scores = np.random.dirichlet(np.ones(3)).astype(np.float32)
        idx = int(np.argmax(scores))
        return self.LABELS[idx], float(scores[idx]), scores

    def is_confident(self, conf):
        return conf >= self.threshold

    @staticmethod
    def label_display(label):
        return {"metal": "Metal", "cam": "Cam", "kagit": "Kağıt"}.get(label, label)


def collect_images(inputs):
    paths = []
    for item in inputs:
        if os.path.isdir(item):
            for ext in VALID_EXTS:
                paths.extend(glob.glob(os.path.join(item, ext)))
        else:
            paths.append(item)
    return sorted(paths)


def make_mock_cfg():
    """Simülasyon için config (yaml olmadan, servo=mock)."""
    return {
        "servo": {
            "backend": "mock",
            "pca_channels": {"metal": 0, "cam": 1, "kagit": 2},
            "angles": {"closed": 90, "open": 45},
            "open_hold_seconds": 0.3,
            "min_pulse": 500,
            "max_pulse": 2400,
            "gpio_pin": 18,
        }
    }


def main():
    p = argparse.ArgumentParser(description="Akıllı çöp kovası simülasyonu")
    p.add_argument("--images", nargs="+", required=True, help="Görüntü dosyası/klasörleri")
    p.add_argument("--model", default=os.path.join(RASPI_MODEL_DIR_DEFAULT(),
                                                    "cop_kovasi_modeli_int8.tflite"))
    p.add_argument("--labels", default=os.path.join(RASPI_MODEL_DIR_DEFAULT(), "labels.txt"))
    p.add_argument("--no-model", action="store_true", help="Model olmadan rastgele demo")
    p.add_argument("--threshold", type=float, default=0.6)
    args = p.parse_args()

    images = collect_images(args.images)
    if not images:
        print(f"HATA: Görüntü bulunamadı: {args.images}")
        sys.exit(1)
    print(f"[SİM] {len(images)} görüntü işlenecek\n")

    # --- Sınıflandırıcı ---
    if args.no_model:
        print("[SİM] ⚠ --no-model: rastgele sınıflandırıcı kullanılıyor (pipeline demosu)")
        clf = RandomClassifier(args.threshold)
    else:
        # Sadece model modunda TensorFlow/tflite gerekir
        from classifier import TrashClassifier  # noqa: E402
        try:
            clf = TrashClassifier(
                tflite_path=args.model,
                labels_path=args.labels,
                img_size=224,
                threshold=args.threshold,
            )
        except FileNotFoundError as e:
            print(f"HATA: {e}\nİpucu: --no-model ile demo yapın veya önce modeli eğitin.")
            sys.exit(1)

    # --- Servolar (mock: konsola yazar) ---
    servos = ServoController(make_mock_cfg())

    # --- Pipeline ---
    results = []
    log_path = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                            "simulasyon_log.csv")
    log_new = not os.path.exists(log_path)
    import csv
    with open(log_path, "a", newline="", encoding="utf-8") as lf:
        w = csv.writer(lf)
        if log_new:
            w.writerow(["zaman", "dosya", "tahmin", "guven", "esik_alti", "aksiyon"])

        for i, path in enumerate(images, 1):
            print(f"--- [{i}/{len(images)}] {os.path.basename(path)} ---")
            try:
                img = load_image_rgb(path)
            except Exception as e:
                print(f"  HATA: görüntü okunamadı ({e})\n")
                continue

            label, conf, scores = clf.predict(img)
            below = not clf.is_confident(conf)
            display = clf.label_display(label)

            print(f"  Skorlar: " + ", ".join(
                f"{l}=%{s*100:.1f}" for l, s in zip(clf.labels, scores)))

            if below:
                print(f"  KARAR: Bilinmiyor (%{conf*100:.1f} < eşik %{args.threshold*100:.0f})"
                      " → kapak açılmıyor")
                action = "reddedildi"
            else:
                print(f"  KARAR: {display} (%{conf*100:.1f}) → {label} kapağı açılıyor")
                servos.open_bin(label)  # mock: konsola yazar
                action = f"{label} kovasına atıldı"

            w.writerow([datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                        os.path.basename(path), label, f"{conf:.3f}",
                        int(below), action])
            lf.flush()
            results.append((label, below))
            print()

    servos.cleanup()

    # --- Özet ---
    ok = [r for r in results if not r[1]]
    print("=" * 50)
    print(f"[SİM] Bitti: {len(ok)}/{len(results)} görüntü güvenle ayrıldı")
    from collections import Counter
    sayim = Counter(r[0] for r in ok)
    for l, n in sayim.most_common():
        print(f"  {l:>8}: {n} adet")
    print(f"[SİM] Log: {log_path}")


def RASPI_MODEL_DIR_DEFAULT():
    return os.path.join(RASPI_DIR, "model")


if __name__ == "__main__":
    main()