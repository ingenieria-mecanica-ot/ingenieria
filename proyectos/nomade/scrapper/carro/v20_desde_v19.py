"""V20 del puente: modelos integrados V19_Roz con el carro V10 final (Tensores o Pistón).

Uso: python v20_desde_v19.py <carpeta_base> <carpeta_salida>
  carpeta_base: los 7 .r3d integrados V19_Roz (nombre = posición) y
                Redler_V10_T.r3d / Redler_V10_P.r3d (V10 finales de Fede, 18 dic).
  salida: <salida>/V20_Tensores/<POS> - V20 Tensores.r3d y <salida>/V20_Piston/<POS> - V20 Piston.r3d

Qué hace, en cada posición:
1. Ubica el subsistema carro + redler del integrado: barras de los sets HR 22-26 (carro)
   y todo lo conectado a ellas hasta los 4 nudos de rueda sobre el puente (y = 2200).
2. Reemplaza ese subsistema por la V10 completa trasladada en X (dx de la posición):
   reutiliza los índices de nudos y barras del subsistema y agrega al final lo que sobra,
   así no se mueve ningún índice del puente, la cinta, las placas ni las cargas móviles.
3. Los 4 nudos con apoyo de la V10 (ruedas) se funden con los nudos de rueda del puente;
   los apoyos de la V10 no pasan.
4. Cargas BLC 1-25 (carro y redler): las 85 cargas nodales de la V10 reemplazan las 85
   del integrado (mismo orden y cantidad por BLC). BLC 26-41 (puente) no se tocan.
5. Placas: las 4 del piso del canasto viejo (4,75 mm, nudos del carro) salen; la V10 no las tiene.
6. Sets: los HR 22-26 (mismos nombres que en la V10) toman las secciones de la V10;
   se agrega el set del tensor o del vástago y un set general «RIGID_V10» igual al RIGID de la V10.
"""
import re, sys, os, uuid, collections

POS = {'CENTRADO': 0, 'DERECHA-CENTRO': 3363, 'DERECHA': 7013, 'IZQUIERDA-CENTRO': -5413,
       'IZQUIERDA': -9063, 'RUEDA DER - CENTRO IZQUIERDO': -1313, 'RUEDA IZQ - CENTRO DERECHO': 1313}
CARRO_HR = range(22, 27)          # sets HR del carro en el integrado (0-based)
N_CARGAS_CARRO = 85               # cargas nodales de BLC 1-25
PAR = ['.MEMBERS_DESIGN_PARAMETERS', '.MEMBERS_BRB_DATA', '.MEMBERS_SUPPLEMENTARY_DATA',
       '.MEMBERS_DETAILING_DATA']


def leer(f):
    return open(f, 'rb').read().decode('latin-1').replace('\r\n', '\n')


def escribir(f, t):
    open(f, 'wb').write(t.replace('\n', '\r\n').encode('latin-1'))


def bloque(t, nombre):
    i = t.index('\n[' + nombre + '] <')
    j = t.index('\n', i + 1)
    k = t.index('\n[', j)
    return i, j, k, t[j + 1:k].split('\n')


def poner(t, nombre, lineas):
    i, j, k, _ = bloque(t, nombre)
    cuerpo = '\n'.join(lineas) + '\n' if lineas else ''
    return t[:i] + '\n[%s] <%d>\n' % (nombre, len(lineas)) + cuerpo + t[k + 1:]


def q(l):
    return re.findall(r'"[^"]*"', l)


def resto(l, n=3):
    return l.split(q(l)[n - 1], 1)[1].split()


def con_label(l, lab):
    return '"%-32s"' % lab + l[len(q(l)[0]):]


def nudos(t):
    out = []
    for l in bloque(t, 'NODES')[3]:
        v = l[len(q(l)[0]):].split()
        out.append((q(l)[0].strip('" '), float(v[0]), float(v[1]), float(v[2]), l))
    return out


def barras(t):
    out = []
    for l in bloque(t, '.MEMBERS_MAIN_DATA')[3]:
        v = resto(l)
        out.append(dict(lab=q(l)[0].strip('" '), a=int(v[0]), b=int(v[1]), set=int(v[4]),
                        tipo=v[7], v=v, line=l))
    return out


def linea_barra(l, lab, a, b, sset):
    # cambia solo nudo I, nudo J y set; el resto de la línea queda tal cual (rótulos en blanco de 32)
    m = re.match(r'("[^"]*" "[^"]*" "[^"]*" )(\S+) (\S+) (\S+ \S+ )(\S+)( .*)$', l)
    return con_label(m[1], lab) + '%d %d %s%d%s' % (a, b, m[4], sset, m[6])


def linea_nudo(l, lab, dx):
    # cambia solo el rótulo y la X; el resto de la línea queda tal cual
    m = re.match(r'("[^"]*")(\s+)(\S+)(.*)$', l)
    x = '%.12e' % (float(m[3]) + dx)
    return con_label(m[1], lab) + ' ' * (len(m[2]) + len(m[3]) - len(x)) + x + m[4]


def clave(x, y, z):
    return (round(x, 1), round(y, 1), round(z, 1))


def armar(f_int, f_v10, dx, nombre_set_extra):
    t = leer(f_int)
    tv = leer(f_v10)
    N, M = nudos(t), barras(t)
    Nv, Mv = nudos(tv), barras(tv)

    # 1. subsistema carro + redler del integrado
    rueda = {i + 1 for i, n in enumerate(N)
             if round(n[2], 1) == 2200.0 and abs(round(n[1] - dx, 1)) == 1250 and abs(round(n[3], 1)) == 750}
    assert len(rueda) == 4, rueda
    car = [k for k, m in enumerate(M) if m['tipo'] == '1' and m['set'] in CARRO_HR]
    adj = collections.defaultdict(list)
    for k, m in enumerate(M):
        adj[m['a']].append((m['b'], k))
        adj[m['b']].append((m['a'], k))
    vistos = {M[k]['a'] for k in car} | {M[k]['b'] for k in car}
    pila, sub_m = list(vistos), set()
    while pila:
        n = pila.pop()
        for o, k in adj[n]:
            sub_m.add(k)
            if o not in rueda and o not in vistos:
                vistos.add(o)
                pila.append(o)

    # nada del puente puede apuntar al subsistema
    _, _, _, BC = bloque(t, 'BOUNDARY_CONDITIONS')
    assert not {int(l.split()[0]) for l in BC} & vistos
    # las 4 placas del integrado son el piso del canasto viejo (nudos del carro): la V10 no las tiene
    placas, solo_placa = [], set()
    for l in bloque(t, 'PLATES')[3]:
        nn = {int(x) for x in resto(l, 1)[1:5]}
        if nn & vistos:
            solo_placa |= nn - vistos
        else:
            placas.append(l)
    t = poner(t, 'PLATES', placas)
    # nudos que solo usaban esas placas: se reutilizan como el resto del subsistema
    con_barra = {m['a'] for m in M} | {m['b'] for m in M}
    assert not solo_placa & con_barra and not solo_placa & rueda
    # nudos sueltos (sin barra) del integrado dentro del carro (y > 2200): se reutilizan;
    # si coinciden con un nudo de la V10 se usa ese mismo índice (sin duplicar nudos)
    xs = [n[1] + dx for n in Nv]
    zs = [n[3] for n in Nv]
    kv = {clave(n[1] + dx, n[2], n[3]) for n in Nv}
    sueltos = {i + 1 for i, n in enumerate(N) if i + 1 not in con_barra
               and min(xs) - 1 <= n[1] <= max(xs) + 1 and min(zs) - 1 <= n[3] <= max(zs) + 1
               and (n[2] > 2200.5 or clave(n[1], n[2], n[3]) in kv)}
    otras = bloque(t, 'BOUNDARY_CONDITIONS')[3] + bloque(t, 'NODE_LOADS')[3][N_CARGAS_CARRO:]
    assert not {int(l.split()[0]) for l in otras} & (sueltos - vistos)
    slotN, slotM = sorted(vistos | solo_placa | sueltos), sorted(sub_m)
    suelto_xyz = {clave(N[i - 1][1] - dx, N[i - 1][2], N[i - 1][3]): i for i in sueltos}
    for l in bloque(t, 'MOVING_LOADS')[3]:
        v = resto(l, 1)
        assert int(v[2]) not in vistos and int(v[3]) - 1 not in sub_m
    for nb in ('POINT_LOADS', 'DIRECT_DISTRIBUTED_LOADS'):
        assert not {int(l.split()[0]) - 1 for l in bloque(t, nb)[3]} & sub_m
    NL = bloque(t, 'NODE_LOADS')[3]
    assert not {int(l.split()[0]) for l in NL[N_CARGAS_CARRO:]} & vistos

    # 2. mapa de nudos V10 -> integrado
    rueda_xyz = {clave(N[i - 1][1] - dx, N[i - 1][2], N[i - 1][3]): i for i in rueda}
    BCv = {int(l.split()[0]) for l in bloque(tv, 'BOUNDARY_CONDITIONS')[3]}
    mapa, nuevosN = {}, list(N)
    maxN = max(int(n[0][1:]) for n in N if n[0][1:].isdigit())
    libres = list(slotN)
    for i, n in enumerate(Nv, 1):
        if i in BCv:
            mapa[i] = rueda_xyz[clave(n[1], n[2], n[3])]
            continue
        k = clave(n[1], n[2], n[3])
        if k in suelto_xyz and suelto_xyz[k] in libres:
            s = suelto_xyz[k]
            libres.remove(s)
            nuevosN[s - 1] = (N[s - 1][0], 0, 0, 0, linea_nudo(n[4], N[s - 1][0], dx))
            mapa[i] = s
        elif libres:
            s = libres.pop(0)
            nuevosN[s - 1] = (N[s - 1][0], 0, 0, 0, linea_nudo(n[4], N[s - 1][0], dx))
            mapa[i] = s
        else:
            maxN += 1
            nuevosN.append(('N%d' % maxN, 0, 0, 0, linea_nudo(n[4], 'N%d' % maxN, dx)))
            mapa[i] = len(nuevosN)
    assert not libres, 'quedan nudos del integrado sin usar'

    # 3. sets
    HR = bloque(t, '.HR_STEEL_SECTION_SETS')[3]
    HRv = bloque(tv, '.HR_STEEL_SECTION_SETS')[3]
    for i in range(5):
        assert q(HR[22 + i])[0] == q(HRv[i])[0], (q(HR[22 + i])[0], q(HRv[i])[0])
        HR[22 + i] = HRv[i]
    assert nombre_set_extra in q(HRv[5])[0]
    HR.append(HRv[5])
    mapHR = {0: 22, 1: 23, 2: 24, 3: 25, 4: 26, 5: len(HR) - 1}
    GEN = bloque(t, '.GENERAL_SECTION_SETS')[3]
    GENv = bloque(tv, '.GENERAL_SECTION_SETS')[3]
    assert len(GENv) == 1 and q(GENv[0])[0].strip('" ') == 'RIGID'
    GEN.append(con_label(GENv[0], 'RIGID_V10'))
    mapGEN = {0: len(GEN) - 1}
    SH = bloque(t, 'SHAPES_LIST')[3]
    nombres_sh = {q(l)[0] for l in SH}
    SH += [l for l in bloque(tv, 'SHAPES_LIST')[3] if q(l)[0] not in nombres_sh]

    # 4. barras
    main = [m['line'] for m in M]
    par = {b: bloque(t, b)[3] for b in PAR}
    parv = {b: bloque(tv, b)[3] for b in PAR}
    calc = bloque(t, '.MEMBERS_DESIGN_CALCMODE_PARAMETERS')[3]
    calcv = bloque(tv, '.MEMBERS_DESIGN_CALCMODE_PARAMETERS')[3]
    maxM = max(int(m['lab'][1:]) for m in M if m['lab'][1:].isdigit())
    libres = list(slotM)
    labs = {}
    for k, m in enumerate(Mv):
        sset = (mapHR if m['tipo'] == '1' else mapGEN)[m['set']]
        if libres:
            s = libres.pop(0)
            lab = M[s]['lab']
        else:
            maxM += 1
            lab = 'M%d' % maxM
            s = len(main)
            main.append(None)
            calc.append(None)
            for b in PAR:
                par[b].append(None)
        labs[m['lab']] = lab
        main[s] = linea_barra(m['line'], lab, mapa[m['a']], mapa[m['b']], sset)
        calc[s] = calcv[k]
        for b in PAR:
            l = con_label(parv[b][k], lab)
            if b == '.MEMBERS_SUPPLEMENTARY_DATA':
                l = re.sub(r'"[0-9a-f]{8}-[0-9a-f-]{27}"', '"%s"' % uuid.uuid4(), l)
            par[b][s] = l
    assert not libres, 'quedan barras del integrado sin usar'

    # 5. cargas nodales BLC 1-25
    NLv = bloque(tv, 'NODE_LOADS')[3]
    assert len(NLv) == N_CARGAS_CARRO
    NL = [str(mapa[int(l.split()[0])]) + l[len(l.split()[0]):] for l in NLv] + NL[N_CARGAS_CARRO:]

    # 6. escribir bloques
    t = poner(t, 'NODES', [n[4] for n in nuevosN])
    t = poner(t, '.HR_STEEL_SECTION_SETS', HR)
    t = poner(t, '.GENERAL_SECTION_SETS', GEN)
    t = poner(t, 'SHAPES_LIST', SH)
    t = poner(t, '.MEMBERS_MAIN_DATA', main)
    for b in PAR:
        t = poner(t, b, par[b])
    t = poner(t, '.MEMBERS_DESIGN_CALCMODE_PARAMETERS', calc)
    t = poner(t, 'NODE_LOADS', NL)
    return t, dict(slotN=len(slotN), slotM=len(slotM), mapa=mapa, Nv=Nv, Mv=Mv, labs=labs)


def control(t, f_v10, dx, info):
    """Autocontrol del archivo armado."""
    N, M = nudos(t), barras(t)
    assert len({n[0] for n in N}) == len(N) and len({m['lab'] for m in M}) == len(M)
    usados = {m['a'] for m in M} | {m['b'] for m in M}
    assert all(1 <= i <= len(N) for i in usados)
    xyzs = [clave(n[1], n[2], n[3]) for n in N]
    dup = [k for k, c in collections.Counter(xyzs).items() if c > 1]
    assert not dup, ('nudos duplicados', dup)
    for b in PAR + ['.MEMBERS_DESIGN_CALCMODE_PARAMETERS']:
        assert len(bloque(t, b)[3]) == len(M), b
    for l in bloque(t, 'BOUNDARY_CONDITIONS')[3] + bloque(t, 'NODE_LOADS')[3]:
        assert 1 <= int(l.split()[0]) <= len(N)
    tv = leer(f_v10)
    Nv, Mv = nudos(tv), barras(tv)
    # cada barra de la V10 está con sus extremos trasladados dx
    xyz = {i + 1: (n[1], n[2], n[3]) for i, n in enumerate(N)}
    pares = {tuple(sorted([clave(*xyz[m['a']]), clave(*xyz[m['b']])])) for m in M}
    for m in Mv:
        a, b = Nv[m['a'] - 1], Nv[m['b'] - 1]
        k = tuple(sorted([clave(a[1] + dx, a[2], a[3]), clave(b[1] + dx, b[2], b[3])]))
        assert k in pares, k
    # cargas BLC 1-25 en las mismas coordenadas (trasladadas) y valores
    for la, lb in zip(bloque(t, 'NODE_LOADS')[3][:N_CARGAS_CARRO], bloque(tv, 'NODE_LOADS')[3]):
        a, b = xyz[int(la.split()[0])], Nv[int(lb.split()[0]) - 1]
        assert clave(*a) == clave(b[1] + dx, b[2], b[3]) and la.split()[1:] == lb.split()[1:]
    return len(N), len(M)


if __name__ == '__main__':
    base, sal = sys.argv[1], sys.argv[2]
    for var, fv, extra in (('Tensores', 'Redler_V10_T.r3d', 'Tensor'), ('Piston', 'Redler_V10_P.r3d', 'Piston')):
        d = os.path.join(sal, 'V20_' + var)
        os.makedirs(d, exist_ok=True)
        tabla = {}
        for pos, dx in POS.items():
            t, info = armar(os.path.join(base, pos + '.r3d'), os.path.join(base, fv), dx, extra)
            nn, nm = control(t, os.path.join(base, fv), dx, info)
            f = os.path.join(d, '%s - V20 %s.r3d' % (pos, var))
            escribir(f, t)
            tabla[pos] = info['labs']
            print(var, pos, 'dx', dx, 'subsistema', info['slotN'], 'nudos /', info['slotM'], 'barras ->',
                  nn, 'nudos,', nm, 'barras')
        # rótulo de cada barra de la V10 en cada archivo V20
        with open(os.path.join(d, 'barras_V10_a_V20.csv'), 'w', encoding='utf-8') as g:
            g.write('V10;' + ';'.join(POS) + '\n')
            for lab in tabla['CENTRADO']:
                g.write(lab + ';' + ';'.join(tabla[p][lab] for p in POS) + '\n')
