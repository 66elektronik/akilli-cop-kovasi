# 🔌 Bağlantı Şeması — Akıllı Çöp Kovası

> ⚠️ **ALTIN KURAL:** Tüm güç kaynaklarının GND'si (toprağı) birlikte bağlanmalı!
> Servoları Pi'nin 5V pininden ÇALIŞTIRMAYIN — ayrı 5V 4A kaynak kullanın.

## 1. Kamera (CSI)

Raspberry Pi kamera konnektörüne esnek kablo ile takılır.
`sudo raspi-config` → `Interface Options` → `Camera` → **Enable** → reboot.

## 2. Servolar — Seçenek A: PCA9685 (ÖNERİLEN)

PCA9685 16 kanal I2C servo sürücüsü, GPIO PWM jitter'ını önler.

| PCA9685 | Raspberry Pi | Not |
|---|---|---|
| VCC | 3.3V | Mantık beslemesi |
| GND | GND | Ortak toprak |
| SDA | GPIO 2 (SDA/SDA1) | I2C veri |
| SCL | GPIO 3 (SCL/SCL1) | I2C saat |
| VOC+ | **Ayrı 5V 4A (+)** | Servo güç girişi (klemens) |
| GND | Ayrı 5V 4A (−) ve Pi GND | **Ortak toprak şart!** |

| Kanal | Servo | Görev | Açılar |
|---|---|---|---|
| CH0 | MG996R (Pan / Yönlendirme) | Döner yönlendirme kulesi + oluk | Metal: `30°` • Cam: `90°` • Kağıt: `150°` |
| CH1 | MG996R (Tilt / Boşaltma) | Merkezi çöp koyma tepsisini eğme | Yatay bekleme: `90°` → Boşaltma: `35°` |

I2C'yi etkinleştirin: `sudo raspi-config nonint do_i2c 0`
Kontrol: `i2cdetect -y 1` → `0x40` görünmeli.

## 3. Servolar — Seçenek B: Doğrudan GPIO

| Sinyal | Raspberry Pi |
|---|---|
| Metal servo turuncu/sarı | GPIO 18 (PWM0) |
| Cam servo turuncu/sarı | GPIO 19 (PWM1) — config ile değiştirilebilir |
| Kağıt servo turuncu/sarı | GPIO 26 (PWM7 — yok, tek servo için) |

> ⚠️ Doğrudan GPIO'da yazılımsal PWM titreme yapar; 3 servo için
> **PCA9685 veya PCA9685 tabanlı harici sürücü şiddetle önerilir.**
> Tek servo (sadece cam gibi ağır kapak) test edilecekse GPIO 18 kullanılabilir.

**Her servo için:**
- Kırmızı/kahve → ayrı 5V güç kaynağı (+)
- Siyah/kahverengi → GND (Pi ile ortak)
- Turuncu/sarı/beyaz → sinyal (yukarıdaki pin)

## 4. Tetikleyici — Buton (trigger.mode: button)

```
GPIO 23 ──── Buton ──── GND
```
Dahili pull-up kullanılır (config'de ayarlı), direnç gerekmez.
Butona basılınca falling-edge algılanır.

## 5. Tetikleyici — PIR Sensör HC-SR501 (trigger.mode: pir)

| HC-SR501 | Raspberry Pi |
|---|---|
| VCC | 5V (aynı güç hattından) |
| OUT | GPIO 24 |
| GND | GND |

Hareket algılandığında OUTHIGH → Pi fotoğraf çeker.

## 6. Doluluk Sensörü HC-SR04 (fill_sensor.enabled: true)

| HC-SR04 | Raspberry Pi |
|---|---|
| VCC | 5V |
| TRIG | GPIO 5 |
| ECHO | GPIO 6 ⚠️ |
| GND | GND |

> ⚠️ **ECHO pini 3.3V seviyesindedir!** 5V'tan çalışırken gerilim bölümü
> (1kΩ + 2kΩ) veya seviye dönüştürücü kullanın, yoksa Pi zarar görebilir.

Sensörü kapağın içine, kutu tabanına ~20-25 cm yükseklikten dik takın.
Doluluk % = (bin_height − ölçülen mesafe) / bin_height × 100

## 7. Güç Dağıtımı (Özet)

```
                    ┌────────── Raspberry Pi 3 ──────────┐
                    │  3.3V ── PCA9685 VCC (mantık)      │
Ayni GND hatti ═════╪═ GND ══ PCA9685 GND ══ Servolar GND ══ HC-SR04 GND
                    └─────────────────────────────────────┘
Ayrı 5V 4A (+) ═══════ PCA9685 VOC+ (servo güç klemensi)
Ayrı 5V 4A (−) ═══════ PCA9685 GND  (yukarıyla ortak)
```

## 8. Tam Otomatik Pan-Tilt Yönlendirme Mekaniği (İnsan Müdahalesiz)

```
                 📷 Pi Kamera v2 (Üst Kemer)
                          │
              ┌───────────┴───────────┐
              │  MERKEZİ ÇÖP TEPSİSİ  │  ← Kullanıcı çöpü BURAYA (tek hazneye) bırakır
              └───────────┬───────────┘
                   [Tilt Servo CH1]      (90° yatay → 35° eğik döküm)
                   [Pan  Servo CH0]      (30° Metal | 90° Cam | 150° Kağıt)
                 ╱        │        ╲
       ┌─────────┬─────────┬─────────┐
       │  METAL  │   CAM   │  KAĞIT  │   ← 3 radyal bölme (alt silindirik gövde)
       └─────────┴─────────┴─────────┘
```

- Kullanıcı hangi kutuya atacağını seçmez; çöpü üstteki **tek merkezi muayene tepsisine** bırakır.
- PIR sensör algılar → üstteki kamera fotoğraf çeker → MobileNetV2 sınıfı belirler.
- **Pan servosu (CH0)** döner kuleyi ve kaydırak oluğunu ilgili bölmeye çevirir (`30°` Metal, `90°` Cam, `150°` Kağıt).
- **Tilt servosu (CH1)** tepsiyi `35°` eğerek çöpü hedef kutuya kaydırır, ardından yatay (`90°`) ve merkez (`90°`) konumuna döner.