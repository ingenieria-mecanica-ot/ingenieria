"""Textos del nudo NS-3 para lib/memnudo.py."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from meta_simple import *

TIPO = 'C'
TITULO = 'Nudo NS-3: montante contra el riel HEB (IDEA «Montante-HEB»): resistencia y fatiga'
CORTO = 'Nudo NS-3'
ARCHIVO = 'memoria-nudo-NS-3'
OBJETO = r"""Se verifica a resistencia estática y a fatiga el nudo NS-3 del puente recuperador: extremo superior del montante 50$\times$50, soldado con filete perimetral bajo el ala inferior del riel HEB 120, en línea con el alma. En el modelo estructural el riel pasa por el nudo como barra física.

\begin{itemize}[nosep]
\item \textbf{Modos de falla:} filete de la barra (AISC 360-22 K5 o método elástico), pared o alma que recibe la barra, y fatiga del filete.
\item \textbf{Fuera del alcance:} la tensión de las barras en su tramo y en su extremo soldado (memoria de barras del puente, detalles 347 y 348).
\item \textbf{Barra pasante:} cuando el modelo no la distingue (cuatro barras en el nudo), se evalúan las dos asignaciones posibles y se informa la peor.
\end{itemize}
"""
CUBO = 500
