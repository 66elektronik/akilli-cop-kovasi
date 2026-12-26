"""HC-SR04 ultrasonik doluluk sensörü.

⚠️ ECHO pini 5V seviyesindedir — gerilim bölümü (1kΩ+2kΩ) veya
seviye dönüştürücü kullanın (docs/BAGLANTI.md).
"""

from __future__ import annotations

import time
from typing import Optional


class FillSensor:
    def __init__(self, cfg: dict):
        f = cfg["fill_sensor"]
        self.enabled = f.get("enabled", False)
        self.trig_pin = f.get("trig_pin", 5)
        self.echo_pin = f.get("echo_pin", 6)
        self.bin_height = float(f.get("bin_height_cm", 25.0))
        self.alert_pct = float(f.get("alert_threshold_pct", 85.0))
        self._gpio = None
        if self.enabled:
            self._init_gpio()

    def _init_gpio(self):
        import RPi.GPIO as GPIO
        GPIO.setmode(GPIO.BOARD)
        GPIO.setup(self.trig_pin, GPIO.OUT)
        GPIO.setup(self.echo_pin, GPIO.IN)
        self._gpio = GPIO
        GPIO.output(self.trig_pin, False)

    def distance_cm(self) -> Optional[float]:
        """Sensör mesafesi (cm). Okunamazsa None."""
        if not self.enabled or self._gpio is None:
            return None
        GPIO = self._gpio
        try:
            GPIO.output(self.trig_pin, True)
            time.sleep(0.00001)  # 10µs tetikleme
            GPIO.output(self.trig_pin, False)

            timeout = 0.03  # ~5m
            start = time.time()
            while GPIO.input(self.echo_pin) == 0:
                if time.time() - start > timeout:
                    return None
            start = time.time()
            while GPIO.input(self.echo_pin) == 1:
                if time.time() - start > timeout:
                    return None
            end = time.time()
            return round((end - start) * 17150.0, 1)  # ses hızı: 343 m/s
        except RuntimeError:
            return None

    def fill_percent(self) -> Optional[float]:
        """Kova doluluk yüzdesi."""
        d = self.distance_cm()
        if d is None:
            return None
        pct = (self.bin_height - d) / self.bin_height * 100.0
        return round(max(0.0, min(100.0, pct)), 1)

    def is_full(self) -> bool:
        pct = self.fill_percent()
        return pct is not None and pct >= self.alert_pct

    def cleanup(self):
        if self._gpio is not None:
            try:
                self._gpio.cleanup(self.trig_pin, self.echo_pin)
            except Exception:
                pass