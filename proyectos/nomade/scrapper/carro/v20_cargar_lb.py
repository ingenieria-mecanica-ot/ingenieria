"""Carga las longitudes sin arriostrar aprobadas por Fede (18 dic 2026) en los V20 del puente.

Bloque [.MEMBERS_DESIGN_PARAMETERS], campos tras el rótulo y un entero:
  1 Lb y-y · 2 Lb z-z · 3 Lcomp top · 4 Lcomp bot · 5 L-torque
Códigos (leídos de Arcos Reticulados.r3d contra su .txt exportado):
  -1 vacío (en Lcomp top, -1 = Lbyy) · -2 Segment · -3 en Lcomp bot = Lbyy · positivo = mm

Qué cambia, y nada más:
  - Lb y-y y Lb z-z de las 15 barras de TABLA.
  - Lcomp bot = Lbyy en los HEB120 del riel (el transversal sujeta las dos alas: STEP del 9 dic).
  - Lb z-z = 1025 en los HEB120 de 2050: el montante C50 del medio los sostiene en vertical.
    Lb y-y queda vacío (2050): ese montante no frena el pandeo de costado.

Se puede correr sobre un archivo ya cargado: solo completa lo que falte.

Uso: python v20_cargar_lb.py [--prueba <salida>] <archivo.r3d> [...]
     Sin --prueba respalda cada archivo en <carpeta>/_respaldo_antes_de_Lbzz/ y lo reescribe.
     No toca archivos abiertos en RISA (.lock) ni pisa un respaldo existente.
"""
import os
import re
import shutil
import sys

import v20_desde_v19 as v

CINTA, REF, VIGA = '3_Larguero Cinta', '2_Refuerzo 80x80 Redler', '2_Viga Ruedas Redler'
HEB, MONTANTE = '1_Larguero HEB120', '1_Montante C50'
# barra: (set, largo, Lb y-y, Lb z-z) en mm
TABLA = {
    'M50': (CINTA, 2000, 500, 1100), 'M61': (CINTA, 2000, 500, 1100),
    'M51': (CINTA, 2000, 250, 1050), 'M53': (CINTA, 2000, 250, 1050),
    'M58': (CINTA, 2000, 250, 1050), 'M60': (CINTA, 2000, 250, 1050),
    'M52': (CINTA, 2000, 250, 1000), 'M59': (CINTA, 2000, 250, 1000),
    'M54': (CINTA, 6126, 426, 2050), 'M57': (CINTA, 6126, 426, 2050),
    'M55': (CINTA, 6000, 300, 2050), 'M56': (CINTA, 6000, 300, 2050),
    'M489': (REF, 1500, 1100, 1100), 'M490': (REF, 1500, 1100, 1100),
    'M485': (VIGA, 2500, 1225, 1225),
}
NOMBRE = '.MEMBERS_DESIGN_PARAMETERS'
LINEA = re.compile(r'("[^"]*"\s+\S+)((?:\s+\S+){5})(.*)', re.S)


def perfiles(t):
    """rótulo -> (nombre del set laminado, largo)"""
    N, hr = v.nudos(t), v.bloque(t, '.HR_STEEL_SECTION_SETS')[3]
    out = {}
    for m in v.barras(t):
        if m['tipo'] == '1':
            a, b = N[m['a'] - 1][1:4], N[m['b'] - 1][1:4]
            out[m['lab']] = (v.q(hr[m['set']])[0].strip('" '),
                             sum((p - q) ** 2 for p, q in zip(a, b)) ** 0.5)
    return out


def con_montante(t):
    """HEB120 de 2050 con un montante C50 vertical que llega a su nudo central."""
    N, M = v.nudos(t), v.barras(t)
    hr = v.bloque(t, '.HR_STEEL_SECTION_SETS')[3]
    s = lambda m: v.q(hr[m['set']])[0].strip('" ') if m['tipo'] == '1' else ''
    p = lambda i: N[i - 1][1:4]
    pies = {v.clave(*p(m[k])) for m in M if s(m) == MONTANTE for k in 'ab'
            if abs(p(m['a'])[0] - p(m['b'])[0]) < 1 and abs(p(m['a'])[2] - p(m['b'])[2]) < 1}
    out = set()
    for m in M:
        a, b = p(m['a']), p(m['b'])
        if s(m) == HEB and abs(abs(a[0] - b[0]) - 2050) < 1:
            assert v.clave(*[(x + y) / 2 for x, y in zip(a, b)]) in pies, 'sin montante: ' + m['lab']
            out.add(m['lab'])
    assert len(out) == 20, out
    return out


def cargar(crudo):
    """crudo: texto latin-1 del archivo, con sus fines de línea. Devuelve (nuevo, cambios)."""
    P = perfiles(crudo.replace('\r\n', '\n'))
    medios = con_montante(crudo.replace('\r\n', '\n'))
    for lab, (s, largo, _, _) in TABLA.items():
        assert lab in P, 'falta la barra ' + lab
        assert P[lab][0] == s and abs(P[lab][1] - largo) < 1, (lab, P[lab], 'se esperaba', s, largo)
    i = crudo.index('\n[' + NOMBRE + '] <')
    j = crudo.index('\n', i + 1) + 1
    k = crudo.index('\n[', j)
    lineas, cambios = crudo[j:k].split('\n'), {}
    for n, l in enumerate(lineas):
        if not l.strip():
            continue
        lab = l.split('"')[1].strip()
        nuevo = {}
        if lab in TABLA:
            nuevo = {0: '%.6f' % TABLA[lab][2], 1: '%.6f' % TABLA[lab][3]}
        elif lab in P and P[lab][0] == HEB:
            nuevo = {3: '-3.000000'}
            if lab in medios:
                nuevo[1] = '1025.000000'
        if not nuevo:
            continue
        m = LINEA.match(l)
        campos = re.findall(r'\s+\S+', m[2])
        antes = [c.strip() for c in campos]
        for c, x in enumerate(antes):
            assert x in ('-1.000000', nuevo.get(c)), (lab, 'ya tenía otro valor', antes)
        if all(antes[c] == x for c, x in nuevo.items()):
            continue
        for c, x in nuevo.items():
            campos[c] = campos[c].replace(antes[c], x)
        lineas[n] = m[1] + ''.join(campos) + m[3]
        cambios[lab] = (antes, [c.strip() for c in campos])
    return crudo[:j] + '\n'.join(lineas) + crudo[k:], cambios


def control(a, b, cambios):
    """Solo cambian las líneas de las barras previstas, y en ellas solo los campos previstos."""
    A, B = a.split('\n'), b.split('\n')
    assert len(A) == len(B)
    dif = [(x, y) for x, y in zip(A, B) if x != y]
    assert len(dif) == len(cambios)
    for x, y in dif:
        lab = x.split('"')[1].strip()
        p = {0, 1} if lab in TABLA else {1, 3}
        mx, my = LINEA.match(x), LINEA.match(y)
        assert lab in cambios and mx[1] == my[1] and mx[3] == my[3]
        assert {i for i, (c, d) in enumerate(zip(mx[2].split(), my[2].split())) if c != d} <= p


if __name__ == '__main__':
    args, prueba = sys.argv[1:], None
    if args[0] == '--prueba':
        prueba, args = args[1], args[2:]
        os.makedirs(prueba, exist_ok=True)
    for f in args:
        nom = os.path.basename(f)
        assert prueba or not os.path.exists(f + '.lock'), 'abierto en RISA: ' + nom
        with open(f, 'rb') as g:
            crudo = g.read().decode('latin-1')
        nuevo, cambios = cargar(crudo)
        control(crudo, nuevo, cambios)
        dest = os.path.join(prueba, nom) if prueba else f
        if not prueba:
            r = os.path.join(os.path.dirname(f), '_respaldo_antes_de_Lbzz', nom)
            os.makedirs(os.path.dirname(r), exist_ok=True)
            assert not os.path.exists(r), 'ya hay respaldo: ' + r
            shutil.copy2(f, r)
        with open(dest, 'wb') as g:
            g.write(nuevo.encode('latin-1'))
        ej = {c: ' -> '.join(' '.join(x) for x in y) for c, y in cambios.items()}
        print('%s: %d barras cambiadas; %s' % (nom, len(cambios), next(iter(ej.items()), '')))
