---
name: idea-statica-uniones
description: Armar, corregir, calcular, leer o informar modelos de uniones de acero en IDEA StatiCa (.ideaCon) como control de una memoria. Usar SIEMPRE antes de crear o tocar un modelo de IDEA StatiCa, cargar esfuerzos de RISA-3D, leer sus porcentajes o compararlo con la memoria o con un FEA.
---

# Uniones en IDEA StatiCa

Leer [reglas.md](reglas.md) completo antes de empezar: trae los pasos, las reglas con su motivo y su fuente, los controles con su límite, qué se lee y las figuras. **Si una regla no se puede cumplir o un control falla, se para y se pregunta.** Lo de «Por definir» está abierto: se declara en el informe.

Rigen además las normas de trabajo del departamento. La sintaxis de la API sale de la skill `ideastatica:connection-api`; la ficha de la unión, de `ingenieria:verificacion-estructural`.

## Orden de trabajo
1. **Ficha.** Barras, chapas, cordones y bulones contados contra el CAD. Corrida de RISA con versión y fecha.
2. **Copia.** Nunca se escribe sobre un modelo ajeno. El nombre lleva la unión y la versión de RISA.
3. **Armado.** Barra que pasa de largo como portante y continua. Puntas rectas, por caja envolvente. Chapas desde el CAD.
4. **Cordones.** Cateto máximo de la norma para el borde más delgado. Después de cada corte se cuentan todos.
5. **Materiales.** Se cargan y se vuelven a leer del modelo.
6. **Cargas.** Una combinación por caso, signo probado antes. Si la memoria anula momentos de extremo, van los dos juegos.
7. **Imagen del modelo**, revisada antes de calcular.
8. **Cálculo.** Todos los casos en una sola llamada: cada operación se descuenta del cupo de la cuenta.
9. **Lectura.** Carga aplicada al 100 %, deformación plástica en placas, bulones y cordones. Cerca de 75 % un cordón ya plastifica: no es reserva.
10. **Comparación** con la memoria y el FEA, y revisión independiente.

IDEA es control: la verificación que rige es la de la norma. No sirve para la tensión pegada al cordón.

## Scripts
Junto a este archivo; el servicio REST corre en la PC con licencia.
- `servicio.py`: arranca el servicio en el puerto 5055 si no contesta. Al terminar se cierra.
- `api.py`: abrir, importar, descargar y cerrar un modelo.
- `python auditar.py <archivo.ideaCon>`: lista los cordones que cubren menos del 80 % de su borde. Correrlo en todo modelo.

## Trampas ya vistas
- Al importar un IOM (formato de intercambio de IDEA), las barras pasantes vuelven como terminadas y se pierden cordones: comparar siempre contra el original.
- «Análisis 0» o resultados en cero: hay una pieza suelta.
- La respuesta «sin problemas» no prueba que la pieza exista: se vuelve a leer del modelo.
- Un chaflán alineado con la cara de la placa hace que el cordón tome solo un borde de 10 mm.

## Ejemplos
Repo de la oficina, `proyectos/nomade/scrapper/idea/`: armado de los 37 modelos del puente y del carro. Corridas vigentes: V26 en el puente y V16 en el carro (D-154); el estado de cada modelo, en `RESULTADOS-modelos.md`.
