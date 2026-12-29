"""RISA V25: V23 con dos correcciones para que el modelo coincida con el CAD.

1. Ruedas de la testera del puente en la posición del STEP «Testera + Vias + Durmiente» (24 dic 2026): centros en
   z = 1523 y z = −1071 (2594 entre ruedas), en lugar de z = 1900 y z = −1100 (3000). D-TR67.
2. Cruz del pórtico central en 50×50×4,75, como la V24 aprobada el 25 dic (V23 la traía en 80×80).

Uso: python3 v25_ruedas_step.py <carpeta con V23_Tensores y V23_Piston> <carpeta de salida>
CENTRADO Pistón de V23 se volvió a guardar después de correr, con los ejes rotados: se rehace desde V22 con puente/v23_refuerzo.py (z = 1282).
Escribe copias en V25_Tensores y V25_Piston; los originales no se tocan.
"""
import glob, os, re, sys

RUEDAS = {n: (1900., 1523.) for n in ('N1', 'N2', 'N3', 'N4')} | {n: (-1100., -1071.) for n in ('N392', 'N393', 'N394', 'N395')}
CRUZ = ['M232', 'M233', 'M234', 'M235', 'M633', 'M634', 'M635', 'M636']
MODELO = 'M337'                                      # diagonal ya definida como «1_Cruces C50»
BARRA = r'(?m)^("%-32s" "[^"]*" )("[^"]*")( \d+ \d+ \d+ \S+ )(\d+)( )'


def convertir(t):
    for n, (z0, z1) in RUEDAS.items():
        pat = re.compile(r'(?m)^("%-32s"\s+\S+\s+\S+\s+)(\S+)' % n)
        m = [k for k in pat.finditer(t) if re.fullmatch(r'-?\d\.\d{12}e[+-]\d\d', k.group(2))]
        assert len(m) == 1 and abs(float(m[0].group(2)) - z0) < 0.01, (n, m)
        t = t[:m[0].start(2)] + '%.12e' % z1 + t[m[0].end(2):]
    ref = re.findall(BARRA % MODELO, t)
    assert len(ref) == 1 and '50X50X4.75' in ref[0][1], ref
    for b in CRUZ:
        assert len(re.findall(BARRA % b, t)) == 1 and '80X80X6.35' in re.findall(BARRA % b, t)[0][1], b
        t = re.sub(BARRA % b, lambda k: k.group(1) + ref[0][1] + k.group(3) + ref[0][3] + k.group(5), t)
    return t


def main(base, sal):
    for var in ('Tensores', 'Piston'):
        fs = sorted(glob.glob(os.path.join(base, 'V23_' + var, '*.r3d')))
        assert len(fs) == 7, len(fs)
        os.makedirs(os.path.join(sal, 'V25_' + var), exist_ok=True)
        for f in fs:
            a = open(f, encoding='latin-1', newline='').read()
            b = convertir(a)
            la, lb = a.split('\r\n'), b.split('\r\n')
            assert len(la) == len(lb) and sum(p != q for p, q in zip(la, lb)) == 16   # 8 nudos + 8 barras
            open(os.path.join(sal, 'V25_' + var, os.path.basename(f).replace('V23', 'V25')), 'w', encoding='latin-1', newline='').write(b)


if __name__ == '__main__':
    main(*sys.argv[1:3])
