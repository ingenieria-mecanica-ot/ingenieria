"""Arma index.html del artefacto de la testera. Antes: empaca.py y corte.py."""
import re, sys, json
from pathlib import Path
H = Path(__file__).resolve().parent; REV = H.parents[1] / 'memorias/testera-carro/rev-1'; sys.path[:0] = [str(REV), str(H)]
import planos as p
import calculo as cal
import testera as t
import cargas as cg
c = (H.parent / 'carro-redler/index.html').read_text(encoding='utf-8')
css = re.search(r'<style>(.*?)</style>', c, re.S).group(1); css = css[:css.index('/* tablas y fichas */')]
logo = re.search(r'<img class="logo"[^>]*>', c).group(0); tema = [s for s in re.findall(r'<script>.*?</script>', c, re.S) if "getElementById('tema')" in s][0]
f = lambda x, d=1: f'{x:,.{d}f}'.replace(',', '\u202f')
fil = ''; g0 = None
for g, nom, d, cap, u, _ in cal.R:
    if g != g0: fil += f'<tr><th colspan="4">{g}</th></tr>'; g0 = g
    e = 2 if cap < 10 else 1; q = d / cap
    fil += f'<tr><td>{nom}</td><td class="n">{f(d, e)} {u}</td><td class="n">{f(cap, e)} {u}</td><td class="n"><span class="pill{" w" if q > .8 else ""}">{f(q, 2)}</span></td></tr>'
D = json.loads((H / 'lib/mallas.js').read_text().replace('window.MALLAS=', '', 1)); kg = lambda k, n=1: D[k]['kg'] / n
# pieza, medida, material, motriz, conducida, kg cada una (las medidas de detalle están en los planos)
BOM = [('Cajón soldado', None), ('Alma', '4.8 × 220 × 2880', 'F-24', 2, 2, kg('Alma exterior')), ('Tapa superior', '6.35 × 180 × 2880', 'F-24', 1, 1, kg('Tapa superior')), ('Fondo', '6.35 × 180 × 2300', 'F-24', 1, 1, kg('Fondo')), ('Diafragma (en la conducida, los dos de 612.5 son de 213.65 de alto)', '4.8 × 162 × 220', 'F-24', 5, 5, kg('Diafragmas', 5)), ('Platina de los diafragmas de 612.5', '6.35 × 40 × 60', 'F-24', 0, 2, .0000078 * 6.35 * 40 * 60), ('Pared lateral', '19.05 × 372 × 243', 'F-36', 4, 4, kg('Pared lateral interior')), ('Brida de la columna', '28.575 (1⅛″); contorno y agujeros del CAD V8', 'F-36', 2, 2, kg('Brida de la columna')), ('Brida de la diagonal', '28.575 (1⅛″); contorno y agujeros del CAD V8', 'F-36', 2, 2, kg('Brida de la diagonal')), ('Base roscada del larguero', '22.23 × 220 × 220', 'F-36', 0, 2, kg('Base del larguero (conducida)')), ('Barra roscada de la garra, vertical', '48 (máx.) × 19.05 × 186', 'F-36', 2, 2, kg('Barras roscadas de la garra')),
 ('Conjunto de rueda', None), ('Rueda Ø200', 'Ø228 × 105', 'acero de 262 BHN', 2, 2, kg('Rueda')), ('Eje motriz', 'Ø100 × 450.8', 'SAE 4140 bonificado, 30 HRC o más', 2, 0, kg('Eje')), ('Eje conducido', 'Ø100 × 190.8', 'SAE 4140 bonificado, 30 HRC o más', 0, 2, kg('Eje (conducida)')), ('Chaveta de la rueda', '22 × 14 × 60', 'SAE 1045, fluencia 430 a 550 MPa', 2, 2, kg('Chaveta de la rueda')), ('Casquillo de la rueda', 'Ø90 / Ø80.1 × 18.4', 'SAE 1045, Ø90 templado a 45 HRC', 2, 2, kg('Casquillo de la rueda')), ('Alojamiento de rodamiento', 'Ø222 × 51.6', 'F-36', 4, 4, kg('Alojamiento interior')), ('Tapa ciega, rodamiento fijo', 'Ø222', 'F-24', 2, 2, kg('Tapa interior')), ('Tapa con paso', 'Ø222', 'F-24', 2, 0, kg('Tapa exterior')), ('Tapa ciega, rodamiento flotante', 'Ø222', 'F-24', 0, 2, kg('Tapa exterior (conducida)')), ('Rodamiento oscilante NSK 22216EAE4, juego C3', '80 × 140 × 33', 'comercial', 4, 4, None), ('Retén SKF 90X110X10 HMSA10 RG', '90 × 110 × 10', 'comercial', 6, 4, None), ('Camisa de desgaste SKF Speedi-Sleeve 99352, bajo el retén que apoya en el eje', 'para Ø90; ancho 13.7', 'comercial', 2, 2, None), ('Anillo Seeger de eje, DIN 471', '80 × 2.5', 'comercial', 2, 4, None), ('Bulón M12 × 40 con arandela', 'clase 8.8', 'comercial', 24, 24, None),
 ('Cabecera', None), ('Tapa de cabecera', '19.05 × 180 × 249.35', 'F-36', 2, 2, kg('Tapa de cabecera')), ('Barrevías', '6.35', 'F-24', 2, 2, kg('Barrevías')), ('Bulón M8 × 45', 'clase 8.8', 'comercial', 8, 8, None),
 ('Garra antivuelco', None), ('Pierna', '12.7 × 150 × 310', 'F-24', 2, 2, kg('Pierna de la garra')), ('Labio', '12.7 × 150 × 55.6', 'F-24', 2, 2, kg('Labio de la garra')), ('Suplemento', '4.8 × 50.8 × 150', 'F-24', 4, 4, kg('Suplementos de la garra', 2)), ('Bulón M16 × 45', 'clase 8.8', 'comercial', 4, 4, None),
 ('Motorreductor y su soporte', None), ('Lentax KL2 90 L con freno', 'eje hueco Ø50, patas, H1a; 649 del eje de la rueda a la cola del motor (el 3D trae el motor sin freno, 589)', 'comercial', 2, 0, 108.), ('Chaveta del reductor', '14 × 9 × 107', 'SAE 1045, fluencia 430 a 550 MPa', 2, 0, kg('Chaveta del reductor')), ('Casquillo del reductor', 'Ø90 / Ø60 × 68', 'SAE 1045, Ø90 templado a 45 HRC', 2, 0, kg('Casquillo del reductor')), ('Tornillo M16 con arandela Ø70 × 8', 'clase 8.8', 'comercial', 2, 0, None), ('Soporte del reductor, dos chapas soldadas y dos nervios', 'cara vertical 12.7 × 340 × 307.7, horizontal 12.7 × 270 × 268.1, nervios 9.5 × 30 × 268.1', 'F-24', 2, 0, kg('Soporte del reductor')), ('Suplemento del soporte', '4.8 × 50.8 × 154', 'F-24', 4, 0, kg('Suplementos del soporte', 2)), ('Bulón M16 × 45, soporte', 'clase 8.8', 'comercial', 8, 0, None), ('Bulón M16 × 60 con tuerca y arandela, patas', 'clase 8.8', 'comercial', 8, 0, None)]
bom = ''.join(f'<tr><th colspan="6">{r[0]}</th></tr>' if r[1] is None else '<tr>' + ''.join(f'<td>{x}</td>' for x in r[:3]) + ''.join(f'<td class="n">{x or "–"}</td>' for x in r[3:5]) + f'<td class="n">{f(r[5], 1 if r[5] >= .95 else 2) if r[5] else "–"}</td></tr>' for r in BOM)
TIT = dict(CAJON='Cajón armado', SECC='Sección del cajón en la garra', DIAF='Diafragma de 612.5 de la conducida, con su platina', ALMA='Alma', PARED='Pared lateral', BASEL='Base roscada del larguero, solo en la conducida, del lado de afuera y centrada bajo la brida de la columna', RUEDA='Rueda', EJEM='Eje motriz', EJEC='Eje conducido', ALOJ='Alojamiento de rodamiento', TAPA1='Tapa ciega del rodamiento fijo', TAPA2='Tapa con paso, lado del motor', TAPA3='Tapa ciega del rodamiento flotante', ANI='Casquillos y arandela', CABE='Tapa de cabecera', GARRA='Garra antivuelco', SOPO='Soporte del reductor: chapas de 12.7 soldadas con dos nervios por abajo, solo en la testera motriz', SOPH='Soporte del reductor: cara horizontal, vista de arriba', BARRA='Barra roscada, suplemento y chavetas')
assert set(TIT) == set(p.LAM); CH = {'TAPA1', 'TAPA2', 'TAPA3', 'SECC', 'DIAF', 'CABE', 'ANI'}
pla = ''; ab = []
for k in list(TIT) + [None]:
    if k in CH: ab.append(k); continue
    if ab: pla += '<div class="grid2">' + ''.join(f'<div class="ficha"><h3>{TIT[a]}</h3><div class="panel plano">{p.LAM[a]()}</div></div>' for a in ab) + '</div>'; ab = []
    if k: pla += f'<div class="ficha"><h3>{TIT[k]}</h3><div class="panel plano">{p.LAM[k]()}</div></div>'
def corte():                                            # corte exacto por el eje, del 3D
    C = json.loads((H / 'corte.json').read_text()); e = 1.9; X = lambda z: 250 + e * (z + 80); Y = lambda y: 330 - e * y; o = ''
    R = [('HEB 120', 'sue'), ('Barra del riel', 'sue'), ('KL2', 'red'), ('Alma interior', 'caj'), ('Alma exterior', 'caj'), ('Tapa superior', 'caj'), ('Pared lateral interior', 'par'), ('Pared lateral exterior', 'par')]
    for k in dict.fromkeys([a for a, _ in R] + list(C)):
        cl = dict(R).get(k) or ('rod' if 'Rodam' in k else 'ret' if 'Ret' in k or 'Seeger' in k else 'rue' if k == 'Rueda' else 'eje' if k == 'Eje' else 'aro' if 'Aloj' in k or 'Tapa' in k else 'chi')
        d = ''.join('M' + 'L'.join(f'{X(z):.1f},{Y(y):.1f}' for z, y in w) + 'Z' for w in C[k]); o += f'<path class="c-{cl}" fill-rule="evenodd" d="{d}"><title>{k}</title></path>'
    def ro(z, y, tx, ty, s, a='middle'): return f'<path class="guia" d="M{X(z):.0f},{Y(y):.0f}L{tx},{ty + (5 if ty < Y(y) else -14)}"/><circle cx="{X(z):.0f}" cy="{Y(y):.0f}" r="2.5" class="pto"/><text x="{tx}" y="{ty}" text-anchor="{a}">{s}</text>'
    o += ro(-102, 20, 90, 60, 'tapa ciega') + ro(-70, 53, 130, 30, 'rodamiento 22216 fijo') + ro(-72, 74, 60, 100, 'alojamiento') + ro(0, 80, 402, 30, 'rueda') + ro(38.5, 47, 500, 52, 'collar') + ro(72, 53, 590, 30, 'rodamiento flotante') + ro(100, 75, 640, 90, 'tapa con paso') + ro(180, 90, 860, 60, 'Lentax KL2') + ro(-75, -98, 70, 520, 'pared de 19.05') + ro(0, -120, 560, 560, 'barra del riel') + ro(103, 36, 700, 520, 'casquillo') + ro(304, 5, 1010, 520, 'tornillo M16') + ro(97, -150, 420, 760, 'soporte del reductor, con nervios por abajo')
    o += f'<path class="ej" d="M{X(-110):.0f},{Y(0):.0f}H{X(325):.0f}"/>'
    return f'<svg viewBox="0 0 1100 830" role="img" aria-label="Corte por el eje de la rueda">{o}</svg>'
Q0 = {r[1]: r for r in cal.R}
PEND = [('Fijación del riel HEB 120 al puente', 'Comprobar que resiste el tiro de la garra hacia arriba, ' + f(cal.FG) + ' kN, aplicado en el borde del ala', 'Memoria de la fijación del riel'),
 ('Pedido del KL2', 'Escribir en el pedido: agujero del eje hueco Ø50 H7 y fuerza radial sobre el eje hueco, en cualquier dirección, de hasta ' + f(cal.FS_) + ' kN en servicio y ' + f(cal.FE) + ' kN con la rueda patinando. El catálogo 723 admite 18.8 kN y pide consultar cuando no va hacia la base (pág. 7 y 16)', 'Compra a Lentax'),
 ('Agujeros Ø160 enfrentados', 'Definir la máquina que mecaniza el cajón ya soldado', 'Taller'),
 ('Tensiones alrededor del agujero del soporte', 'La cara vertical está calculada como viga y da ' + f(Q0['Cara vertical a los costados del agujero: fatiga (cat. D)'][5], 2) + ' a fatiga. La concentración junto al Ø230 no está contada; se puede controlar con elementos finitos', 'Ingeniería'),
 ('Llave para los M16 de adentro', 'Con el KL2 puesto quedan 27 mm libres frente a la cabeza de los dos bulones del lado del motor. Entra una llave de boca; el taller tiene que confirmar cómo los pretensa', 'Taller'),
 ('Deformación del rodamiento 22216', 'Calculada con la fórmula de NSK (informe E728, §5.7) y los rodillos del CAD de SKF: ' + f(cal.DB, 3) + ' mm. Incluye 0.005 mm por el alojamiento, que es una cota', 'Este diseño'),
 ('Engrase', 'Van llenos de grasa y sin engrasador. Falta elegir la grasa, con aditivo de extrema presión, comprobar su película a 32 vueltas por minuto y fijar cada cuánto se abren', 'Este diseño'),
 ('Eje según Shigley', 'Es un dato, decide la CMAA. A fatiga da ' + ', '.join(f(r[2][0], 2) + ' (' + r[0][0].lower() + r[0][1:] + ')' for r in cal.EJ if r[2][0] < 2) + ', contra una referencia de 2.0. A fluencia da ' + f(min(r[2][1] for r in cal.EJ), 2) + ' como mínimo, contra 1.5. Los factores de forma son los de Peterson con los radios del plano', 'Dato informativo'),
 ('Radios, inspección y tolerancias de largo', 'El 3D no trae los radios del eje: van en su plano, 1.5 en los cambios de diámetro y 1.0 en el fondo de sus chaveteros. El eje terminado se inspecciona, como pide la CMAA para la resistencia a fatiga que se usó. El casquillo de 18.4 se ajusta en el armado para que el anillo Seeger entre justo', 'Este diseño')]
b = (H / 'cuerpo.html').read_text(encoding='utf-8'); Q = {r[1]: r for r in cal.R}; rf = next(r for r in cal.R if 'fijo: vida' in r[1]); ru = cal.R[0]
b = b.replace('@@PEND@@', ''.join('<tr>' + ''.join(f'<td>{x}</td>' for x in r) + '</tr>' for r in PEND))
for k, v in dict(CARGAS=cg.esquema(), DT=f(cal.DT, 2), RS=f(cal.PDT), RT=f(cal.PPT), RTP=f(cal.PPP), RA=f(cal.PLZ), SUMA=f(cal.FE), SERV=f(cal.FS_), LOGO=logo, CORTE=corte(), BOM=bom, PLANOS=pla, FILAS=fil, PEQ=f(ru[2]), PAD=f(ru[3]), CREQ=f(rf[2]), CC=f(rf[3]), UROD=f(rf[2] / rf[3], 2), UROD2=f(rf[2] / rf[3] * (2856 / 40000) ** .3, 2)).items(): b = b.replace(f'@@{k}@@', v)
vis = (H / 'visor.js').read_text()
assert '@@' not in b and max(r[2] / r[3] for r in cal.R) <= 1
(H / 'index.html').write_text(f'''<!DOCTYPE html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Testera del carro del redler</title>
<link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500&family=IBM+Plex+Sans+Condensed:wght@600;700&family=IBM+Plex+Sans:wght@400;600&display=swap" rel="stylesheet">
<style>{css}{(H / 'plano.css').read_text()}{(H / 'extra.css').read_text()}</style>
<script>window.MathJax={{svg:{{fontCache:'global'}}}};</script><script src="lib/tex-svg.js" async></script></head><body>
<svg width="0" height="0" style="position:absolute" aria-hidden="true"><defs><marker id="fl" viewBox="0 0 8 6" refX="8" refY="3" markerWidth="8" markerHeight="6" orient="auto-start-reverse"><path d="M0,0L8,3L0,6Z" fill="var(--accent)"/></marker></defs></svg>
{b}
<script src="lib/three.min.js"></script><script src="lib/OrbitControls.js"></script><script src="lib/mallas.js"></script><script>{vis}</script>{tema}</body></html>''', encoding='utf-8')
