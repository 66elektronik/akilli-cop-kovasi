# Model Klasörü

Bu klasöre `training/convert_tflite.py` çıktısı kopyalanır:

```
model/
├── cop_kovasi_modeli_int8.tflite      ← config.yaml bunu kullanır (önerilen)
├── cop_kovasi_modeli_float32.tflite   ← doğrulama/karşılaştırma için
└── labels.txt                          ← sınıf etiketleri (alfabetik sıra)
```

PC'den kopyalama:

```bash
scp -r training/../raspi/model pi@<PI_ADRESI>:~/akilli-cop-kovasi/raspi/model
# veya ters yönde Pi'den:
scp pi@<PI_ADRESI>:~/akilli-cop-kovasi/raspi/model/* raspi/model/
```

> Model dosyaları eğitilmeden bu klasör boştur. Önce:
> 1. `raspi/capture_dataset.py` ile veri toplayın
> 2. `training/train_model.py` ile eğitin
> 3. `training/convert_tflite.py` ile dönüştürün