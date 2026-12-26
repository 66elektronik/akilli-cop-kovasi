"""Servo kontrol modülü — 3 bağımsız kapak.

Arka uçlar (config: servo.backend):
  - pca9685 : I2C servo sürücü (ÖNERİLEN — kararlı PWM, jitter yok)
  - gpio    : RPi.GPIO yazılımsal PWM (tek servo testleri için)
  - mock    : Donanumsuz PC testi (sadece konsola yazdırır)
"""

from __future__ import annotations

import time
from typing import Dict


class ServoController:
    def __init__(self, cfg: dict):
        self.cfg = cfg
        s = cfg["servo"]
        self.backend = s.get("backend", "mock")
        self.angles = s["angles"]            # {"closed": 90, "open": 45}
        self.min_pulse = s.get("min_pulse", 500)
        self.max_pulse = s.get("max_pulse", 2400)
        self.channels: Dict[str, int] = s.get("pca_channels", {})
        self.gpio_pin = s.get("gpio_pin", 18)
        self.open_hold = float(s.get("open_hold_seconds", 3.0))
        self._impl = None
        self._current = {k: self.angles["closed"] for k in self.channels}
        self._attach()

    # ---------- Arka uç kurulumu ----------
    def _attach(self):
        if self.backend == "pca9685":
            self._impl = self._attach_pca9685()
        elif self.backend == "gpio":
            self._impl = self._attach_gpio()
        elif self.backend == "mock":
            self._impl = self._attach_mock()
        else:
            raise ValueError(f"Bilinmeyen servo backend: {self.backend}")

    def _attach_pca9685(self):
        from adafruit_servokit import ServoKit  # pip: adafruit-circuitpython-servokit
        s = self.cfg["servo"]
        kit = ServoKit(
            channels=16,
            address=s.get("pca_i2c_address", 0x40),
            frequency=s.get("pca_frequency", 50),
        )
        for label, ch in self.channels.items():
            kit.servo[ch].set_pulse_width_range(self.min_pulse, self.max_pulse)
            kit.servo[ch].angle = self.angles["closed"]
        return kit

    def _attach_gpio(self):
        import RPi.GPIO as GPIO  # Pi üzerinde kurulur
        GPIO.setmode(GPIO.BOARD)
        GPIO.setup(self.gpio_pin, GPIO.OUT)
        pwm = GPIO.PWM(self.gpio_pin, 50)  # 50 Hz standart servo
        pwm.start(0)
        return pwm

    def _attach_mock(self):
        print(f"[SERVO/mock] Backend: mock (donanumsuz test)")
        return None

    # ---------- Hareket ----------
    def set_angle(self, label: str, angle: float):
        """Belirli kova kapağını açıya göre konumlandır."""
        if label not in self.channels:
            raise KeyError(f"Bilinmeyen kova: {label}")
        angle = max(0, min(180, angle))
        self._current[label] = angle

        if self.backend == "pca9685":
            self._impl.servo[self.channels[label]].angle = angle
        elif self.backend == "gpio":
            # Tek GPIO modunda: seçilen kanalın pinine yaz (tek servo varsayımı)
            duty = self.min_pulse / 20000.0 * 100  # 20ms döngü
            pulse = self.min_pulse + (self.max_pulse - self.min_pulse) * angle / 180.0
            self._impl.ChangeDutyCycle(pulse / 20000.0 * 100)
            time.sleep(0.3)
            self._impl.ChangeDutyCycle(0)  # titremeyi önle (signal hold off)
        else:  # mock
            print(f"[SERVO/mock] {label} kapağı → {angle:.0f}°")

    def close_all(self):
        """Tüm kapakları kapat."""
        for label in self.channels:
            self.set_angle(label, self.angles["closed"])

    def open_bin(self, label: str):
        """Belirli kapağı aç, bekle, kapat."""
        print(f"[SERVO] {label} kapağı açılıyor ({self.open_hold}s)")
        self.set_angle(label, self.angles["open"])
        time.sleep(self.open_hold)
        self.set_angle(label, self.angles["closed"])

    def cleanup(self):
        """Kaynakları serbest bırak."""
        try:
            self.close_all()
        except Exception:
            pass
        if self.backend == "gpio":
            try:
                import RPi.GPIO as GPIO
                self._impl.stop()
                GPIO.cleanup()
            except Exception:
                pass
        print("[SERVO] Temizlendi.")