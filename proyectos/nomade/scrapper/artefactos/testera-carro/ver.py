import planos as q, sys, subprocess
CSS=open('plano.css').read()
h='<meta charset=utf-8><style>:root{--ink:#1d2329;--muted:#5d6670;--line:#d8dcd9;--panel:#fff;--accent:#0a6836;--piece:#d85a30}body{width:1180px;background:#fff;font-family:sans-serif}svg{width:100%;display:block}'+CSS+'</style>'+q.conjunto()+q.eje()+'<div style="display:grid;grid-template-columns:1fr 1fr">'+q.rueda()+q.caja()+q.tapas()+'</div>'
open(sys.argv[1]+'/pl.html','w').write(h)
