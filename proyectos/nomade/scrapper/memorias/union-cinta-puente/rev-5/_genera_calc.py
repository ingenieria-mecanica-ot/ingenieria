"""Genera rev-5/calc.py a partir de rev-4/calc.py con los cambios de la Rev. 5 (se conserva para trazabilidad).
Cambios: geometría de los STEP UCP Fijo/Móvil del 10/12 20:59; contacto UPN–chapa desde el calce; retroceso de F_t por el
bulón (brazo h_b = 50); W7 del fijo = 6; asiento del fijo 94; brazo de M_y de los bulones del fijo = h_b; rótulos de e_v;
solo las dos opciones finales (A: fijo ½″, C: deslizante 6,35); bloque de control Shigley (9.ª ed.)."""
from pathlib import Path
H = Path(__file__).resolve().parent
s = (H.parent / 'rev-4' / 'calc.py').read_text(encoding='utf-8')

def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:80])
    s = s.replace(a, b)

rep('"""Unión cinta–puente, Rev. 4 (9 dic 2026, EN CURSO, a verificar)',
    '"""Unión cinta–puente, Rev. 5 (10 dic 2026, a verificar). Generado por _genera_calc.py desde rev-4/calc.py.\n'
    'Rev. 5: geometría de los STEP UCP Fijo y Móvil del 10/12 20:59 (asiento 94 × 200, chapa vertical 80 × 200, calce 20 × 180\n'
    'a 15 de la cara interior de la chapa, bulones a 50 sobre el asiento); retroceso de F_t por el bulón; control Shigley.\n\n'
    'Historia (Rev. 4, 9 dic 2026)')
rep("HERE = Path(__file__).parent", "HERE = Path(__file__).parent\nDAT = HERE.parent / 'rev-4'          # datos de RISA y curvas: los de la Rev. 4, sin copiar")
for f in ("open(HERE / 'curvas_iso5049_t20_t21.json')", "gzip.open(HERE / f'postes_v2{_S}.json.gz', 'rt')",
          "gzip.open(HERE / f'iface_v2{_S}.json.gz', 'rt')", "open(HERE / 'ts_global_v2.json')", "open(HERE / f'postes_v2{_S}_nudos.json')"):
    rep(f, f.replace('HERE /', 'DAT /'))
rep("e_c = (5 + Hch)/2                                   # resultante del contacto repartido sobre el asiento (criterio de la Rev. 3)",
    "TC = 6.35                                           # calce (STEP 10/12): la UPN apoya 6,35 sobre el asiento\n"
    "e_c = (TC + Hch)/2                                  # resultante del contacto repartido UPN–chapa, de la cara del calce al borde superior (S-U11)\n"
    "h_b = 50.0                                          # eje de los bulones sobre el asiento (STEP 10/12: 1,5 d bajo el borde superior)")
a = s.index("OPC = {'A'"); b = s.index("C = []\ndef add(")
s = s[:a] + """OPC = {'A': dict(t=12.7, b_as=94.0, w_in=5, w_out=6, e_v=31.35,   # fijo: ½″; asiento 94 (STEP); W7 = 6 (ceja 9,8: el 8 se come la arista)
            txt='½″, asiento 94'),                                      # e_v = 30,85 (plano medio de la chapa) + 0,5 (centro del calce)
       'C': dict(t=6.35, b_as=94.0, w_in=5, w_out=5, e_v=28.2,     # deslizante: 6,35 del tubo 120; e_v = 27,675 + 0,5 (S-U14)
            txt='6,35 del tubo 120')}

""" + s[b:]
rep("Tw = abs(v[4])/Lch*l_vol + q*l_vol*e_v", "Tw = abs(v[4])/Lch*l_vol + q*l_vol*e_v")
rep("f'T = |M_y|/200·60 + q·60·36 = {d[\"Tw\"]/1e3:.1f} kN·mm", "f'T = |M_y|/200·60 + q·60·{e_v:.1f} = {d[\"Tw\"]/1e3:.1f} kN·mm")
rep("f'σ = 6·q·36·(73,65 − 36)/73,65/t² = {d[\"s9e\"]:.1f} MPa'", "f'σ = 6·q·{e_v:.1f}·(73,65 − {e_v:.1f})/73,65/t² = {d[\"s9e\"]:.1f} MPa'")
rep("f'σ = 6·q·36/t² = {d[\"s9f\"]:.1f} MPa', d['s9f']/s_lim, W(w, d) + '. m ≤ q·36: cota.'",
    "f'σ = 6·q·{e_v:.1f}/t² = {d[\"s9f\"]:.1f} MPa', d['s9f']/s_lim, W(w, d) + f'. m ≤ q·{e_v:.1f}: cota.'")
rep("Nb = abs(v[2])/2 + abs(v[4])/40.0/2", "Nb = abs(v[2])/2 + abs(v[4])/h_b/2")
rep("f'N = |V_z|/2 + |M_y|/(2·40) = {N15/1e3:.1f} kN;", "f'N = |V_z|/2 + |M_y|/(2·{h_b:.0f}) = {N15/1e3:.1f} kN;")
rep("Nb = abs(v5[2])*1e3/2 + abs(v5[4])*1e6/40.0/2", "Nb = abs(v5[2])*1e3/2 + abs(v5[4])*1e6/h_b/2")
# fatiga de la chapa vertical: el retroceso de F_t lo toma el bulón (brazo h_b), el empuje el contacto (brazo e_c)
a = s.index("def ft_rango(g):"); b = s.index("# ------------------------------------------------------------------ opción L")
s = s[:a] + '''def ft_series(g):
    """F_t de cada poste en los LC del caso I (N, ×ν), en el orden de las corridas y LC."""
    for p in IF[next(iter(IF))]:
        if (p in FIX) != (g == 'fijo'): continue
        yield p, np.array([IF[r][p][str(lc)][2] for r in IF for lc in GR['I']])*1e3
def rango(sig):
    hi = sig[np.argmax(abs(sig))]; lo = sig.min() if hi > 0 else sig.max()
    return hi, lo, lo/hi
FAT = {}
for o, P in OPC.items():
    t = P['t']; S_ch = Lch*t**2/6; lev = t + P['w_in']/3 + P['w_out']/3; aI = 0.707*P['w_in']
    for g, nm in (('fijo', 'fijo'), ('desl', 'deslizante')):
        sfx = ('' if g == 'fijo' else 'b') + o
        for fid, tit, det, k_s in (('F5', f'Filete {P["w_in"]} chapa vertical–asiento', 'K4', 1/(Lch*lev*aI)),
                                   ('F6', 'Chapa vertical: pie de los filetes (metal base)', 'K4', 1/S_ch),
                                   ('F10', 'Asiento: pie de los filetes de la chapa vertical', 'K3', 1/S_ch)):
            best = (0,)
            for p, F in ft_series(g):
                for s_emp in (1, -1):          # sentido de empuje desconocido: se toman los dos y se informa el peor
                    sig = np.where(F*s_emp >= 0, F*e_c, F*h_b)*k_s*srv
                    hi, lo, k = rango(sig)
                    u = abs(hi)/sD(det, k, True)
                    if u > best[0]: best = (u, hi, lo, k, p, s_emp, abs(F).max())
            u, hi, lo, k, p, s_emp, Fm = best
            FAT[fid + sfx] = dict(hi=hi, lo=lo, k=k, p=p, Fm=Fm)
            add(fid + sfx, 'Fatiga', f'{tit} ({nm}, {P["txt"]})', f'ISO 5049-1 §7, t.18 ({"452" if det == "K4" else "331"}, {det}), t.21',
                f'σ_max = {hi:.1f}; σ_min = {lo:.1f} MPa; κ = {k:.2f}; σ_D = {sD(det, k):.1f}', u,
                f'{p}: F_t de RISA V2 caso I ÷ 1,5 (máx. {Fm/1e3:.2f} kN ×ν). Empuje con brazo e_c = {e_c:.1f} (contacto); '
                f'retroceso con brazo h_b = {h_b:.0f} (bulón).', 'fatiga', opc=o)

''' + s[b:]
# fuera las opciones que ya no se usan (L de la esquina del tubo)
a = s.index("# ------------------------------------------------------------------ opción L"); b = s.index("json.dump(dict(checks=C")
s = s[:a] + open(H / '_shigley_block.py', encoding='utf-8').read() + '\n' + s[b:]
rep("open(HERE / f'checks_v2{_S}.json', 'w', encoding='utf-8')", "open(HERE / f'checks_v5{_S}.json', 'w', encoding='utf-8')")
rep("json.dump(dict(checks=C, ", "json.dump(dict(checks=C, SH=SH, FAT=FAT, geo=dict(e_c=e_c, h_b=h_b, Lch=Lch, Hch=Hch, TC=TC), ")

# ---- Revisión independiente del 10/12 (noche): correcciones que no dependen del responsable
# M1: estática de la chapa vertical y sus filetes con el brazo mayor de los dos sentidos (empuje e_c, retroceso h_b)
rep("Mv = abs(F[2])*e_c; d['s11'] = Mv/(S_ch*P.get('nch', {}).get(g_cur, 1))",
    "Mv = abs(F[2])*max(e_c, h_b); d['s11'] = Mv/(S_ch*P.get('nch', {}).get(g_cur, 1))")
rep("f'σ = |F_t|·{e_c:.1f}/(200 t²/6) = {d[\"s11\"]:.1f} MPa', d['s11']/s_lim, W(w, d) + '. Contacto repartido en 200 × 75 (S-U11).'",
    "f'σ = |F_t|·max(e_c, h_b)/(200 t²/6) = |F_t|·{max(e_c, h_b):.1f}/(200 t²/6) = {d[\"s11\"]:.1f} MPa', d['s11']/s_lim, W(w, d) + '. Brazo del sentido peor: retroceso por el bulón (S-U16); ancho 200 (S-U17).'")
# m2: faja entre paredes con la carga ubicada desde las paredes del poste (calce centrado a −0,5: a = 36,325, b = 37,325)
rep("s9e=6*q*e_v*(Ls - e_v)/Ls/t**2", "s9e=6*q*36.325*37.325/Ls/t**2")
rep("f'σ = 6·q·{e_v:.1f}·(73,65 − {e_v:.1f})/73,65/t² = {d[\"s9e\"]:.1f} MPa'", "f'σ = 6·q·a·b/(L_s t²), a = 36,3, b = 37,3 (centro del calce a las paredes) = {d[\"s9e\"]:.1f} MPa'")
# M2: fijo pretensado: el empuje también entra por la zona apretada del bulón -> brazo h_b en los dos sentidos
rep("sig = np.where(F*s_emp >= 0, F*e_c, F*h_b)*k_s*srv", "sig = (F*h_b if g == 'fijo' else np.where(F*s_emp >= 0, F*e_c, F*h_b))*k_s*srv")
# M8: §6.3.2: N ≤ N_a = 0,12 R_p0,2 A_s/(ν_a φ); con el esfuerzo ×ν: N ≤ 0,12·900·245/φ; φ de la t.15 con l_g/d = (12,7 + 7)/20 ≈ 1 -> 0,42
rep("U15, v15, w15 = gov('fijo', '5', lambda v: _b15(v)[0])",
    "U15, v15, w15 = gov('fijo', '5', lambda v: max(_b15(v)[0], _b15(v)[2]/(0.12*900*245/0.42)))")
rep("f'N = |V_z|/2 + |M_y|/(2·{h_b:.0f}) = {N15/1e3:.1f} kN; μ(F − N) = {mu*(F_p - N15)/1e3:.1f} kN', U15,",
    "f'N = |V_z|/2 + |M_y|/(2·{h_b:.0f}) = {N15/1e3:.1f} kN ≤ N_a·ν = 0,12·900·245/0,42 = {0.12*900*245/0.42/1e3:.1f} kN (§6.3.2, t.15); μ(F − N) = {mu*(F_p - N15)/1e3:.1f} kN', U15,")

rep("json.dump(dict(checks=C, SH=SH, FAT=FAT,", """SENS = []
for t_, det_, lab_ in ((6.35, 'K4', '6,35 filete (452, K4)'), (6.35, 'K3', '6,35 bisel en K (352, K3)'), (12.7, 'K4', '½″ filete (452, K4)')):
    for b_ in (200.0, 180.0, 137.0):
        for ep_ in (e_c, Hch):
            best = 0.0
            for p, F in ft_series('desl'):
                for s_emp in (1, -1):
                    sig = np.where(F*s_emp >= 0, F*ep_, F*h_b)/(b_*t_**2/6)*srv
                    hi, lo, k = rango(sig)
                    best = max(best, abs(hi)/sD(det_, k, True))
            SENS.append(dict(caso=lab_, b=b_, e=round(ep_, 1), U=round(best, 3)))
json.dump(dict(checks=C, SH=SH, FAT=FAT, SENS=SENS,""")

# ---- D-75 (Fede 10/12 21:47): deslizantes de ½″ (asiento 94×200 y chapa vertical 80×200), calce 6,35; e_v = 30,85 + 0,5
rep("'C': dict(t=6.35, b_as=94.0, w_in=5, w_out=5, e_v=28.2,     # deslizante: 6,35 del tubo 120; e_v = 27,675 + 0,5 (S-U14)\n            txt='6,35 del tubo 120')}",
    "'C': dict(t=12.7, b_as=94.0, w_in=5, w_out=5, e_v=31.35,    # deslizante: ½″ (D-75); e_v = 30,85 + 0,5 (S-U14)\n            txt='½″, asiento 94')}")
# ---- revisión indep. M9: S6 con la tensión del TS de la MISMA combinación que F_c (bloque 9 de RISA, barra bajo el poste fijo)
rep("f_ts = max(-v['smin'] for k, v in TS.items() if k.endswith('|I-III'))",
    """def _f_ts(w):
    import lzma as _lz, csv as _cs
    run, p_, s_, lc_ = w; barra = TS[f'{p_}|I-III']['barra']
    f_ = HERE.parents[2] / 'datos-risa' / ('V19_Roz' if ROZ else 'V19_V2') / f'Scrapper_V19_Integrado_{run}.txt.xz'
    ext = {}; lc = m_ = None
    for l in _lz.open(f_, 'rt', errors='replace'):
        if l.count(',') != 15: continue
        r = next(_cs.reader([l], quotechar="'"))
        if r[3] not in ('max', 'min'): continue
        if r[1]: lc, m_ = int(r[1]), r[2]
        if lc == lc_ and m_ == barra: ext[r[3]] = [float(x) for x in r[4:16:2]]
        if len(ext) == 2: break
    mx, mn = ext['max'], ext['min']
    My = max(abs(mx[4]), abs(mn[4]))*1e6; Mz = max(abs(mx[5]), abs(mn[5]))*1e6
    return -(-mx[0]*1e3/1870.71 - (My + Mz)/(1.704e6/40)), barra
f_ts, _barra6 = _f_ts(wFc)""")
rep("f'RISA V2 ({donde(wFc)}). N = 65 (cartela G10). f = {f_ts:.1f} MPa (bloque 9, ×ν). Uso sin φ; CIRSOC 302 con φ = 0,95 en la otra columna.'",
    "f'RISA ({donde(wFc)}). N = 65 (cartela G10). f = {f_ts:.1f} MPa: compresión máxima de la barra {_barra6} en la misma corrida y LC (bloque 9, ×ν). Uso sin φ; CIRSOC 302 con φ = 0,95 en la otra columna.'")


# ---- 2.ª revisión independiente (10/12 noche)
# M1: S15 por ISO 5049-1 §6.3.2 al pie de la letra: T_a = (F − N_a)·μ·n/ν_T, N_a = 0,12·R_p0,2·A_s/(ν_a·φ); se compara la fuerza de
# servicio por bulón (R/ν) con T_a, y N/ν con N_a. φ de la t.15 con l_g = 12,7 + 7 (alma UPN 140) + 2·4 (arandelas, SUPUESTO) = 27,7:
# l_g/d = 1,39 -> φ = 0,40 (t.15, entre 1 y 1,5: se toma el valor de 1,5, del lado seguro).
rep("""def _b15(v):
    R = m.hypot(abs(v[1])/2, abs(v[5])/120.0)
    Nb = abs(v[2])/2 + abs(v[4])/h_b/2
    return R/(mu*(F_p - Nb)), R, Nb
U15, v15, w15 = gov('fijo', '5', lambda v: max(_b15(v)[0], _b15(v)[2]/(0.12*900*245/0.42)))""",
"""PHI_T15, NU_T = 0.40, {'I': 1.4, 'II': 1.25, 'III': 1.1}
def _b15(v, lc):
    cs_ = caso(lc); nu_a = nu[cs_]
    R = m.hypot(abs(v[1])/2, abs(v[5])/120.0); Nb = abs(v[2])/2 + abs(v[4])/h_b/2
    Na = 0.12*900*245/(nu_a*PHI_T15); Ta = (F_p - Na)*mu/NU_T[cs_]
    return max((R/nu_a)/Ta, (Nb/nu_a)/Na), R, Nb, Na, Ta
_c15 = [(_b15(v, w[3])[0], v, w) for v, w in risa('fijo', '5')]
U15, v15, w15 = max(_c15, key=lambda x: x[0])""")
rep("_, R15, N15 = _b15(v15)", "_, R15, N15, Na15, Ta15 = _b15(v15, w15[3])")
rep("""    f'N = |V_z|/2 + |M_y|/(2·{h_b:.0f}) = {N15/1e3:.1f} kN ≤ N_a·ν = 0,12·900·245/0,42 = {0.12*900*245/0.42/1e3:.1f} kN (§6.3.2, t.15); μ(F − N) = {mu*(F_p - N15)/1e3:.1f} kN', U15,""",
"""    f'N = |V_z|/2 + |M_y|/(2·{h_b:.0f}) = {N15/1e3:.1f} kN; ν = {nu[caso(w15[3])]}; N_a = 0,12·900·245/(ν·0,40) = {Na15/1e3:.1f} kN; T_a = (F − N_a)·0,3/ν_T = {Ta15/1e3:.1f} kN (§6.3.1, §6.3.2, t.12, t.13, t.15); R/ν = {R15/nu[caso(w15[3])]/1e3:.1f} kN ≤ T_a', U15,""")
rep("    f'RISA V2 ({donde(w15)}). Todo el par a los bulones (sin el apoyo del ala en el asiento): cota. Sin rozamiento cinta–puente (D-61).',",
    "    f'RISA ({donde(w15)}). Todo el par a los bulones (sin el apoyo del ala en el asiento): cota. §6.3.2 al pie de la letra (2.ª revisión independiente).',")
# M7: tracción del bulón del deslizante por el retroceso de F_t (S-U16), ISO 5049-1 t.11, no calibrados 5.6 (cota de la 10.9): σ_z = 150/170/188
rep("sap = Fup*22/4/(80*8**2/6)", """Fr13, wr13 = iface('desl', lambda F: abs(F[2]))
sz_lim = min(150*1.5, 170*1.33, 188*1.2)
add('S13t', 'Bulones', 'Bulón deslizante: tracción por el retroceso de F_t (S-U16)', 'ISO 5049-1 §6.2.2, t.11',
    f'F_t = {Fr13/1e3:.2f} kN (×ν); σ_z = F_t/A_s = {Fr13/245:.1f} ≤ {sz_lim:.0f}', Fr13/245/sz_lim,
    f'{donde(wr13)}. Sentido de empuje desconocido: se toma |F_t| completo como tracción. Corte (levantamiento) y tracción no coinciden en la misma dirección; la t.11 no da interacción.', lc=wr13[2])
sap = Fup*22/4/(80*8**2/6)""")
rep("add('S13', 'Bulones', 'Bulón deslizante M20 10.9: corte y aplastamiento', 'ISO 5049-1 §6.2.2, t.11',\n    f'F_up = {Fup/1e3:.2f} kN; τ = {Fup/245:.1f} ≤ {b_tau:.0f}; σ_L = F_up/(20·6,35) = {Fup/(20*6.35):.1f} ≤ {b_bear:.0f}',\n    max(Fup/245/b_tau, Fup/(20*6.35)/b_bear), f'Levantamiento máximo de los deslizantes, LC 8–68 ({donde(wup)}). Aplastamiento en la pata de 6,35.', lc=wup[2])",
    "add('S13', 'Bulones', 'Bulón deslizante M20 10.9: corte y aplastamiento', 'ISO 5049-1 §6.2.2, t.11',\n    f'F_up = {Fup/1e3:.2f} kN; τ = {Fup/245:.1f} ≤ {b_tau:.0f}; σ_L = F_up/(20·12,7) = {Fup/(20*12.7):.1f} ≤ {b_bear:.0f}',\n    max(Fup/245/b_tau, Fup/(20*12.7)/b_bear), f'Levantamiento máximo de los deslizantes, LC 8–68 ({donde(wup)}). Aplastamiento en la chapa de ½″ (D-75).', lc=wup[2])")


# ---- S-U12 por equilibrio (Fede 10/12 22:02): el M_z de la punta del poste entra por los bulones como un par de fuerzas
# verticales a ±60 (fijo: F_b = |M_z|/120); cada una carga un voladizo de la L a 60 − 40 = 20 de la cara del poste:
# M = F_b·20 = |M_z|/6 (todo a los bulones, sin el apoyo del ala en el calce: cota). En el deslizante M_z = 0 (liberado en RISA).
rep("s9d=abs(v[5])/2/S_L", "s9d=abs(v[5])/120.0*(60.0 - 40.0)/S_L")
rep("f'σ = (|M_z|/2)/S_L = {d[\"s9d\"]:.1f} MPa', d['s9d']/s_lim, W(w, d) + '. Mitad por lado (S-U12).'",
    "f'σ = (|M_z|/120)·(60 − 40)/S_L = {d[\"s9d\"]:.1f} MPa', d['s9d']/s_lim, W(w, d) + '. Equilibrio: par de los bulones a ±60, voladizo de 20 desde la cara del poste (S-U12 resuelto).'")


# ---- revisión independiente 10/12 noche: S5 con la TS de la misma corrida (V2 o Roz) y rótulos de la corrida
rep("TS = json.load(open(DAT / 'ts_global_v2.json'))", "TS = json.load(open(DAT / f'ts_global_v2{_S}.json'))")
rep("'Torsión del TS bajo el poste fijo (Bredt, RISA V2)'", "f'Torsión del TS bajo el poste fijo (Bredt, RISA {_RUN})'")
rep("'Barra M42, bloque 9, casos I–III (ts_global_v2.json).'", "f'Barra M42, bloque 9, casos I–III (ts_global_v2{_S}.json).'")
s = s.replace("f'RISA V2 (", "f'RISA {_RUN} (")
rep("_S = '_roz' if ROZ else ''", "_S = '_roz' if ROZ else ''\n_RUN = 'V19_Roz' if ROZ else 'V2'")


# ---- 11/12: aplastamiento contra la parte más delgada que atraviesa el bulón: el alma de la UPN 140 (t_w = 7), no la chapa
rep("σ_L = F_up/(20·12,7) = {Fup/(20*12.7):.1f}", "σ_L = F_up/(20·7) = {Fup/(20*7.0):.1f}")
rep("Fup/(20*12.7)/b_bear), f'Levantamiento máximo de los deslizantes, LC 8–68 ({donde(wup)}). Aplastamiento en la chapa de ½″ (D-75).'",
    "Fup/(20*7.0)/b_bear), f'Levantamiento máximo de los deslizantes, LC 8–68 ({donde(wup)}). Aplastamiento en la parte más delgada: alma de la UPN 140 (7; la chapa es de ½″).'")
rep("σ_L = R/(20·6,35) = {R13/(20*6.35):.1f}", "σ_L = R/(20·7) = {R13/(20*7.0):.1f}")
rep("R13/(20*6.35)/b_bear)", "R13/(20*7.0)/b_bear)")


# ---- 11/12: cartela G10 con la forma real del STEP UCP (10.03.01.02 - G10): placa 65×65×6,35 con despunte 10×10 en el rincón
# poste–TS y chaflán 32,5×32,5 en la punta. Filetes contra el TS y contra el poste de 55 (de 50 a 105 del eje del poste).
rep("cartelas (G10) triángulo 65 × 65 × 6,35;", "cartelas (G10) 65 × 65 × 6,35 con despunte 10 y chaflán 32,5 (STEP): filetes de 55;")
rep("Iw = 2*(a6*fl)*40**2 + 2*(2*a5)*(105**3 - 40**3)/3      # frentes + 2 cartelas de 65 sobre el TS (de 40 a 105 del eje)",
    "Iw = 2*(a6*fl)*40**2 + 2*(2*a5)*(105**3 - 50**3)/3      # frentes + 2 cartelas G10: filete de 55 sobre el TS (de 50 a 105 del eje; despunte 10)")
rep("Aw = 2*a6*fl + 2*(2*a5)*65", "Aw = 2*a6*fl + 2*(2*a5)*55")
rep("tw = abs(v[2])/(2*2*a5*65)", "tw = abs(v[2])/(2*2*a5*55)")
rep("'Grupo de filetes poste–TS (frentes + cartelas 65), fijo'", "'Grupo de filetes poste–TS (frentes + cartelas G10, filetes de 55), fijo'")
rep("Cartelas G10 de 65 sobre el TS, filete 5 doble; frentes filete 6.", "Cartelas G10 (STEP: 65×65, despunte 10, chaflán 32,5) con filete 5 doble de 55 sobre el TS; frentes filete 6.")
rep("Fc, vFc, wFc = gov('fijo', '12', lambda v: (abs(v[0])/Aw + abs(v[4])*65/Iw)*(2*a5*65))",
    "Fc, vFc, wFc = gov('fijo', '12', lambda v: (abs(v[0])/Aw + abs(v[4])*77.5/Iw)*(2*a5*55))   # tensión en el centro del filete (77,5) × su área")
rep("Bc, tc, Nc = bp/10, tp/10, 65/10", "Bc, tc, Nc = bp/10, tp/10, 55/10")
rep("N = 65 (cartela G10).", "N = 55 (apoyo de la cartela G10 sobre el TS, sin el despunte).")
rep("b_c = 65*65/m.hypot(65, 65)", "b_c = (72.5 + 105 - 2*40)/m.sqrt(2)      # del rincón (40, 40) al chaflán x + y = 177,5 (STEP): 68,9")
rep("'Pandeo de la cartela 65×65 (borde libre)'", "'Pandeo de la cartela G10 (borde libre: el chaflán)'")
rep("tcw = Fc/(2*a5*65)", "tcw = Fc/(2*a5*55)")
rep("'Filete cartela–poste (5 doble, 65)'", "'Filete cartela–poste (5 doble, 55)'")
rep("f'τ_w = F_c/(2 a5 65) = {tcw:.1f}", "f'τ_w = F_c/(2 a5 55) = {tcw:.1f}")


# ---- 2.ª revisión 11/12 (R1, R2, R3, R4)
# R1: filete cartela–poste con la excentricidad de F_c: la resultante en el TS cae a 77,5 del eje y el filete está a 40:
# M = F_c·37,5 sobre la línea de 55 (2 filetes de 5). Modelo elástico de línea, sin fuerza horizontal en W2: cota.
rep("tcw = Fc/(2*a5*55)", "tcw = Fc/(2*a5*55); scw = 6*Fc*(77.5 - 40)/(2*a5*55**2); ccw = m.sqrt(scw**2 + 2*tcw**2)")
rep("add('S8b', 'Soldaduras', 'Filete cartela–poste (5 doble, 55)', 'ISO 5049-1 §6.1, t.10', f'τ_w = F_c/(2 a5 55) = {tcw:.1f} ≤ {w_lim:.1f}',\n    tcw/w_lim, '', lc=wFc[3], Uc=tcw/(phi_w*0.6*FEXX))",
    "add('S8b', 'Soldaduras', 'Filete cartela–poste (5 doble, 55) con la excentricidad de F_c', 'ISO 5049-1 §6.1, t.10',\n    f'τ_w = F_c/(2 a5 55) = {tcw:.1f}; σ_w = 6 F_c·37,5/(2 a5 55²) = {scw:.1f}; √(σ² + 2τ²) = {ccw:.1f} ≤ {w_lim:.1f}',\n    ccw/w_lim, 'F_c con su excentricidad: resultante a 77,5 del eje del poste, filete a 40 (M = F_c·37,5). Modelo elástico de línea sin fuerza horizontal en W2 (cota; con el par horizontal entre W2 y el filete el uso baja a ≈ 0,30). Gobierna el fijo: en los deslizantes F_c ≈ 6 kN.', lc=wFc[3], Uc=ccw/(phi_w*0.6*FEXX))")
# R2: esbeltez con 68,9 (rincón al chaflán), tensión sobre el borde libre del chaflán (46)
rep("s_c = Fc/(tp*b_c)", "b_ch = 32.5*m.sqrt(2)                 # largo del chaflán (borde libre): 46,0\ns_c = Fc/(tp*b_ch)")
rep("f'b = {b_c:.1f}; σ_vki = {s_vki:.0f} MPa; σ_vk ≥ {s_vk:.0f} (t.8); σ = F_c/(t b) = {s_c:.1f}'",
    "f'b = {b_c:.1f} (esbeltez, rincón–chaflán); σ_vki = {s_vki:.0f} MPa; σ_vk ≥ {s_vk:.0f} (t.8); σ = F_c/(t·46) = {s_c:.1f} (sobre el chaflán)'")
# R3 y R4: notas
rep("Cartelas G10 (STEP: 65×65, despunte 10, chaflán 32,5) con filete 5 doble de 55 sobre el TS; frentes filete 6.",
    "Cartelas G10 (STEP: 65×65, despunte 10, chaflán 32,5) con filete 5 doble de 55 sobre el TS; frentes filete 6. S3, S6, S8 y S8b se verifican en el fijo, que gobierna (deslizante: S3 ≈ 0,12, F_c ≈ 6 kN).")
rep("Aplastamiento en la parte más delgada: alma de la UPN 140 (7; la chapa es de ½″).'",
    "Aplastamiento en la parte más delgada: alma de la UPN 140 (7; la chapa es de ½″); acero de la UPN según S-U06.'")


# ---- D-82 (Fede, 11/12, en el hilo del proyecto): deslizantes con 1 M20 4.6 sin pretensar y arandela-placa 80×40×6,35
# cortada del tubo 120×120×6,35 (CIRSOC 301-2018 J.3.2 (leída 11/12): con bulón común (4.6) la arandela solo tiene que cubrir el óvalo; el mínimo de 8 mm rige para bulones de alta resistencia (D-82)).
# ISO 5049-1 t.11, bulones no calibrados (leída 11/12): 4.6 y 5.6 tienen los mismos τ_s 80/90/100 y σ_L 160/180/200;
# tracción σ_z: 4.6 = 100/113/125 (5.6 = 150/170/188).
rep("b_tau, b_bear = min(80*1.5, 90*1.33, 100*1.2), min(160*1.5, 180*1.33, 200*1.2)   # ISO t.11, fila 5.6 (cota)",
    "b_tau, b_bear = min(80*1.5, 90*1.33, 100*1.2), min(160*1.5, 180*1.33, 200*1.2)   # ISO t.11, no calibrados 4.6 (= 5.6 en τ_s y σ_L)")
rep("'Bulón deslizante M20 10.9: corte y aplastamiento'", "'Bulón deslizante M20 4.6 (D-82): corte y aplastamiento'")
rep("Bulón a cortante en la colisa (fila 5.6 como cota de la 10.9).", "Bulón a cortante en la colisa: M20 4.6 no calibrado (D-82), ISO t.11.")
rep("sz_lim = min(150*1.5, 170*1.33, 188*1.2)", "sz_lim = min(100*1.5, 113*1.33, 125*1.2)          # ISO t.11, σ_z de la clase 4.6 (D-82)")
rep("sap = Fup*22/4/(80*8**2/6)", "sap = Fup*22/4/(80*6.35**2/6)")
rep("'Arandela-placa 8 mm sobre el ovalado'", "'Arandela redonda Ø84×6,35 sobre el ovalado (D-82, D-85)'")
rep("'El espesor de 8 lo fija la AISC 360-22 J3.2 (≥ 5/16″; S19-4): no sale del tubo.'",
    "'Chapa de 6,35 del tubo 120×120 (D-82). CIRSOC 301-2018 J.3.2 (leída 11/12): con bulón común (4.6) la arandela solo tiene que cubrir el óvalo; el mínimo de 8 mm rige para bulones de alta resistencia (D-82). Redonda Ø84 cortada a láser (D-85): sin orientación, no puede girar y destapar la colisa; radio 42 ≥ 39 = 50 − 11. Ancho de la sección: 80, menor que la cuerda del Ø84 al borde del óvalo (81), del lado seguro.'")

(H / 'calc.py').write_text(s, encoding='utf-8')
print('OK calc.py', len(s))
