"""Cajón de la testera propia: variables, croquis maestros y chapas (dentro de repl.py, con lib_v9 cargada y `d` = Cajón vacío, abierto en Motriz).
Medidas: memorias/testera-carro/rev-1/testera.py. Origen: centro de la testera, eje de las ruedas, centro del riel; el motor hacia +z."""
G = dict(X0=1250., X1=1440., XL=1068., XF=1150., XE=1177., XG=350., XBR1=612.5, XBR2=1103.3, YI=-82., YS=138., YLB=-105., HI=81., BT=90.,
         TAL=4.8, TLAT=19.05, TTAPA=6.35, TFON=6.35, TCAB=19.05, TBR=28.575, TBL=22.23)
C3, S3 = 46.5, 93 * math.sin(math.radians(60))
DIR = os.path.dirname(PC_)
MA = {}


def m_pared():
    U = {'Fuera': 'XL - 20', 'Pared': 'XL', 'Canto bajo': 'XE', 'Punta': 'X1', 'Eje rueda': 'X0', 'M12 -93': 'X0 - 93', 'M12 +93': 'X0 + 93', 'M12 -46.5': 'X0 - 46.5', 'M12 +46.5': 'X0 + 46.5', 'Soporte -': 'X0 - 140', 'Soporte +': 'X0 + 140'}
    V = {'Eje': 0., 'Fuera abajo': 'YLB - 20', 'Bajo pared': 'YLB', 'Fondo': 'YI', 'Tapa': 'YS', 'M12 bajo': -S3, 'M12 alto': S3, 'M8 bajo': -91., 'M8 alto': 125., 'Soporte bajo': -55., 'Soporte alto': 55.}
    C = {'Pared lateral': [('Pared', 'Bajo pared'), ('Punta', 'Bajo pared'), ('Punta', 'Tapa'), ('Pared', 'Tapa')], 'Escalon': [('Fuera', 'Fuera abajo'), ('Canto bajo', 'Fuera abajo'), ('Canto bajo', 'Fondo', 25.), ('Fuera', 'Fondo')]}
    a_ = (('M12 +93', 'Eje'), ('M12 +46.5', 'M12 alto'), ('M12 -46.5', 'M12 alto'), ('M12 -93', 'Eje'), ('M12 -46.5', 'M12 bajo'), ('M12 +46.5', 'M12 bajo'))
    H_ = {'Alojamiento': ('Eje rueda', 'Eje', 160.), **{f'A{i}': (u, v, 10.2) for i, (u, v) in enumerate(a_)}, 'E1': ('Punta', 'M8 bajo', 6.8), 'E2': ('Punta', 'M8 alto', 6.8),
          'S1': ('Soporte -', 'Soporte bajo', 14.), 'S2': ('Soporte +', 'Soporte bajo', 14.), 'S3': ('Soporte +', 'Soporte alto', 14.), 'S4': ('Soporte -', 'Soporte alto', 14.)}
    MA['pared'] = maestro(d, G, 'Maestro pared lateral', 0, U, V, C, H_)


def m_almas():
    U, H_ = {'Punta -': '-X1', 'Punta +': 'X1'}, {}
    for s, t in (('-', '-'), ('', '+')):
        U |= {f'Rueda {t}': f'{s}X0', f'Garra {t}': f'{s}XG', f'Soporte adentro {t}': f'{s}(X0 - 140)', f'Soporte afuera {t}': f'{s}(X0 + 140)'}
        H_ |= {f'Paso {t}': (f'Rueda {t}', 'Eje', 236.), f'G1{t}': (f'Garra {t}', 'Garra baja', 18.), f'G2{t}': (f'Garra {t}', 'Garra alta', 18.),
               **{f'S{i}{t}': (f'Soporte {u} {t}', f'Soporte {v}', 18.) for i, (u, v) in enumerate((('adentro', 'bajo'), ('afuera', 'bajo'), ('afuera', 'alto'), ('adentro', 'alto')))}}
    V = {'Eje': 0., 'Fondo': 'YI', 'Tapa': 'YS', 'Garra baja': -45., 'Garra alta': 85., 'Soporte bajo': -55., 'Soporte alto': 55.}
    MA['almas'] = maestro(d, G, 'Maestro almas', 0, U, V, {'Alma': [('Punta -', 'Fondo'), ('Punta +', 'Fondo'), ('Punta +', 'Tapa'), ('Punta -', 'Tapa')]}, H_)


def m_planta():
    U = {'Punta -': '-X1', 'Punta +': 'X1', 'Fondo -': '-XF', 'Fondo +': 'XF', 'Larguero -': '-XBR1', 'Larguero +': 'XBR1', 'Platina -': 'XBR1 - 20', 'Platina +': 'XBR1 + 20'}
    V = {'Borde -': '-BT', 'Borde +': 'BT', 'Ranura -': -11., 'Ranura +': 11., 'Platina z-': -30., 'Platina z+': 30.}
    q = lambda a, b, c, e: [(a, c), (b, c), (b, e), (a, e)]
    MA['planta'] = maestro(d, G, 'Maestro planta', 1, U, V, {'Tapa superior': q('Punta -', 'Punta +', 'Borde -', 'Borde +'), 'Fondo': q('Fondo -', 'Fondo +', 'Borde -', 'Borde +'), 'Platina': q('Platina -', 'Platina +', 'Platina z-', 'Platina z+')},
                           ranuras={'R-': ('Larguero -', 'Ranura -', 'Ranura +', 20.), 'R+': ('Larguero +', 'Ranura -', 'Ranura +', 20.)})


def m_seccion():
    q = lambda b: [('Pared -', b), ('Pared +', b), ('Pared +', 'Tapa'), ('Pared -', 'Tapa')]
    MA['seccion'] = maestro(d, G, 'Maestro seccion', 2, {'Pared -': '-HI', 'Pared +': 'HI'}, {'Fondo': 'YI', 'Sobre platina': 'YI + TFON', 'Tapa': 'YS'}, {'Diafragma': q('Fondo'), 'Diafragma con platina': q('Sobre platina')})


def m_cabecera():
    U = {'Borde -': '-BT', 'Borde +': 'BT', 'Riel -': -50., 'Riel +': 50., 'Bulón -': '-(HI - TLAT / 2)', 'Bulón +': 'HI - TLAT / 2', 'Tope -': -30., 'Tope +': 30.}
    V = {'Abajo': 'YLB', 'Riel': -95., 'Arriba': 'YS + TTAPA', 'Bulón bajo': -91., 'Bulón alto': 125., 'Tope': 116.35}; r_ = G['TCAB']
    C = {'Cabecera': [('Borde -', 'Abajo', r_), ('Riel -', 'Abajo'), ('Riel -', 'Riel'), ('Riel +', 'Riel'), ('Riel +', 'Abajo'), ('Borde +', 'Abajo', r_), ('Borde +', 'Arriba', r_), ('Borde -', 'Arriba', r_)]}
    H_ = {'P1': ('Bulón -', 'Bulón bajo', 9.), 'P2': ('Bulón +', 'Bulón bajo', 9.), 'P3': ('Bulón +', 'Bulón alto', 9.), 'P4': ('Bulón -', 'Bulón alto', 9.), 'R1': ('Tope -', 'Tope', 8.5), 'R2': ('Tope +', 'Tope', 8.5)}
    MA['cabecera'] = maestro(d, G, 'Maestro cabecera', 2, U, V, C, H_)


def m_barrevias():
    r_ = 6.35
    MA['barrevias'] = maestro(d, G, 'Maestro barrevías', 2, {'Lado -': -56., 'Lado +': 56., 'Riel -': -31., 'Riel +': 31.}, {'Abajo': -125., 'Riel': -97., 'Arriba': -45.},
                              {'Barrevías': [('Lado -', 'Abajo', r_), ('Riel -', 'Abajo', r_), ('Riel -', 'Riel'), ('Riel +', 'Riel'), ('Riel +', 'Abajo', r_), ('Lado +', 'Abajo', r_), ('Lado +', 'Arriba'), ('Lado -', 'Arriba')]})


def m_garra():
    MA['garra'] = maestro(d, G, 'Maestro barra de la garra', 0, {'Centro': 'XG', 'Lado -': 'XG - 24', 'Lado +': 'XG + 24'}, {'Abajo': -70., 'Arriba': 116., 'M16 bajo': -45., 'M16 alto': 85.},
                          {'Barra': [('Lado -', 'Abajo'), ('Lado +', 'Abajo'), ('Lado +', 'Arriba'), ('Lado -', 'Arriba')]}, {'B1': ('Centro', 'M16 bajo', 14.), 'B2': ('Centro', 'M16 alto', 14.)})


def m_larguero():
    MA['larguero'] = maestro(d, G, 'Maestro base del larguero', 0, {'Lado -': 'XBR1 - 110', 'Lado +': 'XBR1 + 110', 'M16 -': 'XBR1 - 82', 'M16 +': 'XBR1 + 82'}, {'Fondo': 'YI', 'Tapa': 'YS', 'M16 bajo': -22., 'M16 alto': 94.},
                             {'Base': [('Lado -', 'Fondo'), ('Lado +', 'Fondo'), ('Lado +', 'Tapa'), ('Lado -', 'Tapa')]}, {f'L{i}': (u, v, 14.) for i, (u, v) in enumerate((('M16 -', 'M16 bajo'), ('M16 +', 'M16 bajo'), ('M16 +', 'M16 alto'), ('M16 -', 'M16 alto')))})


ZP, ZA = 'HI - TLAT / 2', 'HI + TAL / 2'
PASO, ROSCA = lambda n, m, dia, L: (n, 'paso', m, dia, L), lambda n, m, dia, L: (n, 'rosca', m, dia, L)
AL_ = [f'A{i}' for i in range(6)]
M12_, M8_ = ROSCA('Roscas M12 del alojamiento', 'M12', 10.2, AL_), ('Roscas M8 de la cabecera', 'rosca', 'M8', 6.8, ['E1', 'E2'], 0, 30., 25.)
GR_, SO_ = PASO('Paso de los M16 de la garra', 'M16', 18., ['G1-', 'G2-', 'G1+', 'G2+']), PASO('Paso de los M16 del soporte', 'M16', 18., [f'S{i}{t}' for t in '-+' for i in range(4)])
# código: (maestro, contorno, espesor, posición, plano, agujeros, recortes, volumen del paquete)
CH = {'TT16': ('pared', 'Pared lateral', 19.05, (0, 0, f'-({ZP})'), 0, [M12_, M8_], ['Alojamiento', 'Escalon'], 1282298),
      'TT17': ('pared', 'Pared lateral', 19.05, (0, 0, ZP), 0, [M12_, M8_, ROSCA('Roscas M16 del soporte', 'M16', 14., ['S1', 'S2', 'S3', 'S4'])], ['Alojamiento', 'Escalon'], 1270568),
      'TT18': ('cabecera', 'Cabecera', 19.05, ('X1 + TCAB / 2', 0, 0), 2, [PASO('Paso de bulones M8', 'M8', 9., ['P1', 'P2', 'P3', 'P4']), ROSCA('Roscas del tope', 'M10', 8.5, ['R1', 'R2'])], [], 828962),
      'TT19': ('barrevias', 'Barrevías', 6.35, ('X1 - 3.175', 0, 0), 2, [], [], 45872),
      'TT20': ('garra', 'Barra', 19.05, (0, 0, ZP), 0, [ROSCA('Roscas M16 de la garra', 'M16', 14., ['B1', 'B2'])], [], 164213),
      'TT21': ('almas', 'Alma', 4.8, (0, 0, f'-({ZA})'), 0, [], ['Paso -', 'Paso +'], 2661816),
      'TT22': ('almas', 'Alma', 4.8, (0, 0, ZA), 0, [PASO('Paso de los M16', 'M16', 18., GR_[4] + SO_[4])], ['Paso -', 'Paso +'], 2647158),
      'TT23': ('almas', 'Alma', 4.8, (0, 0, ZA), 0, [GR_], ['Paso -', 'Paso +'], 2656930),
      'TT24': ('planta', 'Tapa superior', 6.35, (0, 'YS + TTAPA / 2', 0), 1, [], [], 3291840),
      'TT25': ('planta', 'Fondo', 6.35, (0, 'YI - TFON / 2', 0), 1, [], [], 2628900),
      'TT26': ('planta', 'Fondo', 6.35, (0, 'YI - TFON / 2', 0), 1, [], ['R-', 'R+'], 2619322),
      'TT27': ('seccion', 'Diafragma', 4.8, (0, 0, 0), 2, [], [], 171072),
      'TT28': ('seccion', 'Diafragma con platina', 4.8, ('XBR1', 0, 0), 2, [], [], 166134),
      'TT29': ('planta', 'Platina', 6.35, (0, 'YI + TFON / 2', 0), 1, [], [], 15240),
      'BR1-UT3': ('larguero', 'Base', 22.23, (0, 0, 'HI + TAL + TBL / 2'), 0, [ROSCA('Roscas M16 del larguero', 'M16', 14., ['L0', 'L1', 'L2', 'L3'])], [], 1058724)}
HECHAS = {}


def hacer(k):
    ma, cont, esp, pos, pl, ag, co, v0 = CH[k]; t = time.time(); sw.ActivateDoc3(d.GetTitle(), False, 2, 0); ocultar()
    f = os.path.join(DIR, f'10.04.02.01 - {k}.SLDPRT')
    if os.path.exists(f): d_ = f.replace(LO, APARTADO); os.makedirs(os.path.dirname(d_), exist_ok=True); os.replace(f, d_)
    c, p = pieza_en_contexto(d, G, MA[ma], cont, k, f, esp, pos, pl, ag, co)
    if k == 'BR1-UT3': print('chaflanes', chaflan(p, 4., lambda a, b: a[2] == b[2] < 0 and a[1] == b[1] and abs(a[0] - b[0]) > 200))
    v, b, e = medir(p); HECHAS[k] = c.Name2; print(k, v, v0, f'{(v / v0 - 1) * 100:+.3f} %', b, e, round(time.time() - t, 1), 's'); p.Save3(1, 0, 0)


# instancias: (código, sufijo, posición, orientación, configuraciones)
ZT = {'M': ('Motriz',), 'L': ('Libre',), '*': ('Motriz', 'Libre')}
INST = [('TT16', 'vía', None, None, '*'), ('TT16', 'vía otra rueda', (0, 0, f'-({ZP})'), GIRADO, '*'), ('TT16', 'motor', (0, 0, ZP), RECTO, 'L'), ('TT16', 'motor otra rueda', (0, 0, ZP), GIRADO, 'L'),
        ('TT17', '', None, None, 'M'), ('TT17', 'otra rueda', (0, 0, ZP), GIRADO, 'M'), ('TT18', '', None, None, '*'), ('TT18', 'otra punta', ('-(X1 + TCAB / 2)', 0, 0), GIRADO, '*'),
        ('TT19', '', None, None, '*'), ('TT19', 'otra punta', ('-(X1 - 3.175)', 0, 0), GIRADO, '*'), ('TT20', '', None, None, '*'), ('TT20', 'otra garra', (0, 0, ZP), GIRADO, '*'),
        ('TT21', '', None, None, '*'), ('TT22', '', None, None, 'M'), ('TT23', '', None, None, 'L'), ('TT24', '', None, None, '*'), ('TT25', '', None, None, 'M'), ('TT26', '', None, None, 'L'),
        ('TT27', 'centro', None, None, '*'), ('TT27', '+1065.6', ('XL - TAL / 2', 0, 0), RECTO, '*'), ('TT27', '-1065.6', ('-(XL - TAL / 2)', 0, 0), RECTO, '*'), ('TT27', '+612.5', ('XBR1', 0, 0), RECTO, 'M'), ('TT27', '-612.5', ('-XBR1', 0, 0), RECTO, 'M'),
        ('TT28', '', None, None, 'L'), ('TT28', 'otro', ('-XBR1', 0, 0), RECTO, 'L'), ('TT29', '', None, None, 'L'), ('TT29', 'otra', (0, 'YI + TFON / 2', 0), GIRADO, 'L'),
        ('BR1-UT3', '', None, None, 'L'), ('BR1-UT3', 'otra', ('-2 * XBR1', 0, 'HI + TAL + TBL / 2'), RECTO, 'L')]      # trasladada, no girada: el chaflán mira al alma


def bridas():
    """BR1-UT1 y UT2: se conservan contorno y agujeros del V8; el espesor pasa a 28.575 y las dos apoyan en la tapa superior."""
    for k in ('BR1-UT1', 'BR1-UT2'):
        f = os.path.join(DIR, f'10.04.02.01 - {k}.SLDPRT'); p = como('IModelDoc2', sw.OpenDoc6(f, 1, 1, '', 0, 0)[0]); ocultar(); poner(p, 'Espesor', G['TBR'])
        como('IEquationMgr', p.GetEquationMgr()).EvaluateAll(); print(k, medir(p), {'BR1-UT1': 1008090, 'BR1-UT2': 972869}[k]); p.Save3(1, 0, 0)
    sw.ActivateDoc3(d.GetTitle(), False, 2, 0); ocultar(); ABAJO, ABAJO2 = (1, 0, 0, 0, 0, 1, 0, -1, 0), (-1, 0, 0, 0, 0, -1, 0, -1, 0)
    for k, n, x, R in (('BR1-UT1', 'BR1-UT1', 'XBR1', ABAJO), ('BR1-UT1', 'BR1-UT1 otra', '-XBR1', ABAJO), ('BR1-UT2', 'BR1-UT2', 'XBR2', ABAJO2), ('BR1-UT2', 'BR1-UT2 otra', '-XBR2', ABAJO)):
        c = insertar(d, os.path.join(DIR, f'10.04.02.01 - {k}.SLDPRT'), (x, 'YS + TTAPA', 0), G, n, R=R); print(n, [round(v * 1000, 2) for v in c.GetBox(False, False)])


F24, F36 = 'F-24', 'F-36'
DAT = {'TT16': ('Pared lateral de la testera', F36, 'Corte láser y mecanizado', 6), 'TT17': ('Pared lateral de la testera, con roscas del soporte', F36, 'Corte láser y mecanizado', 2), 'TT18': ('Tapa de cabecera de la testera', F36, 'Corte láser y roscado', 4),
       'TT19': ('Barrevías', F24, 'Corte láser', 4), 'TT20': ('Barra roscada de la garra', F36, 'Corte y roscado', 4), 'TT21': ('Alma de la testera, lado de la vía', F24, 'Corte láser', 2), 'TT22': ('Alma de la testera, lado del motor', F24, 'Corte láser', 1),
       'TT23': ('Alma de la testera, lado de afuera, sin motor', F24, 'Corte láser', 1), 'TT24': ('Tapa superior de la testera', F24, 'Corte láser', 2), 'TT25': ('Fondo de la testera motriz', F24, 'Corte láser', 1), 'TT26': ('Fondo de la testera conducida', F24, 'Corte láser', 1),
       'TT27': ('Diafragma de la testera', F24, 'Corte láser', 8), 'TT28': ('Diafragma de la testera, sobre platina', F24, 'Corte láser', 2), 'TT29': ('Platina del diafragma', F24, 'Corte láser', 2), 'BR1-UT3': ('Base del larguero en la testera', F36, 'Corte láser y roscado', 2),
       'BR1-UT1': ('Brida inferior, columna del pórtico', F36, 'Corte láser y roscado', 4), 'BR1-UT2': ('Brida inferior, pie de la diagonal', F36, 'Corte láser y roscado', 4)}


def propiedades():
    for k, (desc, mat, proc, n) in DAT.items():
        p = como('IModelDoc2', sw.GetOpenDocumentByName(os.path.join(DIR, f'10.04.02.01 - {k}.SLDPRT'))); e = CH[k][2] if k in CH else G['TBR']
        datos(p, k, p.GetConfigurationNames()[0], desc, f'Chapa {e:g}'.replace('.', ','), mat, 'Cajón', n, proc); assert p.Save3(1, 0, 0)[0], k


def configuraciones():
    por = {n: z for n, z in IC.values()}
    for cf in ('Motriz', 'Libre'):
        d.ShowConfiguration2(cf); C = {x.Name2: x for x in (como('IComponent2', q) for q in como('IAssemblyDoc', d).GetComponents(True))}
        for n, x in C.items(): x.SetSuppression2(2 if cf in ZT[por.get(n, '*')] else 0)
    r = {}
    for cf in ('Libre', 'Motriz'):
        d.ShowConfiguration2(cf); d.ForceRebuild3(False); C = [como('IComponent2', q) for q in como('IAssemblyDoc', d).GetComponents(True)]; r[cf] = collections.Counter(x.Name2.split(' - ')[-1].rsplit('-', 1)[0] for x in C if x.GetSuppression2()); print(cf, dict(r[cf]), errores(d), 'fijas', sum(x.IsFixed() for x in C), 'libres', [x.Name2 for x in C if x.GetSuppression2() and x.GetConstrainedStatus() != 3])
