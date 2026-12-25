"""Control de altura de la punta del redler con la geometría de la V10 final (Tensores y Pistón).

1. Cinemática (cuerpo rígido): el redler gira alrededor del eje X que pasa por el pivote del
   agarre inferior (nudo de la esquina del carro donde M111/M113 tienen el giro liberado).
   Para un giro chico θ: Δy_punta = -θ·(z_punta - z_piv); ΔL_vínculo = û·Δr_B, con
   Δr_B = θ·(-(z_B - z_piv), (y_B - y_piv)) en (y, z).
2. Caída en Y de la punta en las corridas de Fede (.txt V10): desplazamientos tal como los
   reporta RISA, en combinaciones ×ν (S1-S4 no se resolvieron en la V10: ver V12).
Salida: regulacion_v10.json.
"""
import gzip, json, math, os
import v10

H = os.path.dirname(os.path.abspath(__file__))
SUBIDA = 65.0          # mm de regulación en la punta, ± (presupuesto de altura del artefacto)


def desplazamientos(var):
    L = [l.split(',') for l in gzip.open(os.path.join(H, 'datos-v10', v10.VAR[var]), 'rt', encoding='latin-1')
         .read().replace('\r', '').split('\n')]
    filas = [c for c in L if len(c) == 9 and c[2].startswith("'N")]
    corte = next(i for i in range(1, len(filas)) if int(filas[i][0]) < int(filas[i - 1][0]))
    return {(int(c[1]), c[2].strip("'")): tuple(map(float, c[3:9])) for c in filas[corte:]}


def cinematica(var):
    R = v10.leer(var)
    nd = R['nodos']
    piv = nd[R['barras']['M111']['i']]                  # extremo del carro, giro liberado
    punta = next(v for v in nd.values() if abs(v[1] - 446.62) < 1 and abs(v[2] - 3510.1) < 1)
    th = 1.0                                             # por radián
    dy_p = -th * (punta[2] - piv[2])
    out = dict(pivote=piv, punta=punta, dy_punta_por_rad=dy_p, vinculos={})
    regs = ['M104', 'M132'] if var == 'T' else ['M132']
    for m in regs:
        b = R['barras'][m]
        a, c = nd[b['i']], nd[b['j']]
        # el extremo del redler es el agarre superior (y ≈ 4395)
        B, A = (a, c) if abs(a[1] - 4394.93) < 1 else (c, a)
        u = [B[k] - A[k] for k in (1, 2)]
        Lm = math.hypot(*u)
        u = [x / Lm for x in u]
        dB = (-th * (B[2] - piv[2]), th * (B[1] - piv[1]))
        dL = u[0] * dB[0] + u[1] * dB[1]
        out['vinculos'][m] = dict(L_nudos=Lm, dL_por_rad=dL, punta_por_mm=dy_p / dL,
                                  carrera_para_65=SUBIDA / abs(dy_p / dL))
    out['giro_para_65_grados'] = math.degrees(SUBIDA / abs(dy_p))
    return out


def caida(var):
    R = v10.leer(var)
    D = desplazamientos(var)
    tips = [n for n, v in R['nodos'].items() if abs(v[1] - 446.62) < 1 and abs(v[2] - 3510.1) < 1]
    res = {}
    for grupo, (a, b) in dict(I=(4, 13), II=(14, 31), III=(32, 46), VU=(47, 71)).items():
        vals = [(D[(lc, t)][1], lc, t) for lc in range(a, b + 1) for t in tips if (lc, t) in D]
        mn, mx = min(vals), max(vals)
        res[grupo] = dict(min=mn[0], lc_min=R['lc'][mn[1]], max=mx[0], lc_max=R['lc'][mx[1]])
    return res


if __name__ == '__main__':
    out = {var: dict(cinematica=cinematica(var), caida=caida(var)) for var in ('T', 'P')}
    json.dump(out, open(os.path.join(H, 'regulacion_v10.json'), 'w'), indent=1, ensure_ascii=False)
    for var, o in out.items():
        c = o['cinematica']
        print(var, 'giro ±65 en la punta: %.2f°' % c['giro_para_65_grados'])
        for m, x in c['vinculos'].items():
            print('  %s L %.1f  punta/mm %.3f  carrera ±%.1f' % (m, x['L_nudos'], x['punta_por_mm'], x['carrera_para_65']))
        for g, x in o['caida'].items():
            print('  caída %s: %.1f (%s) a %.1f (%s)' % (g, x['min'], x['lc_min'], x['max'], x['lc_max']))
