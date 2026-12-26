# Akıllı atık ayırıcı V2

**Masaüstü prototip • fiziksel doğrulama bekliyor.** Eski projenin üç sınıfı korundu. Bir seferde tek, kuru, kompakt, yaklaşık 15–20 mm çaplı, en fazla 20 g test numunesi hedeflenir. Bu değerler tasarım varsayımıdır. Şişe, tam boy kutu, düz yaprak, sıvı, keskin parça, pil ve gerçek kırılabilir camla denemeyin. Cam hattını önce yumuşak bir numuneyle sınayın. Görüntü malzemeyi kesin olarak ölçemez. Özellikle şeffaf plastik ve cam için bağımsız sensör veya ret gerekir.

## [Tüm dosyaları ZIP olarak indir](AkilliKova-V2.zip?raw=true)
Arşivi çıkartın ve v2 klasörünü açın. Aşağıdaki dosya adları arşiv içindeki konumlara aittir.

- [incele.html](incele.html) çevrimdışı 3B görünüm. İndirip tarayıcıda açın. Kesit modunda hedefi seçin ve kapağı hareket ettirin. Üçgen çiziminde örtüşme hataları olabilir. Boyutlar için STEP kullanın.
- [montaj.step](montaj.step) renkli ana montaj, [dusurme.step](dusurme.step) metal yönünde açık mekanizma, [elektronik.step](elektronik.step) donanım zarfları ve ana kablo demetleri. Kartlar ve servolar temsili. Soketler, bağlantı elemanları, yay ve tüm sensör telleri modellenmedi.
- parts her parça için ayrı STL ve STEP içerir. parcalar.csv ölçü ve katı hacim verir. montaj.stl yalnızca bakmak içindir.
- [devre.svg](devre.svg) bağlantı çizimi. Eski devre ve raspi/main.py V1'e aittir. V2 komutları ve BCM uçları sorter.py içindedir.

![Bağlantı](devre.svg)

## Mekanik

Ön taraf −Y, yukarı +Z. Tüm ölçüler mm. Eksen merkezleri tabana göre verilmiştir.

1. 11 numaralı siperi kaldırıp giriş rampasına bir numune bırakın. Siper inince kontak kapanır. Kameranın üç tutarlı tahmini gerekir. Eşik 0,85 ve ikinci sınıfa fark 0,20. Boş, kararsız veya diğer nesnede kapak hareket etmez.
2. CH0 oluğu metal için −65°, cam için 0°, kağıt için +65° konumuna getirir. Nominal komutlar 25/90/155. Tek doğru konum kontağı kararlı kalınca CH1 açılabilir.
3. 60 × 60 tabla arka kenardaki X ekseni çevresinde döner (Y32 Z446). Ön kenar aşağı iner. 95 → 13 komutu 82° açılmayı hedefler. Atık, iç genişliği 66 olan 45° yüzeye iner. Yüzey Y−58'de biter, karşı duvar Y−88'de başlar. 30 mm çıkış aralığı cisim çapını sınırlar. Öndeki duvar ileri sıçramayı azaltır.
4. Hedef ışın kesilmeli ve açılmalı. Tabla kapanıp kontağı doğrulanınca oluk ortaya döner. Kamera boş tepsiyi kontrol eder. Tek ışını atlayan veya saydam nesne hatalı duruşa sebep olabilir. Işın bir doluluk ölçeri değildir. Hata durumunda enerjiyi ayırın, yolu ve çekmeceleri kontrol edin. Kontakları köprülemeyin.

## Alınacaklar ve baskı

| Adet | Malzeme |
|---|---|
| 1'er | Pi 3 B/B+, microSD, Pi kamera v2, yaklaşık 500 mm CSI şeridi, dağınık sabit LED aydınlatma, PCA9685 |
| 2 | 180° konum kontrollü MG996R, uygun uzatma, montaj vidaları. Sürekli dönen model kullanmayın |
| 1'er | 25T disk Ø30 × 4, 22 mm civata dairesinde dört delik, 25T–5 mm kaplin (16 mm eksenel zarf), Ø5 × 218 mil, mil tutucu ve kapatma yayı |
| 3 takım | Ø5 optik başlıklı karşılıklı IR bariyer, 3,3 V uyumlu açık kolektör, ışık varken LOW, sökülebilir soket |
| 5 | Kuru kontak (3 konum, 1 yatay tabla, 1 siper), eş mıknatıslar veya mekanik tetikleyici. Ayrıca bağımsız kapı emniyet kesicisi |
| 1 takım | 8 × 10 kΩ, klemens, makaron, kelepçe, vidalar, izole yükselticiler, kaymaz geniş altlık, koruma kafesi |
| 1'er | Pi için regüle 5,1 V 2,5 A adaptör, servolar için ayrı regüle 5 V kaynak (6 A başlangıç seçimi), uygun DC sigorta, acil durdurma, kilitli enerji kesici |

0,4 mm nozül ve 0,20 mm katmanla başlayın. PETG, dört çevre, %15 dolgu, vida ve göbeklerde yerel yoğunlaştırma. Önce 08 ve 09 ile mil/servo uyumu deneyin. Tablaya en az 211 × 210 mm kullanılabilir alan gerekir. Kenar payı ve brim için 230 × 230 önerilir. 01 ve 02–04 dik, 05 yan korkuluk üstüne, 06 dik, 07 dik ve ara döşeme altında sökülebilir destekle, 08 düz yüz üstüne, 09 delikli plakası üzerine, 10 yatay, 11 dış tutamağı yukarı, 12–13 uzun kenara, 14 açık yüz yukarı, 15–19 geniş yüz üstüne yönlendirin. Dosyalarda Z tabana taşındı, baskı yönü dilimleyicide seçilir. Kapalı kanallara çıkarılamayan destek doldurmayın. Tüm geçişleri temizleyip çapakları alın.

### Montaj sırası

- 01'i devrilmeye karşı geniş rijit altlığa sabitleyin. Çekmeceler aynı altlıkta kayar. CH0 gövdesi Y10 merkezli, çıkış ekseni X0 Y0. Kabloyu Y+ yönüne bakan yuvadan önce geçirin. Kulağın yatağı Z190. Gerçek parçada mil ofseti, flanş, montaj aralığı ve kablo çıkışını ölçün. Gerekirse cad.py içindeki yuvaları ayarlayın.
- CH0'ı yüksüz merkezleyip diski 05'in altındaki dört pilot deliğe alttan vidalayın. Oluk ağzı önde olacak. Merkez vidasını Ø7,4 erişim deliğinden takın. Deliği eğime sıfır hizalı reçine dolgu veya sökülebilir tapa ile kapatın. Tapa ayrı baskı parçası değildir. Alttaki disk Z212–216. Mafsalın boşluğunu ve yük altında salınımı ölçün. Servo mili radyal yük taşıyamıyorsa destek yatağı eklemeden kullanmayın.
- 06'yı kolonlara merkezleyin. 07'de 08'i alttan yerleştirin, mili soldan geçirin. Gövde yatakları Ø6, tabla deliği Ø5,3. Tabla ve milin dönmesini birlikte sağlayacak şekilde milin tabla içinde kalan yüzeyini pürüzlendirip uygun tutucu ile sabitleyin. Yataklara yapıştırıcı taşırmayın. Dışa kayan mili tutucu ile sınırlayın. Geri dönüş yayını enerjisiz durumda yatay tutacak şekilde ayarlayın. Sağdaki 09'un kavisli ayaklarını sabitleyin. CH1 milini kaplinle hizalayın. Kapalı kontak için tabla ön ucuna küçük mıknatıs, sabit döşemenin altına reed yerleştirin. Açıkta ve kapalıda kontrol edin.
- Gövde ve raylarda kendinden kilit yok. Önce geçici bantla eksenleri doğrulayın. Sabit birleşimlerde malzemeye uygun yapısal yapıştırıcı ve dış kelepçe, bakım noktalarında sökülebilir bağlantı kullanın. 12–13 içine 11 yukarıdan girer. Siperin düşmesini ve raydan çıkmasını önleyen üst durdurucu ekleyin. Cam yerine polikarbon koruma tercih edin. Yan mil, kaplin ve servoları erişime karşı ayrıca örtün.
- 10 üzerinde lens aşağı bakar. Kamera kartını izole ara parçalarla konumlandırın. Lensin ve kart deliklerinin uymasını kontrol edin. 14'ü arka düzlüğe sabitleyin. Pi delik aralığı 58 × 49. Sürücü için izole yapışkan yükseltici kullanın. 15'i sökülebilir bant veya harici klipsle sabitleyin.
- Pan kablosu 01 içindeki 16 × 15 tünelden 14'e girer. CH1 kablosunu arka dış yüzey boyunca sabit klipslerle 17'nin sağ üst penceresine taşıyın. CSI şeridini üstte koruyucu kılıfta gerilimsiz yönlendirin. 17 → 16 → 14 geçişinde şeridi keskin katlamayın. Güç ve CSI için ayrı bağlar kullanın. 18–19 kapaklarını bakım için sökülebilir tutun. Ana demetler sabittir.
- Oluk önündeki mıknatıs Z247'de, üç konum kontağı gövde dışında aynı yükseklikte. Mıknatıs mesafesini test edin. Her çekmecenin Ø6,4 deliklerinde optik başlıkları içeride çıkıntı yapmadan karşılıklı hizalayın. Kabloları çekmecenin dış yan yüzüne düz sabitleyip dış kenara götürün, etiketli fişle ayırın. Sensör hatları dışarıda sabit kılıf içinde arka kutuya gider. Çekmece çıkarılırken enerjiyi kesin ve fişi ayırın.

## Elektrik ve devreye alma

Pi ve servo artı uçlarını ayırın. Ortak GND kullanın. VCC 3,3 V, V+ ayrı servo hattı. Akımı, sigortayı ve kablo kesitini gerçek servo sıkışma akımı, klemens ve kart sınırlarına göre seçin. Gerekirse servolara ayrı sigortalı dağıtım yapıp PCA'dan yalnızca PWM ve referans alın. Şebeke tarafı kapalı adaptör kullanın. Durdurma ve siper kesicisi enerjiyi yazılımdan bağımsız kessin. Otomatik yeniden kalkışı önleyin. Bu prototip güvenlik sertifikalı değildir.

- [Adafruit bağlantı](https://learn.adafruit.com/adafruit-16-channel-servo-driver-with-raspberry-pi/hooking-it-up) · [TowerPro servo](https://towerpro.com.tw/product/mg995-robot-servo-180-rotation/)
- I²C ve kamerayı etkinleştirin. Pi üzerinde Picamera2, OpenCV, NumPy, PyYAML, RPi.GPIO, adafruit-circuitpython-servokit ve uyumlu tflite-runtime kurun. Proje kökünden çalışın. V1 hizmeti eşzamanlı çalışmasın.
- Servo gücü ayrıyken `python v2/sorter.py --inputs` ile LOW olan uçları 1 olarak okuyun. Kapalı siper, yatay tabla, doğru tek hedef ve üç engelsiz ışın 1 olmalı. Bir fiş sökülünce ilgili ışın 0 olmalı.
- Kollar bağlı değilken ayrı servo test cihazıyla merkez ve darbe sınırlarını belirleyin. 550–2450 µs taslak değerdir. Ölçülen sınırları sorter.py içinde düzeltin. Önce küçük artımlarla boş mekanizmada kontrol edin. Hedef kontakları tutmadan denemeye geçmeyin.

### Kamera eğitimi

Hazır ağırlık yoktur. Kendi kamerasıyla aynı ışık ve kadrajda toplama yapın. Aşağıdaki ilk komutu metal, cam, kagit, bos ve diger için ayrı tekrarlayın. Çeşitli örnekler kullanın. Eğitim ve değerlendirmede aynı nesnenin ardışık karelerine güvenmeyin. Dönüştürme V1 modelinin üzerine yazar, varsa önce yedekleyin.

```sh
python raspi/capture_dataset.py --label metal --count 200 --manual
cd training
python train_model.py --data dataset --output output/cop_kovasi_modeli.h5
python convert_tflite.py --h5 output/cop_kovasi_modeli.h5 --data dataset
cd ..
python v2/sorter.py --calibrated
```

Eğitimi TensorFlow kurulu PC'de yapabilirsiniz. raspi/model dizinindeki int8 model ve labels.txt dosyasını Pi'ye birlikte aktarın. İlk açılışta tepsi boş ve siper kapalı olmalı. Manuel kutu seçimi yoktur.

### Kabul testleri

`python v2/test_sorter.py` sahte girişlerle üç yol ve altı arıza durumunu, `python v2/mesh_test.py` STL kenarlarını sınar. Python 3.12 ve build123d 0.12.0 ile `python v2/check.py` CAD'i yeniden üretip statik kesişimleri, 42 kapak açısını ve 27 oluk konumunu sınar. `python v2/view.py` önizlemeyi yeniler. Bunlar atık dinamiği, titreşim, kablo bükülmesi veya baskı toleransı testi değildir.

Tezgâhta her kutuya 30'ar yumuşak numune ile başlayın. Gerçek hedefi, temasları ve ışın kesilmesini kaydedin. Yanlış rota, sıkışma, ısınma veya sensör kaçırma varsa kullanımı durdurun. Kapı açma, ışın kesme, kontak çıkarma ve güç kesintisini ayrıca sınayın. İnsan gözetimi olmadan kullanmayın.

