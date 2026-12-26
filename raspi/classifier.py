"""Görüntü sınıflandırıcı — TensorFlow Lite modeli.

Raspberry Pi'de `tflite-runtime` tercih edilir (hafif); kurulu değilse
otomatik olarak `tensorflow.lite`'a düşer (PC/test ortamı).

Not: Model, training/train_model.py ile eğitildiği için girişini ham
piksel (0-255) olarak bekler; normalizasyon modelin içindeki
Rescaling katmanında yapılır.
"""

from __future__ import annotations

import os
from typing import List, Tuple

import numpy as np

def _make_interpreter(model_path: str):
    """TFLite interpreter oluşturur.

    Önce hafif `tflite-runtime` (Pi önerilen), yoksa `tensorflow.lite` denenir.
    Tembel import: modül, TensorFlow kurulu olmasa bile içe aktarılabilir.
    """
    try:
        from tflite_runtime.interpreter import Interpreter
    except ImportError:
        try:
            from tensorflow.lite.python.interpreter import Interpreter  # type: ignore
        except ImportError as e:
            raise ImportError(
                "TFLite çıkarım motoru bulunamadı!\n"
                "  Pi'de  : pip install tflite-runtime\n"
                "  PC'de  : pip install tensorflow\n"
                "  Simülasyon demosu için: simulate.py --no-model"
            ) from e
    return Interpreter(model_path=model_path)

# Görüntü yükleme: cv2 varsa o, yoksa PIL
try:
    import cv2
    _HAS_CV2 = True
except ImportError:
    _HAS_CV2 = False
    from PIL import Image


def load_image_rgb(path: str) -> np.ndarray:
    """Görüntü dosyasını RGB numpy dizisi olarak yükler."""
    if _HAS_CV2:
        img = cv2.imread(path)
        if img is None:
            raise FileNotFoundError(f"Görüntü okunamadı: {path}")
        return cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    img = Image.open(path).convert("RGB")
    return np.array(img)


class TrashClassifier:
    """Metal / Cam / Kağıt sınıflandırıcı (TFLite)."""

    def __init__(
        self,
        tflite_path: str,
        labels_path: str,
        img_size: int = 224,
        threshold: float = 0.6,
    ):
        if not os.path.exists(tflite_path):
            raise FileNotFoundError(
                f"Model bulunamadı: {tflite_path}\n"
                "Önce training/convert_tflite.py ile modeli dönüştürün."
            )
        self.interpreter = _make_interpreter(tflite_path)
        self.interpreter.allocate_tensors()
        self.input_details = self.interpreter.get_input_details()
        self.output_details = self.interpreter.get_output_details()
        self.img_size = img_size
        self.threshold = threshold
        self.labels = self._load_labels(labels_path)
        # Quantized (uint8) mi float32 mi?
        self.input_is_uint8 = self.input_details[0]["dtype"] == np.uint8

    @staticmethod
    def _load_labels(labels_path: str) -> List[str]:
        """labels.txt → etiket listesi (model çıkış sırasıyla)."""
        if not os.path.exists(labels_path):
            raise FileNotFoundError(f"Etiket dosyası yok: {labels_path}")
        with open(labels_path, "r", encoding="utf-8") as f:
            labels = [line.strip() for line in f if line.strip()]
        if not labels:
            raise ValueError("labels.txt boş!")
        return labels

    def _preprocess(self, image_rgb: np.ndarray) -> np.ndarray:
        """RGB görüntüyü model girişine hazırlar (ham piksel 0-255)."""
        if _HAS_CV2:
            img = cv2.resize(
                image_rgb, (self.img_size, self.img_size),
                interpolation=cv2.INTER_AREA,
            )
        else:
            img = np.array(
                Image.fromarray(image_rgb).resize(
                    (self.img_size, self.img_size), Image.BILINEAR
                )
            )
        img = np.expand_dims(img, axis=0)  # (1, H, W, 3)
        if self.input_is_uint8:
            return np.clip(img, 0, 255).astype(np.uint8)
        return img.astype(np.float32)

    def predict(self, image_rgb: np.ndarray) -> Tuple[str, float, np.ndarray]:
        """Tahmin: (etiket, güven, tüm_skorlar)."""
        x = self._preprocess(image_rgb)
        self.interpreter.set_tensor(
            self.input_details[0]["index"], x
        )
        self.interpreter.invoke()
        out = self.interpreter.get_tensor(self.output_details[0]["index"])
        scores = np.asarray(out).flatten()
        # Quantized modellerde çıkış ham int8 olabilir; -1..1 aralığına çek
        scale, zero_point = self.output_details[0].quantization
        if scale != 0:
            scores = (scores.astype(np.float32) - zero_point) * scale
        idx = int(np.argmax(scores))
        return self.labels[idx], float(scores[idx]), scores

    def predict_file(self, image_path: str) -> Tuple[str, float, np.ndarray]:
        """Dosyadan tahmin."""
        return self.predict(load_image_rgb(image_path))

    def is_confident(self, confidence: float) -> bool:
        return confidence >= self.threshold

    def label_display(self, label: str) -> str:
        """Etiketi Türkçe gösterime çevirir."""
        return {
            "metal": "Metal",
            "cam": "Cam",
            "kagit": "Kağıt",
        }.get(label, label)