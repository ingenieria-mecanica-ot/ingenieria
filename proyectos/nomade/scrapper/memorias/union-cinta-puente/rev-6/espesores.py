"""Espesores y bordes de las piezas del deslizante (fuente única para calc.py, grapa.py y aisc_union.py).
Medidas de los DXF cotizados (Proveedor, cotización 5319 del 14/12/2026): asiento 150 × 200, suplemento 63,5 × 80,
grapa 80 × 64, chapa vertical 200 × 80."""
import os
PULG = {6.35: '¼″', 7.94: '5/16″', 9.525: '⅜″', 12.7: '½″', 19.05: '¾″'}
TAS = float(os.environ.get("TAS", 6.35))     # asiento del deslizante
TCV = float(os.environ.get("TCV", 9.525))     # chapa vertical del deslizante
XE, XS0 = 100.0, 36.5                        # canto exterior del asiento, la grapa y el suplemento; canto interior del suplemento
