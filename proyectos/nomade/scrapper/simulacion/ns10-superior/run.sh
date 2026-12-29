#!/usr/bin/env bash
# bash run.sh <nombre> <carpeta con malla.med y secciones.json>   (dentro del entorno de simulacion). La malla se hace con mesh.py.
set -e
AQUI="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source ~/sim/repo/herramientas/simulacion/entorno/activar.sh
d=~/sim/corridas/ns10/$1; mkdir -p "$d"; cp "$2"/malla.med "$2"/secciones.json "$AQUI"/caso.comm "$AQUI"/caso.export "$d"; cd "$d"
aster caso.export > consola.txt 2>&1 || { tail -15 consola.txt; grep -A12 "<[EF]>" caso.mess | head -40; exit 1; }
echo "$1 listo, $(grep -c '<A>' caso.mess || true) avisos"; ls -la u.rmed
