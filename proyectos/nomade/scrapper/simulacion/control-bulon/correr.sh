#!/usr/bin/env bash
# bash correr.sh <carpeta con b<h>.med, caso.comm y caso.export> [tamaños]: deja fuerzas_<h>.json. WSL de LaurusFede.
A="$(cd "$1" && pwd)"; source ~/sim/repo/herramientas/simulacion/entorno/activar.sh
for t in ${2:-3 2}; do
  d=~/sim/corridas/bulon/$t; mkdir -p "$d"; cp "$A/b$t.med" "$d/malla.med"; cp "$A"/caso.* "$d"; cd "$d"; sed -i "s#open('fuerzas.json'#open('$d/fuerzas.json'#" caso.comm
  aster caso.export > consola.txt 2>&1 || { echo "$t FALLA"; grep -A14 -E '<[EFS]>|Traceback|<EXCEPTION>' caso.mess | tail -40; }
  cp fuerzas.json "$A/fuerzas_$t.json"; echo "$t listo $(date +%H:%M)"
done
