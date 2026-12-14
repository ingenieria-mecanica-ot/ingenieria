"""Textos del nudo tipo E para lib/memnudo.py."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from meta_simple import *

TIPO = 'E'
TITULO = 'Nudo E: cruce de las cruces horizontales: resistencia y fatiga'
CORTO = 'Nudo E, cruce de cruces horizontales'
ARCHIVO = 'memoria-nudo-E'
OBJETO = r"""Se verifica a resistencia estática y a fatiga el nudo tipo E del puente recuperador: cruce de las dos cruces horizontales 50$\times$50 en el eje del puente; una pasa y la otra se interrumpe y se suelda a ambos lados (nudo en X).

\begin{itemize}[nosep]
\item \textbf{Modos de falla:} filete de la barra (AISC 360-22 K5 o método elástico), pared o alma que recibe la barra, y fatiga del filete.
\item \textbf{Fuera del alcance:} la tensión de las barras en su tramo y en su extremo soldado (memoria de barras del puente, detalles 347 y 348).
\item \textbf{Barra pasante:} cuando el modelo no la distingue (cuatro barras en el nudo), se evalúan las dos asignaciones posibles y se informa la peor.
\end{itemize}
"""
CUBO = 500
