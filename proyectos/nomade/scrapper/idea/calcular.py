"""Calcula caso por caso un .ideaCon y guarda los resultados. Retoma donde quedo.
Uso: python calcular.py <archivo.ideaCon> <resultados.json>"""
import json, os, sys, time
import api

f, sal = sys.argv[1:3]
R = json.load(open(sal, encoding='utf-8')) if os.path.exists(sal) else {}
num = lambda u: u if isinstance(u, (int, float)) else None            # IDEA devuelve 'NaN' en cordones sin calculo
pid = api.abrir(f); k = api.req('GET', f'/projects/{pid}/connections')[0]['id']; C = f'/projects/{pid}/connections/{k}'
for l in api.req('GET', C + '/load-effects'):
    if l['name'] in R: continue
    t = time.time(); s = api.req('POST', f"{C}/calculate?loadEffectIds={l['id']}", t=600)
    v = api.req('POST', f'/projects/{pid}/connections/results', [k], t=600)[0]
    lista = lambda c: (lambda q: list(q.values()) if isinstance(q, dict) else q or [])(v.get(c))
    R[l['name']] = dict(
        resumen=[(x['name'], x['checkValue'], x['checkStatus'], x['unityCheckMessage']) for x in s['resultSummary']],
        placas=[(x['name'], x.get('maxStress'), x.get('maxStrain'), x['checkStatus']) for x in lista('checkResPlate')],
        soldaduras=[(x['name'], x['id'], num(x['unityCheck']), x['checkStatus']) for x in lista('checkResWeld')],
        bulones=[{c: x.get(c) for c in x if not isinstance(x[c], (dict, list))} for x in lista('checkResBolt')], seg=round(time.time() - t))
    with open(sal + '.tmp', 'w', encoding='utf-8') as h: json.dump(R, h, ensure_ascii=False)
    os.replace(sal + '.tmp', sal)
    print(l['name'], [str(x[1])[:5] + ('' if x[2] else '!') for x in R[l['name']]['resumen']], R[l['name']]['seg'], flush=True)
api.cerrar(pid)
