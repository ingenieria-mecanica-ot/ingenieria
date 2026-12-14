# ================================================================== CONTROL SHIGLEY (9.ª ed. en español, leída 10/12)
# Control lado a lado de la ISO (no rige). Cargas de servicio = esfuerzo de RISA ÷ ν de su caso (Shigley trabaja con cargas
# sin mayorar y factor de seguridad n). Material: F-24, S_y = 235, S_ut = 340 MPa (IRAM-IAS U 500-503:2012 t.1, 3 ≤ e ≤ 100;
# leída 10/12). Electrodo E70: S_ut = 482, S_y = 393 MPa (Shigley t.9-3).
#   Estática de filetes: §9-4, t.9-2 (propiedades flexionantes): τ' = V/A, τ'' = M c/I, I = 0,707 h I_u; τ = √(τ'² + τ''²);
#   n = 0,577 S_y/τ (energía de distorsión, como en el ejemplo 9-6 a) y código: τ_perm = 0,30 S_ut (t.9-4).
#   Fatiga: §9-7: superficie "como sale de la forja"; S'_e = 0,5 S_ut (6-8); S_e = k_a k_b k_c k_d k_e S'_e (6-18);
#   k_a = 272·S_ut^-0,995 (6-19, t.6-2); k_b = 1,24 d_e^-0,107 (6-20), d_e = 0,808 √(h b) (6-25); k_c = 1 flexión, 0,59 corte (6-26);
#   K_fs = 1,5 filete transversal en la punta (t.9-5), aplicado a σ_a y σ_m (§9-7); Goodman: 1/n = σ_a/S_e + σ_m/S_ut (6-46).
SH = []
Sy_b, Sut_b, Sy_e, Sut_e = 235.0, 340.0, 393.0, 482.0
def sh(id_, ref_iso, titulo, ec, n, nota):
    SH.append(dict(id=id_, iso=ref_iso, titulo=titulo, eq=ec, n=round(n, 2), nota=nota))
for g, nm, o in (('desl', 'deslizante', 'C'), ('fijo', 'fijo', 'A')):
    P = OPC[o]; t = P['t']; sfx = ('' if g == 'fijo' else 'b') + o
    F_s, w_ = iface(g, lambda F: abs(F[2]))                   # se recorre F/ν de cada LC (máximo de servicio, revisión indep. m9)
    F_s, w_ = max(((abs(IF[r][p][str(lc)][2])*1e3/nu[caso(lc)], (r, p, lc)) for r in IF for p in IF[r] if (p in FIX) == (g == 'fijo') for lc in LC_U), key=lambda x: x[0])
    nu_ = nu[caso(w_[2])]; Fmax = F_s*nu_
    # chapa vertical, estática (metal base): n = S_y/σ
    sig = F_s*max(e_c, h_b)/(Lch*t**2/6)
    sh('SH11' + sfx, 'S11' + sfx, f'Chapa vertical ({nm}): flexión, metal base', f'σ = F_t·max(e_c, h_b)/(L t²/6) = {F_s/1e3:.2f}·{max(e_c, h_b):.1f}/(200·{t}²/6) = {sig:.1f} MPa; n = S_y/σ = {Sy_b/sig:.2f}',
       Sy_b/sig, f'F_t de servicio {F_s/1e3:.2f} kN ({w_[1]}, LC {w_[2]}). Por construcción coincide con el FS limpio de la ISO: no es un control independiente.')
    # filetes chapa–asiento: t.9-2 patrón 3 (dos líneas de largo b = L separadas d = t), h = el menor de los dos catetos
    h_ = min(P['w_in'], P['w_out']); A_ = 1.414*h_*Lch; Iu = Lch*t**2/2; I_ = 0.707*h_*Iu
    t1 = F_s/A_; t2 = F_s*max(e_c, h_b)*(t/2)/I_; tau = m.hypot(t1, t2)
    sh('SH12' + sfx, 'S12' + sfx, f'Filetes chapa vertical–asiento ({nm})',
       f"τ' = V/A = {t1:.1f}; τ'' = M c/I = {t2:.1f}; τ = {tau:.1f} MPa; n = 0,577·393/τ = {0.577*Sy_e/tau:.2f}; código: τ ≤ 0,30·482 = 144,6",
       0.577*Sy_e/tau, f't.9-2 patrón 3, b = 200, d = t = {t}, h = {h_} (el menor). Pésimo: no cuenta el brazo extra de los filetes.')
# filete asiento–poste del fijo (W6, 6): t.9-2 patrón 6 (rectángulo b = d = 80), cargas de la combinación que gobierna S10
def _sh10(v, h_=6.0):
    b_ = d_ = 80.0; A_ = 1.414*h_*(b_ + d_); Iu = d_**2*(3*b_ + d_)/6; I_ = 0.707*h_*Iu
    tn = abs(v[0])/A_ + (abs(v[4]) + abs(v[5]))*(d_/2)/I_      # N y M colineales: suma algebraica (revisión indep. M10)
    tv = m.hypot(v[1], v[2])/A_
    return m.hypot(tn, tv), tv, tn
tau10, v10, w10 = gov('fijo', '45', lambda v: _sh10(v)[0])
_, t1, t2 = _sh10(v10); nu_ = nu[caso(w10[3])]
sh('SH10', 'S10', 'Filete asiento–poste del fijo (6, contorno 80×80)',
   f"τ_V = |V|/A = {t1/nu_:.1f}; τ_N+M = |N|/A + (|M_y| + |M_z|)·40/I = {t2/nu_:.1f}; τ = {tau10/nu_:.1f} MPa; aporte: n = 0,577·393/τ = {0.577*Sy_e*nu_/tau10:.2f}; metal base sobre el cateto (τ·0,707): n = 0,577·235/(0,707 τ) = {0.577*Sy_b*nu_/(0.707*tau10):.2f}",
   min(0.577*Sy_e*nu_/tau10, 0.577*Sy_b*nu_/(0.707*tau10)), f'Esfuerzos de RISA ÷ ν = {nu_} ({donde(w10)}). Suma de los dos momentos en la esquina: cota.')
# fatiga: chapa vertical (metal base, flexión) y filete (corte en la garganta)
ka = 272.0*Sut_b**-0.995
for fid, nm, o in (('F6bC', 'deslizante', 'C'), ('F6A', 'fijo', 'A')):
    t = OPC[o]['t']; de = 0.808*m.sqrt(t*Lch); kb = 1.24*de**-0.107
    Se = ka*kb*1.0*0.5*Sut_b
    f_ = FAT[fid]; sa = abs(f_['hi'] - f_['lo'])/2; sm = (f_['hi'] + f_['lo'])/2
    nf = 1/(2.0*sa/Se + 2.0*sm/Sut_b) if sm >= 0 else Se/(2.0*sa)      # K_fs = 2,0 (t.9-5, a tope en T con esquinas agudas); σ_m < 0: σ_a = S_e/n (p. 291)
    sh('SH' + fid, fid, f'Fatiga de la chapa vertical ({nm}), pie del filete, vida infinita',
       f'k_a = {ka:.3f}; d_e = {de:.1f}; k_b = {kb:.3f}; S_e = {Se:.1f}; σ_a = {sa:.1f}; σ_m = {sm:.1f}; K_fs = 2,0; n_f = {nf:.2f}',
       nf, f'Goodman (6-46) con K_fs = 2,0 (unión en T, t.9-5) en σ_a y σ_m. Mismas tensiones de servicio que la ISO ({f_["p"]}).')
for fid, nm, o in (('F5bC', 'deslizante', 'C'), ('F5A', 'fijo', 'A')):
    f_ = FAT[fid]; Sse = ka*1.0*0.59*0.5*Sut_b                          # metal base (como los ejemplos 9-5 y 9-6)
    sa = abs(f_['hi'] - f_['lo'])/2; sm = (f_['hi'] + f_['lo'])/2
    nf = 1/(2.0*sa/Sse + 2.0*abs(sm)/(0.67*Sut_b))   # K_fs = 2,0 (T); S_su = 0,67 S_ut del metal base (6-54)
    sh('SH' + fid, fid, f'Fatiga del filete chapa–asiento ({nm}), corte en la garganta',
       f'S_se = k_a·0,59·0,5·340 = {Sse:.1f}; τ_a = {sa:.1f}; τ_m = {sm:.1f}; K_fs = 2,0; n_f = {nf:.2f}',
       nf, 'Como el ejemplo 9-5 (corte: k_c = 0,59); S_su = 0,67 S_ut para la componente media.')
