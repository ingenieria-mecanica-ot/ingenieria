"""Intersección real de sólidos de los pares de colisiones-pares.json, con la planta completa abierta. Se ejecuta con exec dentro de la cola.
HJ: lista de componentes de la etapa 1, en el mismo orden que colisiones-piezas.json."""
CUERPOS = {}


def cuerpos(i):
    """Copias de los sólidos de la pieza i, llevadas a coordenadas de planta."""
    if i not in CUERPOS:
        L = []
        for b in (HJ[i].GetBodies2(0) or ()):
            c = como('IBody2', como('IBody2', b).Copy())
            c.ApplyTransform(HJ[i].Transform2)
            c = (c, [x * 1000 for x in c.GetBodyBox()])
            L.append(c)
        CUERPOS[i] = L
    return CUERPOS[i]


def choque(i, j):
    """(volumen mm3, caja común en mm, falló). Volumen 0 = se tocan o no llegan a tocarse."""
    v, cajas, falla = 0.0, [], False
    for a, ca in cuerpos(i):
        for b, cb in cuerpos(j):
            if any(min(ca[k + 3], cb[k + 3]) - max(ca[k], cb[k]) < 0.01 for k in range(3)):
                continue
            r = como('IBody2', a.Copy()).Operations2(15901, b.Copy(), 0)      # SWBODYINTERSECT
            sol, err = r if isinstance(r, tuple) else (r, 0)
            for s in sol or ():
                s = como('IBody2', s)
                v += s.GetMassProperties(1)[3] * 1e9
                cajas.append([x * 1000 for x in s.GetBodyBox()])
            falla |= bool(err) and err not in (1067, 547)                     # sin intersección / solo contacto: se informan aparte
            CODIGOS[err] += 1
    caja = [round(f(c[k] for c in cajas), 1) for f, r_ in ((min, range(3)), (max, range(3, 6))) for k in r_] if cajas else None
    return round(v, 1), caja, falla


CODIGOS = collections.Counter()


def lote(pares, segundos=240):
    """Procesa lo que falta de la lista y guarda el resultado parcial."""
    t0 = time.time()
    for i, j, _ in pares:
        k = f'{i}-{j}'
        if k in RES:
            continue
        try:
            RES[k] = choque(i, j)
        except Exception as e:
            RES[k] = (None, None, str(e)[:80])
        if time.time() - t0 > segundos:
            break
    json.dump(RES, open(PA + 'colisiones-solidos.json', 'w'))
    print('hechos', len(RES), 'de', len(pares), 'códigos', dict(CODIGOS), round(time.time() - t0), 's')
