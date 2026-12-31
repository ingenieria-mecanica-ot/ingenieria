---
name: fea-uniones
description: Modelar, correr, controlar, leer o informar por elementos finitos (FEA, Code_Aster) un nudo o una unión de acero, soldada o abulonada. Usar SIEMPRE antes de armar la geometría, mallar, correr, leer tensiones, hacer figuras de post proceso o comparar un FEA de uniones con la memoria o con IDEA StatiCa.
---

# FEA de uniones de acero

Leer [reglas.md](reglas.md) completo antes de empezar: trae los pasos, las reglas con su motivo y su fuente, los controles con su límite, qué se lee y las nueve figuras. **Si una regla no se puede cumplir o un control falla, se para y se pregunta. Nunca se afloja un límite.** Lo de «Por definir» está abierto: se declara en el informe.

Rigen además las normas de trabajo del departamento. El entorno de Code_Aster y el procedimiento general salen de la skill `ingenieria:simulacion-fea-cfd`; la ficha de la unión y las verificaciones por norma, de `ingenieria:verificacion-estructural`.

## Antes de correr
1. Existe la verificación por norma del nudo y el acuerdo del responsable para simular.
2. Ficha: barras de RISA en el nudo contadas contra el STEP, materiales, cateto de cada cordón según la norma, corrida de RISA con versión y fecha, supuestos.
3. Hoja de lectura escrita: qué magnitud, dónde, para qué y contra qué cláusula. **La aprueba el responsable antes de correr.**
4. Control del método con un caso de respuesta conocida que use lo mismo que el nudo: filete con raíz abierta, contacto o pretensado, según corresponda.

## Unión soldada o abulonada
| | Soldada | Abulonada |
|---|---|---|
| Contacto y pretensado | No | Sí |
| Cargas | Seis unitarias por extremo, combinadas después | Cada combinación que gobierna, completa, después del pretensado |
| Control propio | Área pegada de cada cordón: cateto × largo | Pretensado que queda en cada bulón y fuerza que pasa por contacto |

## Después de correr
1. Controles de corrida: reacción contra RISA, fuerza de los cordones contra la fuerza de la barra, cambio entre las tres mallas.
2. Lectura según la hoja. En cordones, fuerza; en fatiga, tensión nominal a 1,5 catetos; el pico pegado al cordón se muestra y no verifica nada.
3. Figuras tipo, mirándolas una por una. Se busca tensión alta donde la hoja no la preveía.
4. Comparación con la memoria y con IDEA StatiCa. Toda diferencia lleva su causa o queda abierta.
5. Revisión independiente. Hasta entonces, todo «a verificar».

## Script
`python calidad.py <malla.npz>` controla caras compartidas, volumen, jacobiano, sesgo, colapso y ángulos. La malla se guarda con `x` (nodos), `con` (10 nodos por tetraedro), `pieza` y `nombres`.

## Ejemplo completo
Repo de la oficina, `proyectos/nomade/scrapper/simulacion/ns2-inferior/`: malla, corrida, lectura, comparación y las nueve figuras (`post_imagenes.py`). Está **a verificar**: sirve por la forma, no por los resultados.
