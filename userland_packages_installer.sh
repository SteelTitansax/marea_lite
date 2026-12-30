
#!/usr/bin/env bash

# ==========================================================
# MAREA LITE - INSTALADOR DE DEPENDENCIAS UBUNTU
# Author: Manuel Portero Leiva
# ==========================================================

set -Eeuo pipefail

echo "=========================================="
echo "  MAREA LITE - UBUNTU DEPENDENCIES"
echo "=========================================="

# Comprobar que no se ejecuta como root
if [[ "$EUID" -eq 0 ]]; then
    echo "Ejecuta el script como usuario normal usando sudo."
    exit 1
fi

# Comprobar Ubuntu/Debian
if ! command -v apt-get >/dev/null 2>&1; then
    echo "Este instalador requiere Ubuntu o Debian."
    exit 1
fi

echo "[1/5] Actualizando repositorios..."
sudo apt-get update

echo "[2/5] Instalando herramientas de desarrollo..."
sudo apt-get install -y --no-install-recommends \
    build-essential \
    cmake \
    pkg-config \
    git \
    curl \
    wget \
    ca-certificates \
    software-properties-common \
    python3 \
    python3-pip \
    python3-venv \
    python3-dev

echo "[3/5] Instalando librerías nativas..."
sudo apt-get install -y --no-install-recommends \
    libffi-dev \
    libssl-dev \
    libsqlite3-dev \
    libopenblas-dev \
    libomp-dev \
    libsndfile1 \
    libsndfile1-dev

echo "[4/5] Instalando herramientas multimedia y OCR..."
sudo apt-get install -y --no-install-recommends \
    ffmpeg \
    poppler-utils \
    tesseract-ocr \
    tesseract-ocr-spa \
    tesseract-ocr-eng

echo "[5/5] Instalando herramientas de diagnóstico del sistema..."
sudo apt-get install -y --no-install-recommends \
    procps \
    util-linux \
    lsb-release \
    pciutils \
    usbutils \
    dmidecode \
    lshw \
    smartmontools \
    iproute2 \
    net-tools \
    dnsutils \
    htop \
    inxi \
    fdisk \
    parted

echo ""
echo "=========================================="
echo " INSTALACION COMPLETADA"
echo "=========================================="

echo "Comprobando herramientas..."

for cmd in python3 ffmpeg pdftoppm tesseract git; do
    if command -v "$cmd" >/dev/null 2>&1; then
        echo "[OK] $cmd"
    else
        echo "[ERROR] No se encuentra $cmd"
    fi
done

echo ""
echo "Dependencias de Ubuntu instaladas."
echo ""
echo "Ahora instala las dependencias Python:"
echo ""
echo "  python3 -m venv venv"
echo "  source venv/bin/activate"
echo "  python -m pip install --upgrade pip setuptools wheel"
echo "  pip install -r requirements.txt"
echo ""
echo "NOTA: PyTorch y llama-cpp-python pueden necesitar"
echo "instalaciones específicas según CPU o GPU."
echo ""
echo "MAREA LITE READY!"
