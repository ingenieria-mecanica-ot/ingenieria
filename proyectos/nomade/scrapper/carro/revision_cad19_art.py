"""Sección «Revisión de los CAD del 19/12» del artefacto del carro (entre <!--REV19:INI--> y <!--REV19:FIN-->).
Números: revision_cad19.py (STEP + RISA V12 de Fede, ×ν tal cual). Uso: python revision_cad19_art.py <index.html>"""
import sys, re, math
import revision_cad19 as r
n = r.numeros(); f = lambda x, d=1: f'{x:.{d}f}'.replace('.', ',')
pT, pP = r.pesos('T'), r.pesos('P')
ac = lambda g: sum(v for k, v in g.items() if 'hormig' not in k and 'Demag' not in k and 'Lentax' not in k)
kin = {}
for d in (65, -65):
    a = r.ang(d); kin[d] = {nb: r.L(F, r.rot(M, a)) - r.L(F, M) for nb, (F, M) in r.BAR.items()}
L0 = {nb: r.L(F, M) for nb, (F, M) in r.BAR.items()}
ab = r.seccion([(180, 12.7, 226.35), (4.76, 220, 110), (4.76, 220, 110)]); ab4 = r.seccion([(180, 6.35, 223.175), (4.76, 220, 110), (4.76, 220, 110)])
ce = r.seccion(r.cerr); ce4 = r.seccion([(180, 6.35, 223.175), (4.76, 220, 110), (4.76, 220, 110), (180, 4.76, -2.38)]); tu = r.seccion(r.tubo)
ahorro = (12.7 - 6.35) * 180 * 3375 * 7.85e-6 * 2
def rango(lim, bars):
    out = {}
    for sg in (1, -1):
        d = 0
        while abs(d) < 800 and all(lim[0] <= r.L(F, r.rot(M, r.ang(d + sg))) <= lim[1] for F, M in bars): d += sg
        out[sg] = d
    return out
rT = rango(r.LIM['tensor G-6313 1 1/4 x 12'], list(r.BAR.values())); rP = rango(r.LIM['cilindro Moro 70008'], [r.BAR['diagonal']])
uT = n['T_reg'][1] / n['WLL_114']; u1 = n['T_reg'][1] / n['WLL_1']
H = f'''<!--REV19:INI-->
<h2 id="rev19">Revisión de los CAD del 19/12 (Tensores y Pistones) con la RISA V12</h2>
<div class="averif"><b>CONTIENE SUPUESTOS A VERIFICAR.</b> Revisión de diseño, no memoria. Geometría medida en los STEP <code>10.04 - Carro Redler - Tensores</code> y <code>- Pistones</code>; esfuerzos de RISA V12 (Fede, 19/12) tal cual, ×ν. Las propuestas que cambian rigidez (cartelas) se confirman con una corrida nueva; los números marcados «estimado» leen el diagrama de momentos de la propia V12, no son un modelo aparte. Fuente: <code>carro/revision_cad19.py</code>.</div>
<h3>Resumen: Tensores contra Pistones</h3>
<table class="tbl small"><thead><tr><th>Aspecto</th><th>Tensores</th><th>Pistones</th><th>Origen</th></tr></thead><tbody>
<tr><td>Acero propio del carro (sin DRS, Lentax ni hormigón)</td><td>{f(ac(pT),0)} kg</td><td>{f(ac(pP),0)} kg</td><td>CAD</td></tr>
<tr><td>Barra más cargada (code check AISC de RISA)</td><td>{n['T_ucmax'][0]} viga transversal 80×80: <b>{f(n['T_ucmax'][1],3)}</b> ({n['T_ucmax'][2]})</td><td>{n['P_ucmax'][0]} 50×50: {f(n['P_ucmax'][1],3)} ({n['P_ucmax'][2]}); viga transversal {f(n['P_M16'],3)}</td><td>Modelo estructural</td></tr>
<tr><td>Fuerza en la barra que regula, por barra (III-5a)</td><td>{f(n['T_reg'][0])} kN ×ν = {f(n['T_reg'][1])} kN sin ν (tensor superior); siempre tracción</td><td>{f(n['P_reg'][0])} kN ×ν = {f(n['P_reg'][1])} kN sin ν (cilindro); siempre tracción</td><td>Modelo estructural</td></tr>
<tr><td>Fuerza para regular en montaje (MONT-2, sin ν)</td><td>{f(n['T_mont'])} kN</td><td>{f(n['P_mont'])} kN</td><td>Modelo estructural</td></tr>
<tr><td>Descenso de la punta: III-5a ×ν / sin ν · S1 · montaje</td><td>{f(n['T_punta'][0])} / {f(n['T_punta'][1])} · {f(n['T_punta'][2])} · {f(n['T_punta'][3])} mm</td><td>{f(n['P_punta'][0])} / {f(n['P_punta'][1])} · {f(n['P_punta'][2])} · {f(n['P_punta'][3])} mm (sin compresibilidad del aceite)</td><td>Modelo estructural</td></tr>
<tr><td>Rueda más descargada (VU-III5a)</td><td>{n['T_rmin'][0]}: {f(n['T_rmin'][2])} kN (despega)</td><td>{n['P_rmin'][0]}: {f(n['P_rmin'][2])} kN (despega)</td><td>Modelo estructural</td></tr>
<tr><td>Margen de regulación desde la posición del CAD</td><td>sube la punta hasta +{rT[1]} mm; baja hasta {rT[-1]} mm</td><td>sube hasta +{rP[1]} mm; baja hasta {rP[-1]} mm</td><td>CAD + catálogo</td></tr>
<tr><td>Hidráulica</td><td>No</td><td>Central, mangueras y traba mecánica (D-CR3); la traba no está en el CAD</td><td>Decisión interna D-CR3</td></tr>
</tbody></table>
<p><b>Recomendación: Tensores</b>, con las propuestas P1 a P4. Regula sin hidráulica, nunca trabaja a compresión, no deja aceite en el camino de la carga (D-CR1) y la punta baja 2 mm menos. El costo es la torre más alta (+{f(ac(pT)-ac(pP),0)} kg) y la viga transversal más cargada, que se arregla con las cartelas que marcaste (P2).</p>
<h3>Hallazgos y propuestas</h3>
<table class="tbl small"><thead><tr><th>#</th><th>Dónde</th><th>Qué pasa hoy (dato)</th><th>Propuesta</th><th>Estado</th></tr></thead><tbody>
<tr><td>P1</td><td>Pie de la diagonal 50×50 sobre la viga transversal, al lado de la oreja del pivote (tu imagen 1; RISA M129/M130)</td><td>El eje de la diagonal llega al nudo (cruza la columna a 4 mm del eje de la viga), pero el tubo termina unos 150 mm antes (centro de su punta a 151 mm del cruce de ejes), sobre la cartela G1 (6 mm, 77×92) soldada arriba de la pared del 80×80. Lleva {f(n['T_M129_N'])} kN ×ν a compresión (Tensores, III-5a): esa fuerza baja por una chapa de 6 mm a la pared del tubo, que RISA no ve.</td><td>Sacar G1. Agrandar la oreja del pivote (EN-30, 22 mm, ya pasante en viga y columna y en el plano de la diagonal) hasta hacerla chapa de nudo: la diagonal se ranura 23 × 140 en el CNC de tubos y entra 130 mm con 4 filetes. La misma chapa hace de cartela de esquina (P2) del lado del redler. EN-30 pasa de 7,0 a 14,1 kg. Ver plano «Nudo del pivote».</td><td>A verificar con la ficha de la unión</td></tr>
<tr><td>P2</td><td>Esquinas viga transversal–columna sobre las testeras (tu imagen 2; RISA M16/M14 con M6/M21)</td><td>La viga transversal es la barra más cargada: UC {f(n['T_M16'],3)} (Tensores) / {f(n['P_M16'],3)} (Pistones), III-5a, por flexión. En la esquina del lado del contrapeso Mz = {f(n['T_M16_nodo'],2)} kN·m ×ν con V = {f(n['T_M16_V'],1)} kN (la pata de la torre baja en z = −350).</td><td>Lado del contrapeso (z = −750): la cartela G5 que ya está del lado de afuera, espejada adentro (misma pieza, 91 a lo largo de la viga × 170 sobre la columna; su punta queda a 131 mm del eje de la columna). Lado del redler (z = +750): la hace la EN-30 agrandada de P1 (121 × 200). Todo queda afuera de la cinta (la cinta llega a ±564 en z; la punta de la G5 espejada queda en ±619). Ver plano «Esquina viga transversal–columna». Estimado en la punta de la cartela: el momento al pie de la cartela baja a {f(n['T_M16_cart'],2)} kN·m (−{f((1-n['T_M16_cart']/n['T_M16_nodo'])*100,0)} %) y el uso de la viga a ≈ {f(n['T_M16']*n['T_M16_cart']/n['T_M16_nodo'],2)} (escalando el uso de RISA con el momento).</td><td>Confirmar con corrida (nudo en la punta de la cartela)</td></tr>
<tr><td>P3</td><td>Testeras (cajón armado)</td><td>RISA modela la testera como tubo 160×160×4,8 (23,4 kg/m) y usa {f(n['T_test'],3)}. El cajón del CAD pesa {f(ce[0]*7.85e-3)} kg/m. Donde gobierna (en los bloques, sin ala inferior) el ala superior de ½″ casi no suma: W = {f(ab[3]/1e3,0)} cm³ con ½″ y {f(ab4[3]/1e3,0)} cm³ con ¼″ (tubo de RISA: {f(tu[3]/1e3,0)} cm³).</td><td>Ala superior ¼″ (6,35) en vez de ½″: −{f(ahorro,0)} kg en el carro. Almas 3/16″, refuerzos de los pernos Demag y ala inferior quedan. Los voladizos (motor y garra) no están en RISA: se verifican con la carga de garra que se adopte.</td><td>A verificar voladizo con la garra</td></tr>
<tr><td>P4</td><td>Tensores en la posición del CAD</td><td>Entre pernos: inferior {f(L0['diagonal'])} mm y superior {f(L0['horizontal'])} mm; el G-6313 1¼″×12″ cierra en 641. Para subir la punta 65 mm hay que acortarlos {f(-kin[65]['diagonal'])} y {f(-kin[65]['horizontal'])} mm: queda un margen de 9 mm en el inferior.</td><td>Mover el anclaje de la torre para que el largo nominal sea el medio de la carrera (≈ 777 mm). Y bajar a 1″×12″: carga de trabajo {f(n['WLL_1'])} kN contra {f(n['T_reg'][1])} kN sin ν (uso {f(u1,2)}; con 1¼″ es {f(uT,2)}). Con dos tensores por lado se regulan los dos juntos (relación 28 : 32 mm).</td><td>Propuesta</td></tr>
<tr><td>P5</td><td>Pistón en la posición del CAD</td><td>Cilindro a {f(L0['diagonal'])} mm de 520–723: le quedan 45 mm para alargar (bajar la punta). En servicio tira {f(n['P_reg'][1])} kN sin ν: sobre el área anular ({f(n['A_anular'],0)} mm²) son {f(n['p_cil_bar'],0)} bar si lo sostiene el aceite. La traba mecánica de D-CR3 no está dibujada.</td><td>Si se elige pistón: largo nominal al medio de la carrera (≈ 621 mm) y dibujar la traba (camisa con collar roscado o pasador) que tome la carga en servicio.</td><td>Falta la presión nominal del Moro 70008 (el catálogo no se pudo leer)</td></tr>
<tr><td>P6</td><td>Rueda del lado del contrapeso (VU-III5a)</td><td>Con la geometría nueva (pivote a y = 3100) la rueda {n['T_rmin'][0]} despega {f(-n['T_rmin'][2])} kN ×ν; en la V10 quedaba apoyada (1,07 kN).</td><td>La toma la garra antivuelco (ya prevista). Si preferís que ninguna rueda despegue, hacen falta unos kN más de contrapeso: se calcula con la corrida que confirme P2.</td><td>Decide Fede</td></tr>
</tbody></table>
<div style="display:flex;gap:12px;flex-wrap:wrap;margin:12px 0">
<figure style="flex:1;min-width:280px;margin:0"><img src="rev19/hoy_pie_diagonal.jpg" alt="HOY: pie de la diagonal sobre la cartela G1, al lado de la oreja del pivote" style="width:100%;border-radius:4px"><figcaption class="small">HOY (STEP Tensores): la diagonal termina sobre la cartela G1 (celeste), separada de la oreja del pivote (violeta).</figcaption></figure>
<figure style="flex:1;min-width:280px;margin:0"><img src="rev19/hoy_esquinas.jpg" alt="HOY: pórtico transversal visto a lo largo de las testeras, esquinas sin cartela" style="width:100%;border-radius:4px"><figcaption class="small">HOY (STEP Tensores, visto a lo largo del riel): esquinas viga–columna sin cartela.</figcaption></figure>
</div>
<h3 id="rev19planos">Planos D-74 de P1 y P2 (HOY / PROPUESTA)</h3>
<p class="small">Contornos tomados del STEP Tensores (iguales en el de Pistones), vista de costado del pórtico desde afuera (x = +612,5; el otro pórtico es simétrico). Soldaduras ISO 2553, sistema A. En el visor del mecanismo, el botón «Nudos del pórtico → PROPUESTA» muestra las chapas nuevas en verde. Las uniones quedan a verificar con su ficha (skill de verificación de uniones) en la verificación completa.</p>
<figure style="margin:8px 0"><img src="planos/nudo_pivote.png" alt="Plano del nudo del pivote, HOY y PROPUESTA" style="width:100%;background:#fff;border-radius:4px"><figcaption class="small">Nudo del pivote: HOY (diagonal sobre G1) y PROPUESTA (EN-30 agrandada, diagonal ranurada). <a href="planos/nudo_pivote.pdf">PDF</a></figcaption></figure>
<figure style="margin:8px 0"><img src="planos/esquina_contrapeso.png" alt="Plano de la esquina del lado del contrapeso, HOY y PROPUESTA" style="width:100%;background:#fff;border-radius:4px"><figcaption class="small">Esquina viga–columna del lado del contrapeso: HOY y PROPUESTA (G5 espejada). <a href="planos/esquina_contrapeso.pdf">PDF</a></figcaption></figure>
<p class="small">P3 (testera) y P4 (tensores a mitad de carrera) se dibujan según la opción que se elija en la tarjeta.</p>
<!--REV19:FIN-->'''
if __name__ == '__main__':
    p = sys.argv[1]; A = open(p, encoding='utf-8').read()
    if '<!--REV19:INI-->' in A: A = re.sub(r'<!--REV19:INI-->.*?<!--REV19:FIN-->', lambda m: H, A, flags=re.S)
    else:
        assert A.count('<!--MEC:INI-->') == 1; A = A.replace('<!--MEC:INI-->', H + '\n<!--MEC:INI-->')
    open(p, 'w', encoding='utf-8').write(A); print('ok', len(A))
