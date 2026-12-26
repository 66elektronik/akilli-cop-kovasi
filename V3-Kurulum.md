# Akıllı atık kutusu V3 • Üretim ve devreye alma

**Durum** — Geometrik kontrollerden ve sahte girişlerle yazılım testlerinden geçen tasarım. Fiziksel üretim, servo kalibrasyonu, emniyet doğrulaması ve gerçek sınıflandırma deneyleri henüz yapılmadı. İlk denemede tüm parçaları bastırmak yerine aşağıdaki uyum kontrolleriyle başlayın.

![Sol tarafta açık giriş, sağ tarafta hedef kutuya düşüş kesiti](V3.png)

Bu kılavuzdaki yollar V3 arşivinin içindedir. Eski V1/V2 servislerini, açılarını ve kablo şemalarını bu düzenekle birlikte kullanmayın. V3 kendi kamera, sürücü, eğitim ve test kodlarını içerir.

## 1 · Kullanım ve boyutlar

Siper sağa kayar. Tek parçayı **ortadaki turuncu kanatların üzerine** yatay koyun. Ellerinizi çekip siperi kapatın. Kamera üç görüntü alır. Sınıf metal, cam veya kağıt ise ve üç tahmin yeterince tutarlıysa tabla hedef kutuyu öne getirir. Kutunun kendisindeki mıknatıs konumu doğrulanır. İki kanat aşağı açılır. Geçiş görüldükten ve ışınlar yeniden açıldıktan sonra kanatlar kapanır. Kamera tepsinin boş olduğunu doğrularsa tabla merkeze döner. Belirsiz nesne tepside kalır.

| Ölçü | Değer |
|---|---|
| Önden net yükleme penceresi | 164 × 174 mm |
| Yatay tepsi açıklığı | 164 × 164 mm |
| Siper hareketi | 190 mm sağa |
| İki kapak | Her biri 90° aşağı |
| Kutu içi | 200 × 184 × 204 mm, geometrik 7,51 L, kullanılabilir hacim daha az |
| Tabla | Ø580 mm, 120° aralıklı üç istasyon |
| Taban | 640 × 640 mm |
| Dış ölçüler | Yaklaşık 640 × 660 × 742 mm, soket ve servis alanı hariç |
| Yazıcı | Parça üst sınırı 220 × 210 × 208 mm, parça bazında ölçü için parts/print.csv |
| Deneme nesnesi | Ø70 × 120 mm boş içecek kutusu büyüklüğünde kuru, hafif, tek nesne |

Giriş penceresinden geçen her nesne düşüş için uygun değildir. Örneğin 120 × Ø70 mm silindirin çevrel küresinin çapı yaklaşık 139 mm'dir. Merkezdeki 140 mm kontrol hacmine sığar. Tepsinin kenarına sıkışma, biçim bozukluğu, sekme ve kağıdın yapışması ayrı deney ister. İlk testlerde 50 g altında köpük veya boş, keskin kenarsız numune kullanın. Bu bir yük kapasitesi beyanı değildir. Şişe, dolu kutu, pil, sıvı, uzun film, cam kırığı veya yanıcı malzeme kullanmayın. Cam hattını yumuşak numuneyle sınayın. Camın kırılmasına karşı koruma sağlanana kadar gerçek cam atmayın. Kamera yalnızca görüntüden tahmin eder. Benzer şeffaf ambalajlarda kesin materyal tanısı vermez.

## 2 · Üretim dosyaları

| Dosya | Kullanım |
|---|---|
| V3-3D.html | İndirip WebGL 2 destekli tarayıcıda çevrimdışı açın. İç görünüm, kablo, kapak ve tabla görünümü vardır. Hedef seçimi yalnızca önizleme içindir |
| V3.step, DROP.step, ELECTRONICS.step | Ana CAD, açık kanat kesiti ve elektrik bileşenlerinin yaklaşık yerleşimi |
| V3.stl | Tek dosyalı montaj önizlemesi. Baskıya göndermeyin |
| parts/ | 53 ayrı tasarımın STL ve STEP dosyası. Adetler dahil 63 baskı |
| panels/ | 7 büyük levhanın STEP ve 1:1 mm DXF konturları |
| docs/BOM.csv, components.csv, pins.csv | Satın alma listesi, CAD bileşenleri ve terminaller |
| docs/checks.json, docs/detail.png | Geometri sonucu ve açılma ayrıntısı |
| pi/, training/, tests/, cad/ | V3 kaynak kodları |
| layout.json | Hedeflerin sırası, geometri referansları, pinler, görüntü alanı ve kalibrasyon |

### Önce prova

- Merkezde **270° konum servosu**, kanatlarda iki **180° konum servosu** gerekir. V2'nin merkez MG996R servosunu 240° hareket için kullanmayın. Sürekli dönen motor bu yazılımla konum alamaz. Gövde zarfı 40 × 20 × 42 mm ve montaj kulağı aralığı 48 × 10 mm varsayıldı. Mil ofsetini, spline sayısını, darbe aralığını ve kablo çıkışını gerçek parçayla karşılaştırın.
- Önce 01, 02, 10, 12, 14 ve 16 parçalarını, gerekirse küçük kesitlerini basın. Ø5 mil, burç, kaplin ve servo bağlantılarını ölçün. Kritik geçmelerde boya/kabarma payı bırakın. 220 mm tabla, makinenin kullanılamayan kenarları ve brim nedeniyle yetmeyebilir. 235 mm veya daha geniş kullanılabilir tabla tercih edin.
- PETG, 0,4 mm nozül, 0,20 mm katman, 4 çevre, %15–20 dolgu ile başlayın. Mil yuvalarına ve vida çevresine yerel dolgu uygulayın. 03–05 dik açık ağız yukarı, 12–13 düz yüzeye paralel ve mili çevreleyen bölgeye yerel destek, 14–15 konsollara sökülebilir destek. 28 kulp yukarı, 33 kutu içi yukarı. Kanallara kalıcı destek bırakmayın.
- P01 ve P02 için 12 mm rijit, düz levha, P03–07 için 4 mm koruyucu panel öngörüldü. Kesim öncesinde P02 çapını ve merkezini DXF'de ölçün. Kesim payını tezgâhta tanımlayın. Rulmanın alt bağlantı dairesi Ø282 ve üst Ø258, altı delik, Ø5,5 mm. Bu ölçüler seçilecek rulman için tasarım varsayımıdır. Delik desenini satıcının çizimiyle eşleştirmeden kesmeyin.
- Elektronikler, kablo demetleri ve standart donanım montaj zarfı olarak temsil edilmiştir. Yaylar, emniyet kilitleri, tüm vidalar, T somunlar, montaj kulakları, kablo klipsleri ve sensörlere giden son kısa teller CAD'de tek tek yoktur. Çerçeve ve koruyucu bağlantılarını sahada seçin. Paket CNC tezgâhına koşulsuz teslim edilecek onaylı imalat resmi değildir.

### Mekanik sıra

1. **Şase.** Ön yön −Y. P01 üst yüzeyi Z12. Döner tabla merkezini sıfır alın. Ayakları ve dört 20 × 20 × 348 profili X=±126, Y=±305 konumlarına köşebentlerle sabitleyin. Sağ siper dikmesi X278 Y−307. P03–06 koruyucuları en son takın. Ön panel enerji kesildikten sonra çıkarılabilir olmalı.
2. **Tabla.** 01'i merkez boşluğuna takın. CH0 merkez ekseni X0 Y0, kulağı Z18. Rulman Ø300/240, toplam yükseklik 30 mm. P02 alt yüzeyi Z42, üstü Z54. Ağırlığı rulman taşır. 25T disk üzerindeki 28 × 7 × 3 mm metal kama, 02'nin yuvasına geçer. Kamayı diske mekanik sabitleyin. Disk üstü Z38 ile soket altı Z38,4 arasında 0,4 mm pay vardır. Servoya eksenel yük binmediğini ve tablanın sürtmeden döndüğünü ölçün. Rulman vidalarını ve kutu altına gelen vida başlarını yüzeye sıfırlayın.
3. **Kutular.** Merkezleri R170. Cam önde, metal üstten bakıldığında ön eksenden +120°, kağıt −120°. Her kutu için iki 06 ve iki 07. Dıştaki 07'yi sökülebilir yapın. Kutuların sağ üst kenarındaki ceplere 5 × 10 × 3 mm mıknatısları sabitleyin. Hedefte Y−216, −170 ve −124 olur. Gevşeyen mıknatısın düşmemesi için üstünü mekanik tutucu ile kapatın. Sağ duvar altına üç alıcı takın. Nominal yüz aralığı 4 mm. Sadece hedefin tek sensörü etkin olmalı. Kontak alanı büyükse ±1° kabulünü ölçüp gerekirse dar algılamalı sensör kullanın.
4. **Sabit köprü.** İki 630 mm profil X=±120, alt Z360. Aradaki 08–11 kılavuzları merkez Y−170 olacak biçimde takın. 08 ve 09 deliklerinden profillere T somun ile bağlayın. 10 ve 11 ön/arka plakaları dik açıda sabitleyin. Alt kenar Z270, kutu üstü Z262. Kablo ve vida başlarını bu aralığa taşırmayın.
5. **Kanatlar.** Pervazın altındaki 12 ve 13'ü iki adet Ø5 × 218 mm mil üzerinde 4 burçla taşıyın. Eksenler X=±90, Z390. Kanatları millere çapraz pimleyin. Kapalı ortada 2 mm aralık vardır. 14–15 konsolları köprülerin altına bağlayın. Servo çıkışlarıyla milleri eksen kaçıklığı olmadan bağlayın. 16–17 işaret kollarını kaymaya karşı mile sabitleyin. Kapalıyken merkeze, açıkken aşağı yönelirler. Dört optik uç sensörünü her iki uçta ayrı ayrı sınayın. Enerji kesilince kanatların kontrolsüz düşmesini önleyen geri dönüş yayı ve mekanik yatay dayama zorunludur. Yayın yüküyle birlikte torku ölçün.
6. **Giriş.** 19 mm ara parçaları ve 18 eşiği köprülere oturtun. 19–26 duvarları, tavanı, aydınlatmayı ve 27'yi ekleyin. Ön pencere tabanı Z405. Kamera lensi negatif Z yönüne bakmalı. Siper 28'i 29–32 raylarında 190 mm kaydırın. 47–48 mesafe parçaları ve sağ dikme ile rayları rijitleştirin. 51'e siper kontağını, 52–53 durdurucuları raya takın. Mekanik stopların yükünü ayrıca sabit vida veya harici kelepçe taşısın. Takılma, esneme ve siper tam kapanmadan etkinleşen kontak olmamalı.
7. **Kablolama.** CH0 kablosunu tabandan 35–38 alt kanalları, 39–42 arka dikey kanalları ve 43–46 üst kanalları izleyerek 33'e taşıyın. PWM ve algılama kablolarını ayrı tutun. 49–50 kanallarında dört karşılıklı optik çiftin bağlantılarını toplayın. IR optik ekseni Z281, Y−230/−190/−150/−110. Açık kanat altındaki ışınları çapraz etkileşim için sınayın. Hareketli kutularda kablo yoktur. CSI şeridini üstten geniş kavisle geçirin. Her levha geçişinde lastik gromet ve çekme emniyeti kullanın. 34'ü sökülebilir takın.

## 3 · Elektrik

![V3 terminalleri](V3-Devre.svg)

Pi için ayrı besleme kullanın. Servo güç hattı Pi 5 V pinine bağlanmaz. PCA9685 VCC 3,3 V, SDA/SCL fiziksel 3 ve 5, GND 6. Servo beslemelerini ayrı ortak referanslı, sigortalı dağıtımdan alın. PWM CH0 tabla, CH1 sol, CH2 sağ. Sürücünün V+ ucu bu düzende boş. Tüm dijital girişleri 3,3 V sınırında tutun. Kablo kopukluğu yüksek olarak okunsun. OE fiziksel 12, BCM18, HIGH iken çıkışlar devre dışı. Bazı kartlar OE'yi varsayılan olarak aşağı çeker. OE'nin açılış ve Pi reseti boyunca HIGH kalacağı donanımı doğrulayın.

Acil durdurma ve iki koruyucunun kilitleri tehlikeli hareketi yazılımdan bağımsız durdurmalıdır. Ayrı yardımcı kontaklar Pi'ye gider. Enerji geldiğinde kendiliğinden yeniden kalkış olmamalı. Motor gerilimi, sigorta, kablo, anahtarlama elemanı ve mekanik frenlemeyi seçilen motorların sıkışma akımına ve yüküne göre boyutlandırın. Ölçülmemiş montajla gözetimsiz çalışma yapmayın.

- [PCA9685 bağlantıları](https://learn.adafruit.com/16-channel-pwm-servo-driver/pinouts)
- [Raspberry Pi ve servo beslemesi](https://learn.adafruit.com/adafruit-16-channel-servo-driver-with-raspberry-pi/hooking-it-up)
- [Camera Module 3](https://www.raspberrypi.com/products/camera-module-3/)

## 4 · Yazılım

V3 klasöründen çalışın. V3, eski BOARD ve BCM numaralandırma karışıklığını önlemek için yalnızca BCM kullanır. Kalibrasyon kapalı gelir. Motorlar ayrıyken şu kontrolleri yapın.

```sh
bash pi/setup.sh
source .venv/bin/activate
python pi/main.py inputs
```

Tüm koruyucular kapalı ve düzenek merkezdeyken door ve service True, index [False, True, False], closed [True, True], open [False, False], clear dört True olmalı. Her ışını ayrı kapatarak ve her kontağı açarak ilgili girdinin değiştiğini ölçün. Donanımın çalışması için geri dönüş sistemi tepsiyi PWM olmadan da yatay tutmalı.

### Kamera verisi

Eğitilmiş ağırlık yoktur. Her sınıfı aynı kadraj, ışık ve arka planla çekin. Önce birkaç PNG'yi açıp ROI alanının tepsiyi kapsadığını kontrol edin. Gerekirse layout.json içindeki sol, üst, sağ, alt oranlarını düzeltin ve tüm çekimi aynı ayarla tekrarlayın. Aşağıdaki döngülerde Enter tek fotoğraf çeker ve q sonraki sınıfa geçer.

```sh
for k in metal cam kagit bos diger; do python pi/main.py capture --label "$k" --split train; done
for k in metal cam kagit bos diger; do python pi/main.py capture --label "$k" --split test; done
python training/train.py
python pi/main.py predict
```

Her sınıfta en az 12 eğitim ve 4 ayrı test fotoğrafı yazılım alt sınırıdır. Gerçek uygulamada farklı nesneler ve yönler kullanın, aynı fiziksel nesneyi iki gruba dağıtmayın. bos boş tepsidir. diger plastik, karışık, birden çok parça ve uygun olmayan örnekleri kapsar. Varsayılan galeri modeli yerel renk ve kenar benzerliğiyle sınırlı bir numune setini öğrenir. Skor güvenilirlik garantisi değildir. Otomatik retlerde siper yeniden açılıp nesne güvenle alınır.

Alternatif eğitim için TensorFlow bulunan PC'de `python training/train.py --lite` ile beş sınıflı MobileNetV2 eğitin. İlk kullanım ImageNet ağırlıklarını gerektirir. model.tflite ve model.txt birlikte taşınır. Pi'de uyumlu TFLite yorumlayıcısı gerekir. Komutlara `--model model.tflite` ekleyin. Bu yol burada TensorFlow ve veri bulunmadığından çalıştırılmadı. Mevcut modeli değiştirmeden yeni bir deneme için `--out ikinci` kullanın.

### Hareket kalibrasyonu

1. Motor kolları ayrıyken servo test cihazı ve üretici verileriyle yön ve uçları bulun. V3'ün pan_us üçlüsü metal, cam, kağıt sırasındadır. left_us ve right_us çiftleri yatay, açık sırasındadır. Örnek değerler evrensel kalibrasyon değildir. Mil merkezleri ve mekanik stoplarla karşılaştırın.
2. Tabla için ±120°, kanatlar için 0–90° konumlarını yüksüz doğrulayın. Yalnızca tek doğru index sensörü kararlı kalmalı. Kanatlar aynalı hareket eder. PWM aralıklarını, boş ve yüklü geçiş sürelerini ve torkları ölçün. Tabla komutu yumuşak başlar ve biter. 3,2 saniye için teorik en yüksek açısal ivme yaklaşık 1,23 rad/s². Motor seçerken tabla ve yükün eylemsizliğine ek olarak ölçülmüş rulman sürtünmesini, kalkış yükünü ve payı hesaba katın.
3. Mekanik kilitler, stoplar, güç kesme, boş tepsi sınıflandırması ve kablolar doğrulanınca layout.json içinde calibration.confirmed değerini true yapın. Açılışta merkezde cam kutusu, kapaklar yatay ve tepsi boş olmalıdır.
4. `python pi/main.py run` ile başlatın. Her başarılı veya reddedilmiş çevrim sort.csv'ye yazılır. Bir arızada sürücü devre dışı kalır, otomatik kapatma ya da geri döndürme komutu verilmez. Gücü ayırıp nedeni giderin. Tek geçerli yan istasyonda, boş ve kapalı düzende `python pi/main.py park` kullanılabilir. Ara konumdaysa elle zorlamayın. Enerjisiz ve kaplin ayrılmış halde yeniden hizalayın.
5. Boşaltma için normal döngüyü durdurun. `python pi/main.py service --label metal` seçilen kutuyu kapak açmadan öne getirir. Enerjiyi ayırın, P06'yı ve öndeki 07'yi söküp kutuyu çekin. Yerine takın, bağlantıları kapatın, koruyucuları doğrulayın ve park komutunu kullanın. Dört ışın geçişi izler, doluluğu ölçmez. Kutu üstünde taşma, kabarma ve dönme alanına çıkan atık bırakmayın.

## 5 · Doğrulama

```sh
python -m unittest discover -s tests -v
# CAD için ayrı bir Python 3.13 ortamı
python -m pip install -r requirements-cad.txt
python cad/build.py
python cad/test_motion.py
python cad/verify_files.py
python cad/preview.py --png
python cad/wiring.py
```

131 CAD bileşeninin statik konumları, dönel sınır hacimleri, kanatların 1° örnekleri ve sürekli dış sınırları, siper yolu ve kutunun çıkarılması kontrol edildi. 415 hassas katı kesişim işleminde pozitif hacim tespit edilmedi. 140 mm düşey mastar üç konumda ve kutuda ±1° sapma ile geçirildi. 53 STL kapalı ve tek gövdeli çıktı. 7 DXF'nin ölçüleri denetlendi. 12 yazılım testi ideal sensörler, hata enjeksiyonu, veri biçimi ve yapay örnekler kullanır.

Bu testler atığın kapak hareketi sırasında nasıl yuvarlanacağını, kablo esnemesini, baskı hatasını, yay kuvvetini, gerçek işlem süresini, yük altında sıkışmayı veya kameranın doğruluğunu kanıtlamaz. İlk olarak koruma altında yüksüz, ardından yumuşak numunelerle her istasyonu en az 30 kez sınayın. Girişin açılması, servis paneli, engelli ışın, yanlış hedef ve elektrik kesintisini ayrı deneyin. Herhangi bir yanlış yönlendirme, taşma, sıkışma veya beklenmeyen harekette kullanımı durdurun.
