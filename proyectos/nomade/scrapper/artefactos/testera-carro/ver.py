"""Hoja de prueba con todos los planos: python3 ver.py <carpeta>"""
import planos as q, sys
CSS = open('plano.css').read(); g = sys.argv[2:] or q.LAM
open(sys.argv[1] + '/pl.html', 'w').write('<meta charset=utf-8><style>:root{--ink:#1d2329;--muted:#5d6670;--line:#d8dcd9;--panel:#fff;--accent:#0a6836;--piece:#d85a30}body{width:1100px;background:#fff;font-family:sans-serif}svg{max-width:100%;display:block;border-bottom:1px solid #ccc}' + CSS + '</style>' + ''.join(f'<div class=plano>{q.LAM[k]()}</div>' for k in g))
