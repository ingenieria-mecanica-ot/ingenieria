#!/usr/bin/env bash
# Paso 2 de 2 de la instalación (dentro de Ubuntu en WSL).
#   bash herramientas/simulacion/entorno/instalar_wsl.sh
# Se puede repetir: lo que ya está en la versión pedida se saltea.
# Baja unos 7 GB. Pide sudo. Al final corre verificar.sh.
set -eo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "$HERE/versiones.env"
step() { printf '\n== %s\n' "$*"; }

grep -q "$UBUNTU_CODENAME" /etc/os-release || { echo "Hace falta Ubuntu $UBUNTU_CODENAME" >&2; exit 1; }
mkdir -p "$SIM_IMAGES" "$SIM_RUNS" "$SIM_SRC/tmp"

# Baja un archivo y no lo usa si el sha256 no es el fijado.
download() {  # url sha256 -> ruta
    local file="$SIM_SRC/$(basename "$1")"
    [[ -f "$file" ]] || wget -q -O "$file" "$1"
    echo "$2  $file" | sha256sum -c --status || { rm -f "$file"; echo "sha256 distinto: $1" >&2; exit 1; }
    echo "$file"
}

step "Paquetes de Ubuntu (incluye CalculiX)"
sudo apt-get update -q
sudo apt-get install -y wget ca-certificates python3-venv calculix-ccx \
    libglu1-mesa libxcursor1 libxinerama1 libxft2 libxrender1 libgl1 libxi6

step "OpenFOAM v$OPENFOAM_VERSION"
if [[ ! -f "/usr/lib/openfoam/openfoam$OPENFOAM_VERSION/etc/bashrc" ]]; then
    repo_script="$(download https://dl.openfoam.com/add-debian-repo.sh "$SHA256_OPENFOAM_REPO_SCRIPT")"
    sudo bash "$repo_script"
    sudo apt-get update -q
    sudo apt-get install -y "openfoam$OPENFOAM_VERSION-default"
fi

step "Apptainer $APPTAINER_VERSION"
if [[ "$(apptainer --version 2>/dev/null)" != *"$APPTAINER_VERSION"* ]]; then
    deb="$(download "https://github.com/apptainer/apptainer/releases/download/v$APPTAINER_VERSION/apptainer_${APPTAINER_VERSION}_amd64.deb" "$SHA256_APPTAINER")"
    sudo apt-get install -y "$deb"
fi

export APPTAINER_TMPDIR="$SIM_SRC/tmp" APPTAINER_CACHEDIR="$SIM_SRC/cache"
pull() {  # archivo.sif imagen@sha256
    step "$1"
    [[ -f "$SIM_IMAGES/$1" ]] || apptainer pull "$SIM_IMAGES/$1" "docker://$2"
}
pull "code_aster_$CODE_ASTER_VERSION.sif"     "$CODE_ASTER_IMAGE"
pull "code_saturne_$CODE_SATURNE_VERSION.sif" "$CODE_SATURNE_IMAGE"
pull "salome_cfd_$SALOME_CFD_VERSION.sif"     "$SALOME_CFD_IMAGE"
apptainer cache clean -f >/dev/null

step "Python"
[[ -d "$SIM_VENV" ]] || python3 -m venv "$SIM_VENV"
"$SIM_VENV/bin/pip" install -q -r "$HERE/requirements.txt"

step "Alias 'sim' en ~/.bashrc"
grep -qF "alias sim=" "$HOME/.bashrc" || echo "alias sim='source \"$HERE/activar.sh\"'" >> "$HOME/.bashrc"

bash "$HERE/verificar.sh"
