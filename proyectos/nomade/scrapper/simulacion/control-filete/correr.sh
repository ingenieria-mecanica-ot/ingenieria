#!/usr/bin/env bash
# bash correr.sh <carpeta con <malla>.med/.npz/.json, caso.comm, caso.export y reducir.py>: deja r_<malla>.json. WSL de LaurusFede.
A="$(cd "$1" && pwd)"; source ~/sim/repo/herramientas/simulacion/entorno/activar.sh
for t in ${2:-g m p s f}; do
  d=~/sim/corridas/filete/$t; mkdir -p "$d"; cp "$A/$t.med" "$d/malla.med"; cp "$A/$t.npz" "$d/malla.npz"; cp "$A/$t.json" "$d/secciones.json"; cp "$A"/caso.* "$d"; cd "$d"
  aster caso.export > consola.txt 2>&1 || { echo "$t FALLA"; grep -A12 '<[EF]>' caso.mess | head -20; continue; }
  echo "$t"; PYTHONPATH=~/sim/corridas/ns10/lib python3 "$A/reducir.py" "$d" "$d" "$A/r_$t.json"
done
