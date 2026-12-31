"""Ejemplo de la skill verificacion-estructural: grupo de bulones del empalme del riel HEB 120 (cubrejunta del alma).

Datos: geometría y esfuerzos de la memoria UA-4 (proyectos/nomade/scrapper/memorias/puente/uniones/UA4-empalme-BPJ).
Un solo estado de carga (el de mayor corte en la junta). Unidades: kN, mm, MPa.
Uso: python3 ejemplo.py  (imprime y escribe resultados.json)
"""
import json, math, sys
from pathlib import Path

R = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(R / 'proyectos/nomade/scrapper/memorias/puente/uniones/UA4-empalme-BPJ'))
import calc as U

rec = max(U.registros(), key=lambda r: abs(r['Vy']))          # estado con mayor corte vertical en la junta
P, V = float(rec['N']), abs(float(rec['Vy']))                 # compresión del riel y corte vertical [kN]
n, s = len(U.s_b), U.s_b[1] - U.s_b[0]                        # 3 bulones por lado, paso 60
e = sum(U.s_b) / n                                            # del plano de la junta al centro del grupo (95)

# reparto elástico (Manual AISC 15.ª, parte 7): corte directo + momento V·e
r_p = V / n
Ip = sum((x - e) ** 2 for x in U.s_b)                         # mm²
r_m = V * e * max(abs(x - e) for x in U.s_b) / Ip
r_u = r_p + r_m                                               # bulón extremo: los dos son verticales y se suman
assert abs(r_u - U.kV * V) < 1e-9

d, Ab = U.d_b, U.Ab
corte = 0.75 * U.Fnv * Ab * 2 / 1e3                           # J3-1, dos planos de corte
lc_w = U.lim_web - U.dhw / 2                                  # luz libre vertical en el alma, hasta el ala
apl_w = min(2.4 * d * U.tw * U.FuW, 1.2 * lc_w * U.tw * U.FuW) * 0.75 / 1e3      # J3-6a y J3-6c
lc_p = U.hp / 2 - U.dhP / 2                                   # luz libre vertical en la chapa exterior
apl_p = min(2.4 * d * U.tP * U.FuP, 1.2 * lc_p * U.tP * U.FuP) * 0.75 / 1e3
efec = min(corte, apl_w)                                      # resistencia efectiva del bulón (Manual, parte 7)

# AISC 360-22 J1.4(b)(1): empalme a tracción con el 50 % de la compresión
T14 = 0.5 * P
lc_ext, lc_int = U.s_b[0] - U.dhw / 2, s - U.dhw
r14 = [min(2.4 * d * U.tw * U.FuW, 1.2 * lc * U.tw * U.FuW) * 0.75 / 1e3 for lc in (lc_ext, lc_int, lc_int)]
out = dict(estado=dict(pos=rec['pos'], lc=int(rec['lc']), barra=rec['m']), P=P, V=V, n=n, s=s, e=e, r_p=r_p, Ip=Ip, r_m=r_m, r_u=r_u,
           corte=corte, dcr_corte=r_u / corte, lc_w=lc_w, apl_w=apl_w, dcr_apl_w=r_u / apl_w, lc_p=lc_p, apl_p=apl_p,
           dcr_apl_p=r_u / apl_p, efectiva=efec, T14=T14, r14=r14, dcr_14_alma=T14 / sum(r14), dcr_14_bulon=T14 / n / corte,
           sin_contacto=dict(por_bulon=P / n, dcr_alma=P / sum(r14)),
           idea=dict(N=164.0, por_norma=U.kV * 1.6, sin_contacto=164.0 / n, idea='25,7 a 46,8'))
json.dump(out, open(Path(__file__).with_name('resultados.json'), 'w'), indent=1, default=float)
for k, v in out.items():
    print(k, [round(x, 2) for x in v] if isinstance(v, list) else ({a: (round(b, 2) if isinstance(b, float) else b) for a, b in v.items()} if isinstance(v, dict) else round(v, 3)))
