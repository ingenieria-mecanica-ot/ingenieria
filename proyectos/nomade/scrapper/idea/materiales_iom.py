"""Cambia en un IOM exportado de IDEA los materiales y el espesor de los tubos (la API no permite crear materiales propios).

F-24 y F-36: IRAM-IAS U 500-42. Tubos TE-20: IRAM-IAS U 500-2592, con el espesor de diseno 0,93·t (AISC 360-22 B4.2). D-119.
Uso: python materiales_iom.py <entrada.xml> <salida.xml> [placas en F-36, por nombre]"""
import re, sys

ent, sal, *f36 = sys.argv[1:]
t = open(ent, encoding='utf-8').read()
base = re.search(r'<MatSteel xsi:type="MatSteelAISC">.*?</MatSteel>', t, re.S)[0]
assert t.count('<MatSteel xsi:type') == 1, 'el modelo tiene mas de un acero: revisar que pieza lleva cada uno'
F24 = re.search(r'<Id>(\d+)</Id>', base)[1]


def mat(i, nombre, fy, fu):
    s = re.sub(r'<Id>\d+</Id>', f'<Id>{i}</Id>', base, count=1); s = re.sub(r'<Name>.*?</Name>', f'<Name>{nombre}</Name>', s, count=1)
    for k, v in (('fy', fy), ('fu', fu), ('fy40', fy), ('fu40', fu)):
        s, n = re.subn(rf'<{k}>\d+</{k}>', f'<{k}>{int(v * 1e6)}</{k}>', s, count=1); assert n == 1, k
    return s


def seccion(m):
    g = m[0]
    for clave, b, tn in (('SHS80', 80, 6.35), ('SHS50', 50, 4.75), ('SHS120', 120, 6.35)):
        if clave in g: break
    else:
        assert 'SHS' not in g and 'HSS' not in g, g[:300]
        return g
    td = .93 * tn / 1000
    g = re.sub(r'<Name>SHS.*?</Name>', f'<Name>{b}x{b}x{tn} (t dis. {td * 1000:.2f})</Name>', g, count=1)
    for k, v in (('t', td), ('r1', td), ('r2', 2 * td)): g = re.sub(rf'(<Name>{k}</Name>\s*<Value>)[^<]*', lambda q: q[1] + f'{v:.6g}', g)
    return re.sub(r'(<Material>.*?<Id>)\d+', lambda q: q[1] + '91', g, flags=re.S, count=1)


def placa(m):
    return re.sub(rf'(<Material>.*?<Id>){F24}(</Id>)', r'\g<1>92\2', m[0], count=1, flags=re.S) if re.search('<Name>(.*?)<', m[0])[1] in f36 else m[0]


t = t.replace(base, mat(F24, 'F-24 (IRAM U500-42)', 235, 360) + mat(91, 'TE-20 (IRAM U500-2592)', 220, 310) + mat(92, 'F-36 (IRAM U500-42)', 355, 490), 1)
t = re.sub(r'<CrossSection xsi:type.*?</CrossSection>', seccion, t, flags=re.S)
t = re.sub(r'<PlateData>.*?</PlateData>', placa, t, flags=re.S)
open(sal, 'w', encoding='utf-8').write(t)
