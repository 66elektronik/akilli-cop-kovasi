# Akıllı atık kutusu V3

**164 × 174 mm giriş · çift kanat · rulmanlı döner tabla · üç çıkarılabilir kutu**

Bu sürümde hazne tek ve sabit. Kamera sınıflandırdıktan sonra ilgili kutu tepsinin altına gelir. Dört ışın geçişi izler. Prototip henüz fiziksel olarak sınanmadı. Yerel fotoğraflarla model eğitimi ve servo ayarı gerekiyor.

![Açık giriş ve düşüş anı](V3.png)

| İndir | İçerik |
|---|---|
| **[AkilliKova-V3.zip](AkilliKova-V3.zip?raw=true)** | Tüm V3 kaynakları, baskı parçaları, kesim dosyaları, montaj, kılavuz ve testler |
| [V3-Kurulum.md](V3-Kurulum.md) | Malzeme, ölçüler, kablo düzeni ve yazılım kurulumu |
| [V3-3D.html](V3-3D.html?raw=true) | Çevrimdışı hareketli görünüm. İndirdikten sonra tarayıcıda açın |
| [V3-Baski.zip](V3-Baski.zip?raw=true) | 53 ayrı STL ve STEP, adet tablosu, 7 levha için DXF ve STEP |
| [V3-Kaynak.zip](V3-Kaynak.zip?raw=true) | Raspberry Pi, model eğitimi, CAD üretimi, testler ve ayarlar |
| [V3.step](V3.step?raw=true) · [DROP.step](DROP.step?raw=true) · [ELECTRONICS.step](ELECTRONICS.step?raw=true) | Montaj, açık kanat kesiti, elektronik yerleşim |
| [V3-Devre.svg](V3-Devre.svg) | Bağlantı şeması |
| [V3-Test.json](V3-Test.json) | CAD denetimi kapsamı |

V3 yazılımı için arşivi açın ve V3 klasöründe çalışın. Ana giriş **pi/main.py**. Eski raspi, training, cad ve simulation klasörleri önceki sürüme aittir.

<details>
<summary>Eski V2 ve V1 projeleri • arşiv</summary>


# V2 • [Yeni mekanizma ve kurulum](KURULUM-V2.md)
[V2 paketini indir](AkilliKova-V2.zip?raw=true) • Arşivi çıkartın. V2 için v2/sorter.py kullanın. Aşağıdaki eski V1 bağlantıları ve açıları V2 ile uyumsuzdur.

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

Detaylı bağlantı şeması: [`docs/BAGLANTI.md`](docs/BAGLANTI.md) | 3D Baskı & Kablo Kanalı Montaj Rehberi: [`docs/3D_BASKI_VE_MONTAJ_REHBERI.md`](docs/3D_BASKI_VE_MONTAJ_REHBERI.md) | Malzeme listesi: [`electronics/BOM.csv`](electronics/BOM.csv)

## 📐 3D CAD Modeli, Çalışan Düşürme Mekaniği, 3D Baskı Parçaları & Devre Şeması

### 1. Tam Kapalı 3D Montaj Görünümü (Tek Giriş Pencereli + Çıkarılabilir 3 Çekmece Kutu)

![Akıllı Çöp Kovası 3D CAD Görünümü](cad/akilli_cop_kovasi_views.png)

- **Tam Montaj STEP (Kapalı Bekleme Konumu):** [`cad/akilli_cop_kovasi.step`](cad/akilli_cop_kovasi.step) (`316 × 348 × 450 mm`, 19 renkli katı parça, **0.0 mm³ çakışma**)
- **Tam Montaj STL:** [`cad/akilli_cop_kovasi.stl`](cad/akilli_cop_kovasi.stl)
- **Parametrik Build123d Kaynak Kodu:** [`cad/akilli_cop_kovasi_3d.py`](cad/akilli_cop_kovasi_3d.py)

### 2. Aktif Düşürme & Yönlendirme Mekaniği Kesit Görünümü (`Tilt = 65°` + `Pan = -65° Metal`)

![Aktif Düşürme ve Yönlendirme Kesiti](cad/akilli_cop_kovasi_bosaltma_ani_section_views.png)

- **Kablo Dolanmasız Sabit Çift Servo Mimarisi:** Hem **Pan servosu (`CH0`)** hem **Tilt/Düşürme servosu (`CH1`)** sabit yuvalardadır; kablolar gövde içine entegre **gizli halka kablo galerisi, arka dikey kablo bacası (`26×14 mm`) ve alt omurga tünelinden (`18×20 mm`)** doğrudan arka elektronik kutusuna geçer.
- **Aktif Boşaltma Anı STEP & STL:** [`cad/akilli_cop_kovasi_bosaltma_ani.step`](cad/akilli_cop_kovasi_bosaltma_ani.step) | [`cad/akilli_cop_kovasi_bosaltma_ani.stl`](cad/akilli_cop_kovasi_bosaltma_ani.stl)

### 3. 3D Yazıcı İçin Tek Tek Parçalar (`cad/parcalar_3d_baski/` — Tümü ≤ `220 × 220 × 230 mm`)

![3D Baskı 10 Ayrı Parça Kataloğu](cad/parcalar_3d_baski/parca_katalogu.png)

Standart ev tipi 3D yazıcılarda (Ender-3, Bambu Lab, Prusa, Creality K1 vb.) doğrudan basılmaya hazır **10 ayrı modüler parça** (hem `.stl` hem `.step`):

| # | Parça | 3D Baskı `.STL` | CAD `.STEP` |
|---|---|---|---|
| **01** | Merkez Taban, Pan Servo Sütunu & Alt Kablo Tüneli | [`.stl`](cad/parcalar_3d_baski/01_merkez_taban_ve_kablo_omurgasi.stl) | [`.step`](cad/parcalar_3d_baski/01_merkez_taban_ve_kablo_omurgasi.step) |
| **02** | Çıkarılabilir Metal Çekmece Kutusu (Sol) | [`.stl`](cad/parcalar_3d_baski/02_cikabilir_kutu_metal_sol.stl) | [`.step`](cad/parcalar_3d_baski/02_cikabilir_kutu_metal_sol.step) |
| **03** | Çıkarılabilir Cam Çekmece Kutusu (Orta) | [`.stl`](cad/parcalar_3d_baski/03_cikabilir_kutu_cam_orta.stl) | [`.step`](cad/parcalar_3d_baski/03_cikabilir_kutu_cam_orta.step) |
| **04** | Çıkarılabilir Kağıt Çekmece Kutusu (Sağ) | [`.stl`](cad/parcalar_3d_baski/04_cikabilir_kutu_kagit_sag.stl) | [`.step`](cad/parcalar_3d_baski/04_cikabilir_kutu_kagit_sag.step) |
| **05** | Döner Yakalama Hunisi & 38° Yönlendirme Oluğu | [`.stl`](cad/parcalar_3d_baski/05_doner_yonlendirme_olugu.stl) | [`.step`](cad/parcalar_3d_baski/05_doner_yonlendirme_olugu.step) |
| **06** | Tek Giriş Pencereli Kapalı Kule & Arka Kablo Bacası | [`.stl`](cad/parcalar_3d_baski/06_ust_kapali_ayristirma_kulesi.stl) | [`.step`](cad/parcalar_3d_baski/06_ust_kapali_ayristirma_kulesi.step) |
| **07** | Tam Kapalı Üst Kamera Kapağı & CSI Kablo Kanalı | [`.stl`](cad/parcalar_3d_baski/07_ust_kamera_kapagi.stl) | [`.step`](cad/parcalar_3d_baski/07_ust_kamera_kapagi.step) |
| **08** | Merkez-Milli Ø117 mm Düşürme Klapesi (Tilt Tabla) | [`.stl`](cad/parcalar_3d_baski/08_dusurme_klapesi_tilt_tabla.stl) | [`.step`](cad/parcalar_3d_baski/08_dusurme_klapesi_tilt_tabla.step) |
| **09** | Arka Elektronik Kutusu (Standoff'lu & Çift Kablo Portlu) | [`.stl`](cad/parcalar_3d_baski/09_arka_elektronik_kutusu.stl) | [`.step`](cad/parcalar_3d_baski/09_arka_elektronik_kutusu.step) |
| **10** | Elektronik Kutusu Arka Servis Kapağı | [`.stl`](cad/parcalar_3d_baski/10_elektronik_kutusu_kapagi.stl) | [`.step`](cad/parcalar_3d_baski/10_elektronik_kutusu_kapagi.step) |

Detaylı dilimleyici ayarları, kablo geçirme sırası ve montaj adımları: [`docs/3D_BASKI_VE_MONTAJ_REHBERI.md`](docs/3D_BASKI_VE_MONTAJ_REHBERI.md)

### 4. Elektronik Devre ve Bağlantı Şeması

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


</details>
