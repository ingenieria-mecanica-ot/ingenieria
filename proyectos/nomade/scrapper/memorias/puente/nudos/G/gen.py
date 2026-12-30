"""Genera la memoria del nudo NS-7 con lib/memnudo.py, más los pasos propios de este nudo: filete perimetral de la columna
80×80, interfaz única de G6 con la columna, borde de G6 con el momento fuera del plano y pared de la columna bajo G6.
Uso: python3 gen.py  (después de calc.py y de G_RF_SIN_M=1 python3 calc.py)"""
import sys
from pathlib import Path
AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parents[1] / 'lib'))
import memnudo as MN
import dibujos_n as DN
import verif as V
from doc import Doc, fm, paso, al


def p_perim(r, g, cid):
    x = r['res']
    return [paso('Filete perimetral', al(rf"L_w &= 4\cdot 80 = {fm(x['L'],0)}\mm,\quad q_{{\max}} = \boxed{{{fm(x['q'],0)}\,\mathrm{{N/mm}}}}"),
                 'Método elástico (Shigley, cap.~9)', 'Axil, cortes, torsión y momentos de la columna en la cara inferior del ala (60~mm bajo el PT).', DN.perimetral(x['q'], 80))] + \
        [paso(t, al(*e), ref, exp) for t, e, ref, exp in V.pasos_filete(x, '', [], '', r['caso'])[1:]]


def p_unico(r, g, cid):
    x = r['res']; F, M = x['F'], x['M']
    return [paso('Acción del refuerzo en el centro del filete', al(
                rf"F_x &= {fm(F[0],2)},\ F_y = {fm(F[1],2)},\ F_z = {fm(F[2],2)}\kN",
                rf"M_x &= {fm(M[0],3)},\ M_y = {fm(M[1],3)},\ M_z = {fm(M[2],3)}\kNm"),
                 'Modelo estructural; Interpretación I-NG1', 'Ejes de G6: $x$ normal a la cara de la columna, $y$ a lo largo de la columna, $z$ normal a la chapa. Axil, cortes, torsión y momentos del extremo del tubo, trasladados al centro del filete.'),
            paso('Fuerza por unidad de largo', al(rf"L_w &= 2\,l_c = 2\cdot{fm(x['l'],0)} = {fm(x['L'],0)}\mm",
                                                 rf"q &= \max(q_{{pico}};\ 1{{,}}25\,q_{{medio}}) = \max({fm(x['qpk'],0)};\ 1{{,}}25\cdot{fm(x['qav'],0)}) = \boxed{{{fm(x['q'],0)}\,\mathrm{{N/mm}}}}"),
                 'Método elástico; AISC Design Guide 29 §5.1 (factor de ductilidad)', 'Filete doble, uno por cara de la chapa. El dibujo muestra la componente normal a la cara.', DN.reparto_filete(x, False))] + \
        [paso(t, al(*e), ref, exp) for t, e, ref, exp in V.pasos_filete(x, '', [], '', r['caso'])[1:]]


def p_borde_unico(r, g, cid):
    x = r['res']
    return MN.p_borde(r, g, cid) + [paso('Momento fuera del plano', al(
        rf"\phi M_{{op}} &= 0{{,}}90\,F_y\,\frac{{l\,t^2}}{{4}} = {fm(x['Mco'],3)}\kNm,\quad M_{{op}} = {fm(x['Mo'],3)}\kNm",
        rf"U &= {fm(x['dcr_ip'],3)} + \frac{{{fm(x['Mo'],3)}}}{{{fm(x['Mco'],3)}}} = \boxed{{{fm(x['dcr'],3)}}}"),
        r'AISC 360-22 F11-1 ($Z = l\,t^2/4$); suma lineal', 'Chapa con una sola interfaz: el momento fuera de su plano se suma a la interacción en el plano.')]


def p_nervio(r, g, cid):
    x = r['res']
    return [paso('Fuerza y rigidez que pide el apoyo', al(
                rf"P_{{br}} &= 0{{,}}01\,P_r = 0{{,}}01\cdot{fm(x['N'],1)} = \boxed{{{fm(x['Pbr'],2)}\kN}}",
                rf"\beta_{{br}} &= \frac{{1}}{{\phi}}\,\frac{{8P_r}}{{L_{{br}}}} = \frac{{8\cdot{fm(x['N'],1)}}}{{0{{,}}75\cdot{fm(x['Lbr'],1)}}} = \boxed{{{fm(x['breq'],1)}\,\mathrm{{kN/mm}}}}"),
                 'AISC 360-22 ap.~6.2.2, ec.~A-6-3 y A-6-4a', '$P_r$: compresión del refuerzo; $L_{br}$: mitad del tramo libre de la chapa.', DN.nervio(x)),
            paso('Resistencia de los nervios', al(
                rf"I &= \frac{{t_n\,(h_s^3-h_c^3+t^3)}}{{12}} = \frac{{{fm(x['tn'],2)}\,({fm(x['hs'],2)}^3-{fm(x['hc'],2)}^3+{fm(x['t'],2)}^3)}}{{12}} = {fm(x['I'],0)}\,\mathrm{{mm^4}}",
                rf"M &= P_{{br}}\,l_n = {fm(x['M'],3)}\kNm,\quad \phi M_n = 0{{,}}90\,F_y S = {fm(x['phiM'],3)}\kNm,\quad U = \boxed{{{fm(x['us']['res'],3)}}}"),
                 'AISC 360-22 F11 (sin pasar de la fluencia elástica)', 'Los dos nervios y la chapa trabajan como una ménsula de 100~mm soldada a la columna, con flexión fuera del plano de la chapa. $h_s = 2b_n+t$: alto total; $h_c = t+20$~mm: tramo del chaflán, que no se cuenta.'),
            paso('Rigidez de los nervios', al(
                rf"\beta &= \frac{{3EI}}{{l_n^3}} = {fm(x['bet'],1)}\,\mathrm{{kN/mm}},\quad U = \frac{{\beta_{{br}}}}{{\beta}} = \boxed{{{fm(x['us']['rig'],3)}}}"),
                 'Ménsula con carga en la punta', 'No se cuenta la flexibilidad de la pared de la columna.'),
            paso('Filete contra la columna', al(
                rf"q &= {fm(x['q'],0)}\,\mathrm{{N/mm}},\quad \phi r_n = 0{{,}}75\cdot0{{,}}60F_{{EXX}}\cdot0{{,}}707\cdot6 = {fm(x['phiq'],0)}\,\mathrm{{N/mm}},\quad U = \boxed{{{fm(x['us']['fil'],3)}}}"),
                 'Método elástico; AISC 360-22 J2-4', 'Filete de 6~mm arriba y abajo de cada nervio, en los 15~mm que deja el chaflán.')]


_p_cara = MN.p_cara


def p_cara(r, g, cid):
    pas = _p_cara(r, g, cid)
    if cid == 'col_G6':
        x = r['res']
        pas[0] = paso('Fuerza normal equivalente', al(rf"R &= 2\,q_{{\perp,\max}}\,l_c = 2\cdot{fm(x['qs'],1)}\cdot{fm(x['N'],0)}/1000 = \boxed{{{fm(x['R']/1e3,2)}\kN}}"),
                      'Interpretación I-NG2', 'Pico de la componente normal a la cara del filete G6--columna (método elástico), aplicado en todo el largo: del lado seguro con el momento de la chapa.', DN.cara(x))
    return pas


MN.MODOS.update({'filete_perim': (p_perim, 'N/mm'), 'filete_unico': (p_unico, 'N/mm'), 'borde_unico': (p_borde_unico, '—'), 'nervio': (p_nervio, '—')})
MN.p_cara = p_cara
MN.PHI['borde_unico'] = 0.90


class Doc15(Doc):
    def __init__(self, *a, **k):
        k.setdefault('fecha', '22 de diciembre de 2026')
        super().__init__(*a, **k)
        self.pre += '\\usepackage{shigley-tikz}\n'          # estilos tipo plano de los esquemas (copiado por compilar)

    def compilar(self, carpeta, nombre):
        self.tx = [t.replace('0 & 22 dic 2026 & Emisión.', '0 & 22 dic 2026 & Emisión.') for t in self.tx]
        return super().compilar(carpeta, nombre)


MN.Doc = Doc15

if __name__ == '__main__':
    rc, err = MN.generar(AQUI)
    print(rc, err[-1500:] if err else '')
