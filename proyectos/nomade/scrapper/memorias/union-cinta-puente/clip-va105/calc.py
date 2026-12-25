"""Clip soldable VA 105/36/13 en los 20 deslizantes: predimensionado (A VERIFICAR, no adoptado).
Esfuerzos: RISA tal cual, por combinación (mismo COMB que rev-6/grapa.py). Geometría del clip: ficha VA 105;
lo marcado (dibujo) se midió a escala en la ficha: SUPUESTO a confirmar con la muestra.
x desde el eje del poste hacia la punta del ala, mm; N, MPa."""
import json, os, pathlib, sys
import numpy as np
AQ = pathlib.Path(__file__).resolve().parent
R6 = AQ.parent / 'rev-6'
os.chdir(R6); sys.path.insert(0, str(R6))
src = (R6 / 'grapa.py').read_text(encoding='utf-8')
g = {'__file__': str(R6 / 'grapa.py'), '__name__': 'grapa_datos'}
exec(src[:src.index('\nC = []')], g)                    # solo datos y COMB; no genera figuras
COMB, nu, TAS = g['COMB'], g['nu'], g['TAS']
CV = json.loads((g['DAT'] / 'curvas_iso5049_t20_t21.json').read_text(encoding='utf-8'))
sD = float(np.interp(0.0, CV['kappa'], CV['C_t_K4']))
XT, XP, XE = 35.5, 40.0, 100.0                         # punta del ala, cara del poste, borde del asiento
x_f, x_b, B = XT + 7, XT + 7 + 45, 71.0                # base del clip 45 x 71 a 7 del ala (ficha)
x_n = XT - 24.2                                         # punta de la tapa: brazo mayor (dibujo)
h = 14.0                                                # altura del empuje: canto superior del ala (cota)
a = 4.0                                                 # garganta (ficha)
Ls = 26.0                                               # costados: solo el tramo recto menor (dibujo; el real es mayor)
Lw = B + 2*Ls; xc = (B*x_b + 2*Ls*(x_b - Ls/2))/Lw
Iw = B*(x_b - xc)**2 + 2*(Ls**3/12 + Ls*(x_b - Ls/2 - xc)**2)
cmax = max(x_b - xc, xc - (x_b - Ls))
def cordon(c):
    up, ft = c[4], c[5]
    M = up*(xc - x_n) + ft*h
    return float(np.hypot(up/Lw + M*cmax/Iw, ft/Lw))    # N/mm, línea elástica
def asiento(c): return c[4]*(XP - x_n) + c[5]*(h + TAS/2)   # N·mm en la cara del poste
R_ap, R_mb = 0.75*0.60*480*a, 0.75*0.60*360*TAS         # AISC 360-22 J2.4 y J4.2, sin factor direccional
b1, b2 = B + 2*(x_f - XP), 200.0                        # ancho que trabaja: solo el clip (cota) / asiento entero
w1 = max(COMB, key=cordon); w2 = max(COMB, key=asiento)
F = [c for c in COMB if c[0].startswith('V2') and c[3] == 'I']; w3 = max(F, key=asiento)
el = lambda M, b: M/(b*TAS**2/6)
r = dict(cordon_Nmm=cordon(w1), U_aporte=cordon(w1)/R_ap, U_base=cordon(w1)/R_mb, comb_cordon=w1[:4],
         M_asiento=asiento(w2), comb_asiento=w2[:4],
         U_el_b1=el(asiento(w2), b1)/235, U_el_b2=el(asiento(w2), b2)/235,
         U_AISC_b1=asiento(w2)/(0.9*235*b1*TAS**2/4), U_AISC_b2=asiento(w2)/(0.9*235*b2*TAS**2/4),
         comb_fat=w3[:4], s_fat_b1=el(asiento(w3)/nu['I'], b1), s_fat_b2=el(asiento(w3)/nu['I'], b2), sD_K4_k0=sD)
r['U_fat_b1'], r['U_fat_b2'] = r['s_fat_b1']/sD, r['s_fat_b2']/sD
assert x_b + a*2**.5 < XE and R_ap < R_mb
(AQ / 'clip.json').write_text(json.dumps(r, indent=1, ensure_ascii=False), encoding='utf-8')
for k, v in r.items(): print(k, round(v, 3) if isinstance(v, float) else v)
print('n comb', len(COMB), 'xc', xc, 'b1', b1, 'nu', nu)
