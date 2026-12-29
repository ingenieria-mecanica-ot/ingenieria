"""Página para responder todo lo que falta aprobar. Uso: python cierre.py <salida.html>. Sale de reglas.json; las definiciones, de D."""
import json, sys
from pathlib import Path
D = [
('Para los dos', [
 ('Alcance del FEA', 'Primero el método y NS-2; después los demás nudos soldados del puente y los del carro. Carro con pistones y con tensores.', 'Es lo que pediste el 24 dic. Los modelos de IDEA del carro hoy tienen solo pistones.'),
 ('Uniones abulonadas en el FEA', 'Van al final, después de probar contacto y pretensado en un caso simple. Mientras tanto las cubren la memoria e IDEA.', 'El método probado hoy es solo elástico, sin contacto ni pretensado.'),
 ('Bibliografía', 'Queda la base de 21 títulos y 15 de consulta que ya tenés. Lo que esos libros no cubren se resuelve con una prueba propia y se declara así.', 'Las que mencioné no se descargan por ahora.'),
 ('Reglas aprobadas en el puente', 'Pasan a valer para todo proyecto.', 'Hoy están aprobadas solo para el puente (D-143) y para NS-2 (D-144).'),
 ('Skills', 'Dos plugins nuevos: FEA de uniones e IDEA StatiCa. La skill actual de simulación queda para el entorno y para fluidos (CFD), y remite al nuevo.', 'La skill actual cubre los dos temas sin este detalle.'),
]),
('FEA', [
 ('Mallas de NS-2', 'Medir el área pegada de cada cordón, rehacer las tres mallas con razón 1,41 y volver a correr antes de otro nudo.', 'Las actuales no cumplen la razón de tamaño aprobada.'),
 ('Límite de sesgo (deformación del elemento)', 'Mantener 0,7. Donde no se cumpla, correr el nudo con otra malla e informar cuánto cambian las lecturas. Si cambian más de 5 %, no se acepta.', 'No se cumple en 13,5 % de los elementos de los cordones ni en 7,2 % del resto.'),
 ('Los dos cordones de una chapa', 'Seguir leyéndolos por separado e informar el grupo al lado, hasta encontrar la causa de la fuerza interna.', 'En NS-2 da 0,95 por separado y 0,42 en grupo. Verifica de las dos formas.'),
 ('Caso de control para el cordón de filete', 'Una unión simple, con reparto exacto por equilibrio, corrida antes de NS-2.', 'Ningún control hecho prueba la fuerza por cordón, que es la lectura que más se usa.'),
 ('Pared del tubo junto a una chapa, a fatiga', 'Leer el Apéndice 3 de AISC 360-22 y escribir la hoja de lectura de esa pared. Si el detalle no está en su tabla, queda abierto y te lo llevo como interpretación.', 'En NS-2 la pared del larguero se flexiona y nada la verifica a fatiga.'),
 ('Archivos y unidades', 'mm, N y MPa. Cada caso lleva ficha (CASO.md), datos (params.json) y controles automáticos (check.py).', 'El procedimiento pide metros; NS-2 usó milímetros y no tiene esos archivos.'),
 ('Segundo programa (CalculiX)', 'Repetir solo el caso de control del filete y NS-2.', 'El procedimiento lo pide en casos críticos, sin decir cuáles.'),
 ('DATO: tamaño de los cordones', '¿Son de 6 mm en todos los nudos del puente? Si algunos son distintos, cuáles. Sin respuesta sigue como supuesto.', 'El STEP no trae cordones (supuesto S-ID4).'),
]),
('IDEA StatiCa', [
 ('Momentos de extremo de las diagonales', 'Calcular dos juegos: sin esos momentos, como la memoria, y con todos los de RISA como control.', 'Los 37 modelos tienen solo el primero.'),
 ('Coincidencia con el CAD', 'Toda chapa sale del CAD vigente. Lo que quede de tus modelos originales se declara.', 'En el puente hay chapas sin ajustar (supuesto S-ID3).'),
 ('Contacto entre rieles, unión central superior', 'Calcular con contacto y sin contacto, y mostrar los dos.', 'Sin contacto los bulones dan 98,6 %. El contacto a tope lo garantizás en fabricación (D-116).'),
 ('Pandeo y malla de IDEA', 'Revisarlos en la unión que gobierna del puente y en la del carro, y dejarlo como control fijo.', 'No se revisaron en ningún modelo.'),
 ('Figura de deformación plástica', 'Sacarla de la pantalla del programa en el caso que gobierna, hasta tener la licencia completa.', 'La licencia de prueba no deja sacar reportes.'),
 ('DATO: licencia y cupo de cálculo', '¿Hasta cuándo está activa la licencia y cuánto cupo queda en tu cuenta?', 'Hay que recalcular los 15 modelos del puente con RISA V24 y sumar casos en los 37.'),
 ('DATO: apoyos deslizantes de la cinta', '¿Qué clip o grapa va, y tenés plano o catálogo? Sin eso, los 20 apoyos quedan sin modelar.', 'Es la única unión del puente que falta en IDEA.'),
]),
]
# Alternativas de cada definición, además de «OK con la propuesta» y «Otra cosa».
ALT = {
 1: ['Solo el puente por ahora', 'Solo los nudos que gobiernan de cada equipo'],
 2: ['No hacer FEA de uniones abulonadas', 'Hacerlas primero'],
 3: ['Sumar algún título que voy a pasar'],
 4: ['Que sigan valiendo solo para el puente'],
 5: ['Un solo plugin con las dos skills', 'Ampliar la skill actual, sin plugins nuevos'],
 6: ['Dejar las mallas actuales y declarar lo que no cumplen'],
 7: ['Aceptar hasta 0,85, declarado'],
 8: ['Que mande la lectura en grupo, como la memoria', 'Que mande la peor de las dos'],
 9: ['No hace falta otro control'],
 10: ['Dejarla abierta y declarada, sin leerla'],
 11: ['Pasar todo a metros, como pide el procedimiento'],
 12: ['No usar segundo programa', 'Usarlo en todos los nudos'],
 13: ['Sí, todos de 6 mm', 'No sé, dejarlo como supuesto'],
 14: ['Solo sin momentos, como la memoria', 'Solo con todos los momentos'],
 15: ['Dejar mis modelos originales como están'],
 16: ['Solo con contacto', 'Solo sin contacto'],
 17: ['Revisarlos en todos los modelos', 'No revisarlos'],
 18: ['No hace falta esa figura'],
 19: ['Calculá sin límite de cupo', 'Lo averiguo y te aviso'],
 20: ['La grapa actual', 'Todavía no está definido'],
}
DATO = {13, 19, 20}

S = []
n = 0
for t, f in D:
    it = []
    for p, q, w in f:
        n += 1
        it.append(dict(id=f'def-{n}', n=n, t=p, q=q, w=w, alt=ALT[n], dato=n in DATO))
    S.append(dict(t='Definiciones: ' + t.replace('Para', 'para'), it=it))
for a, nom in (('fea', 'FEA'), ('idea', 'IDEA StatiCa')):
    d = json.load(open(a + '/reglas.json'))
    r, c = [], []
    for g in d['temas']:
        for i, x in enumerate(g['r'], 1):
            if x[0] == 'propuesta':
                n += 1
                r.append(dict(id=f"{a}-{g['id']}-{i}", n=n, t=f"{g['t'].split(':')[0]} ({g['id']} {i})", q=x[1], w=x[2], alt=['Sacar esta regla'], dato=False))
    for g in d['controles']:
        for i, x in enumerate(g['f'], 1):
            if x[2] in ('Propuesta', 'Propio'):
                n += 1
                c.append(dict(id=f"{a}-lim-{g['id']}-{i}", n=n, t=x[0], q='Límite: ' + x[1], w='', alt=['Sacar este control'], dato=False))
    S += [dict(t=nom + ': reglas propuestas', it=r), dict(t=nom + ': límites de los controles', it=c)]
ids = [x['id'] for s in S for x in s['it']]
assert len(set(ids)) == n == 85, n  # las respuestas guardadas se enganchan por id: no renumerar

head = open('plantilla.html').read().split('</style>')[0].replace('%%TITULO%%', 'Definiciones de FEA e IDEA StatiCa')
svg = (Path(__file__).resolve().parents[2] / 'plantillas/marca/laurus-logo-sin-bajada.svg').read_text()
svg = svg[svg.index('<svg'):]
datos = json.dumps(S, ensure_ascii=False).replace('<', '\\u003c')
open(sys.argv[1], 'w').write(head + open('cierre.html').read().replace('%%LOGO%%', svg).replace('%%DATOS%%', datos))
