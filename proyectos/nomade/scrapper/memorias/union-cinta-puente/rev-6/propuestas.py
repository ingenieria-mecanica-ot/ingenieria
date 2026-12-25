"""Asiento volado de los postes deslizantes M646 y M647: verificación del CAD vigente (1/4") y alternativas de espesor para la sección «Propuestas»."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'planos/nervios'))
import asiento_media as A
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / '_cargas-v19'))
from memlib import fm
P, U0 = 'M646', None
E = {t: max((A.uso(p, t) for p in ('M646', 'M647')), key=lambda z: z[0]) for t in (6.35, 9.525, 12.7, 15.875)}
OTROS = max(A.uso(p, 6.35)[0] for p in next(iter(A.IF.values())) if p not in ('M306', 'M308', 'M646', 'M647'))
U0, S0, R0 = E[6.35]
FILA_DCR = r"\textbf{Asiento ¼″: fatiga del voladizo en los postes M646 y M647} & \textbf{" + fm(U0, 2) + r"} & \nobox\\" + "\n" + r"Asiento ¼″: fatiga del voladizo en los otros deslizantes & " + fm(OTROS, 2) + r" & \okbox\\"
CUERPO = (r"\chequeo{Asiento ¼″: fatiga del voladizo en los postes M646 y M647}{caso I / 1,5}{" + fm(S0, 1) + r" MPa}{" + fm(S0 / U0, 1) + r" MPa}{" + fm(U0, 2) + r"}{\nobox}" + "\n"
  + r"\paso{Momento en el voladizo}{El asiento trabaja en voladizo desde la cara del poste hasta el eje del bulón, a 28 mm. Lo cargan la tracción del bulón $T$ y la fuerza transversal $H$ a 14 mm sobre el asiento.}{\par\vspace{2pt}\hspace*{1.2em}$\displaystyle\begin{aligned}M &= T\cdot28 + H\left(14+\tfrac t2\right),\qquad b = 76\,\mathrm{mm},\quad t = 6{,}35\,\mathrm{mm}\end{aligned}$\par\vspace{2pt}}{CAD; RISA-3D V19\_V2}" + "\n"
  + r"\paso{Tensión máxima y admisible a fatiga}{Entre las 7 posiciones del carro, con las cargas de servicio. La admisible sale de la curva K4, según la relación entre la tensión mínima y la máxima.}{\par\vspace{2pt}\hspace*{1.2em}$\displaystyle\begin{aligned}\sigma &= \frac{M}{b\,t^2/6} = \boxed{" + fm(S0, 1) + r"\,\mathrm{MPa}},\qquad \sigma_D = " + fm(S0 / U0, 1) + r"\,\mathrm{MPa},\qquad U = \boxed{" + fm(U0, 2) + r"}\end{aligned}$\par\vspace{2pt}}{ISO 5049-1 §7 y t.~21}" + "\n"
  + r"\par A resistencia el voladizo queda en " + fm(R0, 2) + r" (AISC 360-22 F11.1). En los otros deslizantes el uso máximo a fatiga es " + fm(OTROS, 2) + r". La solución para M646 y M647 está en la sección~\ref{sec:prop}." + "\n")
_f = lambda n, c, t: f"{n} & {c} & {fm(E[t][0], 2)} & {fm(E[t][2], 2)} & {'Verifica' if E[t][0] <= 1 else 'No verifica'}\\\\"
SECCION = r"""
\section{Propuestas}\label{sec:prop}
Las secciones anteriores verifican las piezas del CAD vigente. Esta sección reúne los cambios que se proponen; ninguno está aplicado.
\subsection*{Asiento de los postes M646 y M647: más espesor}
Son los dos únicos asientos que no verifican. El asiento es una pieza de la cinta: el puente no cambia.
\begin{center}\small\begin{tabular}{@{}p{2.8cm}p{4.6cm}ccl@{}}\toprule Alternativa & Asiento & Fatiga & Resistencia & Estado\\\midrule
""" + '\n'.join([_f('HOY', '6,35 (¼″)', 6.35), _f('A (recomendada)', '12,7 (½″)', 12.7), _f('B', '15,88 (⅝″)', 15.875), _f('---', '9,53 (⅜″)', 9.525)]) + r"""
\bottomrule\end{tabular}\end{center}
Se recomienda la alternativa A, que usa la misma chapa de ½″ que los apoyos fijos. El poste se corta 6,35~mm más corto, para mantener el nivel de la cinta, y el bulón pasa de M20×70 a M20×75. La B deja más margen, con un espesor más en el taller. Un nervio bajo el asiento no se recomienda: choca con la arandela del bulón. Plano SCR-NR-05.
"""
if __name__ == '__main__': print(E, OTROS)
