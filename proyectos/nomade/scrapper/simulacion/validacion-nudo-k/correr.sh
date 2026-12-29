#!/usr/bin/env bash
# bash correr.sh <carpeta con los .med, caso.comm y caso.export> "<mallas>": deja u_<malla>.rmed en la misma carpeta.
A="$(cd "$1" && pwd)"; source ~/sim/repo/herramientas/simulacion/entorno/activar.sh
for t in $2; do
  d=~/sim/corridas/kjoint/$t; mkdir -p "$d"; cp "$A/$t.med" "$d/malla.med"; cp "$A"/caso.* "$d"; cd "$d"; rm -f u.rmed; s=$SECONDS
  aster caso.export > consola.txt 2>&1; [ -s u.rmed ] && cp u.rmed "$A/u_$t.rmed" && echo "$t OK $((SECONDS-s)) s" || { echo "$t FALLA"; grep -A12 '<[EF]>' caso.mess | head -24; }
done
echo FIN
