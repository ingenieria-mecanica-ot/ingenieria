"""Lectura de los reportes .txt de RISA-3D V23 (carro V14, puente V22 y V19_Roz).

El .txt no trae títulos: cada tabla empieza cuando la numeración vuelve a 1 y se reconoce por su forma
(cantidad de columnas y tipo de dato), no por su lugar en el archivo. Unidades: kN, kN·m, mm, rad.
N > 0 es compresión (convención de RISA). Los esfuerzos ya traen el ν de la ISO 5049-1 de las combinaciones.
"""
import csv
import lzma

NAN = float('nan')
num = lambda x: NAN if 'NC' in x or x == '' else float(x)


def leer(f, barras_esf=None, barras_uc=()):
    """barras_esf: barras cuyos esfuerzos se guardan (None = todas). barras_uc: barras con uso por combinación."""
    R = dict(nodos={}, barras={}, lc={}, reac=[], desp=[], esf=[], ext=[], cc={}, sets={}, material={}, uclc={}, dis={}, maxmin={}, filas={})
    ant, tabla, n9 = 0, None, 0
    lc = m = None
    abrir = (lambda: lzma.open(f, 'rt', encoding='latin-1', newline='')) if f.endswith('.xz') else (lambda: open(f, encoding='latin-1', newline=''))
    with abrir() as g:
        for c in csv.reader(g, quotechar="'"):
            if not c or not c[0].isdigit():
                continue
            i, n = int(c[0]), len(c)
            if i != ant + 1 or i == 1:
                tabla, lcn = None, c[1].isdigit()
                if n == 7 and c[1][:1] == 'N' and not R['nodos']:
                    tabla = 'nodos'
                elif n == 11 and c[1][:1] == 'M' and c[2] in R['nodos']:
                    tabla = 'barras'
                elif n == 11 and c[3] in ('Beam', 'Column', 'VBrace', 'HBrace'):
                    tabla = 'sets'
                elif n >= 17 and n % 2 and c[2] in ('No', 'Yes', '') and not R['lc']:
                    tabla = 'lc'
                elif n == 9 and lcn and c[2] in R['nodos']:
                    n9 += 1
                    tabla = {1: 'reac', 2: 'desp'}.get(n9)
                elif n == 10 and lcn and c[3] in ('I', 'J'):
                    tabla = 'ext'
                elif n == 10 and lcn and c[3].isdigit() and 'esf' not in R['filas']:   # la torsión tiene la misma forma y va después
                    tabla = 'esf'
                elif n == 15 and lcn:
                    tabla = 'uclc'
                elif n == 15 and c[1] in R['barras']:
                    tabla = 'dis'
                elif n == 16 and lcn and c[3] == 'max':
                    tabla = 'maxmin'
                elif n == 16 and c[1] in R['barras']:
                    tabla = 'cc'
                if tabla:
                    assert tabla not in R['filas'], (f, tabla, 'aparece dos veces')
                    R['filas'][tabla] = 0
            ant = i
            if not tabla:
                continue
            R['filas'][tabla] += 1
            if tabla == 'nodos':
                R['nodos'][c[1]] = tuple(float(x) for x in c[2:5])
            elif tabla == 'barras':
                R['barras'][c[1]] = (c[2], c[3], c[6])
            elif tabla == 'sets':
                R['sets'][c[1]], R['material'][c[1]] = c[2], c[5]
            elif tabla == 'lc':
                R['lc'][i] = (c[1], tuple((c[k], float(c[k + 1])) for k in range(5, n - 1, 2) if c[k]))
            elif tabla in ('reac', 'desp'):
                if c[2] in R['nodos']:   # las filas de totales y centro de cargas no son nudos
                    R[tabla].append((int(c[1]), c[2], *(None if x in ('', 'NC') else float(x) for x in c[3:9])))
            elif tabla in ('esf', 'ext'):
                lc, m = int(c[1]) if c[1] else lc, c[2] or m   # V19 deja en blanco la LC y la barra repetidas
                if barras_esf is None or m in barras_esf:
                    R[tabla].append((lc, m, c[3] if tabla == 'ext' else int(c[3]), *(num(x) for x in c[4:10])))
            elif tabla == 'maxmin':   # (LC, barra): pares (My, x) y (Mz, x), máximo y mínimo
                lc, m = int(c[1]) if c[1] else lc, c[2] or m
                if 'NC' not in c:
                    R['maxmin'].setdefault((lc, m), []).append(tuple(float(x) for x in c[12:16]))
            elif tabla == 'uclc':
                if c[2] in barras_uc or (barras_uc == 'HEB120' and c[3] == 'HEB120'):
                    R['uclc'][int(c[1]), c[2]] = (float(c[4]), float(c[5]), float(c[6]), c[14])
            elif tabla == 'cc':
                R['cc'][c[1]] = dict(perfil=c[2], uc=float(c[3]), x=float(c[4]), lc=int(c[5]), ucv=float(c[6]), xv=float(c[7]),
                                     dirv=c[8], lcv=int(c[9]), pnc=num(c[10]), pnt=num(c[11]), mny=num(c[12]), mnz=num(c[13]), cb=num(c[14]), ec=c[15])
            elif tabla == 'dis':
                R['dis'][c[1]] = dict(set=c[2], L=float(c[3]), Lbyy=c[4], Lbzz=c[5], Lcomp_top=c[6], Lcomp_bot=c[7], Ltorq=c[8], Kyy=c[9], Kzz=c[10])
    return R
