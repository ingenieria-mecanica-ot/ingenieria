"""Compara dos medidas de rutas_redler.py. python comparar_rr.py <antes> <después>"""
import json
import sys

sys.stdout.reconfigure(encoding="utf-8")
a, b = (json.load(open(p, encoding="utf-8")) for p in sys.argv[1:3])
assert a.keys() == b.keys()
mal = [k for k in a if any(a[k][c] != b[k][c] for c in ("error", "avisos", "piezas")) or abs(a[k]["kg"] - b[k]["kg"]) > 0.001 or b[k]["error"] or b[k]["de C:"]]
for k in a:
    if k in mal or k.count("\\") < 2 or a[k]["avisos"] or a[k]["de C:"]:
        print(k, "|", {c: (a[k][c], b[k][c]) if c != "de C:" else (len(a[k][c]), len(b[k][c])) for c in a[k]})
print("Resumen: ensambles", len(a), "| distintos", len(mal))
