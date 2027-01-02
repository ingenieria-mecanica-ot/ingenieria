"""Une las capturas HOY y PROPUESTA de cada agarre en una sola imagen."""
from PIL import Image, ImageDraw, ImageFont
S = r'C:\ingenieria\agarres-redler-20261230\salida' + '\\'; F = ImageFont.truetype('arialbd.ttf', 44)
for k in ('inferior', 'superior'):
    W = Image.new('RGB', (2400, 1800), 'white'); d = ImageDraw.Draw(W)
    for i, h in enumerate(('HOY', 'PROPUESTA')):
        for j, n in enumerate(('dentro', 'lado')):
            im = Image.open(f'{S}{h}-{k}-{n}.png').convert('RGB'); im.thumbnail((1190, 830)); W.paste(im, (i * 1200 + 5, 60 + j * 870))
        d.text((i * 1200 + 20, 8), f'{h} · agarre {k}', fill='black', font=F)
    W.save(f'{S}comparacion-{k}.png')
