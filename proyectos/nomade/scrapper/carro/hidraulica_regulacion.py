"""Regulación de la punta del redler con cilindros Moro (opción pistón): presiones, conexión y traba.
Fuentes: catálogo Moro rubro 7 (Rev. 1, págs. 2 y 7) y bombas (pág. 10), cotización 0001-00061588 (18/12/2026),
fuerzas de RISA V14 pistón (M131/M132; MONT-1/MONT-2 sin ν; servicio ×ν) leídas con v10.py."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import v10

A = lambda d: math.pi * d * d / 4
CIL = {'70008': (63.5, 38.1), '70009': (76.2, 42.0)}          # (pistón, vástago) mm — catálogo pág. 7
P_REC, P_MAX, P_ENS = 120 * 0.0980665, 160 * 0.0980665, 240 * 0.0980665   # kg/cm² → MPa (pág. 2: recom. / máx. continuo / ensayo)
L_HOY, L_PROP, CARRERA = (520.0, 723.0), 633.5, 30.6           # cerrado/abierto (pág. 7); largo propuesto (agarre_superior.py); ±carrera de regulación (regulacion_v10.py)


def fuerzas():
    e = [x for m in ('M131', 'M132') for x in v10.esf('P14', m)]
    mont = [-x[2] for x in e if x[0] in (76, 77)]               # tracción (+), sin ν
    serv = [-x[2] for x in e if x[0] not in (76, 77)]           # ×ν
    return max(mont), min(mont), max(serv), min(serv)


def main():
    Fm, Fm_min, Fs, Fs_min = fuerzas()
    out = {'F_mont_max': Fm, 'F_serv_max_nu': Fs, 'N_min_todas': min(Fm_min, Fs_min)}
    for c, (D, d) in CIL.items():
        Ap, Aa = A(D), A(D) - A(d)
        out[c] = dict(Ap=Ap, Aa=Aa, p_mont=Fm * 1e3 / Aa, uso_rec=Fm * 1e3 / Aa / P_REC,
                      p_serv_sin_nu=Fs / 1.2 * 1e3 / Aa, cc_mm=2 * Aa / 1e3,
                      p_un_solo_cil=2 * Fm * 1e3 / Aa)   # carga descentrada: uno solo toma las dos (Power & Motion, Book 2 cap. 22)
    # par compensado en serie: anular del 70009 alimenta el pistón del 70008; las dos cargas tiran (tracción)
    a9, p8 = out['70009']['Aa'], out['70008']['Ap']
    px = Fm * 1e3 / a9                                           # cámara intermedia (sostiene al 70009)
    pB = (Fm * 1e3 + px * p8) / out['70008']['Aa']               # bomba al anular del 70008
    out['serie'] = dict(ratio=a9 / p8, p_intermedia=px, p_bomba=pB)
    # sacando vástagos en serie con las cargas tirando: la carga arrastra; la cámara intermedia quedaría en depresión
    out['serie']['p_intermedia_saliendo'] = -Fm * 1e3 / p8          # < 0: cavita, hace falta válvula de contrabalance
    # dos cilindros iguales en serie: el segundo recorre Aa/Ap del primero
    out['serie']['recorrido_2do_iguales_9'] = out['70009']['Aa'] / out['70009']['Ap']
    # traba: 2 planchuelas 2½″ × ½″ F-24, articuladas, largo entre pernos L_PROP (si alguna vez se comprimiera)
    b, t, E, Fy = 63.5, 12.7, 200000.0, 235.0
    I, Ag = b * t ** 3 / 12, b * t
    Fe = math.pi ** 2 * E / (L_PROP / (t / math.sqrt(12))) ** 2
    Fcr = (0.658 ** (Fy / Fe)) * Fy if Fy / Fe <= 2.25 else 0.877 * Fe   # AISC 360-22 E3 (control)
    out['traba_compresion_kN'] = 2 * 0.9 * Fcr * Ag / 1e3
    out['largo_ok'] = L_HOY[0] <= L_PROP - CARRERA and L_PROP + CARRERA <= L_HOY[1]
    return out


if __name__ == '__main__':
    o = main()
    assert abs(o['serie']['ratio'] - 1) < 0.01 and o['largo_ok'] and o['N_min_todas'] > 0
    for k, v in o.items():
        print(k, {a: round(b, 2) for a, b in v.items()} if isinstance(v, dict) else (round(v, 2) if isinstance(v, float) else v))
    print('MPa→bar ×10; P_rec', round(P_REC * 10), 'P_max', round(P_MAX * 10))
