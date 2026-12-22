"""Memoria de cálculo (formato C) de un tipo de nudo soldado del puente, a partir de datos.json de nudos/<tipo>/calc.py.

Uso: python3 memnudo.py <carpeta del tipo>   (lee meta.py de la carpeta: textos y nombres propios del tipo)
"""
import os, re
import json, math, sys, shutil, importlib.util
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from doc import Doc, fm, pc, esc, al, paso, chequeo, estado, tabla
import base as B
import verif as V

PHI = {'base': 0.75, 'corte_pared': 0.75, 'rotura': 0.75, 'bloque': 0.75, 'whitmore': 0.90, 'filete': 0.75, 'borde': 0.90, 'cara': 1.0, 'pared': 1.0}
POS40 = 'RUEDA IZQ - CENTRO DERECHO'


def comb(r):
    return f"{esc(r['pos'].title())}, LC~{r['lc']} (caso {r['caso']}, $\\nu = {fm(B.NU[r['caso']], 2)}$), nudo {r['nudo']}"


def sin_signo(k):
    return k.replace('+', '±').replace('-', '±')


def agrupar(est):
    """Junta los lados + y − de un mismo chequeo: queda el de mayor DCR."""
    out = {}
    for k, r in est.items():
        g = sin_signo(k)
        if r['dcr'] > out.get(g, (None, dict(dcr=-1)))[1]['dcr']:
            out[g] = (k, r)
    return out


# ---------------------------------------------------------------- pasos por modo de falla
def p_rotura(r, g, cid):
    x = r['res']; nu = B.NU[r['caso']]
    gg = g[cid.split('.')[0]]
    Bt, tt = B.PERFIL[gg['barra']]
    T = x['dem']
    sig = T * 1e3 / x['An'] if T else 0
    return [
        paso('Tracción en la barra', al(rf"T &= \max(-N,\,0) = {fm(T,2)}\kN \quad(\times\nu)"),
             'Modelo estructural', 'Axil del extremo de la barra en la combinación que gobierna; $N>0$ es compresión.'),
        paso('Área neta en la ranura', al(rf"A_g &= {fm(x['Ag'],0)}\mm^2 \quad(t = 0{{,}}93\cdot{fm(tt,2)} = {fm(B.K_T*tt,2)}\mm)",
                                          rf"A_n &= A_g - 2\,t\,s_r = {fm(x['Ag'],0)} - 2\cdot{fm(B.K_T*tt,2)}\cdot{fm(gg['ranura'],2)} = \boxed{{{fm(x['An'],0)}\mm^2}}"),
             'AISC 360-22 B4.2, B4.3b', 'La ranura $s_r$ es el espesor de la chapa más 2~mm de juego (CAD).'),
        paso('Retraso de cortante', al(rf"\bar x &= {fm(x['xb'],1)}\mm,\quad U = 1 - \frac{{\bar x}}{{L_{{ov}}}} = 1 - \frac{{{fm(x['xb'],1)}}}{{{fm(gg['Lov'],1)}}} = \boxed{{{fm(x['U'],3)}}}"),
             'AISC 360-22 t.D3.1, caso 5', '$L_{ov}$: solape del tubo sobre la chapa, medido en el CAD.'),
        paso('Resistencia a la rotura', al(rf"\phi R_n &= 0{{,}}75\,F_u\,U\,A_n = 0{{,}}75\cdot{fm(B.FU_TUBO,0)}\cdot{fm(x['Ae'],0)}/1000 = \boxed{{{fm(x['cap'],1)}\kN}}",
                                           rf"U_{{AISC}} &= {fm(T,1)}/{fm(x['cap'],1)} = \boxed{{{fm(x['dcr'],3)}}}\quad(\text{{sin }}\phi:\ {fm(x['dcr']*0.75,3)})"),
             'AISC 360-22 D2-2, D3-1', 'Tubo IRAM-IAS U 500-2592 TE-20 (Decisión interna D-119).'),
        paso('Control ISO', al(rf"\sigma &= T/A_n = {fm(sig,1)}\MPa,\quad U_{{ISO}} = \sigma/F_y = \boxed{{{fm(sig/B.FY_TUBO,3)}}},\quad n = \nu/U_{{ISO}} = {fm(nu/(sig/B.FY_TUBO),2) if sig else '\\infty'}"),
             'ISO 5049-1 §5.3', 'Tensión $\\times\\nu$ contra $F_y$ sin dividir (Decisión interna D-65).')]


def p_filete_tubo(r, g, cid):
    x = r['res']; gg = g[cid.split('.')[0]]
    return [paso('Grupo de filetes del tubo', al(rf"L_w &= 4\,L_{{ov}} = 4\cdot{fm(gg['Lov'],1)} = {fm(x['L'],1)}\mm",
                                                 rf"q_{{\max}} &= \left|\frac{{\mathbf F}}{{L_w}} + \boldsymbol\omega\times\mathbf r\right|_{{\max}} = \boxed{{{fm(x['q'],0)}\,\mathrm{{N/mm}}}}"),
                 'Método elástico (Shigley, cap.~9)', 'Cuatro filetes longitudinales (dos por cara de la chapa) con el axil, los cortes, la torsión y los momentos del extremo.')] + \
        [paso(t, al(*e), ref, exp) for t, e, ref, exp in V.pasos_filete(x, '', [], '', r['caso'])[1:]]


def p_whitmore(r, g, cid):
    x = r['res']; gg = g[cid.split('.')[0]]; nu = B.NU[r['caso']]
    t = gg['t']
    pas = [paso('Ancho de Whitmore', al(rf"b_0 &= B + 2\,L_{{ov}}\tan 30^\circ = {fm(B.PERFIL[gg['barra']][0],0)} + 2\cdot{fm(gg['Lov'],1)}\cdot0{{,}}577 = {fm(gg['b0'],1)}\mm",
                                         rf"b_W &= \boxed{{{fm(x['bW'],1)}\mm}}\quad(\text{{recorte simétrico en el borde libre más cercano}})"),
                'AISC Design Guide 29 §5.1', 'Sección en el extremo del tubo, perpendicular al eje de la barra y centrada en él: el lado más ancho se recorta igual que el más angosto, y el axil no produce momento en la chapa.')]
    if x.get('pandeo'):
        p = x['pandeo']; K = p['esb'] * t / 12 ** 0.5 / gg['Lfree']
        pas.append(paso('Pandeo de la chapa', al(rf"\frac{{K L}}{{r}} &= \frac{{{fm(K,1)}\cdot{fm(gg['Lfree'],1)}}}{{{fm(t,2)}/\sqrt{{12}}}} = {fm(p['esb'],1)} \;\Rightarrow\; F_n = {fm(p['Fn'],0)}\MPa",
                                                 rf"\phi P_n &= 0{{,}}90\,F_n\,b_W\,t = \boxed{{{fm(x['Pc'],1)}\kN}}"),
                        ('AISC 360-22 J4.4; DG 29 §5.1 ($K=0{,}5$, chapa soldada en dos bordes)' if K < 0.6 else 'AISC 360-22 J4.4; DG 29 t.~C-1 ($K=0{,}7$, un solo borde soldado y una sola barra)'), '$L$: del centro de la sección de Whitmore al borde soldado, sobre el eje.' if K < 0.6 else '$L$: mitad del tramo entre el extremo del tubo y la columna, sobre el eje; el nervio lo divide en dos.'))
    else:
        pas.append(paso('Fluencia de la sección', al(rf"\phi P_n &= 0{{,}}90\,F_y\,b_W\,t = 0{{,}}90\cdot{fm(B.FY_F24,0)}\cdot{fm(x['bW'],1)}\cdot{fm(t,2)}/1000 = \boxed{{{fm(x['Pc'],1)}\kN}}"),
                        'AISC 360-22 J4-1', 'La barra tracciona la chapa.'))
    pas.append(paso('Momentos y interacción', al(rf"\phi M_{{ip}} &= 0{{,}}90\,F_y\,\frac{{t\,b_W^2}}{{4}} = {fm(x['Mci'],3)}\kNm,\quad \phi M_{{op}} = 0{{,}}90\,F_y\,\frac{{b_W\,t^2}}{{4}} = {fm(x['Mco'],4)}\kNm",
                                                 rf"U &= \frac{{|N|}}{{\phi P_n}} + \frac{{|M_{{ip}}|}}{{\phi M_{{ip}}}} + \frac{{|M_{{op}}|}}{{\phi M_{{op}}}} = \frac{{{fm(abs(x['N']),2)}}}{{{fm(x['Pc'],1)}}} + \frac{{{fm(abs(x['Mip']),3)}}}{{{fm(x['Mci'],3)}}} + \frac{{{fm(abs(x['Mop']),4)}}}{{{fm(x['Mco'],4)}}} = \boxed{{{fm(x['dcr'],3)}}}"),
                    'AISC 360-22 H1.1 (suma lineal, sin el 8/9 de H1-1a)', 'Momentos en el plano y fuera del plano de la chapa, en el extremo del tubo. La suma lineal queda del lado seguro de H1-1a y H1-1b.'))
    s = abs(x['N']) * 1e3 / x['Aw'] + 6 * abs(x['Mip']) * 1e6 / (t * x['bW'] ** 2) + 6 * abs(x['Mop']) * 1e6 / (x['bW'] * t ** 2)
    pas.append(paso('Control ISO', al(rf"\sigma &= \frac{{|N|}}{{b_W t}} + \frac{{6|M_{{ip}}|}}{{t\,b_W^2}} + \frac{{6|M_{{op}}|}}{{b_W t^2}} = {fm(s,1)}\MPa,\quad U_{{ISO}} = \frac{{\sigma}}{{F_y}} = \boxed{{{fm(s/B.FY_F24,3)}}},\quad n = {fm(nu/(s/B.FY_F24),2)}"),
                    'ISO 5049-1 §5.3 y §5.4', 'Distribución elástica, más exigente que la plástica de la AISC. En compresión, el pandeo se verifica con la norma nacional (§5.4): AISC 360-22 J4.4, arriba.'))
    return pas


def p_bloque(r, g, cid):
    x = r['res']
    return [paso('Áreas', al(rf"A_{{gv}} &= 2\,L_{{ov}}\,t = {fm(x['Agv'],0)}\mm^2,\quad A_{{nt}} = B\,t = {fm(x['Ant'],0)}\mm^2"),
                 'CAD', 'Dos planos de corte a lo largo de las paredes del tubo y tracción en el ancho del tubo.'),
            paso('Bloque de corte', al(rf"R_n &= \min(0{{,}}6F_uA_{{nv}} + F_uA_{{nt}};\ 0{{,}}6F_yA_{{gv}} + F_uA_{{nt}}) = \min({fm(x['rotura'],1)};\ {fm(x['fluencia'],1)}) \kN",
                                       rf"\phi R_n &= 0{{,}}75\,R_n = \boxed{{{fm(x['cap'],1)}\kN}},\quad U = {fm(x['dem'],1)}/{fm(x['cap'],1)} = \boxed{{{fm(x['dcr'],3)}}}"),
                 'AISC 360-22 J4-5 ($U_{bs}=1$)', 'Chapa F-24 (IRAM-IAS U 500-42).')]


def p_corte_pared(r, g, cid):
    x = r['res']
    return [paso('Área de corte', al(rf"A_{{v}} &= 4\,L_{{ov}}\,t_d = 4\cdot{fm(x['Lov'],1)}\cdot{fm(x['t'],2)} = {fm(x['A'],0)}\mm^2"),
                 r'CAD; AISC 360-22 B4.2 ($t_d = 0{,}93\,t$)', 'Cuatro planos de corte en las paredes del tubo, uno por filete de la ranura.'),
            paso('Resistencia al corte', al(rf"\phi R_n &= \min(1{{,}}00\cdot 0{{,}}6F_yA_v;\ 0{{,}}75\cdot 0{{,}}6F_uA_v) = \min({fm(x['fl'],1)};\ {fm(x['ro'],1)}) = \boxed{{{fm(x['cap'],1)}\kN}}",
                                            rf"U &= |N|/\phi R_n = {fm(x['dem'],1)}/{fm(x['cap'],1)} = \boxed{{{fm(x['dcr'],3)}}}"),
                 'AISC 360-22 J4.2 (J4-3, J4-4)', f"Tubo con costura TE-20 (IRAM-IAS U 500-2592): $F_y$ {fm(x['Fy'],0)}, $F_u$ {fm(x['Fu'],0)} MPa; rige la {x['rige']}.")]


def p_interfaz(r, g, cid):
    x = r['res']; gg = g[cid.split('.')[0]]; u = x['ufm']
    viga = cid.endswith('viga')
    cara = gg['viga_n'] if viga else gg['col_n']
    F, M = x['F'], x['M']
    pas = [paso('Fuerzas de interfaz (UFM)', al(rf"\alpha &= {fm(u['alpha'],1)}\mm,\ \beta = {fm(u['beta'],1)}\mm,\ r = \sqrt{{(\alpha+e_c)^2+(\beta+e_b)^2}} = {fm(u['r'],1)}\mm",
                                                rf"V_c &= \tfrac{{\beta}}{{r}}P = {fm(u['Vc'],2)},\ H_c = \tfrac{{e_c}}{{r}}P = {fm(u['Hc'],2)},\ V_b = \tfrac{{e_b}}{{r}}P = {fm(u['Vb'],2)},\ H_b = \tfrac{{\alpha}}{{r}}P = {fm(u['Hb'],2)}\kN",
                                                rf"M_b &= V_b(\alpha - \bar\alpha) = {fm(u['Mb'],3)},\ M_c = H_c(\beta - \bar\beta) = {fm(u['Mc'],3)}\kNm"),
                'AISC Design Guide 29 §4.2 (ec.~4-1, 4-2) y §5.1', '$P$: axil de la barra; $\\bar\\alpha$, $\\bar\\beta$: centro de cada filete de interfaz desde la cara opuesta.'
                + (' El momento de cierre se reparte entre las dos interfaces: $\\beta$ se toma entre $\\bar\\beta$ y el valor de excentricidades mínimas, sobre la recta de equilibrio (Manual AISC 15.ª, parte 13, ec.~13-15 y 13-20 a 13-24).' if abs(u['Mb']) > 1e-6 and abs(u['Mc']) > 1e-6 else ''))]
    if viga:
        pas.append(paso('Esfuerzos sobre el filete', al(rf"F_x &= {fm(F[0],2)},\ F_y = {fm(F[1],2)},\ F_z = {fm(F[2],2)}\kN",
                                                        rf"M_x &= {fm(M[0],3)},\ M_y = {fm(M[1],3)},\ M_z = {fm(M[2],3)}\kNm"),
                        'Decisión interna D-91', 'Se suman a la interfaz con el ' + cara + ' el corte, la torsión y los momentos del extremo de la barra, trasladados al centro del filete.'))
    pas.append(paso('Fuerza por unidad de largo', al(rf"L_w &= 2\,l = 2\cdot{fm(x['l'],1)} = {fm(x['L'],1)}\mm",
                                                     rf"q &= \max(q_{{pico}};\ 1{{,}}25\,q_{{medio}}) = \max({fm(x['qpk'],0)};\ 1{{,}}25\cdot{fm(x['qav'],0)}) = \boxed{{{fm(x['q'],0)}\,\mathrm{{N/mm}}}}"),
                    'AISC Design Guide 29 §5.1 (factor de ductilidad)', 'Filete doble, uno por cara de la chapa; reparto elástico.'))
    pas += [paso(t, al(*e), ref, exp) for t, e, ref, exp in V.pasos_filete(x, '', [], '', r['caso'])[1:]]
    return pas


def p_base(r, g, cid):
    x = r['res']; m = cid.split('.')[-1]
    c = [rf"\phi r_{{chapa}} &= 0{{,}}75\cdot 0{{,}}60\,F_u\,\tfrac{{t}}{{2}} = {fm(x['caps']['cartela'],0)}\,\mathrm{{N/mm}}"]
    if 'pieza que recibe' in x['caps']:
        c.append(rf"\phi r_{{recibe}} &= 0{{,}}75\cdot 0{{,}}60\,F_u\,t = {fm(x['caps']['pieza que recibe'],0)}\,\mathrm{{N/mm}}")
    c.append(rf"U &= \frac{{q}}{{\phi r}} = \frac{{{fm(x['q'],0)}}}{{{fm(x['cap'],0)}}} = \boxed{{{fm(x['dcr'],3)}}}")
    return [paso('Metal base junto al filete', al(*c), 'AISC 360-22 J2.4(a), ec.~J2-2 (rotura por corte); Manual AISC 15.ª, parte 9, ec.~9-2 y 9-3',
                 'La chapa tiene un filete por cara y reparte su espesor entre los dos; la pared que recibe trabaja con un plano por filete. '
                 + ('Rige la chapa.' if x['rige'] == 'cartela' else 'Rige la pieza que recibe.')
                 + (' $q$: del filete barra--chapa.' if m == 'base_tubo' else ' $q$: pico elástico del filete de interfaz, sin el factor 1,25 (que es solo del metal de aporte).'))]


def p_borde(r, g, cid):
    x = r['res']; gg = g[cid.split('.')[0]]; t = gg['t']
    return [paso('Interacción en el borde', al(rf"P_c &= 0{{,}}90F_y l t = {fm(x['Pc'],1)}\kN,\ V_c = 0{{,}}60F_y l t = {fm(x['Vc'],1)}\kN,\ M_c = 0{{,}}90F_y\frac{{t l^2}}{{4}} = {fm(x['Mc'],3)}\kNm",
                                               rf"U &= \frac{{M_r}}{{M_c}} + \left(\frac{{P_r}}{{P_c}}\right)^2 + \left(\frac{{V_r}}{{V_c}}\right)^4 = \frac{{{fm(x['Mr'],3)}}}{{{fm(x['Mc'],3)}}} + \left(\frac{{{fm(x['Pr'],1)}}}{{{fm(x['Pc'],1)}}}\right)^2 + \left(\frac{{{fm(x['Vr'],1)}}}{{{fm(x['Vc'],1)}}}\right)^4 = \boxed{{{fm(x['dcr'],3)}}}"),
                 r'AISC Design Guide 29 §5.1 (interacción de Astaneh-Asl, 1998); capacidades: AISC 360-22 J4-1, J4-3 y F2-1 ($Z = t\,l^2/4$)', f"Sección de la chapa junto al filete, de largo $l = {fm(x['l'],1)}$~mm.")]


def p_cara(r, g, cid):
    x = r['res']
    pas = [paso('Fuerza normal a la cara', al(rf"R &= |F_n| = \boxed{{{fm(x['R']/1e3,2)}\kN}}"),
                'DG 29 §4.2 (UFM)', 'Componente de la fuerza de interfaz normal a la pared del tubo, del mismo filete de interfaz.'),
           paso('Interacción con el esfuerzo del cordón', al(rf"U &= \frac{{f_{{op}}}}{{F_y}} = \frac{{{fm(x['fop'],1)}}}{{{fm(x['Fy'],0)}}} = {fm(x['U'],3)},\quad Q_f = 1 - 0{{,}}3\,U(1+U) = \boxed{{{fm(x['Qf'],3)}}}"),
                'AISC 360-22 K1-3 y K1-6 ($F_c = F_y$)', 'Chapa longitudinal; $Q_f = 1$ con la cara traccionada.'),
           paso('Plastificación de la pared', al(rf"R_n &= \frac{{F_y t^2}}{{1 - t_p/B}}\left(\frac{{2N}}{{B}} + 4\sqrt{{1 - t_p/B}}\,Q_f\right) = \boxed{{{fm(x['Rn']/1e3,2)}\kN}}",
                                                  rf"U &= R/(\phi R_n) = {fm(x['R']/1e3,2)}/{fm(x['Rn']/1e3,2)} = \boxed{{{fm(x['dcr'],3)}}}\quad(\phi = 1{{,}}00)"),
                'AISC DG 24 t.7-2, ec.~K1-9; AISC 360-22 J10.10', f"Líneas de fluencia en la pared: $B = {fm(x['B'],0)}$, $t = {fm(x['t'],2)}$ (espesor de diseño), $t_p = 6{{,}}35$, $N = {fm(x['N'],1)}$~mm.")]
    if 'tp_max' in x:
        ok = x['tp_max'] >= 6.35
        pas.append(paso('Punzonado de la pared', al(rf"t_p &= 6{{,}}35\mm \;{'\\le' if ok else '>'}\; \frac{{F_u}}{{F_{{yp}}}}\,t = \boxed{{{fm(x['tp_max'],2)}\mm}}"),
                        'AISC DG 24 §7 (ec.~7-1) y t.7-2, ec.~K1-10',
                        'La chapa fluye antes de punzonar la pared: verifica.' if ok else
                        'La condición supone la chapa plastificada en todo su largo y acá no se cumple. El corte de la pared se verifica con la fuerza real del '
                        'filete, con la misma resistencia, en el chequeo de metal base de esta chapa contra la misma cara.'))
    return pas


def p_k5(r, g, cid):
    x = r['res']
    return [paso('Propiedades del filete', al(rf"B_e &= {fm(x['Be'],1)}\mm,\ l_e = {fm(x['le'],1)}\mm,\ S_{{ip}} = {fm(x['Sip'],0)}\mm^3,\ S_{{op}} = {fm(x['Sop'],0)}\mm^3"),
                 'AISC 360-22 K1-1, K5-5, K5-6, K5-7', 'Garganta $t_w = 0{,}707\\cdot 6 = 4{,}24$~mm.'),
            paso('Interacción', al(rf"U &= \frac{{|P|}}{{\phi F_{{nw}} t_w l_e}} + \frac{{|M_{{ip}}|}}{{\phi F_{{nw}} S_{{ip}}}} + \frac{{|M_{{op}}|}}{{\phi F_{{nw}} S_{{op}}}} = \frac{{{fm(abs(x['P'])/1e3,2)}}}{{{fm(x['Pc']/1e3,1)}}} + \frac{{{fm(abs(x['Mip'])/1e6,3)}}}{{{fm(x['Mci']/1e6,3)}}} + \frac{{{fm(abs(x['Mop'])/1e6,3)}}}{{{fm(x['Mco']/1e6,3)}}} = \boxed{{{fm(x['dcr'],3)}}}"),
                 'AISC 360-22 K5-1, K5-2, K5-3 ($\\phi=0{,}75$, $F_{nw}=0{,}60F_{EXX}$)', 'Momentos en la cara del tubo.')]


def p_pared(r, g, cid):
    x = r['res']
    pas = [paso('Parámetros', al(rf"\beta &= B_b/B = {fm(x['beta'],3)},\quad \eta = l_b/B = {fm(x['eta'],3)},\quad U = f_{{op}}/F_y = {fm(x['U'],3)},\quad Q_f = \boxed{{{fm(x['Qf'],3)}}}",
                                  rf"B_e &= \frac{{10}}{{B/t}}\frac{{F_y t}}{{F_{{yb}} t_b}}B_b = {fm(x['Be'],1)}\mm"),
                 'AISC 360-22 K1-1, K1-4, K1-6', f"Rama: {x['rama']}.")]
    for nom, dic, fac, un in (('Axil', x['lim'], 1e3, r'\kN'), ('Momento en el plano', x['mi'], 1e6, r'\kNm'), ('Momento fuera del plano', x['mo'], 1e6, r'\kNm')):
        lin = [rf"\text{{{esc(ref)}}}: &\ \phi R_n = {fm(v,2)}\cdot{fm(f_,2)} = {fm(v*f_, 3)}{un}" for k, (v, f_, ref) in ((k, (v[0]/fac, v[1], v[2])) for k, v in dic.items())]
        if lin:
            pas.append(paso(nom + ': estados límite', al(*lin), 'AISC 360-22 y AISC DG 24', 'Rige el menor.'))
    pas.append(paso('Interacción', al(rf"U &= \frac{{P}}{{\phi P_n}} + \frac{{M_{{ip}}}}{{\phi M_{{n,ip}}}} + \frac{{M_{{op}}}}{{\phi M_{{n,op}}}} = \frac{{{fm(abs(x['P'])/1e3,2)}}}{{{fm(x['Pc']/1e3,2)}}} + \frac{{{fm(abs(x['Mip'])/1e6,3)}}}{{{fm(x['Mci']/1e6,3)}}} + \frac{{{fm(abs(x['Mop'])/1e6,3)}}}{{{fm(x['Mco']/1e6,3)}}} = \boxed{{{fm(x['dcr'],3)}}}"),
                    'AISC 360-22 K4-9', 'Axil, momento en el plano y fuera del plano de la barra en la cara del cordón.'))
    return pas


def p_alma(r, g, cid):
    x = r['res']
    return [paso('Fuerza concentrada sobre el ala', al(rf"R &= |F_n| = \boxed{{{fm(x['R']/1e3,2)}\kN}}"),
                 'DG 29 §4.2 (UFM)', 'Componente de la fuerza de interfaz normal al ala, en línea con el alma, sobre el largo de apoyo $l_b$.'),
            paso('Fluencia local del alma', al(rf"R_n &= F_y t_w (5k + l_b) = {fm(B.FY_F24,0)}\cdot6{{,}}5\cdot(5\cdot23 + {fm(x['lb'],1)})/1000 = \boxed{{{fm(x['Ry']/1e3,1)}\kN}}\quad(\phi = 1{{,}}00)",
                                              rf"U &= {fm(x['uy'],3)}"),
                 'AISC 360-22 J10-2', 'HEB 120: $t_w = 6{,}5$, $t_f = 11$, $k = t_f + r = 23$~mm (perfil laminado).'),
            paso('Pandeo local del alma', al(rf"R_n &= 0{{,}}80\,t_w^2\left[1 + 3\frac{{l_b}}{{d}}\left(\frac{{t_w}}{{t_f}}\right)^{{1{{,}}5}}\right]\sqrt{{\frac{{E F_y t_f}}{{t_w}}}}\,Q_f = \boxed{{{fm(x['Rc']/1e3,1)}\kN}}",
                                             rf"U &= \frac{{R}}{{0{{,}}75\,R_n}} = \boxed{{{fm(x['uc'],3)}}}"),
                 'AISC 360-22 J10-4 ($Q_f = 1$)', 'Se aplica con el módulo de la fuerza, sin distinguir su signo (del lado seguro).')]


def p_perim(r, g, cid):
    x = r['res']
    return [paso('Filete perimetral', al(rf"L_w &= 4\cdot 50 = {fm(x['L'],0)}\mm,\quad q_{{\max}} = \boxed{{{fm(x['q'],0)}\,\mathrm{{N/mm}}}}"),
                 'Método elástico (Shigley, cap.~9)', 'Axil, cortes, torsión y momentos de la columna en la cara del ala.')] + \
        [paso(t, al(*e), ref, exp) for t, e, ref, exp in V.pasos_filete(x, '', [], '', r['caso'])[1:]]


MODOS = {'base_tubo': (p_base, 'N/mm'), 'base_viga': (p_base, 'N/mm'), 'base_col': (p_base, 'N/mm'), 'filete_perim': (p_perim, 'N/mm'), 'rotura': (p_rotura, 'kN'), 'filete_tubo': (p_filete_tubo, 'N/mm'), 'whitmore': (p_whitmore, '—'),
         'bloque': (p_bloque, 'kN'), 'corte_pared': (p_corte_pared, 'kN'), 'filete_viga': (p_interfaz, 'N/mm'), 'filete_col': (p_interfaz, 'N/mm'),
         'borde_viga': (p_borde, '—'), 'borde_col': (p_borde, '—'), 'filete': (p_k5, '—'), 'pared': (p_pared, '—')}


def p_limpio(r, modo):
    """Factor de seguridad global limpio de un modo sin control ISO propio: n = ν / (U·φ) (Decisión interna D-66)."""
    x = r['res']; nu = B.NU[r['caso']]
    if modo == 'alma':
        phi = 0.75 if x.get('uc', 0) >= x.get('uy', 0) else 1.0
    elif modo == 'corte_pared':
        phi = 1.0 if x['fl'] <= x['ro'] else 0.75
    else:
        phi = PHI.get(modo, PHI.get(modo.split('_')[0], 1.0))
    u0 = r['dcr'] * phi
    return paso('Factor de seguridad global limpio', al(rf"U_{{0}} &= U\,\phi = {fm(r['dcr'],3)}\cdot{fm(phi,2)} = {fm(u0,3)},\quad n = \frac{{\nu}}{{U_0}} = \frac{{{fm(nu,2)}}}{{{fm(u0,3)}}} = \boxed{{{fm(nu/u0,2) if u0 else '\\infty'}}}"),
                'Decisión interna D-66', 'Resistencia sin $\\phi$ sobre esfuerzo sin $\\nu$.')


def dem_cap(cid, x):
    m = cid.split('.')[-1] if '.' in cid else 'cara'
    if m in ('rotura', 'bloque', 'corte_pared'):
        return f"{fm(x['dem'],1)} kN", f"{fm(x['cap'],1)} kN"
    if m.startswith('base_'):
        return f"{fm(x['q'],0)} N/mm", f"{fm(x['cap'],0)} N/mm"
    if cid.startswith('alma'):
        return f"{fm(x['R']/1e3,1)} kN", f"{fm(min(x['Ry'], 0.75*x['Rc'])/1e3,1)} kN"
    if m.startswith('filete_') or (m == 'filete_tubo'):
        return f"{fm(x['q'],0)} N/mm", f"{fm(x['phiRn'],0)} N/mm"
    if m == 'cara':
        return f"{fm(x['R']/1e3,1)} kN", f"{fm(x['Rn']/1e3,1)} kN"
    return 'interacción', '1,00'


def cartela_tikz(gid, gg):
    s = 0.028
    P = [(a * s, b * s) for a, b in gg['poli']]
    th = math.radians(gg['th']); u = (math.sin(th), math.cos(th)); nn = (-u[1], u[0])
    Bt = B.PERFIL[gg['barra']][0]
    a0, a1 = gg['sW'] * s, (gg['sW'] + gg['Lov'] + 60) * s
    w = Bt / 2 * s
    tubo = [(a0 * u[0] + k * w * nn[0], a0 * u[1] + k * w * nn[1]) for k in (-1, 1)]
    tubo2 = [(a1 * u[0] + k * w * nn[0], a1 * u[1] + k * w * nn[1]) for k in (1, -1)]
    xs = [p[0] for p in P]; ys = [p[1] for p in P]
    t = [r"\begin{tikzpicture}"]
    t.append(r"\fill[acero!15] " + ' -- '.join(f"({x:.3f},{y:.3f})" for x, y in P) + " -- cycle;")
    t.append(r"\draw[line width=0.8pt] " + ' -- '.join(f"({x:.3f},{y:.3f})" for x, y in P) + " -- cycle;")
    eb, ec = gg['eb'] * s, gg['ec'] * s
    t.append(rf"\draw[black!50] (0,{eb:.3f}) -- ({max(xs)+0.4:.3f},{eb:.3f}) node[right,font=\scriptsize]{{cara del {gg['viga_n']}}};")
    t.append(rf"\draw[black!50] ({ec:.3f},0) -- ({ec:.3f},{max(ys)+0.4:.3f}) node[above,font=\scriptsize]{{cara de la {gg['col_n']}}};" if gg['col_n'] in ('columna', 'transversal') else '')
    t.append(rf"\draw[grua,line width=2.2pt] ({gg['viga'][0]*s:.3f},{eb:.3f}) -- ({gg['viga'][1]*s:.3f},{eb:.3f});")
    t.append(rf"\draw[grua,line width=2.2pt] ({ec:.3f},{gg['columna'][0]*s:.3f}) -- ({ec:.3f},{gg['columna'][1]*s:.3f});")
    t.append(r"\draw[dashed,black!70] (0,0) -- (%.3f,%.3f);" % (a1 * u[0], a1 * u[1]))
    t.append(r"\draw[black!80] (%.3f,%.3f) -- (%.3f,%.3f) -- (%.3f,%.3f) -- (%.3f,%.3f) -- cycle;" % (*tubo[0], *tubo[1], *tubo2[0], *tubo2[1]))
    t.append(r"\fill (0,0) circle (1.5pt) node[below left,font=\scriptsize]{PT};")
    t.append(rf"\node[font=\scriptsize,fill=white,inner sep=1pt] at ({(a0+0.5*(a1-a0))*u[0]+0.9*w*nn[0]:.3f},{(a0+0.5*(a1-a0))*u[1]+0.9*w*nn[1]:.3f}) {{{esc(gg['barra']).replace('X','$\\times$')}}};")
    t.append(r"\end{tikzpicture}")
    return '\n'.join(x for x in t if x)


FATIGA = os.environ.get('PUENTE_FATIGA') == '1'
MODO_BASE = {'base_tubo': 'metal base junto al filete barra--chapa', 'base_viga': 'metal base del filete con la cara de apoyo «viga»',
             'base_col': 'metal base del filete con la cara de apoyo «columna»'}


def solo_resistencia(t):
    """Textos de meta.py sin la parte de fatiga (memoria de resistencia; la fatiga se agrega cuando se defina, D-118)."""
    t = re.sub(r' *La fatiga usa el[^\n]*', '', t)
    t = re.sub(r'\\item \\textbf\{Fatiga:\}[^\n]*\n', '', t)
    for a, b in ((': resistencia y fatiga', ': resistencia'), ('a resistencia estática y a fatiga', 'a resistencia estática'),
                 (', y fatiga de filetes y metal base', ''), (', y fatiga del filete', ''), (', S-PN2 (una posición corrida con 40~kN)', ''),
                 ('V19\\_Roz', 'V23'), ('V19\\_V2', 'V23')):
        t = t.replace(a, b)
    return re.sub(r'(Fuera del alcance:\} *)', r'\1la verificación a fatiga; ', t)


def generar(carpeta):
    carpeta = Path(carpeta)
    spec = importlib.util.spec_from_file_location('meta', carpeta / 'meta.py')
    meta = importlib.util.module_from_spec(spec); spec.loader.exec_module(meta)
    D = json.load(open(carpeta / 'datos.json'))
    if not FATIGA:
        for k in ('TITULO', 'CORTO', 'OBJETO', 'DATOS', 'DEMANDA', 'SUPUESTOS_PORTADA'):
            setattr(meta, k, solo_resistencia(getattr(meta, k)))
        meta.SUPUESTOS = [s for s in meta.SUPUESTOS if not s.startswith('S-PN2')]
        if hasattr(meta, 'PROPUESTA'): del meta.PROPUESTA
    if hasattr(meta, 'MODO'): meta.MODO.update({k: v for k, v in MODO_BASE.items() if k not in meta.MODO})
    est, est35, fat, fat35, g, cic = D['estatica'], D['estatica35'], D['fatiga'], D['fatiga35'], D['geo'], D['ciclos']
    grp = agrupar(est)
    orden = sorted(grp.items(), key=lambda kv: -kv[1][1]['dcr'])
    Ue = orden[0][1][1]['dcr']
    # fatiga por familia
    famf = {}
    for k, r in fat.items():
        f = meta.familia_fat(k)
        if f and r['dcr'] > famf.get(f, (None, dict(dcr=-1)))[1]['dcr']:
            famf[f] = (k, r)
    fat_hoy = max((v[1]['dcr'] for f, v in famf.items() if not f.startswith('PROPUESTA')), default=0)
    d = Doc(meta.TITULO, 'Puente recuperador Scrapper (Nómade)', meta.CORTO, rev=getattr(meta, 'REV', '2' if getattr(meta, 'REV2', '') else '1'))
    port = [(f"Resistencia estática (AISC 360-22 rige): {meta.nombre(orden[0][0])}", Ue, Ue >= fat_hoy)]
    fam_ord = sorted(famf.items(), key=lambda kv: -kv[1][1]['dcr'])
    for f, (k, r) in fam_ord[:3]:
        port.append((f"Fatiga (ISO 5049-1 §7): {f}", r['dcr'], r['dcr'] > Ue and f == fam_ord[0][0]))
    d.portada(port, 'AISC 360-22 y AISC Design Guides 24 y 29 (rigen); ISO 5049-1:1994 (control)',
              'RISA-3D V23, variantes tensores y pistón, contrapeso 35~kN', 'STEP del 7 dic 2026 y modelo estructural',
              f'memorias/puente/nudos/{carpeta.name}/calc.py', meta.SUPUESTOS_PORTADA)
    shutil.copy(carpeta / 'vista.png', carpeta / 'salida' / 'vista.png') if (carpeta / 'salida').exists() else None
    # 1 objeto
    d.add(r"\section{Objeto, alcance y revisiones}" + "\n" + meta.OBJETO + rf"""
\begin{{figure}}[H]\centering\includegraphics[width=0.72\linewidth]{{vista.png}}
\caption{{Piezas del nudo: geometría del STEP alrededor del punto de trabajo (cubo de {getattr(meta, 'CUBO', 600)}~mm).}}\end{{figure}}
Nudos del modelo estructural de este tipo ({len(D['nudos'])}): {', '.join(D['nudos'])}.

\begin{{table}}[H]\centering\small\caption{{Control de revisiones.}}
\begin{{tabular}}{{@{{}}llp{{10cm}}@{{}}}}\toprule Rev. & Fecha & Alcance\\\midrule
0 & 22 dic 2026 & Emisión.\\
1 & 22 dic 2026 & Emisión con las corridas V23 del modelo estructural.\\{chr(10) + '2 & 22 dic 2026 & ' + meta.REV2 + chr(92)*2 if getattr(meta, 'REV2', '') else ''}\bottomrule\end{{tabular}}\end{{table}}
""")
    # 2 normas
    d.add(r"\section{Normas y criterios de cálculo}" + "\n" + tabla('Norma & Cláusulas & Uso', [
        'ANSI/AISC 360-22 & B4.2, B4.3b, D2, D3, J2.4, J4.1--J4.5, J10.2--J10.5, J10.10, K1.2, K1.3, K2.3, K4.2, K5; Comm. K2 y t.~C-K1.1 & Rige: resistencias (LRFD)',
        'AISC Design Guide 29 (2014) & §4.2, §5.1 & Fuerzas de interfaz (UFM), Whitmore, ductilidad de filetes, borde',
        'AISC Design Guide 24 (2010) & t.~7-2, 8-2 y 9-2 & Soluciones cerradas de líneas de fluencia de paredes de tubos (AISC 360-22 K2.3 y J10.10)',
        'ISO 5049-1:1994 & §5.3, §5.4, §6.1, t.10 & Coeficientes $\\nu$ de las combinaciones y control estático',
        'IRAM-IAS U 500-2592:2005 / U 500-42 & t.~1 / t.~1 & Tubos TE-20; chapas F-24'],
        '@{}p{3.2cm}p{5cm}p{6.8cm}@{}', 'Normas aplicadas.') + r"""
\textbf{Criterios de cálculo}
\begin{enumerate}[nosep]
\item Las combinaciones del modelo llevan el coeficiente $\nu$ de la ISO (caso I 1,5; II 1,33; III 1,2). AISC: esfuerzo $\times\nu$ contra $\phi R_n$; se informa también el uso sin $\phi$. ISO: tensión $\times\nu$ contra la resistencia sin dividir. Factor de seguridad global limpio $n = \nu/U_{ISO}$. \hfill\textit{Decisión interna D-65, D-66, D-97}
\item Cada chequeo usa los esfuerzos de una sola combinación y posición del carro (la de mayor relación), sin envolventes. \hfill\textit{Decisión interna D-68}
\item Corridas V23 del modelo en sus dos variantes, tensores y pistón, con 7 posiciones del carro. Cada chequeo usa una sola corrida; se informa la que gobierna.
""" + (r"""\item Fuerzas de interfaz de cada chapa por el método de fuerza uniforme; el corte, la torsión y los momentos del extremo de la barra van a la interfaz más rígida. Las paredes de tubo se verifican con la fuerza de interfaz normal a la cara. \hfill\textit{Decisión interna D-90, D-91}
""" if g else "") + r"""\item """ + getattr(meta, 'FILETES', r'Filetes de 6~mm en todo el nudo, electrodo E70 ($F_{EXX} = 480$~MPa). \hfill\textit{Decisión interna D-94}') + r"""
""" + (r"""\item Tensión en el cordón junto al extremo de una chapa: la del modelo estructural en la estación del nudo (esfuerzos de extremo de la barra), sin interpolar. \hfill\textit{Decisión interna D-110}
""" if g else "") + r"""\item En las diagonales y cruces se toman el axil y el corte del modelo, sin momentos de extremo. \hfill\textit{Decisión interna D-107; AISC Design Guide 24 §8.4}
\end{enumerate}
""")
    # 3 datos
    mat = tabla('Pieza & Material & $F_y$ [MPa] & $F_u$ [MPa] & Origen', [
        'Tubos (cordón, columna, barras) & IRAM-IAS U 500-2592 TE-20 & 220 & 310 & Decisión interna D-119',
        'Chapas de nudo & F-24 (IRAM-IAS U 500-42) & 235 & 360 & Decisión interna D-94',
        'Metal de aporte & E70 & --- & 480 ($F_{EXX}$) & Decisión interna D-94'], '@{}p{4cm}p{4.2cm}ccp{3cm}@{}', 'Materiales.')
    car = tabla(r'Chapa & Barra & $\theta$ [°] & $e_b$ & $e_c$ & $L_{ov}$ & $l_b$ & $l_c$ & $b_W$', [
        f"{k} & {esc(v['barra']).replace('X','$\\times$')} & {fm(v['th'],1)} & {fm(v['eb'],0)} & {fm(v['ec'],0)} & {fm(v['Lov'],1)} & {fm(v['lb'],1)} & {fm(v['lc'],1)} & {fm(v['bW'],1)}"
        for k, v in g.items() if not k.endswith('-')], '@{}lcccccccc@{}',
        'Chapas de nudo (CAD, mm). $\\theta$: ángulo de la barra con la cara de apoyo «columna»; $e_b$, $e_c$: del punto de trabajo a las caras de apoyo; $l_b$, $l_c$: largo de cada filete de interfaz.')
    figs = ''.join(rf"\begin{{minipage}}[b]{{0.48\linewidth}}\centering {cartela_tikz(k, v)}\\[2pt]{{\small {k}}}\end{{minipage}}\hfill" for k, v in g.items() if not k.endswith('-'))
    fig_ch = (car + r"""
\begin{figure}[H]\centering """ + figs + r"""
\caption{Chapas de nudo en su plano (CAD). Contorno, filetes de interfaz (grueso), eje de la barra (trazos) y tubo sobre la ranura. PT: punto de trabajo.}\end{figure}
""") if g else ''
    d.add(r"\section{Datos de entrada}" + "\n" + meta.DATOS + mat + fig_ch)
    # nomenclatura
    d.add(r"\section{Nomenclatura}" + "\n" + tabla('Símbolo & Unidad & Significado & Origen', [
        r'$N$, $V$, $T$, $M$ & kN, kN·m & Axil ($>0$ compresión), corte, torsión y momento del extremo de barra & Modelo estructural',
        r'$\nu$ & --- & Coeficiente de la combinación (1,5 / 1,33 / 1,2) & ISO 5049-1 t.~5',
        r'$\theta$ & ° & Ángulo de la barra con la cara «columna» & CAD',
        r'$e_b$, $e_c$ & mm & Distancia del punto de trabajo a las caras de apoyo & CAD',
        r'$\alpha$, $\beta$, $r$ & mm & Centroides ideales de la UFM & DG 29 §4.2',
        r'$V_b$, $H_b$, $V_c$, $H_c$, $M_b$ & kN, kN·m & Fuerzas de interfaz & DG 29 §5.1',
        r'$L_{ov}$, $b_W$ & mm & Solape del tubo; ancho de Whitmore & CAD; DG 29 §5.1',
        r'$h$, $a$ & mm & Cateto y garganta del filete ($a = 0{,}707h$) & Decisión interna D-94',
        r'$q$ & N/mm & Fuerza por unidad de largo de filete & Cálculo',
        r'$U$, DCR & --- & Relación demanda/capacidad & Cálculo',
        r'$n$ & --- & Factor de seguridad global limpio $= \nu/U_{ISO}$ & Decisión interna D-66',
        ],
        '@{}p{3.2cm}p{1.6cm}p{7.2cm}p{3cm}@{}', 'Nomenclatura.'))
    # 4 resumen
    filas = []
    for gid, (k, r) in orden:
        de, ca = dem_cap(k, r['res'])
        b = r is orden[0][1][1]
        nm = meta.nombre(gid)
        filas.append(f"{('\\textbf{' + nm + '}') if b else nm} & {de} & {ca} & {fm(r['dcr'],2)} & {estado(r['dcr'])}")
    d.add(r"\section{Resumen de verificaciones}" + "\n" + r"\subsection{Resistencia estática}" + "\n" +
          tabla(r'Verificación & Demanda & Capacidad & DCR & Estado', filas, '@{}p{7.4cm}rrcc@{}',
                'Resumen estático (lados $\\pm$ juntos, el peor).', size='footnotesize'))
    ff = []
    for f, (k, r) in fam_ord:
        r35 = fat35.get(k, r)
        ff.append(f"{f} & {fm(r['smax'],1)} & {fm(r['sotro'],1)} & {fm(r['kappa'],2)} & {fm(r['cap'],1)} & {fm(r['dcr'],2)} & {fm(r35['dcr'],2)} & {estado(r['dcr'])}")
    if FATIGA: d.add(r"\subsection{Fatiga}" + "\n" + tabla(r'Punto (detalle) & $\sigma_{\max}$ & $\sigma_{otro}$ & $\kappa$ & adm. & DCR & DCR$_{35}$ & Estado', ff,
                                               '@{}p{6.2cm}rrrrccc@{}', 'Resumen de fatiga (servicio, MPa). Filetes: $\\sigma_\\perp$ contra $\\sigma_D$ (t.21) y $\\tau_\\parallel$ contra $\\tau_D$ (t.24); metal base: $\\sigma$ contra $\\sigma_D$.', size='footnotesize'))
    # 5 demanda
    d.add(r"\section{Demanda}" + "\n" + meta.DEMANDA)
    # 6 verificaciones
    d.add(r"\section{Verificaciones de resistencia}" + "\n")
    for gid, (k, r) in orden:
        modo = k.split('.')[-1] if '.' in k else ('alma' if k.startswith('alma') else 'cara')
        fn = p_alma if modo == 'alma' else MODOS.get(modo, (p_cara, ''))[0]
        de, ca = dem_cap(k, r['res'])
        d.add(chequeo(esc(meta.nombre(gid)), comb(r), de, ca, r['dcr']))
        for p in fn(r, g, k):
            d.add(p)
        if modo != 'rotura' and not modo.startswith('filete'):
            d.add(p_limpio(r, modo))
    # 7 fatiga
    if FATIGA: d.add(r"\section{Verificación a fatiga}" + "\n" + r"""
Ciclos de diseño: $N = """ + fm(cic['N'] / 1e6, 2) + r"""\cdot10^6$ ($""" + fm(cic['pasadas'] / 1e5, 2) + r"""\cdot10^5$ pasadas del carro más $""" + fm(cic['arranques'] / 1e6, 2) + r"""\cdot10^6$ arranques del puente), clase de solicitación C (más de $6\cdot10^5$ ciclos). \hfill\textit{ISO 5049-1 §7.2.1; Decisión interna D-TR9}

Para cada punto se arma, para cada combinación del caso~I, la serie de tensiones de servicio en las 7 posiciones del carro (batch; rige la combinación de mayor DCR); el ciclo va del valor de mayor módulo al extremo opuesto de la misma serie: $\kappa = \sigma_{otro}/\sigma_{\max}$.
""")
    for f, (k, r) in fam_ord:
        det = meta.detalle(k)
        d.add(chequeo(esc(f), f"{esc(r['pos'].title())}, LC~{r['lc']}, nudo {r['nudo']}", f"{fm(abs(r['smax']),1)} MPa", f"{fm(r['cap'],1)} MPa", r['dcr']))
        d.add(paso('Ciclo y admisible', al(rf"\sigma_{{\max}} &= {fm(r['smax'],1)}\MPa,\quad \sigma_{{otro}} = {fm(r['sotro'],1)}\MPa,\quad \kappa = {fm(r['kappa'],3)}",
                                          rf"\text{{admisible}} &= {fm(r['cap'],1)}\MPa,\quad U = \frac{{|\sigma_{{\max}}|}}{{\text{{adm}}}} = \boxed{{{fm(r['dcr'],3)}}}"),
                   det, 'Tensiones de servicio (caso I $\\div\\,1{,}5$).'))
    if hasattr(meta, 'PROPUESTA'):
        d.add(meta.PROPUESTA)
    d.add(r"\section{Supuestos vigentes}\label{sec:sup}" + "\n" + tabla('ID & Dato & Valor & Origen & Estado', meta.SUPUESTOS,
                                                                         '@{}lp{4.2cm}p{3.6cm}p{3.6cm}l@{}', 'Supuestos vigentes.', size='footnotesize'))
    (carpeta / 'salida').mkdir(exist_ok=True)
    shutil.copy(carpeta / 'vista.png', carpeta / 'salida' / 'vista.png')
    return d.compilar(carpeta / 'salida', meta.ARCHIVO)


if __name__ == '__main__':
    rc, err = generar(sys.argv[1])
    print(rc, err[-1500:] if err else '')
