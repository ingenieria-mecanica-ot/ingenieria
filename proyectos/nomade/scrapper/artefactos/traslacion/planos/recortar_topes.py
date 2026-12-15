"""Recorta las vistas del plano A3 de los topes ⅝″ (memorias/topes-barra-rodadura/rev-2/plano.py) en PNG para el artefacto.
Cajas en mm en coordenadas del tikz del plano (origen abajo a la izquierda)."""
import subprocess, shutil
from pathlib import Path
from PIL import Image
H = Path(__file__).resolve().parent
SRC = H.parents[2] / 'memorias/topes-barra-rodadura/rev-2/plano-topes-barra.pdf'
shutil.copy(SRC, H / SRC.name)
subprocess.run(['pdftoppm', '-r', '200', '-png', '-singlefile', str(SRC), str(H / '_hoja')], check=True)
im = Image.open(H / '_hoja.png'); W, Hh = im.size; k = W / 420.0  # A3 apaisada 420 x 297 mm
OX, OY = 9.2, 11.8  # origen del tikz en la hoja (mm), mismo molde que el plano de la sujeción
CAJAS = dict(corte=(3, 158, 183, 275), planta=(184, 140, 378, 250), pieza=(0, 45, 275, 110), ubicacion=(0, 2, 245, 44), arranque=(10, 116, 277, 154.5))
for n, (x0, y0, x1, y1) in CAJAS.items():
    im.crop((int((x0 + OX) * k), int(Hh - (y1 + OY) * k), int((x1 + OX) * k), int(Hh - (y0 + OY) * k))).save(H / f'topes-58-{n}.png', optimize=True)
im.resize((W // 2, Hh // 2)).save(H / 'topes-58-general.png', optimize=True)
(H / '_hoja.png').unlink()
print('ok', W, Hh)
