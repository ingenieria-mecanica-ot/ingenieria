"""Fatiga de la unión cinta–puente por AISC 360-22 Apéndice 3 (rige, D-UC6), con el rango y los ciclos del puente (D-125, D-127). Salida: fatiga.json.
Rango: máximo menos mínimo del mismo punto entre las 7 posiciones del carro y las LC 8 a 17 (caso I ÷ 1.5); en los deslizantes, también las
posiciones del poste simétrico. Los fijos no tienen simétrico. Ciclos y tensiones admisibles: memorias/puente/lib/fatiga.py."""
import json, lzma, math as m, sys
from pathlib import Path
import numpy as np
H = Path(__file__).resolve().parent; sys.path.insert(0, str(H.parents[1]/'puente/lib'))
from fatiga import fsr, rango, rfil, N1, N2, LCS
import clip as CL
PF = json.load(lzma.open(H/'v28_postes.json.xz', 'rt')); IF = json.load(lzma.open(H/'v28_iface.json.xz', 'rt')); PIE = json.load(open(H/'v28_pie.json'))
POS = ['IZQUIERDA', 'DERECHA', 'CENTRADO', 'IZQUIERDA-CENTRO', 'DERECHA-CENTRO', 'RUEDA IZQ - CENTRO DERECHO', 'RUEDA DER - CENTRO IZQUIERDO']
SIM = dict(M267='M290', M270='M292', M273='M294', M276='M296', M282='M298', M284='M300', M286='M302', M288='M304', M646='M647', M648='M649')
SIM |= {b: a for a, b in SIM.items()}
FIJO = ('M306', 'M308'); DESL = tuple(sorted(SIM)); VAR = ('Piston',)
RS, RI = np.array([1, -1, 1, -1, 1, -1.]), np.array([-1., 1, 1])       # reflejo en x: Vy (= −X), T y Mz del poste; Fx de la interfaz
def leer(D, p, f, var):
    """f(esfuerzos en N y N·mm o fuerzas en N, ÷ 1.5) por [estado, LC, punto(, 3)]; estados: 7 posiciones y 7 del simétrico."""
    out = []
    for q, s in ((p, 0), *(((SIM[p], 1),) if p in SIM else ())):
        for c in POS:
            v = np.array([D(c, q, l) for l in LCS]); r = RS if v.shape[1] == 6 else RI
            out.append(f((v*r if s else v)/1.5))
    return np.stack(out)
U6 = np.array([1e3]*3 + [1e6]*3)
poste = lambda var, e: lambda c, p, l: np.array(PF[f'{var}_{c}'][p][str(e)][str(l)])*U6
pie = lambda var, k: lambda c, p, l: np.array(PIE[f'{var}_{c}'][p][str(l)][k])*U6
ifz = lambda var: lambda c, p, l: np.array(IF[f'{var}_{c}'][p][str(l)])*1e3
def peor(casos, cat, w=None, tp=None):
    """casos: (barra, etiqueta, tensiones [estado, LC, punto(, 3)]). Punto de mayor uso."""
    B_ = None
    for p, e, v in casos:
        dS, dQ, hi, lo = rango(v); n = np.where(dQ > .25*dS, N2, N1); F = np.array([fsr(cat, x, w, tp)[0] for x in n])
        if cat == 'C2': F = np.minimum(F, [fsr('C', x)[0] for x in n])
        u = dS/F; k = int(u.argmax())
        if B_ is None or u[k] > B_['U']:
            j = lambda x: None if v.ndim == 4 else np.unravel_index(int(np.abs(v[..., k] - x).argmin()), v.shape[:2])
            B_ = dict(donde=[None if q is None else (LCS[q[1]], POS[q[0] % 7], bool(q[0] > 6)) for q in (j(hi[k]), j(lo[k]))], U=float(u[k]), dS=float(dS[k]), dQ=float(dQ[k]), n=float(n[k]), FSR=float(F[k]), hi=float(hi[k]), lo=float(lo[k]), barra=p, est=e, cat=cat, vec=v.ndim == 4)
    return B_
SG = [(a, b) for a in (1, -1) for b in (1, -1)]
# tubo 80×80 con espesor de diseño 0.93·6.35 y radio exterior 2t (AISC B4.2)
t = .93*6.35; r = 2*t
def _tubo():
    f = lambda b, c: (b*b - (4 - m.pi)*c*c, b**4/12 - 4*(c**4/12 + c*c*(b/2 - c/2)**2 - (c**4*(m.pi/16 - 4/(9*m.pi)) + m.pi*c*c/4*(b/2 - c + 4*c/(3*m.pi))**2)))
    (A1, I1), (A2, I2) = f(80, r), f(80 - 2*t, r - t); return A1 - A2, (I1 - I2)/40
AT, ST = _tubo(); assert abs(AT - 1664) < 25 and 34e3 < ST < 39e3      # t.1-12 del Manual, HSS 3-1/8 aprox.: control de orden
esq = lambda v: np.stack([-v[:, 0]/AT + a*v[:, 4]/ST + b*v[:, 5]/ST for a, b in SG], -1)
def garganta(cat_w):                                                    # contorno 80×80 del filete asiento–poste
    a = .707*cat_w; fl = 54.6; Lw = 4*fl; Iw = 2*fl*40**2 + 2*fl**3/12      # partes planas del contorno, como en el chequeo estático
    def f(v):
        T_ = np.abs(v[:, 3])*40/(2*Iw)                                    # torsión, sumada siempre al corte (lado seguro)
        c = lambda V: np.where(V >= 0, 1, -1)*(np.abs(V)/Lw + T_)
        return np.stack([np.stack([(-v[:, 0]/Lw + (x*v[:, 4] + y*v[:, 5])*40/Iw)/a, c(v[:, 1])/a, c(v[:, 2])/a], -1) for x, y in SG], 1)
    return f
def todos(P, D, f, est=(None,)): return [(p, e, leer(D(v, e) if e is not None else D(v), p, f, v)) for v in VAR for p in P for e in est]
R = {}
R['F1'] = peor(todos(FIJO, poste, esq, (1, 2, 3, 4, 5)), 'E'); R['F2'] = peor(todos(DESL, poste, esq, (1, 2, 3, 4, 5)), 'E')
R['F3'] = peor(todos(FIJO, poste, lambda v: (v[:, 5:6]/80/(.707*6*144)), (1, 2)), 'F')
R['F11'] = peor(todos(FIJO, pie, esq, (0, 1)), 'E')
R['F12'] = peor(todos(FIJO, poste, garganta(6), (4, 5)), 'F'); R['F12b'] = peor(todos(DESL, poste, garganta(6), (4, 5)), 'F')
EC, HB = (json.load(open(H/'checks.json'))['geo'][k] for k in ('e_c', 'h_b'))
for g, P, tc, ta, sx in (('fijo', FIJO, 12.7, 12.7, 'A'), ('desl', DESL, CL.TCV, CL.TAS, 'bC')):
    def Mv(v, g=g):                                                      # momento al pie: sin saber el sentido de empuje se toman los dos
        F = v[:, 2]; k = lambda s: np.where(F*s >= 0, F*EC, F*HB if g == 'fijo' else 0.)
        return np.stack([k(1), k(-1)], -1)
    a = .707*6; lev = tc + 4
    R['F6'+sx] = peor(todos(P, ifz, lambda v: Mv(v)/(200*tc**2/6)), 'C2', 6, tc)
    R['F10'+sx] = peor(todos(P, ifz, lambda v: Mv(v)/(200*ta**2/6)), 'C')
    R['F5'+sx] = peor(todos(P, ifz, lambda v: np.stack([np.stack([Mv(v)[:, j]/(200*lev*a), v[:, 2]/(400*a), v[:, 0]/(400*a)], -1) for j in (0, 1)], 1)), 'F')
# base del poste: grupo de filetes poste–TS (S3), filete cartela–poste (S8b) y cartela G10 (S8c), con la geometría de la resistencia (calc.py)
A6, FLE = .707*6, 40.; AW = 2*A6*FLE + 4*A6*55; IW = 2*A6*FLE*40**2 + 4*A6*(105**3 - 50**3)/3; TG = .93*6.35
def base(v):                                                            # extremo de la cartela (105) y frente (40), a cada lado
    c = lambda y, V, A: np.stack([-v[:, 0]/AW + y*v[:, 4]/IW, V/A], -1)
    return np.stack([c(105, v[:, 2], 4*A6*55), c(-105, v[:, 2], 4*A6*55), c(40, v[:, 1], 2*A6*FLE), c(-40, v[:, 1], 2*A6*FLE)], 1)
fc = lambda v: np.stack([(-v[:, 0]/AW + k*v[:, 4]*77.5/IW)*2*A6*55 for k in (1, -1)], -1)      # fuerza de cada cartela
for g, P in (('A', FIJO), ('b', DESL)):
    R['FG'+g] = peor(todos(P, poste, base, (1, 2)), 'F')
    R['FH'+g] = peor(todos(P, poste, lambda v: fc(v)[..., None]*np.array([6*37.5/(2*A6*55**2), 1/(2*A6*55)]), (1, 2)), 'F')
    R['FI'+g] = peor(todos(P, poste, lambda v: fc(v)*6*37.5/(TG*55**2), (1, 2)), 'C2', 6, TG)
# bulones M20 del fijo: pretensados (t.J3.1M), 20 % de la fuerza aplicada (3.4(b)), palanca ×2 como en la resistencia
AN = lambda d, p: m.pi/4*(d - .9382*p)**2                               # (A-3-7M)
A20, A16 = AN(20, 2.5), AN(16, 2.)
tb = lambda v: np.stack([np.maximum(0, k*(v[:, 2]/2 + j*v[:, 4]/HB/2)) for k in (1, -1) for j in (1, -1)], -1)*2*.2/A20
R['FB'] = peor(todos(FIJO, poste, tb, (5,)), 'G')
# clip: levantamiento y empuje
q7 = lambda v: [(None,)*4 + (max(0., -x[1]), abs(x[2]), abs(x[0])) for x in v]
R['CWf'] = peor(todos(DESL, ifz, lambda v: np.array([[CL.cordon(q)[0]/CL.a] for q in q7(v)])), 'F')
R['CAf'] = peor(todos(DESL, ifz, lambda v: np.array([[CL.Mo(q)/CL.SA] for q in q7(v)])), 'C')
R['CEf'] = peor(todos(DESL, ifz, lambda v: np.array([[CL.voladizo(q, True)/CL.SA] for q in q7(v)])), 'E')      # cara del poste (x = 40)
up = lambda v: np.maximum(0, -v[:, 1:2])
# Tapa y bulón del clip: cada rango con sus ciclos (I-R8a). N1 pasadas del carro con el rango total y N2 rangos con el carro quieto, sumados por
# Palmgren-Miner (Shigley 11.ª ed. §6-17) en un rango equivalente a N1 ciclos; el rango chico se cuenta aunque esté bajo el umbral F_TH.
def equivalente(g, cat):
    c = []
    for p in DESL:
        x = peor(todos((p,), ifz, lambda v: up(v)*g), cat); x['dE'] = (x['dS']**3 + N2/N1*x['dQ']**3)**(1/3); x['n'], x['FSR'] = N1, fsr(cat, N1)[0]; x['U'] = x['dE']/x['FSR']; c.append(x)
    return max(c, key=lambda x: x['U'])
R['CTf'] = equivalente((64 - 11.3)/700, 'D'); R['CMf'] = equivalente((87 - 11.3)/(87 - 64)/A16, 'G')
assert abs(R['CTf']['U'] - .720) < .005     # control a mano: (128.0³ + 11.43·35.2³)^(1/3)/190.9

# ================================================================== chequeos para la memoria
from pasos_tex import paso, L, B, MPa
CFT = dict(C=(4.4, 69, 'C'), D=(2.2, 48, 'D'), E=(1.1, 31, 'E'), G=(.39, 48, 'G'))
T = {  # id: título, caso de la t.A-3.1, qué se verifica, texto y fórmula de la tensión
 'F1': ('Fatiga: poste fijo, pies de filete de cartelas y cubrejuntas', '7.1', 'Las cartelas y cubrejuntas soldadas al poste cortan el flujo de tensiones; ahí empieza la fisura.', 'esq'),
 'F2': ('Fatiga: poste deslizante, pies de filete de cartelas y cubrejuntas', '7.1', 'Las cartelas y cubrejuntas soldadas al poste cortan el flujo de tensiones; ahí empieza la fisura.', 'esq'),
 'F3': ('Fatiga: garganta de las cubrejuntas del fijo', '8.2', 'La garganta del filete de las cubrejuntas recibe el corte del momento longitudinal.', 'cub'),
 'F11': ('Fatiga: TS bajo el poste fijo, pies de los filetes del poste', '7.1', 'La flexión de la TS (barra M42) pasa por los pies de los filetes del poste.', 'esq'),
 'F12': ('Fatiga: filete asiento–poste del fijo', '8.2', 'El filete asiento–poste recibe toda la carga de la cinta.', 'gar'),
 'F12b': ('Fatiga: filete asiento–poste del deslizante', '8.2', 'El filete asiento–poste recibe toda la carga de la cinta.', 'gar'),
 'F6A': ('Fatiga: chapa vertical ½″ del fijo, pie y raíz de los filetes', '5.7', 'La chapa vertical se dobla con el empuje transversal de la cinta; puede fisurarse en el pie o desde la raíz del filete.', 'chv'),
 'F10A': ('Fatiga: asiento del fijo, pie de los filetes de la chapa vertical', '5.8', 'El asiento recibe el momento de la chapa vertical en el pie de sus filetes.', 'chv'),
 'F5A': ('Fatiga: garganta del filete chapa vertical–asiento del fijo', '8.2', 'El filete lleva al asiento el momento y el corte de la chapa vertical.', 'fil'),
 'F6bC': ('Fatiga: chapa vertical ⅜″ del deslizante, pie y raíz de los filetes', '5.7', 'La chapa vertical se dobla con el empuje transversal de la cinta; puede fisurarse en el pie o desde la raíz del filete.', 'chv'),
 'F10bC': ('Fatiga: asiento del deslizante, pie de los filetes de la chapa vertical', '5.8', 'El asiento recibe el momento de la chapa vertical en el pie de sus filetes.', 'chv'),
 **{k+g: (f'Fatiga: {t} ({n})', c, q, f) for g, n in (('A', 'fijo'), ('b', 'deslizante')) for k, t, c, q, f in (
   ('FG', 'grupo de filetes poste–TS', '8.2', 'Los filetes del pie del poste y de sus cartelas pasan toda la carga a la TS.', 'gb'),
   ('FH', 'filete cartela–poste', '8.2', 'El filete doble de la cartela G10 toma la fuerza de la cartela con su excentricidad.', 'fcp'),
   ('FI', 'cartela G10, pie y raíz de los filetes', '5.7', 'La cartela G10 se flexiona en la línea de soldadura.', 'gc'))},
 'F5bC': ('Fatiga: garganta del filete chapa vertical–asiento del deslizante', '8.2', 'El filete lleva al asiento el momento y el corte de la chapa vertical.', 'fil'),
 'FB': ('Fatiga: bulones M20 del fijo', '8.5', 'La tracción de los bulones cambia cuando la cinta tira de la chapa vertical.', 'bul'),
 'CTf': ('Fatiga: tapa del clip, borde del agujero del bulón', '1.5', 'El levantamiento de la cinta flexiona la tapa, que pierde sección en el agujero del bulón.', 'tap'),
 'CMf': ('Fatiga: bulón M16 del clip', '8.5', 'La tapa hace palanca sobre el bulón cada vez que la cinta se levanta.', 'm16'),
 'CWf': ('Fatiga: cordón de la base del clip', '8.2', 'El cordón cambia de tensión cada vez que la cinta se levanta y vuelve a apoyar.', 'clw'),
 'CEf': ('Fatiga: asiento ½″ del deslizante, pie del filete del poste', '7.1', 'El levantamiento dobla el asiento junto al filete que lo une al poste.', 'cle'),
 'CAf': ('Fatiga: asiento ½″ en el voladizo bajo el clip', '7.1', 'El voladizo del asiento se dobla con cada levantamiento, junto a los cordones del clip y del poste.', 'cla')}
FORM = {
 'esq': ('Tensión en las 4 esquinas del tubo, con espesor de diseño 0.93·6.35.', r'\sigma &= \Big(-\frac{N}{A}\pm\frac{M_y}{S}\pm\frac{M_z}{S}\Big)\frac{1}{1.5},\qquad A = %.0f\,\mathrm{mm^2},\ S = %s\,\mathrm{mm^3}' % (AT, L(ST, 0)), 'AISC 360-22 B4.2, Ap. 3 §3.2'),
 'cub': ('Fuerza de la cubrejunta en la garganta de 144 mm.', r'\tau &= \frac{M_z/80}{0.707\cdot6\cdot144}\cdot\frac{1}{1.5}', 'AISC 360-22 Ap. 3 §3.2'),
 'gar': ('Resultante de la tensión normal y del corte en la garganta del contorno del poste (partes planas, como en la resistencia). El rango es la mayor diferencia entre dos estados, tomada como vector.', r'f &= \frac{1}{1.5\,a}\sqrt{\Big(-\frac{N}{L_w}\pm\frac{(M_y\pm M_z)\,40}{I_w}\Big)^2+f_{vy}^2+f_{vz}^2},\qquad a = 0.707\cdot6', 'AISC 360-22 Ap. 3 §3.2, t.A-3.1 caso 8.2'),
 'chv': ('Momento del empuje transversal en el pie, sobre los 200 mm de ancho. No se conoce qué signo de $F_t$ empuja la chapa: se calculan los dos y se informa el peor.', r'\sigma &= \frac{F_t\,e}{200\,t^2/6}\cdot\frac{1}{1.5}', 'AISC 360-22 Ap. 3 §3.2'),
 'fil': ('Resultante del momento, del corte transversal y del corte a lo largo en los dos filetes de 6 (200 mm cada uno). Rango vectorial.', r'f &= \frac{1}{1.5}\sqrt{\Big(\frac{F_t\,e}{200\,(t+4)\,a}\Big)^2+\frac{F_t^2+F_x^2}{(400\,a)^2}},\qquad a = 0.707\cdot6', 'AISC 360-22 Ap. 3 §3.2, t.A-3.1 caso 8.2'),
 'bul': ('Bulones pretensados con el apriete de la t.J3.1M: se cuenta el 20 % de la tracción de servicio. La palanca se cubre tomando el doble de la tracción.', r'f_t &= \frac{0.20\cdot2}{A_t}\Big(\frac{V_z}{2}+\frac{M_y}{2\cdot50}\Big)\frac{1}{1.5},\qquad A_t = \frac{\pi}{4}(20-0.9382\cdot2.5)^2 = %.0f\,\mathrm{mm^2}' % A20, 'AISC 360-22 Ap. 3 §3.4(b), (A-3-7M)'),
 'clw': ('Fuerza por milímetro del mismo grupo de cordones de la resistencia.', r'f &= \frac{q}{a}\cdot\frac{1}{1.5},\qquad a = 0.707\cdot6', 'AISC 360-22 Ap. 3 §3.2, t.A-3.1 caso 8.2'),
 'tap': ('Voladizo desde la nariz (11.3 del eje del poste) hasta el bulón (64), con el módulo resistente de la sección con agujero, 700 mm³.', r'\sigma &= F_{up}\cdot\frac{64-11.3}{700}\cdot\frac{1}{1.5}', 'AISC 360-22 Ap. 3 §3.2'),
 'm16': ('Palanca de la tapa apoyada en su talón (87 del eje del poste). No se descuenta el pretensado.', r'f_t &= F_{up}\cdot\frac{87-11.3}{87-64}\cdot\frac{1}{A_t}\cdot\frac{1}{1.5},\qquad A_t = \frac{\pi}{4}(16-0.9382\cdot2)^2 = %.0f\,\mathrm{mm^2}' % A16, 'AISC 360-22 Ap. 3 §3.4, (A-3-7M)'),
 'cle': ('Mismo voladizo, en la cara del poste ($x$ = 40), donde termina el filete asiento–poste.', r'\sigma &= \frac{M_{x=40}}{80\cdot12.7^2/6}\cdot\frac{1}{1.5}', 'AISC 360-22 Ap. 3 §3.2'),
 'gb': ('Mismo grupo de la resistencia ($A_w$, $I_w$). Se evalúan el extremo de la cartela, a 105 del eje, y el frente, a 40. Rango vectorial.', r'f &= \frac{1}{1.5}\sqrt{\Big(-\frac{N}{A_w}\pm\frac{M_y\,y}{I_w}\Big)^2+f_v^2},\qquad f_v = \frac{V_z}{4\,a\,55}\ \text{o}\ \frac{V_y}{2\,a\,40}', 'AISC 360-22 Ap. 3 §3.2, t.A-3.1 caso 8.2'),
 'fcp': ('Fuerza de la cartela en el centro de su filete (77.5 del eje), con brazo 37.5. Rango vectorial.', r'F_c &= \Big(-\frac{N}{A_w}\pm\frac{77.5\,M_y}{I_w}\Big)\frac{2\,a\,55}{1.5},\qquad f = \sqrt{\Big(\frac{6\,F_c\,37.5}{2\,a\,55^2}\Big)^2+\Big(\frac{F_c}{2\,a\,55}\Big)^2}', 'AISC 360-22 Ap. 3 §3.2, t.A-3.1 caso 8.2'),
 'gc': ('Flexión de la cartela en la línea de soldadura, con espesor de diseño 0.93·6.35 = 5.91.', r'\sigma &= \frac{6\,F_c\,37.5}{t_d\,55^2},\qquad F_c = \Big(-\frac{N}{A_w}\pm\frac{77.5\,M_y}{I_w}\Big)\frac{2\,a\,55}{1.5}', 'AISC 360-22 Ap. 3 §3.2'),
 'cla': ('Flexión del voladizo, con el mismo momento y la misma sección de 80 × 12.7 de la resistencia.', r'\sigma &= \frac{M}{80\cdot12.7^2/6}\cdot\frac{1}{1.5}', 'AISC 360-22 Ap. 3 §3.2')}
CASO_T = {'1.5': 'pieza con agujeros, en la sección neta', '7.1': 'placa soldada con filetes a un elemento cargado', '8.2': 'corte en la garganta de cualquier filete', '5.7': 'chapa cargada con un par de filetes transversales', '5.8': 'metal base en el pie de filetes transversales de una chapa traccionada o flexionada', '8.5': 'bulones a tracción'}
OBS = {'F1': ' El accesorio mide más de 12 veces su espesor a lo largo de la tensión: categoría E.', 'F2': ' El accesorio mide más de 12 veces su espesor a lo largo de la tensión: categoría E.', 'F11': ' El poste mide 80 a lo largo de la TS, más de 12 veces la pared: categoría E.',
       'CTf': ' El par de 175 N·m no llega al pretensado de la norma: se toma como agujero abierto.', 'CEf': ' El poste mide 80 a lo largo de la tensión, más de 12 veces su pared: categoría E.', 'CAf': ' La base del clip mide 45 en la dirección de la tensión, menos de 50: categoría C.'}
def fsr_tex(x, tp):
    n = f"{x['n']/1e6:.1f}\\times10^6" if x['n'] > 1e6 else f"{x['n']/1e5:.2f}\\times10^5"; r = B(x['FSR'], 1)
    if x['cat'] == 'F': return r'F_{SR} &= 690\Big(\frac{1.5}{n}\Big)^{0.167} = 690\Big(\frac{1.5}{%s}\Big)^{0.167} = %s \ge 55' % (n, r), '(A-3-2M)'
    if x['cat'] == 'C2':
        return r'R_{FIL} &= \frac{0.103+1.24\,w/t_p}{t_p^{0.167}} = \frac{0.103+1.24\cdot6/%s}{%s^{0.167}} = %s \\\\ F_{SR} &= 6900\,R_{FIL}\Big(\frac{4.4}{n}\Big)^{0.333} = 6900\cdot%s\Big(\frac{4.4}{%s}\Big)^{0.333} = %s' % (L(tp, 2), L(tp, 2), L(rfil(6, tp), 3), L(rfil(6, tp), 3), n, r), '(A-3-5M), (A-3-6M)'
    c, th, _ = CFT[x['cat']]
    return r'F_{SR} &= 6900\Big(\frac{%s}{n}\Big)^{0.333} = 6900\Big(\frac{%s}{%s}\Big)^{0.333} \ge F_{TH} = %d,\qquad F_{SR} = %s' % (c, c, n, th, r), '(A-3-1M)'
def lugar(q): return 'LC %d, carro en %s%s' % (q[0], q[1].lower(), ' (poste simétrico)' if q[2] else '')
OUT = []
for i, (tit, cs, que, f) in T.items():
    x = R[i]; tp = 12.7 if i == 'F6A' else TG if i[:2] == 'FI' else 9.525; e, q, r = FORM[f]
    pk = max(abs(x['hi']), abs(x['lo'])); lim = .66*(220 if f in ('esq', 'gc') else 235)
    if pk > lim and f not in ('gar', 'fil', 'clw', 'cub', 'bul', 'gb', 'fcp', 'm16'): raise SystemExit(f'{i}: pico sobre 0.66 Fy')
    en = (f"Barras {x['barra']} y {SIM[x['barra']]} (postes simétricos)" if x['barra'] in SIM else f"Barra {x['barra']}") + (f", estación {x['est']}" if f != 'esq' and x['est'] or f == 'esq' and i != 'F11' else '') if i != 'F11' else f"Barra M42 al pie del poste {x['barra']}"
    rg = (r'\Delta\sigma &= %s-(%s) = %s' % (L(x['hi'], 2), L(x['lo'], 2), B(x['dS']))) if not x['vec'] else r'\Delta f &= \max\,|\vec f_i-\vec f_j| = %s' % B(x['dS'])
    don = f" Máximo: {lugar(x['donde'][0])}; mínimo: {lugar(x['donde'][1])}." if x['donde'][0] else ''
    n2 = x['n'] > 1e6; ft, fr = fsr_tex(x, tp)
    cat = {'C2': "C'' (raíz) y C (pie); gobierna la raíz" if x['FSR'] < fsr('C', x['n'])[0] else "C (pie) y C''"}.get(x['cat'], x['cat'])
    P = [paso('Tensión de servicio', e + ' Cargas del caso I divididas por 1.5.', q, ref=r),
         paso('Rango de tensión', f'Máximo menos mínimo del mismo punto entre las 7 posiciones del carro y las LC 8 a 17. {en}.{don}', rg, ref='AISC 360-22 Ap. 3 §3.1; Decisión interna D-127' if x['barra'] in SIM else 'AISC 360-22 Ap. 3 §3.1'),
         paso('Cantidad de ciclos', 'Rango con el carro quieto, que se repite en cada pasada del puente: %s MPa, %s 0.25 veces el total.' % (L(x['dQ']), 'más de' if n2 else 'no llega a'), r'n &= %s' % (r'1.2\times10^6' if n2 else r'1.05\times10^5'), ref='Decisión interna D-125'),
         paso('Rango admisible', f"Caso {cs} de la t.A-3.1 ({CASO_T[cs]}), categoría {cat}.{OBS.get(i, '')}", ft, ref='AISC 360-22 Ap. 3 §3.3 ' + fr if cs != '8.5' else 'AISC 360-22 Ap. 3 §3.4, (A-3-1M)'),
         paso('Uso', 'Verifica si es menor o igual que 1.', r'U &= \frac{%s}{F_{SR}} = \frac{%s}{%s} = %s' % (r'\Delta\sigma' if not x['vec'] else r'\Delta f', L(x['dS']), L(x['FSR']), B(x['U'], 2, '')), ref='AISC 360-22 Ap. 3 §3.3')]
    dem = x['dS']
    if 'dE' in x:                                                        # cada rango con sus ciclos
        dem = x['dE']
        P[2:3] = [paso('Cantidad de ciclos', 'El rango total aparece una vez por pasada del carro. Con el carro quieto se repite un rango menor, de %s MPa (%.3f veces el total). Como sus ciclos son otros, cada rango se cuenta por separado (I-R8a).' % (L(x['dQ']), x['dQ']/x['dS']), r'n_1 &= 1.05\times10^5\ (\Delta\sigma),\qquad n_2 = 1.2\times10^6\ (\Delta\sigma_q = %s\,\mathrm{MPa})' % L(x['dQ']), ref='Decisión interna D-125'),
                  paso('Rango equivalente', 'Suma del daño de los dos rangos (Palmgren–Miner), llevada a $n_1$ ciclos.', r'\Delta\sigma_e &= \Big(\Delta\sigma^3+\frac{n_2}{n_1}\Delta\sigma_q^3\Big)^{1/3} = \Big(%s^3+\frac{1.2\times10^6}{1.05\times10^5}\cdot%s^3\Big)^{1/3} = %s' % (L(x['dS']), L(x['dQ']), B(x['dE'])), ref='Shigley, 11.ª ed., §6-17; Interpretación I-R8a')]
        P[-1] = paso('Uso', 'Verifica si es menor o igual que 1.', r'U &= \frac{\Delta\sigma_e}{F_{SR}} = \frac{%s}{%s} = %s' % (L(x['dE']), L(x['FSR']), B(x['U'], 2, '')), ref='AISC 360-22 Ap. 3 §3.3')
    OUT.append(dict(id=i, titulo=tit, ref=f'AISC 360-22 Ap. 3, t.A-3.1 caso {cs}', que=que, U=round(x['U'], 4), dem=f"{dem:.1f}~MPa", cap=f"{x['FSR']:.1f}~MPa", tipo='fatiga', pasos=P, eq='', Uc=None, FS=None, nu_cota=False, nota='',
                    comb=f"{en} · caso I ÷ 1.5 · LC 8 a 17, 7 posiciones del carro", fuente='V28', cat=x['cat'], n=x['n']))
json.dump(dict(checks=OUT, info={}), open(H/'fatiga.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1, default=lambda o: o.item())
if __name__ == '__main__':
    print('A, S diseño', round(AT), round(ST))
    for k, x in R.items(): print(k, x['cat'], f"U={x['U']:.3f} dS={x['dS']:.1f} dQ={x['dQ']:.1f} n={x['n']:.3g} FSR={x['FSR']:.1f} hi={x['hi']:.1f} lo={x['lo']:.1f}", x['barra'], x['est'], x.get('miner', ''))
