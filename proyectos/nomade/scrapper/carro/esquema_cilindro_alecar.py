"""Esquema HOY / PROPUESTA de los dos enganches del cilindro de regulación al pasar de Moro 70009 a
ALECAR CD 6020 H 63/28/250 M U 1 5 ER05 P M (catálogo ALECAR págs. 20, 22 y 23).
Corte por el eje de cada perno (x hacia afuera, 0 = plano de la estructura); esquemático, cotas de catálogo.
Uso: python3 esquema_cilindro_alecar.py [dir_salida]"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tikz_plano import P

OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'artefactos', 'carro-redler', 'planos')
T1, TT = 25.4, 12.7                 # oreja / lengua / EN-37 / interior PL 1″; traba PL ½″
# HOY: Moro 70009, horquillas de 28 en los dos extremos, perno Ø25 (S-CR13)
M_GAP, M_BR, M_P = 28.0, 12.0, 25.0
# PROPUESTA ALECAR 63/28: atrás montaje H (ISO MP1): perno CD 20, ranura CB 30, ancho UB 60 (pág. 22)
H_CD, H_CB, H_UB = 20.0, 30.0, 60.0
# vástago ER05 (M20×1,5 = CC del vástago 28, pág. 20): perno CN 30, ancho de la rótula EN 22, cuello EU 19, ojo C 80 (pág. 23)
R_CN, R_EN, R_EU, R_C = 30.0, 22.0, 19.0, 80.0
assert H_CB > T1 and T1 > R_EN                         # la oreja entra en la ranura; la rótula entra entre EN-37 e interior


def perno(p, ox, d, L, t):
    p.rect(ox - L / 2, -d / 2, L, d, 'nueva')
    p.eje((ox - L / 2 - 8, 0), (ox + L / 2 + 8, 0))
    p.rotulo(t, (ox + L / 2, d / 2), 0.9, 0.5)


def torre(p, ox, prop):
    p.rect(ox - T1 / 2, -110, T1, 110 + 30, 'corte')                       # EN-35 (viene de la torre, abajo)
    p.rotulo('oreja EN-35 PL 1″', (ox - T1 / 2, -90), -1.6, -0.3)
    if not prop:
        for s in (-1, 1):
            p.rect(ox + s * M_GAP / 2 + (0 if s > 0 else -M_BR), -30, M_BR, 100, 'ajena')
            p.rect(ox + s * (M_GAP / 2 + M_BR) + (0 if s > 0 else -TT), -25, TT, 145, 'corte')
        p.rect(ox - 30, 70, 60, 50, 'ajena')
        p.rotulo('horquilla Moro 70009 (ranura 28)', (ox, 120), 1.4, 0.4)
        perno(p, ox, M_P, 2 * (M_GAP / 2 + M_BR + TT) + 16, 'perno Ø25')
        x_tr = M_GAP / 2 + M_BR
    else:
        a = (H_UB - H_CB) / 2
        for s in (-1, 1):
            p.rect(ox + s * H_CB / 2 + (0 if s > 0 else -a), -28, a, 98, 'ajena')
            p.rect(ox + s * H_UB / 2 + (0 if s > 0 else -TT), -25, TT, 145, 'corte')
        p.rect(ox - 45, 70, 90, 50, 'ajena')
        p.rotulo('montaje H (ISO MP1): ranura 30, ancho 60', (ox, 120), 1.4, 0.4)
        p.rotulo('arandelas 2,3 a cada lado', (ox + T1 / 2, -20), 1.5, -1.0)
        perno(p, ox, H_CD, H_UB + 2 * TT + 16, 'perno Ø20 f8 (era Ø25)')
        x_tr = H_UB / 2
    p.rotulo('traba PL ½″', (ox - x_tr - TT, 100), -1.4, 0.3)
    p.cotah((ox - T1 / 2, -110), (ox + T1 / 2, -110), -122, '25,4', 'below')
    p.texto((ox, -160), ('\\textbf{PROPUESTA}' if prop else '\\textbf{HOY}') + ' · extremo torre', 'north')


def redler(p, ox, prop):
    p.rect(ox - T1 / 2 - T1, 80, T1, 70, 'corte')                          # chapa interior
    p.rect(ox + T1 / 2, 80, T1, 70, 'corte')                               # EN-37
    p.rotulo('chapa interior', (ox - T1 / 2 - T1, 130), -1.4, 0.3)
    p.rotulo('EN-37', (ox + 1.5 * T1, 130), 1.2, 0.3)
    if not prop:
        p.rect(ox - T1 / 2, -30, T1, 180, 'corte')                         # lengua con el ojo
        p.rotulo('lengua PL 1″ con ojo Ø26', (ox - T1 / 2, 40), -1.8, 0.0)
        for s in (-1, 1):
            p.rect(ox + s * M_GAP / 2 + (0 if s > 0 else -M_BR), -100, M_BR, 125, 'ajena')
            p.rect(ox + s * (M_GAP / 2 + M_BR) + (0 if s > 0 else -TT), -130, TT, 150, 'corte')
        p.rect(ox - 30, -140, 60, 40, 'ajena')
        p.rotulo('horquilla del vástago Moro', (ox, -140), 1.6, -0.4)
        perno(p, ox, M_P, 2 * (M_GAP / 2 + M_BR + TT) + 16, 'perno Ø25')
        x_tr = M_GAP / 2 + M_BR
    else:
        p.rect(ox - T1 / 2, 60, T1, 90, 'corte')                           # lengua recortada: queda de separador
        for s in (-1, 1):                                                  # EN-37 e interior bajan hasta el ojo
            p.rect(ox + s * T1 / 2 + (0 if s > 0 else -T1), -45, T1, 125, 'corte')
            p.rect(ox + s * 1.5 * T1 + (0 if s > 0 else -TT), -130, TT, 150, 'corte')
        p.rect(ox - R_EN / 2, -R_C / 2, R_EN, R_C, 'ajena')                # rótula ER05
        p.rect(ox - R_EU / 2, -140, R_EU, 100, 'ajena')
        p.rotulo('rótula ER05: ancho 22, ojo 80', (ox - R_EU / 2, -100), -2.2, -0.6)
        p.rotulo('lengua recortada (separador)', (ox, 120), 1.2, 1.3)
        p.rotulo('EN-37 e interior bajan hasta el ojo:\\\\horquilla de 25,4 (arandelas 1,7)', (ox - 1.5 * T1, -30), -2.6, -1.4)
        perno(p, ox, R_CN, 4 * T1 + 2 * TT + 16, 'perno Ø30 (era Ø25)')
        x_tr = 1.5 * T1
    p.rotulo('traba PL ½″', (ox + x_tr + TT, -110), 1.4, -0.3)
    p.texto((ox, -175), ('\\textbf{PROPUESTA}' if prop else '\\textbf{HOY}') + ' · extremo agarre superior', 'north')


def plano():
    p = P('esquema_cilindro_alecar', 40)                 # 1:2,5
    torre(p, 0, False); torre(p, 330, True)
    redler(p, 0 + 760, False); redler(p, 1090, True)
    p.texto((545, -215), '\\textbf{Enganches del cilindro de regulación: Moro 70009 → ALECAR CD 6020 H 63/28/250 M U 1 5 ER05 P M}\\\\'
            'Corte por el eje de cada perno (esquemático; cotas del catálogo ALECAR págs. 20, 22 y 23). '
            'Gris: cilindro (Fabricante). Rayado: nuestras chapas.', 'north')
    return p


if __name__ == '__main__':
    p = plano(); print(p.nombre, p.compilar(OUT))
