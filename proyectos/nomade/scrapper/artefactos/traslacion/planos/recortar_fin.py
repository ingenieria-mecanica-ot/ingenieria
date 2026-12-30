"""Copia los planos de los topes de fin de vía (puente y carro) y recorta sus vistas en PNG para el artefacto.
Cajas en fracción de la hoja (x0, y0, x1, y1)."""
import subprocess, shutil
from pathlib import Path
from PIL import Image, ImageChops
H = Path(__file__).resolve().parent
M = H.parents[2] / 'memorias'
def vista(src, pag, caja, out, dpi=130):
    subprocess.run(['pdftoppm', '-r', str(dpi), '-f', str(pag), '-l', str(pag), '-png', '-singlefile', str(src), str(H / '_hoja')], check=True)
    im = Image.open(H / '_hoja.png').convert('RGB'); W, h = im.size
    im = im.crop((int(caja[0] * W), int(caja[1] * h), int(caja[2] * W), int(caja[3] * h)))
    b = ImageChops.difference(im, Image.new('RGB', im.size, 'white')).getbbox()
    im = im.crop((max(b[0] - 15, 0), max(b[1] - 15, 0), min(b[2] + 15, im.size[0]), min(b[3] + 15, im.size[1])))
    im.save(H / out, optimize=True); (H / '_hoja.png').unlink(); print(out, im.size)
PV = M / 'topes-fin-via-puente/rev-4/plano-tope-fin-via-puente.pdf'
PC = M / 'tope-fin-carro/rev-1/plano-tope-fin-carro.pdf'
for p in (PV, PC): shutil.copy(p, H / p.name)
vista(PV, 1, (.03, .13, .975, .60), 'tope-puente-plano.png')
vista(PC, 1, (.03, .03, .962, .69), 'tope-carro-plano.png')
vista(M / 'tope-fin-carro/rev-1/memoria-tope-fin-carro.pdf', 4, (.05, .465, .95, .873), 'tope-carro-vista.png', 200)
