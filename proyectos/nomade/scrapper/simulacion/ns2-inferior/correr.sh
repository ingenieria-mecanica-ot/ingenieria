#!/usr/bin/env bash
# bash correr.sh <carpeta con este repo reducido y las mallas comprimidas> "<mallas>"   (WSL de LaurusFede). Deja <malla>.npz con lo que pide LECTURA.md.
set -e
AQ="$1"; source ~/sim/repo/herramientas/simulacion/entorno/activar.sh
for t in $2; do
  d=~/sim/corridas/ns2c/$t; mkdir -p "$d"; cd "$d"; xz -dc "$AQ/$t.xz" > malla.med; xz -dc "$AQ/$t.npz.xz" > malla.npz; cp "$AQ/$t.json" secciones.json; cp "$AQ"/caso.comm "$AQ"/caso.export .
  date +"%H:%M $t empieza"; aster caso.export > consola.txt 2>&1 || { tail -15 consola.txt; exit 1; }
  date +"%H:%M $t resuelto, $(grep -c '<A>' caso.mess || true) avisos"
  PYTHONPATH=~/sim/corridas/ns10/lib python3 "$AQ/lectura.py" "$d" "$d" "$AQ/r_$t.npz"; date +"%H:%M $t leido"
done
