"""Redler_V17 - Piston.r3d desde V16: travesaño entre los dos pivotes inferiores y pivote izquierdo libre a lo largo del pasador.

Por qué: las diagonales M169 y M170 (80x80, de los nudos del pivote a las ruedas) empujan los dos nudos N14 y N60 hacia el centro del carro.
No hay barra entre ellos, así que en V16 el que hace de puntal es el redler: 40 a 51 kN a lo largo de cada pasador, en sentidos opuestos.
- Barra nueva TP1, tubo 50x50x3.2, entre los largueros M14 y M16, a 70 mm de los nudos del pivote hacia la torre (X = 680): ahí pasa con
  37 mm libres contra el redler en todo el recorrido de la regulación (hueco medido en el STEP V8).
- RPI, extremo J: corte local y liberado (máscara 128, bit 7: J dy). Es el juego de unos 5 mm por lado del pasador. RPD queda fija y toma el neto.
Uso: python3 v17_desde_v16.py V16.r3d V17.r3d"""
import re, sys, uuid
import v20_desde_v19 as v
X = 680.0
t = v.leer(sys.argv[1]); N = v.nudos(t); lab = [n[0] for n in N]
assert not {'NTD', 'NTI'} & set(lab)
base = next(n for n in N if n[0] == 'N123')[4]
def nudo(l, x, y, z): return re.sub(r'("[^"]*")(\s+\S+){3}', lambda m: '%s %19.12e %19.12e %19.12e' % (m[1], x, y, z), base, count=1).replace(v.q(base)[0], '"%-32s"' % l)
L = v.bloque(t, 'NODES')[3]
t = v.poner(t, 'NODES', L + [nudo('NTI', X, -612.5, 3000), nudo('NTD', X, 612.5, 3000)])
nb = len(v.barras(t)); i0 = len(L) + 1
for nombre in re.findall(r'\n\[([^\]]+)\] <%d>' % nb, t):
    L = v.bloque(t, nombre)[3]; m = [l for l in L if v.q(l) and v.q(l)[0].strip('" ') == 'M130']
    if not m: continue
    n = v.con_label(m[0], 'TP1')
    if nombre == '.MEMBERS_MAIN_DATA': n = v.linea_barra(m[0], 'TP1', i0, i0 + 1, v.barras(t)[[b['lab'] for b in v.barras(t)].index('M130')]['set'])
    if 'SUPPLEMENTARY' in nombre: n = re.sub(r'"[0-9a-f-]{36}"', '"%s"' % uuid.uuid5(uuid.NAMESPACE_URL, 'nomade/scrapper/TP1'), n)
    t = v.poner(t, nombre, L + [n]); print(nombre)
L = v.bloque(t, '.MEMBERS_MAIN_DATA')[3]
for k, l in enumerate(L):
    if v.q(l)[0].strip('" ') == 'RPI':
        p = l.split(v.q(l)[2], 1); w = p[1].split(' '); r = [j for j, x in enumerate(w) if x][9]; assert w[r] == '0', w[:14]; w[r] = '128'; L[k] = p[0] + v.q(l)[2] + ' '.join(w)
t = v.poner(t, '.MEMBERS_MAIN_DATA', L); v.escribir(sys.argv[2], t)
B = {b['lab']: b for b in v.barras(t)}; N = v.nudos(t); assert len(B) == nb + 1
for b in ('TP1', 'RPI', 'RPD', 'M130'): print(b, N[B[b]['a'] - 1][:4], N[B[b]['b'] - 1][:4], 'set', B[b]['set'], 'liberación', B[b]['v'][9])
