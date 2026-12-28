"""Arma y calcula en cola, de a uno. Uso: python cola.py <carpeta de trabajo> <cargas> <salida> <resultados> arma:<modelo> calc:<archivo sin extension> [...]"""
import os, subprocess, sys
W, CAR, SAL, RES = sys.argv[1:5]; A = os.path.dirname(os.path.abspath(__file__))
for x in sys.argv[5:]:
    k, n = x.split(':', 1); print('>>', k, n, flush=True)
    a = ['armar.py', W, CAR, SAL, n] if k == 'arma' else ['armar_ups.py', W, os.path.join(os.path.dirname(CAR), 'ups.json'), SAL] if k == 'ups' else ['calcular_todo.py', RES, os.path.join(SAL, n + '.ideaCon')]
    r = subprocess.run([sys.executable, *a], cwd=A, capture_output=True, text=True, errors='replace'); print(r.stdout[-3000:], *(['CODIGO', r.returncode, r.stderr[-600:]] if r.returncode else []), flush=True)
print('FIN COLA')
