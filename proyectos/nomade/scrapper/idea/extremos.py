"""Distancia del nudo a la punta de cada tubo, sobre su eje (mm): minimo y maximo entre sus caras.
Uso: python extremos.py <carpeta de trabajo> <carpeta de armados> <modelo> [...]"""
import json, os, re, sys
import servicio; servicio.arrancar()
import api

q = lambda k, s: (re.search(f'<{k}>(.*?)</{k}>', s, re.S) or [0, ''])[1]
v = lambda s: [float(q(c, s)) for c in 'XYZ']


def punta(t, ms):
    o = {}
    for b in re.findall(r'<BeamData>.*?</BeamData>', t, re.S):
        m = ms.get(q('Name', b)); mi = []
        if not m or m['isContinuous']: continue
        a = [m['position']['axisX'][c] for c in 'xyz']
        for p in re.findall(r'<PlateData>.*?</PlateData>', b, re.S):
            O, x, y = v(q('Origin', p)), v(q('AxisX', p)), v(q('AxisY', p))
            P = [(float(i), float(j)) for i, j in re.findall(r'<X>(.*?)</X>\s*<Y>(.*?)</Y>', q('Outline', p))]
            if P: mi.append(round(min(sum(a[i] * (O[i] + u * x[i] + w * y[i]) for i in range(3)) for u, w in P) * 1e3, 1))
        o[m['name']] = (min(mi), max(mi)) if mi else b[:0] + 'sin contorno'
    return o


if __name__ == '__main__':
    W, SAL = sys.argv[1:3]; D = json.load(open(os.path.join(W, 'origen.json')))
    for n in sys.argv[3:]:
        ms = {m['name']: m for m in D[n + '__1']['m']}; print(n); print('  nov', punta(open(os.path.join(W, 'iom', n + '__1.xml'), encoding='utf-8-sig').read(), ms))
        p = api.abrir(os.path.join(SAL, n + ' - V23.ideaCon')); c = api.req('GET', f'/projects/{p}/connections')[0]['id']
        print('  v23', punta(api.req('GET', f'/projects/{p}/connections/{c}/export-iom', raw=True).decode('utf-8-sig'), ms)); api.cerrar(p)
