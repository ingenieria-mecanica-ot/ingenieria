#!/usr/bin/env bash
# Canal laminar 2D (Poiseuille), el mismo caso en OpenFOAM y en Code_Saturne.
#   bash run.sh [openfoam|saturne]      sin argumento corre los dos
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "$HERE/../../entorno/activar.sh"
new_run "$HERE" || exit 1
case="$PWD"; failed=0

if [[ "${1:-openfoam}" == openfoam ]]; then
    cd "$case/openfoam"
    blockMesh > log.blockMesh 2>&1 && checkMesh > log.checkMesh 2>&1 && simpleFoam > log.simpleFoam 2>&1
    grep -q "SIMPLE solution converged" log.simpleFoam \
        && echo "OK    OpenFOAM: convergió por residuo" || { echo "FALLA OpenFOAM: no convergió; ver $PWD/log.*"; failed=1; }
    touch case.foam
    python ../check.py OpenFOAM case.foam || failed=1
fi
if [[ "${1:-saturne}" == saturne ]]; then
    cd "$case/saturne"
    mkdir -p RESU SRC            # Code_Saturne reconoce un caso por DATA, RESU y SRC
    saturne run --param setup.xml --id run > saturne.log 2>&1 \
        && echo "OK    Code_Saturne: terminó sin error" || { echo "FALLA Code_Saturne: ver $PWD/saturne.log"; failed=1; }
    python ../check.py Code_Saturne RESU/run/postprocessing/RESULTS_FLUID_DOMAIN.case || failed=1
fi
exit $failed
