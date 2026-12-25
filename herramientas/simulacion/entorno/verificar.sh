#!/usr/bin/env bash
# Verificador del entorno. Cada programa resuelve un caso con respuesta conocida.
#   bash herramientas/simulacion/entorno/verificar.sh
# Sale con código 0 solo si no hay fallas. SALOME_MECA faltante se avisa aparte:
# es solo la GUI y se instala a mano.
source "$(dirname "${BASH_SOURCE[0]}")/activar.sh"
fails=0; total=0
check() {  # texto comando...
    local text="$1"; shift; total=$((total+1))
    if "$@" >/dev/null 2>&1; then echo "OK    $text"; else echo "FALLA $text"; fails=$((fails+1)); fi
}
control() {  # carpeta: cada línea OK/FALLA de run.sh cuenta como un control
    local out rc n; out="$(bash "$SIM_TOOLS/controles/$1/run.sh" 2>&1)"; rc=$?
    grep -E '^(OK|FALLA)' <<<"$out"
    n=$(grep -cE '^(OK|FALLA)' <<<"$out"); total=$((total+n))
    fails=$((fails + $(grep -c '^FALLA' <<<"$out")))
    # Si el script se cortó antes de controlar, también es una falla.
    if [[ $rc -ne 0 && $(grep -c '^FALLA' <<<"$out") -eq 0 ]]; then
        echo "FALLA control $1 no terminó: $(tail -1 <<<"$out")"; fails=$((fails+1)); total=$((total+1))
    fi
}
echo "== Sistema"
check "Ubuntu $UBUNTU_CODENAME" grep -q "$UBUNTU_CODENAME" /etc/os-release
check "corridas fuera de /mnt ($SIM_RUNS)" test "${SIM_RUNS#/mnt/}" = "$SIM_RUNS"
echo "== Versiones"
check "OpenFOAM v$OPENFOAM_VERSION" test "$WM_PROJECT_VERSION" = "v$OPENFOAM_VERSION"
check "Code_Aster $CODE_ASTER_VERSION" grep -q "$CODE_ASTER_VERSION" <(aster --version 2>&1)
check "Code_Saturne $CODE_SATURNE_VERSION" grep -q "$CODE_SATURNE_VERSION" <(saturne info --version 2>&1)
check "CalculiX" command -v ccx
while read -r pkg; do check "Python $pkg" grep -qix "$pkg" <(pip freeze); done < <(grep == "$SIM_ENV/requirements.txt")
echo "== Control FEA: viga (Code_Aster y CalculiX)";   control viga
echo "== Control CFD: canal (OpenFOAM y Code_Saturne)"; control canal
echo "== GUI"
check "imagen de SALOME_CFD" test -f "$SIM_IMAGES/salome_cfd_$SALOME_CFD_VERSION.sif"
check "ventanas de Linux en Windows (WSLg)" test -S /tmp/.X11-unix/X0
[[ -f "$SIM_IMAGES/$SALOME_MECA_FILE" ]] && echo "OK    imagen de SALOME_MECA" \
    || echo "AVISO SALOME_MECA no está instalado (GUI de Code_Aster; README.md, Instalación, paso 4)"
echo "== Control negativo"
# Un resultado con 5 % de error tiene que ser rechazado; si pasa, el control no sirve.
bad="$(mktemp -d)"; last="$(ls -dt "$SIM_RUNS"/*_viga | head -1)"
cp "$last"/{params.json,beam_ccx.dat,check.py} "$bad"/ 2>/dev/null
python - "$last/aster.json" "$bad/aster.json" <<'PY' 2>/dev/null
import json, sys
d = json.load(open(sys.argv[1])); d["tip_uz_m"] *= 1.05; json.dump(d, open(sys.argv[2], "w"))
PY
check "una flecha 5 % errada se rechaza" bash -c "cd '$bad' && test -s aster.json && ! python check.py"
rm -rf "$bad"
printf '\nResultado: %d controles, %d fallas\n' "$total" "$fails"
exit $((fails > 0))
