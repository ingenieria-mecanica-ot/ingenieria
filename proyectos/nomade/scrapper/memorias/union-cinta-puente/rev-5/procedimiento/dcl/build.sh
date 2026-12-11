#!/bin/sh
# Compila dcl.tex y exporta una PNG por figura (200 dpi, paleta de 64 colores) para el artefacto. Uso: sh build.sh
cd "$(dirname "$0")" && pdflatex -interaction=nonstopmode -halt-on-error dcl.tex >/dev/null && rm -f dcl.aux dcl.log &&
for i in 1 2 3 4 5 6; do pdftoppm -png -r 200 -f $i -l $i -singlefile dcl.pdf dcl-$i; done &&
python3 -c "from PIL import Image
for i in range(1,7): Image.open(f'dcl-{i}.png').convert('P',palette=Image.ADAPTIVE,colors=64).save(f'dcl-{i}.png',optimize=True)"
