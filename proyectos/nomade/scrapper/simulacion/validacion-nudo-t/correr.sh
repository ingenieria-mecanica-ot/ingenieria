#!/usr/bin/env bash
# bash correr.sh <carpeta con g.med, m.med, f.med, caso.comm y caso.export>: corre las tres mallas dentro del entorno de simulacion.
A="$(cd "$1" && pwd)"; source ~/sim/repo/herramientas/simulacion/entorno/activar.sh
for t in ${2:-g m f}; do
  d=~/sim/corridas/vt/$t; mkdir -p "$d"; cp "$A/$t.med" "$d/malla.med"; cp "$A"/caso.* "$d"; cd "$d"
  aster caso.export > consola.txt 2>&1 && cp u.rmed "$A/u_$t.rmed" && echo "$t OK, avisos $(grep -c '<A>' caso.mess)" || { echo "$t FALLA"; grep -A12 '<[EF]>' caso.mess | head -20; }
done
