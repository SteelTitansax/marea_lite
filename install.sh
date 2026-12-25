#!/usr/bin/env bash

set -Eeuo pipefail

# ============================================================
# MAREA CHATBOT INSTALLER
# Ubuntu
# ============================================================

VERSION="2.0.0"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$SCRIPT_DIR"
VENV_DIR="$PROJECT_DIR/venv"
DATA_DIR="$HOME/data"

trap 'echo "ERROR: Fallo en la línea $LINENO. Instalación interrumpida."; exit 1' ERR

# ============================================================
# FUNCIONES
# ============================================================

WIDTH=$(tput cols 2>/dev/null || echo 80)

banner() {
    clear 2>/dev/null || true
    printf '%*s\n' "$WIDTH" '' | tr ' ' '='
    printf "%*s\n" "$(( (WIDTH + 5) / 2 ))" \
        "MAREA CHATBOT Installer v${VERSION}"
    printf '%*s\n' "$WIDTH" '' | tr ' ' '='
    echo
}

step() {
    echo
    echo "============================================================"
    echo "$1"
    echo "============================================================"
}

# ============================================================
# COMPROBACIONES
# ============================================================

banner

if [[ $EUID -eq 0 ]]; then
    echo "No ejecutes este script como root."
    echo "Utiliza un usuario normal con permisos sudo."
    exit 1
fi

if ! command -v apt-get >/dev/null 2>&1; then
    echo "Este instalador requiere Ubuntu."
    exit 1
fi

if ! command -v sudo >/dev/null 2>&1; then
    echo "No se encuentra sudo."
    exit 1
fi

cd "$PROJECT_DIR"

# ============================================================
# ACTUALIZAR SISTEMA
# ============================================================

step "Actualizando Ubuntu"

sudo apt-get update

sudo DEBIAN_FRONTEND=noninteractive \
    apt-get upgrade -y

# ============================================================
# DEPENDENCIAS DEL SISTEMA
# ============================================================

step "Instalando herramientas del sistema"

sudo apt-get install -y \
    software-properties-common \
    build-essential \
    curl \
    wget \
    git \
    ca-certificates \
    pkg-config \
    cmake \
    python3 \
    python3-pip \
    python3-venv \
    python3-dev \
    libsqlite3-dev \
    libffi-dev \
    libssl-dev \
    libsndfile1 \
    ffmpeg \
    lshw \
    hwinfo \
    dmidecode \
    smartmontools \
    pciutils \
    usbutils \
    procps \
    util-linux \
    lsb-release \
    net-tools \
    iproute2 \
    dnsutils \
    inxi \
    htop \
    iotop \
    sysstat \
    fdisk \
    parted

# ============================================================
# PYTHON >= 3.11
# ============================================================

step "Configurando Python"

PYTHON_BIN=""

for candidate in python3.14 python3.13 python3.12 python3.11; do
    if command -v "$candidate" >/dev/null 2>&1; then
        PYTHON_BIN="$(command -v "$candidate")"
        break
    fi
done

# En Ubuntu 22.04 el Python predeterminado es 3.10.
# Instalamos Python 3.11 desde Deadsnakes si es necesario.

if [[ -z "$PYTHON_BIN" ]]; then

    UBUNTU_VERSION=$(
        . /etc/os-release
        echo "$VERSION_ID"
    )

    if [[ "$UBUNTU_VERSION" == "22.04" ]]; then

        echo "Instalando Python 3.11 mediante Deadsnakes"

        sudo add-apt-repository ppa:deadsnakes/ppa -y

        sudo apt-get update

        sudo apt-get install -y \
            python3.11 \
            python3.11-venv \
            python3.11-dev

        PYTHON_BIN="$(command -v python3.11)"

    else
        echo "No se encuentra Python 3.11 o superior."
        echo "Instala una versión compatible de Python."
        exit 1
    fi

fi

PYTHON_VERSION=$("$PYTHON_BIN" -c \
    'import sys; print(".".join(map(str,sys.version_info[:2])))')

PYTHON_MAJOR=$("$PYTHON_BIN" -c 'import sys; print(sys.version_info.major)')
PYTHON_MINOR=$("$PYTHON_BIN" -c 'import sys; print(sys.version_info.minor)')

if (( PYTHON_MAJOR < 3 || (PYTHON_MAJOR == 3 && PYTHON_MINOR < 11) )); then
    echo "Se requiere Python 3.11 o superior."
    exit 1
fi

echo "Python seleccionado: $PYTHON_BIN"
echo "Versión: $PYTHON_VERSION"

# ============================================================
# ENTORNO VIRTUAL
# ============================================================

step "Creando entorno virtual"

if [[ ! -d "$VENV_DIR" ]]; then
    "$PYTHON_BIN" -m venv "$VENV_DIR"
fi

source "$VENV_DIR/bin/activate"

python -m pip install --upgrade pip setuptools wheel

# ============================================================
# PYTORCH CPU
# ============================================================

step "Instalando PyTorch CPU"

python -m pip install \
    torch torchvision torchaudio \
    --index-url https://download.pytorch.org/whl/cpu

# ============================================================
# COQUI TTS
# ============================================================

step "Instalando Coqui TTS"

python -m pip install --upgrade coqui-tts

# ============================================================
# SQLITE
# ============================================================

step "Comprobando SQLite"

python -c "import sqlite3; print('SQLite:', sqlite3.sqlite_version)"

# ============================================================
# REQUIREMENTS
# ============================================================

step "Instalando dependencias de MAREA CHATBOT"

if [[ -f "$PROJECT_DIR/requirements.txt" ]]; then

    TEMP_REQUIREMENTS="$(mktemp)"

    # PyTorch y Coqui se instalan por separado para evitar
    # conflictos con versiones antiguas de requirements.txt.

    grep -viE '^[[:space:]]*(torch|torchvision|torchaudio|TTS|coqui-tts)([<=>!~\[]|[[:space:]]|$)' \
        "$PROJECT_DIR/requirements.txt" > "$TEMP_REQUIREMENTS" || true

    python -m pip install -r "$TEMP_REQUIREMENTS"

    rm -f "$TEMP_REQUIREMENTS"

else
    echo "No se encuentra requirements.txt"
    exit 1
fi

# ============================================================
# BASE DE DATOS
# ============================================================

step "Configurando base de datos"

mkdir -p "$DATA_DIR"

if [[ -f "$DATA_DIR/database.db" ]]; then

    echo "La base de datos ya existe en $DATA_DIR"

elif [[ -f "$PROJECT_DIR/database.db" ]]; then

    mv "$PROJECT_DIR/database.db" "$DATA_DIR/database.db"
    echo "Base de datos trasladada correctamente."

elif [[ -f "$HOME/personal_agent/database.db" ]]; then

    mv "$HOME/personal_agent/database.db" "$DATA_DIR/database.db"
    echo "Base de datos recuperada de personal_agent."

else
    echo "No se ha encontrado database.db."
    echo "Comprueba la ubicación de la base de datos."
fi

# ============================================================
# COMPROBACIONES FINALES
# ============================================================

step "Verificando instalación"

python --version
pip --version

python -c "import torch; print('PyTorch:', torch.__version__)"

python -c "import sqlite3; print('SQLite:', sqlite3.sqlite_version)"

python -m pip show coqui-tts

# ============================================================
# FINAL
# ============================================================

echo
echo "============================================================"
echo "MAREA CHATBOT INSTALADO CORRECTAMENTE"
echo "============================================================"

echo
echo "Entorno virtual: $VENV_DIR"
echo "Base de datos: $DATA_DIR/database.db"

echo
echo "Para iniciar MAREA CHATBOT:"

echo "cd \"$PROJECT_DIR\""
echo "source venv/bin/activate"

echo
echo "Instalación finalizada."
