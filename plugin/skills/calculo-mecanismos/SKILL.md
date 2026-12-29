---
name: calculo-mecanismos
description: Dimensionar y verificar mecanismos con cálculo analítico, es decir rueda y riel, ejes (resistencia, fatiga, diagramas), chavetas, ajustes con apriete, rodamientos, retenes, motores y motorreductores. Usar SIEMPRE antes de definir un diámetro de eje, un radio, un rodamiento, un retén, una chaveta o un motor, y antes de revisar o corregir uno existente.
---
# Cálculo de mecanismos

Fuente: `.claude/rules/normas-de-trabajo.md` §3, §4 y §6. El entregable es una memoria: seguir también la skill `memoria-calculo`. Las uniones de acero que sostienen el mecanismo (soporte, bridas, cordones, bulones) van con la skill `verificacion-analitica`.

## Archivos
- `reglas.md`: orden de trabajo, con qué se calcula cada pieza, los 8 casos y los puntos por definir. **Se lee siempre, primero.** Se genera desde `herramientas/definicion-mecanismos/reglas.json`: no se edita a mano.
- `mecanismos.py`: las cuentas, con su cita. `python3 mecanismos.py` las controla contra los ejemplos de Shigley y la fórmula de la CMAA. Se importa desde el script de la memoria; no se reescriben las fórmulas.

## Con qué se calcula
Lo fijó Fede el 29 dic 2026. Un subproyecto puede cambiarlo en su `CLAUDE.md`.
1. **Rueda y riel:** CMAA 70, al pie de la letra.
2. **Eje, chaveta y ajuste:** Shigley. El eje se controla además con la CMAA 70, 4.11.
3. **Rodamientos y retenes:** catálogo SKF. Las horas las da la clase de servicio de la CMAA 70, 4.8.2.
4. **Motorreductor:** siempre Lentax. La potencia sale de la CMAA 70, 5.2.9.

## Procedimiento
1. Leer `reglas.md` y el registro del subproyecto. Sin clase de servicio no se calcula: se pide.
2. Leer en la sesión las cláusulas y páginas de catálogo que se van a citar (skill `lectura-normas`). Los números de `reglas.md` ubican el dato, no reemplazan la lectura.
3. Dibujar el cuerpo libre de cada pieza y escribir de dónde sale cada fuerza. Controlar que la suma dé cero. **Sin esto no se calcula nada.**
4. Seguir el orden de `reglas.md`, pieza por pieza, con `mecanismos.py`.
5. Hacer los diagramas de corte, momento y par del eje. Listar todas las secciones con un cambio de forma y verificar cada una, no solo la de momento máximo.
6. Si cambia un diámetro, volver al rodamiento, la chaveta, el retén y el reductor.
7. Entregar la lista de medidas. Recién ahí se dibuja en SolidWorks.

## Lo que no hace el script
- No elige Kt: se lee de Peterson con D/d y r/d reales.
- No calcula la vida SKF ampliada (contaminación y grasa): se hace con la calculadora de SKF y se guarda la salida.
- No calcula flechas ni giros del eje. Se verifican contra la desalineación admisible del catálogo del rodamiento, aparte. La tabla 7-2 de Shigley no trae rodillos a rótula.
- No verifica el soporte del reductor.
- No controla la distancia máxima entre rodamientos (CMAA 4.11.2) ni la tensión de un eje hueco dentro de un ajuste.
- No arma la carga equivalente del rodamiento (P y P0): sale de los factores de la tabla del producto.
- No conoce las medidas del chavetero: la altura de apoyo se lee de la norma de la chaveta.

## Esquemas
Formato plano. Rojo, fuerza de afuera. Azul, esfuerzo interno en una cara cortada o presión entre dos piezas. Rayado, cortado. Las primitivas están en `herramientas/definicion-verificacion/esquemas.js`; los ejemplos, en `herramientas/definicion-mecanismos/esquemas.js`.

## Antes de emitir
Revisión independiente con el agente `revisor-independiente`. Los puntos por definir de `reglas.md` que sigan abiertos se declaran como SUPUESTO en la memoria.
