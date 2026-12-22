"""RISA V23: V22 con el refuerzo 80×80 (M265 y M272) en la posición del CAD.

Uso: python v23_refuerzo.py <carpeta RISA> <z_testera_mm>
Lee V22_Tensores y V22_Piston y escribe copias en V23_Tensores y V23_Piston; los originales no se tocan.
Único cambio: dos nudos nuevos sobre la testera (x = ±10313, y = 250, z = z_testera) y el extremo J del refuerzo
pasa de N4/N3 (rueda, z = 1900) a esos nudos. La testera es miembro físico en RISA, así que toma el nudo intermedio
sin partirse, igual que M440 y M520 del mismo modelo.
"""
import glob
import os
import re
import sys

REF = {'M265': ('N4', 'N901', 10313.), 'M272': ('N3', 'N902', -10313.)}


def convertir(t, z):
    m = re.search(r'\[NODES\] <(\d+)>\r\n(.*?)\r\n(?=\[END_NODES\])', t, re.S)
    L, n = m.group(2).split('\r\n'), int(m.group(1))
    assert len(L) == n
    num = {l[1:33].strip(): i for i, l in enumerate(L, 1)}
    nuevos = []
    for barra, (viejo, nuevo, x) in REF.items():
        assert nuevo not in num
        c = L[num[viejo] - 1]
        campos = c[34:].split(' ')
        val = [v for v in c[34:].split()[:3]]
        assert [float(v) for v in val] == [x, 250., 1900.]
        linea = c.replace('"%-32s"' % viejo, '"%-32s"' % nuevo).replace(val[2], '%.12e' % z)
        assert linea.count('%.12e' % z) == 1
        nuevos.append(linea)
        pat = re.compile(r'(\r\n"%-32s" "[^"]*" "[^"]*" \d+ )%d( )' % (barra, num[viejo]))
        assert len(pat.findall(t)) == 1
        t = pat.sub(lambda k: k.group(1) + str(n + len(nuevos)) + k.group(2), t)
    a = '[NODES] <%d>\r\n%s' % (n, m.group(2))
    assert t.count(a) == 1
    return t.replace(a, '[NODES] <%d>\r\n%s' % (n + 2, '\r\n'.join(L + nuevos)))


def main(base, z):
    for var in ('Tensores', 'Piston'):
        sal = os.path.join(base, 'V23_' + var)
        os.makedirs(sal, exist_ok=True)
        fs = sorted(glob.glob(os.path.join(base, 'V22_' + var, '*.r3d')))
        assert len(fs) == 7
        for f in fs:
            a = open(f, encoding='latin-1', newline='').read()
            b = convertir(a, z)
            la, lb = a.split('\r\n'), b.split('\r\n')
            i = next(k for k, l in enumerate(lb) if l.startswith('"N902'))
            dif = [k for k, (p, q) in enumerate(zip(la, lb[:i - 1] + lb[i + 1:])) if p != q]
            assert len(lb) == len(la) + 2 and len(dif) == 3, dif   # contador de nudos, M265 y M272
            g = os.path.join(sal, os.path.basename(f).replace('V22', 'V23'))
            assert not os.path.exists(g), g
            open(g, 'w', encoding='latin-1', newline='').write(b)
            print(os.path.basename(g), 'ok')


if __name__ == '__main__':
    main(sys.argv[1], float(sys.argv[2]))
