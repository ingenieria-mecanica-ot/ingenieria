"""Memoria de los topes laterales de cuadrado 5/8" de la barra de rodadura del carro, formato C (D-89, D-95, D-96).
Filete exterior y en las puntas (garganta 7) sobre el ala del HEB 120. Empuje lateral H de la rueda (RISA V19_Roz, D-TR31)
más el giro de traslación del carro (D-TR22), tomado por un solo tope (lado seguro). Estática AISC 360-22 J2.4 (rige, D-98),
ISO 5049-1 tabla 10 de control; fatiga ISO 5049-1 tabla 21, clase C, K3 (D-TR34). Unidades: N, mm, MPa. Uso: python3 calc.py"""
import sys, json
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / '_formatoC'))
from fc import fm, paso, chequeo, al, portada, documento
# demanda: misma lectura que la memoria de la sujeción (filas por posición, LC y riel)
_S = HERE.parents[1] / 'sujecion-barra-carro/rev-0/calc.py'
_g = {'__file__': str(_S)}
exec(_S.read_text(encoding='utf-8').split('FV = NU_D42')[0], _g)
R = list(_g['filas']())
TRAS, EXC = _g['TRAS'], _g['EXC']
ST = max(R, key=lambda d: d['H'])                                                      # estática: H ×ν máximo
FA = max((d for d in R if d['lc'] in TRAS + EXC), key=lambda d: d['H'] / d['nu'])       # fatiga: H sin ν, casos I y II
CV = json.load(open(HERE.parents[1] / 'fatiga-barras/rev-9/curvas_iso5049_t20_t21.json'))
SIG_D = CV['C_t_K3'][CV['kappa'].index(0)]      # ISO t.21, clase C, K3, κ = 0 (D-TR34)
# geometría (registro del subproyecto, ESTADO «Riel del carro»: topes □5/8" × 200 en pares cada 500, filete garganta 7)
B, L, A = 15.875, 200.0, 7.0
E = B / 2                                       # altura de aplicación del empuje: mitad del tope (contacto barra–tope)
LW = L + 2 * B                                  # filete exterior + 2 puntas
S_W = 2 * B**2 / 3                              # módulo del grupo (2 puntas) respecto del filete exterior, por mm de garganta
FEXX, PHI = 480.0, 0.75                         # E70 (D-94); AISC J2.4
SW_ISO = {'I': 113.0, 'II': 127.0, 'III': 141.0}   # ISO t.10, Fe 360, filete, tracción transversal (la menor de la fila)
NU = {'I': 1.5, 'II': 1.33, 'III': 1.2}

def q(H):                                       # resultante por mm de cordón [N/mm]
    v, t = H / LW, H * E / S_W
    return v, t, (v * v + t * t) ** 0.5

vS, tS, qS = q(ST['H']); vF, tF, qF = q(FA['H'] / FA['nu'])
RN = PHI * 0.60 * FEXX * A                      # φ Rn por mm (garganta efectiva = A)
U_AISC = qS / RN
SIG_S = qS / A; U_ISO = SIG_S / (SW_ISO[ST['caso']] * NU[ST['caso']])
SIG_F = qF / A; U_FAT = SIG_F / SIG_D
CH = [('Soldadura del tope, estática (AISC J2.4)', U_AISC), ('Soldadura del tope, estática (ISO t.10, control)', U_ISO),
      ('Soldadura del tope, fatiga (ISO t.21, K3)', U_FAT)]
GOB = max(range(3), key=lambda i: CH[i][1])
assert all(c[1] <= 1 for c in CH)
kN = lambda x: fm(x / 1e3, 2) + r"\,\mathrm{kN}"
tx = [r"""\section{Objeto}
Verificar la soldadura de los topes laterales de cuadrado ⅝″ que guían la barra maciza □2¼″ sobre el ala superior del HEB 120 del puente, bajo el empuje lateral de las ruedas del carro del redler.

\section{Normas y criterios de cálculo}
\begin{itemize}\itemsep0pt
\item Cargas: ISO 5049-1:1994, tal como las reporta el modelo estructural RISA V19\_Roz, 7 posiciones, ya multiplicadas por $\nu$ (Decisión interna D-TR31, D-65).
\item C-1. Empuje lateral $H$ = mayor $|V_Z|$ de las dos ruedas de un riel más el giro de traslación del carro (Decisión interna D-TR22), por combinación.
\item C-2. Un solo tope toma todo $H$ (lado seguro, sin reparto entre topes ni con las tope-grapas).
\item C-3. El empuje actúa a media altura del tope; el vuelco lo toman las dos soldaduras de punta, con brazo $b$ respecto del filete exterior (método elástico del grupo).
\item Estática: AISC 360-22 J2.4 rige (Decisión interna D-98); ISO 5049-1 tabla 10 de control.
\item Fatiga: ISO 5049-1 tabla 21, clase C, grupo K3, $\kappa=0$: cada tope solo recibe empuje hacia afuera (Decisión interna D-TR34).
\item La fatiga del ala del HEB en el extremo de cada tope (detalle 344) es fatiga del puente y se verifica en su memoria.
\end{itemize}

\section{Datos}
\begin{center}\small\begin{tabular}{@{}llrl@{}}\toprule Símbolo & Dato & Valor & Origen\\\midrule
$b$ & Lado del tope □⅝″ & """ + fm(B, 2) + r"""\,mm & Registro del subproyecto (D-22)\\
$L$ & Largo del tope & """ + fm(L, 0) + r"""\,mm & Registro del subproyecto\\
$a$ & Garganta del filete & """ + fm(A, 0) + r"""\,mm & Registro del subproyecto\\
$e$ & Altura del empuje, $b/2$ & """ + fm(E, 2) + r"""\,mm & Criterio C-3\\
$F_{EXX}$ & Electrodo E70 & """ + fm(FEXX, 0) + r"""\,MPa & Decisión interna D-94\\
$\Delta\sigma_D$ & Fatiga, clase C, K3, $\kappa=0$ & """ + fm(SIG_D, 1) + r"""\,MPa & ISO 5049-1 t.21\\
\bottomrule\end{tabular}\end{center}

\section{Nomenclatura}
\begin{center}\small\begin{tabular}{@{}lll@{}}\toprule Símbolo & Significado & Unidad\\\midrule
$H$ & Empuje lateral sobre un tope & N\\
$L_w$ & Largo total de cordón & mm\\
$S_w$ & Módulo del grupo de cordones por mm de garganta & mm$^2$\\
$v,\ t,\ q$ & Corte, tracción por vuelco y resultante por mm de cordón & N/mm\\
$\nu$ & Coeficiente de amplificación ISO (1,5 / 1,33 / 1,2) & ---\\
$\phi$ & Factor de resistencia AISC & ---\\
\bottomrule\end{tabular}\end{center}

\section{Demanda}
"""]
tx.append(paso('Empuje lateral, estática', al(r"H=|V_Z|+\nu\,H_g", r"H=" + kN(ST['Hr']) + "+" + fm(ST['nu'], 2) + r"\cdot" + kN(ST['hg']), r"H=\boxed{" + kN(ST['H']) + "}"),
               f"Modelo estructural, {ST['p']}, LC {ST['lc']}, riel {ST['riel']}", 'Mayor empuje de una combinación, con $\\nu$.'))
tx.append(paso('Empuje lateral, fatiga', al(r"H_f=\frac{H}{\nu}", r"H_f=\frac{" + kN(FA['H']) + "}{" + fm(FA['nu'], 2) + "}", r"H_f=\boxed{" + kN(FA['H'] / FA['nu']) + "}"),
               f"Modelo estructural, {FA['p']}, LC {FA['lc']} (casos I y II)", 'Sin $\\nu$, para la fatiga.'))
tx.append(paso('Grupo de cordones', al(r"L_w=L+2b,\quad S_w=\frac{2b^2}{3}", r"L_w=" + fm(LW, 1) + r"\,\mathrm{mm},\quad S_w=\boxed{" + fm(S_W, 1) + r"\,\mathrm{mm^2}}"), 'Criterio C-3', 'Largo y módulo del grupo por mm de garganta.'))
tx.append(r"\section{Verificaciones}" + "\n")
tx.append(chequeo(CH[0][0], f"{ST['p']}, LC {ST['lc']}", fm(qS, 0) + r"\,N/mm", fm(RN, 0) + r"\,N/mm", U_AISC))
tx.append(paso('Resultante por mm de cordón', al(r"q=\sqrt{\left(\frac{H}{L_w}\right)^2+\left(\frac{H\,e}{S_w}\right)^2}", r"q=\sqrt{" + fm(vS, 1) + "^2+" + fm(tS, 1) + r"^2}=\boxed{" + fm(qS, 0) + r"\,\mathrm{N/mm}}"), 'Método elástico del grupo', 'Corte más tracción por el vuelco del tope.'))
tx.append(paso('Resistencia del filete', al(r"\phi R_n=\phi\,0{,}60\,F_{EXX}\,a", r"\phi R_n=0{,}75\cdot0{,}60\cdot" + fm(FEXX, 0) + r"\cdot" + fm(A, 0) + r"=\boxed{" + fm(RN, 0) + r"\,\mathrm{N/mm}}"), 'AISC 360-22 J2.4', 'Resistencia por mm de cordón.'))
tx.append(chequeo(CH[1][0], f"{ST['p']}, LC {ST['lc']}", fm(SIG_S, 1) + r"\,MPa", fm(SW_ISO[ST['caso']] * NU[ST['caso']], 0) + r"\,MPa", U_ISO))
tx.append(paso('Tensión en la garganta contra la admisible', al(r"\sigma=\frac{q}{a}\ \le\ \nu\,\sigma_w", r"\sigma=\frac{" + fm(qS, 0) + "}{" + fm(A, 0) + r"}=" + fm(SIG_S, 1) + r"\,\mathrm{MPa},\quad \nu\,\sigma_w=" + fm(NU[ST['caso']], 2) + r"\cdot" + fm(SW_ISO[ST['caso']], 0) + r"=\boxed{" + fm(SW_ISO[ST['caso']] * NU[ST['caso']], 0) + r"\,\mathrm{MPa}}"), f"ISO 5049-1 t.10, Fe 360, caso {ST['caso']}", 'Esfuerzo con $\\nu$ contra la admisible sin dividir.'))
tx.append(chequeo(CH[2][0], f"{FA['p']}, LC {FA['lc']}", fm(SIG_F, 1) + r"\,MPa", fm(SIG_D, 1) + r"\,MPa", U_FAT))
tx.append(paso('Tensión de fatiga en la garganta', al(r"\sigma_f=\frac{q_f}{a}", r"\sigma_f=\frac{" + fm(qF, 0) + "}{" + fm(A, 0) + r"}=\boxed{" + fm(SIG_F, 1) + r"\,\mathrm{MPa}}"), 'ISO 5049-1 t.21, clase C, K3, κ = 0 (D-TR34)', 'Rango de 0 al máximo en cada pasada.'))
tx.append(r"""\section{Detalle}
Topes de cuadrado ⅝″ × 200 de F-24, en pares cada 500\,mm a cada lado de la barra; filete de garganta 7 por afuera y en las dos puntas (ISO 2553, cateto $z$ 10). Soldadura de calidad especial con inspección visual.
""")
porta = portada([(c[0], c[1]) for c in CH], GOB, [('Rige', 'ISO 5049-1:1994: cargas y fatiga'), ('Resistencias', 'AISC 360-22 (LRFD)')],
                'memorias/topes-barra-rodadura/rev-2/calc.py', '')
vals = dict(titulo='Topes laterales de la barra del carro', subtitulo='Scrapper · topes de cuadrado ⅝″ soldados al ala del HEB 120',
            titulo_corto='Topes de la barra del carro', rev='0', fecha='15 de diciembre de 2026')
rc, err, ovf = documento(HERE, 'memoria-topes-barra-rodadura', vals, porta, "".join(tx))
print('pdflatex', rc.returncode if hasattr(rc, 'returncode') else rc, err[:3], 'overfull', ovf, [round(c[1], 2) for c in CH])
