# ♻️ Akıllı Çöp Kovası — Raspberry Pi 3 + Kamera

Metal / Cam / Kağıt ayrımı yapan, görüntü işleme ile otomatik sınıflandıran çevreci çöp kovası projesi.

## 🎯 Nasıl Çalışır?

1. **Tek Hazneye Bırakma & Algılama** — Kullanıcı çöpü üstteki **tek merkezi muayene tepsisine** bırakır; PIR sensörü (HC-SR501) veya buton otomatik tetikler
2. **Görüntüleme** — Üst kemerdeki Raspberry Pi Kamera Modülü v2/v3 tam üstten fotoğraf çeker
3. **Sınıflandırma** — MobileNetV2 ile eğitilmiş TensorFlow Lite modeli görüntüyü analiz eder
   (`metal` / `cam` / `kagit` — %85-95 doğruluk hedefi)
4. **Tam Otomatik Servo Yönlendirme (İnsan Müdahalesiz)** — **Pan servosu (MG996R CH0)** döner kuleyi ve oluğu ilgili bölmeye çevirir (`30°` Metal / `90°` Cam / `150°` Kağıt), ardından **Tilt servosu (MG996R CH1)** tepsiyi `35°` eğerek çöpü hedef kutuya kendisi kaydırır
5. **Kayıt** — Her atık loglanır (CSV); ultrasonik sensör doluluk oranını izler

## 🧰 Donanım Listesi

| Parça | Adet | Görev |
|---|---|---|
| Raspberry Pi 3 (B/B+) | 1 | Beyin — görüntü işleme + kontrol |
| Raspberry Pi Kamera Modülü (v2/v3) | 1 | Çöp görüntüsü |
| MG996R servo (metal dişli) | 2 | Pan yönlendirme (CH0: 30°/90°/150°) + Tilt boşaltma (CH1: 90°→35°) |
| HC-SR04 ultrasonik sensör | 1 (ops.) | Kova doluluk ölçümü |
| PIR sensör (HC-SR501) veya buton | 1 | Çöp algılama tetikleyicisi |
| PCA9685 servo sürücü (I2C) | 1 (önerilen) | Kararlı servo PWM üretimi |
| 5V 4A güç kaynağı | 1 | Servolar + Pi (aynı GND!) |
| 3 kutu + mekanik kapak sistemi | 1 | Fiziksel ayrıştırma |

Detaylı bağlantı şeması: [`docs/BAGLANTI.md`](docs/BAGLANTI.md) | Malzeme listesi: [`electronics/BOM.csv`](electronics/BOM.csv)

## 📐 3D CAD Modeli & Devre Şeması

### 3D Montaj Görünümü (STEP / STL — Tam Otomatik Pan-Tilt Yönlendirme, Çakışma Sıfır)

![Akıllı Çöp Kovası 3D CAD Görünümü](cad/akilli_cop_kovasi_views.png)

- **Parametrik 3D CAD Kaynağı:** [`cad/akilli_cop_kovasi_3d.py`](cad/akilli_cop_kovasi_3d.py) (Build123d / OpenCASCADE)
- **ISO-10303 STEP Montajı:** [`cad/akilli_cop_kovasi.step`](cad/akilli_cop_kovasi.step) (406 × 466 × 486 mm, renkli katı montaj, B-Rep & çakışma doğrulamalı)
- **3D Baskı / Mesh STL:** [`cad/akilli_cop_kovasi.stl`](cad/akilli_cop_kovasi.stl)
- **Çeyrek Kesit Görünümü:** [`cad/akilli_cop_kovasi_section_views.png`](cad/akilli_cop_kovasi_section_views.png)

### Elektronik Devre ve Bağlantı Şeması

![Akıllı Çöp Kovası Devre ve Bağlantı Şeması](electronics/devre_semasi.png)

- **Vektör Şema (SVG):** [`electronics/devre_semasi.svg`](electronics/devre_semasi.svg)
- **2D CAD Teknik Şema (DXF):** [`electronics/devre_semasi.dxf`](electronics/devre_semasi.dxf)
- **Özel Güç & Seviye Dönüştürücü Kartı (KiCad PCB):** [`electronics/guc_ve_seviye_karti.kicad_pcb`](electronics/guc_ve_seviye_karti.kicad_pcb)
- **Malzeme Listesi (BOM):** [`electronics/BOM.csv`](electronics/BOM.csv)

## 📁 Proje Yapısı

```
akilli-cop-kovasi/
├── README.md                  ← bu dosya
├── cad/                       ← 3D CAD modelleri (STEP, STL, PNG renderlar)
│   ├── akilli_cop_kovasi_3d.py
│   ├── akilli_cop_kovasi.step
│   ├── akilli_cop_kovasi.stl
│   ├── akilli_cop_kovasi_views.png
│   └── akilli_cop_kovasi_section_views.png
├── electronics/               ← Devre şemaları, KiCad PCB ve BOM
│   ├── devre_semasi.svg
│   ├── devre_semasi.png
│   ├── devre_semasi.dxf
│   ├── guc_ve_seviye_karti.kicad_pcb
│   ├── generate_schematics.py
│   └── BOM.csv
├── docs/BAGLANTI.md           ← devre bağlantıları
├── raspi/                     ← Raspberry Pi'de çalışan kod
│   ├── main.py                ← ANA UYGULAMA (algıla → sınıflandır → ayrıştır)
│   ├── classifier.py          ← TFLite model sınıflandırıcı
│   ├── servo_control.py       ← Servo kontrol (GPIO / PCA9685 / mock)
│   ├── camera.py              ← Kamera soyutlaması (picamera2 / picamera / OpenCV)
│   ├── fill_sensor.py         ← HC-SR04 doluluk sensörü
│   ├── capture_dataset.py     ← Eğitim verisi toplama aracı (Pi üzerinde)
│   ├── config.yaml            ← Tüm ayarlar tek dosyada
│   ├── setup_pi.sh            ← Otomatik kurulum betiği
│   └── model/                 ← Eğitilen .tflite modelleri buraya kopyalanır

├── training/                  ← PC'de çalışan eğitim hattı
│   ├── train_model.py         ← MobileNetV2 transfer öğrenme eğitimi
│   ├── convert_tflite.py      ← .h5 → .tflite (float32 + int8) dönüşümü
│   └── dataset/               ← metal/ cam/ kagit/ klasörleri (kendiniz doldurursunuz)
└── simulation/
    └── simulate.py            ← PC'de donanumsuz tam pipeline simülasyonu
```

## 🚀 Hızlı Başlangıç

### Adım 0 — Simülasyon (PC'de, donanım gerekmez)

Önce tüm pipeline'ı PC'de test edin:

```bash
cd simulation
pip install numpy pillow
python simulate.py --images test_gorselleri/ --no-model   # model olmadan demo
python simulate.py --images test_gorselleri/              # eğitilen modelle
```

### Adım 1 — Raspberry Pi kurulumu

```bash
cd raspi
chmod +x setup_pi.sh
./setup_pi.sh
```

### Adım 2 — Eğitim verisi toplayın (Pi üzerinde)

Her sınıf için **200-500 fotoğraf** çekin (çeşitli ışık/açı/arka plan):

```bash
cd raspi
python capture_dataset.py --label metal --count 200
python capture_dataset.py --label cam   --count 200
python capture_dataset.py --label kagit --count 200
```

Toplanan `training/dataset/` klasörünü PC'ye kopyalayın.

### Adım 3 — Modeli eğitin (PC'de veya Google Colab'da)

```bash
cd training
pip install -r ../requirements-training.txt
python train_model.py --data dataset/ --epochs 10 --finetune-epochs 5
```

> 💡 **Colab ipucu:** GPU kullanmak için Colab ücretsiz GPU'su idealdir.

### Adım 4 — TFLite'a dönüştürün ve Pi'ye kurun

```bash
python convert_tflite.py --h5 output/cop_kovasi_modeli.h5 --data dataset/
# Çıktı: ../raspi/model/ içine float32 + int8 modeller ve labels.txt kopyalanır
```

### Adım 5 — Çalıştırın!

```bash
cd raspi
python main.py                        # normal çalışma
python main.py --test-image foto.jpg  # tek görüntüyle test
```

## ⚙️ Yapılandırma (`raspi/config.yaml`)

Tüm ayarlar tek dosyada:

| Ayar | Seçenekler | Açıklama |
|---|---|---|
| `trigger.mode` | `button` / `pir` / `manual` / `continuous` | Çöp algılama yöntemi |
| `servo.backend` | `gpio` / `pca9685` / `mock` | Servo sürüş yöntemi |
| `camera.backend` | `picamera2` / `picamera` / `opencv` | Kamera kaynağı |
| `model.threshold` | 0.0-1.0 | Minimum güven eşişi (altında: kapağı açma, logla) |
| `fill_sensor.enabled` | true/false | Ultrasonik doluluk takibi |

## 🧠 Model Mimarisi

- **Taban ağ:** MobileNetV2 (alpha=0.35, ImageNet ağırlıkları) — Pi 3'te ~100-300ms/tahmin
- **İki aşamalı eğitim:** önce sadece sınıflandırma başı (donmuş taban), sonra son
  30 katmanın ince ayarı (düşük öğrenme oranı)
- **Veri artırma:** yatay çevirme, rotasyon ±20°, parlaklık/kontrast
- **Çıktı:** `float32` (doğrulama) + `int8` quantized (Pi'de hızlı çalışma)

## 🗂️ Sınıf İsimleri

Klasör adı = model etiketi = servo anahtarı (alfabetik sırada):

| Klasör | Etiket | Gösterim |
|---|---|---|
| `cam/` | cam | Cam |
| `kagit/` | kagit | Kağıt |
| `metal/` | metal | Metal |

> ⚠️ `image_dataset_from_directory` klasörleri **alfabetik** sıralar;
> `labels.txt` bu sırayı takip eder. Yeni sınıf eklerseniz sıraya dikkat edin!

## 🔧 Sorun Giderme

| Belirti | Çözüm |
|---|---|
| `tflite_runtime` kurulamıyor | `pip install tflite-runtime` (Pi ARM wheels). Olmazsa `classifier.py` otomatik `tensorflow.lite`'a düşer |
| Servo titriyor | Ayrı 5V güç kullanın, ortak GND bağlayın, PCA9685'e geçin |
| Kamera bulunamıyor | `sudo raspi-config` → Interface Options → Camera etkinleştirin, reboot |
| Düşük doğruluk | Sınıf başına 300+ görüntü, gerçek nesneler, çeşitli ışık; veriyi artırın |
| Yavaş tahmin | `int8` modeli kullanın (`model.tflite_path`), 224px yerine düşük çözünürlüklü giriş |

## 🌍 Çevre Katkısı

Bu proje atıkların kaynak ayrımını otomatikleştirerek:
- Geri dönüşüm oranını artırır
- Yanlış ayrım kaynaklı geri dönüşüm kaybını önler
- Doluluk verisiyle toplama optimizasyonuna olanak sağlar

---
**Lisans:** MIT — eğitim amaçlı serbestçe kullanın, geliştirin. ♻️