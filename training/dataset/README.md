# Eğitim Veri Seti

Bu klasör `raspi/capture_dataset.py` ile doldurulur:

```
dataset/
├── cam/     ← cam şişe, kavanoz, kırık cam fotoğrafları (200-500 adet)
├── kagit/   ← gazete, karton, ofis kağıdı, kitap fotoğrafları
└── metal/   ← aluminium kutu, konserve teneke, anahtar, tel fotoğrafları
```

## 📸 İyi Veri Seti İçin İpuçları

1. **Gerçek nesneler kullanın** — internetten indirdiğiniz stok fotoğraflar
   yerine kendi çevrenizdeki gerçek atıkları çekin
2. **Çeşitlilik:** farklı ışık (gece/gündüz/sarı ışık), farklı arka plan,
   farklı açılar (üstten, çapraz), yakın/uzak çekim
3. **Kıyaslama:** ezilmiş, kırık, paslı, etiketi sökülmüş örnekler de olsun
4. **Karma çekmeyin:** her klasörde SADECE o sınıfın nesneleri olsun
5. **Cam güvenliği:** kırık cam çekerken koruyucu eldiven kullanın veya
   camı poşet içinde çekin

## ⚖️ Sınıf Dengesi

Her sınıfta **aynı sayıda** görüntü olsun (örn. 3x300). Dengesiz veri
seti, azınlık sınıfının doğruluğunu düşürür.

## 🔄 Sonraki Adım

Veri seti hazır olunca PC'ye kopyalayıp eğitin:

```bash
cd training
python train_model.py --data dataset/ --epochs 10 --finetune-epochs 5
```