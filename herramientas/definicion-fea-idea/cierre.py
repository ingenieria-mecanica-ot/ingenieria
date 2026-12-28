"""Lista numerada de todo lo que falta aprobar. Uso: python cierre.py <salida.md>. Sale de reglas.json; las definiciones, de D."""
import json, sys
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
n = 0
L = ['# Todo lo que falta cerrar: FEA e IDEA StatiCa', '', '28 de diciembre de 2026', '',
     'Respondé con los números que cambiarías. Lo que no nombres queda como está propuesto si contestás «ok al resto».', '']
def tabla(cab, filas):
    global n
    L.extend(['| N.º | ' + ' | '.join(cab) + ' |', '|---' * (len(cab) + 1) + '|'])
    for f in filas:
        n += 1
        L.append(f'| {n} | ' + ' | '.join(str(x).replace('|', '/') for x in f) + ' |')
    L.append('')
L += ['# Parte 1. Definiciones', '']
for t, f in D:
    L += ['## ' + t, '']; tabla(['Punto', 'Propuesta', 'Por qué'], f)
fin1 = n
for a, nom in (('fea', 'FEA'), ('idea', 'IDEA StatiCa')):
    d = json.load(open(a + '/reglas.json'))
    r = [(f"{t['id']} {i}", x[1], x[2]) for t in d['temas'] for i, x in enumerate(t['r'], 1) if x[0] == 'propuesta']
    L += [f'# {nom}: reglas propuestas', '']; i0 = n + 1; tabla(['Código', 'Regla', 'Por qué'], r); print(nom, 'reglas', i0, n)
    c = [(x[0], x[1], x[2]) for g in d['controles'] for x in g['f'] if x[2] in ('Propuesta', 'Propio')]
    L += [f'# {nom}: límites de los controles', '']; i0 = n + 1; tabla(['Control', 'Límite', 'Origen'], c); print(nom, 'limites', i0, n)
assert fin1 == 20
open(sys.argv[1], 'w').write('\n'.join(L)); print(fin1, n)
