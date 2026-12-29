"""Compara la geometria de cada modelo armado contra el de noviembre: placas de cada barra, chapas, cordones y bulones.
Uso: python comparar.py <carpeta de trabajo> <carpeta de armados> <modelo> [...]"""
import json, os, re, sys
import servicio; servicio.arrancar()
import api

W, SAL = sys.argv[1:3]; IDX = {i[0]: i[2] for i in json.load(open(os.path.join(W, 'indice_abs.json')))}


def leer(f):
    p = api.abrir(f); C = f"/projects/{p}/connections/{api.req('GET', f'/projects/{p}/connections')[0]['id']}"
    t = api.req('GET', C + '/export-iom', raw=True).decode('utf-8-sig'); api.cerrar(p)
    q = lambda k, s: (re.search(f'<{k}>(.*?)</{k}>', s, re.S) or [0, ''])[1]
    caja = lambda s: tuple(round((max(v) - min(v)) * 1e3, 1) for v in ([float(x) for x in re.findall(f'<{c}>(.*?)</{c}>', q('Outline', s))] or [0] for c in 'XY'))
    B = {}
    for b in re.findall(r'<BeamData>.*?</BeamData>', t, re.S): B[q('Name', b)] = sorted((caja(x) for x in re.findall(r'<PlateData>.*?</PlateData>', b, re.S)), reverse=True)
    r = re.sub(r'<BeamData>.*?</BeamData>', '', t, flags=re.S)
    P = {q('Name', x): (round(float(q('Thickness', x)) * 1e3, 2), caja(x)) for x in re.findall(r'<PlateData>.*?</PlateData>', r, re.S)}
    S = [(q('Name', x), round(float(q('Thickness', x)) * 1e3, 1), q('WeldType', x)) for x in re.findall(r'<WeldData>.*?</WeldData>', t, re.S)]
    G = [(q('BoltAssembly', x)[:0], x.count('<Point3D>')) for x in re.findall(r'<BoltGrid>.*?</BoltGrid>', t, re.S)]
    return B, P, S, G


for n in sys.argv[3:]:
    a, b = leer(IDX[n + '__1']), leer(os.path.join(SAL, n + ' - V23.ideaCon')); print('##', n)
    for k in a[0]:
        if a[0][k] != b[0].get(k) and (len(a[0][k]) != len(b[0].get(k, [])) or max(abs(x - y) for u, v in zip(a[0][k], b[0][k]) for x, y in zip(u, v)) > 1): print('  barra', k, len(a[0][k]), len(b[0].get(k, [])), a[0][k][:3], b[0].get(k, [])[:3])
    for k in a[1]:
        if a[1][k] != b[1].get(k): print('  chapa', k, a[1][k], b[1].get(k))
    print('  cordones', len(a[2]), len(b[2]), 'suma', sum(s[1] for s in a[2]), sum(s[1] for s in b[2]), [s for s in a[2] if s[0] not in {x[0] for x in b[2]}][:6], '| bulones', [g[1] for g in a[3]], [g[1] for g in b[3]])
