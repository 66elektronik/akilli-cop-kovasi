"""
Akıllı Çöp Kovası — Tam Devre Şeması ve Bağlantı Diyagramı Üreticisi
Çıktılar:
  - electronics/devre_semasi.svg  (Vektör renkli devre ve kablo bağlantı şeması)
  - electronics/devre_semasi.png  (Yüksek çözünürlüklü PNG önizleme)
  - electronics/devre_semasi.dxf  (2D CAD DXF teknik şema)
"""

import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import FancyBboxPatch
import ezdxf

OUT_DIR = os.path.dirname(os.path.abspath(__file__))


def draw_box(ax, x, y, w, h, title, subtitle="", facecolor="#f8fafc", edgecolor="#1e293b", title_color="#ffffff", header_color="#1e293b"):
    # Main body
    rect = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.3,rounding_size=1.2",
                          facecolor=facecolor, edgecolor=edgecolor, linewidth=1.8, zorder=2)
    ax.add_patch(rect)
    # Header bar
    hdr_h = min(6.5, h * 0.25)
    hdr = FancyBboxPatch((x, y + h - hdr_h), w, hdr_h, boxstyle="round,pad=0.3,rounding_size=1.2",
                         facecolor=header_color, edgecolor=edgecolor, linewidth=1.5, zorder=3)
    ax.add_patch(hdr)
    ax.text(x + w / 2, y + h - hdr_h / 2, title, color=title_color, fontsize=9.5,
            fontweight="bold", ha="center", va="center", zorder=4)
    if subtitle:
        ax.text(x + w / 2, y + h - hdr_h - 2.6, subtitle, color="#475569", fontsize=7.2,
                ha="center", va="center", zorder=4)


def draw_pin(ax, x, y, label, side="right", color="#334155"):
    ax.plot(x, y, "o", markersize=4.5, color=color, zorder=6)
    offset = -1.6 if side == "right" else 1.6
    ha = "right" if side == "right" else "left"
    ax.text(x + offset, y, label, fontsize=7.2, fontweight="bold", color="#0f172a",
            ha=ha, va="center", zorder=6)


def draw_wire(ax, pts, color="#334155", lw=1.8, ls="-", label=None, label_pos=None):
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    ax.plot(xs, ys, color=color, linewidth=lw, linestyle=ls, solid_capstyle="round", solid_joinstyle="round", zorder=5)
    if label and label_pos:
        ax.text(label_pos[0], label_pos[1], label, fontsize=6.8, fontweight="bold",
                color=color, ha="center", va="center",
                bbox=dict(boxstyle="round,pad=0.18", facecolor="#ffffff", edgecolor=color, lw=0.7), zorder=7)


def generate_matplotlib_schematic():
    fig, ax = plt.subplots(figsize=(18, 11.5), dpi=180)
    ax.set_xlim(0, 180)
    ax.set_ylim(0, 115)
    ax.set_aspect("equal")
    ax.axis("off")
    fig.patch.set_facecolor("#ffffff")

    # Title Frame
    frame = patches.Rectangle((2, 2), 176, 111, fill=False, edgecolor="#0f172a", linewidth=2.0)
    ax.add_patch(frame)
    ax.text(90, 109.5, "AKILLI ÇÖP KOVASI — TAM DEVRE VE BAĞLANTI ŞEMASI",
            fontsize=15, fontweight="bold", ha="center", va="center", color="#0f172a")
    ax.text(90, 106.0, "Raspberry Pi 3 (B/B+)  •  PCA9685 (I2C 0x40)  •  3x MG996R Servo  •  Pi Kamera v2 (CSI)  •  HC-SR04 (1kΩ/2kΩ Bölücü)  •  HC-SR501 PIR  •  Buton",
            fontsize=8.5, ha="center", va="center", color="#475569")

    # =========================================================================
    # 1. RASPBERRY PI 3 B/B+ (Left Center)
    # =========================================================================
    rpi_x, rpi_y, rpi_w, rpi_h = 10, 32, 42, 66
    draw_box(ax, rpi_x, rpi_y, rpi_w, rpi_h, "RASPBERRY PI 3 (B/B+)", "40-Pin GPIO + CSI Kamera",
             facecolor="#ecfdf5", edgecolor="#065f46", header_color="#059669")

    rpi_pins = {
        "3V3":   (rpi_x + rpi_w, 86),
        "SDA":   (rpi_x + rpi_w, 80),
        "SCL":   (rpi_x + rpi_w, 74),
        "5V":    (rpi_x + rpi_w, 66),
        "TRIG":  (rpi_x + rpi_w, 58),
        "ECHO":  (rpi_x + rpi_w, 52),
        "BTN":   (rpi_x + rpi_w, 44),
        "PIR":   (rpi_x + rpi_w, 38),
        "GND":   (rpi_x + rpi_w, 34),
    }
    pin_labels = {
        "3V3":  "Pin 1: 3.3V",
        "SDA":  "Pin 3: GPIO2 (SDA)",
        "SCL":  "Pin 5: GPIO3 (SCL)",
        "5V":   "Pin 2: 5V",
        "TRIG": "Pin 29: GPIO5 (TRIG)",
        "ECHO": "Pin 31: GPIO6 (ECHO 3.3V!)",
        "BTN":  "Pin 16: GPIO23 (BUTON)",
        "PIR":  "Pin 18: GPIO24 (PIR)",
        "GND":  "Pin 6/9: GND (Ortak)",
    }
    for k, (px, py) in rpi_pins.items():
        draw_pin(ax, px, py, pin_labels[k], side="right", color="#065f46")

    # CSI Port on bottom of RPi (connects to Camera below)
    csi_pt = (rpi_x + 21, rpi_y)
    ax.plot(csi_pt[0], csi_pt[1], "s", markersize=5.5, color="#065f46", zorder=6)

    # =========================================================================
    # 2. RASPBERRY PI KAMERA MODÜLÜ v2 (Bottom Left)
    # =========================================================================
    cam_x, cam_y, cam_w, cam_h = 10, 8, 42, 17
    draw_box(ax, cam_x, cam_y, cam_w, cam_h, "Pi KAMERA MODÜLÜ v2/v3", "15-Pin CSI Esnek Kablo (Üstten Görüş)",
             facecolor="#f0fdf4", edgecolor="#15803d", header_color="#16a34a")
    # CSI ribbon from bottom of RPi to top of Camera
    draw_wire(ax, [(31, 32), (31, 25)], color="#15803d", lw=3.2, label="CSI Ribbon", label_pos=(31, 28.5))

    # =========================================================================
    # 3. PCA9685 16-KANAL I2C SERVO SÜRÜCÜ (Top Center)
    # =========================================================================
    pca_x, pca_y, pca_w, pca_h = 74, 68, 42, 30
    draw_box(ax, pca_x, pca_y, pca_w, pca_h, "PCA9685 SERVO SÜRÜCÜ", "I2C Adres: 0x40  •  50 Hz PWM",
             facecolor="#eff6ff", edgecolor="#1d4ed8", header_color="#2563eb")
    draw_pin(ax, pca_x, 86, "VCC (3.3V)", side="left", color="#dc2626")
    draw_pin(ax, pca_x, 80, "SDA", side="left", color="#2563eb")
    draw_pin(ax, pca_x, 74, "SCL", side="left", color="#7c3aed")
    draw_pin(ax, pca_x, 70, "GND", side="left", color="#0f172a")

    draw_pin(ax, pca_x + pca_w, 87, "CH0 (Metal)", side="right", color="#ea580c")
    draw_pin(ax, pca_x + pca_w, 81, "CH1 (Cam)", side="right", color="#ea580c")
    draw_pin(ax, pca_x + pca_w, 75, "CH2 (Kağıt)", side="right", color="#ea580c")
    draw_pin(ax, pca_x + 21, pca_y, "V+ (5V 4A Klemens)", side="left", color="#dc2626")

    # =========================================================================
    # 4. 3x MG996R SERVO MOTORLAR (Top Right)
    # =========================================================================
    servos = [
        ("SERVO 0 — METAL", "MG996R (CH0 • 45°/90°)", 134, 86, "#64748b"),
        ("SERVO 1 — CAM",   "MG996R (CH1 • 45°/90°)", 134, 72, "#16a34a"),
        ("SERVO 2 — KAĞIT", "MG996R (CH2 • 45°/90°)", 134, 58, "#2563eb"),
    ]
    for idx, (stitle, ssub, sx, sy, shdr) in enumerate(servos):
        draw_box(ax, sx, sy, 38, 11.5, stitle, ssub, facecolor="#f8fafc", edgecolor="#334155", header_color=shdr)
        draw_pin(ax, sx, sy + 4.0, "PWM / 5V / GND", side="left", color="#ea580c")

    # =========================================================================
    # 5. GÜÇ DAĞITIM & 5V 4A GÜÇ KAYNAĞI (Center)
    # =========================================================================
    psu_x, psu_y, psu_w, psu_h = 74, 43, 42, 19
    draw_box(ax, psu_x, psu_y, psu_w, psu_h, "HARİCİ GÜÇ: 5V 4A DC", "Servolar + 1000µF 16V Kondansatör",
             facecolor="#fef2f2", edgecolor="#b91c1c", header_color="#dc2626")
    ax.text(psu_x + psu_w / 2, psu_y + 7.5, "C1: 1000µF / 16V (Paralel Tampon)", fontsize=7.5,
            ha="center", va="center", color="#991b1b", fontweight="bold")
    ax.text(psu_x + psu_w / 2, psu_y + 3.5, "⚠ ALTIN KURAL: Pi GND ile ORTAK TOPRAK!", fontsize=7.2,
            ha="center", va="center", color="#b91c1c", fontweight="bold")

    # =========================================================================
    # 6. HC-SR04 ULTRASONİK SENSÖR + 1kΩ/2kΩ GERİLİM BÖLÜCÜ (Bottom Center)
    # =========================================================================
    us_x, us_y, us_w, us_h = 134, 34, 38, 19
    draw_box(ax, us_x, us_y, us_w, us_h, "HC-SR04 ULTRASONİK", "Doluluk Ölçümü (25 cm)",
             facecolor="#f0f9ff", edgecolor="#0369a1", header_color="#0284c7")
    draw_pin(ax, us_x, 45, "VCC (5V)", side="left", color="#dc2626")
    draw_pin(ax, us_x, 41, "TRIG", side="left", color="#0284c7")
    draw_pin(ax, us_x, 38, "ECHO (5V)", side="left", color="#d97706")
    draw_pin(ax, us_x, 35.5, "GND", side="left", color="#0f172a")

    # Voltage Divider Box (R1=1kΩ, R2=2kΩ) between RPi and HC-SR04
    vd_x, vd_y, vd_w, vd_h = 74, 21, 42, 17
    draw_box(ax, vd_x, vd_y, vd_w, vd_h, "SEVİYE DÖNÜŞTÜRÜCÜ", "HC-SR04 ECHO: 5V → 3.33V",
             facecolor="#fffbeb", edgecolor="#b45309", header_color="#d97706")
    ax.text(vd_x + vd_w / 2, vd_y + 7.2, "R1 = 1 kΩ (Seri: ECHO → GPIO6)", fontsize=7.3, ha="center", color="#78350f", fontweight="bold")
    ax.text(vd_x + vd_w / 2, vd_y + 3.4, "R2 = 2 kΩ (Paralel: GPIO6 → GND)", fontsize=7.3, ha="center", color="#78350f", fontweight="bold")

    # =========================================================================
    # 7. TETİKLEYİCİLER: BUTON (GPIO23) + HC-SR501 PIR (GPIO24) (Bottom Right)
    # =========================================================================
    btn_x, btn_y, btn_w, btn_h = 134, 19, 38, 11.5
    draw_box(ax, btn_x, btn_y, btn_w, btn_h, "TETİKLEME BUTONU", "NO Buton • Dahili Pull-Up (GPIO23)",
             facecolor="#fef2f2", edgecolor="#991b1b", header_color="#b91c1c")
    draw_pin(ax, btn_x, 23, "SIG / GND", side="left", color="#b91c1c")

    pir_x, pir_y, pir_w, pir_h = 134, 5, 38, 11.5
    draw_box(ax, pir_x, pir_y, pir_w, pir_h, "HC-SR501 PIR SENSÖR", "Hareket Tetikleme (GPIO24)",
             facecolor="#faf5ff", edgecolor="#6b21a8", header_color="#7e22ce")
    draw_pin(ax, pir_x, 9, "5V / OUT / GND", side="left", color="#7e22ce")

    # =========================================================================
    # 8. ORTOGONAL KABLO BAĞLANTILARI (WIRES)
    # =========================================================================
    # RPi 3.3V -> PCA9685 VCC
    draw_wire(ax, [rpi_pins["3V3"], (pca_x, 86)], color="#dc2626", lw=2.0, label="3.3V", label_pos=(63, 86))
    # RPi SDA -> PCA9685 SDA
    draw_wire(ax, [rpi_pins["SDA"], (pca_x, 80)], color="#2563eb", lw=2.0, label="I2C SDA", label_pos=(63, 80))
    # RPi SCL -> PCA9685 SCL
    draw_wire(ax, [rpi_pins["SCL"], (pca_x, 74)], color="#7c3aed", lw=2.0, label="I2C SCL", label_pos=(63, 74))

    # PSU 5V -> PCA9685 V+
    draw_wire(ax, [(95, 62), (95, 68)], color="#dc2626", lw=2.8, label="5V 4A (+)", label_pos=(95, 65))

    # PCA9685 -> 3x Servos (CH0, CH1, CH2)
    draw_wire(ax, [(116, 87), (125, 87), (125, 90), (134, 90)], color="#ea580c", lw=2.0, label="CH0", label_pos=(125, 92.2))
    draw_wire(ax, [(116, 81), (128, 81), (128, 76), (134, 76)], color="#16a34a", lw=2.0, label="CH1", label_pos=(125, 78.5))
    draw_wire(ax, [(116, 75), (123, 75), (123, 62), (134, 62)], color="#2563eb", lw=2.0, label="CH2", label_pos=(125, 64.5))

    # RPi 5V -> HC-SR04 VCC (route cleanly around PSU box via top/right corridor)
    draw_wire(ax, [rpi_pins["5V"], (66, 66), (66, 64.5), (120, 64.5), (120, 45), (134, 45)], color="#ef4444", lw=1.6, ls="--", label="5V Sensör", label_pos=(66, 61.5))
    # RPi GPIO5 TRIG -> HC-SR04 TRIG
    draw_wire(ax, [rpi_pins["TRIG"], (62, 58), (62, 41), (134, 41)], color="#0284c7", lw=1.8, label="TRIG", label_pos=(125, 41))
    # HC-SR04 ECHO -> Voltage Divider -> RPi GPIO6
    draw_wire(ax, [(134, 38), (116, 38), (116, 30), (116, 30)], color="#d97706", lw=2.0, label="ECHO 5V", label_pos=(125, 38))
    draw_wire(ax, [(74, 30), (58, 30), (58, 52), rpi_pins["ECHO"]], color="#b45309", lw=2.0, label="3.33V", label_pos=(58, 41))

    # RPi GPIO23 -> Button
    draw_wire(ax, [rpi_pins["BTN"], (55, 44), (55, 16), (124, 16), (124, 23), (134, 23)], color="#b91c1c", lw=1.8, label="GPIO23", label_pos=(95, 16))
    # RPi GPIO24 -> PIR OUT
    draw_wire(ax, [rpi_pins["PIR"], (53, 38), (53, 9), (134, 9)], color="#7e22ce", lw=1.8, label="GPIO24", label_pos=(95, 9))

    # Common GND Star Bus (Thick Black)
    draw_wire(ax, [rpi_pins["GND"], (69, 34), (69, 70), (pca_x, 70)], color="#0f172a", lw=2.4)
    draw_wire(ax, [(69, 48), (psu_x, 48)], color="#0f172a", lw=2.4)
    draw_wire(ax, [(69, 34), (69, 12.5), (129, 12.5), (129, 35.5), (134, 35.5)], color="#0f172a", lw=2.2, label="ORTAK GND HATTI", label_pos=(95, 12.5))

    # Legend Box (Bottom Left-Center)
    ax.text(6, 4.2, "RENK KODU:  Kırmızı = +5V/+3.3V Güç   |   Siyah = Ortak GND   |   Mavi/Mor = I2C (SDA/SCL)   |   Turuncu/Yeşil = Servo PWM   |   Amber = 3.3V Seviye Dönüşümü",
            fontsize=7.3, fontweight="bold", color="#334155", ha="left", va="center")

    svg_path = os.path.join(OUT_DIR, "devre_semasi.svg")
    png_path = os.path.join(OUT_DIR, "devre_semasi.png")
    fig.savefig(svg_path, format="svg", bbox_inches="tight")
    fig.savefig(png_path, format="png", dpi=180, bbox_inches="tight")
    plt.close(fig)
    print(f"Saved: {svg_path}")
    print(f"Saved: {png_path}")


def generate_dxf_schematic():
    doc = ezdxf.new("R2010")
    msp = doc.modelspace()

    # Layers
    doc.layers.add("FRAME", color=7)
    doc.layers.add("BLOCKS", color=5)
    doc.layers.add("POWER_5V", color=1)
    doc.layers.add("GND", color=8)
    doc.layers.add("SIGNALS", color=3)
    doc.layers.add("TEXT", color=7)

    # Border
    msp.add_lwpolyline([(0, 0), (297, 0), (297, 210), (0, 210), (0, 0)], dxfattribs={"layer": "FRAME"})
    msp.add_text("AKILLI COP KOVASI - 2D CAD DEVRE VE BAGLANTI SEMASI",
                 dxfattribs={"layer": "TEXT", "height": 5.0}).set_placement((15, 198))

    blocks = [
        (15, 65, 65, 115, "RASPBERRY PI 3 (B/B+)"),
        (15, 15, 65, 35,  "PI KAMERA v2 (CSI)"),
        (115, 125, 65, 55, "PCA9685 (I2C 0x40)"),
        (115, 75, 65, 35,  "HARICI GUC 5V 4A + 1000uF"),
        (115, 30, 65, 32,  "1k/2k GERILIM BOLUCU"),
        (215, 155, 65, 22, "SERVO 0: METAL (CH0)"),
        (215, 125, 65, 22, "SERVO 1: CAM (CH1)"),
        (215, 95, 65, 22,  "SERVO 2: KAGIT (CH2)"),
        (215, 58, 65, 26,  "HC-SR04 ULTRASONIK"),
        (215, 32, 65, 18,  "BUTON (GPIO23)"),
        (215, 10, 65, 18,  "HC-SR501 PIR (GPIO24)"),
    ]
    for x, y, w, h, name in blocks:
        msp.add_lwpolyline([(x, y), (x + w, y), (x + w, y + h), (x, y + h), (x, y)], dxfattribs={"layer": "BLOCKS"})
        msp.add_text(name, dxfattribs={"layer": "TEXT", "height": 3.2}).set_placement((x + 4, y + h - 8))

    # Key orthogonal wires
    # I2C + 3.3V RPi -> PCA9685
    msp.add_line((80, 165), (115, 165), dxfattribs={"layer": "POWER_5V"})
    msp.add_line((80, 155), (115, 155), dxfattribs={"layer": "SIGNALS"})
    msp.add_line((80, 145), (115, 145), dxfattribs={"layer": "SIGNALS"})
    # CSI Ribbon
    msp.add_line((47, 65), (47, 50), dxfattribs={"layer": "SIGNALS"})
    # PSU -> PCA9685 V+
    msp.add_line((147, 110), (147, 125), dxfattribs={"layer": "POWER_5V"})
    # PCA9685 -> 3 Servos
    msp.add_lwpolyline([(180, 165), (198, 165), (198, 166), (215, 166)], dxfattribs={"layer": "SIGNALS"})
    msp.add_lwpolyline([(180, 150), (202, 150), (202, 136), (215, 136)], dxfattribs={"layer": "SIGNALS"})
    msp.add_lwpolyline([(180, 135), (194, 135), (194, 106), (215, 106)], dxfattribs={"layer": "SIGNALS"})
    # HC-SR04 ECHO -> Divider -> RPi GPIO6
    msp.add_lwpolyline([(215, 68), (195, 68), (195, 46), (180, 46)], dxfattribs={"layer": "SIGNALS"})
    msp.add_lwpolyline([(115, 46), (92, 46), (92, 105), (80, 105)], dxfattribs={"layer": "SIGNALS"})
    # Common GND bus
    msp.add_lwpolyline([(80, 72), (102, 72), (102, 132), (115, 132)], dxfattribs={"layer": "GND"})
    msp.add_lwpolyline([(102, 72), (102, 20), (205, 20), (205, 62), (215, 62)], dxfattribs={"layer": "GND"})

    dxf_path = os.path.join(OUT_DIR, "devre_semasi.dxf")
    doc.saveas(dxf_path)
    print(f"Saved: {dxf_path}")


if __name__ == "__main__":
    generate_matplotlib_schematic()
    generate_dxf_schematic()
