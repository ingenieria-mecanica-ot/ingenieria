"""Cartela soldada a dos apoyos perpendiculares («viga» y «columna») con una barra tubular ranurada.

Geometría en el plano de la cartela, origen en el punto de trabajo (PT, intersección de ejes):
  eje x: a lo largo de la viga (apoyo 1); eje y: a lo largo de la columna (apoyo 2).
  Cara de la viga: y = eb; cara de la columna: x = ec. La barra sale del PT con ángulo θ respecto de y.
Demanda en el plano (axil de la barra): método de fuerza uniforme, AISC Design Guide 29 §4.2 (ec. 4-1, 4-2) y §5.1
(ec. 13-2 a 13-6 del Manual citadas allí). Corte y momento de la barra en el extremo, y todo lo que sale del plano,
se asignan a la interfaz más rígida (la viga): Decisión interna D-91.
Filetes de interfaz: máx(f_pico; 1,25 f_medio) (DG 29 §5.1). Bordes: interacción de DG 29 §5.1.
Cartela: Whitmore 30° (DG 29 §5.1), J4.1, J4.4 (pandeo), J4.5, bloque de corte J4-5. Barra: D3 tabla D3.1 caso 5.
"""
import math
import numpy as np
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[6] / "herramientas" / 'calcbook' / 'motor'))
import aisc as mt
import verif as V

E = 200000.0


class Cartela:
    def __init__(self, nombre, poli, t, Fy, Fu, eb, ec, th_deg, sW, Lov, tubo, viga, columna, K=1.2,
                 Lfree=None, ranura=None, n_g=None, a_g=None, eje_x=None, rigido='b'):
        """poli: contorno [(x, y)]; viga = (x0, x1) del filete sobre y = eb; columna = (y0, y1) sobre x = ec;
        tubo = dict(B, t, Fy, Fu) (t de diseño); th_deg: ángulo de la barra con el eje y (columna);
        sW: distancia del PT al extremo del tubo por el eje; Lov: solape tubo–cartela.
        rigido: interfaz que toma el momento de cierre del UFM ('b' viga, 'c' columna, 'bc' las dos).
        n_g, a_g, eje_x: vectores globales (normal de la cartela, eje de la barra saliente, eje x de la cartela)."""
        self.__dict__.update(locals()); del self.__dict__['self']
        th = math.radians(th_deg)
        self.u = np.array([math.sin(th), math.cos(th)])          # eje de la barra en el plano
        self.nn = np.array([-self.u[1], self.u[0]])
        self.P = [np.array(p, float) for p in poli]
        self.lb, self.lc = viga[1] - viga[0], columna[1] - columna[0]
        self.abar = (viga[0] + viga[1]) / 2 - ec                   # baricentro del filete de viga desde la cara de la columna
        self.bbar = (columna[0] + columna[1]) / 2 - eb             # baricentro del filete de columna desde la cara de la viga
        self.ranura = ranura or (t + 2.0)
        # Whitmore en el extremo del tubo, recortado por el contorno
        km = mt.tramo_en_contorno(self.P, sW * self.u, self.nn)
        k = min(-km[0], km[1])                              # recorte simétrico: la sección queda centrada en el eje de la barra
        self.W = mt.whitmore(tubo['B'], Lov, (-k, k))       # y el axil no le agrega momento (equilibrio)
        if Lfree is None:   # del centro de Whitmore al borde soldado más cercano, por el eje
            k = mt.tramo_en_contorno(self.P, np.zeros(2), self.u)
            Lfree = sW - max(0.0, k[0])
        self.Lfree = Lfree

    # ---------------------------------------------------------------- acción de la barra en ejes de la cartela
    def accion(self, v, F, M):
        """v: esfuerzos locales del extremo (N > 0 compresión); F, M: acción sobre el nudo en el PT (globales, kN, kN·m).
        Devuelve N [kN] (+ compresión), V_ip, V_op [kN], M_ip, M_op, T [kN·m] en el extremo del tubo (s = sW)."""
        a, n = self.a_g, self.n_g
        b = np.cross(n, a)
        Mt = np.asarray(M) - np.cross(self.sW / 1000 * a, F)          # traslado al extremo del tubo
        return dict(N=v[0], Vip=F @ b, Vop=F @ n, Mip=Mt @ n, Mop=Mt @ b, T=Mt @ a, F=F, M=Mt)

    # ---------------------------------------------------------------- modos de falla (cargas ×ν, kN y kN·m)
    def rotura_tubo(self, N):
        tb = self.tubo
        Ag = mt.area_tubo_cuadrado(tb['B'], tb['t'], 2 * tb['t'] / 0.93)
        U = mt.U_tubo_ranurado(tb['B'], tb['t'], self.t, self.Lov)
        R = mt.traccion_rotura_ranurado(tb['Fu'], Ag, tb['t'], self.ranura, U['U'])
        T = max(-N, 0.0)
        return dict(dcr=T / R['phiRn'], dem=T, cap=R['phiRn'], Ag=Ag, U=U['U'], xb=U['xb'], An=R['An'], Ae=R['Ae'])

    def filetes_tubo(self, ac, h, caso):
        """4 filetes de largo Lov sobre las dos caras de la cartela, en las dos paredes del tubo (método elástico)."""
        tb = self.tubo
        P, W = [], []
        for k in (-tb['B'] / 2, tb['B'] / 2):
            for z in (-self.t / 2, self.t / 2):
                p, w = V.segmento((self.sW, k, z), (self.sW + self.Lov, k, z)); P.append(p); W.append(w)
        P, W = np.vstack(P), np.concatenate(W)
        # ejes locales: 1 = eje de la barra, 2 = en el plano, 3 = normal
        F = np.array([-ac['N'], ac['Vip'], ac['Vop']]) * 1000
        rc = (self.sW + self.Lov / 2) / 1000
        # momento en el baricentro del grupo: M_c = M_extremo − (r_c − r_ext) × F
        Mc = np.array([ac['T'], ac['Mop'], ac['Mip']]) - np.cross(np.array([self.Lov / 2000, 0, 0]), F / 1000)
        q, i, L, c = V.grupo(P, W, F, Mc * 1e6)
        qs, ql = V.grupo_comp(P, W, F, Mc * 1e6, np.array([0.0, 0.0, 1.0]))      # cara unida: la de la chapa
        r = V.filete(q, h, caso, Fy_base=min(self.Fy, tb['Fy']))
        r.update(L=L, qs=qs, ql=ql)
        return r

    def whitmore_seccion(self, ac):
        bW = self.W['b']; t = self.t
        N = ac['N']
        Aw = bW * t
        if N < 0:
            Pc = 0.90 * self.Fy * Aw / 1000; modo = 'fluencia (J4-1)'; B = None
        else:
            B = mt.pandeo_chapa(E, self.Fy, t, self.K, self.Lfree, Aw); Pc = B['phiRn']; modo = 'pandeo (J4.4)'
        Mci = 0.90 * self.Fy * t * bW ** 2 / 4 / 1e6
        Mco = 0.90 * self.Fy * bW * t ** 2 / 4 / 1e6
        u = abs(N) / Pc + abs(ac['Mip']) / Mci + abs(ac['Mop']) / Mco
        return dict(dcr=u, bW=bW, Aw=Aw, Pc=Pc, Mci=Mci, Mco=Mco, modo=modo, pandeo=B, N=N, Mip=ac['Mip'], Mop=ac['Mop'])

    def corte_pared(self, N):
        """Corte de las paredes del tubo a lo largo de los 4 filetes de la ranura (AISC 360-22 J4.2): 4 planos Lov × t de diseño."""
        tb = self.tubo
        A = 4 * self.Lov * tb['t']
        fl = 1.00 * 0.6 * tb['Fy'] * A / 1000; ro = 0.75 * 0.6 * tb['Fu'] * A / 1000
        T = abs(N)
        cap = min(fl, ro)
        return dict(dcr=T / cap, dem=T, cap=cap, A=A, fl=fl, ro=ro, t=tb['t'], Lov=self.Lov, Fy=tb['Fy'], Fu=tb['Fu'],
                    rige='fluencia (J4-3)' if fl <= ro else 'rotura (J4-4)')

    def bloque(self, N):
        tb = self.tubo
        Agv = 2 * self.Lov * self.t; Ant = tb['B'] * self.t
        S = mt.bloque_corte(self.Fy, self.Fu, Agv, Agv, Ant)
        T = max(-N, 0.0)
        return dict(dcr=T / S['phiRn'], dem=T, cap=S['phiRn'], Agv=Agv, Ant=Ant, **S)

    def ufm(self, N):
        """Fuerzas de interfaz por UFM con el axil de la barra (P > 0 en tracción hacia afuera; el signo se aplica al final)."""
        P = abs(N)
        F = mt.ufm(P, self.th_deg, self.eb, self.ec, self.bbar, self.abar, self.rigido)
        sg = 1.0 if N < 0 else -1.0                                  # tracción: la barra tira hacia afuera
        return {k: (sg * v if k in ('Vc', 'Hc', 'Vb', 'Hb', 'Mb', 'Mc') else v) for k, v in F.items()}

    def interfaz(self, cual, ac, h, caso):
        """Filete doble de la interfaz con la viga ('b') o la columna ('c'). Fuerzas sobre la cartela en el plano
        (x, y) y fuera del plano (z). La viga recibe además el corte y los momentos del extremo de la barra (D-91)."""
        U = self.ufm(ac['N'])
        if cual == 'b':
            x0, x1 = self.viga; y = self.eb
            segs = [((x0, y, -self.t / 2), (x1, y, -self.t / 2)), ((x0, y, self.t / 2), (x1, y, self.t / 2))]
            Fp = np.array([U['Hb'], U['Vb'], 0.0])                     # Hb a lo largo de la viga, Vb normal a la cara
            Mp = np.array([0.0, 0.0, U['Mb']])
            # extremo de la barra (D-91): corte en el plano, fuera del plano y momentos, trasladados al baricentro
            ext = self.u * self.sW
            vip = ac['Vip'] * np.r_[self.nn, 0.0]
            Fe = vip + np.array([0, 0, ac['Vop']])
            Me = np.array([ac['T'] * self.u[0] + ac['Mop'] * self.nn[0], ac['T'] * self.u[1] + ac['Mop'] * self.nn[1], ac['Mip']])
            cen = np.array([(x0 + x1) / 2, y, 0.0])
            r = (np.r_[ext, 0.0] - cen) / 1000
            Fq = Fp + Fe
            Mq = Mp + Me + np.cross(r, Fe)
            l = self.lb
        else:
            y0, y1 = self.columna; x = self.ec
            segs = [((x, y0, -self.t / 2), (x, y1, -self.t / 2)), ((x, y0, self.t / 2), (x, y1, self.t / 2))]
            Fq = np.array([U['Hc'], U['Vc'], 0.0]); Mq = np.array([0.0, 0.0, -U['Mc']]); l = self.lc
        P, W = V.lineas(segs)
        qpk, i, L, c = V.grupo(P, W, Fq * 1000, Mq * 1e6)
        qs, ql = V.grupo_comp(P, W, Fq * 1000, Mq * 1e6, np.array([0.0, 1.0, 0.0]) if cual == 'b' else np.array([1.0, 0.0, 0.0]))
        qav = np.linalg.norm(Fq) * 1000 / L
        q = max(qpk, 1.25 * qav)
        r = V.filete(q, h, caso, Fy_base=self.Fy)
        r.update(qpk=qpk, qav=qav, L=L, F=Fq, M=Mq, ufm=U, l=l, qs=qs, ql=ql)
        return r

    def metal_base(self, q, rec=None):
        """Metal base junto a un filete con q [N/mm] (sin el 1,25): AISC 360-22 J2.4(a), ec. J2-2 (rotura; la fluencia va en borde()); Manual 15.ª parte 9, ec. 9-3 (chapa
        con filete en las dos caras: t/2 por filete) y 9-2 (pared que recibe, rec = dict(t, Fu), un plano por filete)."""
        cap = {'cartela': 0.75 * 0.60 * self.Fu * self.t / 2}
        if rec:
            cap['pieza que recibe'] = 0.75 * 0.60 * rec['Fu'] * rec['t']
        k = min(cap, key=cap.get)
        return dict(dcr=q / cap[k], q=q, cap=cap[k], rige=k, caps=cap)

    def borde(self, cual, rf):
        """Interacción de DG 29 §5.1 en el borde de la cartela: Mr/Mc + (Pr/Pc)² + (Vr/Vc)⁴ ≤ 1."""
        F, M = rf['F'], rf['M']
        if cual == 'b':
            Pr, Vr, l = abs(F[1]), abs(F[0]), self.lb
        else:
            Pr, Vr, l = abs(F[0]), abs(F[1]), self.lc
        Mr = abs(M[2])
        B = mt.borde_interaccion(self.Fy, self.t, l, Pr, Vr, Mr)
        return dict(dcr=B['ratio'], Pr=Pr, Vr=Vr, Mr=Mr, l=l, **B)
