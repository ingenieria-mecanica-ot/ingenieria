"""Reemplaza en G: 8 de los 9 STEP de 10.03. El destino tiene que ser igual al respaldo antes de escribir; se comprueba sha1 y tamaño después. El noveno se controla intacto."""
import csv, hashlib, os, shutil, sys
R = 'C:/ingenieria/respaldo-G-20261231-step-10.03/'; N = 'C:/ingenieria/planta-20261230/step-10.03/'
G = 'G:/Unidades compartidas/Ingeniería/Proyectos/10-Frac-sand Silo/10.03-Scrapper/V_Actual/Archivos Exportados/STEP/'
h = lambda p: hashlib.sha1(open(p, 'rb').read()).hexdigest()
F = {r[0].replace('\\', '/'): r[1] for r in csv.reader(open(R + 'sha1.csv', encoding='utf-8-sig')) if r[0].endswith('.STEP')}
nov = [f for f in F if 'CT Colectora' in f]; L = [f for f in F if f not in nov]; assert len(L) == 8 and len(nov) == 1
for f in F: assert h(R + f) == F[f] == h(G + f), 'G: cambió: ' + f
for f in L: assert os.path.getsize(N + f) > 1e6 and h(N + f) != F[f], f
print('previo OK: respaldo y G: iguales en los 9')
if '--si' in sys.argv:
    for f in L: shutil.copyfile(N + f, G + f); print(h(G + f) == h(N + f), round(os.path.getsize(G + f) / 1e6, 1), 'MB', f)
    print('noveno intacto', h(G + nov[0]) == F[nov[0]], '| sobrantes', [x for a, _, fs in os.walk(G) for x in fs if x.startswith('~') or x.endswith('.tmp')])
