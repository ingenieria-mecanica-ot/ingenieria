"""Arma desde cero los modelos de IDEA StatiCa de los nudos del carro con los datos de spec_carro.py.
Los materiales IRAM y el tubo 80x80 salen de un modelo del puente ya armado (la API no crea materiales propios). Cada modelo se hace en dos pasos: barras y un caso de prueba por la API;
exportar a IOM, poner ahi todos los casos (la API descuenta de un cupo por operacion) e importar; despues placas, cortes y cordones.
Uso: python armar_carro.py <carpeta de trabajo> <carpeta de datos> <carpeta de salida> <NC-xx> [...]"""
import json, os, re, sys, traceback
W, DAT, SAL = sys.argv[1:4]; QUIEN = sys.argv[4:]; sys.argv = [sys.argv[0], W, os.path.join(DAT, 'cargas'), SAL]
import servicio; servicio.arrancar()
import api, armar, bridas, cordones
X = 'xyz'; DONANTE = lambda g: os.path.join(W, 'V23n', ('Base refuerzo' if g.get('placas') else 'Extremo superior') + ' - V23.ideaCon'); PL = json.load(open(os.path.join(W, 'plantillas_ops.json')))
e = lambda v: dict(zip(X, v)); cruz = armar.cruz


def barra(w, sec, primera):
    x, y = w['x'], w['y']; z = cruz(x, y); ex = sum(a * b for a, b in zip(w['origen'], x))           # la API ignora el origen si offsetEx es 0; la carga actua en ese origen
    ey, ez = w.get('corre', (0., 0.)); O = [o + ey * b + ez * c for o, b, c in zip(w['origen'], y, z)]
    return dict(name=w['barra'], crossSectionId=sec[w['B']], isContinuous=w['continua'], connectedBy='begin', mirrorY=False, mirrorZ=False, isBearing=primera, active=True,
                position=dict(definedBy='lcs', origin=e(O), axisX=e(x), axisY=e(y), axisZ=e(z), betaDirection=0., gamaPitch=0., alphaRotation=0., offsetEx=0. if w['continua'] else ex, offsetEy=ey, offsetEz=ez, align='none'), model=dict(modelTypeEnum='loadedInXYZ', forcesIn='node', x=0.))


def poner(C, kind, q):
    r = api.req('POST', f'{C}/operations/{kind}', q)
    if not r['addedWithoutIssues']: print('   AVISO', kind, q.get('name'), str(r['issues'])[:200])
    return r['operation']['id']


def corte(C, nombre, barra, por, cateto=0, **k):
    q = json.loads(json.dumps(PL['cut'][0])); q.pop('id'); wd = dict(q['websWeld'], size=cateto / 1e3 * api.GARG, type='filletFront'); q.update(name=nombre, member=dict(kind='member', memberId=barra), cutBy=por, websWeld=wd, flangesWeld=dict(wd), **k)
    return poner(C, 'cut', q)


def detalles(P, C, g, I, chs, pco):
    """Placas de extremo, cordones, bases soldadas a la testera, contacto y bulones (g: placas, tapas, cordones, grupos)."""
    f = lambda o: ('m', I[o]['id']) if o in I else ('o', chs[o]); aw = pco['weld']['materialId']
    for m, pl in g['tapas'].items(): corte(C, f'Tapa {m}', I[m]['id'], dict(kind='plateOfOperation', operationId=chs[pl], plateSubIndex=1), 10 if m == 'Redler' else g.get('w_tapa', 5), cuttingMethod='boundingBox', extendMember=False)
    for m, pl, h in g.get('ranuras', []): corte(C, f'Ranura {m}/{pl}', I[m]['id'], dict(kind='plateOfOperation', operationId=chs[pl], plateSubIndex=1), h, cuttingMethod='surface', extendMember=False)
    for a, b, h in g['cordones']: bridas.cordon(C, f'W {a}/{b}', chs[a], f(b), h, pco)
    for c in g['placas']:
        if not c.get('aporte'): continue
        for k in range(1, 5):                                                # el indice de borde se cuenta entre los que pueden tocar la pared elegida: la base da 4 sobre el ala; el diafragma, 1 por pared
            for cara in ((1, 2, 3, 4, 0) if c['aporte'] == 'filletFront' else (k - 1,)):
                q = json.loads(json.dumps(pco)); q.pop('id', None); n = f"W {c['nombre']}/Testera {k}"; q.update(name=n, placement='edgeToSurface', firstMemberOrPlate=dict(operationId=chs[c['nombre']], plateSubIndex=1), firstPlateEdgeIndex=[k if c['aporte'] == 'filletFront' else 1], secondMemberOrPlate=dict(memberId=I['Testera']['id'], plateSubIndex=cara), secondPlateEdgeIndex=1)
                q['weld'].update(size=.005 * api.GARG, type=c['aporte']); q.update({'id': bridas.ids[n]} if n in bridas.ids else {}); r = api.req('PUT' if 'id' in q else 'POST', C + '/operations/weld', q); bridas.ids[n] = r['operation']['id']
                if r['addedWithoutIssues']: print('   ', n, 'cara', cara, 'ok'); break
            else: print('   ', n, 'SIN CORDON', r['issues'])
    for a, b in g.get('contactos', []):
        for k, cara in [(k, c) for c in (1, 2, 3, 0) for k in (3, 1, 2, 4)]:   # canto de la placa contra una pared del perfil: se prueba hasta que la API lo acepta
            n = f'Contacto {a}/{b}'; q = json.loads(json.dumps(pco)); q.pop('id', None); q.pop('weld'); q.update(name=n, placement='edgeToSurface', firstMemberOrPlate=dict(operationId=chs[a], plateSubIndex=1), firstPlateEdgeIndex=[k], secondMemberOrPlate=dict(memberId=I[b]['id'], plateSubIndex=cara), secondPlateEdgeIndex=1)
            q.update({'id': bridas.ids[n]} if n in bridas.ids else {}); r = api.req('PUT' if 'id' in q else 'POST', C + '/operations/contact', q); bridas.ids[n] = r['operation']['id']
            if r['addedWithoutIssues']: print('   ', n, 'canto', k, 'pared', cara, 'ok'); break
        else: print('   ', n, 'SIN CONTACTO', r['issues'])
        bridas.ids.pop(n)
    if g['grupos']: ba = api.req('POST', P + '/materials/bolt-assemblies', dict(mprlName=g.get('bulon', '16 A325M')))['id']
    for b in g['grupos']:
        poner(C, 'bolt-grid', dict(name=b['nombre'], active=True, connectedItems=[dict(operationId=chs[p], plateSubIndex=1) for p in b['placas']] + ([dict(memberId=I[b['barra']]['id'], plateSubIndex=b.get('pared', 1))] if 'barra' in b else []), boltAssemblyId=ba, boltShearForceTransfer='tensionShearInteraction', isExploded=True, definedBy='plate',
              geometry=dict(type='orthogonal', shearPlaneInThread=True, rowsGridLayout='regular', userPositions=[dict(x=u + b.get('desde', (.082, .11))[0], y=v + b.get('desde', (.082, .11))[1], gridIndex=0) for u, v in b["pos"]])))


def hacer(nc):
    g = json.load(open(os.path.join(DAT, nc + '.json'), encoding='utf-8')); casos = json.load(open(os.path.join(DAT, 'cargas', nc + '.json'), encoding='utf-8'))
    ms = sorted(g['miembros'], key=lambda w: ('contra' in w) + 2 * ('punta' in w))                      # primero la que pasa, despues las que apoyan, al final las diagonales
    pid = api.abrir(DONANTE(g)); P = f'/projects/{pid}'; viejas = [c['id'] for c in api.req('GET', P + '/connections')]
    PER = P + '/materials/cross-sections/parametric'; q = next(c for c in api.req('GET', P + '/materials/cross-sections') if c['name'].startswith('80x80')); d = json.loads(json.dumps(q['definition']))
    for x, v in zip(d['dimensions'], (.05, .05, .93 * .0032, .93 * .0032)): x['value'] = v
    s50 = api.req('POST', P + '/materials/cross-sections/parametric', dict(d, name='50x50x3.2 (t dis. 2.98)')); sec = {50: s50['id'], 80: next(c['id'] for c in api.req('GET', P + '/materials/cross-sections') if c['id'] and c['name'].startswith('80x80'))}
    te = next((w for w in ms if w['B'] == 'testera'), None)
    if te:
        d = api.req('GET', PER + '/shapes/BoxFl'); d.update(materialName='F-24 (IRAM U500-42)', name='Testera')
        for x in d['dimensions']: x['value'] = te['seccion'][x['name']]
        sec['testera'] = api.req('POST', PER, d)['id']; z = max(p[a]['z'] for c in api.req('GET', f"{P}/materials/cross-sections/{sec['testera']}/geometry")['components'] for p in c['outline'] for a in ('start', 'end') if a in p); te['corre'] = (-te['centro_x'], te['tapa_z'] - z)
    if any(w['B'] == 'upn' for w in ms): sec['upn'] = api.req('POST', P + '/materials/cross-sections', dict(mprlName='UNP140', materialName='F-24 (IRAM U500-42)'))['id']
    if any(w['B'] == 'pasador' for w in ms):
        d = json.loads(json.dumps(q['definition'])); d['materialName'] = 'F-36 (IRAM U500-42)'
        for x, v in zip(d['dimensions'], (.04, .04, .008, .008)): x['value'] = v
        sec['pasador'] = api.req('POST', PER, dict(d, name='Pasador 40'))['id']
    k = api.req('POST', P + '/connections', dict(name=nc)); C = f"{P}/connections/{k['id']}"; [api.req('DELETE', f'{P}/connections/{v}', raw=True) for v in viejas]
    for i, w in enumerate(ms): api.req('POST', C + '/members', barra(w, sec, i == 0))
    M = {m['name']: m for m in api.req('GET', C + '/members')}; cero = dict(n=1000., vy=0., vz=0., mx=0., my=0., mz=0.)
    api.req('POST', C + '/load-effects', dict(name='prueba', active=True, isPercentage=False, memberLoadings=[dict(memberId=M[w['barra']]['id'], position=x[0], sectionLoad=cero) for w in ms for x in w['ends']]))
    pch = json.loads(json.dumps(next(q for q in PL['stiffening-plate'] if q['name'] == 'GUSS4'))); pch['materialId'] = next(m['id'] for m in api.req('GET', P + '/materials/steel') if m['name'].startswith('F-24'))
    for c in g['chapas']: bridas.chapa(C, f"{c['nombre']} {c['ranura']}", c['V'], c['t'], pch)          # aca, porque la importacion solo conserva los aceros en uso
    AC = {m['name'][:4]: m['id'] for m in api.req('GET', P + '/materials/steel')}
    for c in g.get('placas', []): bridas.chapa(C, c['nombre'], c['V'], c['t'], dict(pch, materialId=AC[c['acero']]))
    t = api.req('GET', C + '/export-iom', raw=True).decode('utf-8-sig'); api.cerrar(pid)
    t, espera = armar.cargas_iom(t, list(M.values()), casos); f = os.path.join(W, 'iom', nc + '_carro.xml'); open(f, 'w', encoding='utf-8').write(t)
    pid = api.importar(f); P = f'/projects/{pid}'; pr = api.req('GET', P)['projectInfo']; pr['steelEdition'] = 'AISC_360_22_LRFD'; api.req('PUT', P, pr)
    C = f"{P}/connections/{api.req('GET', P + '/connections')[0]['id']}"; I = {m['name']: m for m in api.req('GET', C + '/members')}; av = []
    def lejos(m, i):                                                       # de una barra continua la API da el origen en su punta: se compara solo a traves del eje
        d = [m['position']['origin'][c] - i['position']['origin'][c] for c in X]; u = [m['position']['axisX'][c] for c in X]; s = sum(p * q for p, q in zip(d, u)) if m['isContinuous'] else 0
        return max([abs(p - s * q) for p, q in zip(d, u)] + [abs(m['position'][a][c] - i['position'][a][c]) for a in ('axisX', 'axisY') for c in X]) + (m['isContinuous'] != i['isContinuous'])
    for n, m in M.items():
        if lejos(m, I[n]) > 1e-5: I[n].update(position=m['position'], isContinuous=m['isContinuous'], connectedBy='begin'); api.req('PUT', C + '/members', I[n]); av.append(n)
    I = {m['name']: m for m in api.req('GET', C + '/members')}; assert max(lejos(M[n], I[n]) for n in M) < 1e-5, 'barras mal puestas'
    le = api.req('GET', C + '/load-effects?isPercentage=false'); nom = {m['id']: n for n, m in I.items()}; peor = 0
    for i, l in enumerate(le):
        for q in l['memberLoadings']: peor = max(peor, max(abs(a - b) for a, b in zip([q['sectionLoad'][c] for c in ('n', 'vy', 'vz', 'mx', 'my', 'mz')], espera[nom[q['memberId']], q['position']][i])))
    mw = (api.req('GET', P + '/materials/welding') or [api.req('POST', P + '/materials/welding', dict(mprlName='E70xx'))])[0]['id']
    pco = json.loads(json.dumps(PL['weld'][0])); pco['weld']['materialId'] = mw; PL['cut'][0]['websWeld'].pop('materialId', None); bridas.ids.clear()
    for w in ms:
        if 'contra' in w: corte(C, f"Corte {w['barra']}", I[w['barra']]['id'], dict(kind='member', memberId=I[w['contra']]['id']), w['filete'], cuttingMethod='surface', extendMember=False)
    pid_ch = {}; chs = {q['name']: q['id'] for q in api.req('GET', C + '/operations/stiffening-plate')}
    for c in g['chapas']:
        pid_ch[c['ranura']] = i = chs[f"{c['nombre']} {c['ranura']}"], c
        for b, h, L in c['apoyos']: bridas.cordon(C, f"W {c['nombre']} {c['ranura']}/{b}", i[0], ('m', I[b]['id']), h, pco)
    for w in ms:
        if 'punta' not in w: continue
        rp = next((r for r in g.get('ranuras', []) if r[0] == w['barra']), None)
        q = json.loads(json.dumps(PL['work-plane'][0])); q.pop('id'); q['name'] = f"Plano {w['barra']}"; q['origin'] = dict(e([v * w['punta'] for v in w['x']]), id=0); q['normalVector'] = e(w['x']); wp = poner(C, 'work-plane', q)
        corte(C, f"Punta {w['barra']}", I[w['barra']]['id'], dict(kind='workPlane', operationId=wp), cuttingMethod='boundingBox', extendMember=True)
        if rp: continue                                                    # su ranura se hace abajo, en la placa propia
        i, c = pid_ch[w['barra']]; corte(C, f"Ranura {w['barra']}", I[w['barra']]['id'], dict(kind='plateOfOperation', operationId=i, plateSubIndex=1), c['filete'], cuttingMethod='surface', extendMember=False)
    if g.get('placas'): detalles(P, C, g, I, chs, pco)
    os.makedirs(SAL, exist_ok=True); L = bridas.largos(C, list(bridas.ids)); print('   catetos', cordones.aplicar(P, C)); api.guardar(pid, os.path.join(SAL, f"{nc} - {g.get('corrida', 'V15')}.ideaCon"))
    print(nc, '|', len(le), 'de', len(casos), 'casos, dif. de carga', round(peor, 2), '| corregidas', av, '|', armar.resumen(C))
    for c in g['chapas']:
        for b, h, l in c['apoyos']:
            x = L.get(f"W {c['nombre']} {c['ranura']}/{b}", 0) * 1e3
            if abs(x - l) > 12: print('   LARGO', c['nombre'], b, 'cordon', round(x, 1), 'STEP', l)
    api.cerrar(pid)


for n in QUIEN:
    try: hacer(n)
    except Exception as x: traceback.print_exc(limit=-1); print(n, 'ERROR', type(x).__name__, str(x)[:400])
    sys.stdout.flush()
