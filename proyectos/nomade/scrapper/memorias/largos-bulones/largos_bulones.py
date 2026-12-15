"""Largo de los bulones M20 de las 7 uniones abulonadas del puente (borrador, a verificar).

Método (S-U26, fijado 11/12): ISO 5049-1 y CIRSOC 301 no fijan el largo ->
CIRSOC 305 Comentarios, glosario «Suficiente acoplamiento de la rosca»: extremo al menos al ras de la tuerca ->
Shigley 11.ª ed. SI, tabla 8-7: pasante L > l + H; roscado en chapa L > h + 1,5 d; ideal 1 o 2 hilos fuera (§8-3).
Espesores y piezas: STEP 10.03 del 07/12/2026 (cad/), medidos por script. Tuerca H: STEP (ISO 7414) = Shigley t.A-31.
Largo de rosca b del ISO 7412: NO leído (norma no está en la biblioteca) -> se barre b como SUPUESTO.
"""
d, P = 20.0, 2.5            # M20, paso grueso (Shigley t.8-1)
tw, H = 4.0, 18.0           # arandela ISO 7416 y tuerca ISO 7414, medidas en el STEP
L_req_rosca = 18.3          # engrane mínimo contra barrido (memorias BLT/BPJ Rev. 1, VDI 2230, S-5)
L_STEP = 60.0               # largo del STEP (ISO 7412 M20x60)
serie = [45, 50, 55, 60, 65, 70, 75, 80]   # SUPUESTO: pasos de 5 mm, a confirmar con ISO 7412 / proveedor

# Pasantes (bulón + arandela + chapas + arandela + tuerca)
pasantes = {  # unión: espesores apretados medidos en el STEP [mm]
    'U1 EI/HI junta cordón inferior (8 c/u)': [6.35, 12.7, 6.35],
    'U2 ES/HS llave de 740 (20 c/u)':         [6.35, 12.7, 6.35],
    'U3 E/H llave de 250 (4 c/u)':            [6.35, 12.7, 6.35],
}
# Roscados en chapa F-36 (bulón + arandela + chapas libres -> chapa roscada t2)
roscados = {
    'U4 BPJ empalme riel (6 c/u)':            ([9.525, 6.5], 31.75),  # alma HEB 120 6,5 (memoria BPJ); P y R del STEP
    'U5-U7 BLT/BS/BSR bridas a testera':      ([12.7], 31.75),
}

def pasante(chapas):
    l = sum(chapas) + 2 * tw
    Lmin = l + H                      # CIRSOC 305: al ras
    Lsh = (l + H + P, l + H + 2 * P)  # Shigley: 1 a 2 hilos fuera
    planos = [tw + sum(chapas[:i + 1]) for i in range(len(chapas) - 1)]  # planos de corte desde la cabeza
    return l, Lmin, Lsh, planos

def roscado(chapas, t2):
    h = tw + sum(chapas)
    return h, h + 1.5 * d, h + L_req_rosca, h + t2   # L Shigley, L por barrido, L con engrane total

if __name__ == '__main__':
    print('== Pasantes')
    for k, ch in pasantes.items():
        l, Lmin, Lsh, pl = pasante(ch)
        com = min(x for x in serie if x >= Lmin)
        print(f'{k}: l={l:.2f}  Lmin(ras)={Lmin:.2f}  Shigley 1-2 hilos={Lsh[0]:.2f}-{Lsh[1]:.2f}  '
              f'comercial min={com}  sobresale M20x{com}={com-Lmin:.2f} ({(com-Lmin)/P:.1f} hilos)  '
              f'M20x60 sobresale={L_STEP-Lmin:.2f} ({(L_STEP-Lmin)/P:.1f} hilos)  planos de corte={pl}')
        for b in (31, 35, 46):
            for L in (com, L_STEP):
                vas = L - b
                print(f'   b={b} L={L}: vástago liso {vas:.1f}; rosca dentro del agarre {l-vas:.1f} '
                      f'(>0 para poder apretar); planos en rosca: {[p for p in pl if p > vas]}')
    print('== Roscados en chapa')
    for k, (ch, t2) in roscados.items():
        h, Lsh, Lbar, Ltot = roscado(ch, t2)
        print(f'{k}: h={h:.3f}  Shigley L>{Lsh:.2f}  barrido L>={Lbar:.2f}  engrane total L>={Ltot:.2f}  '
              f'M20x60 sobresale de la chapa roscada {L_STEP-Ltot:.2f}')
        for b in (31, 35, 46):
            Lmax = h + b      # el vástago liso no puede entrar en la rosca: L - b <= h
            ok = [L for L in serie if Lsh < L <= Lmax]
            print(f'   b={b}: L máx sin trabar el vástago {Lmax:.2f}; M20x60 {"entra" if L_STEP<=Lmax else "TRABA a "+format(L_STEP-Lmax,".2f")+" mm de asentar"}; '
                  f'largos que cumplen Shigley y no traban: {ok}')
    # chequeos
    assert abs(pasante([6.35, 12.7, 6.35])[0] - 33.4) < 1e-9   # agarre de la memoria EI/HI Rev. 5
