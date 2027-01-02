"""Garra antivuelco (origen: centro de la garra, eje de ruedas, centro del riel) y soporte del reductor (origen: eje de la rueda). Mismo método que cajon.py.
Soporte: configuraciones Derecha (rueda de +x) e Izquierda (espejo); las chapas son las mismas, dadas vuelta."""
GG = dict(ZG=90.6, TG=12.7, TS=4.8, YL=-176.)
GS = dict(ZG=90.6, TS1=12.7, TS=4.8, YP=-180., TN=9.5, ZH=371.4, SX0=-170., SX1=100.)
GIRO_Z = (-1, 0, 0, 0, -1, 0, 0, 0, 1)
rec = lambda a, b, c, e, r_=0, solo=None: [((u, v, r_) if r_ and (solo is None or i in solo) else (u, v)) for i, (u, v) in enumerate(((a, c), (b, c), (b, e), (a, e)))]


def armar(doc, G_, dir_, pre, CH_, DAT_, k):
    """Dibuja la pieza k en el ensamble, controla su volumen y le pone propiedades."""
    M, cont, esp, pos, pl, ag, co, v0 = CH_[k]; t = time.time(); sw.ActivateDoc3(doc.GetTitle(), False, 2, 0); ocultar(); f = os.path.join(dir_, f'{pre} - {k}.SLDPRT')
    if os.path.exists(f): d_ = f.replace(LO, APARTADO); os.makedirs(os.path.dirname(d_), exist_ok=True); os.replace(f, d_)
    c, p = pieza_en_contexto(doc, G_, MA[M], cont, k, f, esp, pos, pl, ag, co); v, b, e = medir(p); print(k, v, v0, f'{(v / v0 - 1) * 100:+.3f} %', b, e, round(time.time() - t, 1), 's')
    desc, mat, proc, n, sub = DAT_[k]; datos(p, k, k, desc, f'Chapa {esp:g}'.replace('.', ','), mat, sub, n, proc); p.Save3(1, 0, 0); return c


def garra(doc):
    variables(doc, GG); r_ = GG['TG']
    MA['pierna'] = maestro(doc, GG, 'Maestro pierna', 0, {'Centro': 0., 'Lado -': -75., 'Lado +': 75.}, {'Abajo': 'YL - 19', 'Arriba': 115., 'M16 bajo': -45., 'M16 alto': 85., 'S1 -': -70.4, 'S1 +': -19.6, 'S2 -': 59.6, 'S2 +': 110.4},
        {'Pierna': rec('Lado -', 'Lado +', 'Abajo', 'Arriba', r_, (2, 3)), 'Suplemento': rec('Lado -', 'Lado +', 'S1 -', 'S1 +', GG['TS'])}, {'B1': ('Centro', 'M16 bajo', 18.), 'B2': ('Centro', 'M16 alto', 18.)})
    MA['labio'] = maestro(doc, GG, 'Maestro labio', 1, {'Lado -': -75., 'Lado +': 75.}, {'Punta': 35., 'Pierna': 'ZG'}, {'Labio': rec('Lado -', 'Lado +', 'Punta', 'Pierna', r_, (0, 1))})
    P1 = ('Paso de los M16', 'paso', 'M16', 18.)
    return {'TT30': ('pierna', 'Pierna', 12.7, (0, 0, 'ZG + TG / 2'), 0, [(*P1, ['B1', 'B2'])], [], 584086), 'TT31': ('labio', 'Labio', 12.7, (0, 'YL - TG / 2', 0), 1, [], [], 105918),
            'TT32': ('pierna', 'Suplemento', 4.8, (0, 0, 'ZG - TS / 2'), 0, [(*P1, ['B1'])], [], 35355)}


def soporte(doc):
    variables(doc, GS); r_ = GS['TS1']
    MA['cara'] = maestro(doc, GS, 'Maestro cara vertical', 0, {'Eje': 0., 'Lado -': 'SX0', 'Lado +': 170., 'Horizontal +': 'SX1', 'M16 -': -140., 'M16 +': 140., 'Sup -': 114.6, 'Sup +': 165.4},
        {'Eje rueda': 0., 'Arriba': 85., 'Quiebre': -100., 'Apoyo': 'YP', 'Abajo': 'YP - TS1 - 30', 'M16 bajo': -55., 'M16 alto': 55., 'Sup bajo': -75., 'Sup alto': 75.},
        {'Cara vertical': [('Lado -', 'Abajo'), ('Horizontal +', 'Abajo'), ('Horizontal +', 'Apoyo'), ('Lado +', 'Quiebre', r_), ('Lado +', 'Arriba', r_), ('Lado -', 'Arriba', r_)], 'Suplemento': rec('Sup -', 'Sup +', 'Sup bajo', 'Sup alto', GS['TS'])},
        {'Tapa': ('Eje', 'Eje rueda', 230.), 'Paso Ø236': ('Eje', 'Eje rueda', 236.), **{f'S{i}': (f'M16 {u}', f'M16 {v}', 18.) for i, (u, v) in enumerate((('+', 'bajo'), ('+', 'alto'), ('-', 'alto'), ('-', 'bajo')))}})
    MA['horizontal'] = maestro(doc, GS, 'Maestro cara horizontal', 1, {'Lado -': 'SX0', 'Lado +': 'SX1', 'Pata -': -110., 'Pata +': 40.}, {'Cara vertical': 'ZG + TS1', 'Punta': 'ZH', 'Pata z-': 178.9, 'Pata z+': 343.9},
        {'Horizontal': rec('Lado -', 'Lado +', 'Cara vertical', 'Punta')}, {f'P{i}': (f'Pata {u}', f'Pata z{v}', 18.) for i, (u, v) in enumerate((('-', '-'), ('+', '-'), ('+', '+'), ('-', '+')))})
    MA['nervio'] = maestro(doc, GS, 'Maestro nervio', 2, {'Cara vertical': 'ZG + TS1', 'Quiebre': 193.9, 'Punta': 'ZH'}, {'Arriba': 'YP - TS1', 'Abajo': 'YP - TS1 - 30', 'Abajo punta': 'YP - TS1 - 15'},
        {'Nervio': [('Cara vertical', 'Arriba'), ('Cara vertical', 'Abajo'), ('Quiebre', 'Abajo'), ('Punta', 'Abajo punta'), ('Punta', 'Arriba')]})
    return {'TT33': ('cara', 'Cara vertical', 12.7, (0, 0, 'ZG + TS1 / 2'), 0, [('Paso de los M16', 'paso', 'M16', 18., ['S0', 'S1', 'S2', 'S3'])], ['Tapa'], 755053),
            'TT34': ('horizontal', 'Horizontal', 12.7, (0, 'YP - TS1 / 2', 0), 1, [('Paso de los M16 de las patas', 'paso', 'M16', 18., ['P0', 'P1', 'P2', 'P3'])], [], 906388),
            'TT35': ('nervio', 'Nervio', 9.5, ('SX0 + 10 + TN / 2', 0, 0), 2, [], [], 63762), 'TT36': ('cara', 'Suplemento', 4.8, (0, 0, 'ZG - TS / 2'), 0, [('Paso de los M16', 'paso', 'M16', 18., ['S0', 'S1'])], ['Paso Ø236'], 33519)}


AV, SM = 'Antivuelco', 'Soporte Motor'
DGS = {'TT30': ('Pierna de la garra antivuelco', 'F-24', 'Corte láser', 4, AV), 'TT31': ('Labio de la garra antivuelco', 'F-24', 'Corte láser', 4, AV), 'TT32': ('Suplemento de la garra', 'F-24', 'Corte láser', 8, AV),
       'TT33': ('Soporte del reductor, cara vertical', 'F-24', 'Corte láser', 2, SM), 'TT34': ('Soporte del reductor, cara horizontal', 'F-24', 'Corte láser', 2, SM), 'TT35': ('Soporte del reductor, nervio', 'F-24', 'Corte láser', 4, SM), 'TT36': ('Suplemento del soporte del reductor', 'F-24', 'Corte láser', 4, SM)}
