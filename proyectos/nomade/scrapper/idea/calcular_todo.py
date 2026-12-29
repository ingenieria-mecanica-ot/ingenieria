"""Calcula todos los casos de un .ideaCon en una sola llamada (cada operacion de la API descuenta de un cupo) y guarda resultados.
Uso: python calcular_todo.py <carpeta de resultados> <archivo.ideaCon> [...]"""
import json, os, sys, time
import servicio; servicio.arrancar()
import api

sal = sys.argv[1]; os.makedirs(sal, exist_ok=True)
for f in sys.argv[2:]:
    n = os.path.splitext(os.path.basename(f))[0]
    try:
        pid = api.abrir(f); k = api.req('GET', f'/projects/{pid}/connections')[0]['id']; C = f'/projects/{pid}/connections/{k}'
        LE = [(l['id'], l['name']) for l in api.req('GET', C + '/load-effects')]; t = time.time()
        s = api.req('POST', C + '/calculate', t=7000); v = api.req('POST', f'/projects/{pid}/connections/results', [k], t=900)[0]
        json.dump(dict(LE=LE, s=s, v=v), open(os.path.join(sal, n + '.json'), 'w', encoding='utf-8'), ensure_ascii=False)
        api.guardar(pid, f); nm = dict(map(tuple, LE)); print('##', n, len(LE), 'casos', round(time.time() - t), 's')
        for x in s['resultSummary']: print('  ', x['name'], x['checkValue'], x['checkStatus'], nm.get(x['loadCaseId'], ''), str(x['unityCheckMessage'])[:120])
        for c in ('checkResWeld', 'checkResBolt'):
            print('  ', c, [(x['name'], str((x.get('items') or [''])[0])[:60], round(x['unityCheck'], 1), nm.get(x['loadCaseId'])) for x in sorted((x for x in v[c] if not isinstance(x['unityCheck'], str)), key=lambda x: -(x['unityCheck'] or 0))[:4]], 'sin uso:', [(x['name'], x['items']) for x in v[c] if isinstance(x['unityCheck'], str)])
        api.cerrar(pid)
    except Exception as e: print('##', n, 'ERROR', type(e).__name__, str(e)[:300])
    sys.stdout.flush()
print('FIN', flush=True)
