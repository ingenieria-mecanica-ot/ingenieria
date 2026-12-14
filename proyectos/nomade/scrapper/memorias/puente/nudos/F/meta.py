"""Textos del nudo tipo F para lib/memnudo.py."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from meta_simple import *

TIPO = 'F'
TITULO = 'Nudo F: cruce de las cruces verticales 50: resistencia y fatiga'
CORTO = 'Nudo F, cruce de cruces verticales'
ARCHIVO = 'memoria-nudo-F'
OBJETO = r"""Se verifica a resistencia estática y a fatiga el nudo tipo F del puente recuperador: cruce de las dos cruces verticales 50$\times$50 de los marcos transversales; una pasa y la otra se interrumpe y se suelda a ambos lados (nudo en X).

\begin{itemize}[nosep]
\item \textbf{Modos de falla:} filete de la barra (AISC 360-22 K5 o método elástico), pared o alma que recibe la barra, y fatiga del filete.
\item \textbf{Fuera del alcance:} la tensión de las barras en su tramo y en su extremo soldado (memoria de barras del puente, detalles 347 y 348).
\item \textbf{Barra pasante:} cuando el modelo no la distingue (cuatro barras en el nudo), se evalúan las dos asignaciones posibles y se informa la peor.
\end{itemize}
"""
CUBO = 500
