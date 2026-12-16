"""Puente recuperador: barras a estática (ISO 5049-1 §5.3, control AISC 360-22 por el code check de RISA)
y a fatiga (ISO 5049-1 §7, clase C; control CIRSOC 301-2018 Ap. 3).

Esfuerzos: RISA V19, contrapeso 35 kN (D-67), tal como salen del reporte (D-46).
  - Estática: V19_Roz (V19_V2 + rozamiento cinta–puente BLC 41, D-70). LC 8–17 caso I, 18–53 y 97–132
    caso II (±rozamiento), 54–68 caso III. Cada combinación por separado (D-68).
  - Fatiga: V19_V2, caso I (LC 8–17) dividido por ν_I = 1,5 (cargas de servicio, §7).
Salida: datos.json (peores puntos por grupo y por barra) y resumen por pantalla.
"""
import json, sys
from pathlib import Path
import numpy as np

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / 'lib'))
import risa
import base as B

PHI = 0.90


def scp(S, p):
    """σ = |N|/A + |My|/Sy + |Mz|/Sz;  τ = max(|Vy|/Avy, |Vz|/Avz) + |T|/Wt;  σcp = √(σ² + 3τ²) [MPa]."""
    N, Vy, Vz, T, My, Mz = (S[..., i] for i in range(6))
    sig = np.abs(N) * 1e3 / p['A'] + np.abs(My) * 1e6 / p['Sy'] + np.abs(Mz) * 1e6 / p['Sz']
    tau = np.maximum(np.abs(Vy) * 1e3 / p['Avy'], np.abs(Vz) * 1e3 / p['Avz']) + np.abs(T) * 1e6 / p['Wt']
    return np.sqrt(sig ** 2 + 3 * tau ** 2), sig, tau


def esquinas(f, s):
    """Tensión normal en las 4 esquinas [MPa], tracción +. f: (..., 6) con N > 0 compresión."""
    N, My, Mz = f[..., 0], f[..., 4], f[..., 5]
    return np.stack([-N * 1e3 / s['A'] + sy * My * 1e6 / s['Sy'] + sz * Mz * 1e6 / s['Sz']
                     for sy in (1, -1) for sz in (1, -1)], -1)


def estatica():
    res, porbarra, uc = {}, {}, {}
    for pos in risa.POS:
        d = risa.corrida(pos, 'V19_Roz')
        lcs = d['LC']
        for m, (i, j, st) in d['M'].items():
            if st not in B.SHAPE or m not in d['S']:
                continue
            p = B.SEC[B.SHAPE[st]]
            A = d['S'][m]
            for k, lc in enumerate(lcs):
                cs = B.caso(lc)
                if cs is None or np.isnan(A[k]).any():
                    continue
                s, sg, ta = scp(A[k], p)
                e = int(s.argmax()); U = float(s[e] / p['Fy'])
                info = dict(U=U, n=B.NU[cs] / U if U else np.inf, barra=m, est=e + 1, pos=pos, lc=lc, caso=cs,
                            sig=float(sg[e]), tau=float(ta[e]), scp=float(s[e]), Fy=p['Fy'], f=A[k, e].tolist())
                r = res.setdefault(st, {}).setdefault(cs, dict(U=-1))
                if U > r['U']:
                    res[st][cs] = info
                if U > porbarra.get(m, dict(U=-1))['U']:
                    porbarra[m] = dict(info, set=st)
        for (lc, m), (u, uv, eq) in d['UC'].items():
            st = d['M'].get(m, (0, 0, ''))[2]
            cs = B.caso(lc)
            if st not in B.SHAPE or cs is None:
                continue
            fy = B.fy(B.SHAPE[st])
            uc_c = u * max(1.0, B.FY_RISA / fy)       # pasa el UC de RISA (Fy 220) al Fy del proyecto, nunca lo reduce
            if uc_c > uc.setdefault(st, {}).get(cs, dict(ucc=-1))['ucc']:
                uc[st][cs] = dict(uc=u, ucv=uv, eq=eq, ucc=uc_c, usin=uc_c * PHI, n=B.NU[cs] / (uc_c * PHI) if uc_c else np.inf,
                                  barra=m, pos=pos, lc=lc)
    return res, porbarra, uc


def fatiga():
    cic = B.ciclos()
    clase = cic['clase']
    rala, off = B.extremos_libres()
    puntos = []
    runs = {pos: risa.corrida(pos, 'V19_V2') for pos in risa.POS}
    d0 = runs[risa.POS[0]]
    ix = [d0['LC'].index(lc) for lc in range(8, 18)]
    for m, (i, j, st) in sorted(d0['M'].items(), key=lambda kv: int(kv[0][1:])):
        if st not in B.SHAPE or m not in d0['S']:
            continue
        sh = B.SHAPE[st]; s = B.SEC[sh]; fy = s['Fy']
        arr = np.stack([runs[p]['S'][m][ix] for p in risa.POS]) / B.NU['I']      # (7, 10, 5, 6)
        sig = esquinas(arr, s)                                                    # (7, 10, 5, 4)
        xi, xj = d0['N'][i][0], d0['N'][j][0]
        if st == '1_Larguero HEB120':
            cand = [('C', e, 347, 'K3', None, None) for e in range(5)]
            Lm = abs(xj - xi)
            for xe, fam in rala.items():
                lo, hi = sorted((abs(xi), abs(xj)))
                if lo + 1 < xe < hi - 1 and np.sign(xi) * np.sign(xj) >= 0:
                    dd = abs(xe - abs(xi)) / Lm * 4
                    es = sorted({int(np.floor(dd)), int(np.ceil(dd))})
                    cand.append(('R', es, 442, 'K4', xe, '+'.join(fam)))      # hoy: extremo a escuadra
                    cand.append(('P', es, 342, 'K3', xe, '+'.join(fam)))      # propuesta D-53: radio y amolado
        elif st in B.CONTINUOS:
            cand = [('C', 0, 347, 'K3', None, None), ('C', 4, 347, 'K3', None, None)]
        else:
            cand = [('E', 0, 348, 'K3', None, None), ('E', 4, 348, 'K3', None, None)]
        for tipo, e, det_n, grupo, xe, fam in cand:
            for q in range(4):
                if isinstance(e, list):          # extremo libre entre dos estaciones: la de mayor |σ| (sin interpolar)
                    ee = max(e, key=lambda k: np.abs(sig[:, :, k, q]).max())
                else:
                    ee = e
                serie = sig[:, :, ee, q].ravel()
                smax, sotro, kap, k = B.ciclo_lc(serie, np.arange(serie.size) % sig.shape[1],
                                                 lambda kp, sm: B.sigma_D(clase, grupo, kp, sm, fy))   # batch por combinación
                sD = B.sigma_D(clase, grupo, kap, smax, fy)
                ip, il = divmod(k, 10)
                cat = {'R': 'E1', 'P': 'D'}.get(tipo)
                fsr = B.R9M.F_SR(cat, cic['N']) if cat else None
                puntos.append(dict(barra=m, set=st, tipo=tipo, est=ee + 1, esq=q, det=det_n, grupo=grupo, xe=xe, fam=fam,
                                   smax=smax, sotro=sotro, kappa=kap, dsig=abs(smax - sotro), sD=sD, U=abs(smax) / sD,
                                   Fy=fy, cat=cat, FSR=fsr, Uc=abs(smax - sotro) / fsr if fsr else None,
                                   pos=risa.POS[ip], lc=il + 8))
    return cic, rala, off, puntos


def main():
    res, porbarra, uc = estatica()
    cic, rala, off, puntos = fatiga()
    peor = {}
    for p in puntos:
        k = (p['set'], p['tipo'])
        if k not in peor or p['U'] > peor[k]['U']:
            peor[k] = p
    pb = {}
    for p in puntos:
        if p['tipo'] == 'P':
            continue
        if p['U'] > pb.get(p['barra'], dict(U=-1))['U']:
            pb[p['barra']] = p
    json.dump(dict(res=res, porbarra=porbarra, uc=uc, ciclos=cic, rala={str(k): v for k, v in rala.items()}, off=off,
                   fat_grupo={f'{a}|{b}': v for (a, b), v in peor.items()}, fat_barra=pb,
                   secciones={k: {q: w for q, w in v.items() if not isinstance(w, str)} for k, v in B.SEC.items()}),
              open(AQUI / 'datos.json', 'w'), indent=0, default=float)
    print('ESTATICA (U = σcp×ν / Fy)')
    for st, d in sorted(res.items(), key=lambda kv: -max(v['U'] for v in kv[1].values())):
        print(f"{B.NOMBRE[st][:28]:28s}", ' '.join(f"{cs}:{v['U']:.3f}({v['barra']},e{v['est']},LC{v['lc']})" for cs, v in sorted(d.items())))
    print('UC RISA (corregido) max:', {B.NOMBRE[s][:12]: round(max(v['ucc'] for v in d.values()), 3) for s, d in uc.items()})
    print('ciclos', {k: (round(v) if isinstance(v, float) else v) for k, v in cic.items()})
    print('FATIGA max por grupo')
    for (s, t), p in sorted(peor.items(), key=lambda kv: -kv[1]['U']):
        print(f"{B.NOMBRE[s][:28]:28s} {t} U {p['U']:.2f} {p['barra']} e{p['est']} smax {p['smax']:.1f} k {p['kappa']:+.2f} sD {p['sD']:.1f}")


if __name__ == '__main__':
    main()
