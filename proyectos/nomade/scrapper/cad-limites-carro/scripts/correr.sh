# bash correr.sh <registro> <script> [argumentos]: corre en un SolidWorks propio, dejando el registro en el archivo
L=$1; S=$(cd "$(dirname "$0")" && pwd -W)/$2; shift 2
cd "$(dirname "$0")/../../cad-recorrido-motor-step/scripts" || exit 1
PYTHONPATH=$(dirname "$S") PYTHONIOENCODING=utf-8 timeout 150 python -u correr_aparte.py "$S" "$@" >"$L" 2>&1 </dev/null
r=$?
# si se cortó por tiempo, cierra solo la sesión que abrió este script
p=$(sed -n 's/^sesión propia \([0-9]*\).*/\1/p' "$L" | head -1)
[ $r -ne 0 ] && [ -n "$p" ] && taskkill //f //pid "$p" >>"$L" 2>&1
exit $r
