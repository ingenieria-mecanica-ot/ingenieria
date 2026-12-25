#!/usr/bin/env bash
# Activa el entorno de simulación en la terminal:  source activar.sh  (alias: sim)
#
# Comandos que deja disponibles:
#   aster <caso.export>        Code_Aster           saturne <args>   code_saturne
#   ccx -i <caso>              CalculiX             blockMesh, simpleFoam, ...  OpenFOAM
#   saturne-gui [setup.xml]    GUI de Code_Saturne  salome-cfd       SALOME con CFDStudy
#   salome-meca                GUI de Code_Aster (AsterStudy)
#   new_run <carpeta de caso>  copia el caso a ~/sim/corridas y entra
#   ver <resultado>            abre en ParaView; con --png <imagen> guarda la imagen
export SIM_ENV="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
export SIM_TOOLS="$(dirname "$SIM_ENV")"
set -a; source "$SIM_ENV/versiones.env"; set +a

# El bashrc de OpenFOAM devuelve códigos no nulos al cargar: no usar con 'set -e'.
_foam="/usr/lib/openfoam/openfoam$OPENFOAM_VERSION/etc/bashrc"
# Va dentro de una función: así no recibe como opciones los argumentos del script que activa.
_load_foam() { source "$_foam" || true; }
[[ -f "$_foam" ]] && _load_foam || echo "sim: falta OpenFOAM v$OPENFOAM_VERSION" >&2
unset _foam; unset -f _load_foam
[[ -f "$SIM_VENV/bin/activate" ]] && source "$SIM_VENV/bin/activate" || echo "sim: falta el venv $SIM_VENV" >&2

# env -i por dentro (--cleanenv): el MPI y el PYTHONPATH de OpenFOAM no se cuelan en la imagen.
_in() {  # imagen comando...
    local image="$SIM_IMAGES/$1"; shift
    [[ -f "$image" ]] || { echo "sim: falta la imagen $image" >&2; return 1; }
    apptainer exec --cleanenv --env "DISPLAY=${DISPLAY:-},LIBGL_ALWAYS_SOFTWARE=1" \
        --bind "$PWD" "$image" "$@"
}
aster()       { _in "code_aster_$CODE_ASTER_VERSION.sif" bash -c '. /opt/activate.sh; exec run_aster "$@"' aster "$@"; }
saturne()     { _in "code_saturne_$CODE_SATURNE_VERSION.sif" code_saturne "$@"; }
saturne-gui() { saturne gui "$@"; }
salome-cfd()  { _in "salome_cfd_$SALOME_CFD_VERSION.sif" salome "$@"; }
salome-meca() {
    [[ -f "$SIM_IMAGES/$SALOME_MECA_FILE" ]] || { echo "sim: falta SALOME_MECA; ver README.md, Instalación, paso 4" >&2; return 1; }
    apptainer run --bind "$PWD" "$SIM_IMAGES/$SALOME_MECA_FILE" "$@"
}

new_run() {
    local src; src="$(cd "$1" && pwd)" || return 1
    local dst="$SIM_RUNS/$(date +%Y%m%d-%H%M%S)_$(basename "$src")"
    mkdir -p "$dst" && cp -r "$src"/. "$dst"/
    git -C "$src" rev-parse HEAD > "$dst/COMMIT" 2>/dev/null || true
    echo "Corrida: $dst"; cd "$dst"
}

ver() {
    local dir="$SIM_TOOLS/visualizacion" png=() win=() paths=() r
    if [[ "$1" == "--png" ]]; then
        mkdir -p "$(dirname "$2")"
        png=(--png "$(wslpath -w "$(cd "$(dirname "$2")" && pwd)")\\$(basename "$2")"); shift 2
    fi
    [[ $# -gt 0 ]] || set -- .
    mapfile -t paths < <(python "$dir/preparar.py" "$@")
    [[ ${#paths[@]} -gt 0 ]] || { echo "ver: nada para visualizar" >&2; return 1; }
    for r in "${paths[@]}"; do win+=("$(wslpath -w "$r")"); done
    local cmd; cmd="$(wslpath -w "$dir/paraview.cmd")"
    # cmd.exe no acepta una carpeta de Linux como directorio de trabajo: se lanza desde C:.
    # setsid -f separa la ventana: con & solo, WSL la mata al cerrar la shell.
    if [[ ${#png[@]} -gt 0 ]]; then (cd /mnt/c && cmd.exe /c "$cmd" "${png[@]}" "${win[@]}")
    else (cd /mnt/c && setsid -f cmd.exe /c "$cmd" "${win[@]}" </dev/null >/dev/null 2>&1); fi
}
export -f _in aster saturne new_run ver
