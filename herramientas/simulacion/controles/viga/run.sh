#!/usr/bin/env bash
# Viga en voladizo: Gmsh, Code_Aster, CalculiX y control contra la teoría.
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "$HERE/../../entorno/activar.sh"
new_run "$HERE" && python mesh.py || exit 1
aster beam.export > aster.log 2>&1 || echo "Code_Aster terminó con error: ver beam.mess"
ccx -i beam_ccx > ccx.log 2>&1 || echo "CalculiX terminó con error: ver ccx.log"
python check.py
