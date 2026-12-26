"""Kamera soyutlaması — picamera2 / picamera / OpenCV (USB).

capture() her zaman RGB numpy dizisi döndürür.
"""

from __future__ import annotations

import time
from typing import Optional

import numpy as np


class Camera:
    def __init__(self, cfg: dict):
        c = cfg["camera"]
        self.backend = c.get("backend", "picamera2")
        self.width = c.get("width", 640)
        self.height = c.get("height", 480)
        self.warmup = c.get("warmup_frames", 5)
        self._cam = None
        self._cap = None
        self._init_backend()

    def _init_backend(self):
        if self.backend == "picamera2":
            from picamera2 import Picamera2
            self._cam = Picamera2()
            self._cam.configure(
                self._cam.create_still_configuration(
                    main={"size": (self.width, self.height)}
                )
            )
            self._cam.start()
            time.sleep(1.0)
        elif self.backend == "picamera":
            from picamera import PiCamera
            self._cam = PiCamera()
            self._cam.resolution = (self.width, self.height)
            time.sleep(2.0)  # sensör ısınma süresi
        elif self.backend == "opencv":
            import cv2
            self._cap = cv2.VideoCapture(0)
            self._cap.set(cv2.CAP_PROP_FRAME_WIDTH, self.width)
            self._cap.set(cv2.CAP_PROP_FRAME_HEIGHT, self.height)
            if not self._cap.isOpened():
                raise RuntimeError("OpenCV kamerayı açamadı (USB kamera kontrol edin)")
        else:
            raise ValueError(f"Bilinmeyen kamera backend: {self.backend}")

    def capture(self) -> np.ndarray:
        """Bir kare yakalar; warmup karelerini atlar. RGB döndürür."""
        for _ in range(self.warmup):
            self._grab_raw()

        img = self._grab_raw()
        return img

    def _grab_raw(self) -> np.ndarray:
        if self.backend == "picamera2":
            # capture_array RGB sıralı döndürür
            arr = self._cam.capture_array("main")
            return np.ascontiguousarray(arr[:, :, :3])
        if self.backend == "picamera":
            from picamera.array import PiRGBArray
            with PiRGBArray(self._cam, size=(self.width, self.height)) as stream:
                self._cam.capture(stream, format="rgb")
                return np.copy(stream.array)
        # opencv
        import cv2
        ok, frame = self._cap.read()
        if not ok:
            raise RuntimeError("Kameradan kare okunamadı")
        return cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

    def release(self):
        if self._cam is not None:
            try:
                self._cam.stop()
                self._cam.close()
            except Exception:
                pass
        if self._cap is not None:
            self._cap.release()
        print("[KAMERA] Serbest bırakıldı.")