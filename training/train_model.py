"""MobileNetV2 transfer öğrenme ile 3 sınıflı çöp modeli eğitimi.

Kullanım (PC veya Google Colab):
    python train_model.py --data dataset/ --epochs 10 --finetune-epochs 5

Beklenen veri seti yapısı (klasör adları = sınıf adları):
    dataset/
    ├── cam/      (*.jpg, *.png ...)
    ├── kagit/
    └── metal/

Çıktı:
    output/cop_kovasi_modeli.h5   (Keras modeli — float32)
    output/labels.txt             (sınıf etiketleri, alfabetik sıra)

Not: Model, ham piksel (0-255) girişini kendi içinde -1..1'e ölçekler
(Rescaling katmanı) — bu sayede TFLite'a dönüştürünce Pi tarafında
önbelirme gerekmez.
"""

from __future__ import annotations

import argparse
import os

import tensorflow as tf
from tensorflow import keras
from tensorflow.keras import layers

IMG_SIZE = 224
BATCH_SIZE = 32
SEED = 42
LABELS_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "output", "labels.txt")


def augment(image, label):
    """Eğitim sırasında veri artırma (tf.data içinde, model dışında)."""
    image = tf.image.random_flip_left_right(image)
    image = tf.image.rot90(image, k=tf.random.uniform([], 0, 4, dtype=tf.int32))
    image = tf.image.random_brightness(image, max_delta=0.2)
    image = tf.image.random_contrast(image, lower=0.8, upper=1.2)
    image = tf.clip_by_value(image, 0, 255)
    return image, label


def load_datasets(data_dir: str, val_split: float):
    train_ds = tf.keras.utils.image_dataset_from_directory(
        data_dir,
        validation_split=val_split,
        subset="training",
        seed=SEED,
        image_size=(IMG_SIZE, IMG_SIZE),
        batch_size=BATCH_SIZE,
        label_mode="categorical",
    )
    val_ds = tf.keras.utils.image_dataset_from_directory(
        data_dir,
        validation_split=val_split,
        subset="validation",
        seed=SEED,
        image_size=(IMG_SIZE, IMG_SIZE),
        batch_size=BATCH_SIZE,
        label_mode="categorical",
    )
    class_names = train_ds.class_names  # alfabetik: cam, kagit, metal
    print(f"[VERİ] Sınıflar (alfabetik): {class_names}")

    AUTOTUNE = tf.data.AUTOTUNE
    train_ds = train_ds.map(augment, num_parallel_calls=AUTOTUNE)
    train_ds = train_ds.shuffle(1000, seed=SEED).prefetch(AUTOTUNE)
    val_ds = val_ds.prefetch(AUTOTUNE)
    return train_ds, val_ds, class_names


def build_model(num_classes: int) -> keras.Model:
    """Temiz grafik: Rescaling + MobileNetV2 + sınıflandırma başı.

    Randomness katmanları modelin İÇİNDE değil, tf.data pipeline'ında
    uygulanır — böylece TFLite dönüşümü sorunsuz olur.
    """
    inputs = keras.Input(shape=(IMG_SIZE, IMG_SIZE, 3), name="giris_piksel_0_255")
    x = layers.Rescaling(1.0 / 127.5, offset=-1, name="mobilnet_onbelleme")(inputs)

    base = keras.applications.MobileNetV2(
        input_shape=(IMG_SIZE, IMG_SIZE, 3),
        include_top=False,
        weights="imagenet",
        alpha=0.35,  # Pi 3 için hafif varyant
    )
    base.trainable = False  # Aşama 1: taban donuk
    x = base(x, training=False)

    x = layers.GlobalAveragePooling2D()(x)
    x = layers.Dense(128, activation="relu")(x)
    x = layers.Dropout(0.3)(x)
    outputs = layers.Dense(num_classes, activation="softmax", name="siniflar")(x)

    return keras.Model(inputs, outputs, name="cop_kovasi_mobilenetv2")


def train(args):
    os.makedirs(os.path.dirname(LABELS_PATH), exist_ok=True)
    train_ds, val_ds, class_names = load_datasets(args.data, args.val_split)

    # labels.txt: model çıkış sırası = alfabetik klasör sırası
    with open(LABELS_PATH, "w", encoding="utf-8") as f:
        f.write("\n".join(class_names) + "\n")
    print(f"[ETİKET] Kaydedildi: {LABELS_PATH}")

    model = build_model(len(class_names))
    model.summary()

    # ---- Aşama 1: sadece baş katmanlar (taban donuk) ----
    model.compile(
        optimizer=keras.optimizers.Adam(1e-3),
        loss="categorical_crossentropy",
        metrics=["accuracy"],
    )
    print(f"\n{'='*60}\nAŞAMA 1: Sınıflandırma başı eğitimi ({args.epochs} epoch)\n{'='*60}")
    model.fit(train_ds, validation_data=val_ds, epochs=args.epochs)

    # ---- Aşama 2: ince ayar (son 30 katman çözülmüş) ----
    if args.finetune_epochs > 0:
        base = model.get_layer("mobilenetv2_1.00_224")  # MobileNetV2 katman adı
        # Alternatif isim kontrolü:
        for layer in model.layers:
            if "mobilenet" in layer.name.lower():
                base = layer
                break
        base.trainable = True
        for layer in base.layers[:-30]:
            layer.trainable = False
        model.compile(
            optimizer=keras.optimizers.Adam(1e-5),  # düşük LR — ağırlıkları bozma
            loss="categorical_crossentropy",
            metrics=["accuracy"],
        )
        print(f"\n{'='*60}\nAŞAMA 2: İnce ayar ({args.finetune_epochs} epoch, LR=1e-5)\n{'='*60}")
        model.fit(train_ds, validation_data=val_ds, epochs=args.finetune_epochs)

    # ---- Kaydet ----
    out_path = args.output
    model.save(out_path)
    print(f"\n[KAYIT] Model: {out_path}")
    print(f"[KAYIT] Etiketler: {LABELS_PATH}")
    print("\nSonraki adım: python convert_tflite.py "
          f"--h5 {out_path} --data {args.data}")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Çöp modeli eğitimi")
    p.add_argument("--data", default="dataset/", help="Veri seti klasörü")
    p.add_argument("--epochs", type=int, default=10, help="Aşama 1 epoch sayısı")
    p.add_argument("--finetune-epochs", type=int, default=5, help="Aşama 2 epoch sayısı")
    p.add_argument("--val-split", type=float, default=0.2, help="Doğrulama oranı")
    p.add_argument("--output", default="output/cop_kovasi_modeli.h5")
    train(p.parse_args())