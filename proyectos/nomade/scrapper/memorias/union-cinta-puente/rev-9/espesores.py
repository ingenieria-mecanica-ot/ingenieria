"""Espesores de las chapas del deslizante (fuente única para calc.py y clip.py): asiento 150 × 200, chapa vertical 200 × 80."""
import os
PULG = {6.35: '¼″', 7.94: '5/16″', 9.525: '⅜″', 12.7: '½″', 19.05: '¾″'}
TAS = float(os.environ.get("TAS", 12.7))     # asiento del deslizante
TCV = float(os.environ.get("TCV", 9.525))     # chapa vertical del deslizante
