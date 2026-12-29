#!/usr/bin/env bash
# bash correr.sh <carpeta con los .med, caso.comm y caso.export>: deja tablas_<malla>.txt en la misma carpeta.
A="$(cd "$1" && pwd)"; source ~/sim/repo/herramientas/simulacion/entorno/activar.sh
for t in g m f a50; do
  d=~/sim/corridas/iiw/$t; mkdir -p "$d"; cp "$A/$t.med" "$d/malla.med"; cp "$A"/caso.* "$d"; cd "$d"; s=$SECONDS
  aster caso.export > consola.txt 2>&1 && cp tablas.txt "$A/tablas_$t.txt" && echo "$t OK $((SECONDS-s)) s" || { echo "$t FALLA"; grep -A12 '<[EF]>' caso.mess | head -20; }
done
