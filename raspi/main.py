"""Akıllı Çöp Kovası — ANA UYGULAMA.

Pipeline: algıla → fotoğraf çek → TFLite ile sınıflandır → servo ile ayır → logla.

Kullanım:
    python main.py                        # normal çalışma (config.yaml)
    python main.py --test-image foto.jpg  # tek görüntüyle tahmin testi
    python main.py --config baska.yaml    # farklı yapılandırma
"""

from __future__ import annotations

import argparse
import csv
import datetime
import os
import time

import yaml

from classifier import TrashClassifier
from servo_control import ServoController

BASE_DIR = os.path.dirname(os.path.abspath(__file__))


class Trigger:
    """Çöp algılama tetikleyicisi (buton / PIR / manuel / sürekli)."""

    def __init__(self, cfg: dict):
        t = cfg["trigger"]
        self.mode = t.get("mode", "button")
        self.delay = float(t.get("continuous_delay", 2.0))
        self._gpio = None
        if self.mode in ("button", "pir"):
            import RPi.GPIO as GPIO
            GPIO.setmode(GPIO.BOARD)
            pin = t.get("button_pin", 23) if self.mode == "button" else t.get("pir_pin", 24)
            if self.mode == "button":
                GPIO.setup(pin, GPIO.IN, pull_up_down=GPIO.PUD_UP)
            else:
                GPIO.setup(pin, GPIO.IN)
            self.pin = pin
            self._gpio = GPIO
        elif self.mode not in ("manual", "continuous"):
            raise ValueError(f"Bilinmeyen tetikleyici modu: {self.mode}")

    def wait(self):
        """Bir sonraki çöpe kadar bekler."""
        if self.mode == "button":
            # Butona basılana kadar bekle (pull-up: basılı değilken HIGH)
            while self._gpio.input(self.pin) == self._gpio.HIGH:
                time.sleep(0.05)
            time.sleep(0.3)  # debounce
            print("[TETİK] Butona basıldı — fotoğraf çekiliyor...")
        elif self.mode == "pir":
            print("[TETİK] PIR hareket bekleniyor...")
            while self._gpio.input(self.pin) == self._gpio.LOW:
                time.sleep(0.05)
            time.sleep(0.5)  # çöpün huniye yerleşmesi
            print("[TETİK] Hareket algılandı — fotoğraf çekiliyor...")
        elif self.mode == "manual":
            input("[TETİK] ENTER tuşuna basın (manuel mod)...")
        elif self.mode == "continuous":
            time.sleep(self.delay)

    def cleanup(self):
        if self._gpio is not None:
            try:
                self._gpio.cleanup()
            except Exception:
                pass


class SortLogger:
    """CSV tabanlı atık kaydı."""

    def __init__(self, cfg: dict):
        lc = cfg.get("logging", {})
        self.enabled = lc.get("enabled", True)
        self.verbose = lc.get("verbose", True)
        self.path = os.path.join(BASE_DIR, lc.get("csv_path", "logs/sort_log.csv"))
        self._file = None
        self._writer = None
        if self.enabled:
            os.makedirs(os.path.dirname(self.path), exist_ok=True)
            new = not os.path.exists(self.path)
            self._file = open(self.path, "a", newline="", encoding="utf-8")
            self._writer = csv.writer(self._file)
            if new:
                self._writer.writerow(
                    ["zaman", "tahmin", "guven", "esik_alti", "doluluk_yuzde", "not"]
                )

    def log(self, label: str, confidence: float, below_threshold: bool,
            fill_pct=None, note: str = ""):
        if not self.enabled:
            return
        row = [
            datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            label,
            f"{confidence:.3f}",
            int(below_threshold),
            fill_pct if fill_pct is not None else "",
            note,
        ]
        self._writer.writerow(row)
        self._file.flush()
        if self.verbose:
            print(f"[LOG] {row}")

    def close(self):
        if self.enabled and self._file:
            self._file.close()


class SmartTrashBin:
    def __init__(self, cfg: dict):
        self.cfg = cfg
        m = cfg["model"]
        print("[BASLAT] Model yükleniyor...")
        self.classifier = TrashClassifier(
            tflite_path=os.path.join(BASE_DIR, m["tflite_path"]),
            labels_path=os.path.join(BASE_DIR, m["labels_path"]),
            img_size=m.get("img_size", 224),
            threshold=m.get("threshold", 0.6),
        )
        print(f"[BASLAT] Model hazır. Sınıflar: {self.classifier.labels}")

        self.servos = ServoController(cfg)
        self.servos.close_all()

        from camera import Camera
        print("[BASLAT] Kamera açılıyor...")
        self.camera = Camera(cfg)

        from fill_sensor import FillSensor
        self.fill = FillSensor(cfg)

        self.trigger = Trigger(cfg)
        self.logger = SortLogger(cfg)

    def process_item(self):
        """Bir çöpü işle: çek → sınıflandır → ayır → logla."""
        img = self.camera.capture()
        label, conf, _ = self.classifier.predict(img)
        below = not self.classifier.is_confident(conf)

        # Düşük güven → tekrar çekim denemesi
        retries = self.cfg.get("system", {}).get("capture_retries", 0)
        attempt = 0
        while below and attempt < retries:
            attempt += 1
            print(f"[UYARI] Düşük güven ({conf:.2f}), tekrar çekiliyor ({attempt}/{retries})...")
            img = self.camera.capture()
            label, conf, _ = self.classifier.predict(img)
            below = not self.classifier.is_confident(conf)

        # Doluluk kontrolü (opsiyonel)
        fill_pct = self.fill.fill_percent()
        if self.fill.is_full():
            print(f"[UYARI] Kova doluluk eşiğini aştı! (%{fill_pct})")

        if below:
            print(f"[KARAR] Bilinmiyor (en yüksek: {label} %{conf*100:.1f}) — kapak açılmıyor")
            self.logger.log(label, conf, True, fill_pct, note="esik alti, ayrilamadi")
            return

        display = self.classifier.label_display(label)
        print(f"[KARAR] {display} (%{conf*100:.1f}) → {label} kapağı açılıyor")
        self.servos.open_bin(label)
        self.logger.log(label, conf, False, fill_pct)

    def run(self):
        print("=" * 50)
        print("♻️  Akıllı Çöp Kovası hazır. Durdurmak: Ctrl+C")
        print("=" * 50)
        try:
            while True:
                self.trigger.wait()
                try:
                    self.process_item()
                except Exception as e:
                    print(f"[HATA] İşlem başarısız: {e}")
                    self.logger.log("hata", 0.0, True, note=str(e))
        except KeyboardInterrupt:
            print("\n[KAPAT] Kullanıcı isteğiyle durduruluyor...")
        finally:
            self.trigger.cleanup()
            self.fill.cleanup()
            self.servos.cleanup()
            self.camera.release()
            self.logger.close()


def main():
    parser = argparse.ArgumentParser(description="Akıllı Çöp Kovası")
    parser.add_argument("--config", default=os.path.join(BASE_DIR, "config.yaml"))
    parser.add_argument("--test-image", help="Tek görüntüyle tahmin testi (ana döngü yok)")
    args = parser.parse_args()

    with open(args.config, "r", encoding="utf-8") as f:
        cfg = yaml.safe_load(f)

    if args.test_image:
        m = cfg["model"]
        clf = TrashClassifier(
            tflite_path=os.path.join(BASE_DIR, m["tflite_path"]),
            labels_path=os.path.join(BASE_DIR, m["labels_path"]),
            img_size=m.get("img_size", 224),
            threshold=m.get("threshold", 0.6),
        )
        label, conf, scores = clf.predict_file(args.test_image)
        print(f"\nGörüntü : {args.test_image}")
        print(f"Tahmin  : {clf.label_display(label)} ({label})")
        print(f"Güven   : %{conf*100:.1f}")
        print("Tüm skorlar:")
        for l, s in zip(clf.labels, scores):
            bar = "█" * int(max(0.0, s) * 30)
            print(f"  {l:>8}: %{s*100:5.1f} {bar}")
        return

    bin_ = SmartTrashBin(cfg)
    bin_.run()


if __name__ == "__main__":
    main()