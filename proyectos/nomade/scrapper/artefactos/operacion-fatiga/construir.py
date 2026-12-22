"""Arma index.html desde plantilla.html con la traza del simulador y las tensiones de RISA V22 (datos en operacion/ciclos/)."""
import json
from pathlib import Path
A=Path(__file__).parent; C=A.parents[1]/'operacion/ciclos'
tz=json.load(open(C/'traza_3000t.json')); ev=[e[:4]+[e[6]] for e in tz['ev']]
fin=next(i for i,e in enumerate(ev) if e[1]=='return'); ev=ev[:fin+1]; pil=[p for p in tz['pil'] if p[0]<=ev[-1][0]]      # un vaciado completo de la pila
N=dict(M640='larguero inferior 120×120, centro (M640)',M431='riel HEB 120, a la derecha del centro (M431)',M450='montante 50×50, centro (M450)',M402='diagonal 80×80, a la izquierda del centro (M402)')
b=json.load(open(C/'barras.json')); bar={m:dict(n=N[m],con=b[m]['con'],sin=b[m]['sin']) for m in N}
logo=(A.parents[4]/'plantillas/marca/laurus-logo-sin-bajada.svg').read_text(); logo=logo[logo.index('<svg'):]
h=(A/'plantilla.html').read_text()
for k,v in dict(__LOGO__=logo,__EV__=json.dumps(ev,separators=(',',':')),__BAR__=json.dumps(bar,ensure_ascii=False),__PIL__=json.dumps(pil,separators=(',',':')),__NTR__='48',__NRT__='72',__NCOMP__='24',__IDAS__='2,6 × 10⁴',__NA__='5,2 × 10⁴').items(): h=h.replace(k,v)
(A/'index.html').write_text(h); print(len(h),len(ev))
