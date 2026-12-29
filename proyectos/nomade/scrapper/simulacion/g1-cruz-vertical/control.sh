#!/usr/bin/env bash
# Caso de respuesta conocida: bash control.sh
set -e
AQUI="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"; source ~/sim/repo/herramientas/simulacion/entorno/activar.sh
d=~/sim/corridas/g1/control; mkdir -p "$d"; cp "$AQUI"/{control_voladizo.py,caso.json,caso.comm,caso.export} "$d"; cd "$d"
python control_voladizo.py malla malla.med 2.8; aster caso.export > consola.txt 2>&1 || { tail -15 consola.txt; exit 1; }
python control_voladizo.py comparar reacciones.json
