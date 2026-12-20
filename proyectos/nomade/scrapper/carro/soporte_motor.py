"""Ménsula del motorreductor (TT-15 horizontal, en voladizo desde TT-23): estimación de flexión.

Datos: Lentax F2T3 i 44,23 con 1,5 kW (2 HP): M2 = 432 N·m, peso 72 kg (catálogo Lentax F,
renglón «32,0 44,23 F2T3 2,00 3,80 432 … 72», leído 20/12). Patas: 4 × M12 en 155 × 160 (STEP, S-CR06).
SUPUESTO S-CR11: par máximo con variador = 2 × M2 nominal; brazo de la carga a la raíz de la ménsula 250 mm;
la cupla del par se toma como fuerza vertical en un par de patas separado 155 mm.
Estimación de dimensionamiento, no verificación por norma (la memoria la cierra).
Resultado: TT-15 queda en ⅝″ (HOY). La opción ⅜″ + nervio no entra: arriba del asiento el Lentax ocupa
x 1115–1405 desde z 877 y el asiento va de x 1130 a 1370 (STEP V3).
"""
M2, K_ARR, SEP, PESO, BRAZO = 432.0, 2.0, 0.155, 72 * 9.81 / 1000, 250.0
F = K_ARR * M2 / SEP / 1000 + PESO / 2           # kN en el par de patas más cargado
M = F * BRAZO * 1e3                                # N·mm


def W_T(bf, tf, hw, tw):
    a1, y1, a2, y2 = bf * tf, tf / 2, hw * tw, tf + hw / 2
    yc = (a1 * y1 + a2 * y2) / (a1 + a2)
    i = bf * tf ** 3 / 12 + a1 * (yc - y1) ** 2 + tw * hw ** 3 / 12 + a2 * (yc - y2) ** 2
    return i / max(yc, tf + hw - yc)


CASOS = {'HOY ⅝″ sola': 240 * 15.88 ** 2 / 6, 'PROPUESTA ⅜″ + nervio ¼″ × 100': W_T(240, 9.52, 100, 6.35), '⅜″ sola (no)': 240 * 9.52 ** 2 / 6}
if __name__ == '__main__':
    print(f'F = {F:.2f} kN ; M = {M / 1e6:.2f} kN·m')
    for k, w in CASOS.items():
        print(f'{k}: W = {w:.0f} mm³ ; σ = {M / w:.0f} MPa ; σ/235 = {M / w / 235:.2f}')
    assert M / CASOS['PROPUESTA ⅜″ + nervio ¼″ × 100'] < 235
