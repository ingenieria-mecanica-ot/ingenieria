"""Testera del carro, propuesta final (testera z = +750, lado motores).

Fuente de la geometría HOY: STEP «10.04 - Carro Redler - Tensores.STEP» (V3, 19 dic),
medida con cad20/inv.py. Coordenadas del STEP del carro: x eje del riel, y vertical,
z transversal. Bloques DRS 200 B centrados en x = ±1250 (x 1080–1420).

Cambios (Fede, 19–20 dic): garras entre las ruedas, testera más corta, chapa superior
fina con suplemento sobre cada bloque (se usan los 4 M16 de arriba Y los pernos
laterales Ø35), nervios internos, soporte de motor más fino con nervio, motores 55 kg.
Espesores cerrados con RISA V14 en testera_cierre.py (20 dic): estimación de dimensionamiento; la memoria formal la cierra.
Uso: python testera_final.py  -> imprime tabla y pesos; escribe testera_final.json
"""
import json, os

RHO = 7.85e-6  # kg/mm3
IN = 25.4

# x de referencia (mm, desde el centro del carro)
X_BLOQUE = (1080.0, 1420.0)     # bloque DRS (CAD)
X_INT = 1428.0                  # cara interior de la chapa de extremo = cara exterior del lateral del bloque TT-16/17
X_FIN = X_INT + 3 * 25.4 / 8    # cara exterior de la chapa de extremo ⅜″ (HOY 1700)
X_INS = 950.0                   # comienzo del inserto ½″: el taco de diagonal TT-27 (x 958–1198) apoya entero
X_GARRA = (780.0, 1040.0)       # garra entre columna y rueda (HOY 1440–1700)
X_NERVIOS = (0.0, 612.5, 1070.0)  # 0 y columnas nuevos; 1070 = TT-05 de hoy; en 1428 hace de diafragma la chapa de extremo

# (código, descripción, cantidad, espesor, ancho, largo, estado)
PIEZAS = [
    ('TT-18', 'Ala superior ¼″, tramo central', 1, IN/4, 180, 2 * X_INS, 'verifica V14 (uso 0,87)'),
    ('TT-18I', 'Inserto ½″ de punta (bloque y taco de diagonal), soldado a tope con TT-18', 2, IN/2, 180, X_INT - X_INS, 'verifica V14 (uso 0,93)'),
    ('TT-24', 'Alma interior', 1, 4.8, 220, 2 * X_INT, 'HOY'),
    ('TT-25', 'Alma exterior', 1, 4.8, 220, 2 * X_INT, 'HOY'),
    ('TT-03', 'Ala inferior entre bloques', 1, 4.8, 180, 2 * 1070, 'HOY'),
    ('TT-05', 'Diafragma, lado interior del bloque', 2, 4.8, 162, 220, 'HOY'),
    ('TT-29', 'Nervio interno (x = 0 y ±612,5)', 3, 4.8, 162, 220, 'nuevo'),
    ('TT-10', 'Chapa de extremo (hace de diafragma)', 2, 3 * IN/8, 180, 237.5, 'verifica V14 (uso 0,39)'),
    ('TT-16', 'Lateral del bloque, lado exterior', 2, 5 * IN/8, 208, 355.2, 'HOY'),
    ('TT-17', 'Lateral del bloque, lado interior', 2, IN/2, 208, 355.2, 'HOY'),
    ('TT-26', 'Taco de columna (M16 roscado), compensa el escalón de 6,35', 2, 28.6, 150, 200, 'verifica V14 (M16 0,08; rosca)'),
    ('TT-27', 'Taco de diagonal (M16 roscado) + 2 Ø28 de acceso a los M16 del bloque', 2, 22.2, 150, 240, 'verifica V14 (M16 0,47; rosca)'),
    ('TT-11', 'Garra, placa', 2, 5 * IN/8, 260, 317, 'verifica V14 (uso 0,05)'),
    ('TT-12', 'Garra, labio', 2, 5 * IN/8, 82, 260, 'verifica V14 (uso 0,05)'),
    ('TT-13', 'Garra, suplemento', 2, 6.0, 35, 260, 'HOY'),
    ('TT-23', 'Soporte motor, base', 2, IN/2, 216.8, 240, 'verifica (uso 0,98, cota superior)'),
    ('TT-15', 'Soporte motor, asiento (sin nervios: el Lentax ocupa todo el espacio de arriba)', 2, 5 * IN/8, 240, 320, 'HOY'),
]
OTROS = [  # kg cada uno, cantidad
    ('TE-01', 'Separador Ø33,8 × 162 (garra)', 8, 9.1 / 8),
    ('TE-03', 'Perno lateral Ø35 × 194 (bloque)', 4, 5.9 / 4),
    ('DRS', 'Bloque DRS 200 B (CAD)', 2, 56.9),
    ('MOT', 'Motorreductor Lentax F2T3 90 (dato Fede)', 2, 55.0),
]
HOY_KG = 604.0   # testera z = +750 completa en el CAD V3 (motores del CAD = 101 kg c/u)
HOY_CHAPAS = 604.0 - 202.1 - 113.8 - 9.1 - 5.9


def kg(t, b, L, n):
    return n * t * b * L * RHO


def main():
    filas, chapas = [], 0.0
    for c, d, n, t, b, L, e in PIEZAS:
        m = kg(t, b, L, n); chapas += m
        filas.append(dict(codigo=c, pieza=d, cant=n, t=round(t, 2), ancho=b, largo=round(L, 1), kg=round(m, 1), estado=e))
    otros = sum(n * m for _, _, n, m in OTROS)
    tot = chapas + otros
    for f in filas:
        print(f"{f['codigo']:7} {f['pieza'][:42]:42} {f['cant']} × {f['t']:5} × {f['ancho']:5} × {f['largo']:6}  {f['kg']:6} kg  {f['estado']}")
    print(f'chapas {chapas:.0f} kg (HOY {HOY_CHAPAS:.0f})  total con bloques y motores {tot:.0f} kg (HOY {HOY_KG:.0f}, con motores CAD 101 kg)')
    json.dump(dict(x_fin=X_FIN, x_ins=X_INS, x_garra=X_GARRA, x_nervios=X_NERVIOS, piezas=filas,
                   chapas_kg=round(chapas, 1), total_kg=round(tot, 1)),
              open(os.path.join(os.path.dirname(__file__), 'testera_final.json'), 'w'), ensure_ascii=False, indent=1)
    return chapas, tot


if __name__ == '__main__':
    ch, tot = main()
    assert abs(kg(10, 100, 1000, 1) - 7.85) < 1e-9   # 10×100×1000 mm de acero = 7,85 kg
    assert X_GARRA[1] < X_BLOQUE[0] and X_BLOQUE[1] < X_INT < X_FIN
