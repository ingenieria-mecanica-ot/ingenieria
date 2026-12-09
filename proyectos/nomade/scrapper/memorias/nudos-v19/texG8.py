"""Texto LaTeX común a las memorias de los nudos A y B: cartela G8 como grupo de soldadura en L."""
import math, sys
sys.path.insert(0, str(__import__('pathlib').Path(__file__).parent))
from weldL import grupo, L1, L2, x0, yf


def seccion(R, fm, pct, st, cara):
    a = 0.707 * 6.0
    c, A, Ix, Iy, J = grupo(a)
    d_sola = abs((x0 + L1 / 2) * 0.690 - yf * 0.724)
    d_L = abs(c[0] * 0.690 - c[1] * 0.724)
    wc, wi = R['W_G8L_cir'], R['W_G8L_iso']
    u45 = wc['u'] * 6.0 / 4.5
    return rf"""
\subsection{{Cordón de la cartela G8: grupo en L contra {cara} y la columna}}\label{{sec:g8}}
\textbf{{Los ejes convergen en el nudo.}} En el STEP, los ejes de las dos Pratt, de la columna y del {('cordón' if 'cordón' in cara else 'riel')} se cortan en el nudo de RISA. G8 está soldada en dos bordes: contra {cara} ($L_1={fm(L1,1)}\mm$, desde el borde de la columna) y contra la cara de la columna 50×50 ($L_2={fm(L2,1)}\mm$). Las dos soldaduras forman un grupo en L, y la fuerza de la Pratt pasa a ${fm(d_L,0)}\mm$ de su centroide (a ${fm(c[0],1)}$ y ${fm(c[1],1)}\mm$ del eje de la columna y del eje del {('cordón' if 'cordón' in cara else 'riel')}): casi no hay momento.

\textbf{{Corrección.}} La Rev.~0 de la memoria del nudo B y el borrador del nudo A tomaban solo el cordón contra {cara} (I-B3, ``del lado seguro''). Así la fuerza pasa a ${fm(d_sola,0)}\mm$ del centro de ese cordón, y el momento que aparece duplicaba la tensión: daba 107\,\% (nudo B) y 101\,\% (nudo A) con 4,5~mm, y en el nudo A una pared con momento de 134\,\%. Ese momento \textbf{{no existe en el nudo}}: salía de ignorar la soldadura contra la columna. Se corrige con el grupo en L (I-B6).

Método elástico de grupo de soldaduras (línea de garganta, filete doble, $a=0{{,}}707h$ con $h=6\mm$ de cateto\supu{{S-B1}}): $A=2a(L_1+L_2)={fm(A,0)}\mm^2$, $J=I_x+I_y={fm(J/1e6,2)}\cdot10^6\mm^4$. En cada extremo del grupo, con $\mathbf M_C=\mathbf M_O+(\mathbf O-\mathbf C)\times\mathbf F$ en el centroide C:
\begin{{gather*}}
f_x=\frac{{F_x}}{{A}}-\frac{{M_z\,\Delta y}}{{J}},\qquad f_y=\frac{{F_y}}{{A}}+\frac{{M_z\,\Delta x}}{{J}},\qquad f_z=\frac{{F_z}}{{A}}+\frac{{M_x\,\Delta y}}{{I_x}}-\frac{{M_y\,\Delta x}}{{I_y}}
\end{{gather*}}
En el cordón contra la cara, $\sigma=f_y$ (normal a la cara) y $\tau=\sqrt{{f_x^2+f_z^2}}$; en el cordón contra la columna, $\sigma=f_x$ y $\tau=\sqrt{{f_y^2+f_z^2}}$.
\begin{{gather*}}
\textbf{{ISO 5049-1:}}\ \sqrt{{\bar\sigma^2+2(\tau/\nu)^2}}/\sigma_a,\ \bar\sigma=\frac{{\sigma_a}}{{\sigma_{{w,adm}}}}\frac{{\sigma}}{{\nu}}:\ \\ \sigma={fm(wi['sig'])},\ \tau={fm(wi['tau'])}\MPa\ ({st(wi)})\Rightarrow\resultado{{{pct(wi['u'])}}}\\
\textbf{{CIRSOC 301 J.2.4:}}\ \sqrt{{\sigma^2+\tau^2}}/(0{{,}}6\cdot0{{,}}6F_{{EXX}}):\ \\ \sigma={fm(wc['sig'])},\ \tau={fm(wc['tau'])}\MPa\ ({st(wc)})\Rightarrow\resultado{{{pct(wc['u'])}}}
\end{{gather*}}
Con 4,5~mm de cateto el uso CIRSOC sería {pct(u45)}: el filete no gobierna. Metal base de G8 en los mismos puntos: {pct(R['G8L_metal']['u'])}.

\textbf{{Pared de la columna que recibe a G8.}} La parte de la fuerza que pasa por el cordón contra la columna (resultante del mismo reparto elástico, normal a la cara de la columna) carga la cara del tubo 50×50×4,8 como una chapa longitudinal de $144{{,}}5\mm$ (CIRSOC 302 8.2.2, $k_p=1$): ${fm(R['G8L_col']['P'])}\kN$ ({st(R['G8L_col'])}) $\Rightarrow$ \resultado{{{pct(R['G8L_col']['u'])}}}.
"""
