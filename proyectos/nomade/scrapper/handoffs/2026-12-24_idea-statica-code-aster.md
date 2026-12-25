# Handoff 24 dic 2026: uniones en IDEA StatiCa y Code_Aster

Rama `claude/project-thread-6nw1l4`. En pausa: PC apagada. Nada corriendo; el servicio de IDEA quedó cerrado.

## Regla vigente
Fede, 24 dic: «El puente ya está terminado, no cambies nada en eso». IDEA y FEA van solo como control, sobre copias.

## Hecho
- `idea/`: cargas V23, cambio de materiales IRAM, armado y resultados de la unión central superior (70 casos, todos pasan; bulones del empalme del riel 98,6 %). Leer `RESULTADOS-union-central-superior.md`. A VERIFICAR: falta revisión independiente.
- `simulacion/g1-cruz-vertical/CASO.md`: ficha del FEA de la chapa G1. No se corrió nada en Code_Aster.
- Archivo entregado: `OneDrive\6_Laurus\IDEA Statica\Union central superior - V23.ideaCon`.

## En la PC (LaurusFede), `C:\Users\fedea\build-ideacon`
Entradas de `armar_ups.py`: `ups_mat.xml`, `miembros.json`, `ops_nombre.json`, `soldaduras_orig.json`. El archivo «con momentos de RISA» de `V23\` está mal armado (cordones duplicados y tubos cortos): rehacerlo.
Para seguir: arrancar `IdeaStatiCa.ConnectionRestApi.exe -port=5055` y pararlo al terminar. Cálculo en una sola llamada para gastar menos cupo.

## Espera respuesta de Fede
1. ¿Aprueba correr el FEA de G1 (ficha)?
2. Cupo de tokens de la API de IDEA.
3. Cruz vertical del pórtico central: 50×50 (CAD) o 80×80 (RISA). Se sigue con 50×50.
4. Un modelo de FEA por tipo de unión, no uno del puente entero.

## Falta
Segundo juego con momentos en las diagonales, resto de las uniones del puente, uniones del carro (CAD V8, RISA V15), todo el FEA, comparación IDEA / memorias / FEA.
