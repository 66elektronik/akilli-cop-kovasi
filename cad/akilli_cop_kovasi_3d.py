"""
Akıllı Çöp Kovası (Smart Trash Can) — Tam Otomatik Pan-Tilt Yönlendirmeli 3D CAD Montajı
Build123d / OpenCASCADE (STEP AP214 + STL + Görünüm Renderları)

Çalışma Prensibi (İnsan Müdahalesiz Tek Hazne -> Otomatik Yönlendirme):
  1. Kullanıcı çöpü üstteki TEK merkezi muayene tepsisine bırakır.
  2. HC-SR501 PIR sensör çöpü algılar; üst kemerdeki Pi Kamera v2 fotoğraf çeker.
  3. Raspberry Pi 3 (MobileNetV2 TFLite) sınıfı belirler: METAL / CAM / KAĞIT.
  4. Servo 1 (Pan / Yönlendirme — MG996R CH0) döner kuleyi ve oluğu ilgili bölmeye çevirir:
       - 30°  -> Sol Bölme (METAL)
       - 90°  -> Orta Bölme (CAM)
       - 150° -> Sağ Bölme (KAĞIT)
  5. Servo 2 (Tilt / Boşaltma — MG996R CH1) tepsiyi 35° eğerek çöpü ilgili kutuya kaydırır
     ve ardından yatay (90°) konumuna geri döner.
"""

import math
from build123d import *

# =============================================================================
# 1. PARAMETRİK ÖLÇÜLER (mm)
# =============================================================================
WALL = 4.0                  # Ana duvar kalınlığı
BASE_T = 6.0                # Alt taban kalınlığı

# Alt 3 bölmeli gövde (geniş ön 3 kutu + arka elektronik & servo kulesi)
BIN_R_OUT = 195.0           # Ana silindirik/yarım-dairesel dış yarıçap (Ø390 mm)
BIN_R_IN  = BIN_R_OUT - WALL
H_BIN     = 260.0           # Alt 3 bölmeli kova yüksekliği (Z: 0 .. 260)

# Merkezi döner kule (Pan-Tilt) konumu
HUB_X = 0.0
HUB_Y = 30.0                # Merkezden hafif arkada, ön 180° yaydaki 3 bölmeye eşit erişim
HUB_R = 46.0                # Merkez destek sütunu yarıçapı

# MG996R Servo ölçüleri
SERVO_L = 40.7
SERVO_W = 19.7
SERVO_H = 42.9

# Tepsi ve Kamera Kemeri yükseklikleri
Z_PAN_SERVO  = H_BIN - SERVO_H - 6.0   # 211.1 mm (Pan servo tabanı)
Z_TURRET     = H_BIN + 6.0             # 266.0 mm (Döner tabla tabanı)
Z_TRAY       = 332.0                   # Merkezi çöp koyma/muayene tepsisi seviyesi
Z_ARCH_TOP   = 478.0                   # Üst kamera kemeri tavanı

# Arka elektronik kutusu (silindir arka dış yüzüne Y = BIN_R_OUT'ta tam temas)
EBOX_W = 210.0
EBOX_D = 68.0
EBOX_H = 170.0
EBOX_Y0 = BIN_R_OUT                    # Y = 195.0..263.0 (0 mm çakışma, tam temas)
EBOX_Z0 = 60.0                         # Z: 60 .. 230

# Renk paleti
COL_BODY      = Color(0.86, 0.88, 0.91)   # Açık mat gri alt kova
COL_ARCH      = Color(0.38, 0.43, 0.50)   # Arduvaz gri kapalı üst gövde
COL_BEZEL     = Color(0.18, 0.62, 0.38)   # Yeşil çerçeveli çöp koyma ağzı
COL_TURRET    = Color(0.95, 0.62, 0.14)   # Turuncu/amber döner yönlendirme mekanizması
COL_TRAY      = Color(0.94, 0.96, 0.98)   # Beyaz merkezi çöp koyma tepsisi
COL_EBOX      = Color(0.28, 0.32, 0.38)   # Arka elektronik kutusu
COL_METAL_BIN = Color(0.50, 0.54, 0.60)   # Metal bölmesi (Çelik gri)
COL_CAM_BIN   = Color(0.16, 0.62, 0.36)   # Cam bölmesi (Yeşil)
COL_KAGIT_BIN = Color(0.16, 0.48, 0.80)   # Kağıt bölmesi (Mavi)
COL_SERVO     = Color(0.12, 0.12, 0.14)   # Siyah MG996R servo
COL_PCB_RPI   = Color(0.08, 0.45, 0.20)   # Raspberry Pi yeşil PCB
COL_PCB_PCA   = Color(0.10, 0.30, 0.68)   # PCA9685 mavi PCB
COL_PCB_PWR   = Color(0.62, 0.14, 0.16)   # Güç/Seviye kartı kırmızı PCB
COL_METAL_PRT = Color(0.75, 0.78, 0.80)   # Ultrasonik sensör metal
COL_PIR_DOME  = Color(0.96, 0.96, 0.92)   # Beyaz PIR Fresnel kubbe
COL_BUTTON    = Color(0.85, 0.18, 0.15)   # Kırmızı buton

solids = []

def add_solid(shape, name, color):
    shape.label = name
    shape.color = color
    solids.append(shape)


# =============================================================================
# 2. ALT 3 BÖLMELİ RADYAL KOVA GÖVDESİ (METAL / CAM / KAĞIT) + MERKEZ SÜTUN
# =============================================================================
with BuildPart() as base_bp:
    # Ana silindirik dış gövde
    Cylinder(radius=BIN_R_OUT, height=H_BIN, align=(Align.CENTER, Align.CENTER, Align.MIN))
    # İç boşluk
    with Locations((0.0, 0.0, BASE_T)):
        Cylinder(radius=BIN_R_IN, height=H_BIN - BASE_T + 1.0,
                 align=(Align.CENTER, Align.CENTER, Align.MIN), mode=Mode.SUBTRACT)

    # 3 radyal bölme duvarı (120° aralıklı: Sol=METAL, Orta-Ön=CAM, Sağ=KAĞIT)
    # Duvar açıları: -120° (sol-ön/sol-arka), -60° (sol/orta), +60° (orta/sağ), +120° (sağ-arka)
    # Ön 180° üç eşit 60° sektöre bölünür:
    #   METAL: -90° .. -30°  (merkez -60° = Pan 30°)
    #   CAM:   -30° .. +30°  (merkez   0° = Pan 90°)
    #   KAĞIT: +30° .. +90°  (merkez +60° = Pan 150°)
    # Arka 180° duvarla kapatılır (merkez sütun + kablo/elektronik bölgesi)
    for deg in (-90.0, -30.0, 30.0, 90.0):
        # -Y yönü 0° (ön yüz) olacak şekilde radyal duvar
        rad = math.radians(deg)
        # Duvar merkezden (0,0) dış çepere (BIN_R_IN) uzanır
        wall_len = BIN_R_IN
        cx = (wall_len / 2.0) * math.sin(rad)
        cy = -(wall_len / 2.0) * math.cos(rad)
        with Locations((cx, cy, BASE_T)):
            with Locations(Rotation(0, 0, deg)):
                Box(WALL, wall_len, H_BIN - BASE_T, align=(Align.CENTER, Align.CENTER, Align.MIN))

    # Merkez Pan-Servo taşıyıcı sütunu (0, 0 merkezinde tam rijit)
    with Locations((0.0, 0.0, BASE_T)):
        Cylinder(radius=HUB_R, height=H_BIN - BASE_T, align=(Align.CENTER, Align.CENTER, Align.MIN))
    # Pan servo yuvası oyuğu (üstten aşağı)
    with Locations((0.0, 0.0, Z_PAN_SERVO)):
        Box(SERVO_L + 1.0, SERVO_W + 1.0, SERVO_H + 10.0,
            align=(Align.CENTER, Align.CENTER, Align.MIN), mode=Mode.SUBTRACT)

    # Üst çevre flanş halkası (Kamera kemeri oturma yüzeyi)
    with Locations((0.0, 0.0, H_BIN - 8.0)):
        Cylinder(radius=BIN_R_OUT + 8.0, height=8.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
        with Locations((0.0, 0.0, -0.5)):
            Cylinder(radius=BIN_R_IN, height=9.0, align=(Align.CENTER, Align.CENTER, Align.MIN), mode=Mode.SUBTRACT)

    # HC-SR04 ultrasonik sensör iç braketi (Cam bölmesi ön üst duvarında)
    with Locations((0.0, -BIN_R_IN + 12.0, H_BIN - 24.0)):
        Box(48.0, 24.0, 4.0, align=(Align.CENTER, Align.CENTER, Align.MIN))

    # 4 adet alt ayak
    for deg in (45.0, 135.0, 225.0, 315.0):
        rad = math.radians(deg)
        with Locations(((BIN_R_OUT - 24.0) * math.cos(rad), (BIN_R_OUT - 24.0) * math.sin(rad), -8.0)):
            Cylinder(radius=14.0, height=8.0, align=(Align.CENTER, Align.CENTER, Align.MIN))

add_solid(base_bp.part, "alt_3_bolmeli_kova_govdesi", COL_BODY)

# 3 Bölme Renkli Ön Tanıtım Plakaları (Metal -60°, Cam 0°, Kağıt +60°)
for deg, pname, pcol in (
    (-60.0, "plaka_metal_sol",   COL_METAL_BIN),
    (  0.0, "plaka_cam_orta",    COL_CAM_BIN),
    ( 60.0, "plaka_kagit_sag",   COL_KAGIT_BIN),
):
    rad = math.radians(deg)
    r_badge = BIN_R_OUT + 2.0
    bx = r_badge * math.sin(rad)
    by = -r_badge * math.cos(rad)
    with BuildPart() as b_bp:
        with Locations((bx, by, 170.0)):
            with Locations(Rotation(0, 0, deg)):
                Box(76.0, 4.0, 38.0, align=(Align.CENTER, Align.CENTER, Align.CENTER))
    add_solid(b_bp.part, pname, pcol)


# =============================================================================
# 3. SERVO 1: PAN / YÖNLENDİRME SERVOSU (MG996R — CH0: 30° / 90° / 150°)
# =============================================================================
with BuildPart() as pan_srv_bp:
    with Locations((0.0, 0.0, Z_PAN_SERVO)):
        Box(SERVO_L, SERVO_W, SERVO_H, align=(Align.CENTER, Align.CENTER, Align.MIN))
        # Montaj kulakları (sütun üst yüzeyine tam temas: Z = H_BIN)
        with Locations((0.0, 0.0, H_BIN - Z_PAN_SERVO)):
            Box(54.0, SERVO_W, 2.5, align=(Align.CENTER, Align.CENTER, Align.MIN))
        # Çıkış mili (merkez eksende yukarı uzanır -> Z_TURRET = 266.0 mm)
        with Locations((0.0, 0.0, SERVO_H)):
            Cylinder(radius=3.5, height=(Z_TURRET - (Z_PAN_SERVO + SERVO_H)),
                     align=(Align.CENTER, Align.CENTER, Align.MIN))
add_solid(pan_srv_bp.part, "servo1_pan_yonlendirme_ch0", COL_SERVO)


# =============================================================================
# 4. DÖNER YÖNLENDİRME KULESİ & OLUK (PAN TURRET + CHUTE)
# =============================================================================
# Pan açısı 90° (orta / CAM bölmesine -Y yönünde dönük nominal konum)
with BuildPart() as turret_bp:
    # Döner taban diski (Pan servo miline tam oturur: Z = Z_TURRET)
    with Locations((0.0, 0.0, Z_TURRET)):
        Cylinder(radius=42.0, height=8.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
    # İki yan dikme (Tilt servosunu ve merkezi tepsi menteşesini taşır)
    for sx in (-32.0, 32.0):
        with Locations((sx, 0.0, Z_TURRET + 8.0)):
            Box(8.0, 42.0, 56.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
    # Tilt servo montaj bloğu (sağ dikmenin iç yüzünde, Z = Z_TURRET + 20)
    with Locations((18.0, 0.0, Z_TURRET + 18.0)):
        Box(20.0, 24.0, 12.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
    # Ön yönlendirme kaydırak oluğu (-Y yönüne, hedef bölmeye doğru AŞAĞI eğimli + kuleye rijit bağlı)
    with Locations((0.0, -38.0, Z_TURRET)):
        Box(44.0, 26.0, 36.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
    with Locations((0.0, -76.0, Z_TURRET + 14.0)):
        with Locations(Rotation(22, 0, 0)):
            Box(88.0, 96.0, 4.0, align=(Align.CENTER, Align.CENTER, Align.CENTER))
            # Yan kılavuz kanatları (çöpün yan bölmeye taşmasını önler)
            for sx in (-42.0, 42.0):
                with Locations((sx, 0.0, 12.0)):
                    Box(4.0, 96.0, 22.0, align=(Align.CENTER, Align.CENTER, Align.CENTER))
add_solid(turret_bp.part, "doner_yonlendirme_kulesi_ve_oluk", COL_TURRET)


# =============================================================================
# 5. SERVO 2: TİLT / BOŞALTMA SERVOSU (MG996R — CH1: 90° YATAY / 35° DÖKÜM)
# =============================================================================
TILT_SRV_Z = Z_TURRET + 30.0
with BuildPart() as tilt_srv_bp:
    # Tilt servosu dikme üzerindeki montaj bloğunun üstünde yatay eksende oturur
    with Locations((18.0, 0.0, TILT_SRV_Z)):
        Box(19.7, 40.7, 30.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
    # Tilt çıkış mili (yukarı tepsi menteşe bloğuna bağlanır)
    with Locations((18.0, 0.0, TILT_SRV_Z + 30.0)):
        Cylinder(radius=3.5, height=(Z_TRAY - (TILT_SRV_Z + 30.0)),
                 align=(Align.CENTER, Align.CENTER, Align.MIN))
add_solid(tilt_srv_bp.part, "servo2_tilt_bosaltma_ch1", COL_SERVO)


# =============================================================================
# 6. MERKEZİ ÇÖP KOYMA / MUAYENE TEPSİSİ (TEK GİRİŞ HAZNESİ)
# =============================================================================
with BuildPart() as tray_bp:
    # Ana dairesel/kare muayene tepsisi (Z = Z_TRAY, kamera tam üstten görür)
    with Locations((0.0, 0.0, Z_TRAY)):
        Box(132.0, 132.0, 4.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
    # 3 kenar koruma kenarlığı (ön -Y kenarı açık: tilt olunca çöp oluğa kayar!)
    with Locations((0.0, 64.0, Z_TRAY + 4.0)):
        Box(132.0, 4.0, 18.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
    for sx in (-64.0, 64.0):
        with Locations((sx, 0.0, Z_TRAY + 4.0)):
            Box(4.0, 132.0, 18.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
    # Sol dikmeye oturan menteşe pimi (Z_TURRET + 64 = 330 -> Z_TRAY = 332)
    with Locations((-32.0, 0.0, Z_TURRET + 64.0)):
        Box(8.0, 14.0, Z_TRAY - (Z_TURRET + 64.0), align=(Align.CENTER, Align.CENTER, Align.MIN))
add_solid(tray_bp.part, "merkez_cop_koyma_tepsisi", COL_TRAY)


# =============================================================================
# 7. KAPALI ÜST GÖVDE & SADECE MATERYAL KOYMA PENCERESİ (ENCLOSED UPPER HOOD)
# =============================================================================
WIN_W = 148.0               # Sadece materyal koyma açıklığı genişliği
WIN_H = 92.0                # Sadece materyal koyma açıklığı yüksekliği
WIN_Z0 = Z_TRAY + 2.0       # Tepsi üst hizasından başlar (Z: 334 .. 426)

with BuildPart() as hood_bp:
    # Tam kapalı silindirik üst dış kabuk (Z = H_BIN .. Z_ARCH_TOP, üst tavan dahil kapalı!)
    with Locations((0.0, 0.0, H_BIN)):
        Cylinder(radius=BIN_R_OUT, height=Z_ARCH_TOP - H_BIN,
                 align=(Align.CENTER, Align.CENTER, Align.MIN))
    # İç hacim oyuğu (üst tavan WALL*1.5 = 6 mm kalınlığında kapalı kalır)
    with Locations((0.0, 0.0, H_BIN)):
        Cylinder(radius=BIN_R_IN, height=(Z_ARCH_TOP - H_BIN) - 6.0,
                 align=(Align.CENTER, Align.CENTER, Align.MIN), mode=Mode.SUBTRACT)

    # SADECE materyali merkezi tepsiye koyacağımız ön giriş penceresi (-Y ön yüz)
    with Locations((0.0, -BIN_R_OUT - 10.0, WIN_Z0 - 4.0)):
        Box(WIN_W, 45.0, WIN_H + 4.0, align=(Align.CENTER, Align.MIN, Align.MIN), mode=Mode.SUBTRACT)

    # Tavan iç merkezinde Pi Kamera montaj yuvası (tam tepsi merkezinin üstünde, kapalı tavan altında)
    with Locations((0.0, 0.0, Z_ARCH_TOP - 6.0 - 12.0)):
        Box(40.0, 40.0, 12.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
        with Locations((0.0, 0.0, -1.0)):
            Cylinder(radius=7.0, height=13.0, align=(Align.CENTER, Align.CENTER, Align.MIN), mode=Mode.SUBTRACT)

    # Ön yüzde PIR sensör (+14°) ve Buton (-14°) için düz montaj kaideleri (tam düzlemsel oturma)
    for m_deg, mw, mh in ((14.0, 28.0, 24.0), (-14.0, 20.0, 20.0)):
        m_rad = math.radians(m_deg)
        mr = BIN_R_OUT - 1.0   # Silindir duvarına 3 mm gömülü, dışarı +2 mm düz yüzey çıkarır (r_dış = BIN_R_OUT + 2.0)
        with Locations((mr * math.sin(m_rad), -mr * math.cos(m_rad), WIN_Z0 + WIN_H + 22.0)):
            with Locations(Rotation(0, 0, m_deg)):
                Box(mw, 6.0, mh, align=(Align.CENTER, Align.CENTER, Align.CENTER))

add_solid(hood_bp.part, "kapali_ust_govde_tek_girisli", COL_ARCH)

# Giriş penceresi alt/yan yönlendirme tüneli (materyali doğrudan merkezi tepsiye yönlendirir, iç kısmı kapatır)
with BuildPart() as bezel_bp:
    # Pencere kesimi içinde kalan tünel tabanı (Y: -182 .. -70, tepsi önü -66 mm ile çakışmaz)
    sill_y_front = -182.0
    sill_depth = 182.0 - 70.0
    with Locations((0.0, sill_y_front, WIN_Z0 - 4.0)):
        Box(WIN_W, sill_depth, 4.0, align=(Align.CENTER, Align.MIN, Align.MIN))
    # Sol ve sağ yan kılavuz duvarları (materyalin yanlara düşmesini önler, sadece tepsi açık görünür)
    for sx in (-(WIN_W / 2.0 - 2.0), +(WIN_W / 2.0 - 2.0)):
        with Locations((sx, -175.0, WIN_Z0)):
            Box(4.0, 175.0 - 70.0, WIN_H, align=(Align.CENTER, Align.MIN, Align.MIN))
add_solid(bezel_bp.part, "materyal_giris_agzi_kilavuzu", COL_BEZEL)


# =============================================================================
# 8. ARKA ELEKTRONİK KUTUSU (HAVALANDIRMALI + STANDOFF'LU)
# =============================================================================
with BuildPart() as ebox_bp:
    with Locations((0.0, EBOX_Y0, EBOX_Z0)):
        Box(EBOX_W, EBOX_D, EBOX_H, align=(Align.CENTER, Align.MIN, Align.MIN))
    # İç oyuk
    with Locations((0.0, EBOX_Y0 + WALL, EBOX_Z0 + WALL)):
        Box(EBOX_W - 2 * WALL, EBOX_D - 2 * WALL, EBOX_H - 2 * WALL,
            align=(Align.CENTER, Align.MIN, Align.MIN), mode=Mode.SUBTRACT)
    # Yan havalandırma yarıkları
    for sx in (-1, 1):
        for kz in range(5):
            with Locations((sx * (EBOX_W / 2.0 - 2.0), EBOX_Y0 + EBOX_D / 2.0, EBOX_Z0 + 35.0 + kz * 20.0)):
                Box(10.0, 28.0, 6.0, align=(Align.CENTER, Align.CENTER, Align.CENTER), mode=Mode.SUBTRACT)
    # İç montaj yükseltme ayakları (standoffs)
    standoff_y0 = EBOX_Y0 + WALL
    for sx, sz in (
        (-82.0, 122.0), (-18.0, 122.0), (-82.0, 168.0), (-18.0, 168.0),   # RPi 3
        (24.0, 165.0),  (76.0, 165.0),  (24.0, 185.0),  (76.0, 185.0),   # PCA9685
        (30.0, 96.0),   (70.0, 96.0),   (30.0, 122.0),  (70.0, 122.0),   # Güç/Seviye kartı
    ):
        with Locations((sx, standoff_y0, sz)):
            Box(6.0, 8.0, 6.0, align=(Align.CENTER, Align.MIN, Align.CENTER))
add_solid(ebox_bp.part, "arka_elektronik_kutusu", COL_EBOX)


# =============================================================================
# 9. ELEKTRONİK MODÜLLER (RPi 3, PCA9685, GÜÇ KARTI, KAMERA, SENSÖRLER)
# =============================================================================
PCB_Y0 = EBOX_Y0 + WALL + 8.0

# 9.1 Raspberry Pi 3 Model B/B+
with BuildPart() as rpi_bp:
    with Locations((-50.0, PCB_Y0, 145.0)):
        Box(85.0, 1.6, 56.0, align=(Align.CENTER, Align.MIN, Align.CENTER))
    with Locations((-50.0, PCB_Y0 + 1.6, 168.0)):
        Box(51.0, 8.5, 5.0, align=(Align.CENTER, Align.MIN, Align.CENTER))
    with Locations((-15.0, PCB_Y0 + 1.6, 132.0)):
        Box(16.0, 14.0, 14.0, align=(Align.CENTER, Align.MIN, Align.CENTER))
    with Locations((-15.0, PCB_Y0 + 1.6, 150.0)):
        Box(16.0, 14.0, 14.0, align=(Align.CENTER, Align.MIN, Align.CENTER))
add_solid(rpi_bp.part, "raspberry_pi_3", COL_PCB_RPI)

# 9.2 PCA9685 16-Kanal I2C Servo Sürücü
with BuildPart() as pca_bp:
    with Locations((50.0, PCB_Y0, 175.0)):
        Box(62.5, 1.6, 25.4, align=(Align.CENTER, Align.MIN, Align.CENTER))
    with Locations((50.0, PCB_Y0 + 1.6, 182.0)):
        Box(12.0, 9.0, 8.0, align=(Align.CENTER, Align.MIN, Align.CENTER))
    with Locations((50.0, PCB_Y0 + 1.6, 168.0)):
        Box(46.0, 8.0, 6.0, align=(Align.CENTER, Align.MIN, Align.CENTER))
add_solid(pca_bp.part, "pca9685_servo_surucu", COL_PCB_PCA)

# 9.3 Güç Dağıtım & Seviye Dönüştürücü Kartı (50 x 35 mm)
with BuildPart() as pwr_bp:
    with Locations((50.0, PCB_Y0, 109.0)):
        Box(50.0, 1.6, 35.0, align=(Align.CENTER, Align.MIN, Align.CENTER))
    with Locations((64.0, PCB_Y0 + 1.6, 109.0)):
        Box(14.0, 10.0, 9.0, align=(Align.CENTER, Align.MIN, Align.CENTER))
    with Locations((38.0, PCB_Y0 + 1.6, 109.0)):
        Box(16.0, 8.5, 10.0, align=(Align.CENTER, Align.MIN, Align.CENTER))
add_solid(pwr_bp.part, "guc_ve_seviye_karti", COL_PCB_PWR)

# 9.4 Raspberry Pi Kamera Modülü v2 (kapalı üst tavan altında, merkezi tepsiye dikey bakar)
CAM_MOUNT_Z = Z_ARCH_TOP - 6.0 - 12.0
with BuildPart() as cam_bp:
    with Locations((0.0, 0.0, CAM_MOUNT_Z - 1.6)):
        Box(25.0, 24.0, 1.6, align=(Align.CENTER, Align.CENTER, Align.MIN))
    with Locations((0.0, 0.0, CAM_MOUNT_Z - 1.6 - 6.0)):
        Cylinder(radius=4.5, height=6.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
add_solid(cam_bp.part, "raspberry_pi_kamera", COL_PCB_RPI)

# 9.5 HC-SR04 Ultrasonik Doluluk Sensörü (Cam bölmesi üst braketinde)
with BuildPart() as us_bp:
    us_y = -BIN_R_IN + 12.0
    us_z = H_BIN - 24.0
    with Locations((0.0, us_y, us_z - 1.6)):
        Box(45.0, 20.0, 1.6, align=(Align.CENTER, Align.CENTER, Align.MIN))
    for tx in (-13.0, 13.0):
        with Locations((tx, us_y, us_z - 1.6 - 12.0)):
            Cylinder(radius=8.0, height=12.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
add_solid(us_bp.part, "hc_sr04_ultrasonik_sensor", COL_METAL_PRT)

# 9.6 HC-SR501 PIR Hareket Sensörü (Üst kapalı gövde ön yüzünde, giriş penceresinin hemen üst sağında!)
with BuildPart() as pir_dome_bp:
    Sphere(radius=11.0)
    with Locations((0.0, 0.0, 0.0)):
        Box(24.0, 14.0, 24.0, align=(Align.CENTER, Align.MIN, Align.CENTER), mode=Mode.SUBTRACT)

with BuildPart() as pir_local_bp:
    Box(28.0, 3.0, 24.0, align=(Align.CENTER, Align.MAX, Align.CENTER))
    with Locations((0.0, -3.0, 0.0)):
        add(pir_dome_bp.part)

pir_deg = 14.0
pir_rad = math.radians(pir_deg)
pir_seat_r = BIN_R_OUT + 2.0
with BuildPart() as pir_bp:
    with Locations((pir_seat_r * math.sin(pir_rad), -pir_seat_r * math.cos(pir_rad), WIN_Z0 + WIN_H + 22.0)):
        with Locations(Rotation(0, 0, pir_deg)):
            add(pir_local_bp.part)
add_solid(pir_bp.part, "hc_sr501_pir_sensor", COL_PIR_DOME)

# 9.7 16 mm Manuel Tetikleme Butonu (Giriş penceresinin üst solunda)
with BuildPart() as btn_local_bp:
    Box(20.0, 6.0, 20.0, align=(Align.CENTER, Align.MAX, Align.CENTER))
    with Locations((0.0, -6.0, 0.0)):
        Box(12.0, 5.0, 12.0, align=(Align.CENTER, Align.MAX, Align.CENTER))

btn_deg = -14.0
btn_rad = math.radians(btn_deg)
btn_seat_r = BIN_R_OUT + 2.0
with BuildPart() as btn_bp:
    with Locations((btn_seat_r * math.sin(btn_rad), -btn_seat_r * math.cos(btn_rad), WIN_Z0 + WIN_H + 22.0)):
        with Locations(Rotation(0, 0, btn_deg)):
            add(btn_local_bp.part)
add_solid(btn_bp.part, "tetikleme_butonu_gpio23", COL_BUTTON)


# =============================================================================
# 10. MONTAJ ÇIKTISI
# =============================================================================
result = Compound(label="akilli_cop_kovasi_otomatik_pan_tilt", children=solids)
