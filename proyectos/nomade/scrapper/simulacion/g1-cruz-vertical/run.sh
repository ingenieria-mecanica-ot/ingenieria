#!/usr/bin/env bash
# Corre las mallas y variantes:  bash run.sh "<nombre> <tamano fino> <lado> <espesor>" ...   (dentro del entorno de simulacion)
set -e
AQUI="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source ~/sim/repo/herramientas/simulacion/entorno/activar.sh
for v in "$@"; do
  set -- $v; d=~/sim/corridas/g1/$1; mkdir -p "$d"; cp "$AQUI"/{mesh.py,caso.json,caso.comm,caso.export} "$d"; cd "$d"
  python mesh.py malla.med $2 $3 $4 | tee malla.json; aster caso.export > consola.txt 2>&1 || { tail -15 consola.txt; grep -A12 "<[EF]>" caso.mess | head -40; exit 1; }
  echo "$1 listo $(grep -c '<A>' caso.mess || true) avisos"
done
