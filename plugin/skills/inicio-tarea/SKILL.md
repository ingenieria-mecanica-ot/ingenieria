---
name: inicio-tarea
description: Arranque de una tarea técnica compleja (cálculo, memoria, verificación de una unión, rediseño, FEA, plano, macro de SolidWorks, migración). Usar antes de empezar a trabajar, para leer el estado del proyecto y cerrar todas las dudas con el responsable en una sola tanda de preguntas.
---

# Inicio de tarea

Objetivo: arrancar con las dudas cerradas y sin repetir lo que ya se decidió.

## 1. Leer antes de preguntar
Si el repo `ingenieria` está disponible (clon o conector), leer en este orden:
1. `proyectos/<proyecto>/CLAUDE.md`: contexto, normas y restricciones del proyecto.
2. `proyectos/<proyecto>/ESTADO.md`: qué está cerrado, en curso y bloqueado.
3. `proyectos/<proyecto>/DECISIONES.md`: decisiones vigentes (D-NNN). No proponer nada que una decisión vigente ya descartó, salvo que el responsable lo pida.
4. El handoff más reciente de `proyectos/<proyecto>/handoffs/` sobre este tema.
5. `proyectos/<proyecto>/supuestos.csv`: supuestos abiertos que afectan la tarea.

Si el repo no está disponible, decirlo en una línea y pedir el dato que falte. No reconstruir decisiones de memoria.

## 2. Preguntar una sola vez
Hacer todas las preguntas juntas, agrupadas y numeradas, con la herramienta de preguntas si existe:
- Alcance y entregables.
- Normas: tabla de normas de la tarea (norma, edición, alcance). Solo las indispensables.
- Datos de entrada y su fuente (STEP, RISA, catálogo, norma), con archivo y fecha.
- Cargas y combinaciones.
- Criterios de aceptación.
- Formato de salida (memoria con la plantilla, artefacto, macro, plano).

No preguntar lo que ya responde el repo. Si una respuesta contradice una decisión vigente, señalarlo.

## 3. Abrir el registro
- Lo que quede sin respuesta y haga falta para avanzar: supuesto nuevo en `supuestos.csv` (S-NNN, estado "a verificar" o "a definir"), marcado SUPUESTO en todo lugar donde aparezca.
- Crear la rama del trabajo si hay repo: `tarea/<proyecto>-<tema>`.

## 4. Confirmar en tres líneas
Antes de calcular: qué se va a hacer, con qué normas y datos, y qué se entrega. Después arrancar.
