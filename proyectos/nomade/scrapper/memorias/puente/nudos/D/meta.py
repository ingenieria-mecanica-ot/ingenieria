"""Textos del nudo NS-4 para lib/memnudo.py."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from meta_simple import *

TIPO = 'D'
TITULO = 'Nudo NS-4: montante contra la diagonal Pratt (IDEA «Cruce Pratt-Montante»): resistencia y fatiga'
CORTO = 'Nudo NS-4'
ARCHIVO = 'memoria-nudo-NS-4'
OBJETO = r"""Se verifica a resistencia estática y a fatiga el nudo NS-4 del puente recuperador: extremo inferior del montante 50$\times$50, soldado con filete perimetral sobre la cara superior de la diagonal Pratt 80$\times$80 que pasa por el nudo, donde se cruzan las dos diagonales: la otra se interrumpe y se suelda a ambos lados de la pasante (nudo en X). La tensión de la pasante sale de la estación del modelo en el nudo (barra física).

\begin{itemize}[nosep]
\item \textbf{Modos de falla:} filete de la barra (AISC 360-22 K5 o método elástico), pared o alma que recibe la barra, y fatiga del filete.
\item \textbf{Fuera del alcance:} la tensión de las barras en su tramo y en su extremo soldado (memoria de barras del puente, detalles 347 y 348).
\item \textbf{Barra pasante:} cuando el modelo no la distingue (cuatro barras en el nudo), se evalúan las dos asignaciones posibles y se informa la peor.
\end{itemize}
"""
CUBO = 500
