"""Visor HOY / PROPUESTA del apoyo deslizante cinta-puente (clip comercial). Uso: construir.py <malla UCP-M .json> <three.min.js r128>
HOY: sólidos del STEP UCP-M (24/12). UPN 140: de la tabla IRAM-IAS (la cinta no está en ese STEP). Clip: esquemático, medidas de la ficha VA 105."""
import json, pathlib, sys
A = pathlib.Path(__file__).resolve().parent
logo = (A.parents[4]/'plantillas/marca/laurus-logo-sin-bajada.svg').read_text(encoding='utf-8'); logo = logo[logo.index('<svg'):]
h = (A/'plantilla.html').read_text(encoding='utf-8')
h = h.replace('/*LOGO*/', logo).replace('/*THREE*/', pathlib.Path(sys.argv[2]).read_text(encoding='utf-8')).replace('/*MALLA*/', pathlib.Path(sys.argv[1]).read_text())
(A/'index.html').write_text(h, encoding='utf-8'); print(len(h))
