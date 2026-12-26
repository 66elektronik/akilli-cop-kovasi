"""Servo kontrol modülü — Tam Otomatik Pan-Tilt Yönlendirme (ve 3 kapak uyumluluğu).

Mekanizma (config: servo.mechanism):
  - pan_tilt   : TEK merkezi hazne -> Pan servosu (CH0) hedef bölmeye döner
                 (metal=30°, cam=90°, kagit=150°), Tilt servosu (CH1) tepsiyi
                 eğerek (90° -> 35°) çöpü insan müdahalesi olmadan ilgili kutuya kaydırır.
  - multi_flap : 3 ayrı kapak modu (her bölmede ayrı servo).

Arka uçlar (config: servo.backend):
  - pca9685 : I2C servo sürücü (ÖNERİLEN — kararlı PWM, jitter yok)
  - gpio    : RPi.GPIO yazılımsal PWM (tek servo testleri için)
  - mock    : Donanımsız PC testi (sadece konsola yazdırır)
"""

from __future__ import annotations

import time
from typing import Dict


class ServoController:
    def __init__(self, cfg: dict):
        self.cfg = cfg
        s = cfg["servo"]
        self.backend = s.get("backend", "mock")
        self.mechanism = s.get("mechanism", "pan_tilt")
        self.min_pulse = s.get("min_pulse", 500)
        self.max_pulse = s.get("max_pulse", 2500)
        self.open_hold = float(s.get("open_hold_seconds", 2.0))
        self.pan_settle = float(s.get("pan_settle_seconds", 0.8))

        # Pan-Tilt ayarları
        self.pan_ch = int(s.get("pan_channel", 0))
        self.tilt_ch = int(s.get("tilt_channel", 1))
        self.pan_angles: Dict[str, float] = s.get(
            "pan_angles", {"home": 90, "metal": 30, "cam": 90, "kagit": 150}
        )
        self.tilt_angles: Dict[str, float] = s.get(
            "tilt_angles", {"flat": 90, "dump": 35}
        )

        # Multi-flap uyumluluğu
        self.angles = s.get("angles", {"closed": 90, "open": 45})
        self.channels: Dict[str, int] = s.get("pca_channels", {})
        self.gpio_pin = s.get("gpio_pin", 18)

        self._impl = None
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
        if self.mechanism == "pan_tilt":
            for ch in (self.pan_ch, self.tilt_ch):
                kit.servo[ch].set_pulse_width_range(self.min_pulse, self.max_pulse)
            kit.servo[self.tilt_ch].angle = self.tilt_angles["flat"]
            kit.servo[self.pan_ch].angle = self.pan_angles["home"]
        else:
            for ch in self.channels.values():
                kit.servo[ch].set_pulse_width_range(self.min_pulse, self.max_pulse)
                kit.servo[ch].angle = self.angles["closed"]
        return kit

    def _attach_gpio(self):
        import RPi.GPIO as GPIO
        GPIO.setmode(GPIO.BOARD)
        GPIO.setup(self.gpio_pin, GPIO.OUT)
        pwm = GPIO.PWM(self.gpio_pin, 50)
        pwm.start(0)
        return pwm

    def _attach_mock(self):
        print(f"[SERVO/mock] Backend: mock | Mekanizma: {self.mechanism}")
        return None

    # ---------- Düşük seviye kanal hareketi ----------
    def _write_channel(self, channel: int, angle: float, tag: str = ""):
        angle = max(0.0, min(180.0, float(angle)))
        if self.backend == "pca9685":
            self._impl.servo[channel].angle = angle
        elif self.backend == "gpio":
            pulse = self.min_pulse + (self.max_pulse - self.min_pulse) * angle / 180.0
            self._impl.ChangeDutyCycle(pulse / 20000.0 * 100)
            time.sleep(0.35)
            self._impl.ChangeDutyCycle(0)
        else:
            print(f"[SERVO/mock] CH{channel} ({tag}) → {angle:.0f}°")

    # ---------- Yüksek seviye hareketler ----------
    def close_all(self):
        """Sistemi bekleme (yatay + merkez) konumuna getir."""
        if self.mechanism == "pan_tilt":
            self._write_channel(self.tilt_ch, self.tilt_angles["flat"], "tilt/yatay")
            self._write_channel(self.pan_ch, self.pan_angles["home"], "pan/merkez")
        else:
            for label, ch in self.channels.items():
                self._write_channel(ch, self.angles["closed"], label)

    def open_bin(self, label: str):
        """Çöpü insan müdahalesi olmadan ilgili kutuya yönlendir ve boşalt."""
        if self.mechanism == "pan_tilt":
            if label not in self.pan_angles:
                raise KeyError(f"Bilinmeyen hedef bölme: {label}")
            target_pan = self.pan_angles[label]
            print(f"[SERVO] 1) Yönlendirme: kule {label} bölmesine dönüyor ({target_pan:.0f}°)")
            self._write_channel(self.pan_ch, target_pan, f"pan/{label}")
            time.sleep(self.pan_settle)

            print(f"[SERVO] 2) Boşaltma: tepsi eğiliyor ({self.tilt_angles['dump']:.0f}°, {self.open_hold}s)")
            self._write_channel(self.tilt_ch, self.tilt_angles["dump"], "tilt/bosalt")
            time.sleep(self.open_hold)

            print("[SERVO] 3) Sıfırlama: tepsi yatay, kule merkeze dönüyor")
            self._write_channel(self.tilt_ch, self.tilt_angles["flat"], "tilt/yatay")
            time.sleep(0.4)
            self._write_channel(self.pan_ch, self.pan_angles["home"], "pan/merkez")
        else:
            if label not in self.channels:
                raise KeyError(f"Bilinmeyen kova: {label}")
            ch = self.channels[label]
            print(f"[SERVO] {label} kapağı açılıyor ({self.open_hold}s)")
            self._write_channel(ch, self.angles["open"], label)
            time.sleep(self.open_hold)
            self._write_channel(ch, self.angles["closed"], label)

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
