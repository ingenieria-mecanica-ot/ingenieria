"""Genera la memoria del nudo NS-8 con lib/memnudo.py, con los pasos propios de este nudo:
filete perimetral a tope (larguero y columna), corte de pared a los lados de chapas de 12,7 y espesor real de chapa.
Uso: python3 gen.py   (antes: python3 calc.py)"""
import sys, subprocess
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parents[1] / 'lib'))
import memnudo as MN
import dibujos_n as DN
import verif as V
from doc import fm, al, paso

TP_ = 12.7


def p_tope(r, g, cid):
    x = r['res']
    Bt = x['B']
    return [paso('Demanda en el filete', al(rf"F &= ({fm(x['F'][0],2)};\ {fm(x['F'][1],2)};\ {fm(x['F'][2],2)})\kN,\quad M = ({fm(x['M'][0],3)};\ {fm(x['M'][1],3)};\ {fm(x['M'][2],3)})\kNm"),
                 'Modelo estructural; DG 29 §5.1', f"Extremo del tubo en el PT más las acciones de sus dos chapas, trasladados al baricentro del filete, a {fm(x['e'],1)}~mm del PT (ejes globales del modelo).")] + \
        [paso('Filete perimetral', al(rf"L_w &= 4\cdot {fm(Bt,0)} = {fm(x['L'],0)}\mm,\quad q_{{\max}} = \boxed{{{fm(x['q'],0)}\,\mathrm{{N/mm}}}}"),
              'Método elástico (Manual AISC, parte 8)', 'Grupo de filetes como líneas en el contorno del tubo; axil, cortes, torsión y momentos.', DN.perimetral(x['q'], x['B']))] + \
        [paso(t, al(*e), ref, exp) for t, e, ref, exp in V.pasos_filete(x, '', [], '', r['caso'])[1:]]


def p_punz(r, g, cid):
    x = r['res']
    return [paso('Límite de espesor de la chapa', al(rf"t_p &= {fm(TP_,1)}\mm > \frac{{F_u}}{{F_{{yp}}}}\,t = \frac{{{fm(x['Fu'],0)}}}{{235}}\cdot{fm(x['t'],2)} = {fm(x['tp_max'],2)}\mm"),
                 'AISC Design Guide 24, ec.~7-1', 'La chapa no fluye antes de cortar la pared: se verifica el corte de la pared con la fuerza real (Interpretación I-H2).'),
            paso('Corte de la pared a los dos lados de la chapa', al(
                rf"q_n &= 2\,q_{{\perp,\max}} = \boxed{{{fm(x['q'],0)}\,\mathrm{{N/mm}}}}",
                rf"\phi R_n &= 0{{,}}75\cdot0{{,}}6\,F_u\cdot 2t = 0{{,}}75\cdot0{{,}}6\cdot{fm(x['Fu'],0)}\cdot2\cdot{fm(x['t'],2)} = \boxed{{{fm(x['phiRn'],0)}\,\mathrm{{N/mm}}}}",
                rf"U &= {fm(x['q'],0)}/{fm(x['phiRn'],0)} = \boxed{{{fm(x['dcr'],3)}}}"),
                 'AISC 360-22 J4-4; DG 24 ec.~7-1', f"$q_{{\\perp,\\max}}$: pico de la fuerza normal a la cara del {x['tubo']} por unidad de largo de cada filete de interfaz (método elástico); $t$ de diseño.", DN.punz(x, 120 if x['tubo'] == 'larguero' else 80))]


_cara0 = MN.p_cara


def p_cara(r, g, cid):
    pas = _cara0(r, g, cid)[:3]                       # el paso de punzonado se trata aparte (p_punz)
    x = r['res']
    if 'Mn' in x:
        pas.append(paso('Momento de interfaz sobre la pared', al(
            rf"\phi M_n &= F_y t^2 N\left[\frac{{1}}{{2\eta}}+\frac{{2}}{{\sqrt{{1-\beta}}}}+\frac{{\eta}}{{1-\beta}}\right]Q_f = \boxed{{{fm(x['Mn'],2)}\kNm}},\quad M = {fm(abs(x['Mk']),2)}\kNm",
            rf"U &= \frac{{R}}{{\phi R_n}} + \frac{{M}}{{\phi M_n}} = {fm(x['dcr_R'],3)} + \frac{{{fm(abs(x['Mk']),2)}}}{{{fm(x['Mn'],2)}}} = \boxed{{{fm(x['dcr'],3)}}}"),
            'AISC Design Guide 24, t.~9-2 (plastificación de la cara, $\\phi=1{,}00$), aplicada a la chapa', '$\\beta = t_p/B$, $\\eta = N/B$. Suma lineal, sin contar la rigidez de la placa BLT-G a la que también se suelda la chapa: lado seguro.'))
    return [p.replace('t_p = 6{,}35', 't_p = 12{,}7') for p in pas]


_dc0 = MN.dem_cap


def dem_cap(cid, x):
    if cid.endswith('.punz'):
        return f"{fm(x['q'],0)} N/mm", f"{fm(x['phiRn'],0)} N/mm"
    return _dc0(cid, x)


MN.MODOS.update(filete_tope=(p_tope, 'N/mm'), punz=(p_punz, 'N/mm'))
MN.p_cara = p_cara
MN.dem_cap = dem_cap
MN.PHI['punz'] = 0.75

if __name__ == '__main__':
    rc, err = MN.generar(AQUI)
    print(rc, err[-1500:] if err else '')
