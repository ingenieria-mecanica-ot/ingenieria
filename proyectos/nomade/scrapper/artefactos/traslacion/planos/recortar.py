"""Recorta las vistas del plano A3 de la tope-grapa (memorias/sujecion-barra-carro/rev-0/plano.py) en PNG para el artefacto.
Cajas en mm en coordenadas del tikz del plano (origen abajo a la izquierda)."""
import subprocess, shutil
from pathlib import Path
from PIL import Image
H = Path(__file__).resolve().parent
SRC = H.parents[2] / 'memorias/sujecion-barra-carro/rev-0/plano-sujecion-barra-carro.pdf'
shutil.copy(SRC, H / SRC.name)
DPI = 200
subprocess.run(['pdftoppm', '-r', str(DPI), '-png', '-singlefile', str(SRC), str(H / '_hoja')], check=True)
im = Image.open(H / '_hoja.png'); W, Hh = im.size; k = W / 420.0  # A3 apaisada 420 x 297 mm
OX, OY = 9.2, 11.8  # origen del tikz en la hoja (mm), medido con pdftotext -bbox
CAJAS = dict(corte=(-3, 156, 155, 272), conjunto=(158, 166, 398, 262), chapa=(-3, 98, 205, 147),
             barra=(-3, 43, 240, 97), ubicacion=(-3, -3, 240, 41))
for n, (x0, y0, x1, y1) in CAJAS.items():
    im.crop((int((x0 + OX) * k), int(Hh - (y1 + OY) * k), int((x1 + OX) * k), int(Hh - (y0 + OY) * k))).save(H / f'sujecion-{n}.png', optimize=True)
im.resize((W // 2, Hh // 2)).save(H / 'sujecion-general.png', optimize=True)
(H / '_hoja.png').unlink()
print('ok', W, Hh)
