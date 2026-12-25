import hashlib,re,os
os.chdir(os.path.dirname(os.path.abspath(__file__)))  # versión en la URL: evita que el navegador muestre páginas viejas
h=lambda f: hashlib.sha256(open(f,'rb').read()).hexdigest()[:8]
p='paginas/vias.html'; s=open(p,encoding='utf-8').read()
s=re.sub(r"EXT=\{[^}]*\}","EXT={"+",".join(f"{k}:'{f}?v={h('paginas/'+f)}'" for k,f in [('sujecion','sujecion.html'),('garras','garras.html'),('tope','tope.html'),('via','via-apoyo.html')])+"}",s,count=1)
open(p,'w',encoding='utf-8').write(s)
p='index.html'; t=open(p,encoding='utf-8').read()
t=re.sub(r'paginas/vias\.html(\?v=[0-9a-f]+)?',f'paginas/vias.html?v={h("paginas/vias.html")}',t); open(p,'w',encoding='utf-8').write(t)
print('ok')
