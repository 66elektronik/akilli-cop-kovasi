"""Eğitilen .h5 modelini Raspberry Pi için .tflite formatına dönüştürür.

İki çıktı üretir:
  1. float32 model  — doğrulama/karşılaştırma için
  2. int8 quantized — Pi 3'te hızlı çalışma için (ÖNERİLEN)

Representative dataset olarak eğitim verisinden ham görüntüler kullanılır;
bu sayede int8 model de ham piksel (0-255 uint8) giriş bekler ve
classifier.py ile birebir uyumludur.

Kullanım:
    python convert_tflite.py --h5 output/cop_kovasi_modeli.h5 --data dataset/
"""

from __future__ import annotations

import argparse
import glob
import os
import shutil

import numpy as np
import tensorflow as tf

IMG_SIZE = 224
HERE = os.path.dirname(os.path.abspath(__file__))
RASPI_MODEL_DIR = os.path.join(HERE, "..", "raspi", "model")


def representative_dataset(data_dir: str, num_samples: int = 100):
    """Quantization için representative dataset (ham uint8 görüntüler)."""
    paths = []
    for ext in ("*.jpg", "*.jpeg", "*.png", "*.bmp"):
        paths.extend(glob.glob(os.path.join(data_dir, "**", ext), recursive=True))
    if not paths:
        raise FileNotFoundError(f"{data_dir} içinde görüntü bulunamadı!")
    paths = paths[:num_samples]
    print(f"[QUANT] {len(paths)} görüntüyle representative dataset hazırlanıyor...")

    def gen():
        for p in paths:
            img = tf.io.read_file(p)
            img = tf.image.decode_image(img, channels=3, expand_animations=False)
            img = tf.image.resize(img, [IMG_SIZE, IMG_SIZE])
            img = tf.cast(img, tf.uint8)  # ham 0-255 — model içerde ölçekler
            yield [img]

    return gen


def main():
    p = argparse.ArgumentParser(description="H5 → TFLite dönüşümü")
    p.add_argument("--h5", required=True, help="Eğitilen Keras modeli (.h5)")
    p.add_argument("--data", required=True, help="Veri seti klasörü (quantization için)")
    p.add_argument("--quant-samples", type=int, default=100)
    args = p.parse_args()

    os.makedirs(RASPI_MODEL_DIR, exist_ok=True)

    print(f"[YÜKLE] {args.h5}")
    model = tf.keras.models.load_model(args.h5)

    # ---- 1) float32 TFLite ----
    print("[DÖNÜŞTÜR] float32 model...")
    converter = tf.lite.TFLiteConverter.from_keras_model(model)
    float_tflite = converter.convert()
    float_path = os.path.join(RASPI_MODEL_DIR, "cop_kovasi_modeli_float32.tflite")
    with open(float_path, "wb") as f:
        f.write(float_tflite)
    print(f"[KAYIT] {float_path} ({len(float_tflite)/1024:.0f} KB)")

    # ---- 2) int8 quantized ----
    print("[DÖNÜŞTÜR] int8 quantized model...")
    converter = tf.lite.TFLiteConverter.from_keras_model(model)
    converter.optimizations = [tf.lite.Optimize.DEFAULT]
    converter.representative_dataset = representative_dataset(args.data, args.quant_samples)
    converter.target_spec.supported_ops = [tf.lite.OpsSet.TFLITE_BUILTINS_INT8]
    converter.inference_input_type = tf.uint8   # ham piksel girişi
    converter.inference_output_type = tf.float32  # kolay softmax çıkışı
    int8_tflite = converter.convert()
    int8_path = os.path.join(RASPI_MODEL_DIR, "cop_kovasi_modeli_int8.tflite")
    with open(int8_path, "wb") as f:
        f.write(int8_tflite)
    print(f"[KAYIT] {int8_path} ({len(int8_tflite)/1024:.0f} KB)")

    # ---- 3) labels.txt kopyala ----
    labels_src = os.path.join(HERE, "output", "labels.txt")
    if os.path.exists(labels_src):
        shutil.copy(labels_src, os.path.join(RASPI_MODEL_DIR, "labels.txt"))
        print(f"[KAYIT] labels.txt → {RASPI_MODEL_DIR}")
    else:
        print("[UYARI] output/labels.txt bulunamadı! train_model.py önce çalışmalı.")

    print("\n✅ Tamamlandı. Şimdi bu klasörü Raspberry Pi'deki raspi/model/ dizinine kopyalayın:")
    print(f"   scp -r '{os.path.normpath(RASPI_MODEL_DIR)}' pi@<PI_ADRESI>:~/akilli-cop-kovasi/raspi/")


if __name__ == "__main__":
    main()