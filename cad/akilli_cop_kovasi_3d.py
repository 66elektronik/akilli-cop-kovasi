"""
Akıllı Çöp Kovası (Smart Trash Can) — Tam Parametrik 3D CAD Montajı
Build123d / OpenCASCADE (STEP AP214 + STL + Görünüm Renderları)

Bileşenler:
  1. 3 Bölmeli Alt Kova Gövdesi (Metal / Cam / Kağıt) + Ön Etiket Plakaları
  2. Üst Ayrıştırma Başlığı + Kamera Kulesi + Giriş Hunisi + Ön Kontrol Paneli
  3. 3 Adet MG996R Servo Motor + Montaj Braketleri + 3 Adet Hareketli Kapak
  4. Arka Elektronik Kutusu (Havalandırmalı + Standoff'lu)
  5. Raspberry Pi 3 Model B/B+ (Portlar + 40-pin GPIO + CSI)
  6. PCA9685 16-Kanal I2C Servo Sürücü Modülü
  7. Güç Dağıtım & Seviye Dönüştürücü Kartı (5V 4A + 1kΩ/2kΩ ECHO Bölücü)
  8. Raspberry Pi Kamera Modülü v2 (Üstten dikey görüş)
  9. HC-SR04 Ultrasonik Doluluk Sensörü (Kova içi 25 cm ölçüm)
 10. HC-SR501 PIR Hareket Sensörü + 16 mm Tetikleme Butonu
"""

from build123d import *

# =============================================================================
# 1. PARAMETRİK ÖLÇÜLER (mm)
# =============================================================================
WALL = 4.0                  # Ana gövde duvar kalınlığı
BASE_T = 5.0                # Alt taban kalınlığı

# Alt 3 bölmeli kova boyutları
COMP_W = 152.0              # Her bölmenin iç genişliği
DIV_T = 4.0                 # İç bölme ayırıcı kalınlığı
W_TOTAL = 3 * COMP_W + 2 * DIV_T + 2 * WALL   # 472.0 mm
D_TOTAL = 240.0             # Derinlik (Y: -120 .. +120)
H_BIN = 295.0               # Alt kova yüksekliği (Z: 0 .. 295)

# Bölme X merkezleri
X_METAL = -(COMP_W + DIV_T)   # -156.0 mm (Sol)
X_CAM   = 0.0                 #    0.0 mm (Orta)
X_KAGIT = +(COMP_W + DIV_T)   # +156.0 mm (Sağ)

# Üst ayrıştırma başlığı (Hood)
H_HOOD = 175.0              # Z: 295 .. 470
Z_DECK = H_BIN              # 295.0 mm (kapak / servo düzlemi)
Z_TOP  = H_BIN + H_HOOD     # 470.0 mm

# Arka elektronik kutusu (Y: +120 .. +190)
EBOX_W = 240.0
EBOX_D = 70.0
EBOX_H = 170.0
EBOX_Z0 = 110.0             # Z: 110 .. 280
EBOX_Y0 = D_TOTAL / 2.0     # +120.0 mm (ana gövde arka yüzüne tam temas)

# Kapak ölçüleri
FLAP_W = COMP_W - 12.0      # 140.0 mm (menteşe blokları ±232 mm iç duvarla tam hizalı)
FLAP_D = 160.0              # Y: -90 .. +70
FLAP_T = 4.0
HINGE_Y = 72.0              # Kapak menteşe ekseni Y konumu
HINGE_Z = Z_DECK + 6.0      # 301.0 mm

# MG996R Servo ölçüleri
SERVO_L = 40.7
SERVO_W = 19.7
SERVO_H = 42.9

# Renk paleti (RGB 0..1)
COL_BODY      = Color(0.86, 0.88, 0.90)   # Açık mat gri ana gövde
COL_HOOD      = Color(0.45, 0.50, 0.56)   # Orta arduvaz gri üst başlık
COL_EBOX      = Color(0.36, 0.41, 0.47)   # Koyu arduvaz elektronik kutusu
COL_METAL_BIN = Color(0.55, 0.58, 0.62)   # Metal bölmesi (Çelik gri)
COL_CAM_BIN   = Color(0.18, 0.62, 0.36)   # Cam bölmesi (Yeşil)
COL_KAGIT_BIN = Color(0.16, 0.48, 0.78)   # Kağıt bölmesi (Mavi)
COL_SERVO     = Color(0.12, 0.12, 0.14)   # Siyah MG996R servo
COL_HORN      = Color(0.92, 0.92, 0.92)   # Beyaz servo kolu / mil
COL_PCB_RPI   = Color(0.08, 0.45, 0.20)   # Raspberry Pi yeşil PCB
COL_PCB_PCA   = Color(0.10, 0.30, 0.68)   # PCA9685 mavi PCB
COL_PCB_PWR   = Color(0.58, 0.12, 0.14)   # Güç/Seviye kartı kırmızı PCB
COL_METAL_PRT = Color(0.75, 0.78, 0.80)   # Metal USB/Ethernet/Sensör
COL_PIR_DOME  = Color(0.95, 0.95, 0.92)   # Beyaz Fresnel kubbe
COL_BUTTON    = Color(0.85, 0.18, 0.15)   # Kırmızı tetikleme butonu

solids = []

def add_solid(shape, name, color):
    shape.label = name
    shape.color = color
    solids.append(shape)


# =============================================================================
# 2. ALT 3 BÖLMELİ KOVA GÖVDESİ (TEK PARÇA RİJİT GÖVDE + AYIRICILAR + FLANŞ)
# =============================================================================
with BuildPart() as bin_bp:
    # Dış kutu
    Box(W_TOTAL, D_TOTAL, H_BIN, align=(Align.CENTER, Align.CENTER, Align.MIN))
    # 3 iç bölme oyuğu (tabandan BASE_T yukarıda)
    for cx in (X_METAL, X_CAM, X_KAGIT):
        with Locations((cx, 0.0, BASE_T)):
            Box(
                COMP_W,
                D_TOTAL - 2 * WALL,
                H_BIN - BASE_T + 1.0,
                align=(Align.CENTER, Align.CENTER, Align.MIN),
                mode=Mode.SUBTRACT,
            )
    # Üst çevre flanşı (Z: H_BIN - 8 .. H_BIN)
    with Locations((0.0, 0.0, H_BIN - 8.0)):
        Box(W_TOTAL + 12.0, D_TOTAL + 12.0, 8.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
        with Locations((0.0, 0.0, -0.5)):
            Box(
                W_TOTAL - 2 * WALL,
                D_TOTAL - 2 * WALL,
                9.0,
                align=(Align.CENTER, Align.CENTER, Align.MIN),
                mode=Mode.SUBTRACT,
            )
    # İç bölme ayırıcılarını üst flanş kesiminden sonra tekrar tam yüksekliğe koru
    for dx in (-(COMP_W / 2.0 + DIV_T / 2.0), +(COMP_W / 2.0 + DIV_T / 2.0)):
        with Locations((dx, 0.0, BASE_T)):
            Box(DIV_T, D_TOTAL - 2 * WALL, H_BIN - BASE_T, align=(Align.CENTER, Align.CENTER, Align.MIN))

    # 3 adet servo + menteşe destek rafı (arka iç duvarda, Z_DECK altında oturur)
    for cx in (X_METAL, X_CAM, X_KAGIT):
        # Menteşe taşıyıcı blok (sol/sağ kulak)
        for side in (-1, 1):
            bx = cx + side * (FLAP_W / 2.0 + 3.0)
            with Locations((bx, HINGE_Y, Z_DECK - 10.0)):
                Box(6.0, 26.0, 22.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
        # Servo montaj rafı (arka duvara birleşik)
        with Locations((cx, D_TOTAL / 2.0 - WALL - 16.0, Z_DECK - 54.0)):
            Box(54.0, 32.0, 6.0, align=(Align.CENTER, Align.CENTER, Align.MIN))

    # HC-SR04 ultrasonik sensör montaj braketi (Cam bölmesi ön-üst iç duvar)
    with Locations((X_CAM, -D_TOTAL / 2.0 + WALL + 12.0, Z_DECK - 24.0)):
        Box(50.0, 24.0, 4.0, align=(Align.CENTER, Align.CENTER, Align.MIN))

    # Alt taban ayakları (4 köşe)
    for sx in (-1, 1):
        for sy in (-1, 1):
            with Locations((sx * (W_TOTAL / 2.0 - 25.0), sy * (D_TOTAL / 2.0 - 25.0), -8.0)):
                Cylinder(radius=14.0, height=8.0, align=(Align.CENTER, Align.CENTER, Align.MIN))

add_solid(bin_bp.part, "alt_kova_govdesi", COL_BODY)

# Ön yüz renkli bölme tanıtım plakaları (Metal / Cam / Kağıt)
for cx, pname, pcol in (
    (X_METAL, "plaka_metal", COL_METAL_BIN),
    (X_CAM,   "plaka_cam",   COL_CAM_BIN),
    (X_KAGIT, "plaka_kagit", COL_KAGIT_BIN),
):
    with BuildPart() as badge_bp:
        with Locations((cx, -D_TOTAL / 2.0 - 3.0, 200.0)):
            Box(100.0, 3.0, 42.0, align=(Align.CENTER, Align.MIN, Align.CENTER))
    add_solid(badge_bp.part, pname, pcol)


# =============================================================================
# 3. ÜST AYRIŞTIRMA BAŞLIĞI (HOOD) + KAMERA KULESİ + ÖN KONTROL PANELİ
# =============================================================================
with BuildPart() as hood_bp:
    # Dış kabuk (Z_DECK'ten Z_TOP'a)
    with Locations((0.0, 0.0, Z_DECK)):
        Box(W_TOTAL + 12.0, D_TOTAL + 12.0, H_HOOD, align=(Align.CENTER, Align.CENTER, Align.MIN))
    # İç hacim oyuğu (kapaklar, kamera ve çöp düşüş alanı)
    with Locations((0.0, 0.0, Z_DECK)):
        Box(
            W_TOTAL - 2 * WALL,
            D_TOTAL - 2 * WALL,
            H_HOOD - WALL,
            align=(Align.CENTER, Align.CENTER, Align.MIN),
            mode=Mode.SUBTRACT,
        )
    # Ön tarafta geniş çöp atma açıklığı (Y = -D_TOTAL/2, Z: Z_DECK+28 .. Z_TOP-42)
    with Locations((0.0, -D_TOTAL / 2.0 - 8.0, Z_DECK + 28.0)):
        Box(240.0, 22.0, 105.0, align=(Align.CENTER, Align.MIN, Align.MIN), mode=Mode.SUBTRACT)

    # Üst merkezde kamera montaj kulesi (iç tavana birleşik)
    with Locations((0.0, -10.0, Z_TOP - WALL - 16.0)):
        Box(44.0, 40.0, 16.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
        # Lens açıklığı
        with Locations((0.0, 0.0, -1.0)):
            Cylinder(radius=7.0, height=18.0, align=(Align.CENTER, Align.CENTER, Align.MIN), mode=Mode.SUBTRACT)

    # Arka duvarda elektronik kutusuna kablo geçiş kanalı
    with Locations((0.0, D_TOTAL / 2.0 - 6.0, Z_DECK + 20.0)):
        Box(48.0, 20.0, 20.0, align=(Align.CENTER, Align.MIN, Align.MIN), mode=Mode.SUBTRACT)

add_solid(hood_bp.part, "ust_ayristirma_basligi", COL_HOOD)


# =============================================================================
# 4. 3 ADET MG996R SERVO MOTOR + HAREKETLİ AYRIŞTIRMA KAPAKLARI
# =============================================================================
for cx, sname, fname, fcol in (
    (X_METAL, "servo_mg996r_metal", "kapak_metal", COL_METAL_BIN),
    (X_CAM,   "servo_mg996r_cam",   "kapak_cam",   COL_CAM_BIN),
    (X_KAGIT, "servo_mg996r_kagit", "kapak_kagit", COL_KAGIT_BIN),
):
    # MG996R Servo Gövdesi (servo rafının üstüne Z_DECK - 48 mm'de oturur)
    servo_z0 = Z_DECK - 48.0
    servo_y = D_TOTAL / 2.0 - WALL - 16.0
    with BuildPart() as srv_bp:
        with Locations((cx, servo_y, servo_z0)):
            Box(SERVO_L, SERVO_W, SERVO_H, align=(Align.CENTER, Align.CENTER, Align.MIN))
            # Montaj kulakları
            with Locations((0.0, 0.0, 28.0)):
                Box(54.0, SERVO_W, 2.5, align=(Align.CENTER, Align.CENTER, Align.MIN))
            # Çıkış mili (spline)
            with Locations((10.0, 0.0, SERVO_H)):
                Cylinder(radius=3.0, height=6.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
    add_solid(srv_bp.part, sname, COL_SERVO)

    # Kapak + Menteşe Mili + Servo Bağlantı Kolu (tek hareketli parça)
    spline_top_z = servo_z0 + SERVO_H + 6.0   # 295.9 mm
    with BuildPart() as flap_bp:
        # Ana kapak plakası (kapalı konum: yatay, Z = HINGE_Z)
        with Locations((cx, HINGE_Y - FLAP_D / 2.0, HINGE_Z)):
            Box(FLAP_W, FLAP_D, FLAP_T, align=(Align.CENTER, Align.CENTER, Align.CENTER))
        # Menteşe mili (iki yandaki taşıyıcı blokların iç yüzüne tam temas)
        with Locations((cx, HINGE_Y, HINGE_Z)):
            Box(FLAP_W, 6.0, 6.0, align=(Align.CENTER, Align.CENTER, Align.CENTER))
        # Servo tahrik bağlantı kolu (servo milinden kapak menteşesine)
        with Locations((cx + 10.0, (HINGE_Y + servo_y) / 2.0, HINGE_Z)):
            Box(6.0, abs(servo_y - HINGE_Y) + 6.0, 4.0, align=(Align.CENTER, Align.CENTER, Align.CENTER))
        # Servo miline inen dikey bağlantı pimi (spline_top_z'den HINGE_Z'ye)
        with Locations((cx + 10.0, servo_y, spline_top_z)):
            Cylinder(
                radius=3.0,
                height=(HINGE_Z - spline_top_z),
                align=(Align.CENTER, Align.CENTER, Align.MIN),
            )
    add_solid(flap_bp.part, fname, fcol)


# =============================================================================
# 5. ARKA ELEKTRONİK KUTUSU + STANDOFF'LAR
# =============================================================================
with BuildPart() as ebox_bp:
    with Locations((0.0, EBOX_Y0, EBOX_Z0)):
        Box(EBOX_W, EBOX_D, EBOX_H, align=(Align.CENTER, Align.MIN, Align.MIN))
    # İç oyuk (arka kapak açık kesit görünümü için ince çerçeve veya arka yüz açık bırakılmadan pencereli)
    with Locations((0.0, EBOX_Y0 + WALL, EBOX_Z0 + WALL)):
        Box(
            EBOX_W - 2 * WALL,
            EBOX_D - 2 * WALL,
            EBOX_H - 2 * WALL,
            align=(Align.CENTER, Align.MIN, Align.MIN),
            mode=Mode.SUBTRACT,
        )
    # Yan havalandırma yarıkları (sol ve sağ)
    for sx in (-1, 1):
        for kz in range(5):
            with Locations((sx * (EBOX_W / 2.0 - 2.0), EBOX_Y0 + EBOX_D / 2.0, EBOX_Z0 + 35.0 + kz * 18.0)):
                Box(10.0, 36.0, 6.0, align=(Align.CENTER, Align.CENTER, Align.CENTER), mode=Mode.SUBTRACT)
    # 5V 4A DC güç girişi deliği (sağ alt yan duvar)
    with Locations((EBOX_W / 2.0 - 2.0, EBOX_Y0 + 28.0, EBOX_Z0 + 20.0)):
        Box(12.0, 14.0, 14.0, align=(Align.CENTER, Align.CENTER, Align.CENTER), mode=Mode.SUBTRACT)

    # İç montaj yükseltme ayakları (standoffs) — arka iç duvardan (Y = EBOX_Y0 + WALL) +Y yönüne 8 mm
    standoff_coords = [
        # Raspberry Pi 3 (X: -60 merkez, Z: 195 merkez)
        (-95.0, 172.0), (-25.0, 172.0), (-95.0, 218.0), (-25.0, 218.0),
        # PCA9685 (X: +55 merkez, Z: 225 merkez)
        (28.0, 215.0), (82.0, 215.0), (28.0, 235.0), (82.0, 235.0),
        # Güç & Seviye Kartı (X: +55 merkez, Z: 155 merkez)
        (34.0, 142.0), (76.0, 142.0), (34.0, 168.0), (76.0, 168.0),
    ]
    for sx, sz in standoff_coords:
        with Locations((sx, EBOX_Y0 + WALL, sz)):
            Box(6.0, 8.0, 6.0, align=(Align.CENTER, Align.MIN, Align.CENTER))

add_solid(ebox_bp.part, "arka_elektronik_kutusu", COL_EBOX)


# =============================================================================
# 6. ELEKTRONİK MODÜLLER (RPi 3, PCA9685, GÜÇ/SEVİYE KARTI, KAMERA, SENSÖRLER)
# =============================================================================
PCB_Y0 = EBOX_Y0 + WALL + 8.0   # Standoff ucuna tam temas (132.0 mm)

# 6.1 Raspberry Pi 3 Model B/B+ (85 x 56 x 1.6 mm)
with BuildPart() as rpi_bp:
    with Locations((-60.0, PCB_Y0, 195.0)):
        Box(85.0, 1.6, 56.0, align=(Align.CENTER, Align.MIN, Align.CENTER))
    # 40-pin GPIO başlığı
    with Locations((-60.0, PCB_Y0 + 1.6, 218.0)):
        Box(51.0, 8.5, 5.0, align=(Align.CENTER, Align.MIN, Align.CENTER))
    # USB + Ethernet blokları (sağ kenarda)
    with Locations((-25.0, PCB_Y0 + 1.6, 180.0)):
        Box(16.0, 15.0, 14.0, align=(Align.CENTER, Align.MIN, Align.CENTER))
    with Locations((-25.0, PCB_Y0 + 1.6, 198.0)):
        Box(16.0, 15.0, 14.0, align=(Align.CENTER, Align.MIN, Align.CENTER))
    # Broadcom SoC soğutucu
    with Locations((-68.0, PCB_Y0 + 1.6, 195.0)):
        Box(14.0, 5.0, 14.0, align=(Align.CENTER, Align.MIN, Align.CENTER))
add_solid(rpi_bp.part, "raspberry_pi_3", COL_PCB_RPI)

# 6.2 PCA9685 16-Kanal I2C Servo Sürücü (62.5 x 25.4 x 1.6 mm)
with BuildPart() as pca_bp:
    with Locations((55.0, PCB_Y0, 225.0)):
        Box(62.5, 1.6, 25.4, align=(Align.CENTER, Align.MIN, Align.CENTER))
    # 5V klemens bloğu (VOC+ / GND)
    with Locations((55.0, PCB_Y0 + 1.6, 232.0)):
        Box(12.0, 10.0, 8.0, align=(Align.CENTER, Align.MIN, Align.CENTER))
    # 16x3 servo pin başlığı
    with Locations((55.0, PCB_Y0 + 1.6, 218.0)):
        Box(46.0, 8.0, 6.0, align=(Align.CENTER, Align.MIN, Align.CENTER))
add_solid(pca_bp.part, "pca9685_servo_surucu", COL_PCB_PCA)

# 6.3 Güç Dağıtım & HC-SR04 Seviye Dönüştürücü Kartı (50 x 35 x 1.6 mm)
with BuildPart() as pwr_bp:
    with Locations((55.0, PCB_Y0, 155.0)):
        Box(50.0, 1.6, 35.0, align=(Align.CENTER, Align.MIN, Align.CENTER))
    # 5V 4A DC Jack + 1000uF tampon kondansatör + 1k/2k bölücü klemensi
    with Locations((70.0, PCB_Y0 + 1.6, 155.0)):
        Box(14.0, 11.0, 9.0, align=(Align.CENTER, Align.MIN, Align.CENTER))
    with Locations((42.0, PCB_Y0 + 1.6, 155.0)):
        Box(16.0, 9.0, 10.0, align=(Align.CENTER, Align.MIN, Align.CENTER))
add_solid(pwr_bp.part, "guc_ve_seviye_karti", COL_PCB_PWR)

# 6.4 Raspberry Pi Kamera Modülü v2 (üst kamera kulesine monteli, aşağı bakar)
with BuildPart() as cam_bp:
    with Locations((0.0, -10.0, Z_TOP - WALL - 16.0 - 1.6)):
        Box(25.0, 24.0, 1.6, align=(Align.CENTER, Align.CENTER, Align.MIN))
    with Locations((0.0, -10.0, Z_TOP - WALL - 16.0 - 1.6 - 6.0)):
        Cylinder(radius=4.5, height=6.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
add_solid(cam_bp.part, "raspberry_pi_kamera", COL_PCB_RPI)

# 6.5 HC-SR04 Ultrasonik Doluluk Sensörü (Cam bölmesi üst braketinin altında, aşağı bakar)
with BuildPart() as us_bp:
    us_y = -D_TOTAL / 2.0 + WALL + 12.0
    us_z = Z_DECK - 24.0
    with Locations((X_CAM, us_y, us_z - 1.6)):
        Box(45.0, 20.0, 1.6, align=(Align.CENTER, Align.CENTER, Align.MIN))
    for tx in (-13.0, 13.0):
        with Locations((X_CAM + tx, us_y, us_z - 1.6 - 12.0)):
            Cylinder(radius=8.0, height=12.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
add_solid(us_bp.part, "hc_sr04_ultrasonik_sensor", COL_METAL_PRT)

# 6.6 HC-SR501 PIR Hareket Sensörü (Üst başlık ön sağ paneli)
with BuildPart() as pir_dome_bp:
    Sphere(radius=11.0)
    with Locations((0.0, 0.0, 0.0)):
        Box(24.0, 12.0, 24.0, align=(Align.CENTER, Align.MIN, Align.CENTER), mode=Mode.SUBTRACT)

with BuildPart() as pir_bp:
    pir_x = 165.0
    pir_z = Z_DECK + 90.0
    pir_y_front = -D_TOTAL / 2.0 - 9.0
    with Locations((pir_x, -D_TOTAL / 2.0 - 6.0, pir_z)):
        Box(32.0, 3.0, 24.0, align=(Align.CENTER, Align.MAX, Align.CENTER))
    with Locations((pir_x, pir_y_front, pir_z)):
        add(pir_dome_bp.part)
add_solid(pir_bp.part, "hc_sr501_pir_sensor", COL_PIR_DOME)

# 6.7 16 mm Tetikleme Butonu (Üst başlık ön sol paneli)
with BuildPart() as btn_bp:
    btn_x = -165.0
    btn_z = Z_DECK + 90.0
    with Locations((btn_x, -D_TOTAL / 2.0 - 6.0, btn_z)):
        Box(22.0, 8.0, 22.0, align=(Align.CENTER, Align.MAX, Align.CENTER))
    with Locations((btn_x, -D_TOTAL / 2.0 - 14.0, btn_z)):
        Box(14.0, 5.0, 14.0, align=(Align.CENTER, Align.MAX, Align.CENTER))
add_solid(btn_bp.part, "tetikleme_butonu_gpio23", COL_BUTTON)


# =============================================================================
# 7. MONTAJ ÇIKTISI
# =============================================================================
result = Compound(label="akilli_cop_kovasi_montaj", children=solids)
