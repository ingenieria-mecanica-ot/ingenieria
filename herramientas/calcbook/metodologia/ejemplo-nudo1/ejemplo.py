"""Ejemplo de la skill verificacion-estructural: Nudo 1 (nudo inferior intermedio del puente, NS-2), cartela G8 de la
diagonal izquierda. Demanda: reporte de IDEA StatiCa «NUDO 1» (20 nov 2026), combinación LE8, DIzq = +84,0 kN
(tracción), para comparar con los resultados de IDEA. AISC 360-22 LRFD. Imprime cada paso.
Uso: python3 ejemplo.py   (desde cualquier carpeta)"""
import json, math, sys
from pathlib import Path
import numpy as np
R = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(R / 'proyectos/nomade/scrapper/memorias/puente/lib'))
sys.path.insert(0, str(R / 'herramientas/calcbook/motor'))
import aisc as mt, base as B
from cartela import Cartela

P_KN = 84.0                                   # tracción en la diagonal (IDEA LE8)
G8 = dict(poli=[(35, 60), (211.3, 60), (211.3, 132), (142.4, 204.5), (25, 204.5), (25, 70)], eb=60, ec=25,
          viga=(35, 211.3), columna=(70, 204.5), Lov=79.7)          # STEP, origen en el punto de trabajo
TH = 90 - 43.6                                # ángulo con la columna (IDEA: 43,6° con el cordón)
t, Fy, Fu, h, FEXX = 6.35, B.FY_F24, B.FU_F24, 6.0, 480.0
tubo = dict(B=80.0, t=B.K_T * 6.35, Fy=B.FY_TUBO, Fu=B.FU_TUBO)
P = [np.array(p, float) for p in G8['poli']]
u = np.array([math.sin(math.radians(TH)), math.cos(math.radians(TH))])
sW = mt.tramo_en_contorno(P, np.zeros(2), u)[1] - G8['Lov']
c = Cartela('G8', G8['poli'], t, Fy, Fu, G8['eb'], G8['ec'], TH, sW, G8['Lov'], tubo, G8['viga'], G8['columna'], K=0.5,
            n_g=np.array([0, 0, 1.]), a_g=np.r_[u, 0.0], eje_x=np.array([1., 0, 0]))
N = -P_KN                                     # convención de la librería: N > 0 compresión
ac = dict(N=N, Vip=0.0, Vop=0.0, Mip=0.0, Mop=0.0, T=0.0, F=np.zeros(3), M=np.zeros(3))
out = {}
out['geom'] = dict(theta=TH, sW=sW, lb=c.lb, lc=c.lc, abar=c.abar, bbar=c.bbar, bW=c.W['b'], Lfree=c.Lfree)
U = c.ufm(N); out['ufm'] = {k: abs(v) for k, v in U.items()}
out['eq'] = dict(H=P_KN * math.sin(math.radians(TH)), V=P_KN * math.cos(math.radians(TH)))
out['rotura'] = c.rotura_tubo(N)
Ag = out['rotura']['Ag']; out['fluencia_barra'] = dict(cap=0.9 * tubo['Fy'] * Ag / 1000, Ag=Ag)
out['corte_pared'] = c.corte_pared(N)
a = h / math.sqrt(2)
out['filete_barra'] = dict(L=4 * G8['Lov'], q=P_KN * 1000 / (4 * G8['Lov']), cap=0.75 * 0.6 * FEXX * a)
out['whitmore'] = dict(bW=c.W['b'], cap=0.9 * Fy * c.W['b'] * t / 1000)
out['pandeo'] = mt.pandeo_chapa(200000.0, Fy, t, 0.5, c.Lfree, c.W['b'] * t)
out['bloque'] = c.bloque(N)
for k, (l, Fn, Fs, M) in dict(viga=(c.lb, U['Vb'], U['Hb'], U['Mb']), columna=(c.lc, U['Hc'], U['Vc'], 0.0)).items():
    Fn, Fs, M = abs(Fn), abs(Fs), abs(M)
    qn, qs, qm = Fn * 1e3 / (2 * l), Fs * 1e3 / (2 * l), M * 1e6 * 6 / (2 * l ** 2)     # N/mm por filete (2 filetes)
    qpk = math.hypot(qn + qm, qs); qav = math.hypot(qn, qs)
    q = max(qpk, 1.25 * qav)
    Bd = mt.borde_interaccion(Fy, t, l, Fn, Fs, M)
    out['interfaz_' + k] = dict(l=l, N=Fn, V=Fs, M=M, qn=qn, qs=qs, qm=qm, qpk=qpk, qav=qav, q=q, cap=0.75 * 0.6 * FEXX * a,
                                dcr=q / (0.75 * 0.6 * FEXX * a), dcr_av=qav / (0.75 * 0.6 * FEXX * a), borde=Bd)
import verif as V
T_CORD, T_COL = B.K_T * 6.35, B.K_T * 4.75
fo = 43.0e3 / B.SEC['120X120X6.35']['A']       # compresión del cordón en LE8 (43,0 kN), para Qf
out['pared_cordon'] = V.placa_long(abs(U['Vb']) * 1e3, 120, T_CORD, B.FY_TUBO, 6.35, c.lb, fo, Fu=B.FU_TUBO)
out['pared_columna'] = V.placa_long(abs(U['Hc']) * 1e3, 50, T_COL, B.FY_TUBO, 6.35, c.lc, 0.0, Fu=B.FU_TUBO)
def cl(o):
    if isinstance(o, dict): return {k: cl(v) for k, v in o.items()}
    if isinstance(o, (list, tuple, np.ndarray)): return [cl(v) for v in o]
    if isinstance(o, (float, np.floating)): return round(float(o), 3)
    return o
json.dump(cl(out), open(Path(__file__).parent / 'resultados.json', 'w'), indent=1, ensure_ascii=False)
for k, v in cl(out).items(): print(k, v)
