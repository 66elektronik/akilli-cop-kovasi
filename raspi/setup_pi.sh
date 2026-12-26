#!/usr/bin/env bash
# =====================================================
# Akıllı Çöp Kovası — Raspberry Pi kurulum betiği
# Çalıştır: chmod +x setup_pi.sh && ./setup_pi.sh
# Test edildiği ortamlar: Raspberry Pi OS Bookworm / Bullseye
# =====================================================
set -e

echo "=== 1/6 Sistem güncellemesi ==="
sudo apt update && sudo apt upgrade -y

echo "=== 2/6 Gerekli paketler ==="
sudo apt install -y python3-pip python3-venv git i2c-tools pigpio

echo "=== 3/6 Kamera destek paketleri ==="
# Bookworm → picamera2, Bullseye → python3-picamera
if sudo apt install -y python3-picamera2; then
    echo "picamera2 kuruldu (Bookworm)"
else
    sudo apt install -y python3-picamera
    echo "python3-picamera kuruldu (Bullseye)"
fi

echo "=== 4/6 I2C etkinleştirme (PCA9685 için) ==="
sudo raspi-config nonint do_i2c 0 || echo "UYARI: I2C etkinleştirilemedi (manuel: raspi-config)"

echo "=== 5/6 Python sanal ortamı ==="
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
VENV_DIR="$HOME/cop-kovasi-venv"
if [ ! -d "$VENV_DIR" ]; then
    python3 -m venv "$VENV_DIR"
fi
source "$VENV_DIR/bin/activate"
pip install --upgrade pip

echo "=== 6/6 Python bağımlılıkları ==="
pip install -r "$SCRIPT_DIR/../requirements-pi.txt"

echo ""
echo "✅ Kurulum tamamlandı!"
echo ""
echo "Sonraki adımlar:"
echo "  1. Kamera testi : python3 -c \"from picamera2 import Picamera2; Picamera2().start(); import time; time.sleep(1); print('Kamera OK')\""
echo "  2. Model kurulumu: raspi/model/ klasörüne .tflite + labels.txt kopyalayın"
echo "  3. Çalıştırma    : source $VENV_DIR/bin/activate && python3 main.py"
echo ""
echo "Not: Her oturumda sanal ortamı etkinleştirmeyi unutmayın:"
echo "  source $VENV_DIR/bin/activate"