"""Recorta las vistas del plano A3 de la tope-grapa (memorias/sujecion-barra-carro/rev-0/plano.py) en PNG para el artefacto.
Cajas en mm de la hoja (400 x 277, origen abajo a la izquierda, como en el tikz del plano)."""
import subprocess, shutil
from pathlib import Path
from PIL import Image
H = Path(__file__).resolve().parent
SRC = H.parents[2] / 'memorias/sujecion-barra-carro/rev-0/plano-sujecion-barra-carro.pdf'
shutil.copy(SRC, H / SRC.name)
DPI = 200
subprocess.run(['pdftoppm', '-r', str(DPI), '-png', '-singlefile', str(SRC), str(H / '_hoja')], check=True)
im = Image.open(H / '_hoja.png'); W, Hh = im.size; k = W / 400.0
CAJAS = dict(corte=(2, 150, 140, 275), conjunto=(135, 155, 398, 275), chapa=(8, 105, 235, 152),
             barra=(8, 52, 235, 102), ubicacion=(8, 2, 250, 50))
for n, (x0, y0, x1, y1) in CAJAS.items():
    im.crop((int(x0 * k), int(Hh - y1 * k), int(x1 * k), int(Hh - y0 * k))).save(H / f'sujecion-{n}.png', optimize=True)
im.resize((W // 2, Hh // 2)).save(H / 'sujecion-general.png', optimize=True)
(H / '_hoja.png').unlink()
print('ok', W, Hh)
