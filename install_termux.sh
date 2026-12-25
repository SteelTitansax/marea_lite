#!/data/data/com.termux/files/usr/bin/bash

set -Eeuo pipefail

# ============================================================
# MAREA CHATBOT INSTALLER
# TERMUX / ANDROID
# ============================================================

VERSION="2.0.0"

PREFIX="/data/data/com.termux/files/usr"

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

if [[ ! -d "$PREFIX" ]]; then
    echo "Este instalador requiere Termux."
    exit 1
fi

cd "$PROJECT_DIR"

echo "Dispositivo Android detectado."
echo "Arquitectura: $(uname -m)"

# ============================================================
# ACTUALIZAR TERMUX
# ============================================================

step "Actualizando repositorios y paquetes"

pkg update -y

pkg upgrade -y

# ============================================================
# DEPENDENCIAS PRINCIPALES
# ============================================================

step "Instalando dependencias principales"

pkg install -y \
    python \
    ffmpeg \
    sqlite \
    clang \
    make \
    cmake \
    pkg-config \
    openssl \
    libffi \
    git \
    wget \
    curl

# ============================================================
# HERRAMIENTAS DE INFORMACION DEL SISTEMA
# ============================================================

step "Instalando herramientas de sistema"

OPTIONAL_PACKAGES=(
    procps
    util-linux
    inetutils
    iproute2
    dnsutils
    htop
    lsof
)

for package in "${OPTIONAL_PACKAGES[@]}"; do

    if pkg install -y "$package"; then
        echo "$package instalado."
    else
        echo "Aviso: $package no está disponible."
    fi

done

# ============================================================
# PYTHON
# ============================================================

step "Configurando Python"

PYTHON_BIN="$(command -v python)"

PYTHON_VERSION=$(python --version)

echo "Python detectado: $PYTHON_VERSION"

python -m pip install --upgrade pip setuptools wheel

# ============================================================
# ENTORNO VIRTUAL
# ============================================================

step "Creando entorno virtual"

if [[ ! -d "$VENV_DIR" ]]; then

    python -m venv "$VENV_DIR"

fi

source "$VENV_DIR/bin/activate"

python -m pip install --upgrade pip setuptools wheel

# ============================================================
# SQLITE
# ============================================================

step "Comprobando SQLite"

python -c "import sqlite3; print('SQLite:', sqlite3.sqlite_version)"

# ============================================================
# PYTORCH Y COQUI TTS
# ============================================================

step "Configurando inteligencia artificial y voz"

echo "PyTorch no dispone de paquetes oficiales compatibles"
echo "con el entorno nativo de Termux."

echo
echo "Coqui TTS tampoco dispone de una instalación nativa"
echo "soportada oficialmente para Termux."

echo
echo "Se omiten ambos componentes para evitar errores"
echo "de compilación e incompatibilidades."

# ============================================================
# REQUIREMENTS
# ============================================================

step "Instalando dependencias de MAREA CHATBOT"

if [[ -f "$PROJECT_DIR/requirements.txt" ]]; then

    TEMP_REQUIREMENTS="$(mktemp)"

    # Excluir dependencias no compatibles con Termux.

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

    echo "La base de datos ya existe."

elif [[ -f "$PROJECT_DIR/database.db" ]]; then

    mv "$PROJECT_DIR/database.db" "$DATA_DIR/database.db"

    echo "Base de datos trasladada correctamente."

elif [[ -f "$HOME/personal_agent/database.db" ]]; then

    mv "$HOME/personal_agent/database.db" "$DATA_DIR/database.db"

    echo "Base de datos recuperada de personal_agent."

else

    echo "No se ha encontrado database.db."

fi

# ============================================================
# COMPROBACIONES FINALES
# ============================================================

step "Verificando instalación"

python --version

pip --version

python -c "import sqlite3; print('SQLite:', sqlite3.sqlite_version)"

python -c "import sys; print('Arquitectura Python:', sys.version)"

# ============================================================
# FINAL
# ============================================================

echo
echo "============================================================"
echo "MAREA CHATBOT INSTALADO EN TERMUX"
echo "============================================================"

echo
echo "Entorno virtual: $VENV_DIR"

echo "Base de datos: $DATA_DIR/database.db"

echo
echo "Para iniciar MAREA CHATBOT:"

echo "cd \"$PROJECT_DIR\""

echo "source venv/bin/activate"

echo
echo "IMPORTANTE:"
echo "PyTorch y Coqui TTS no están instalados."

echo
echo "Instalación finalizada."
