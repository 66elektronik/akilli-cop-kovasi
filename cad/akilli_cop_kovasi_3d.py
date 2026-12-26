"""
Akıllı Çöp Kovası — Tam Çalışan Düşürme Mekanizmalı, Kablo Kanallı ve
3D Yazıcıya Uygun Modüler Parametrik 3D CAD Tasarımı (Build123d / OpenCASCADE)

Öne Çıkan Mühendislik Özellikleri:
  1. GERÇEK ÇALIŞAN 2 AŞAMALI DÜŞÜRME & YÖNLENDİRME MEKANİZMASI (Kablo Dolanmasız!):
     - Kullanıcı materyali öndeki TEK giriş penceresinden (110x80 mm) içeri bırakır.
     - Materyal, Ø124 mm dikey boğaz içindeki merkez-milli Düşürme Klapesi (Ø118 mm Tilt Tabla)
       üzerinde durur. Üst kapalı tavandaki Pi Kamera v2 (100 mm mesafeden) fotoğraf çeker.
     - Servo 1 (Pan / CH0 — sabit merkez kaidede): Döner Yönlendirme Oluğunu (38.5° dik eğimli,
       yan duvarlı) hedef çekmece kutusunun (30° Metal / 90° Cam / 150° Kağıt) ağzına çevirir.
     - Servo 2 (Tilt / CH1 — sabit sağ yan yuvada, dönmez -> kablo ASLA dolanmaz!):
       Düşürme klapesini X-ekseni etrafında 65° eğer. Arka itici çıkıntı materyali iter;
       materyal dikey boğazdan döner oluğa düşer ve 38.5° kaydıraktan ilgili kutuya kayar!
  2. TAM KAPALI DIŞ GÖVDE + ÇIKARILABİLİR 3 ÇEKMECE KUTU:
     - Üst tavan tamamen kapalıdır; sadece öndeki materyal koyma penceresi açıktır.
     - Metal, Cam ve Kağıt kutuları dışarıdan kapalı üst omuzludur; dolunca tutamağından
       çekмеce gibi dışarı çekilip boşaltılır.
  3. TAM MODELLENMİŞ KABLO KANALLARI (Kablo Yolu %100 Açık ve Hizalı):
     - Üst Kapak CSI Şerit Kablo Kanalı (24x5 mm) -> Arka Dikey Kablo Bacasına bağlanır.
     - PIR ve Buton kablo delikleri (Ø8 mm) + Tilt Servo kablo kanalı (12x10 mm) -> Arka Dikey
       Kablo Bacasına (26x14 mm iç boşluk) birleşir ve Arka Elektronik Kutusunun üst portuna iner.
     - Merkez Pan Servo & HC-SR04 Alt Kablo Tüneli (18x16 mm) -> Arka omurga içinden doğrudan
       Arka Elektronik Kutusunun alt portuna açılır.
  4. %100 3D YAZICI UYUMLU (10 Ayrı Parça — Tümü <= 218x218x230 mm, Standart Ender-3 / Bambu / Prusa!):
     - Betik çalıştırıldığında tam montajın yanı sıra `cad/parcalar_3d_baski/` klasörüne
       10 adet basılabilir parçanın her birini ayrı `.stl` ve `.step` olarak kaydeder.
"""

import os
import math
from build123d import *

# Mod: Ortam değişkeni ile "dump" (65° boşaltma anı testi) veya "closed" (standart montaj) seçilebilir
POSE_MODE = os.environ.get("AKILLI_KOVA_POSE", "closed")   # "closed" | "dump"
EXPORT_PARTS = os.environ.get("AKILLI_KOVA_EXPORT_PARTS", "1") == "1"

OUT_DIR = os.path.dirname(os.path.abspath(__file__))
PARTS_DIR = os.path.join(OUT_DIR, "parcalar_3d_baski")

# =============================================================================
# 1. PARAMETRİK ÖLÇÜLER (mm) — TÜM BASILABİLİR PARÇALAR <= 218 x 218 x 230 mm
# =============================================================================
WALL = 4.0
BASE_T = 5.0

# Alt merkez kaide + 3 çıkarılabilir çekmece kutu
R_PED_OUT   = 38.0          # Merkez Pan servo sütunu dış yarıçapı
R_TOWER_OUT = 102.0         # Üst kapalı ayrıştırma kulesi dış yarıçapı (Ø204 mm)
R_TOWER_IN  = R_TOWER_OUT - WALL   # 98.0 mm
R_BUCKET_OUT = 156.0        # Çıkarılabilir çekmece kutuların dış yarıçapı (Ø312 mm)
H_LOWER     = 208.0         # Alt kat yüksekliği (Z: 0 .. 208)

# Üst kapalı ayrıştırma kulesi
Z_TOWER_BOT = H_LOWER       # 208.0 mm
H_TOWER     = 226.0         #<= 250 mm yazıcı limiti! (Z: 208 .. 434)
Z_TOWER_TOP = Z_TOWER_BOT + H_TOWER   # 434.0 mm
H_LID       = 16.0          # Üst kapalı kamera kapağı (Z: 434 .. 450)

# Düşürme boğazı & Tilt klapesi (Merkez-milli Ø118 mm döner tabla)
R_THROAT    = 62.0          # Ø124 mm dikey düşürme boğazı yarıçapı
R_DISC      = 58.5          # Ø117 mm düşürme klapesi yarıçapı (3.5 mm çevre boşluğu - sıkışmaz!)
Z_TILT_AXIS = 338.0         # Tilt klapesi yatay dönme ekseni
Z_CHUTE_TOP = 274.0         # Döner oluk üst huni ağzı (65° eğik klape alt ucu 282 mm -> 8 mm net boşluk!)

# Tek ön materyal koyma penceresi (Sadece burası açık!)
WIN_W       = 108.0
WIN_H       = 74.0
WIN_Z0      = 344.0         # Z: 344 .. 418 (üstte 16 mm tam kapalı çember kalır)

# Arka dikey kablo bacası (Y: +98 .. +116) ve Arka elektronik kutusu (Y: +116 .. +186)
RACEWAY_Y0  = R_TOWER_IN    # 98.0 mm
RACEWAY_Y1  = 116.0         # Omurga ve kule arka düzlemi (Toplam Y = -102..+116 = 218 mm <= 220 mm!)
RACEWAY_W   = 36.0          # İç kablo kanalı: 26 x 14 mm (CSI kamera şeridi rahatça geçer)

EBOX_W      = 184.0
EBOX_D      = 68.0          # Y: 116 .. 184
EBOX_H      = 188.0         # Z: 36 .. 224 (hem alt kablo tüneline hem üst kablo bacasına birleşir!)
EBOX_Y0     = RACEWAY_Y1    # 116.0 mm
EBOX_Z0     = 36.0

# MG996R Servo ölçüleri
SRV_L = 40.7
SRV_W = 19.7
SRV_H = 42.9

# Poz açıları
PAN_DEG  = -65.0 if POSE_MODE == "dump" else 0.0    # 0°=Cam(Ön), -65°=Metal(Sol), +65°=Kağıt(Sağ)
TILT_DEG = 65.0  if POSE_MODE == "dump" else 0.0    # 0°=Yatay Muayene, 65°=Aktif Düşürme!

# Renkler
COL_BASE      = Color(0.30, 0.34, 0.40)   # Koyu gri merkez şasi & kablo omurgası
COL_METAL_BIN = Color(0.56, 0.60, 0.66)   # Metal çekmece kutusu (Çelik gri)
COL_CAM_BIN   = Color(0.16, 0.64, 0.38)   # Cam çekmece kutusu (Yeşil)
COL_KAGIT_BIN = Color(0.16, 0.50, 0.82)   # Kağıt çekmece kutusu (Mavi)
COL_CHUTE     = Color(0.95, 0.58, 0.12)   # Turuncu döner yönlendirme oluğu
COL_TOWER     = Color(0.85, 0.88, 0.92)   # Açık modern gri kapalı üst kule
COL_LID       = Color(0.24, 0.28, 0.34)   # Antrasit kapalı üst kamera kapağı
COL_DISC      = Color(0.96, 0.97, 0.98)   # Beyaz düşürme klapesi (kamera kontrastı için!)
COL_EBOX      = Color(0.22, 0.26, 0.32)   # Arka elektronik kutusu
COL_ELID      = Color(0.32, 0.37, 0.44)   # Elektronik kutusu arka kapağı
COL_SERVO     = Color(0.12, 0.12, 0.14)   # MG996R siyah servo
COL_PCB_RPI   = Color(0.08, 0.46, 0.20)   # Raspberry Pi 3 yeşil PCB
COL_PCB_PCA   = Color(0.10, 0.32, 0.70)   # PCA9685 mavi PCB
COL_PCB_PWR   = Color(0.64, 0.14, 0.16)   # Güç/Seviye kartı kırmızı PCB
COL_SENSOR    = Color(0.76, 0.79, 0.82)   # HC-SR04 ultrasonik
COL_PIR       = Color(0.95, 0.95, 0.90)   # HC-SR501 PIR
COL_BTN       = Color(0.86, 0.16, 0.14)   # Kırmızı buton

assembly_solids = []
printable_parts = []   # (filename_stem, solid_in_print_orientation)


def register_part(shape, label, color, printable_stem=None, print_rot=(0, 0, 0)):
    shape.label = label
    shape.color = color
    assembly_solids.append(shape)
    if printable_stem:
        printable_parts.append((printable_stem, shape, print_rot))


# =============================================================================
# PARÇA 01: MERKEZ TABAN, PAN SERVO SÜTUNU, 4 KILAVUZ KOLON VE ALT KABLO OMURGASI
# Boyut: ~204 x 214 x 208 mm -> 220x220x250 mm yazıcıda desteksiz tek parça basılır!
# =============================================================================
Z_PAN_SRV_BOT = 160.0   # Pan servo tabanı (Z: 160 .. 202.9, mil ucu Z = 212)

with BuildPart() as p01_bp:
    # Merkez dairesel taban plağı
    Cylinder(radius=60.0, height=BASE_T, align=(Align.CENTER, Align.CENTER, Align.MIN))
    # Merkez Pan Servo taşıyıcı sütunu
    with Locations((0.0, 0.0, BASE_T)):
        Cylinder(radius=R_PED_OUT, height=H_LOWER - BASE_T, align=(Align.CENTER, Align.CENTER, Align.MIN))

    # 4 adet radyal taşıyıcı kolon & çekmece kılavuz duvarı (-97.5°, -32.5°, +32.5°, +97.5°)
    # Üst kapalı kuleyi (R=102) taşır ve 3 çekmece kutuyu (-65°, 0°, +65°) ayırır
    for deg in (-97.5, -32.5, 32.5, 97.5):
        rad = math.radians(deg)
        r_mid = (R_PED_OUT - 2.0 + R_TOWER_OUT) / 2.0
        r_len = R_TOWER_OUT - (R_PED_OUT - 2.0)
        with Locations((r_mid * math.sin(rad), -r_mid * math.cos(rad), 0.0)):
            with Locations(Rotation(0, 0, deg)):
                Box(6.0, r_len, H_LOWER, align=(Align.CENTER, Align.CENTER, Align.MIN))

    # Arka omurga & kablo tüneli gövdesi (Y: 0 .. 116, X: -26 .. +26, Z: 0 .. H_LOWER)
    with Locations((0.0, 0.0, 0.0)):
        Box(52.0, RACEWAY_Y1, H_LOWER, align=(Align.CENTER, Align.MIN, Align.MIN))

    # (HC-SR04 artık üst kulenin iç alt rafında, döner oluğun dışında R=88 mm'de yer alır — sıfır çakışma!)

    # --- OYUKLAR VE KABLO KANALLARI ---
    # 1) Pan Servo (MG996R) dikey montaj yuvası (üstten geçmeli, kulaklar Z=188'e oturur)
    with Locations((0.0, 0.0, Z_PAN_SRV_BOT)):
        Box(SRV_W + 1.2, SRV_L + 1.2, H_LOWER - Z_PAN_SRV_BOT + 2.0,
            align=(Align.CENTER, Align.CENTER, Align.MIN), mode=Mode.SUBTRACT)
    with Locations((0.0, 0.0, Z_PAN_SRV_BOT + 28.0)):
        Box(SRV_W + 1.2, 55.0, H_LOWER - (Z_PAN_SRV_BOT + 28.0) + 2.0,
            align=(Align.CENTER, Align.CENTER, Align.MIN), mode=Mode.SUBTRACT)

    # 2) Alt Kablo Tüneli: Pan servo yuvasından arka elektronik kutusuna kesintisiz 18x20 mm tünel!
    with Locations((0.0, 0.0, 46.0)):
        Box(18.0, RACEWAY_Y1 + 4.0, 20.0, align=(Align.CENTER, Align.MIN, Align.MIN), mode=Mode.SUBTRACT)
    # Pan servo tabanından alt kablo tüneline dikey kablo iniş bacası
    with Locations((0.0, 12.0, 46.0)):
        Box(16.0, 18.0, Z_PAN_SRV_BOT - 46.0 + 4.0,
            align=(Align.CENTER, Align.CENTER, Align.MIN), mode=Mode.SUBTRACT)

register_part(p01_bp.part, "01_merkez_taban_ve_kablo_omurgasi", COL_BASE,
              "01_merkez_taban_ve_kablo_omurgasi")


# =============================================================================
# PARÇA 02, 03, 04: ÇIKARILABİLİR 3 ÇEKMECE ÇÖP KUTUSU (METAL / CAM / KAĞIT)
# Her biri 57° dilim, R = 42..156 mm, H = 204 mm -> Boyut: ~152 x 122 x 204 mm!
# Dış kısmı (R = 103..156) kapalı üst tavanlı + tutamaklı; iç kısmı (R = 42..100) döner oluk altında açık!
# =============================================================================
def make_sector_bucket(center_deg: float):
    half_ang = 27.5   # Kolonlarla arada 2.5° rahat kayma boşluğu (sürtünmez!)
    a1 = center_deg - half_ang
    a2 = center_deg + half_ang
    h_bkt = H_LOWER - 4.0   # 204.0 mm (üst kule altında 4 mm rahat çekme boşluğu)

    # 2D dilim profilini XY düzleminde oluşturup Z'de ekstrüde edelim (-Y yönü 0° kabulüyle)
    def polar_pt(r, deg):
        rad = math.radians(deg)
        return (r * math.sin(rad), -r * math.cos(rad))

    def make_wedge_solid(r_in, r_out, ang_start, ang_end, z0, height):
        ang_mid = (ang_start + ang_end) / 2.0
        with BuildPart() as w_bp:
            with BuildSketch(Plane.XY.offset(z0)):
                with BuildLine():
                    p_in_1  = polar_pt(r_in, ang_start)
                    p_out_1 = polar_pt(r_out, ang_start)
                    p_out_m = polar_pt(r_out, ang_mid)
                    p_out_2 = polar_pt(r_out, ang_end)
                    p_in_m  = polar_pt(r_in, ang_mid)
                    p_in_2  = polar_pt(r_in, ang_end)
                    Line(p_in_1, p_out_1)
                    ThreePointArc(p_out_1, p_out_m, p_out_2)
                    Line(p_out_2, p_in_2)
                    ThreePointArc(p_in_2, p_in_m, p_in_1)
                make_face()
            extrude(amount=height)
        return w_bp.part

    outer_solid = make_wedge_solid(42.0, R_BUCKET_OUT, a1, a2, 0.0, h_bkt)
    # İç çöp haznesi oyuğu (taban 4 mm, duvarlar ~3.5 mm; dış kısım R=102..156 üstü 4 mm tavanla KAPALI!)
    cavity_inner = make_wedge_solid(45.5, R_BUCKET_OUT - 3.5, a1 + 2.2, a2 - 2.2, 4.0, h_bkt - 8.0)
    # Sadece üst kulenin İÇİNDE kalan R = 45.5 .. 97.0 mm bölgesi üstten açık (oluktan düşen çöp buraya girer!)
    top_mouth = make_wedge_solid(45.5, 97.0, a1 + 2.2, a2 - 2.2, h_bkt - 10.0, 14.0)

    with BuildPart() as bkt_bp:
        add(outer_solid)
        add(cavity_inner, mode=Mode.SUBTRACT)
        add(top_mouth, mode=Mode.SUBTRACT)
        # Ön dış yüzde çekmece tutamağı çıkıntısı
        hx, hy = polar_pt(R_BUCKET_OUT + 5.0, center_deg)
        with Locations((hx, hy, 105.0)):
            with Locations(Rotation(0, 0, center_deg)):
                Box(46.0, 12.0, 18.0, align=(Align.CENTER, Align.CENTER, Align.CENTER))
    return bkt_bp.part

for b_deg, b_lbl, b_stem, b_col in (
    (-65.0, "02_cikabilir_kutu_metal_sol", "02_cikabilir_kutu_metal_sol", COL_METAL_BIN),
    (  0.0, "03_cikabilir_kutu_cam_orta",  "03_cikabilir_kutu_cam_orta",  COL_CAM_BIN),
    ( 65.0, "04_cikabilir_kutu_kagit_sag", "04_cikabilir_kutu_kagit_sag", COL_KAGIT_BIN),
):
    # Not: Kutu tabanda Z=0'da durur ve R=42 iç yüzeyi merkez taban plağına (R=60, Z=0..5) oturmaması için
    # tabanda R=60.0 dışından başlar veya Z=5 üstünde içe uzanır -> çakışmayı sıfırlamak için R_in=60.0 yapalım!
    pass

# Kutuları R_in = 60.0 mm ile (merkez taban plağı R=60.0 mm dış çeperine tam teğet temasla!) üretelim:
def make_clean_sector_bucket(center_deg: float):
    half_ang = 27.5
    a1 = center_deg - half_ang
    a2 = center_deg + half_ang
    h_bkt = H_LOWER - 4.0   # 204.0 mm

    def polar_pt(r, deg):
        rad = math.radians(deg)
        return (r * math.sin(rad), -r * math.cos(rad))

    def make_wedge_solid(r_in, r_out, ang_start, ang_end, z0, height):
        ang_mid = (ang_start + ang_end) / 2.0
        with BuildPart() as w_bp:
            with BuildSketch(Plane.XY.offset(z0)):
                with BuildLine():
                    p_in_1  = polar_pt(r_in, ang_start)
                    p_out_1 = polar_pt(r_out, ang_start)
                    p_out_m = polar_pt(r_out, ang_mid)
                    p_out_2 = polar_pt(r_out, ang_end)
                    p_in_m  = polar_pt(r_in, ang_mid)
                    p_in_2  = polar_pt(r_in, ang_end)
                    Line(p_in_1, p_out_1)
                    ThreePointArc(p_out_1, p_out_m, p_out_2)
                    Line(p_out_2, p_in_2)
                    ThreePointArc(p_in_2, p_in_m, p_in_1)
                make_face()
            extrude(amount=height)
        return w_bp.part

    outer_solid = make_wedge_solid(60.0, R_BUCKET_OUT, a1, a2, 0.0, h_bkt)
    cavity_inner = make_wedge_solid(63.5, R_BUCKET_OUT - 3.5, a1 + 2.2, a2 - 2.2, 4.0, h_bkt - 8.0)
    # Üst kule içindeki açık ağız: R = 63.5 .. 97.5 mm (döner oluk ucu R=86 mm tam bu ağzın içine boşaltır!)
    top_mouth = make_wedge_solid(63.5, 97.5, a1 + 2.2, a2 - 2.2, h_bkt - 10.0, 14.0)

    with BuildPart() as bkt_bp:
        add(outer_solid)
        add(cavity_inner, mode=Mode.SUBTRACT)
        add(top_mouth, mode=Mode.SUBTRACT)
        # Tutamak dış duvara 2 mm gömülerek tek parça katı (manifold) olarak kaynar!
        hx, hy = polar_pt(R_BUCKET_OUT + 3.0, center_deg)
        with Locations((hx, hy, 105.0)):
            with Locations(Rotation(0, 0, center_deg)):
                Box(44.0, 10.0, 18.0, align=(Align.CENTER, Align.CENTER, Align.CENTER))
    return bkt_bp.part

for b_deg, b_lbl, b_col in (
    (-65.0, "02_cikabilir_kutu_metal_sol", COL_METAL_BIN),
    (  0.0, "03_cikabilir_kutu_cam_orta",  COL_CAM_BIN),
    ( 65.0, "04_cikabilir_kutu_kagit_sag", COL_KAGIT_BIN),
):
    b_part = make_clean_sector_bucket(b_deg)
    register_part(b_part, b_lbl, b_col, b_lbl)


# =============================================================================
# ELEKTRONİK / MEKANİK: SERVO 1 — PAN / YÖNLENDİRME SERVOSU (MG996R CH0 — SABİT!)
# =============================================================================
with BuildPart() as srv1_bp:
    with Locations((0.0, 0.0, Z_PAN_SRV_BOT)):
        Box(SRV_W, SRV_L, SRV_H, align=(Align.CENTER, Align.CENTER, Align.MIN))
    with Locations((0.0, 0.0, Z_PAN_SRV_BOT + 28.0)):
        Box(SRV_W, 54.0, 2.5, align=(Align.CENTER, Align.CENTER, Align.MIN))
    # Çıkış mili (merkez (0,0)'da Z = 202.9 .. 214.0 mm)
    with Locations((0.0, 0.0, Z_PAN_SRV_BOT + SRV_H)):
        Cylinder(radius=3.5, height=214.0 - (Z_PAN_SRV_BOT + SRV_H),
                 align=(Align.CENTER, Align.CENTER, Align.MIN))
register_part(srv1_bp.part, "servo1_pan_mg996r_ch0", COL_SERVO)


# =============================================================================
# PARÇA 05: DÖNER YÖNLENDİRME HUNİSİ VE 38.5° DİK KAYDIRAK OLUĞU
# Boyut: ~128 x 148 x 62 mm -> Üstten Ø128 mm yakalama hunisi, alttan R=86 mm'ye 38.5° oluk!
# =============================================================================
with BuildPart() as p05_local_bp:
    # Servo miline oturan merkez göbek (Z = 214 .. 230)
    with Locations((0.0, 0.0, 214.0)):
        Cylinder(radius=16.0, height=16.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
    # Üst yakalama hunisi çemberi (Z = 258 .. 274, R_dış = 63, R_iç = 59 -> düşürme boğazını tam karşılar!)
    with Locations((0.0, 0.0, 258.0)):
        Cylinder(radius=63.0, height=16.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
        with Locations((0.0, 0.0, -1.0)):
            Cylinder(radius=59.0, height=18.0, align=(Align.CENTER, Align.CENTER, Align.MIN), mode=Mode.SUBTRACT)
    # Göbekten üst huniye arka destek kolu (+Y tarafı, düşen çöpü öne yönlendiren 45° arka rampa!)
    with Locations((0.0, 12.0, 244.0)):
        with Locations(Rotation(38, 0, 0)):
            Box(84.0, 76.0, 4.0, align=(Align.CENTER, Align.CENTER, Align.CENTER))
    # Ön boşaltma kaydırak oluğu (-Y yönünde R=76 mm çekmece ağzına inen 38° dik U-kesitli oluk!)
    with Locations((0.0, -28.0, 240.0)):
        with Locations(Rotation(38, 0, 0)):
            # Oluk tabanı (maksimum R = 77 mm -> R=86'daki HC-SR04 sensörüne 9 mm net boşluk bırakır!)
            Box(68.0, 78.0, 4.0, align=(Align.CENTER, Align.CENTER, Align.CENTER))
            # Sol ve sağ yüksek yan korkuluk duvarları (çöpün yandan kaçmasını %100 engeller)
            for sx in (-32.0, 32.0):
                with Locations((sx, 0.0, 14.0)):
                    Box(4.0, 78.0, 26.0, align=(Align.CENTER, Align.CENTER, Align.CENTER))
    # Göbek ile oluk altını birleştiren rijit destek kaburgası
    with Locations((0.0, -14.0, 214.0)):
        Box(24.0, 32.0, 22.0, align=(Align.CENTER, Align.CENTER, Align.MIN))

with BuildPart() as p05_bp:
    with Locations(Rotation(0, 0, PAN_DEG)):
        add(p05_local_bp.part)

register_part(p05_bp.part, "05_doner_yonlendirme_olugu", COL_CHUTE, "05_doner_yonlendirme_olugu")


# =============================================================================
# PARÇA 06: ÜST KAPALI AYRIŞTIRMA KULESİ (TEK GİRİŞ PENCERELİ + TİLT SERVO YUVALI + KABLO BACALI)
# Boyut: 216 x 218 x 226 mm -> Standart 220x220x250 mm 3D yazıcıda TEK PARÇA basılır!
# =============================================================================
with BuildPart() as p06_bp:
    # 1) Ana dış silindir gövde (Z: 208 .. 434)
    with Locations((0.0, 0.0, Z_TOWER_BOT)):
        Cylinder(radius=R_TOWER_OUT, height=H_TOWER, align=(Align.CENTER, Align.CENTER, Align.MIN))
    # 2) Arka dikey kablo bacası dış gövdesi (Y: 94 .. 116, X: -18 .. +18)
    with Locations((0.0, 94.0, Z_TOWER_BOT)):
        Box(RACEWAY_W, RACEWAY_Y1 - 94.0, H_TOWER, align=(Align.CENTER, Align.MIN, Align.MIN))
    # 3) Sağ yan sabit Tilt Servo (CH1) tamamen kapalı koruma podu (X: +58 .. +114, Y: -34 .. +14, Z: 316 .. 360)
    with Locations((58.0, -34.0, 316.0)):
        Box(56.0, 48.0, 44.0, align=(Align.MIN, Align.MIN, Align.MIN))
    # 4) Ön yüzde PIR (+16°) ve Buton (-16°) düz montaj kaideleri (Z = 420 -> üst kapak Z=434 ile çakışmaz!)
    for m_deg, mw, mh in ((16.0, 28.0, 22.0), (-16.0, 20.0, 20.0)):
        m_rad = math.radians(m_deg)
        mr = R_TOWER_OUT - 1.0
        with Locations((mr * math.sin(m_rad), -mr * math.cos(m_rad), 420.0)):
            with Locations(Rotation(0, 0, m_deg)):
                Box(mw, 6.0, mh, align=(Align.CENTER, Align.CENTER, Align.CENTER))

    # --- İÇ HACİM OYUKLARI VE DÜŞÜRME BOĞAZI ---
    # Alt döner oluk çalışma odası (Z: 208 .. 294, R = 98 mm)
    with Locations((0.0, 0.0, Z_TOWER_BOT - 1.0)):
        Cylinder(radius=R_TOWER_IN, height=87.0, align=(Align.CENTER, Align.CENTER, Align.MIN), mode=Mode.SUBTRACT)
    # Ön iç duvarda HC-SR04 ultrasonik sensör montaj rafı (Y = -85, dar boyunla R=98 iç duvara kaynar!)
    with Locations((0.0, -85.0, 222.0)):
        Box(46.0, 18.0, 6.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
    with Locations((0.0, -93.0, 222.0)):
        Box(20.0, 14.0, 6.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
    # Konik geçiş hunisi (Z: 294 .. 320, R = 98 -> R_THROAT = 62 mm, sıfır düz çıkıntı!)
    with Locations((0.0, 0.0, 294.0)):
        Cone(bottom_radius=R_TOWER_IN, top_radius=R_THROAT, height=26.0,
             align=(Align.CENTER, Align.CENTER, Align.MIN), mode=Mode.SUBTRACT)
    # Dikey Ø124 mm (R = 62 mm) dairesel muayene ve düşürme boğazı (Z: 319 .. 435)
    with Locations((0.0, 0.0, 319.0)):
        Cylinder(radius=R_THROAT, height=H_TOWER - (319.0 - Z_TOWER_BOT) + 2.0,
                 align=(Align.CENTER, Align.CENTER, Align.MIN), mode=Mode.SUBTRACT)

    # SADECE materyali koyacağımız tek ön giriş penceresi (108 x 74 mm, Z: 344 .. 418)
    with Locations((0.0, -R_TOWER_OUT - 8.0, WIN_Z0)):
        Box(WIN_W, 56.0, WIN_H, align=(Align.CENTER, Align.MIN, Align.MIN), mode=Mode.SUBTRACT)

    # Sol yatak yuvası: Düşürme klapesi sol Ø8 mm mili için Ø9 mm yatak deliği (X: -62 .. -74, Y=0, Z=338)
    with Locations((-61.0, 0.0, Z_TILT_AXIS)):
        with Locations(Rotation(0, -90, 0)):
            Cylinder(radius=4.5, height=14.0, align=(Align.CENTER, Align.CENTER, Align.MIN), mode=Mode.SUBTRACT)

    # Sağ Tilt Servo (MG996R CH1) yatay yuvası (alt tabanı Z_TILT_AXIS - 9.85'te servoyu tam oturtur!)
    with Locations((67.0, -10.0, Z_TILT_AXIS - 9.85)):
        Box(43.5, 42.0, 20.4, align=(Align.MIN, Align.CENTER, Align.MIN), mode=Mode.SUBTRACT)
    # Tilt servo mili geçiş deliği (X: 59 .. 68, Y=0, Z=338)
    with Locations((59.0, 0.0, Z_TILT_AXIS)):
        with Locations(Rotation(0, 90, 0)):
            Cylinder(radius=5.0, height=10.0, align=(Align.CENTER, Align.CENTER, Align.MIN), mode=Mode.SUBTRACT)

    # --- KABLO KANALLARI (TAMAMI GÖVDE İÇİNDE GİZLİ!) ---
    # 1) Arka Dikey Kablo Bacası iç boşluğu (26 x 14 mm, Z: 208 .. 434 boyunca boydan boya açık!)
    with Locations((0.0, 98.0, Z_TOWER_BOT - 1.0)):
        Box(26.0, 14.0, H_TOWER + 3.0, align=(Align.CENTER, Align.MIN, Align.MIN), mode=Mode.SUBTRACT)
    # 2) Silindir iç et kalınlığında (R = 76..92 mm, Z = 328..340) gizli halka kablo galerisi:
    #    Sağ Tilt Servo podunu doğrudan Arka Dikey Kablo Bacasına bağlar (dışarı taşma SIFIR!)
    with Locations((0.0, 0.0, 328.0)):
        with BuildPart(mode=Mode.PRIVATE) as ring_duct:
            Cylinder(radius=92.0, height=12.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
            Cylinder(radius=76.0, height=14.0, align=(Align.CENTER, Align.CENTER, Align.MIN), mode=Mode.SUBTRACT)
            # Sadece +X / +Y çeyreğini (servo podundan arka bacaya) aç
            Box(200.0, 200.0, 20.0, align=(Align.MAX, Align.CENTER, Align.MIN), mode=Mode.SUBTRACT)
            Box(200.0, 200.0, 20.0, align=(Align.CENTER, Align.MAX, Align.MIN), mode=Mode.SUBTRACT)
        add(ring_duct.part, mode=Mode.SUBTRACT)
    # Halka galeriden arka dikey kablo bacasına bağlantı kanalı
    with Locations((6.0, 78.0, 328.0)):
        Box(12.0, 24.0, 12.0, align=(Align.CENTER, Align.MIN, Align.MIN), mode=Mode.SUBTRACT)
    # 3) Ön PIR ve Buton kablo geçiş delikleri (üst iç çembere Z=420'de açılır)
    for m_deg in (16.0, -16.0):
        m_rad = math.radians(m_deg)
        with Locations(((R_TOWER_OUT - 20.0) * math.sin(m_rad), -(R_TOWER_OUT - 20.0) * math.cos(m_rad), 420.0)):
            with Locations(Rotation(0, 0, m_deg)):
                Box(6.0, 46.0, 6.0, align=(Align.CENTER, Align.CENTER, Align.CENTER), mode=Mode.SUBTRACT)

register_part(p06_bp.part, "06_ust_kapali_ayristirma_kulesi", COL_TOWER, "06_ust_kapali_ayristirma_kulesi")


# =============================================================================
# ELEKTRONİK / MEKANİK: SERVO 2 — TİLT / DÜŞÜRME SERVOSU (MG996R CH1 — SABİT!)
# =============================================================================
with BuildPart() as srv2_bp:
    # Gövde sağ yan yuvanın içinde sabit, çıkış mili (-X yönünde) doğrudan düşürme klapesine bağlı!
    with Locations((67.0, -10.0, Z_TILT_AXIS - 9.85)):
        Box(SRV_H, SRV_L, SRV_W, align=(Align.MIN, Align.CENTER, Align.MIN))
    # Çıkış mili (X = 67.0'den X = 58.5 klape soketine uzanır, Y=0, Z=338)
    with Locations((58.5, 0.0, Z_TILT_AXIS)):
        with Locations(Rotation(0, 90, 0)):
            Cylinder(radius=3.5, height=8.5, align=(Align.CENTER, Align.CENTER, Align.MIN))
register_part(srv2_bp.part, "servo2_tilt_mg996r_ch1", COL_SERVO)


# =============================================================================
# PARÇA 08: MERKEZ-MİLLİ DÜŞÜRME KLAPESİ (TİLT TABLA — Ø117 mm)
# Boyut: 130 x 117 x 14 mm -> Düz olarak sıfır destekle 3D yazıcıda basılır!
# 0°'de boğazı kapatır (materyal üstünde durur); 65° dönünce arka itici kaburga materyali döner oluğa düşürür!
# =============================================================================
with BuildPart() as p08_local_bp:
    # Ana dairesel tabla (R = 58.5 mm, kalınlık 5 mm)
    Cylinder(radius=R_DISC, height=5.0, align=(Align.CENTER, Align.CENTER, Align.CENTER))
    # Arka kaydırma / itici rampa kaburgası (65° eğildiğinde düz kağıt/plastiğin bile %100 kaymasını sağlar)
    with Locations((0.0, 38.0, 2.5)):
        Box(76.0, 8.0, 8.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
    # Sol yatak göbeği ve pimi (tablaya 6 mm gömülerek tek parça katı olarak kaynar!)
    with Locations((-R_DISC, 0.0, 0.0)):
        Box(12.0, 12.0, 9.0, align=(Align.MIN, Align.CENTER, Align.CENTER))
    with Locations((-R_DISC + 6.0, 0.0, 0.0)):
        with Locations(Rotation(0, -90, 0)):
            Cylinder(radius=4.0, height=19.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
    # Sağ servo bağlantı göbeği (X = +58.5'te servo miline tam temas)
    with Locations((R_DISC - 12.0, 0.0, 0.0)):
        Box(12.0, 14.0, 11.0, align=(Align.MIN, Align.CENTER, Align.CENTER))

with BuildPart() as p08_bp:
    with Locations((0.0, 0.0, Z_TILT_AXIS)):
        # +TILT_DEG ile ön (-Y) kenar AŞAĞI (Z=282), arka (+Y) kenar YUKARI döner -> materyal öne/aşağı düşer!
        with Locations(Rotation(TILT_DEG, 0, 0)):
            add(p08_local_bp.part)

register_part(p08_bp.part, "08_dusurme_klapesi_tilt_tabla", COL_DISC, "08_dusurme_klapesi_tilt_tabla")


# =============================================================================
# PARÇA 07: TAM KAPALI ÜST KAMERA KAPAĞI + CSI ŞERİT KABLO KANALI
# Boyut: 204 x 218 x 16 mm -> Ters çevrilerek sıfır destekle basılır!
# =============================================================================
with BuildPart() as p07_bp:
    # Ana üst dairesel kapak (Z: 434 .. 450) — üstü %100 KAPALI!
    with Locations((0.0, 0.0, Z_TOWER_TOP)):
        Cylinder(radius=R_TOWER_OUT, height=H_LID, align=(Align.CENTER, Align.CENTER, Align.MIN))
    # Arka kablo bacası üstünü de kapatan uzantı
    with Locations((0.0, 94.0, Z_TOWER_TOP)):
        Box(RACEWAY_W, RACEWAY_Y1 - 94.0, H_LID, align=(Align.CENTER, Align.MIN, Align.MIN))
    # Alt merkezde Pi Kamera v2 montaj çerçevesi (Z: 426 .. 434)
    with Locations((0.0, 0.0, Z_TOWER_TOP - 8.0)):
        Box(34.0, 34.0, 8.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
        # Kamera lens görüş deliği (içeri bakar, dış tavan Z=444..450 tamamen kapalı!)
        with Locations((0.0, 0.0, -1.0)):
            Box(26.0, 25.0, 9.0, align=(Align.CENTER, Align.CENTER, Align.MIN), mode=Mode.SUBTRACT)
    # CSI Kamera şerit kablosu gizli tavan kanalı (merkezden arka kablo bacasına 24x6 mm iç tünel!)
    with Locations((0.0, 12.0, Z_TOWER_TOP)):
        Box(24.0, 100.0, 6.0, align=(Align.CENTER, Align.MIN, Align.MIN), mode=Mode.SUBTRACT)

register_part(p07_bp.part, "07_ust_kamera_kapagi", COL_LID, "07_ust_kamera_kapagi")


# =============================================================================
# PARÇA 09 & 10: ARKA ELEKTRONİK KUTUSU VE ÇIKARILABİLİR KAPAĞI (HİZALI KABLO PORTLU!)
# Boyut: 184 x 64 x 188 mm -> Standart 220x220 yazıcıda tek parça basılır!
# =============================================================================
with BuildPart() as p09_bp:
    with Locations((0.0, EBOX_Y0, EBOX_Z0)):
        Box(EBOX_W, EBOX_D - 4.0, EBOX_H, align=(Align.CENTER, Align.MIN, Align.MIN))
    # İç hacim (arka taraf Y = EBOX_Y0 + EBOX_D - 4 açık; Parça 10 kapak orayı kapatır!)
    with Locations((0.0, EBOX_Y0 + WALL, EBOX_Z0 + WALL)):
        Box(EBOX_W - 2 * WALL, EBOX_D, EBOX_H - 2 * WALL,
            align=(Align.CENTER, Align.MIN, Align.MIN), mode=Mode.SUBTRACT)
    # HİZALI KABLO GİRİŞ PORTU 1 (Alt: Pan Servo CH0 + HC-SR04 tüneliyle birebir hizalı, Z=46..66!)
    with Locations((0.0, EBOX_Y0 - 1.0, 46.0)):
        Box(18.0, WALL + 3.0, 20.0, align=(Align.CENTER, Align.MIN, Align.MIN), mode=Mode.SUBTRACT)
    # HİZALI KABLO GİRİŞ PORTU 2 (Üst: Arka Dikey Kablo Bacası çıkışıyla birebir hizalı, Z=208..220!)
    with Locations((0.0, EBOX_Y0 - 1.0, 206.0)):
        Box(26.0, WALL + 3.0, 16.0, align=(Align.CENTER, Align.MIN, Align.MIN), mode=Mode.SUBTRACT)
    # Sağ yan duvarda 5V 4A DC güç adaptörü giriş deliği
    with Locations((EBOX_W / 2.0 - 2.0, EBOX_Y0 + 28.0, EBOX_Z0 + 24.0)):
        Box(12.0, 14.0, 14.0, align=(Align.CENTER, Align.CENTER, Align.CENTER), mode=Mode.SUBTRACT)
    # Yan havalandırma ızgaraları
    for sx in (-1, 1):
        for kz in range(5):
            with Locations((sx * (EBOX_W / 2.0 - 2.0), EBOX_Y0 + 34.0, EBOX_Z0 + 55.0 + kz * 20.0)):
                Box(12.0, 28.0, 5.0, align=(Align.CENTER, Align.CENTER, Align.CENTER), mode=Mode.SUBTRACT)
    # Kart montaj standoff ayakları (Y = EBOX_Y0 + WALL = 120 -> +8 mm = 128)
    for sx, sz in (
        (-74.0, 105.0), (-16.0, 105.0), (-74.0, 151.0), (-16.0, 151.0),  # Raspberry Pi 3
        (22.0, 152.0),  (72.0, 152.0),  (22.0, 172.0),  (72.0, 172.0),   # PCA9685
        (26.0, 82.0),   (68.0, 82.0),   (26.0, 108.0),  (68.0, 108.0),   # Güç & 1k/2k Seviye Kartı
    ):
        with Locations((sx, EBOX_Y0 + WALL, sz)):
            Box(6.0, 8.0, 6.0, align=(Align.CENTER, Align.MIN, Align.CENTER))

register_part(p09_bp.part, "09_arka_elektronik_kutusu", COL_EBOX, "09_arka_elektronik_kutusu")

# Parça 10: Elektronik kutusu çıkarılabilir arka servis kapağı
with BuildPart() as p10_bp:
    with Locations((0.0, EBOX_Y0 + EBOX_D - 4.0, EBOX_Z0)):
        Box(EBOX_W, 4.0, EBOX_H, align=(Align.CENTER, Align.MIN, Align.MIN))
register_part(p10_bp.part, "10_elektronik_kutusu_kapagi", COL_ELID, "10_elektronik_kutusu_kapagi")


# =============================================================================
# İÇ ELEKTRONİK DONANIMLAR (RPi 3, PCA9685, GÜÇ/SEVİYE KARTI, KAMERA, SENSÖRLER)
# =============================================================================
PCB_Y0 = EBOX_Y0 + WALL + 8.0   # 128.0 mm

# Raspberry Pi 3 B/B+
with BuildPart() as rpi_bp:
    with Locations((-45.0, PCB_Y0, 128.0)):
        Box(85.0, 1.6, 56.0, align=(Align.CENTER, Align.MIN, Align.CENTER))
    with Locations((-45.0, PCB_Y0 + 1.6, 151.0)):
        Box(51.0, 8.5, 5.0, align=(Align.CENTER, Align.MIN, Align.CENTER))
    with Locations((-10.0, PCB_Y0 + 1.6, 116.0)):
        Box(16.0, 14.0, 14.0, align=(Align.CENTER, Align.MIN, Align.CENTER))
    with Locations((-10.0, PCB_Y0 + 1.6, 134.0)):
        Box(16.0, 14.0, 14.0, align=(Align.CENTER, Align.MIN, Align.CENTER))
register_part(rpi_bp.part, "raspberry_pi_3", COL_PCB_RPI)

# PCA9685 I2C Servo Sürücü
with BuildPart() as pca_bp:
    with Locations((47.0, PCB_Y0, 162.0)):
        Box(62.5, 1.6, 25.4, align=(Align.CENTER, Align.MIN, Align.CENTER))
    with Locations((47.0, PCB_Y0 + 1.6, 169.0)):
        Box(12.0, 9.0, 8.0, align=(Align.CENTER, Align.MIN, Align.CENTER))
    with Locations((47.0, PCB_Y0 + 1.6, 155.0)):
        Box(46.0, 8.0, 6.0, align=(Align.CENTER, Align.MIN, Align.CENTER))
register_part(pca_bp.part, "pca9685_servo_surucu", COL_PCB_PCA)

# Güç Dağıtım & 1kΩ/2kΩ Seviye Dönüştürücü Kartı
with BuildPart() as pwr_bp:
    with Locations((47.0, PCB_Y0, 95.0)):
        Box(50.0, 1.6, 35.0, align=(Align.CENTER, Align.MIN, Align.CENTER))
    with Locations((60.0, PCB_Y0 + 1.6, 95.0)):
        Box(14.0, 10.0, 9.0, align=(Align.CENTER, Align.MIN, Align.CENTER))
    with Locations((35.0, PCB_Y0 + 1.6, 95.0)):
        Box(16.0, 8.5, 10.0, align=(Align.CENTER, Align.MIN, Align.CENTER))
register_part(pwr_bp.part, "guc_ve_seviye_karti", COL_PCB_PWR)

# Raspberry Pi Kamera Modülü v2 (Üst kapalı kapak yuvasında, aşağı klapeye bakar)
with BuildPart() as cam_bp:
    with Locations((0.0, 0.0, Z_TOWER_TOP - 1.6)):
        Box(25.0, 24.0, 1.6, align=(Align.CENTER, Align.CENTER, Align.MIN))
    with Locations((0.0, 0.0, Z_TOWER_TOP - 1.6 - 6.0)):
        Cylinder(radius=4.5, height=6.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
register_part(cam_bp.part, "raspberry_pi_kamera_v2", COL_PCB_RPI)

# HC-SR04 Ultrasonik Sensör (Üst kule iç ön rafında Y=-85, Z=208.4..222, Cam çekmecesi ağzına bakar!)
with BuildPart() as us_bp:
    with Locations((0.0, -85.0, 222.0 - 1.6)):
        Box(45.0, 18.0, 1.6, align=(Align.CENTER, Align.CENTER, Align.MIN))
    for tx in (-13.0, 13.0):
        with Locations((tx, -85.0, 222.0 - 1.6 - 12.0)):
            Cylinder(radius=8.0, height=12.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
register_part(us_bp.part, "hc_sr04_ultrasonik_sensor", COL_SENSOR)

# HC-SR501 PIR Sensör (+16° ön kaidede, Z=420)
with BuildPart() as pir_dome_bp:
    Sphere(radius=10.5)
    Box(24.0, 14.0, 24.0, align=(Align.CENTER, Align.MIN, Align.CENTER), mode=Mode.SUBTRACT)

with BuildPart() as pir_local_bp:
    Box(28.0, 3.0, 22.0, align=(Align.CENTER, Align.MAX, Align.CENTER))
    with Locations((0.0, -3.0, 0.0)):
        add(pir_dome_bp.part)

pir_rad = math.radians(16.0)
pir_r = R_TOWER_OUT + 2.0
with BuildPart() as pir_bp:
    with Locations((pir_r * math.sin(pir_rad), -pir_r * math.cos(pir_rad), 420.0)):
        with Locations(Rotation(0, 0, 16.0)):
            add(pir_local_bp.part)
register_part(pir_bp.part, "hc_sr501_pir_sensor", COL_PIR)

# 16 mm Manuel Tetikleme Butonu (-16° ön kaidede, Z=420)
with BuildPart() as btn_local_bp:
    Box(20.0, 5.0, 20.0, align=(Align.CENTER, Align.MAX, Align.CENTER))
    with Locations((0.0, -5.0, 0.0)):
        Box(12.0, 5.0, 12.0, align=(Align.CENTER, Align.MAX, Align.CENTER))

btn_rad = math.radians(-16.0)
btn_r = R_TOWER_OUT + 2.0
with BuildPart() as btn_bp:
    with Locations((btn_r * math.sin(btn_rad), -btn_r * math.cos(btn_rad), 420.0)):
        with Locations(Rotation(0, 0, -16.0)):
            add(btn_local_bp.part)
register_part(btn_bp.part, "tetikleme_butonu_gpio23", COL_BTN)


# =============================================================================
# 10 BASILABİLİR PARÇAYI TEK TEKER (.STL VE .STEP) DIŞA AKTAR (3D BASKI PAKETİ!)
# =============================================================================
if EXPORT_PARTS and POSE_MODE == "closed":
    os.makedirs(PARTS_DIR, exist_ok=True)
    for stem, solid_obj, _ in printable_parts:
        # Her parçayı kendi tabanı Z=0 ve merkezi X=0, Y=0 olacak şekilde 3D yazıcı tablasına oturt!
        bb = solid_obj.bounding_box()
        cx = (bb.min.X + bb.max.X) / 2.0
        cy = (bb.min.Y + bb.max.Y) / 2.0
        z_min = bb.min.Z
        centered_part = Pos(-cx, -cy, -z_min) * solid_obj
        centered_part.label = stem
        centered_part.color = solid_obj.color
        export_stl(centered_part, os.path.join(PARTS_DIR, f"{stem}.stl"))
        export_step(centered_part, os.path.join(PARTS_DIR, f"{stem}.step"))


# =============================================================================
# TAM MONTAJ ÇIKTISI
# =============================================================================
result = Compound(label="akilli_cop_kovasi_tam_montaj", children=assembly_solids)
