# 🖨️ 3D Baskı, Düşürme Mekanizması, Kablo Kanalı ve Montaj Rehberi

Bu rehber, **Akıllı Çöp Kovası** projesinin **standart ev tipi 3D yazıcılarda (`220 × 220 × 250 mm` — Ender-3, Bambu Lab A1/P1S/X1C, Prusa MK3/MK4, Creality K1 vb.)** tek tek basılıp, kabloları hiçbir yere dolanmadan tam çalışır şekilde toplanması için hazırlanmıştır.

---

## ⚙️ 1. Düşürme ve Otomatik Yönlendirme Mekaniği Nasıl Çalışır?

Sistemde **her iki servo motor da SABİT yuvalardadır** (hiçbir servo başka bir servonun üzerinde dönmez; böylece **kablo dolanması ve kopması %100 imkansızdır**):

1. **Tek Pencereden Bırakma (Üst Tamamen Kapalı):**
   - Üst tavan (`07_ust_kamera_kapagi`) ve alt çekmecelerin dış omuzları tamamen kapalıdır.
   - Kullanıcı atığı yalnızca öndeki **`108 × 74 mm` tek giriş penceresinden** içeri bırakır.
   - Atık, `Ø124 mm` dikey muayene boğazının ortasında yatay (`0°` eğim / servo `90°`) bekleyen **`08_dusurme_klapesi_tilt_tabla` (`Ø117 mm` beyaz klape)** üzerinde durur.
2. **Kamera Çekimi ve Yapay Zeka Kararı:**
   - Giriş penceresi üzerindeki **HC-SR501 PIR sensör** (veya manuel buton) tetiklenir.
   - Tam tepedeki kapalı kapak altında yer alan **Raspberry Pi Kamera Modülü v2**, `100 mm` mesafeden dikey fotoğraf çeker; MobileNetV2 TFLite modeli atığı sınıflandırır (`metal` / `cam` / `kagit`).
3. **Aşama 1 — Hedef Kutuya Nişan Alma (Servo 1 — Pan `CH0`):**
   - Alt merkez sütun içinde sabit duran **MG996R Pan Servosu (`CH0`)**, üzerindeki **`05_doner_yonlendirme_olugu`** parçasını ilgili çekmece kutusunun iç ağzına çevirir:
     - **Metal (Sol Çekmece):** `30°` (`-65°` radyal açı)
     - **Cam (Ön-Orta Çekmece):** `90°` (`0°` radyal açı)
     - **Kağıt (Sağ Çekmece):** `150°` (`+65°` radyal açı)
4. **Aşama 2 — Düşürme ve Kaydırma (Servo 2 — Tilt `CH1`):**
   - Üst kulenin sağ yan yuvasında sabit duran **MG996R Tilt Servosu (`CH1`)**, düşürme klapesini merkez yatay ekseni etrafında **`65°` eğer (`90° → 25°`)**.
   - Klapenin arka kenarındaki **`8 mm` yüksekliğindeki itici rampa kaburgası** yukarı kalkarak düz kağıt veya hafif kapakların bile takılmadan kaymasını sağlar.
   - Atık dikey boğazdan hemen alttaki **`Ø126 mm` yakalama hunisine** düşer ve **`38°` dik eğimli, yüksek yan korkuluklu oluktan** doğrudan ilgili çekmece kutusunun içine kayar.
5. **Çekmece Boşaltma:**
   - `02_cikabilir_kutu_metal_sol`, `03_cikabilir_kutu_cam_orta` ve `04_cikabilir_kutu_kagit_sag` parçaları ön tutamaklarından tutularak çekmece gibi dışarı çekilip boşaltılır.

---

## 📦 2. Tek Tek 3D Baskı Parça Listesi (`cad/parcalar_3d_baski/`)

Tüm parçalar `X=0, Y=0` merkezli ve tabanı `Z=0` düzlemine tam oturmuş şekilde hem **`.stl`** (dilimleyici için) hem **`.step`** (CAD düzenleme için) olarak dışa aktarılmıştır:

| # | Dosya Adı (`.stl` & `.step`) | Ölçüler (X × Y × Z mm) | Önerilen Doluluk | Destek (Support) | Açıklama |
|---|---|---|---|---|---|
| **01** | `01_merkez_taban_ve_kablo_omurgasi` | `203 × 204 × 208` | %20 Gyroid | Gerekmez (veya sadece tünel tavanı için `Touching Buildplate`) | Merkez Pan servo kaidesi, 4 kılavuz kolon ve alt kablo tüneli |
| **02** | `02_cikabilir_kutu_metal_sol` | `121 × 131 × 204` | %15 Grid | Gerekmez | Sol çıkarılabilir Metal çekmece kutusu (üst omuz kapalı) |
| **03** | `03_cikabilir_kutu_cam_orta` | `144 × 111 × 204` | %15 Grid | Gerekmez | Orta çıkarılabilir Cam çekmece kutusu (üst omuz kapalı) |
| **04** | `04_cikabilir_kutu_kagit_sag` | `121 × 131 × 204` | %15 Grid | Gerekmez | Sağ çıkarılabilir Kağıt çekmece kutusu (üst omuz kapalı) |
| **05** | `05_doner_yonlendirme_olugu` | `126 × 138 × 71` | %20 Gyroid | `Touching Buildplate` (38° oluk altı) | Pan servosuna takılan yakalama hunisi ve 38° dik kaydırak oluk |
| **06** | `06_ust_kapali_ayristirma_kulesi` | `216 × 220 × 226` | %18 Gyroid | `Touching Buildplate` (pencere ve servo yuvası üst köprüsü) | Tek giriş pencereli kapalı kule, Tilt servo podu, iç kablo galerisi ve arka kablo bacası |
| **07** | `07_ust_kamera_kapagi` | `204 × 218 × 24` | %20 Grid | **Ters çevirip (`180° X`) basın -> Sıfır destek!** | Tam kapalı üst tavan, Pi Kamera v2 yuvası ve CSI şerit kablo kanalı |
| **08** | `08_dusurme_klapesi_tilt_tabla` | `130 × 117 × 16` | %25 Grid | Az miktar (alt mil çıkıntısı için) | Merkez-milli Ø117 mm düşürme klapesi + arka itici kaburga (Beyaz filament önerilir!) |
| **09** | `09_arka_elektronik_kutusu` | `184 × 64 × 188` | %20 Grid | Sırt üstü (`-90° X`) yatırılarak sıfır destekle basılır! | RPi 3, PCA9685 ve Güç Kartı standoff'lu, hizalı çift kablo portlu kutu |
| **10** | `10_elektronik_kutusu_kapagi` | `184 × 4 × 188` | %20 Grid | Yatay (`90° X`) sıfır destek! | Arka elektronik kutusu servis kapağı |

### Önerilen Dilimleyici (Slicer) Ayarları
- **Malzeme:** PLA+ veya PETG (`08_dusurme_klapesi_tilt_tabla` için kamera kontrastını artırmak adına **Mat Beyaz PLA** önerilir)
- **Nozzle / Katman:** `0.4 mm` nozzle, `0.20 mm` veya `0.24 mm` katman yüksekliği
- **Duvar Sayısı (Wall Loops):** `3` duvar (`1.2 mm` kabuk rijitliği)

---

## 🔌 3. Gizli Kablo Kanalları ve Kablolama Yolu

Tasarımda dışarıdan sarkan hiçbir kablo yoktur; tüm kablolar gövde içine modellenmiş **2 ana kablo otobanından** geçerek doğrudan arka elektronik kutusuna (`09_arka_elektronik_kutusu`) ulaşır:

### Yol A — Üst Kablo Otobanı (`Arka Dikey Kablo Bacası: 26 × 14 mm`)
1. **Pi Kamera CSI Şerit Kablosu (30 cm uzun versiyon önerilir):**
   - `07_ust_kamera_kapagi` altındaki **`24 × 6 mm` gizli tavan kanalından** arkaya ilerler → doğrudan `06_ust_kapali_ayristirma_kulesi` arkasındaki **`26 × 14 mm` dikey kablo bacasından** aşağı iner → `09_arka_elektronik_kutusu`'nun **Üst Kablo Portundan (`Z = 206..222 mm`)** içeri girip Raspberry Pi 3 CSI soketine takılır.
2. **Tilt / Düşürme Servosu (`MG996R CH1`) Kablosu:**
   - Sağ yan servo podundan çıkar → kule duvarının içine gizlenmiş **`R = 76..92 mm` çeyrek çember halka kablo galerisinden** arkaya döner → dikey kablo bacasından elektronik kutusunun üst portuna iner → PCA9685 `CH1` pinine takılır.
3. **HC-SR501 PIR Sensör & Manuel Buton Kabloları:**
   - Ön üst kaidelerdeki **`6 × 6 mm` iç geçiş deliklerinden** üst çember içinden arkaya dolanarak dikey kablo bacasından elektronik kutusuna iner → RPi `GPIO24` (PIR) ve `GPIO23` (Buton) pinlerine bağlanır.
4. **HC-SR04 Ultrasonik Sensör Kablosu (4 damar):**
   - Kule iç alt rafından (`Y = -85 mm`) yan iç duvar boyunca arkadaki dikey kablo bacasına geçer → elektronik kutusundaki `1kΩ / 2kΩ` gerilim bölücü kartına ve `GPIO5` / `GPIO6` pinlerine bağlanır.

### Yol B — Alt Kablo Otobanı (`Arka Omurga Tüneli: 18 × 20 mm`)
1. **Pan / Yönlendirme Servosu (`MG996R CH0`) Kablosu:**
   - `01_merkez_taban_ve_kablo_omurgasi` merkez sütunundaki servo yuvasının tabanından dikey iniş kanalına (`16 × 18 mm`) iner → arka omurga içindeki **`18 × 20 mm` yatay tünelden** (`Z = 46..66 mm`) geçerek doğrudan `09_arka_elektronik_kutusu`'nun **Alt Kablo Portundan (`Z = 46..66 mm`)** içeri girer → PCA9685 `CH0` pinine takılır.

---

## 🛠️ 4. Adım Adım Mekanik Montaj Sırası

1. **Alt Şasi ve Pan Servosu:** `MG996R (CH0)` kablosunu `01_merkez_taban_ve_kablo_omurgasi` merkez yuvasından alt tünele sarkıtıp arkadan çıkarın; servoyu M3 vidalarla yuvaya sabitleyin.
2. **Döner Oluk:** Pan servosunu yazılımla `90°` merkez açıya alın; `05_doner_yonlendirme_olugu` parçasını ön (`-Y`, Cam bölmesi) yönüne bakacak şekilde servo yıldız dişlisine (horn) oturtup merkez vidasını sıkın.
3. **Düşürme Klapesi ve Tilt Servosu:** `08_dusurme_klapesi_tilt_tabla` parçasının sol `Ø8 mm` pimini `06_ust_kapali_ayristirma_kulesi` içindeki sol yatak deliğine geçirin. Sağ taraftan `MG996R (CH1)` servosunu (`90°` yatay konumdayken) sağ yuvadan klapenin sağ soketine geçirip sabitleyin; kablosunu iç halka galeriden arka bacaya sürün.
4. **Sensörler ve Üst Kule Birleştirme:** PIR, Buton ve HC-SR04 sensörlerini yuvalarına takıp kablolarını arka bacadan çıkarın. `06_ust_kapali_ayristirma_kulesi`'ni `01_merkez_taban_ve_kablo_omurgasi`'nın 4 kolonunun üzerine oturtun.
5. **Elektronik Kutusu ve Üst Kapak:** `09_arka_elektronik_kutusu`'nu arka omurgaya sabitleyin (alt ve üst kablo portları otomatik hizalanır). Pi Kamera v2'yi `07_ust_kamera_kapagi`'na takıp CSI şeridini arka bacadan elektronik kutusuna indirin ve üst kapağı kapatın.
6. **3 Çekmece Kutu:** Metal (Sol), Cam (Orta) ve Kağıt (Sağ) çekmecelerini yuvalarına sürün. Sistem çalışmaya hazırdır!
