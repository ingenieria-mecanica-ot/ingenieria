"""Detalle de la regulación de la punta en las dos opciones (STEP del 19 dic): números y plano D-74.
Geometría: datos-cad19/contornos_nudo.json (cad_scripts/contornos_nudo.py). Cinemática: revision_cad19.py.
Catálogos leídos el 19–20 dic: Green Pin G-6313 (tensor horquilla–horquilla, columnas b = cerrado y c = abierto
entre pasadores, e = abertura de horquilla, g = diámetro del pasador); Moro 70008 520/723 entre pernos (Fabricante,
dato del registro, catálogo no legible).
Uso: python detalle_regulacion.py [carpeta_planos]"""
import os, sys, json, math
from revision_cad19 import BAR, PIV, TIP, rot, ang, L
from tikz_plano import P

H = os.path.dirname(os.path.abspath(__file__))
C = json.load(open(os.path.join(H, 'datos-cad19', 'contornos_nudo.json')))
G6313 = {"1x12": dict(b=598, c=859, e=31, g=22, wll=4.54, kg=6.43), "1¼x12": dict(b=641, c=914, e=44, g=29, wll=6.9, kg=11.2)}
MORO = dict(b=520, c=723)
OREJA_T = 25.4                     # EN-35 y EN-37 (CAD)


def f(v, d=0):
    return f'{v:.{d}f}'.replace('.', ',')


def largos(d):
    a = ang(d)
    return {k: L(F, rot(M, a)) for k, (F, M) in BAR.items()}


def radio(l):
    cy = sum(p[0] for p in l) / len(l); cz = sum(p[1] for p in l) / len(l)
    return sum(math.hypot(p[0] - cy, p[1] - cz) for p in l) / len(l), (cy, cz)


def numeros():
    L0, Lup, Ldn = largos(0), largos(65), largos(-65)
    out = dict(L0=L0, Lup=Lup, Ldn=Ldn)
    for k, t in G6313.items():
        out[k] = {b: dict(acortar=L0[b] - t['b'], alargar=t['c'] - L0[b], pide_acortar=L0[b] - Lup[b], pide_alargar=Ldn[b] - L0[b], medio=(t['b'] + t['c']) / 2) for b in L0}
        out[k]['horquilla_ok'] = t['e'] >= OREJA_T
    out['moro'] = dict(acortar=L0['diagonal'] - MORO['b'], alargar=MORO['c'] - L0['diagonal'], medio=(MORO['b'] + MORO['c']) / 2)
    out['agujero_actual'] = 2 * radio(C['reg']['en35_inf'][1])[0]
    return out


def T(p):
    return (-p[1], p[0])


def plano():
    p = P('regulacion_opciones', 10)               # 1:10
    n = numeros()
    for ox, op in ((0.0, 'T'), (1900.0, 'P')):
        q = lambda pt: (T(pt)[0] + ox, T(pt)[1])
        sh = lambda l: [q(x) for x in l]
        # oreja del pivote (propuesta P1) y perno
        p.pieza(sh(C['en30_nueva']), 'ajena'); p.circ(q(C['perno'][:2]), C['perno'][2])
        p.rotulo('pivote (EN-P3)', q(C['perno'][:2]), -1.4, -0.8)
        orejas = ['en35_inf', 'en37'] + (['en35_sup'] if op == 'T' else [])
        for k in orejas:
            p.pieza(sh(C['reg'][k][0]), 'nueva')
            for h in C['reg'][k][1:]:
                p.pieza(sh(h), 'sg/visible')
        p.pieza(sh(C['reg']['en12'][0]), 'fantasma')
        barras = BAR.items() if op == 'T' else [('diagonal', BAR['diagonal'])]
        for k, (F, M) in barras:
            ux, uy = M[0] - F[0], M[1] - F[1]; l = math.hypot(ux, uy); ux, uy = ux / l, uy / l; nx, ny = -uy, ux
            if op == 'T':
                w = 18.0
                p.pieza(sh([(F[0] + nx * w, F[1] + ny * w), (M[0] + nx * w, M[1] + ny * w), (M[0] - nx * w, M[1] - ny * w), (F[0] - nx * w, F[1] - ny * w)]), 'nueva')
            else:
                lc = 290.0; wc, wr = 38.0, 19.0
                E = (F[0] + ux * lc, F[1] + uy * lc)
                p.pieza(sh([(F[0] + nx * wc, F[1] + ny * wc), (E[0] + nx * wc, E[1] + ny * wc), (E[0] - nx * wc, E[1] - ny * wc), (F[0] - nx * wc, F[1] - ny * wc)]), 'nueva')
                p.pieza(sh([(E[0] + nx * wr, E[1] + ny * wr), (M[0] + nx * wr, M[1] + ny * wr), (M[0] - nx * wr, M[1] - ny * wr), (E[0] - nx * wr, E[1] - ny * wr)]), 'nueva')
            for c in (F, M):
                p.circ(q(c), 11 if op == 'T' else 12.5)
            p.cota(q(F), q(M), 1.2 if k == 'diagonal' else -1.2, f(n['L0'][k], 1))
        if op == 'T':
            t = n['1x12']
            p.rotulo(f"tensor inferior G-6313 1″×12″\\\\{G6313['1x12']['b']}–{G6313['1x12']['c']} entre pasadores", q((1650, 0)), 3.0, -0.4)
            p.rotulo(f"tensor superior G-6313 1″×12″\\\\para subir 65: −{f(t['horizontal']['pide_acortar'], 1)} de {f(t['horizontal']['acortar'], 1)} libres", q((2127, 90)), 2.6, 1.8)
            p.rotulo(f"orejas EN-35 y EN-37 PL 1″: agujero\\\\Ø{f(n['agujero_actual'], 0)} → Ø23 (pasador Ø22)", q((1380, -300)), 2.0, -1.2)
            p.texto(q((600, 300)), '\\textbf{TENSORES}', 'north')
        else:
            m = n['moro']
            p.rotulo(f"cilindro Moro 70008 (63,5 × 203)\\\\{MORO['b']}–{MORO['c']} entre pernos; quedan {f(m['alargar'], 0)} para alargar", q((1600, -40)), 2.6, -0.8)
            p.rotulo('traba mecánica (D-CR3): no dibujada;\\\\ver propuesta en el artefacto', q((1800, 180)), 2.4, 1.6)
            p.texto(q((600, 300)), '\\textbf{PISTONES}', 'north')
        p.rotulo('redler (gira con EN-37 y EN-12)', q((1990, 560)), -1.8, 1.4)
    p.texto((950, 380), '\\textbf{Regulación de la punta del redler} (vista de costado desde afuera, x = +612,5; el otro lado es simétrico) · esc. 1:10 · cotas entre centros de perno', 'north')
    return p


if __name__ == '__main__':
    n = numeros()
    print('largos CAD', {k: round(v, 1) for k, v in n['L0'].items()}, '+65', {k: round(v, 1) for k, v in n['Lup'].items()}, '-65', {k: round(v, 1) for k, v in n['Ldn'].items()})
    for k in G6313:
        print(k, {b: {kk: round(vv, 1) for kk, vv in v.items()} for b, v in n[k].items() if b != 'horquilla_ok'}, 'horquilla', n[k]['horquilla_ok'])
    print('moro', {k: round(v, 1) for k, v in n['moro'].items()}, 'agujero EN-35', round(n['agujero_actual'], 1))
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(H, '..', 'artefactos', 'carro-redler', 'planos')
    print(plano().compilar(out))
