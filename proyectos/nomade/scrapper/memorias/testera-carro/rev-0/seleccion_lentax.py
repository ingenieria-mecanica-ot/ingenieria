"""Selección del motorreductor del carro (1 por rueda motriz, 2 en total) con el método de cada catálogo Lentax.
PRELIMINAR, sin revisión independiente. Uso: python3 seleccion_lentax.py
Catálogos (Fabricante): C 222, F 622, KL 723, U 122, BLOC2 423. Páginas en cada fila.
Método (KL y F pág. 6 y 10; C pág. 5 y 8): Ne = Nabs/rend; fs por máquina o por gráfico; Nmotor·fz >= Ne·fs;
sobrecarga instantánea <= 2,5·Nnominal; carga radial. U (pág. 7): Fz >= Fs. BLOC2 (pág. 4): solo potencia de entrada y rendimiento.
"""
import math
M, N = 251.0, 31.8            # N·m y rpm por rueda motriz (memoria potencia-traslacion-carro, rev-0)
M_FRENO = 420.0               # N·m que retiene el freno con el carro quieto (misma memoria)
M_PAT = 1490.0                # N·m con la rueda patinando (numeros.py, T_PAT redondeado)
R_RUEDA = 4920                # daN, 49.2 kN por rueda (RISA V22, sin nu)
FS = 1.8                      # grúas, mecanismo de traslación, 16 y 24 h (KL y F pág. 13; C pág. 11); D-TR22
HP = 0.7355                   # kW por CV
W = lambda n: n * 2 * math.pi / 60
P = M * W(N) / 1e3            # kW en la rueda

# línea, modelo, pág., HP, rpm, i, fz, M2, rendimiento, radial daN, kg con motor (sin freno), Ø hueco, sobrecarga del catálogo
F3 = 0.985 ** 3               # 98,5 % por etapa, 3 etapas (KL y F pág. 6)
FILAS = [
 ('KL', 'KL2',    20, 2.0, 33.0, 42.72, 4.00, 414, F3,  1880, 102, 50, 2.5),
 ('F',  'F1T3',   30, 2.0, 32.8, 42.67, 2.30, 417, F3,  1120,  53, 40, 2.5),
 ('F',  'F2T3',   30, 2.0, 32.0, 44.23, 3.80, 432, F3,  1580,  72, 50, 2.5),
 ('F',  'F0T3',   31, 2.0, 33.0, 42.21, 1.55, 412, F3,   820,  42, 35, 2.5),
 ('C',  'C2T3',   30, 2.0, 34.0, 41.71, 2.45, 405, F3,  1250,  61, None, 2.5),
 ('C',  'C1T3',   30, 2.0, 35.0, 40.09, 1.65, 389, F3,   990,  48, None, 2.5),
 ('C',  'C5T3',   42, 10., 33.0, 44.65, 3.70, 2092, F3, 5840, 385, None, 2.5),
 ('U',  '25',     26, 2.0, 35.0, 40.00, 2.50, 321, 0.79, 1500 * .981, 71, '40-62', None),
 ('U',  '24',     26, 2.0, 36.0, 39.00, 1.60, 297, 0.75, 975 * .981, 54, '40-55', None),
]
# BLOC2 (pág. 4, 1400 rpm): potencia de entrada admisible kW, rendimiento, rpm; motores que admite cada relación (pág. 7)
B2 = [('B2-90', 40, 1.80, .70, 35.0, 11.8, 35, '90'), ('B2-110', 50, 2.60, .67, 28.0, 35.5, 42, '90'),
      ('B2-110', 40, 3.30, .70, 35.0, 35.5, 42, '100'), ('B2-150', 40, 8.35, .70, 35.0, 84, 50, 'no lista motor')]

if __name__ == '__main__':
    print(f'Rueda: {P*1e3:.0f} W, {M:.0f} N.m, {N} rpm; fs {FS}')
    for l, m, pag, hp, n, i, fz, m2, r, rad, kg, d, sc in FILAS:
        ne = P / r; nm = hp * HP; cap = m2 * fz
        ok = nm * fz >= ne * FS and nm >= ne and fz >= FS and M_FRENO < cap
        s = f'{l:3}{m:5} p{pag} {hp:g} HP {n} rpm i{i}: Ne {ne:.2f} Neq {ne*FS:.2f} <= Nm.fz {nm*fz:.2f} kW ({ne*FS/(nm*fz):.2f}); fz {fz}>={FS} ({FS/fz:.2f}); par admisible {cap:.0f}'
        s += f'; Hz {50*N/n:.0f}; patina/adm {M_PAT/cap:.2f}' + (f', /2.5 {M_PAT/cap/sc:.2f}' if sc else ', sin factor de sobrecarga')
        print(s, f'; rueda directa {R_RUEDA/rad:.2f}; {kg} kg; hueco {d};', 'CUMPLE' if ok else 'NO CUMPLE')
    # 1 kg = 0.981 daN en U
    for m, i, pa, r, n, kg, d, mot in B2:
        ne = P / r; cap = pa * r * 1e3 / W(n)
        print(f'B2 {m} i{i} motor {mot}: Ne {ne:.2f}.fs {ne*FS:.2f} <= {pa} kW ({ne*FS/pa:.2f}); par admisible {cap:.0f} ({M*FS/cap:.2f}); Hz {50*N/n:.0f}; patina/adm {M_PAT/cap:.2f}; {kg} kg sin motor; hueco {d}')
    for d in (40, 42, 50):    # punta del eje propio con la rueda patinando, torsión pura
        print(f'eje {d}: tau {16*M_PAT*1e3/math.pi/d**3:.0f} MPa')
    # controles
    assert abs(P - 0.836) < .002 and abs(2 * HP * F3 * 1e3 / W(33.0) / 414 - 1) < .03
